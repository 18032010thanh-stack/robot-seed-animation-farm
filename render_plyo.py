"""Render the EP04-style Plyo episode at either native portrait size."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import skia
from PIL import Image, ImageFilter

from render import Renderer, paint, rgba
from render_balance import line, rect, shape
from rooftop_ep03_r07 import gradient
from src.ep04_geometry import TOP
from src.motion import CENTRES, smooth
from src.plyo import FPS, GROUND, HEIGHTS, N_FRAMES, PAD_HALF, RACK_X, STILLS, SX, evaluate_frame

RACKS = {1: (None, None, None), 30: (None, "low", "high"),
         100: (None, "mid", "high"), 365: ("low", "mid", "high")}
GAINS = {"low": 1, "mid": 2, "high": 3}


class TrainingHall(Renderer):
    def __init__(self, width):
        super().__init__()
        self.width = width
        self.height = width * 16 // 9
        self.density = width / 1080

    def background(self, day):
        if day in self.backgrounds:
            return self.backgrounds[day]
        surface = skia.Surface(self.width, self.height)
        c = surface.getCanvas()
        c.scale(self.density, self.density)
        c.clear(rgba((6, 6, 7)))
        grade = {1: (37, 41, 43), 30: (36, 41, 50), 100: (27, 43, 48), 365: (44, 44, 49)}[day]
        gradient(c, (0, 1549, 1080, 678), [(14, 16, 21), (13, 15, 18), (6, 6, 7)], [0, .52, 1])
        self.radial(c, 540, 1317, 566, grade, .96)
        # Ribbed training wall, cable runs and three practical lights.
        for x in (3, 350, 716, 1067):
            rect(c, (x - 8, 906, x + 9, 1523), (20, 23, 28))
            line(c, [(x + 8, 952), (x + 8, 1519)], (54, 57, 65), 2, .52)
        for c_x in CENTRES.values():
            left, right = c_x - 137, c_x + 132
            rect(c, (left, 1119, right, 1484), (19, 23, 28), .74)
            for x in range(int(left + 12), int(right - 4), 21):
                line(c, [(x, 1120), (x, 1480)], (42, 46, 51), 2, .61)
            line(c, [(left, 1119), (right, 1119), (right, 1484), (left, 1484), (left, 1119)],
                 (59, 60, 66), 3, .58)
            self.radial(c, c_x + 15, 1120, 218, (145, 95, 37), .22 if day != 365 else .31)
            line(c, [(c_x + 15, 891), (c_x + 15, 1058)], (53, 49, 46), 2, .7)
            rect(c, (c_x - 12, 1064, c_x + 42, 1073), (50, 47, 46))
            rect(c, (c_x - 8, 1073, c_x + 38, 1077), (199, 156, 100), .88)
            self.radial(c, c_x + 15, 1511, 197, (111, 72, 40), .11)
        gradient(c, (0, GROUND, 1080, 1860), [(27, 28, 32), (15, 17, 22), (6, 6, 7)], [0, .44, 1])
        for i, x in enumerate(CENTRES.values()):
            shade = (44, 50, 54) if i != 2 else (59, 42, 46)
            shape(c, [(x-145, GROUND), (x+150, GROUND),
                      (x+164, GROUND+42), (x-154, GROUND+42)], (34, 36, 41))
            line(c, [(x-154, GROUND+42), (x+164, GROUND+42)], shade, 2, .78)
        for x in (10, 352, 717, 1066):
            line(c, [(x, GROUND+15), (540+(x-540)*1.3, 1780)], (73, 74, 81), 2, .18)
        c.drawOval(skia.Rect.MakeLTRB(40, GROUND+5, 1045, GROUND+26), paint((6, 6, 8), .37, blur=9))
        self.backgrounds[day] = surface.makeImageSnapshot()
        return self.backgrounds[day]

    def rack(self, c, center, level, actor):
        x = center + RACK_X*SX
        height = HEIGHTS[level]
        y = GROUND - height
        edge = PAD_HALF * SX
        lit = actor is not None and actor["success"] == level
        press = 1 if actor and actor["surface"] == level else 0
        glow = (186, 126, 54) if lit else (79, 60, 41)
        c.drawOval(skia.Rect.MakeLTRB(x-28, GROUND-3, x+34, GROUND+10), paint((2, 4, 7), .63, blur=5))
        for offset in (-edge*.7, edge*.7):
            rect(c, (x+offset-4, y+8, x+offset+4, GROUND), (57, 61, 69))
            rect(c, (x+offset-8, GROUND-3, x+offset+8, GROUND+1), (71, 71, 77))
        shape(c, [(x-edge, y+press), (x+edge, y+press), (x+edge+6, y+5+press),
                  (x-edge+6, y+5+press)], (114, 110, 105))
        rect(c, (x-edge+6, y+5+press, x+edge+6, y+14+press), (65, 61, 60))
        for led in (x-7, x+13):
            if lit:
                self.radial(c, led, y+10, 40, glow, .29)
            rect(c, (led-2, y+8, led+2, y+11), (235, 178, 91) if lit else glow)

    def draw(self, n, layer, output):
        f = evaluate_frame(n)
        phase, day, t = f["phase"], f["day"], f["local"]
        surface = skia.Surface(self.width, self.height)
        c = surface.getCanvas()
        c.drawImage(self.background(day), 0, 0)
        c.save()
        c.scale(self.density, self.density)
        actors = {a["name"]: a for a in f["actors"]}
        for (name, center), level in zip(CENTRES.items(), RACKS[day]):
            if level:
                self.rack(c, center, level, actors.get(name))
        for a in f["actors"]:
            floor = GROUND if a["surface"] == "floor" else GROUND - HEIGHTS.get(a["surface"], 0)
            for contact in a["contacts"]:
                x, _ = a["points"][contact]
                c.drawOval(skia.Rect.MakeLTRB(x-12, floor-2, x+16, floor+4),
                           paint((6, 7, 9), .62, blur=3))
        c.restore()

        glow = Image.new("RGBA", layer.size, (220, 227, 244, 0))
        glow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(7*self.density)).point(
            lambda value: int(value*.15)))
        for overlay in (glow, layer):
            image = skia.Image.fromarray(np.asarray(overlay), colorType=skia.ColorType.kRGBA_8888_ColorType,
                                         alphaType=skia.AlphaType.kUnpremul_AlphaType)
            c.drawImage(image, 0, TOP*self.density)

        c.scale(self.density, self.density)
        self.text(c, "WILLFORGE", 540, 111, 25, tracking=8, target_width=258,
                  color=(184, 187, 192), glow=0)
        self.text(c, f"DAY {day}", 540, 204, 96, tracking=18,
                  target_width={1: 310, 30: 400, 100: 475, 365: 478}[day], glow=10)
        levels = RACKS[day]
        for index, ((name, x), width, rack) in enumerate(zip(CENTRES.items(), (243, 231, 226), levels)):
            red = name == "obsession"
            self.text(c, name.upper(), x, 387, 33, tracking=5, target_width=width,
                      color=(177, 42, 52) if red else (228, 229, 231), glow=5)
            self.text(c, f'{f["counts"][name]:,}', x, 440, 60, tracking=3.5, max_width=252,
                      color=(236, 197, 201) if red else (233, 233, 233), glow=6)
            if index == 0:
                label = "MISSED SESSION" if day == 100 else actors.get(name, {}).get("state", "LEFT")
            else:
                label = f"LEVEL {GAINS[rack]}" if rack else "FLOOR START"
            self.text(c, label, x, 527, 24, tracking=2.7, max_width=266,
                      color=(193, 70, 82) if red else (154, 158, 164), glow=2)
        if phase == 0:
            self.text(c, "CATCH THE LANDING.", 540, 724, 46, tracking=4, max_width=730, glow=5)
        elif phase == 1 and 3.1 < t < 4.9:
            alpha = smooth((t-3.1)/.19) * smooth((4.9-t)/.19)
            self.text(c, "I'LL DO IT TOMORROW.", 186, 827, 27, tracking=2.4,
                      max_width=307, glow=4, alpha=alpha)
        surface.makeImageSnapshot().save(str(output / f"{n:06d}.png"), skia.kPNG)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--stills", action="store_true")
    group.add_argument("--range", nargs=2, type=int, metavar=("FIRST", "END"))
    parser.add_argument("--width", choices=(540, 1080), default=540, type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    frames = [n for n, _ in STILLS] if args.stills else list(range(*args.range))
    if not frames or min(frames) < 0 or max(frames) >= N_FRAMES:
        parser.error("Frame range outside timeline")
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="atlas-", dir=args.output) as directory:
        profile = ["--half"] if args.width == 540 else []
        subprocess.run(["blender", "-b", "-t", "4", "--python-exit-code", "1", "--python",
                        "tools/ep04_blender.py", "--", "--profile", "plyo", *profile,
                        "--frames", ",".join(map(str, frames)), "--out", directory], check=True)
        receipt = json.loads((Path(directory) / "atlas.json").read_text())
        assert [row["frame"] for row in receipt["frames"]] == frames
        assert receipt["engine"] == "CYCLES" and receipt["width"] == args.width
        renderer = TrainingHall(args.width)
        current = None
        for row in receipt["frames"]:
            if row["atlas"] != current:
                current = row["atlas"]
                with Image.open(Path(directory) / current) as page:
                    atlas = page.convert("RGBA")
            renderer.draw(row["frame"], atlas.crop(row["box"]), args.output)
        shutil.copy2(Path(directory) / "atlas.json", args.output / "blender_receipt.json")
    if args.stills:
        (args.output / "frames.json").write_text(json.dumps([
            {"frame": n, "seconds": n/FPS, "caption": caption} for n, caption in STILLS
        ], ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
