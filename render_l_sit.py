"""Native 540×960 picture preview using EP04's Blender atlas and Skia compositor."""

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
from src.ep04_geometry import TOP
from src.l_sit import BAR_Y, DURATION, FLOOR, N_FRAMES, ease, evaluate_frame
from src.motion import CENTRES

WIDTH, HEIGHT = 540, 960


def line(canvas, points, rgb, width, alpha=1):
    canvas.drawPath(line_path(points), paint(rgb, alpha, width))


class Underpass(Renderer):
    def background(self, day):
        if day in self.backgrounds:
            return self.backgrounds[day]
        surface = skia.Surface(WIDTH, HEIGHT)
        canvas = surface.getCanvas()
        canvas.scale(.5, .5)
        canvas.clear(rgba((6, 6, 8)))
        grade = {1: (40, 51, 67), 30: (41, 49, 60),
                 100: (36, 53, 63), 365: (60, 56, 68)}[day]
        self.radial(canvas, 557, 1246, 670, grade, .78)
        # Receding concrete piers and bridge deck. The vanishing point stays
        # below the labels so the top remains readable through the transitions.
        gradient(canvas, (0, 1360, 1080, 560),
                 [(26, 30, 37), (18, 21, 27), (5, 6, 8)], [0, .32, 1])
        for x, width, shade in ((76, 151, 25), (402, 75, 29),
                                 (672, 74, 29), (1006, 145, 26)):
            pier = [(x - width / 2, 1013), (x + width / 2, 1013),
                    (x + width * .38, 1435), (x - width * .39, 1435)]
            path = line_path(pier + [pier[0]])
            canvas.drawPath(path, paint((shade, shade + 3, shade + 9)))
            line(canvas, (pier[1], pier[2]), (68, 67, 79), 2, .25)
        deck = [(0, 906), (530, 1093), (1080, 912), (1080, 991),
                (530, 1138), (0, 991), (0, 906)]
        canvas.drawPath(line_path(deck), paint((12, 15, 21)))
        line(canvas, [(0, 991), (530, 1138), (1080, 991)], (65, 68, 80), 3, .4)
        for x in (97, 973):
            self.radial(canvas, x, 1142, 290, (155, 94, 44), .21 if day != 365 else .31)
            self.radial(canvas, x, 1102, 55, (171, 97, 39), .30)
            line(canvas, [(x - 10, 1100), (x + 10, 1100)], (184, 133, 82), 4, .67)
        for x in (-200, 178, 540, 900, 1280):
            line(canvas, [(540 + (x - 540) * .36, 1400), (x, 1920)], (59, 66, 80), 2, .22)
        line(canvas, [(0, FLOOR + 3), (1080, FLOOR + 3)], (72, 75, 88), 2, .32)
        for center in CENTRES.values():
            x = center - 38
            canvas.drawOval(skia.Rect.MakeLTRB(x - 72, FLOOR - 15, x + 92, FLOOR + 20),
                            paint((4, 6, 10), .54, blur=9))
            for off in (-51, 47):
                p = [(x + off, BAR_Y), (x + off, FLOOR - 2)]
                line(canvas, p, (47, 53, 63), 13)
                line(canvas, [(x + off - 16, FLOOR - 2), (x + off + 16, FLOOR - 2)],
                     (64, 67, 77), 7)
            line(canvas, [(x - 55, BAR_Y), (x + 51, BAR_Y)], (69, 73, 85), 12)
            line(canvas, [(x - 55, BAR_Y - 4), (x + 51, BAR_Y - 4)], (125, 123, 130), 2)
        self.backgrounds[day] = surface.makeImageSnapshot()
        return self.backgrounds[day]

    def draw(self, n, layer, output):
        f = evaluate_frame(n)
        time = f["time"]
        surface = skia.Surface(WIDTH, HEIGHT)
        canvas = surface.getCanvas()
        canvas.drawImage(self.background(f["day"]), 0, 0)
        arr = np.asarray(layer)
        glow = Image.new("RGBA", layer.size, (221, 225, 242, 0))
        glow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(4)).point(
            lambda value: round(value * .12)))
        for pixels in (np.asarray(glow), arr):
            image = skia.Image.fromarray(pixels, colorType=skia.ColorType.kRGBA_8888_ColorType,
                                         alphaType=skia.AlphaType.kUnpremul_AlphaType)
            canvas.drawImage(image, 0, TOP / 2)
        canvas.scale(.5, .5)
        self.text(canvas, "WILLFORGE", 540, 111, 25, tracking=8, target_width=258,
                  color=(184, 187, 192), glow=0)
        width = {1: 310, 30: 400, 100: 475, 365: 478}[f["day"]]
        self.text(canvas, f'DAY {f["day"]}', 540, 204, 96, tracking=18,
                  target_width=width, glow=10)
        for (name, x), width, label in zip(CENTRES.items(), (243, 231, 226), f["labels"]):
            red = name == "obsession"
            self.text(canvas, name.upper(), x, 387, 33, tracking=5, target_width=width,
                      color=(177, 42, 52) if red else (228, 229, 231), glow=5)
            self.text(canvas, f["count"][name], x, 440, 60, tracking=3.5,
                      color=(236, 197, 201) if red else (233, 233, 233), glow=6)
            self.text(canvas, label, x, 527, 24, tracking=2.7,
                      color=(193, 70, 82) if red else (154, 158, 164), glow=2)
        cue = "HOLD FOR FIVE." if time < 1.6 else "FIVE SECONDS." if 20.75 <= time else ""
        if cue:
            start, end = (0., 1.6) if time < 1.6 else (20.75, DURATION + .5)
            alpha = min(ease((time - start) / .16), ease((end - time) / .18))
            self.text(canvas, cue, 540, 720, 50, tracking=4, max_width=750, alpha=alpha, glow=7)
        surface.makeImageSnapshot().save(str(output / f"{n:06d}.png"), skia.kPNG)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", help="Comma-separated global proof frames")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=N_FRAMES)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    frames = list(map(int, args.frames.split(","))) if args.frames else list(range(args.start, args.end))
    if not frames or min(frames) < 0 or max(frames) >= N_FRAMES:
        parser.error("Frame range outside timeline")
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="atlas-", dir=args.output) as directory:
        subprocess.run([
            "blender", "-b", "-t", "4", "--python-exit-code", "1", "--python",
            "tools/ep04_blender.py", "--", "--profile", "l-sit", "--half",
            "--frames", ",".join(map(str, frames)), "--out", directory,
        ], check=True)
        receipt = json.loads((Path(directory) / "atlas.json").read_text())
        assert [item["frame"] for item in receipt["frames"]] == frames
        assert receipt["engine"] == "CYCLES" and receipt["samples"] == 4
        assert receipt["width"] == WIDTH
        renderer = Underpass()
        current = None
        for item in receipt["frames"]:
            if item["atlas"] != current:
                current = item["atlas"]
                with Image.open(Path(directory) / current) as atlas:
                    pixels = atlas.convert("RGBA")
            layer = pixels.crop(item["box"])
            assert layer.getchannel("A").getbbox()
            renderer.draw(item["frame"], layer, args.output)
        shutil.copy2(Path(directory) / "atlas.json", args.output / "blender_receipt.json")


if __name__ == "__main__":
    main()
