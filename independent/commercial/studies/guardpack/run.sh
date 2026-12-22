#!/usr/bin/env bash
# usage: run.sh go|bad PART SLICES      three light jobs at a time. PART: heavy_dev, heavy_con, arm_con, work_con, armwork_con, bad_con. SPDX-License-Identifier: MIT
cd "$(dirname "$0")/../../../.."; export RTIMEOUT=${RTIMEOUT:-600}
seq 0 $(($3 - 1)) | xargs -P "${AT:-3}" -I{} independent/commercial/bin/light python3 -B -m independent.commercial.studies.guardpack.study "$1" "$2" {} "$3"
