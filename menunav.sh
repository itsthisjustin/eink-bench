#!/bin/bash
# Fresh boot -> Home -> open book -> reader panel -> T (Text) -> Font row; photo after each. argv: prefix
set -uo pipefail
. "$(dirname "$0")/env.sh"
log() { python3 -c 'import json,sys;r=json.load(sys.stdin);print((r.get("serial_before",{}).get("text","")+r["serial"].get("text","")))' | grep -E 'frame:' >&2 || true; }
"$SC" stop >/dev/null; sleep 1
ssh "$BENCH_HOST" 'P=$(ls /dev/cu.usbmodem* | head -1); ~/.local/bin/esptool --chip esp32s31 -p $P --after watchdog-reset read-mac >/dev/null 2>&1; for i in $(seq 1 40); do ls /dev/cu.usbmodem* >/dev/null 2>&1 && break; sleep 0.25; done'
sleep 5
"$SC" start ssh -T "$BENCH_HOST" "~/agent-eyes/agent-eyes --zoom $BENCH_ZOOM --read-time 1 session" >/dev/null; sleep 1
"$SC" send "CMD:LIGHT 10" --read-time 0.5 >/dev/null; sleep 1
step() { echo "== $1" >&2; "$SC" send "$2" --read-time 3 | log; sleep 1.5; "$SC" frame -o "$D/sess/$3_$1.jpg" >/dev/null; }
step book "CMD:TAP 0.22 0.22" "$1"
step panel "CMD:TAP 0.5 0.5" "$1"
step text "CMD:TAP 0.49 0.925" "$1"
step font "CMD:TAP 0.5 0.479" "$1"
