# Per-stripe ink of a test photo against a clean-drawn reference photo of the same pattern
# (same camera and light): ratio of (white - stripe) test/ref, measured in several x bands
# per column so lighting and reflections divide out. argv: test.jpg ref.jpg
import sys, statistics
from PIL import Image
t = Image.open(sys.argv[1]).convert("L"); r = Image.open(sys.argv[2]).convert("L"); W, H = t.size
tp, rp = t.load(), r.load()
SRC = {"right": "F0C9F0C9", "left": "0F9C0F9C"}
NAME = {"F": "black", "0": "white", "C": "dark edge", "9": "light edge"}
cols = {"left": (0.20, 0.49), "right": (0.53, 0.82)}
def profile(p, x0, x1): return [sum(p[x, y] for x in range(x0, x1)) / (x1 - x0) for y in range(H)]
def segments(prof):
    seg = prof[int(H*.15):int(H*.9)]; thr = (min(seg) + max(seg)) / 2; out, s = [], None
    for y in range(int(H * .15), int(H * .9)):
        d = prof[y] < thr
        if d and s is None: s = y
        if not d and s is not None:
            if y - s > 40: out.append((s, y))
            s = None
    return out
results = {}
for col, (f0, f1) in cols.items():
    segs = segments(profile(rp, int(W*f0), int(W*f1)))[:8]
    nb = 6
    for b in range(nb):
        x0 = int(W * (f0 + (f1 - f0) * b / nb)); x1 = int(W * (f0 + (f1 - f0) * (b + 1) / nb))
        pt, pr = profile(tp, x0, x1), profile(rp, x0, x1)
        for i, (a, e) in enumerate(segs):
            m, n = a + (e - a) // 5, e - (e - a) // 5
            g = (e - a) // 2
            def ink(p):
                dark = sum(p[m:n]) / (n - m)
                white = (sum(p[a - g - 15:a - 15]) + sum(p[e + 15:e + g + 15])) / (2 * g)
                return white - dark
            results.setdefault(NAME[SRC[col][i]], []).append(ink(pt) / ink(pr))
for name, v in results.items():
    print(f"{name:10s} ink vs clean reference: mean {100*statistics.mean(v):5.1f}%  sd {100*statistics.pstdev(v):4.1f}  n={len(v)}")
