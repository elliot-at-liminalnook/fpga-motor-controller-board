#!/usr/bin/env bash
# indep2: run all study chunks sequentially as LIGHT jobs (each < 60 s, one at a time).
cd "$(dirname "$0")/../../../../.."
export PYTHONPATH=$PWD
O=revc/out/affordable/team/indep2
R=revc/force/affordable/team/run
for spec in "$@"; do
  job=${spec%%:*}; part=${spec#*:}
  if [ "$part" = "$spec" ]; then part=""; fi
  slip=""; case "$part" in s*) slip=${part#s}; part="";; esac
  echo "$(date +%T) $job $part" >> $O/chain.log
  SLIP=$slip PART=$part $R python3 -B -m revc.force.affordable.team.indep2.study $job >> $O/chain.log 2>&1 || echo "FAILED $spec" >> $O/chain.log
done
echo "$(date +%T) chain done" >> $O/chain.log
