# Lightness of each black stripe relative to its neighbouring white separators (0 = black ref ... 100 = white),
# for the two portrait columns of a GRAY16 BARS photo. argv: photo.
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("L"); W, H = im.size; px = im.load()
SRC = {"right": "F0C9F0C9", "left": "0F9C0F9C"}  # source level of stripes 0..7 (F black, 0 white, C dark edge, 9 light edge)
NAME = {"F": "black", "0": "white", "C": "dark edge", "9": "light edge"}
bands = {"left": (int(W * .26), int(W * .44)), "right": (int(W * .60), int(W * .78))}
for col, (x0, x1) in bands.items():
    prof = [sum(px[x, y] for x in range(x0, x1, 2)) / len(range(x0, x1, 2)) for y in range(H)]
    lo, hi = min(prof[int(H*.2):int(H*.85)]), max(prof[int(H*.2):int(H*.85)])
    thr = (lo + hi) / 2
    segs, start = [], None
    for y in range(int(H * .15), int(H * .9)):
        d = prof[y] < thr
        if d and start is None: start = y
        if not d and start is not None:
            if y - start > 40: segs.append((start, y))
            start = None
    out = []
    for i, (a, b) in enumerate(segs[:8]):
        m = a + (b - a) // 5; n = b - (b - a) // 5
        dark = sum(prof[m:n]) / (n - m)
        g = (b - a)  # separator samples just outside the stripe
        above = sum(prof[a - g // 2 - 15:a - 15]) / (g // 2); below = sum(prof[b + 15:b + g // 2 + 15]) / (g // 2)
        white = (above + below) / 2
        out.append((i, NAME[SRC[col][i]], dark, white, 100 * dark / white))
    print(col, "stripes found:", len(segs))
    for i, name, dark, white, rel in out:
        print(f"  {i} from {name:10s} stripe={dark:6.1f} white={white:6.1f} rel={rel:5.1f}%")
