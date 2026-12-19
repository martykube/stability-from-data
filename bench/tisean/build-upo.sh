#!/bin/bash
# Build TISEAN's `upo` with FORTRAN 77 tools only (f2c + fort77; apt packages f2c and fort77), from
# https://github.com/DynamicsAndNeuralSystems/tisean (the maintained TISEAN) at a pinned commit, into bench/tisean/bin/upo. Works on any Ubuntu with those two packages; CI uses it.
# Traps: configure rejects f77 and silently skips the Fortran programs, so name fort77 (on GitHub's runners `f77`
# is gfortran); and the shared libf2c brings an empty MAIN__, so link the static one or `upo` exits silently with 0.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; src="$here/src"; commit=9677d0119cd170e1a77c1d034f3db8a69e48f898
url=https://github.com/DynamicsAndNeuralSystems/tisean.git
libf2c=$(ls /usr/lib/*/libf2c.a /usr/lib/libf2c.a 2>/dev/null | head -1 || true)
command -v fort77 >/dev/null && [ -n "$libf2c" ] || { echo "need the f2c and fort77 packages" >&2; exit 1; }
if [ ! -d "$src/.git" ]; then git clone -q "$url" "$src"; fi
git -C "$src" remote set-url origin "$url"
git -C "$src" cat-file -e "$commit^{commit}" 2>/dev/null || git -C "$src" fetch -q origin
git -C "$src" -c advice.detachedHead=false checkout -q "$commit"
(cd "$src" && CC=gcc FC=fort77 FFLAGS=-O LDFLAGS="$libf2c" ./configure --prefix="$here/inst" >"$here/build.log" 2>&1)
grep -q '^FC *= *fort77' "$src/Makefile" || { echo "configure did not take FC=fort77" >&2; exit 1; }
make -s -C "$src/source_f" libtsa.a libsla.a upo >>"$here/build.log" 2>&1 || { tail -20 "$here/build.log" >&2; exit 1; }
mkdir -p "$here/bin"; cp "$src/source_f/upo" "$here/bin/upo"
"$here/bin/upo" -h 2>&1 | grep -q 'unstable periodic' || { echo "upo built but prints nothing: shared libf2c?" >&2; exit 1; }
echo "built $here/bin/upo (TISEAN ${commit:0:7}, f2c/fort77)"
