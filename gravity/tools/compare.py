"""Source-indexed still/clip evidence; never adjusts timing to hide differences."""
import argparse
import hashlib
import json
import subprocess
from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat


def call(args):
    subprocess.run([str(a) for a in args], check=True)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def still(source, native, frame, out, fps=30):
    out.mkdir(parents=True, exist_ok=True)
    ref = out / f"REFERENCE_F{frame:06d}.png"
    if not ref.exists():
        call(["ffmpeg", "-v", "error", "-nostdin", "-i", source,
              "-vf", f"select=eq(n\\,{frame})", "-frames:v", "1", "-fps_mode", "vfr", ref])
    a, b = Image.open(ref).convert("RGB"), Image.open(native).convert("RGB")
    if a.size != b.size:
        raise ValueError(f"Native size mismatch {a.size} vs {b.size}; no resizing permitted")
    w, h = a.size
    board = Image.new("RGB", (2*w, h+72), "#111624")
    board.paste(a, (0,72)); board.paste(b, (w,72))
    d=ImageDraw.Draw(board)
    try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 27)
    except OSError: font=ImageFont.load_default()
    d.text((24,20),f"REFERENCE | frame {frame} | {frame/fps:.6f} s",font=font,fill="white")
    d.text((w+24,20),f"NATIVE BLENDER | same frame | NOT FINAL",font=font,fill="white")
    target=out/f"COMPARE_F{frame:06d}.png"; board.save(target)
    delta=ImageChops.difference(a,b)
    rec={"reference_frame_zero_based":frame,"timestamp_rational":str(Fraction(frame,fps)),
         "fps":fps,"size":list(a.size),"native_file":str(native),"native_sha256":digest(native),
         "reference_frame_sha256":digest(ref),"comparison_sha256":digest(target),
         "mean_absolute_rgb_difference_0_255":ImageStat.Stat(delta).mean,
         "status":"NOT_REVIEWED","note":"Metric is a diagnostic, never visual approval. No temporal shift or rescale."}
    (out/f"COMPARE_F{frame:06d}.json").write_text(json.dumps(rec,indent=2)+"\n")
    print(target)


def clip(source, native, start_frame, count, out, fps=30):
    # Trim by decoded source frame number, not a best-fit time offset.
    vf=(f"[0:v]trim=start_frame={start_frame}:end_frame={start_frame+count},setpts=PTS-STARTPTS,"
        f"drawtext=text='REFERENCE':x=20:y=20:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.6[a];"
        f"[1:v]trim=start_frame=0:end_frame={count},setpts=PTS-STARTPTS,"
        f"drawtext=text='NATIVE BLENDER - NOT FINAL':x=20:y=20:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.6[b];"
        "[a][b]hstack=inputs=2[v]")
    call(["ffmpeg","-v","error","-nostdin","-y","-i",source,"-i",native,"-filter_complex",vf,
          "-map","[v]","-an","-r",str(fps),"-frames:v",str(count),"-c:v","libx264","-crf","16",
          "-pix_fmt","yuv420p","-movflags","+faststart",out])
    receipt={"source_start_frame":start_frame,"frame_count":count,"fps":fps,"temporal_shift_frames":0,
             "comparison_sha256":digest(out),"audio":"omitted in motion QA comparison","status":"NOT_REVIEWED"}
    out.with_suffix(".json").write_text(json.dumps(receipt,indent=2)+"\n")


if __name__ == "__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--source",type=Path,required=True)
    ap.add_argument("--native",type=Path,required=True);ap.add_argument("--frame",type=int,required=True)
    ap.add_argument("--out",type=Path,required=True);ap.add_argument("--clip-count",type=int,default=0)
    a=ap.parse_args()
    if a.clip_count: clip(a.source,a.native,a.frame,a.clip_count,a.out)
    else: still(a.source,a.native,a.frame,a.out)
