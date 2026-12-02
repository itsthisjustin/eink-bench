#!/bin/bash
# Tuned->tuned ghost: clean white, tuned black bars, tuned white (photo), clean white (reference). argv: prefix
set -uo pipefail
. "$(dirname "$0")/env.sh"
W=00000000000000000000000000000000
log() { python3 -c 'import json,sys;r=json.load(sys.stdin);print((r.get("serial_before",{}).get("text","")+r["serial"].get("text","")))' | grep -E 'frame:' >&2 || true; }
echo "clean white" >&2; "$SC" send "CMD:GRAY16 BARS C $W" --read-time 2.5 | log; sleep 2
"$SC" frame -o "$D/sess/$1_ref.jpg" >/dev/null
echo "tuned bars" >&2; "$SC" send "CMD:GRAY16 BARS S F0F0F0F0F0F0F0F0F0F0F0F0F0F0F0F0" --read-time 2 | log; sleep 2
"$SC" frame -o "$D/sess/$1_bars.jpg" >/dev/null
echo "tuned white" >&2; "$SC" send "CMD:GRAY16 BARS S $W" --read-time 2 | log; sleep 2
"$SC" frame -o "$D/sess/$1_boot.jpg" >/dev/null
