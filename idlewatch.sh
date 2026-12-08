#!/bin/bash
# Idle drift: leave the screen as it is and photograph it at intervals, logging any
# serial output (a refresh during the run shows up there).
# argv: name minutes [interval_seconds=60]
# Photos: sess/<name>_t<seconds>.jpg. Serial log: sess/<name>.log
set -euo pipefail
. "$(dirname "$0")/env.sh"
name=$1; minutes=$2; step=${3:-60}
log="$D/sess/$name.log"; : >"$log"
end=$((minutes * 60)); t=0
while :; do
  "$SC" frame -o "$D/sess/${name}_t$t.jpg" >/dev/null
  "$SC" read --read-time 1 | python3 -c 'import json,sys;r=json.load(sys.stdin);print(r.get("error") or r.get("serial",r.get("serial_before",{})).get("text",""))' >>"$log"
  echo "t=$t"
  [ "$t" -ge "$end" ] && break
  sleep $((step - 3)); t=$((t + step))
done
