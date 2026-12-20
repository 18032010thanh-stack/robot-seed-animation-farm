"""Edit recorded audio to the exact WILLFORGE Balance foot contacts."""

import argparse
import json
import subprocess
from pathlib import Path

from src.balance import DECKS, FPS, N_FRAMES, SOLE, evaluate_frame

DURATION = N_FRAMES / FPS
WOOD_TRANSIENTS = (.53, 1.56, 2.56, 3.51, 4.57, 5.92)
METAL_TRANSIENTS = (1.30, 5.42, 8.80)
PAN = {"motivation": ".96*c0|.55*c0", "discipline": ".78*c0|.78*c0",
       "obsession": ".55*c0|.96*c0"}


def footfalls():
    previous = {}
    phase = None
    for n in range(N_FRAMES):
        f = evaluate_frame(n)
        if f["phase"] != phase:
            previous = {}
            phase = f["phase"]
        for actor in f["actors"]:
            name = actor["name"]
            contacts = set(actor["contacts"])
            if name in previous:
                planted, count = previous[name]
                for foot in sorted(contacts - planted):
                    on_beam = abs(actor["points"][foot][1] + SOLE - DECKS[f["day"]]) < .01
                    yield {"frame": n, "actor": name, "foot": foot,
                           "surface": "wood" if on_beam else "floor",
                           "finish_accent": f["day"] >= 30 and count == 3 and actor["count"] == 4}
            previous[name] = contacts, actor["count"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    files = tuple(args.sources / name for name in ("Fearless_Funk.mp3", "wood.mp3", "metal.mp3", "rumble.mp3"))
    if missing := [str(path) for path in files if not path.is_file()]:
        parser.error("Missing recorded sources: " + ", ".join(missing))

    cues = list(footfalls())
    wood = [c for c in cues if c["surface"] == "wood"]
    metal = [c for c in cues if c["surface"] == "floor" or c["finish_accent"]]
    filters = [
        "[0:a]atrim=start=13.5:end=37.5,asetpts=PTS-STARTPTS,"
        "volume='0.37-0.15*clip((t-14.5)/1.5,0,1)':eval=frame,"
        "afade=t=in:d=0.18,afade=t=out:st=23:d=1[music]",
        "[3:a]asplit=2[room1][room2]",
        "[room1][room2]acrossfade=d=2,atrim=duration=24,volume=.18,"
        "afade=t=in:d=0.25,afade=t=out:st=23:d=1[room]",
    ]
    mixed = ["[music]", "[room]"]
    for input_index, events, gain, transients in ((1, wood, .40, WOOD_TRANSIENTS),
                                                  (2, metal, .26, METAL_TRANSIENTS)):
        taps = [f"[tap{input_index}_{i}]" for i in range(len(events))]
        filters.append(f"[{input_index}:a]asplit={len(events)}" + "".join(taps))
        for i, (event, tap) in enumerate(zip(events, taps)):
            onset = transients[i % len(transients)]
            delay = max(0, round((event["frame"] / FPS - .035) * 1000))
            left, right = PAN[event["actor"]].split("|")
            tag = f"[land{input_index}_{i}]"
            filters.append(
                f"{tap}aformat=channel_layouts=mono,atrim=start={onset-.035:.3f}:end={onset+.22:.3f},"
                f"asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st=0.15:d=0.105,"
                f"volume={gain},pan=stereo|c0={left}|c1={right},adelay={delay}:all=1{tag}"
            )
            mixed.append(tag)
    filters.append("".join(mixed) + f"amix=inputs={len(mixed)}:duration=first:normalize=0,"
                   "alimiter=limit=0.72:level=disabled:latency=1[out]")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-v", "error", "-y"]
    for path in files:
        command += ["-i", str(path)]
    subprocess.run(command + ["-filter_complex", ";".join(filters), "-map", "[out]",
                              "-ar", "48000", "-c:a", "pcm_s24le", str(args.output)], check=True)
    args.output.with_suffix(".cues.json").write_text(json.dumps(cues, indent=2) + "\n")
    print(f"Mixed {len(cues)} timed contacts from recorded audio.")


if __name__ == "__main__":
    main()
