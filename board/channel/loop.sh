#!/bin/bash
# The quick loop: build the board, check it, and print a short summary.
#
#   ./loop.sh            place, route, then every check in check.py
#   ./loop.sh place      place the parts only and ask KiCad about overlaps (a few seconds)
#
# Nothing is checked more lightly here than in check.py: this runs check.py itself and picks lines out of
# what it prints. The full output of both steps is kept in out/loop-layout.log and out/loop-check.log.
# The last line says PASS only if layout.py left no problems and check.py passed every line.
cd "$(dirname "$0")" || exit 1
mkdir -p out
began=$SECONDS

if [ "$1" = "place" ]; then
    python3 layout.py --stop-after=place 2>/dev/null | tee out/loop-layout.log | grep -E "placed|PROBLEM|problem\(s\)"
    kicad-cli pcb drc --severity-error --format json -o out/drc-place.json kicad/channel.kicad_pcb >/dev/null 2>&1
    python3 - <<'PY'
import collections, json
found = collections.Counter(v["type"] for v in json.load(open("out/drc-place.json"))["violations"])
bad = {k: found[k] for k in ("courtyards_overlap", "shorting_items") if found[k]}
print("  overlapping or shorted parts:", bad or "none")
PY
    echo "  $((SECONDS - began)) s (parts placed only: nothing is routed, and kicad/channel.kicad_pcb now holds the unrouted board)"
    exit 0
fi

python3 layout.py > out/loop-layout.log 2>/dev/null
layout_status=$?
laid=$((SECONDS - began))
python3 check.py > out/loop-check.log 2>/dev/null
check_status=$?

grep -E "PROBLEM|problem\(s\) left|seconds by stage" out/loop-layout.log
[ $layout_status -ne 0 ] && echo "  layout.py stopped with an error (status $layout_status): see out/loop-layout.log"
grep -E "rule check errors|connections not yet routed|schematic against board|within every limit|NOT as it stands|isolation gap|plane under signal|decoupling:|gate driver capacitors|bus capacitors|bulk capacitors" out/loop-check.log | cut -c1-170
echo "  check.py: $(grep -c '^  PASS' out/loop-check.log) lines PASS, $(grep -c 'FAIL' out/loop-check.log) FAIL"
grep "FAIL" out/loop-check.log | cut -c1-170
echo "  layout $laid s, checks $((SECONDS - began - laid)) s"
if [ $layout_status -eq 0 ] && [ $check_status -eq 0 ] && grep -q "^0 problem(s)" out/loop-layout.log; then
    echo "PASS"
else
    echo "FAIL"; exit 1
fi
