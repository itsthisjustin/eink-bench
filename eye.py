# usage: eye.py ID OP [COMMAND] [SETTLE]  -> prints serial text, saves frame to SCRATCH/f<ID>.jpg
import base64, json, os, sys, time
S = os.path.dirname(os.path.abspath(__file__))
rid, op = int(sys.argv[1]), sys.argv[2]
req = {"id": rid, "op": op}
if len(sys.argv) > 3 and sys.argv[3]: req["command"] = sys.argv[3]
if len(sys.argv) > 4: req["settle"] = float(sys.argv[4])
open(f"{S}/in.jsonl", "a").write(json.dumps(req) + "\n")
deadline = time.time() + 60
while time.time() < deadline:
    for line in open(f"{S}/out.jsonl"):
        r = json.loads(line)
        if r.get("id") != rid: continue
        if "frame" in r:
            open(f"{S}/f{rid}.jpg", "wb").write(base64.b64decode(r["frame"]["base64"]))
            os.system(f"sips -Z 800 {S}/f{rid}.jpg --out {S}/f{rid}s.jpg >/dev/null")
            r["frame"] = f"{S}/f{rid}.jpg"
        print(json.dumps(r)[:1500]); sys.exit(0 if r.get("ok") else 1)
    time.sleep(0.3)
print("timeout", open(f"{S}/err.log").read()); sys.exit(2)
