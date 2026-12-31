#!/usr/bin/env bash
# External code and weights for the pretrained models, at the versions pinned in bench/pinned.py, then verified
# against bench/ext/SHA256SUMS. Idempotent; safe to rerun.
#   bench/ext/fetch.sh            clone/checkout code into pinned.EXT (~/ext; set only there), build Panda's venv, fetch weights, verify
# Needs git, uv (for Panda's own environment, from its uv.lock) and the main venv (.venv) with huggingface_hub.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; repo="$(cd "$here/../.." && pwd)"
py="$repo/.venv/bin/python"
pin() { "$py" -c "import sys; sys.path.insert(0, '$repo/bench'); import pinned; print(*pinned.$1)"; }
EXT="$(pin EXT)"; mkdir -p "$EXT"
checkout() {  # name url commit
  local d="$EXT/$1"
  [ -d "$d/.git" ] || git clone -q "$2" "$d"
  git -C "$d" cat-file -e "$3^{commit}" 2>/dev/null || git -C "$d" fetch -q origin
  git -C "$d" -c advice.detachedHead=false checkout -q "$3"
  [ -z "$(git -C "$d" status --porcelain)" ] || { echo "$d has local changes"; exit 1; }
  echo "code   $1 at $(git -C "$d" rev-parse HEAD)"
}
read -r u c <<<"$(pin DYNAMIX_SRC)"; checkout DynaMix-python "$u" "$c"
read -r u c <<<"$(pin PANDA_SRC)"; checkout panda "$u" "$c"
(cd "$EXT/panda" && uv sync --frozen -q)
echo "venv   panda from its uv.lock"
"$py" - "$here/SHA256SUMS" <<'PY'
import sys, hashlib, os
sys.path.insert(0, os.path.join(os.path.dirname(sys.argv[1]), '..'))
import pinned
from huggingface_hub import hf_hub_download
rev = {pinned.DYNAMIX_HF[0]: pinned.DYNAMIX_HF[1], pinned.PANDA_HF[0]: pinned.PANDA_HF[1]}; bad = 0
for line in open(sys.argv[1]):
    digest, path = line.split(); org, name, fn = path.split('/', 2); repo = f'{org}/{name}'
    p = hf_hub_download(repo, fn, revision=rev[repo]); h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    ok = h == digest; bad += not ok; print(f"{'weights' if ok else 'MISMATCH'} {path} @ {rev[repo][:7]}")
sys.exit(1 if bad else 0)
PY
echo "all external code and weights match their pins"
