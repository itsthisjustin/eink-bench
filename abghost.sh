#!/bin/bash
# Same-pages page-turn ghost test, so builds can be compared. The book must be open
# at the end page of the previous run (or any page with 25 pages before it).
# Gets to Home, opens the book, goes back 25 pages, returns Home, then runs
# pageturns.sh <name> 25 (25 turns forward, photos, clean reopen) and crops the blank
# area of the last page next to its clean reference.
# argv: name   Photos: as pageturns.sh, plus sess/<name>_ghost.jpg
set -euo pipefail
. "$(dirname "$0")/env.sh"
name=$1
key() { "$SC" send "CMD:KEY $1" --read-time "${2:-3}" | python3 -c 'import json,sys;r=json.load(sys.stdin);t=r.get("serial",{}).get("text","");print(r.get("error") or "\n".join(l for l in t.splitlines() if "Entering" in l))'; }
home() { for i in 1 2 3 4; do out=$(key BACK 5); case "$out" in *"activity: Home"*) return 0;; esac; done; echo "could not reach Home" >&2; exit 1; }
home
out=$(key CONFIRM 8); case "$out" in *"activity: EpubReader"*) ;; *) echo "book did not open: $out" >&2; exit 1;; esac
sleep 3
for i in $(seq 25); do key PREV 2.8 >/dev/null; done
home
"$(dirname "$0")/pageturns.sh" "$name" 25
python3 -c "
from PIL import Image, ImageOps
d=[ImageOps.autocontrast(Image.open(f'$D/sess/${name}_{n}.jpg').convert('L').crop((560,1300,1760,2300)).resize((480,400)),cutoff=1) for n in ('p25','clean')]
s=Image.new('L',(970,400),255)
for i,f in enumerate(d): s.paste(f,(i*490,0))
s.save('$D/sess/${name}_ghost.jpg',quality=90)"
