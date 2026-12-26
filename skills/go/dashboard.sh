#!/bin/sh
# sol-dashboard の起動確認と起動。使い方: dashboard.sh check | start
# 場所は SOL_DASHBOARD_DIR、なければ ~/.config/sol/dashboard-dir の 1 行目。ポートは SOL_DASHBOARD_PORT(既定 4321)。
port=${SOL_DASHBOARD_PORT:-4321}
url=http://127.0.0.1:$port/
config=$HOME/.config/sol/dashboard-dir
if [ ! -f "$config" ] && [ -f "$HOME/.claude/sol-dashboard-dir" ]; then config=$HOME/.claude/sol-dashboard-dir; fi
dir=${SOL_DASHBOARD_DIR:-}
if [ -z "$dir" ] && [ -f "$config" ]; then IFS= read -r dir < "$config"; fi

# 同じポートの別のサーバーは、起動中とみなさない。
running() { curl -fsS --max-time 2 "$url" 2>/dev/null | grep -q '<h1>sol-dashboard</h1>'; }

case ${1:-} in
  check)
    if running; then echo "running $url"
    elif [ -n "$dir" ] && [ -f "$dir/server.js" ]; then echo "stopped $dir"
    else echo unconfigured
    fi
    ;;
  start)
    if running; then echo "running $url"; exit 0; fi
    if [ -z "$dir" ] || [ ! -f "$dir/server.js" ]; then echo "sol-dashboard の場所が設定されていません: $config" >&2; exit 1; fi
    for bin in node curl; do
      command -v "$bin" >/dev/null || { echo "$bin が必要です" >&2; exit 1; }
    done
    node -e '
      const port = Number(process.argv[1])
      if (!Number.isInteger(port) || port < 1 || port > 65535) process.exit(1)
      const server = require("net").createServer()
      server.on("error", () => process.exit(1))
      server.listen(port, "127.0.0.1", () => server.close())
    ' "$port" || { echo "ポートが使用中または不正です: $port" >&2; exit 1; }
    cd "$dir" || exit 1
    log=$(mktemp "${TMPDIR:-/tmp}/sol-dashboard-$port.XXXXXX") || exit 1
    PORT=$port nohup node server.js > "$log" 2>&1 < /dev/null &
    pid=$!
    i=0
    while [ $i -lt 50 ] && kill -0 $pid 2>/dev/null; do
      if running; then echo "started $url (pid $pid)"; exit 0; fi
      sleep 0.1
      i=$((i + 1))
    done
    kill $pid 2>/dev/null
    echo "起動できませんでした。ログ: $log" >&2
    cat "$log" >&2
    exit 1
    ;;
  *)
    echo '使い方: dashboard.sh check | start' >&2
    exit 2
    ;;
esac
