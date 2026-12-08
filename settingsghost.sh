#!/bin/bash
# Home -> Settings ghost check (X4 Pro / X4C). Gets to Home, photographs it, moves the
# selection down to Settings, opens it and photographs the dithered gray selection row.
# argv: name   Photos: sess/<name>_home.jpg, sess/<name>_settings.jpg, sess/<name>_row.jpg (crop)
set -euo pipefail
. "$(dirname "$0")/env.sh"
name=$1
key() { "$SC" send "CMD:KEY $1" --read-time "${2:-3}" | python3 -c 'import json,sys;r=json.load(sys.stdin);t=r.get("serial",{}).get("text","");print(r.get("error") or "\n".join(l for l in t.splitlines() if "Entering" in l))'; }
for i in 1 2 3; do out=$(key BACK 4); echo "$out"; case "$out" in *"activity: Home"*) break;; esac; done
sleep 1; "$SC" frame -o "$D/sess/${name}_home.jpg" >/dev/null
for i in 1 2 3 4 5; do key NEXT 1.5 >/dev/null; done
key CONFIRM 4
sleep 1; "$SC" frame -o "$D/sess/${name}_settings.jpg" >/dev/null
python3 -c "
from PIL import Image
Image.open('$D/sess/${name}_settings.jpg').convert('L').crop((480,560,1830,1460)).resize((450,300)).save('$D/sess/${name}_row.jpg',quality=85)"
