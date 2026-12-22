#!/usr/bin/env bash
# Usage: bash lab.sh setup | start [service] | stop [service] | status
# Services: ollama mcp n8n app
cd "$(dirname "$0")" || exit 1
N8N="n8n@2.50.18"
mkdir -p logs

export N8N_USER_FOLDER="$PWD"            # keeps n8n data in this folder (.n8n)
export N8N_LISTEN_ADDRESS=127.0.0.1
export N8N_DIAGNOSTICS_ENABLED=false
if [ -n "$CODESPACE_NAME" ]; then        # the browser reaches n8n through the Codespaces proxy
  export N8N_EDITOR_BASE_URL="https://${CODESPACE_NAME}-5678.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  export N8N_PROXY_HOPS=1
  export N8N_PUSH_BACKEND=sse
fi

use_node24() {
  [ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null)" = 24 ] && return
  export NVM_DIR="${NVM_DIR:-/usr/local/share/nvm}"
  [ -s "$NVM_DIR/nvm.sh" ] || NVM_DIR="$HOME/.nvm"
  [ -s "$NVM_DIR/nvm.sh" ] || { echo "Node.js 24 is required"; exit 1; }
  . "$NVM_DIR/nvm.sh"
  nvm use 24 >/dev/null 2>&1 || { nvm install 24 && nvm use 24 >/dev/null; } || exit 1
}

url() {
  case $1 in
    ollama) echo http://127.0.0.1:11434/api/tags ;;
    mcp)    echo http://127.0.0.1:3333/mcp ;;
    n8n)    echo http://127.0.0.1:5678/healthz/readiness ;;
    app)    echo http://127.0.0.1:8501/_stcore/health ;;
    *)      echo "Unknown service: $1" >&2; exit 1 ;;
  esac
}
# mcp answers a plain GET with an error code, which still proves that it is up
up() {
  if [ "$1" = mcp ]; then curl -s -o /dev/null -m 3 "$(url mcp)"
  else curl -sf -o /dev/null -m 3 "$(url "$1")"; fi
}

start() {
  url "$1" >/dev/null || exit 1
  if up "$1"; then echo "$1: already running"; return; fi
  case $1 in
    ollama) cmd=(ollama serve) ;;
    mcp)    cmd=(.venv/bin/python server.py) ;;
    n8n)    use_node24; cmd=(npx -y "$N8N") ;;
    app)    cmd=(.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
                 --server.headless true --browser.gatherUsageStats false
                 --server.enableCORS false --server.enableXsrfProtection false) ;;
  esac
  setsid nohup "${cmd[@]}" >"logs/$1.log" 2>&1 < /dev/null &
  echo $! >"logs/$1.pid"
  for _ in $(seq 150); do up "$1" && { echo "$1: started"; return; }; sleep 2; done
  echo "$1: did not start, see logs/$1.log"; return 1
}

stop() {
  if [ -f "logs/$1.pid" ]; then
    kill -- "-$(cat "logs/$1.pid")" 2>/dev/null
    for _ in $(seq 15); do up "$1" || break; sleep 1; done
    up "$1" && kill -9 -- "-$(cat "logs/$1.pid")" 2>/dev/null
    rm -f "logs/$1.pid"; echo "$1: stopped"
  else echo "$1: not started by this script"; fi
}

setup() {
  set -e
  if ! command -v ollama >/dev/null; then
    command -v zstd >/dev/null || { sudo apt-get update && sudo apt-get install -y zstd; }
    curl -fsSL https://ollama.com/install.sh | sh
  fi
  start ollama
  ollama pull qwen3.5:2b
  ollama pull all-minilm
  PY=$(command -v python3.12 || command -v python3)
  [ -d .venv ] || "$PY" -m venv .venv
  .venv/bin/python -m pip install -q -r requirements.txt
  .venv/bin/python -c "import store; store.init_db()"
  use_node24
  if up n8n; then echo "Stop n8n first: bash lab.sh stop n8n"; exit 1; fi
  npx -y "$N8N" import:credentials --input=n8n/credentials.json
  npx -y "$N8N" import:workflow --input=n8n/workflow.json
  npx -y "$N8N" publish:workflow --id=custSupport00001
  echo "Setup finished. Next: bash lab.sh start"
}

case $1 in
  setup)  setup ;;
  start)  for s in ${2:-ollama mcp n8n app}; do start "$s"; done ;;
  stop)   for s in ${2:-app n8n mcp ollama}; do stop "$s"; done ;;
  status) for s in ollama mcp n8n app; do up "$s" && echo "$s: up" || echo "$s: down"; done ;;
  *)      sed -n '2,3p' "$0" ;;
esac
