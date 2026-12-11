#!/bin/zsh
cd "$(dirname "$0")" || exit 1
if curl -fsS http://127.0.0.1:8790/api/status >/dev/null 2>&1; then
  open http://127.0.0.1:8790
  echo "排队地图助手已在浏览器中打开。"
  exit 0
fi
echo "排队地图助手正在启动。使用期间请保持此窗口打开。"
python3 server.py &
server_pid=$!
trap 'kill $server_pid 2>/dev/null' EXIT INT TERM
for attempt in {1..50}; do
  if curl -fsS http://127.0.0.1:8790/api/status >/dev/null 2>&1; then
    open http://127.0.0.1:8790
    wait $server_pid
    exit $?
  fi
  sleep 0.1
done
echo "本地服务启动失败，请检查上方错误信息。"
exit 1
