#!/bin/bash
# Return-to-Home time: opens the book from Home, goes back, and prints the time from
# the BACK press to the end of the Home refresh. Start on Home with the book selected.
# argv: runs [=3]
set -euo pipefail
. "$(dirname "$0")/env.sh"
for _ in $(seq 1 "${1:-3}"); do
  "$SC" send "CMD:KEY CONFIRM" --read-time 8 >/dev/null
  "$SC" send "CMD:KEY BACK" --read-time 6 | python3 -c '
import json,re,sys
t=json.load(sys.stdin).get("serial",{}).get("text","")
ms=lambda pat:next((int(m.group(1)) for m in re.finditer(r"\[(\d+)\][^\n]*"+pat,t)),None)
back=ms(r"Exiting activity: EpubReader"); clear=ms(r"Time = (\d+) ms from clearScreen")
done=None
for m in re.finditer(r"\[(\d+)\][^\n]*epdiy_drv[^\n]*frame: (\d+) ms",t): done=int(m.group(1))
n=t.count("Failed to open")
print("back->home refresh done", done-back if back and done else None, "ms; missing-thumb opens:", n)'
done
