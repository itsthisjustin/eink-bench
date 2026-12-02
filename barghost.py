# Residual of 8 cleared black bars: mean(boot/ref) inside former bars minus between them, per column. argv: prefix
import os
import sys
from PIL import Image, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sess") + "/"
b = Image.open(D + sys.argv[1] + "_boot.jpg").convert("L").filter(ImageFilter.GaussianBlur(3)); r = Image.open(D + sys.argv[1] + "_ref.jpg").convert("L").filter(ImageFilter.GaussianBlur(3))
W, H = b.size; bp, rp = b.load(), r.load()
# bar rows from an earlier bars photo of the same framing (dark stripes), else assume 16 equal bands in screen box
ref = Image.open(D + "l_dst.jpg").convert("L") if len(sys.argv) < 3 else Image.open(sys.argv[2]).convert("L")
pp = ref.load(); x0, x1 = int(W * .55), int(W * .80)
prof = [sum(pp[x, y] for x in range(x0, x1, 3)) for y in range(H)]
seg = prof[int(H*.15):int(H*.9)]; thr = (min(seg) + max(seg)) / 2
inside = [prof[y] < thr for y in range(H)]
vals = {True: [], False: []}
for y in range(int(H * .2), int(H * .85), 2):
    for x in range(int(W * .25), int(W * .80), 6):
        vals[inside[y]].append(bp[x, y] / max(rp[x, y], 1))
m = lambda v: sum(v) / len(v)
print(sys.argv[1], "former bars vs between: %+.2f%%" % (100 * (m(vals[True]) - m(vals[False]))))
