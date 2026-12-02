#!/bin/bash
# Flash the X4 Pro on the bench host with the app only (firmware.bin at app0), then reopen the session.
# otadata is erased so the bootloader boots app0 even if the last OTA left app1 selected.
# Never flash a factory image.
set -euo pipefail
. "$(dirname "$0")/env.sh"
FW=${1:-${CROSSPOINT:?set CROSSPOINT in bench.env}/.pio/build/x4pro/firmware.bin}
case "$FW" in *factory*) echo "refusing a factory image: $FW" >&2; exit 1;; esac
"$SC" stop >/dev/null; sleep 1
scp -q "$FW" "$BENCH_HOST":/tmp/x4pro-app.bin
ssh "$BENCH_HOST" 'pkill -f "agent-eyes.*session" || true; P=$(ls /dev/cu.usbmodem* | head -1); ~/.local/bin/esptool --chip esp32s3 -p $P -b 921600 --after no-reset erase-region 0xe000 0x2000 2>&1 | grep -E "rror|rased"; ~/.local/bin/esptool --chip esp32s3 -p $P -b 921600 --after hard-reset write-flash 0x10000 /tmp/x4pro-app.bin 2>&1 | grep -E "verified|rror"; for i in $(seq 1 30); do ls /dev/cu.usbmodem* >/dev/null 2>&1 && exit 0; sleep 1; done; echo "device did not come back on USB" >&2; exit 1'
"$SC" start ssh -T "$BENCH_HOST" "~/agent-eyes/agent-eyes --zoom $BENCH_ZOOM --read-time 1 session"
