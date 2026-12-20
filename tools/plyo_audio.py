"""Build the synced review mix from the licensed music and recorded clips."""

import argparse
import json
import subprocess
from collections import defaultdict
from pathlib import Path

from src.plyo import FPS, N_FRAMES, sound_cues

SOURCES = ("Fearless_Funk", "clap", "rubber", "metal", "rumble", "sigh")
PANS = {"motivation": (1.0, 0.49), "discipline": (.75, .75), "obsession": (.49, 1.0)}
CLIPS = {
    "clap": (1, .0, .23, .0, .42),
    "palm": (2, .153, .40, .035, .27),
    "pad": (3, 1.255, 1.55, .04, .36),
    "sigh": (5, .43, 1.6, .075, .42),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    duration = N_FRAMES / FPS
    files = [args.sources / (name + ".mp3") for name in SOURCES]
    if missing := [f.name for f in files if not f.is_file()]:
        parser.error("Missing sources: " + ", ".join(missing))
    cues = list(sound_cues())
    cues += [{"frame": round(t * FPS), "actor": "motivation", "sound": "sigh"}
             for t in (5.28, 26.7)]
    cues.sort(key=lambda event: (event["frame"], event["actor"]))
    groups = defaultdict(list)
    for event in cues:
        groups[event["sound"]].append(event)

    # The published track's lift at source 29.5 s plays at Day 365.
    # Brief gain dips let the audience hear the clap, landing and last sigh.
    music_gain = ("0.39-0.13*clip((t-20)/1.3,0,1)"
                  "-0.06*between(t,5.2,6.5)-0.08*between(t,26.55,29.55)")
    filters = [
        f"[0:a]atrim=start=8.5:end={8.5+duration},asetpts=PTS-STARTPTS,"
        f"volume='{music_gain}':eval=frame,afade=t=in:d=0.18,"
        f"afade=t=out:st={duration-1.1}:d=1.1[music]",
        "[4:a]asplit=3[amb1][amb2][amb3]",
        "[amb1][amb2]acrossfade=d=2[room12]",
        f"[room12][amb3]acrossfade=d=2,atrim=duration={duration},volume=0.17[room]",
    ]
    stems = ["[music]", "[room]"]
    for kind, events in groups.items():
        index, begin, end, preroll, gain = CLIPS[kind]
        taps = "".join(f"[{kind}tap{i}]" for i in range(len(events)))
        filters.append(f"[{index}:a]asplit={len(events)}{taps}")
        for i, event in enumerate(events):
            delay = max(0, round((event["frame"]/FPS - preroll)*1000))
            left, right = PANS[event["actor"]]
            level = gain * (.89 + .055 * (i % 3))
            name = f"[{kind}hit{i}]"
            length = end - begin
            filters.append(f"[{kind}tap{i}]aformat=channel_layouts=mono,atrim=start={begin}:end={end},"
                           f"asetpts=PTS-STARTPTS,afade=t=out:st={length*.58:.4f}:d={length*.42:.4f},"
                           f"volume={level},pan=stereo|c0={left}*c0|c1={right}*c0,"
                           f"adelay={delay}:all=1{name}")
            stems.append(name)
    filters.append("".join(stems) +
                   f"amix=inputs={len(stems)}:duration=first:normalize=0,"
                   "alimiter=limit=0.69:level=disabled:latency=1[out]")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-v", "error", "-y"]
    for file in files:
        command += ["-i", str(file)]
    subprocess.run(command + ["-filter_complex", ";".join(filters), "-map", "[out]",
                              "-ar", "48000", "-c:a", "pcm_s24le", str(args.output)], check=True)
    args.output.with_suffix(".cues.json").write_text(json.dumps(cues, indent=2) + "\n")
    print(f"{len(cues)} recorded sound cues across {duration:.1f} seconds.")


if __name__ == "__main__":
    main()
