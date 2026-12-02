# Saves the X4 Pro framebuffer (CMD:SCREENSHOT, 800x480 1bpp) as an upright PNG. argv: out.png
import base64, json, subprocess, sys
from PIL import Image
from benchenv import SC as sc
r = json.loads(subprocess.run([sc, "send", "CMD:SCREENSHOT", "--read-time", "3"], capture_output=True, text=True).stdout)["serial"]
b = base64.b64decode(r["base64"]) if "base64" in r else r["text"].encode("latin1")
i = b.index(b"SCREENSHOT_START:"); j = b.index(b"\n", i); n = int(b[i + 17:j])
assert n == 48000, n
Image.frombytes("1", (800, 480), b[j + 1:j + 1 + n]).rotate(270, expand=True).save(sys.argv[1])
