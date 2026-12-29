#!/bin/bash
# Run before any evaluation and before pushing: each method's notebook must run, and must agree with the code in bench/.
# Usage: ./check.sh            check only, changes nothing
#        ./check.sh --update   also save the fresh outputs into the notebooks
# Cross-checks and notebooks run in parallel, JOBS at a time (default: one per CPU); each has its own log, and any
# failure prints its log and fails the whole check.
set -euo pipefail
cd "$(dirname "$0")"; PY="$PWD/.venv/bin/python"; OUT=$(mktemp -d); trap 'rm -rf "$OUT"' EXIT
export PY OUT UPDATE="${1:-}" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# TISEAN upo (FORTRAN 77 build) for its notebook and cross-check
[ -n "${TISEAN_UPO:-}" ] || [ -x bench/tisean/bin/upo ] || ./bench/tisean/build-upo.sh
if /usr/bin/grep -nE '@@[A-Z]+@@' notebooks/*.ipynb | cut -c1-120 | /usr/bin/grep .; then echo "FAILED: unfilled placeholder"; exit 1; fi
one() {
  local f=$1 log="$OUT/$(echo "$1" | tr / _).log" t0=$SECONDS
  case $f in
    bench/*) (cd bench && "$PY" "$(basename "$f")") >"$log" 2>&1 ;;
    *) if [ "$UPDATE" = --update ]; then w=(--inplace); else w=(--output-dir "$OUT/nb-$(basename "$f" .ipynb)"); fi
       "$PY" -m nbconvert --to notebook --execute "${w[@]}" "$f" >"$log" 2>&1 ;;
  esac && { echo "ok   $f ($((SECONDS - t0)) s)"; return 0; }
  echo "FAILED: $f ($((SECONDS - t0)) s)"; tail -25 "$log"; return 1
}
export -f one
# slowest first, so the long ones start at once
ls -S notebooks/*.ipynb bench/crosscheck_*.py | xargs -P "${JOBS:-$(nproc)}" -I{} bash -c 'one "$@"' _ {} \
  || { echo "SOME CHECKS FAILED"; exit 1; }
echo "ALL CHECKS PASSED"
