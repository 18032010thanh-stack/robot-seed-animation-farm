#!/usr/bin/env python3
"""Read-only AAC/PCM/timestamp evidence; never audio-content or listening QA.

Requires installed ffmpeg/ffprobe only. PCM is hashed through a pipe, not saved.
Keep source media private. A baseline is valid only with the same FFmpeg build;
otherwise recompute it on the machine that verifies the completed mux.
Docs: https://ffmpeg.org/ffprobe.html and https://ffmpeg.org/ffmpeg.html
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from fractions import Fraction
import subprocess
import tempfile


def digest_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def run_json(args):
    return json.loads(subprocess.check_output(args, text=True))


def canonical_hash(items):
    h = hashlib.sha256()
    for item in items:
        h.update(json.dumps(item, sort_keys=True, separators=(",", ":")).encode())
        h.update(b"\n")
    return h.hexdigest()


def rational(value):
    return None if value is None else str(Fraction(value))


def time_value(stream, field):
    value = stream.get(field)
    return None if value is None else Fraction(int(value)) * Fraction(stream["time_base"])


def stream_summary(s):
    keys = ("codec_name", "profile", "sample_rate", "channels", "channel_layout",
            "time_base", "start_pts", "duration_ts", "initial_padding",
            "trailing_padding", "extradata_hash", "nb_frames", "width", "height",
            "r_frame_rate", "avg_frame_rate")
    result = {k: s[k] for k in keys if k in s}
    start, duration = time_value(s, "start_pts"), time_value(s, "duration_ts")
    result.update(start_seconds=rational(start), duration_seconds=rational(duration),
                  end_seconds=rational(start + duration) if start is not None and duration is not None else None)
    return result


def pcm_digest(media, channels):
    # Native sample rate/channel order; no -ar, -ac, filters, trim or silence fill.
    args = ["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-threads", "1",
            "-i", str(media), "-map", "0:a:0", "-vn", "-sn", "-dn",
            "-c:a", "pcm_f32le", "-threads:a", "1", "-f", "f32le", "pipe:1"]
    h, count = hashlib.sha256(), 0
    with tempfile.TemporaryFile() as err:
        with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=err) as p:
            for block in iter(lambda: p.stdout.read(1 << 20), b""):
                h.update(block)
                count += len(block)
            code = p.wait()
        if code:
            err.seek(0)
            raise RuntimeError("PCM decode failed: " + err.read().decode(errors="replace"))
    stride = 4 * channels
    if count % stride:
        raise ValueError("Decoded PCM byte count is not an integer sample frame")
    return {"format": "interleaved_f32le_native_rate_and_channels", "bytes": count,
            "sample_frames_per_channel": count // stride, "sha256": h.hexdigest()}


def snapshot(media, video_frames=None, video_fps=None):
    media = Path(media).resolve()
    probe = run_json(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                      "-show_data_hash", "sha256", "-of", "json", str(media)])
    aud = [s for s in probe["streams"] if s["codec_type"] == "audio"]
    if len(aud) != 1:
        raise ValueError("Exactly one audio stream is required; choose a private single-track input")
    a = aud[0]
    tb = Fraction(a["time_base"])
    packets = run_json(["ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_packets", "-show_entries",
        "packet=pts,dts,duration,size,flags,data_hash:packet_side_data",
        "-show_data_hash", "sha256", "-of", "json", str(media)])["packets"]
    if not packets or any(not all(k in p for k in ("pts", "dts", "duration", "data_hash")) for p in packets):
        raise ValueError("All audio packets need PTS, DTS, duration and payload hash")
    origin_pts, origin_dts = packets[0]["pts"], packets[0]["dts"]
    side = [p.get("side_data_list", []) for p in packets]
    skips = [s for block in side for s in block if s.get("side_data_type") == "Skip Samples"]
    relative_times = [[rational((p["pts"] - origin_pts) * tb),
                       rational((p["dts"] - origin_dts) * tb), rational(p["duration"] * tb)] for p in packets]
    end = max((p["pts"] + p["duration"]) * tb for p in packets)
    gaps = sum(packets[i - 1]["pts"] + packets[i - 1]["duration"] != p["pts"]
               for i, p in enumerate(packets) if i)
    pcm = pcm_digest(media, int(a["channels"]))
    pcm["duration_seconds"] = rational(Fraction(pcm["sample_frames_per_channel"], int(a["sample_rate"])))
    first_decoded = run_json(["ffprobe", "-v", "error", "-select_streams", "a:0",
        "-read_intervals", "%+#2", "-show_frames", "-show_entries",
        "frame=pts,best_effort_timestamp,nb_samples,sample_rate,channels", "-of", "json", str(media)]).get("frames", [])
    version = subprocess.check_output(["ffmpeg", "-version"], text=True)
    videos = [stream_summary(s) for s in probe["streams"] if s["codec_type"] == "video"]
    result = {
        "schema": "audio-integrity/1", "status": "SNAPSHOT_ONLY_NOT_LISTENING_QA",
        "file_name": media.name, "file_bytes": media.stat().st_size, "file_sha256": digest_file(media),
        "decoder": {"version": version.splitlines()[0], "build_text_sha256": hashlib.sha256(version.encode()).hexdigest(),
                    "threads": 1},
        "audio": stream_summary(a), "video": videos, "decoded_pcm": pcm,
        "packets": {
            "count": len(packets), "payload_sequence_sha256": canonical_hash([[int(p["size"]), p["data_hash"]] for p in packets]),
            "relative_timing_sha256": canonical_hash(relative_times),
            "padding_side_data_sha256": canonical_hash(side),
            "first_pts_seconds": rational(origin_pts * tb), "first_dts_seconds": rational(origin_dts * tb),
            "end_seconds": rational(end), "duration_sum_seconds": rational(sum(p["duration"] for p in packets) * tb),
            "noncontiguous_pts_boundaries": gaps, "negative_pts_count": sum(p["pts"] < 0 for p in packets),
            "skip_samples_total": sum(int(s.get("skip_samples", 0)) for s in skips),
            "discard_padding_total": sum(int(s.get("discard_padding", 0)) for s in skips),
            "packets_with_side_data": sum(bool(s) for s in side)},
        "first_decoded_frames": first_decoded,
        "limits": ["Exact PCM comparison requires the same FFmpeg build/decoder settings.",
                   "Raw PCM hashing alone ignores offsets and gaps; packet and stream timing checks are separate.",
                   "Skip/discard metadata and negative packet timestamps are retained as evidence, never silently removed.",
                   "This verifies sound data and timestamps, not listening quality, lips, narration or SFX sync with rebuilt actions."]}
    if video_frames is not None:
        expected = Fraction(video_frames, 1) / Fraction(video_fps)
        audio_end = time_value(a, "start_pts") + time_value(a, "duration_ts")
        result["expected_video"] = {"frames": video_frames, "fps": str(Fraction(video_fps)),
            "duration_seconds": rational(expected), "audio_tail_seconds": rational(audio_end - expected),
            "audio_tail_sample_frames": rational((audio_end - expected) * int(a["sample_rate"]))}
    return result


def compare(reference, candidate, expected_offset="0"):
    offset = Fraction(expected_offset)
    checks = {}
    checks["same_decoder_build"] = reference["decoder"] == candidate["decoder"]
    for key in ("codec_name", "profile", "sample_rate", "channels", "channel_layout", "extradata_hash", "initial_padding", "trailing_padding"):
        checks["same_" + key] = reference["audio"].get(key) == candidate["audio"].get(key)
    for key in ("sha256", "bytes", "sample_frames_per_channel", "format"):
        checks["pcm_" + key] = reference["decoded_pcm"][key] == candidate["decoded_pcm"][key]
    for key in ("count", "payload_sequence_sha256", "relative_timing_sha256", "padding_side_data_sha256",
                "noncontiguous_pts_boundaries", "skip_samples_total", "discard_padding_total"):
        checks["packet_" + key] = reference["packets"][key] == candidate["packets"][key]
    for key in ("first_pts_seconds", "first_dts_seconds", "end_seconds"):
        checks["packet_" + key + "_offset"] = Fraction(candidate["packets"][key]) - Fraction(reference["packets"][key]) == offset
    for key in ("start_seconds", "end_seconds"):
        r, c = reference["audio"][key], candidate["audio"][key]
        checks["stream_" + key + "_offset"] = r is not None and c is not None and Fraction(c) - Fraction(r) == offset
    checks["stream_duration_preserved"] = candidate["audio"]["duration_seconds"] == reference["audio"]["duration_seconds"]
    return {"schema": "audio-integrity-comparison/1", "status": "EXACT_DATA_AND_TIMING_MATCH" if all(checks.values()) else "MISMATCH",
            "expected_offset_seconds": rational(offset), "checks": checks,
            "reference": reference, "candidate": candidate, "listening_qa": "NOT_PERFORMED", "visual_sync_qa": "NOT_PERFORMED"}


def write_json(path, data, media):
    path = Path(path).resolve()
    if path == Path(media).resolve():
        raise ValueError("Evidence output cannot overwrite source media")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
        temp = f.name
    os.replace(temp, path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("media")
    s.add_argument("--out", required=True)
    s.add_argument("--video-frames", type=int)
    s.add_argument("--video-fps")
    c = sub.add_parser("compare")
    c.add_argument("--reference-json", required=True)
    c.add_argument("--candidate", required=True)
    c.add_argument("--expected-offset", default="0", help="Exact rational seconds; default preserves PTS without shifting")
    c.add_argument("--out", required=True)
    a = p.parse_args()
    if a.command == "snapshot":
        if (a.video_frames is None) != (a.video_fps is None):
            p.error("--video-frames and --video-fps must be provided together")
        result, media = snapshot(a.media, a.video_frames, a.video_fps), a.media
    else:
        result, media = compare(json.loads(Path(a.reference_json).read_text()), snapshot(a.candidate), a.expected_offset), a.candidate
    write_json(a.out, result, media)
    print(json.dumps({"status": result["status"], "out": str(Path(a.out)),
                      "failed_checks": [k for k, v in result.get("checks", {}).items() if not v]}))
    return int(result["status"] == "MISMATCH")


if __name__ == "__main__":
    raise SystemExit(main())
