# Saves the device framebuffer (CMD:SCREENSHOT, 1 bpp) as an upright PNG. argv: out.png [WxH] [degrees]
# The frame's size comes from the reply when the firmware sends it (Witch Reader: SCREENSHOT_START:<w>:<h>:<bytes>).
# CrossPoint sends only the byte count (SCREENSHOT_START:<bytes>), so its size is looked up from that, or given
# as WxH. degrees: the turn to upright, 270 by default (the panels are landscape, the reader portrait).
import base64, json, subprocess, sys
from PIL import Image

KNOWN = {800 * 480 // 8: (800, 480), 1216 * 684 // 8: (1216, 684)}  # X4 Pro / X4C, Metalio Plus


def parse(raw):
    """(width, height) or None, and the frame's bytes, from a serial capture holding one screenshot reply."""
    i = raw.index(b"SCREENSHOT_START:"); j = raw.index(b"\n", i)
    fields = raw[i + 17:j].strip().split(b":")
    n = int(fields[-1])
    size = (int(fields[0]), int(fields[1])) if len(fields) == 3 else KNOWN.get(n)
    data = raw[j + 1:j + 1 + n]
    if len(data) != n:
        sys.exit(f"fbshot: got {len(data)} of {n} frame bytes; try a longer --read-time")
    return size, data


def main(argv):
    from benchenv import SC
    out = argv[1]
    given = tuple(int(v) for v in argv[2].lower().split("x")) if len(argv) > 2 and "x" in argv[2].lower() else None
    degrees = int(argv[-1]) if len(argv) > 2 and argv[-1].lstrip("-").isdigit() else 270
    r = json.loads(subprocess.run([SC, "send", "CMD:SCREENSHOT", "--read-time", "3"], capture_output=True, text=True).stdout)["serial"]
    raw = base64.b64decode(r["base64"]) if "base64" in r else r["text"].encode("latin1")
    size, data = parse(raw)
    size = given or size
    if size is None:
        sys.exit(f"fbshot: unknown frame of {len(data)} bytes; give its size as WxH")
    if size[0] * size[1] // 8 != len(data):
        sys.exit(f"fbshot: {size[0]}x{size[1]} does not fit {len(data)} bytes")
    Image.frombytes("1", size, data).rotate(degrees, expand=True).save(out)


if __name__ == "__main__":
    main(sys.argv)
