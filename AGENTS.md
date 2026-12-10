# Agent notes: eink-bench

Scripts for testing e-ink readers running CrossPoint on a camera bench. `README.md`
lists the scripts; this file covers how to use them without breaking the device or
fooling yourself.

## How the bench works

- The device and the camera are plugged into the **bench host**, reached over SSH as
  `$BENCH_HOST`. Settings live in `bench.env` (gitignored; copy `bench.env.example`).
  Ask the user for the values if the file is missing. Never commit them.
- **[agent-eyes](https://github.com/itsthisjustin/agent-eyes)** (local checkout at `$AGENT_EYES`, installed on the bench host at
  `~/agent-eyes`) owns the camera and the device's serial port. Drive it through
  `$AGENT_EYES/session-call`. If agent-eyes lacks something,
  fix it in its repo and rsync it to the bench host. Don't work around it.
- The device is driven by CrossPoint's serial bench commands: `CMD:KEY CONFIRM|BACK|NEXT|PREV`,
  `CMD:TAP fx fy` (fractions of the screen as shown), `CMD:LIGHT [pct]` and
  `CMD:SCREENSHOT`. They exist only in builds that include them, so check before relying on them.
- Every script sets `AGENT_EYES_SESSION_DIR` to `sess/` in this folder and saves photos there.

## Session basics

- Start one session and keep it for the whole run. Opening the serial port can reset some devices.
  ```sh
  . ./env.sh    # from this folder: loads bench.env, sets SC and AGENT_EYES_SESSION_DIR=sess
  $SC start ssh -T "$BENCH_HOST" "~/agent-eyes/agent-eyes --zoom $BENCH_ZOOM --read-time 1 session"
  $SC send "CMD:KEY NEXT" --read-time 3   # JSON: serial text the command produced
  $SC frame -o sess/shot.jpg              # full-resolution photo (detail mode)
  ./film.sh back "CMD:KEY BACK" 3         # 30 fps film in motion mode -> sess/back/
  $SC stop
  ```
- `"[Errno 6] Device not configured"` means the USB serial port went away. The device
  slept, rebooted, or was unplugged. Run `$SC stop`, then `start` again.
  Check the port on the bench host with `ls /dev/cu.usbmodem*`. The name changes, so scripts detect it.
- Builds used on the bench should set `CROSSPOINT_NO_AUTO_SLEEP=1`, or the device sleeps
  mid-test and drops the port. In CrossPoint this is `build_src_flags` in
  `platformio.local.ini`, per environment (`x4pro` and `x4c` each need it). It is
  bench-only, so never leave it in a build that gets handed out.
- If the camera reports a permission timeout, the user has to approve "Agent Eyes Camera"
  on the bench host's desktop. Ask them.

## Camera settings

agent-eyes has two camera modes, chosen per request with `--mode`:

| Mode | Output | Use it for |
|---|---|---|
| `detail` (default) | Full resolution (3264x2448 on the IPEVO V4K), up to about 15 fps | Stills, especially small text such as a status bar |
| `motion` | 1080p at 30 fps | Films of refreshes and transitions |

- **Film in motion mode** (`film.sh` does this, or pass `--mode motion` to `$SC record`).
  A detail-mode film gets about half the frames, which blurs flash timing and refresh length.
- **Zoom** (`--zoom 1` to `8`) crops the centre of the frame. It is set when the session
  starts, from `BENCH_ZOOM` in `bench.env` for the sessions the scripts start. Use the same
  zoom for every shot you compare. If the device isn't centred under the camera, a high zoom
  cuts off part of the screen, so check one frame first.
- `record --scale` (default 0.5) shrinks film frames. Use `--scale 1` when the film needs every pixel.

## Rules

1. **Check the display controller before testing a display change.** X4 Pro and X4C units
   ship with SSD1677, UC8179 or UC8279 controllers, and results differ by controller. Read
   the boot log right after flashing:
   - `XTDET bus probe VER=FF FF FF FF FF FLG=FF -> default controller` means SSD1677.
   - `promoted SSD1677 -> UC8179` or `X4C: VER probe id=01 -> UC8179` means UC8179.
   - `X4C: VER probe id=68 -> UC8279` means UC8279.
2. **Flash the app only, never a factory image.** Use `flash_x4.sh path/to/firmware.bin`.
   It erases otadata (so the bootloader picks app0) and writes the app to `0x10000`.
   This also works on units still running stock firmware, whose partition table has app0
   at the same offset.
3. **Don't build or flash unless the user has said you may.** Some users build and flash
   themselves.
4. **Don't call something fixed after one photo.** A single run can mislead. Before
   claiming an improvement, repeat the test, and compare against the old build flashed
   back with the same steps.

## Getting the device into a known state

- After a flash, X4 devices boot to Home. Some themes and builds then reopen the last book.
- **On X4 Home, BACK resumes the last book.** Don't press BACK "to make sure you're on
  Home". Check the serial log for `Entering activity: Home` instead.
- In the reader, CONFIRM opens the reader menu, not the next page. Use NEXT and PREV to turn pages.
- X4C units have buttons and no touch, so `CMD:TAP` does nothing on them.
- To start a test from a clean panel, open the book from Home. The first page uses a clean refresh.

## Capturing evidence

- **Camera photos** show what the panel really looks like, including gray levels and ghosting.
  Resolution depends on mode, zoom and rotation (2448x3264 in portrait detail mode at 1x),
  so scale crop boxes from the image size rather than hardcoding pixels.
- **`fbshot_x4.py`** dumps the framebuffer (800x480, 1 bpp, rotated 270 to portrait). It is
  pixel-exact, which makes it good for font comparisons. It only holds the black-and-white
  plane, so it can't show anti-aliased grays or ghosts. Use photos for those.
- **Films** (`film.sh`) show transitions frame by frame. `turn.py` times the change and builds a contact sheet.
  Its "progress" is how far each frame has gone from the old picture to the new one, so a faint change in a dim
  frame still times cleanly; a flash shows as a mean below (or above) both ends and a large residual. Read the
  "left out" lines: if it measured something other than the screen, give `--box`.
- To compare two builds, apply the same contrast stretch to both photos. Per-image
  auto-contrast exaggerates or hides residue.
- The serial log is the best record of what the device actually did. Lines like
  `Wait complete: refresh (508 ms)` or `one-pass text AA (444 ms)` give the refresh type
  and its time.

## Measuring from photos

What the gray lab of Witch Reader (a CrossPoint fork, `tools/murphy-gray-lab` in jpirnay/witchhunt-reader) learned
on its camera stand. The figures come from that stand and its cameras, so check them on this one.

- **Run `still.py` before comparing a photo with its reference.** A ratio map cannot tell ghost from a camera that
  moved by a pixel. A freshly set-up camera mount there slid 2 camera pixels over about ten minutes, then held:
  after touching the camera or the device, wait before taking the reference.
- **Automatic exposure follows the screen.** On a webcam that kept exposing automatically, a black panel lit the
  whole scene a fifth brighter than a white one. A dark test photo and a white reference then differ everywhere.
  agent-eyes sets only the format and frame rate, so exposure, white balance and focus stay automatic. Lock them
  if the camera allows it. If not, correct each photo through something in it that does not change: `still.py`
  reports the light outside the screen, and a printed gray-step card beside the device lets each photo be mapped
  through its own card (use only the steps that are not clipped).
- **Autofocus moves the picture.** Text on screen set a webcam's autofocus hunting, which shifted the scene between
  shots. Turn it off, or measure levels on a blank screen.
- **A glossy front mirrors the room.** On an X4, the desk reflected in the screen lit its lower third about 40 %
  above mid-panel. Sun through a window raised the light fivefold in minutes, and a black page then read 165
  instead of 24 out of 255. Shade the stand, photograph a uniform screen once to see where the glare sits, and keep
  measuring boxes out of it.
- **Compare back to back.** Room light drifts over minutes. Take the reference right before or after the test
  photo, and compare variants within one run rather than across runs.
- **The screen may repaint on its own.** A reader with a clock or battery percentage on screen redraws when either
  changes: once about 50 s after a test draw, while charging. Photograph right after the draw, and run long watches
  from a screen without them.
- **Average a few frames for levels.** Per-pixel noise between two stills of an unchanged scene was 0.4 levels on
  one camera and up to 2.7 on another.

## Pitfalls

- zsh doesn't word-split `set -- $var`. Loops that rely on it send empty or garbled
  commands, and the firmware ignores a bare `CMD:TAP`. Run such loops under `bash -c`.
- A build failure chained with `&&` into a flash can flash a stale binary. Check that the
  build succeeded and that the `.bin` is new before flashing.
- Two agents can't use the bench at once. Only one session can own the serial port and camera.
