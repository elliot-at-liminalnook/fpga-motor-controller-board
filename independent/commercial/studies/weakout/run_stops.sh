#!/bin/sh
# Healthy machines, scored once with frozen limits. AT_ONCE jobs at a time (default 4), each a minute or two on one thread. SPDX-License-Identifier: MIT
cd "$(dirname "$0")/../../../.." || exit 1; export RTIMEOUT=${RTIMEOUT:-600}; M=independent.commercial.studies.weakout.stops
n=$(python3 -B -c "from $M import JOBS; print(len(JOBS))"); seq 0 $((n - 1)) | xargs -P "${AT_ONCE:-4}" -I{} independent/commercial/bin/light python3 -B -m $M job {}
