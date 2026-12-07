# Did the camera, the device or the light change between two photos? Compares what lies outside the screen,
# which should be identical. argv: ref.jpg test.jpg [x0,y0,x1,y1]
# The box is the screen as fractions of the photo (default .15,.08,.85,.92); keep the device's bezel and the desk
# outside it in view. Prints the shift in camera pixels and the change in light there; exits 1 above --max-shift.
#
# Why: ghost.py and stripes2.py divide a photo by a reference photo. A camera nudged by one pixel, or an exposure
# that followed what the screen showed, reads as ghost. A plain difference cannot tell a move from sensor noise,
# so this searches for the shift that lays the two photos on top of each other, each box's mean taken out first.
# Ported from cam.py's scene_shift in Witch Reader's gray lab (tools/murphy-gray-lab).
import argparse
import statistics
from PIL import Image, ImageChops, ImageStat


def shift(reference, image, boxes, reach=2, step=0.25):
    """(dx, dy) that lays `image` best onto `reference` inside the boxes, and how much lighter `image` is there."""
    pad = reach + 1
    pieces, light = [], []
    for x0, y0, x1, y1 in boxes:
        core = (pad, pad, x1 - x0 - pad, y1 - y0 - pad)
        ref, moving = reference.crop((x0, y0, x1, y1)), image.crop((x0, y0, x1, y1))
        offset = ImageStat.Stat(ref.crop(core)).mean[0] - ImageStat.Stat(moving.crop(core)).mean[0]
        light.append((-offset, ImageStat.Stat(ref.crop(core)).mean[0]))
        moving = moving.point(lambda v, o=offset: max(0, min(255, round(v + o))))
        pieces.append((ref.crop(core), moving, core))
    best = None
    shifts = [i * step for i in range(-round(reach / step), round(reach / step) + 1)]
    for dy in shifts:
        for dx in shifts:
            error = 0.0
            for ref, moving, core in pieces:
                moved = moving.transform(moving.size, Image.Transform.AFFINE, (1, 0, dx, 0, 1, dy), Image.Resampling.BILINEAR)
                error += ImageStat.Stat(ImageChops.difference(ref, moved.crop(core))).mean[0]
            if best is None or error < best[0]:
                best = (error, dx, dy)
    change = statistics.mean(d for d, _ in light) / max(1.0, statistics.mean(m for _, m in light))
    return best[1], best[2], change


def outside(size, screen, pad):
    w, h = size
    x0, y0, x1, y1 = round(screen[0] * w), round(screen[1] * h), round(screen[2] * w), round(screen[3] * h)
    boxes = [(0, 0, w, y0), (0, y0, x0, y1), (x1, y0, w, y1), (0, y1, w, h)]
    return [b for b in boxes if b[2] - b[0] > 4 * pad and b[3] - b[1] > 4 * pad]


def main():
    ap = argparse.ArgumentParser(description="Did the scene move or the light change between two photos?")
    ap.add_argument("reference")
    ap.add_argument("photo")
    ap.add_argument("screen", nargs="?", default=".15,.08,.85,.92", help="x0,y0,x1,y1 as fractions of the photo")
    ap.add_argument("--max-shift", type=float, default=2.0, help="camera pixels (full size) that count as moved")
    ap.add_argument("--reduce", type=int, default=4, help="search a 1/N copy: a 3264 px photo is slow pixel by pixel")
    args = ap.parse_args()
    one, two = Image.open(args.reference).convert("L"), Image.open(args.photo).convert("L")
    if one.size != two.size:
        raise SystemExit(f"different sizes: {one.size} and {two.size} (zoom or mode changed)")
    if args.reduce > 1:
        one, two = one.reduce(args.reduce), two.reduce(args.reduce)
    boxes = outside(one.size, [float(v) for v in args.screen.split(",")], 3)
    if not boxes:
        raise SystemExit("nothing of the scene lies outside the screen box: zoom out or give a smaller box")
    dx, dy, change = shift(one, two, boxes)
    dx, dy = dx * args.reduce, dy * args.reduce
    moved = (dx * dx + dy * dy) ** 0.5 > args.max_shift
    print(f"shift dx {dx:+.1f} dy {dy:+.1f} camera px, light {100 * change:+.1f} % outside the screen: "
          f"{'MOVED' if moved else 'still'}")
    return 1 if moved else 0


if __name__ == "__main__":
    raise SystemExit(main())
