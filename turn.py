# Page-turn film analysis: per frame, mean brightness of the screen's text area and its
# difference from the first and last frames; contact sheet of frames that change. argv: folder out.png
import sys, glob, os
from PIL import Image, ImageChops, ImageStat, ImageDraw
files = sorted(glob.glob(os.path.join(sys.argv[1], "*.jpg")))
ims = [Image.open(f).convert("L") for f in files]
t = [int(os.path.basename(f).split("-")[1][:6]) for f in files]
W, H = ims[0].size
box = (int(W * .18), int(H * .17), int(W * .82), int(H * .78))  # text area of the portrait screen
crops = [im.crop(box) for im in ims]
first, last = crops[0], crops[-1]
rows = []
for i, c in enumerate(crops):
    mean = ImageStat.Stat(c).mean[0]
    d0 = ImageStat.Stat(ImageChops.difference(c, first)).mean[0]
    d1 = ImageStat.Stat(ImageChops.difference(c, last)).mean[0]
    rows.append((t[i], mean, d0, d1))
start = next(i for i, r in enumerate(rows) if r[2] > 1.5)
end = max(i for i, r in enumerate(rows) if r[3] > 1.5) + 1
print("frames %d..%d changing: %d ms to %d ms (%d ms)" % (start, end, rows[start][0], rows[min(end, len(rows)-1)][0], rows[min(end, len(rows)-1)][0] - rows[start][0]))
for r in rows[max(0, start-1):min(len(rows), end+2)]:
    print("  t=%4d mean=%6.1f  from-old=%5.1f  to-new=%5.1f" % r)
sel = list(range(max(0, start - 1), min(len(rows), end + 2)))
tw = 150; th = int(tw * (box[3]-box[1]) / (box[2]-box[0]))
cols = 8; out = Image.new("L", (cols * (tw + 4), ((len(sel) + cols - 1) // cols) * (th + 18)), 255)
dr = ImageDraw.Draw(out)
for k, i in enumerate(sel):
    x, y = (k % cols) * (tw + 4), (k // cols) * (th + 18)
    out.paste(crops[i].resize((tw, th)), (x, y + 16)); dr.text((x + 2, y + 2), "%d ms" % t[i], fill=0)
out.save(sys.argv[2])
