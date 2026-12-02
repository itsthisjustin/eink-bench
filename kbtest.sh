#!/bin/bash
# Library -> search -> type "wool"; prints each command's serial reply.
. "$(dirname "$0")/env.sh"
s() { echo "== $1"; "$SC" send "$1" --read-time "${2:-3}" | python3 -c 'import json,sys;print(json.load(sys.stdin)["serial"].get("text","").strip())'; }
s "CMD:KEY NEXT" 1.5; s "CMD:KEY NEXT" 1.5; s "CMD:KEY CONFIRM" 2; s "CMD:TAP 0.87 0.10" 3
s "CMD:TAP 0.161 0.717"; s "CMD:TAP 0.838 0.717"; s "CMD:TAP 0.838 0.717"; s "CMD:TAP 0.886 0.794"
"$SC" frame -o "$AGENT_EYES_SESSION_DIR/after.jpg" >/dev/null
