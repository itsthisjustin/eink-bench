# Sourced by the bench scripts. Loads bench.env (copy bench.env.example and fill it in),
# points agent-eyes at sess/ in this folder, and sets SC to session-call.
D=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [ ! -f "$D/bench.env" ]; then
  echo "eink-bench: missing $D/bench.env (copy bench.env.example and fill it in)" >&2
  exit 1
fi
set -a
. "$D/bench.env"
set +a
: "${BENCH_HOST:?set BENCH_HOST in bench.env}" "${AGENT_EYES:?set AGENT_EYES in bench.env}"
export AGENT_EYES_SESSION_DIR=$D/sess
BENCH_ZOOM=${BENCH_ZOOM:-1}  # camera zoom for sessions the scripts start (1 to 8)
SC=$AGENT_EYES/session-call
