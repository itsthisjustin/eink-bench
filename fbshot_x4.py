# Saves the X4 Pro / X4C framebuffer (CMD:SCREENSHOT, 800x480 1bpp) as an upright PNG. argv: out.png
# Kept for existing scripts; fbshot.py does the work and reads the size from the reply.
import sys
from fbshot import main

main([sys.argv[0], sys.argv[1], "800x480"])
