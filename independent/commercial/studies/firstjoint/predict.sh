#!/usr/bin/env bash
# Blind prediction for the first joint. Run it again, with a new hash, whenever the robot file or the simulator changes, and before any recording.
cd "$(dirname "$0")/../.." || exit 2; rm -rf build/firstjoint/draws
one() { for _ in $(seq 30); do bin/light python3 -B -m studies.firstjoint.predict work; r=$?; [ $r = 3 ] || return $r; done; }
one & one & one & wait
bin/light python3 -B -m studies.firstjoint.predict freeze
