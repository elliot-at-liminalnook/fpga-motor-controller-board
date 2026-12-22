#!/usr/bin/env bash
# Re-run two of Revision E's six test devices with its own code, one motor at a time.
cd "$(dirname "$0")/../.." || exit 2
for i in 3480 3481; do for k in M83 MJ BW GBM D50 D63 N34 MAD; do bin/light python3 -B -m studies.fastloop.repro $i $k || echo "FAILED $i $k"; done; done
bin/light python3 -B -m studies.fastloop.repro join
