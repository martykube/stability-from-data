#!/bin/bash
# Draw every paper figure. ./make_all.sh --fake draws them from synthetic data (stamped FAKE DATA) into figures/out-fake/.
set -e; cd "$(dirname "$0")"; PY=${PY:-../.venv/bin/python}
[ "$1" = --fake ] && $PY fake_data.py
$PY fig01_benchmark.py
for f in fig0[2-8]_*.py tab01_wild.py; do $PY "$f" "$@"; done
