#!/bin/bash
# Flash the Plus on the bench host with the last build, then reopen the agent-eyes session.
set -euo pipefail
. "$(dirname "$0")/env.sh"
FW=${CROSSPOINT:?set CROSSPOINT in bench.env}/.pio/build/metalio_eink4_plus/firmware.bin
if [ -f "$D/.flashed" ] && [ ! "$FW" -nt "$D/.flashed" ]; then echo "firmware.bin is not newer than the last flash; build first" >&2; exit 1; fi
"$SC" stop >/dev/null; sleep 2
scp -q "$FW" "$BENCH_HOST":/tmp/cp-plus-firmware.bin
ssh "$BENCH_HOST" 'pkill -f "agent-eyes.*session" || true; ~/.local/bin/esptool --chip esp32s31 -p $(ls /dev/cu.usbmodem* | head -1) -b 921600 --after watchdog-reset write-flash 0x10000 /tmp/cp-plus-firmware.bin 2>&1 | grep -E "verified|rror"; for i in $(seq 1 30); do ls /dev/cu.usbmodem* >/dev/null 2>&1 && exit 0; sleep 2; done; echo "device did not come back on USB" >&2; exit 1'
touch "$D/.flashed"
"$SC" start ssh -T "$BENCH_HOST" "~/agent-eyes/agent-eyes --zoom $BENCH_ZOOM --read-time 1 session"
