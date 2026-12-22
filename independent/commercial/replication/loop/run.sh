#!/usr/bin/env bash
# Rebuild and rerun everything (each step < 60 s, single thread).
set -e; cd "$(dirname "$0")"; L=../../bin/light
mkdir -p build; $L g++ -O2 -std=c++17 -Wall -Wextra sim.cpp -o build/sim
$L python3 bandwidth.py; for p in noise1 noise2 noise3 noise4 motors deadtime; do $L python3 lowcurrent.py $p; done; $L python3 test_loop.py
