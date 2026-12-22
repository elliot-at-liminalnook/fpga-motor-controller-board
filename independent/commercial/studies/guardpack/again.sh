#!/usr/bin/env bash
# usage: again.sh PART SLICES      three light jobs at a time. PART: margins first, then score, speed, loose, brake, long, walk. SPDX-License-Identifier: MIT
cd "$(dirname "$0")/../../../.."; export RTIMEOUT=${RTIMEOUT:-1200}
seq 0 $(($2 - 1)) | xargs -P "${AT:-3}" -I{} independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.again "$1" {} "$2"
