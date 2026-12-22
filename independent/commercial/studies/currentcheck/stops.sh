#!/usr/bin/env bash
# stops.sh   the false-stop counts of CURRENTCHECK.md, AT_ONCE at a time (default 3), from any folder
cd "$(dirname "$0")/../../../.." || exit 2; export RTIMEOUT=${RTIMEOUT:-900}; M=independent.commercial.studies.currentcheck.stops
for w in tune choose score; do for b in c1 n1 x1; do independent/commercial/bin/heavy python3 -B -m $M bench $w $b || exit 1; done; done; independent/commercial/bin/heavy python3 -B -m $M bench score reve || exit 1
independent/commercial/bin/heavy bash -c "for i in \$(seq 0 8); do echo \$i/9; done | xargs -P 3 -I{} python3 -B -m $M moves {}" || exit 1
printf '%s\n' again motors top where | xargs -P 3 -I{} independent/commercial/bin/light python3 -B -m $M more {} || exit 1      # after the review; about 5 min
independent/commercial/bin/light python3 -B -m $M same || exit 1                 # needs the first version in build/currentcheck
independent/commercial/bin/light python3 -B -m $M table
