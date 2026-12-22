#!/usr/bin/env bash
# Every sweep of the output-loop study, one short single-thread part after another. About 18 CPU minutes in all.
cd "$(dirname "$0")/../.." || exit 2
for s in bits:1 stiffness:2 linear:8 joint:17; do for p in $(seq "${s#*:}"); do bin/light python3 -B -m studies.outputloop.study "${s%:*}" "$p/${s#*:}" || exit 1; done; done
bin/light python3 -B -m studies.outputloop.study collect && bin/light python3 -B -m studies.outputloop.checks && bin/light python3 -B -m studies.outputloop.vendor_damping
