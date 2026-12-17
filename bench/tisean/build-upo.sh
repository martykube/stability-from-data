#!/bin/bash
# TISEAN 3.0.1 'upo' with f2c/fort77 on Ubuntu 24.04. ./configure rejects f77, so name it; link libf2c statically
# (the shared one brings an empty MAIN__ and the program exits silently).
set -e; cd /data/marty/tisean/src/Tisean_3.0.1/source_f
make FC=f77 FFLAGS="-O" ERRUNIT=0 libtsa.a libsla.a
for p in upo henon; do f77 -O -c $p.f -o $p.o; gcc -o /data/marty/tisean/bin/$p $p.o libtsa.a libsla.a /usr/lib/x86_64-linux-gnu/libf2c.a -lm; done
