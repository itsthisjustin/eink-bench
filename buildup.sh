#!/bin/bash
# From Home: open the selected book (clean refresh), turn N pages, photograph. argv: name N
set -euo pipefail
. "$(dirname "$0")/env.sh"
"$SC" send "CMD:KEY BACK" --read-time 4 >/dev/null  # Home (harmless if already there)
"$SC" send "CMD:KEY CONFIRM" --read-time 8 >/dev/null
for i in $(seq 1 "$2"); do "$SC" send "CMD:KEY NEXT" --read-time 2.5 >/dev/null; done
sleep 1
"$SC" frame -o "$D/sess/$1.jpg" >/dev/null
"$SC" send "CMD:KEY BACK" --read-time 4 | python3 -c 'import json,sys;r=json.load(sys.stdin);print(r.get("error") or r["serial"].get("text",""))' | grep -E "Entering|rrno"
