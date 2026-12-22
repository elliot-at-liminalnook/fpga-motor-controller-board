#!/usr/bin/env bash
# Every joint test as short single-thread jobs, each under about a minute. Two ways to run it, also at the same time:
#   studies/fastloop/all.sh                        one job after another, each under bin/light
#   bin/heavy studies/fastloop/all.sh heavy        four at once in the shared queue
# A job claims its part first, so nothing runs twice. FRESH=1 forgets earlier claims. Then: ... study join
cd "$(dirname "$0")/../.." || exit 2
claim=build/fastloop/claims; [ "${FRESH:-0}" = 1 ] && rm -rf "$claim" build/fastloop/parts; mkdir -p "$claim"
jobs_() {
  for j in dd_light dd_low dd_mj; do for i in 6 7 8 9 10 11; do echo "strong|$j|$i"; done; done
  for j in dd_light dd_low dd_arm dd_mj dd_mj_short dd_finger cable planetary planetary_small; do for p in 0 1 2; do echo "sweep|$j|$p"; done; done
  for j in dd_light dd_low dd_arm dd_mj dd_mj_short dd_finger dd_extreme cable planetary planetary_small spur tendon; do for t in 'press' 'press_hard' 'touch' 'hit' 'shake' 'shake_hard' 'crash'; do echo "grid|$j|$t"; done; done
  for j in dd_light dd_low; do echo "grid|$j|shake_big"; done
  echo imposed
  for j in dd_light dd_mj; do for p in 0 1 2 3; do echo "vary|$j|$p"; done; done
  for j in dd_light dd_low dd_mj planetary; do for i in 0 1 2 3 4 5; do echo "units|$j|$i"; done; done
  for j in dd_light dd_low dd_mj dd_finger dd_extreme cable; do for d in 'Rev E 60 kHz fast' 'Rev E 60 kHz delayed' 'Rev E revised 20 kHz' 'moteus n1 20 kHz, as calibrated' 'moteus n1 60 kHz, fast settings' 'VESC 6, tuned'; do echo "stiff|$j|$d"; done; done
  for j in dd_light dd_low dd_mj dd_mj_short dd_arm cable planetary planetary_small spur tendon; do echo "noise|$j"; done
}
one() { mkdir "build/fastloop/claims/${1//[|, ]/_}" 2>/dev/null || exit 0; IFS='|' read -ra a <<<"$1"; $RUN python3 -B -m studies.fastloop.study "${a[@]}" || { echo "FAILED $1"; }; }
export -f one
if [ "$1" = heavy ]; then export RUN= OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1; jobs_ | xargs -d '\n' -P 4 -I{} bash -c 'one "{}"'
else export RUN=bin/light; jobs_ | xargs -d '\n' -P 1 -I{} bash -c 'one "{}"'; fi
