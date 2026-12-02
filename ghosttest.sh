#!/bin/bash
# Boot the Plus (esptool reset), photograph Home as boot leaves it, then draw a ghost-free Home
# (all-white clean frame, selection moved away and back) and photograph that. argv: name prefix.
set -euo pipefail
. "$(dirname "$0")/env.sh"
"$SC" stop >/dev/null; sleep 1
ssh "$BENCH_HOST" 'P=$(ls /dev/cu.usbmodem* | head -1); ~/.local/bin/esptool --chip esp32s31 -p $P --after watchdog-reset read-mac >/dev/null 2>&1; for i in $(seq 1 40); do ls /dev/cu.usbmodem* >/dev/null 2>&1 && break; sleep 0.25; done'
sleep 5
"$SC" start ssh -T "$BENCH_HOST" "~/agent-eyes/agent-eyes --zoom $BENCH_ZOOM --read-time 1 session" >/dev/null
sleep 1
"$SC" send "CMD:LIGHT 10" --read-time 0.5 | python3 -c 'import json,sys;r=json.load(sys.stdin);print(r.get("serial_before",{}).get("text",""))' | grep -E "frame:|Entering" >&2; sleep 1
"$SC" frame -o "$D/sess/$1_boot.jpg" >/dev/null
"$SC" send "CMD:GRAY16 CLEAN 2" --read-time 2 >/dev/null
"$SC" send "CMD:KEY NEXT" --read-time 2 >/dev/null
"$SC" send "CMD:KEY PREV" --read-time 2 >/dev/null
sleep 1
"$SC" frame -o "$D/sess/$1_ref.jpg" >/dev/null
