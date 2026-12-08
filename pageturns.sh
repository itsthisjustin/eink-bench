#!/bin/bash
# Ghost build-up over many page turns. Start on Home with the book selected.
# Opens the book (clean refresh), turns pages, photographs at each checkpoint, then
# goes back to Home and reopens the book so the same page is drawn clean as a reference.
# argv: name checkpoint... (e.g. pageturns.sh run1 10 25 50 100)
# Photos: sess/<name>_p<N>.jpg, sess/<name>_clean.jpg. Serial log: sess/<name>.log
set -euo pipefail
. "$(dirname "$0")/env.sh"
name=$1; shift
log="$D/sess/$name.log"; : >"$log"
send() { "$SC" send "$1" --read-time "$2" | python3 -c 'import json,sys;r=json.load(sys.stdin);print(r.get("error") or r.get("serial",{}).get("text",""))' >>"$log"; }
send "CMD:KEY CONFIRM" 8
"$SC" frame -o "$D/sess/${name}_p0.jpg" >/dev/null
turned=0
for cp in "$@"; do
  while [ "$turned" -lt "$cp" ]; do send "CMD:KEY NEXT" 2.5; turned=$((turned + 1)); done
  sleep 1
  "$SC" frame -o "$D/sess/${name}_p$cp.jpg" >/dev/null
  echo "page $cp"
done
send "CMD:KEY BACK" 4
send "CMD:KEY CONFIRM" 8
sleep 1
"$SC" frame -o "$D/sess/${name}_clean.jpg" >/dev/null
grep -E "rrno|Entering" "$log" || true
