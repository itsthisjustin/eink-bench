#!/bin/bash
# Open the book from Home, go back, photograph Home; then a ghost-free Home reference. argv: prefix
set -euo pipefail
. "$(dirname "$0")/env.sh"
log() { python3 -c 'import json,sys;r=json.load(sys.stdin);print((r.get("serial_before",{}).get("text","")+r["serial"].get("text","")))' | grep -E "frame:|Entering" >&2; }
"$SC" send "CMD:TAP 0.22 0.22" --read-time 3 | log
sleep 2
"$SC" send "CMD:KEY BACK" --read-time 2.5 | log
sleep 1
"$SC" frame -o "$D/sess/$1_boot.jpg" >/dev/null
"$SC" send "CMD:GRAY16 CLEAN 2" --read-time 2 >/dev/null
"$SC" send "CMD:KEY NEXT" --read-time 2 >/dev/null
"$SC" send "CMD:KEY PREV" --read-time 2 >/dev/null
sleep 1
"$SC" frame -o "$D/sess/$1_ref.jpg" >/dev/null
