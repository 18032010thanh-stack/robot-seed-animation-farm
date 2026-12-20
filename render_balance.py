"""Render native portrait frames with the EP04 Blender atlas and compositor."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import skia
from PIL import Image, ImageFilter

from render import Renderer, line_path, paint, rgba
from rooftop_ep03_r07 import gradient
from src.balance import DECKS, FLOOR, FPS, GAPS, N_FRAMES, SPAN, STILLS, evaluate_frame
from src.ep04_geometry import TOP
from src.motion import CENTRES, smooth

WIDTH, HEIGHT = 540, 960
LABELS = {
    1: ("FIRST STEP", "LOW BEAM", "FAST STEPS"),
    30: ("LEFT", "RAISED BEAM", "QUICK FEET"),
    100: ("LEFT", "FIRST GAP", "QUICK CROSSING"),
    365: ("LEFT", "WIDE GAP", "WIDE GAP"),
}


def line(canvas, points, rgb, width, alpha=1):
    canvas.drawPath(line_path(points), paint(rgb, alpha, width))


def shape(canvas, points, rgb, alpha=1):
    canvas.drawPath(line_path(points + [points[0]]), paint(rgb, alpha))


def rect(canvas, bounds, color, alpha=1):
    canvas.drawRect(skia.Rect.MakeLTRB(*bounds), paint(color, alpha))


class FreightDepot(Renderer):
    def background(self, day):
        if day in self.backgrounds:
            return self.backgrounds[day]
        surface = skia.Surface(WIDTH, HEIGHT)
        c = surface.getCanvas()
        c.scale(.5, .5)
        c.clear(rgba((6, 6, 7)))
        grade = {1: (28, 34, 40), 30: (27, 34, 44),
                 100: (29, 40, 47), 365: (39, 42, 49)}[day]
        gradient(c, (0, 1475, 1080, 650), [(18, 20, 25), (13, 16, 21), (6, 6, 7)], [0, .48, 1])
        self.radial(c, 540, 1320, 622, grade, .82)
        # Flat architectural planes cross behind the action and keep the UI in a dark field.
        for x in (18, 365, 715, 1062):
            rect(c, (x - 12, 825, x + 12, 1503), (12, 15, 19))
            line(c, [(x + 11, 859), (x + 11, 1490)], (54, 57, 65), 2, .49)
        for left in (48, 398, 748):
            right = left + 282
            shape(c, [(left, 1100), (left + 32, 1042), (right - 32, 1042),
                      (right, 1100), (right, 1430), (left, 1430)], (15, 19, 25))
            for y in (1140, 1204, 1268, 1332, 1396):
                line(c, [(left + 5, y), (right - 5, y)], (45, 49, 59), 2, .37)
            line(c, [(left, 1430), (left, 1100), (left + 32, 1042),
                     (right - 32, 1042), (right, 1100), (right, 1430)],
                 (55, 60, 70), 4, .51)
        for x in (180, 540, 900):
            self.radial(c, x, 1075, 171, (137, 91, 47), .28)
            line(c, [(x, 884), (x, 1053)], (78, 73, 67), 2, .42)
            rect(c, (x - 19, 1053, x + 19, 1063), (45, 42, 41))
            rect(c, (x - 14, 1063, x + 14, 1067), (172, 137, 91), .9)
        # Floor, rail lines and cross ties recede under the landing decks.
        gradient(c, (0, 1510, 1080, 1830), [(31, 33, 39), (17, 20, 26), (6, 6, 7)], [0, .42, 1])
        for x in (-116, 198, 882, 1196):
            line(c, [(540 + (x - 540) * .56, 1514), (x, 1782)], (71, 74, 77), 3, .38)
        for y in (1585, 1619, 1669, 1738):
            line(c, [(0, y), (1080, y)], (56, 59, 64), 4, .22)
        self.backgrounds[day] = surface.makeImageSnapshot()
        return self.backgrounds[day]

    def beam(self, c, center, day, complete):
        y = DECKS[day]
        intervals = ((SPAN[0], GAPS[day][0]), (GAPS[day][1], SPAN[1])) if day in GAPS else (SPAN,)
        for i, (start, end) in enumerate(intervals):
            left, right = center + start, center + end
            for x in (left + 15, right - 15):
                rect(c, (x - 5, y + 11, x + 5, FLOOR), (40, 43, 51))
                rect(c, (x - 15, FLOOR - 3, x + 15, FLOOR + 1), (55, 56, 63))
            shape(c, [(left, y), (right, y), (right + 5, y + 5),
                      (left + 5, y + 5)], (114, 104, 88))
            rect(c, (left + 5, y + 5, right + 5, y + 16), (52, 51, 53))
            line(c, [(left + 6, y + 15), (right + 4, y + 15)], (85, 77, 66), 1)
            if i == len(intervals) - 1:
                x = right - 12
                if complete:
                    self.radial(c, x, y + 9, 75, (170, 116, 51), .36)
                rect(c, (x - 8, y + 7, x + 8, y + 11),
                     (243, 189, 109) if complete else (92, 72, 48))

    def draw(self, n, layer, output):
        f = evaluate_frame(n)
        day, phase, local = f["day"], f["phase"], f["local"]
        surface = skia.Surface(WIDTH, HEIGHT)
        c = surface.getCanvas()
        c.drawImage(self.background(day), 0, 0)
        c.save()
        c.scale(.5, .5)
        for name, center in CENTRES.items():
            self.beam(c, center, day, f["counts"][name] == 4)
        for a in f["actors"]:
            for contact in a["contacts"]:
                x, y = a["points"][contact]
                c.drawOval(skia.Rect.MakeLTRB(x - 16, y + 9, x + 16, y + 17),
                           paint((8, 8, 11), .57, blur=2))
        c.restore()

        glow = Image.new("RGBA", layer.size, (220, 228, 243, 0))
        glow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(4)).point(
            lambda value: round(value * .12)))
        for overlay in (glow, layer):
            c.drawImage(skia.Image.fromarray(np.asarray(overlay),
                                            colorType=skia.ColorType.kRGBA_8888_ColorType,
                                            alphaType=skia.AlphaType.kUnpremul_AlphaType), 0, TOP / 2)

        c.scale(.5, .5)
        self.text(c, "WILLFORGE", 540, 111, 25, tracking=8, target_width=258,
                  color=(184, 187, 192), glow=0)
        self.text(c, f"DAY {day}", 540, 204, 96, tracking=18,
                  target_width={1: 310, 30: 400, 100: 475, 365: 478}[day], glow=10)
        for (name, x), width, label in zip(CENTRES.items(), (243, 231, 226), LABELS[day]):
            red = name == "obsession"
            self.text(c, name.upper(), x, 387, 33, tracking=5, target_width=width,
                      color=(177, 42, 52) if red else (228, 229, 231), glow=5)
            self.text(c, str(f["counts"][name]), x, 440, 60, tracking=3.5,
                      color=(236, 197, 201) if red else (233, 233, 233), glow=6)
            self.text(c, label, x, 527, 24, tracking=2.7, max_width=262,
                      color=(193, 70, 82) if red else (154, 158, 164), glow=2)

        cue = ""
        if phase == 0:
            cue = "CROSS THE GAP."
        elif day == 1 and local < 1.35:
            cue = "SAME CHALLENGE."
        elif day == 365 and local > 4.3:
            cue = "FIND YOUR BALANCE."
        if cue:
            alpha = smooth((local - 4.3) / .35) if phase == 4 else 1.
            self.text(c, cue, 540, 704, 44, tracking=4, max_width=740, glow=5, alpha=alpha)
        surface.makeImageSnapshot().save(str(output / f"{n:06d}.png"), skia.kPNG)


def main():
    parser = argparse.ArgumentParser()
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--stills", action="store_true")
    selection.add_argument("--range", nargs=2, type=int, metavar=("FIRST", "END"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    frames = [frame for frame, _ in STILLS] if args.stills else list(range(*args.range))
    if not frames or min(frames) < 0 or max(frames) >= N_FRAMES:
        parser.error("Frame range outside timeline")
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="atlas-", dir=args.output) as directory:
        subprocess.run([
            "blender", "-b", "-t", "4", "--python-exit-code", "1", "--python",
            "tools/ep04_blender.py", "--", "--profile", "balance", "--half",
            "--frames", ",".join(map(str, frames)), "--out", directory,
        ], check=True)
        receipt = json.loads((Path(directory) / "atlas.json").read_text())
        assert [item["frame"] for item in receipt["frames"]] == frames
        assert receipt["engine"] == "CYCLES" and receipt["samples"] == 4 and receipt["width"] == WIDTH
        renderer = FreightDepot()
        current = None
        for item in receipt["frames"]:
            if item["atlas"] != current:
                current = item["atlas"]
                with Image.open(Path(directory) / current) as atlas:
                    pixels = atlas.convert("RGBA")
            layer = pixels.crop(item["box"])
            assert layer.getchannel("A").getbbox(), item["frame"]
            renderer.draw(item["frame"], layer, args.output)
        shutil.copy2(Path(directory) / "atlas.json", args.output / "blender_receipt.json")
    if args.stills:
        (args.output / "frames.json").write_text(json.dumps([
            {"image": i, "frame": n, "seconds": n / FPS, "caption": caption}
            for i, (n, caption) in enumerate(STILLS, 1)
        ], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
