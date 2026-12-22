#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Run the vendor's own host tests in a copy outside vendor/. About 10 s.
#   independent/commercial/bin/light independent/commercial/adapters/vesc/vendor_tests.sh
set -u
here=$(cd "$(dirname "$0")" && pwd); top=$(cd "$here/../.." && pwd); d=$top/build/vesc/hosttree
rm -rf "$d"; mkdir -p "$d"
rsync -a --exclude .git --exclude ChibiOS_3.0.5 --exclude lispBM "$top/vendor/bldc/" "$d/"
pass=0; fail=0
note() { if [ "$1" = 0 ]; then pass=$((pass+1)); echo "PASS $2"; else fail=$((fail+1)); echo "FAIL $2"; fi; }
for t in angles virtual_motor uavcan_vesc_frames; do     # these three check themselves
  (cd "$d/tests/$t" && make clean && make) >"$d/$t.log" 2>&1 && (cd "$d/tests/$t" && ./test) >>"$d/$t.log" 2>&1
  r=$?; [ $r = 0 ] && { grep -q "tests passed" "$d/$t.log"; r=$?; }; note $r "$t"
done
# The Makefile here names a file the vendor has since moved (util/utils_math.c) and a private
# googletest path, so "make" cannot work. Same test source, same code, system googletest.
# -fsingle-precision-constant is the vendor flag (its Makefile:13-27); without it 4 of 10 fail on literals.
(cd "$d/tests/utils_math" && make) >"$d/um_make.log" 2>&1 && echo "NOTE vendor utils_math Makefile works again" || echo "NOTE vendor utils_math Makefile is stale: $(grep -m1 'No rule' "$d/um_make.log" | sed 's/.*needed by/needed by/')"
(cd "$d/tests/utils_math" && gcc -std=gnu99 -fsingle-precision-constant -I. -I../.. -I../../util -c ../../util/utils_math.c -o um.o &&
 g++ -std=c++17 -fsingle-precision-constant -I. -I../.. -I../../util unittest.cpp um.o -lgtest -lgtest_main -lpthread -o ut && ./ut) >"$d/utils_math.log" 2>&1
note $? "utils_math (our build line; $(grep -m1 PASSED "$d/utils_math.log"))"
for t in float_serialization packet_recovery; do         # print-only programs: nothing to pass or fail
  (cd "$d/tests/$t" && make clean && make && ./test) >"$d/$t.log" 2>&1; echo "RAN  $t (prints only, exit $?)"
done
echo "$pass passed, $fail failed, 2 print-only"; [ $fail = 0 ]
