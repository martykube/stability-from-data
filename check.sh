#!/bin/bash
# Run before any evaluation and before pushing: each method's notebook must run, and must agree with the code in bench/.
# Usage: ./check.sh            check only, changes nothing
#        ./check.sh --update   also save the fresh outputs into the notebooks
set -euo pipefail
cd "$(dirname "$0")"; PY="$PWD/.venv/bin/python"; OUT=$(mktemp -d); trap 'rm -rf "$OUT"' EXIT
# TISEAN upo (FORTRAN 77 build) for its notebook and cross-check
[ -n "${TISEAN_UPO:-}" ] || [ -x bench/tisean/bin/upo ] || ./bench/tisean/build-upo.sh
if /usr/bin/grep -nE '@@[A-Z]+@@' notebooks/*.ipynb | cut -c1-120 | /usr/bin/grep .; then echo "FAILED: unfilled placeholder"; exit 1; fi
for f in bench/crosscheck_*.py; do echo "== $f"; (cd bench && "$PY" "$(basename "$f")"); done
for n in notebooks/*.ipynb; do
  echo "== $n"
  if [ "${1:-}" = --update ]; then where=(--inplace); else where=(--output-dir "$OUT"); fi
  "$PY" -m nbconvert --to notebook --execute "${where[@]}" "$n" 2>"$OUT/log" || { tail -25 "$OUT/log"; echo "FAILED: $n"; exit 1; }
done
echo "ALL CHECKS PASSED"
