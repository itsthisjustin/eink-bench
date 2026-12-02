# Saves the device framebuffer (CMD:SCREENSHOT, 1216x684 1bpp) upright to argv[1].
import base64, json, os, subprocess, sys
from benchenv import SC as sc
r = json.loads(subprocess.run([sc, "send", "CMD:SCREENSHOT", "--read-time", "3"], capture_output=True, text=True).stdout)["serial"]
b = base64.b64decode(r["base64"]) if "base64" in r else r["text"].encode("latin1")
i = b.index(b"SCREENSHOT_START:"); j = b.index(b"\n", i); n = int(b[i + 17:j])
from PIL import Image
Image.frombytes("1", (1216, 684), b[j + 1:j + 1 + n]).rotate(270, expand=True).save(sys.argv[1])
