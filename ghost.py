# Ghost map: boot photo / reference photo of the same screen (camera and light unchanged).
# Saves an amplified map and prints the logo-area contrast. argv: prefix
import os
import sys
from PIL import Image, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sess") + "/"
b = Image.open(D + sys.argv[1] + "_boot.jpg").convert("L").filter(ImageFilter.GaussianBlur(4))
r = Image.open(D + sys.argv[1] + "_ref.jpg").convert("L").filter(ImageFilter.GaussianBlur(4))
W, H = b.size; bp, rp = b.load(), r.load()
out = Image.new("L", (W, H)); op = out.load()
for y in range(0, H):
    for x in range(0, W):
        v = bp[x, y] / max(rp[x, y], 1)
        op[x, y] = max(0, min(255, int(128 + (v - 1) * 128 * 12)))  # 1% = ~15 levels
out.crop((int(W*.08), int(H*.05), int(W*.92), int(H*.88))).resize((380, 690)).save(D + sys.argv[1] + "_ghost.png")
def mean(x0, y0, x1, y1):
    vals = [bp[x, y] / max(rp[x, y], 1) for y in range(int(y0*H), int(y1*H), 3) for x in range(int(x0*W), int(x1*W), 3)]
    return sum(vals) / len(vals)
print(sys.argv[1], "whole-screen boot/ref sd proxy: logo-centre %.3f  blank-lower %.3f" % (mean(.50, .45, .60, .52), mean(.30, .72, .70, .80)))
