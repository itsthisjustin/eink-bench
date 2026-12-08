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

- `fbshot_x4.py out.png`: X4 Pro / X4C framebuffer (800x480, 1 bpp) as an upright PNG.
- `fbshot.py out.png`: Metalio Plus framebuffer (1216x684).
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

- `turn.py folder out.png`: film analysis of a recorded transition (frame differences and a contact sheet).
- `ghost.py prefix`, `barghost.py prefix`: ghost maps from a test photo against its reference.
- `stripes.py photo`, `stripes2.py`: gray stripe measurements.
