# Film analysis of a recorded transition: when the screen started and stopped changing, whether it flashed, and a
# contact sheet of the frames around the change. argv: folder out.png [--box x0,y0,x1,y1] [--threshold T]
#
# No crop box is needed. Of the blocks of pixels that changed during the film, it measures the one whose change came
# in one burst: the screen, and not a hand or a shadow moving beside it. Each frame's progress is how far it has gone
# from the old picture (the first frames) to the new one (the last frames) over that block, so a dim frame or a faint
# change still times cleanly; its residual is how far it lies off that path (a flash, a crossfade's overlap). The
# thresholds come from the noise of the last frames, where the screen has settled. --box (fractions of the frame)
# measures a fixed region instead.
# Reworked after film.py in Witch Reader's gray lab, itself after this script: on an X4 Pro filmed at 30 fps a glyph
# changed by only 10-30 levels, and a person beside the stand changed more pixels than the page did.
import argparse, glob, os, statistics
from PIL import Image, ImageChops, ImageStat, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("folder"); ap.add_argument("out")
ap.add_argument("--box", help="x0,y0,x1,y1 as fractions of the frame, instead of finding the screen")
ap.add_argument("--threshold", type=float, help="share of the change (0-1) that counts as moved (default: from the noise)")
args = ap.parse_args()
files = sorted(glob.glob(os.path.join(args.folder, "*.jpg")))
t = [int(os.path.basename(f).split("-")[1][:6]) for f in files]
ims = [Image.open(f).convert("L").filter(ImageFilter.BoxBlur(1)) for f in files]  # the blur takes most sensor noise
if len(ims) < 8:
    raise SystemExit("too few frames")


def average(images):
    out = images[0]
    for i, im in enumerate(images[1:], start=2):
        out = Image.blend(out, im, 1 / i)
    return out


def binary(im, thr):
    return im.point(lambda v: 255 if v > thr else 0)


def blocks(mask, cell=16, reach=2):
    """Boxes around connected blocks of changed pixels on a grid of cells (cells up to `reach` apart join), largest first."""
    cols, rows_ = -(-mask.width // cell), -(-mask.height // cell)
    dense = mask.resize((cols, rows_), Image.Resampling.BOX).tobytes()
    active = {i for i, v in enumerate(dense) if v > 255 // 20}
    found, seen = [], set()
    for s in sorted(active):
        if s in seen:
            continue
        seen.add(s); stack, members = [s], []
        while stack:
            i = stack.pop(); members.append(i); y, x = divmod(i, cols)
            for dy in range(-reach, reach + 1):
                for dx in range(-reach, reach + 1):
                    o = (y + dy) * cols + x + dx
                    if 0 <= y + dy < rows_ and 0 <= x + dx < cols and o in active and o not in seen:
                        seen.add(o); stack.append(o)
        ys, xs = zip(*(divmod(i, cols) for i in members))
        found.append((len(members), (min(xs) * cell, min(ys) * cell, min(mask.width, (max(xs) + 1) * cell), min(mask.height, (max(ys) + 1) * cell))))
    return sorted(found, reverse=True)


def burst(mask, box, window_ms=1000):
    """Largest share of a block's frame-to-frame change (above its typical noise) inside one window. A screen going
    Home spread its change over 1.5 s: 500 ms held 46 % of it and 44 % of a person's beside it, 1000 ms 88 and 61 %."""
    m = mask.crop(box)
    act = [ImageStat.Stat(ImageChops.difference(a.crop(box), b.crop(box)), m).mean[0] for a, b in zip(ims, ims[1:])]
    floor = statistics.median(act); act = [max(0.0, v - floor) for v in act]
    total, best, left, run = sum(act), 0.0, 0, 0.0
    for right, v in enumerate(act):
        run += v
        while t[right + 1] - t[left + 1] > window_ms:
            run -= act[left]; left += 1
        best = max(best, run / total if total else 0.0)
    return best


rest = ims[-6:]  # the film runs on after the change: its last frames are the screen at rest
noise = statistics.mean(ImageStat.Stat(ImageChops.difference(a, b)).mean[0] for a, b in zip(rest, rest[1:]))
first, last = average(ims[:3]), average(ims[-3:])
net = binary(ImageChops.difference(first, last), max(4, 6 * noise))
W, H = ims[0].size
if args.box:
    fx0, fy0, fx1, fy1 = (float(v) for v in args.box.split(","))
    box, candidates = (int(W * fx0), int(H * fy0), int(W * fx1), int(H * fy1)), []
    mask = Image.new("L", (W, H), 0); mask.paste(255, box)
else:
    lo = hi = ims[0]
    for im in ims[1:]:
        lo, hi = ImageChops.darker(lo, im), ImageChops.lighter(hi, im)
    mask = ImageChops.lighter(net, binary(ImageChops.subtract(hi, lo), max(8, 12 * noise)))
    found = blocks(mask.filter(ImageFilter.MinFilter(3)))  # a lone pixel over the threshold is noise
    if not found:
        raise SystemExit("nothing changed during the film (give --box to measure a region anyway)")
    found = [b for b in found if b[0] >= max(4, found[0][0] // 10)][:5]
    candidates = sorted(((burst(mask, b), b) for _, b in found), reverse=True)
    box = candidates[0][1]
    keep = Image.new("L", (W, H), 0); keep.paste(255, box); mask = ImageChops.multiply(mask, keep)
net = ImageChops.multiply(net, mask)
where = [i for i, v in enumerate(mask.tobytes()) if v]
moving = [i for i, v in enumerate(net.tobytes()) if v]


def measure(before):
    """Per frame: (ms, mean over the block, progress from `before` to the last frames, residual off that path)."""
    b0, b1 = before.tobytes(), last.tobytes()
    delta = {i: b1[i] - b0[i] for i in moving}
    scale = sum(d * d for d in delta.values())
    out = []
    for i, im in enumerate(ims):
        d = im.tobytes()
        p = sum((d[k] - b0[k]) * dk for k, dk in delta.items()) / scale if scale else 0.0
        r = statistics.mean(abs(d[k] - b0[k] - p * delta.get(k, 0)) for k in where)
        out.append((t[i], statistics.mean(d[k] for k in where), p, r))
    return out, scale


rows, scale = measure(first)
settled = rows[-6:]
step = args.threshold or max(0.05, 3 * max(abs(1 - row[2]) for row in settled) if scale else 0.05)
off = max(1.0, 3 * max(row[3] for row in settled))
# The first frames are a poor picture of "before" when the camera's own level still drifts after it starts: one camera
# drifted 5 % of a page turn's change in its first half second, over the threshold. So the old picture is taken again
# from the frames just before the first clear departure, and the start is searched from there.
big = next((i for i, row in enumerate(rows) if abs(row[2]) > 0.2 or row[3] > 3 * off), None)
search = 0
if big is not None and big >= 4:
    rows, scale = measure(average(ims[big - 4:big - 1]))
    search = big - 3
moved = [i for i, row in enumerate(rows) if i >= search and (abs(row[2]) > step or row[3] > off)]
if not moved:
    raise SystemExit("no frame left the first ones' picture by more than the noise")
unsettled = [i for i, row in enumerate(rows) if (abs(1 - row[2]) > step if scale else False) or row[3] > off]
start, end = moved[0], min(len(rows) - 1, (unsettled[-1] + 1) if unsettled else moved[0])
for k, (score, b) in enumerate(candidates):
    print("%s: frame box %s, %d %% of its change within 1000 ms" % ("measured" if k == 0 else "left out", b, 100 * score))
print("%d frames; noise %.2f levels a pixel; thresholds: progress %d %%, residual %.1f" % (len(rows), noise, 100 * step, off))
print("frames %d..%d changing: %d ms to %d ms (%d ms; each end within a frame)" % (start, end, rows[start][0], rows[end][0], rows[end][0] - rows[start][0]))
marks = []
for share in (0.1, 0.5, 0.9):
    hit = next(((a[0] + (share - a[2]) / (b[2] - a[2]) * (b[0] - a[0])) for a, b in zip(rows[max(0, start - 1):], rows[start:]) if b[2] >= share > a[2]), None)
    marks.append(hit)
if scale and all(m is not None for m in marks):
    print("10 %% of the change at %d ms, 50 %% at %d ms, 90 %% at %d ms" % tuple(marks))
span = rows[start:end + 1]
dark, light = min(span, key=lambda r: r[1]), max(span, key=lambda r: r[1])
ends = (rows[0][1], rows[-1][1])
print("mean %.1f before, %.1f after; darkest %.1f at %d ms (%+.1f below both ends), lightest %.1f at %d ms (%+.1f above)" % (
    ends[0], ends[1], dark[1], dark[0], min(ends) - dark[1], light[1], light[0], light[1] - max(ends)))
for r in rows[max(0, start - 1):min(len(rows), end + 2)]:
    print("  t=%5d mean=%6.1f  progress=%6.1f %%  residual=%5.1f" % (r[0], r[1], 100 * r[2], r[3]))
sel = list(range(max(0, start - 1), min(len(rows), end + 2)))[:48]
crops = [ims[i].crop(box) for i in sel]
# One contrast stretch for every tile: a stretch per tile would lift a dark flash to look like the frames around it.
hist = [sum(c) for c in zip(*(c.histogram() for c in crops))]
total, seen, lo_v, hi_v = sum(hist), 0, 0, 255
for v, n in enumerate(hist):
    seen += n
    if seen <= total // 100: lo_v = v
    if seen >= total - total // 100: hi_v = v; break
crops = [c.point(lambda v: max(0, min(255, (v - lo_v) * 255 // max(1, hi_v - lo_v)))) for c in crops]
tw = 150; th = max(1, int(tw * (box[3] - box[1]) / (box[2] - box[0])))
cols = 8; out = Image.new("L", (cols * (tw + 4), ((len(sel) + cols - 1) // cols) * (th + 18)), 255)
dr = ImageDraw.Draw(out)
for k, (i, c) in enumerate(zip(sel, crops)):
    x, y = (k % cols) * (tw + 4), (k // cols) * (th + 18)
    out.paste(c.resize((tw, th)), (x, y + 16)); dr.text((x + 2, y + 2), "%d ms" % t[i], fill=0)
out.save(args.out)
