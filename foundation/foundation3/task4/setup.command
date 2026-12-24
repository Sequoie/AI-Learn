#!/bin/zsh
set -eu
cd "${0:A:h}"
mkdir -p .runtime/tmp
export TMPDIR="$PWD/.runtime/tmp" PIP_CACHE_DIR="$PWD/.runtime/pip" npm_config_cache="$PWD/.runtime/npm" PYTHONNOUSERSITE=1
unset PYTHONPATH PYTHONHOME
[[ -x .venv/bin/python ]] || python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
.venv/bin/python -m pip check
test -s node_modules/vue/dist/vue.global.prod.js
echo 'Memento 依赖就绪'
