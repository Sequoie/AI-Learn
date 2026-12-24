#!/bin/zsh
set -eu
cd "${0:A:h}"
if [[ ! -x .venv/bin/python || ! -s node_modules/vue/dist/vue.global.prod.js ]]; then
  zsh setup.command
fi
.venv/bin/python -m unittest tests.test_api -v
echo '浏览器打开 http://127.0.0.1:8765/ ，按 Ctrl+C 停止服务'
exec .venv/bin/python -m uvicorn backend.main:app_factory --factory --host 127.0.0.1 --port 8765
