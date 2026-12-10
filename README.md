# eink-bench

Scripts for testing e-ink devices on an agent-eyes bench: the device and a camera are
plugged into a bench host reached over SSH. They drive the device through CrossPoint's
serial bench commands (`CMD:KEY`, `CMD:TAP`, `CMD:LIGHT`, `CMD:SCREENSHOT`) and
[agent-eyes](https://github.com/itsthisjustin/agent-eyes)' `session-call`.

## Setup

Copy `bench.env.example` to `bench.env` and fill it in. `bench.env` is gitignored.

- `BENCH_HOST`: SSH login for the bench host (`user@host`).
- `AGENT_EYES`: local checkout of [agent-eyes](https://github.com/itsthisjustin/agent-eyes). Install it on the bench host too (see its README).
- `CROSSPOINT`: local CrossPoint checkout; the flash scripts take firmware from its `.pio/build`.
- `BENCH_ZOOM`: camera zoom (1 to 8) for the sessions the scripts start. Default 1.

Shell scripts load it through `env.sh`, Python scripts through `benchenv.py`. The
agent-eyes session and all photos go in `sess/` (also gitignored).

## Flashing (app only, never a factory image)

- `flash_x4.sh [firmware.bin]`: X4 Pro / X4C. Erases otadata, writes the app to 0x10000, reopens the session. Default: the x4pro build.
- `flash.sh`: Metalio E-Ink4-Plus.

## Capture

- `fbshot.py out.png [WxH] [degrees]`: the framebuffer (1 bpp) as an upright PNG. The size comes from the reply
  where the firmware sends it (Witch Reader), else from the byte count (X4 Pro / X4C 800x480, Metalio Plus 1216x684),
  else from `WxH`. Turned 270 degrees by default.
- `fbshot_x4.py out.png`: the same for the X4 Pro / X4C, kept for existing scripts.
- `film.sh name COMMAND [seconds]`: film a transition in motion mode (1080p, 30 fps) to `sess/<name>/`.
- `eye.py`: single agent-eyes request (serial plus a frame).

## Test sequences

- `buildup.sh name N`: from Home, open the book (clean refresh), turn N pages, photograph. For gray buildup.
- `settingsghost.sh name`: X4 Pro / X4C: Home, then Settings; photographs the dithered selection row for ghosts of the Home title.
- `abghost.sh name`: same 25 pages each run (back 25, then forward 25); crops the blank area of the last page next to a clean reopen. Compare builds.
- `booktest.sh prefix`: open the book, go back, photograph Home, then a ghost-free reference.
- `ghosttest.sh prefix`: Plus boot ghost: Home after boot, then a ghost-free reference.
- `menunav.sh prefix`: Plus: boot, open the book, reader panel, Text, Font row, with a photo after each.
- `tunedghost.sh prefix`: Plus: tuned-waveform ghost test with bars.
- `kbtest.sh`: Library search keyboard typing.

## Analysis

- `turn.py folder out.png [--box x0,y0,x1,y1]`: film analysis of a recorded transition: when the screen started and
  stopped changing, when the change was 10, 50 and 90 % done, how far it flashed darker or lighter than both ends,
  and a contact sheet with one contrast stretch for every tile. It finds the screen itself, as the block of changed
  pixels whose change came in one burst (a hand beside the device spreads its change over the film), so framing
  and zoom do not matter, and sets its thresholds from the noise in the settled last frames.
- `ghost.py prefix`, `barghost.py prefix`: ghost maps from a test photo against its reference.
- `stripes.py photo`, `stripes2.py`: gray stripe measurements.
- `still.py ref.jpg test.jpg [x0,y0,x1,y1]`: before trusting a comparison of two photos, checks that the camera
  and the device did not move and the light did not change, from what lies outside the screen box. Exits 1 if
  the scene moved.
