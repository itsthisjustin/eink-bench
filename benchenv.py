# Loads bench.env for the Python scripts (same file the shell scripts source through env.sh).
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))


def _load():
    path = os.path.join(D, "bench.env")
    if not os.path.exists(path):
        sys.exit(f"eink-bench: missing {path} (copy bench.env.example and fill it in)")
    env = {}
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


ENV = _load()
os.environ.setdefault("AGENT_EYES_SESSION_DIR", os.path.join(D, "sess"))
SC = os.path.join(ENV["AGENT_EYES"], "session-call")
