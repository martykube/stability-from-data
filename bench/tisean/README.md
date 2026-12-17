# TISEAN 3.0.1 `upo`

Not included here (GPL v2 or later; get it from the authors): https://www.pks.mpg.de/tisean/TISEAN_3.0.1.tar.gz
sha256 `cd6662505a2e411218f5d34ccb8bf206a6148b6c79b1cc8e4fa4dc11dfd00534`

Built on Ubuntu 24.04 with the packages `f2c` and `fort77`: unpack under `/data/marty/tisean/src`, run `./configure`, then `build-upo.sh`.

Two traps: `configure` says it finds no Fortran compiler and make then skips `upo` without an error; and with the shared libf2c the program exits silently with code 0. If `upo -h` prints nothing, you have the second one.

First test, 2026-12-16, `upo -m2 -v<bandwidth> -p1 -n300`: 2000 Henon points (true 0.6314, |eigenvalue| 1.924), 4000 Ikeda points (true 0.5328, 2.39).

| Bandwidth | Henon point, eigenvalue | Henon 1 % noise | Ikeda |
|---|---|---|---|
| 0.03 | 0.6340, 1.52 | 0.6378, 1.50 | 0.5270, 1.81 |
| 0.1 | 0.6398, 2.07 | 0.6392, 2.09 | 0.5392, 1.50 |
| 0.2 | 0.6500, 2.07 | 0.6498, 2.07 | 0.5525, 1.28 |

It reports the size of the unstable eigenvalue only, not its sign or the others.

The maintained version, https://github.com/DynamicsAndNeuralSystems/tisean (commit 9d57fbc, University of Sydney), gave byte-identical `upo` output to our 3.0.1 build on all nine cases above (2026-12-16). `upo.f` differs only in its copyright line. Readers should use that one.
