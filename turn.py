# Film analysis of a recorded transition: when the screen started and stopped changing, whether it flashed, and a
# contact sheet of the frames that changed. argv: folder out.png [--box x0,y0,x1,y1] [--threshold T]
# The region is the pixels that changed during the film, so the framing, zoom and rotation do not matter; --box
# (fractions of the frame) measures a fixed region instead, e.g. .18,.17,.82,.78 for the old text-area box.
# The noise floor comes from the last frames, where the screen has settled: a film from `record` starts as the
# command goes out, so it may hold no frame at rest before the change.
import argparse, glob, os
from PIL import Image, ImageChops, ImageStat, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("folder"); ap.add_argument("out")
ap.add_argument("--box", help="x0,y0,x1,y1 as fractions of the frame, instead of the pixels that changed")
ap.add_argument("--threshold", type=float, help="mean difference that counts as changing (default: from the noise)")
ap.add_argument("--swing", type=int, default=24, help="level swing that puts a pixel in the changed region")
args = ap.parse_args()
files = sorted(glob.glob(os.path.join(args.folder, "*.jpg")))
ims = [Image.open(f).convert("L") for f in files]
t = [int(os.path.basename(f).split("-")[1][:6]) for f in files]
W, H = ims[0].size
if args.box:
    fx0, fy0, fx1, fy1 = (float(v) for v in args.box.split(","))
    ims = [im.crop((int(W * fx0), int(H * fy0), int(W * fx1), int(H * fy1))) for im in ims]
    mask = Image.new("L", ims[0].size, 255)
else:
    lo, hi = ims[0], ims[0]
    for im in ims[1:]:
        lo, hi = ImageChops.darker(lo, im), ImageChops.lighter(hi, im)
    mask = ImageChops.subtract(hi, lo).point(lambda v: 255 if v > args.swing else 0)
area = ImageStat.Stat(mask).mean[0] / 255
if area < 0.001:
    raise SystemExit("nothing changed during the film (give --box to measure a region anyway)")
first, last = ims[0], ims[-1]
rows = []
for i, im in enumerate(ims):
    mean = ImageStat.Stat(im, mask).mean[0]
    d0 = ImageStat.Stat(ImageChops.difference(im, first), mask).mean[0]
    d1 = ImageStat.Stat(ImageChops.difference(im, last), mask).mean[0]
    rows.append((t[i], mean, d0, d1))
noise = max(r[3] for r in rows[-6:-1]) if len(rows) > 6 else None
thr = args.threshold or (max(1.5, 3 * noise) if noise is not None else 1.5)
changing = [i for i, r in enumerate(rows) if r[2] > thr]
if not changing:
    raise SystemExit("no frame differs from the first by more than %.2f" % thr)
start = changing[0]
end = min(len(rows) - 1, max([i for i, r in enumerate(rows) if r[3] > thr], default=start) + 1)
print("%d frames; %.1f %% of the frame changed; threshold %.2f%s" % (
    len(rows), 100 * area, thr, " (noise at the end %.2f)" % noise if noise is not None else ""))
print("frames %d..%d changing: %d ms to %d ms (%d ms; each end within a frame)" % (
    start, end, rows[start][0], rows[end][0], rows[end][0] - rows[start][0]))
span = rows[start:end + 1]
dark, light = min(span, key=lambda r: r[1]), max(span, key=lambda r: r[1])
ends = (rows[0][1], rows[-1][1])
print("mean %.1f before, %.1f after; darkest %.1f at %d ms (%+.1f below both ends), lightest %.1f at %d ms (%+.1f above)" % (
    ends[0], ends[1], dark[1], dark[0], min(ends) - dark[1], light[1], light[0], light[1] - max(ends)))
for r in rows[max(0, start - 1):min(len(rows), end + 2)]:
    print("  t=%4d mean=%6.1f  from-old=%5.1f  to-new=%5.1f" % r)
x0, y0, x1, y1 = mask.getbbox()
sel = list(range(max(0, start - 1), min(len(rows), end + 2)))
tw = 150; th = max(1, int(tw * (y1 - y0) / (x1 - x0)))
cols = 8; out = Image.new("L", (cols * (tw + 4), ((len(sel) + cols - 1) // cols) * (th + 18)), 255)
dr = ImageDraw.Draw(out)
for k, i in enumerate(sel):
    x, y = (k % cols) * (tw + 4), (k // cols) * (th + 18)
    out.paste(ims[i].crop((x0, y0, x1, y1)).resize((tw, th)), (x, y + 16)); dr.text((x + 2, y + 2), "%d ms" % t[i], fill=0)
out.save(args.out)
