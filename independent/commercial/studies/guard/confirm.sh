#!/usr/bin/env bash
# The final runs on fresh machines. SPDX-License-Identifier: MIT        usage: confirm.sh faults | hours | stress | margins
# History, 2026-12-22. A first design met faults on machines 0-2 (results/faults_heavy_first.json). A second failed on arm machines 0-319 (results/fresh_arm_first.json) and passed on
# 320-2819 (results/second_arm.json), with a counter that had two mistakes and a spread that could not reach the new limit. This is the third design: GUARD.md, "What changed".
# faults: heavy machines 103-105 and arm machine 102. hours: arm machines 3000-3299 with every arrangement, 3300-4399 with b and f, heavy joints 1000-1199. None opened before.
# margins: the maker's own code on 30 healthy arms, how near each check comes to its limit. These machines (selection 20-49) had been run once by the reviewer.
# stress: harsher conditions than assumed, 50 machines each, the same machines in every row. Only large differences mean something.
cd "$(dirname "$0")/../../../.."; export FRESH=fresh4; case $1 in
faults) for i in $(seq 0 11); do echo "faults third_heavy heavy 3 $i 12 confirmation abcdfe 103"; done; for i in $(seq 0 11); do echo "faults third_arm arm 1 $i 12 confirmation df 102"; done;;
hours) for i in $(seq 3000 20 3280); do echo "hours third_all confirmation arm $i 20 1 1"; done; for i in $(seq 3300 25 4375); do echo "hours third_bf confirmation arm $i 25 1 1 only=36"; done
   for i in 1000 1050 1100 1150; do echo "hours third_joint heavy heavy $i 50 1 1"; done;;
margins) for i in $(seq 0 39); do echo "margins $i 40 20 30"; done;;
stress) for x in hard:bump_n=20,bump_max=120 loss1:loss=.01 loss3:loss=.03 loss10:loss=.1 block:block_ms=20 cold:cold=3 brake:brake_ms=40 wire5:wire_ms=5 wire20:wire_ms=20 hot60:r_hi=.6 hot100:r_hi=1.; do
   for i in 0 25; do echo "hours stress_${x%%:*} sweep arm $i 25 1 1 only=38 $(tr , " " <<< "${x#*:}")"; done; done;;
esac | xargs -P "${AT:-4}" -L1 env RTIMEOUT=900 independent/commercial/bin/light python3 -B -m independent.commercial.studies.guard.study
