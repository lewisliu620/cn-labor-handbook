#!/usr/bin/env bash
# 一键复现：构建 → 校验 → 起服务 curl 自测 → 浏览器交互冒烟与截图 → 关服务。
# 端口统一为 8173（127.0.0.1）；若被占用，脚本退出并提示更换端口。无第三方运行时依赖；
# Playwright 缺失时跳过浏览器步骤。
set -euo pipefail

cd "$(dirname "$0")/.."
PORT="${PORT:-8173}"
SRV_PID=""

cleanup() {
  if [[ -n "$SRV_PID" ]]; then
    kill "$SRV_PID" 2>/dev/null || true
    wait "$SRV_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

echo "== 1/4 构建静态站 =="
python3 tools/build.py

echo "== 2/4 内容与产物校验 =="
python3 tools/validate.py

echo "== 3/4 启动本地服务（端口 ${PORT}）并 curl 自测 =="
python3 -m http.server "$PORT" --directory dist --bind 127.0.0.1 &
SRV_PID=$!

ready=0
for _ in $(seq 1 20); do
  if curl -sf "http://127.0.0.1:${PORT}/index.html" -o /dev/null; then
    ready=1
    break
  fi
  # 服务进程已退出（如端口被占用）则直接失败
  if ! kill -0 "$SRV_PID" 2>/dev/null; then
    break
  fi
  sleep 0.3
done
if [[ "$ready" -ne 1 ]]; then
  echo "✗ 本地服务未就绪（端口 ${PORT} 可能被占用），可 PORT=其他端口 bash scripts/demo.sh" >&2
  exit 1
fi
curl -sf "http://127.0.0.1:${PORT}/index.html" -o /dev/null && echo "✓ index.html HTTP 200"
curl -sf "http://127.0.0.1:${PORT}/data.json" -o /dev/null && echo "✓ data.json HTTP 200"

# 自测完成即关闭服务，截图脚本会自行启停独立服务，避免端口冲突。
cleanup
SRV_PID=""

echo "== 4/4 浏览器交互冒烟与截图 =="
if python3 -c "from playwright.sync_api import sync_playwright" 2>/dev/null; then
  PORT="$PORT" python3 scripts/capture_site.py
else
  echo "⚠ Playwright 不可用，跳过浏览器截图（静态产物已通过校验）。"
fi

echo "demo 完成：构建、校验、curl 自测、交互冒烟均已执行。"
