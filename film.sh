#!/bin/bash
# Film a transition in motion mode (1080p, 30 fps): sends COMMAND once filming starts.
# argv: name COMMAND [seconds]   frames go to sess/<name>/<index>-<ms>.jpg
set -euo pipefail
. "$(dirname "$0")/env.sh"
out="$D/sess/$1"
rm -rf "$out"
"$SC" record "$2" --mode motion --duration "${3:-3}" --scale 0.5 -o "$out" |
  python3 -c 'import json,sys; r=json.load(sys.stdin); print(r.get("error") or r.get("serial",{}).get("text",""))'
echo "$(ls "$out" | wc -l | tr -d " ") frames in $out"
