#!/usr/bin/env bash
# Formal check of fpga/dual/rtl/tang25k_top.v, the gating between dual_top.v and the pins.
# Prints PASS/FAIL lines; exits 0 only if every proof on the real file passes AND every planted
# fault is caught.
#
# THE PROPERTIES (wrapper.v), with PLLA and dual_top black-boxed (all their outputs free, any value
# at every step, so LOCK and the PLL clock may glitch, stop or run at any rate):
#   ok_gate  while go is low: inh, inl, fpga_en, trip_reset and wdt_kick are all 0 at the pins
#   ok_hold  while go is low: dual_top's hold input is 1
#   ok_lock  while LOCK is low, go is low: go falls within 0 clocks of LOCK falling (no edge needed)
#   ok_spi   while go is low: adc_sclk and adc_mosi are 0 (extra)
# Proved by temporal induction (yosys "sat -tempinduct"): unbounded, for every reachable state.
#
# NOT COVERED: the tri-state pins (adc_cs_n, cs_drv_n, can_tx) being undriven while go is low;
# the PLL itself; dual_top's own behaviour; the instant between the end of loading and the design
# taking over; that go ever rises in real time (the 2^17-clock count is only shown reachable from a
# count started near its top, see "cover"); anything about the pins' electrical behaviour.
#
# usage: run.sh [path/to/tang25k_top.v]      (default: the project's fpga/dual/rtl/tang25k_top.v)
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TOP="${1:-$HERE/../../rtl/tang25k_top.v}"
TOP="$(cd "$(dirname "$TOP")" && pwd)/$(basename "$TOP")"
YOSYS="${YOSYS:-$HOME/.local/opt/arch-yosys/usr/bin/yosys}"
[ -x "$YOSYS" ] || YOSYS="$(command -v yosys || true)"
if [ -z "$YOSYS" ]; then echo "FAIL could not run: yosys not found"; exit 1; fi
WORK="$(mktemp -d "${TMPDIR:-/tmp}/tang25k-gating.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
cp "$HERE/stubs.v" "$HERE/wrapper.v" "$WORK/"
cd "$WORK"
NEAR="setattr -set init 17'h1fffc w:d.seen"
ALL="-prove ok_gate 1 -prove ok_hold 1 -prove ok_lock 1 -prove ok_spi 1"
SHOW="-show d.clk50,d.lock,d.seen,d.ok,d.clk36,d.ok36,go,hold,d.dual.inh,inh,d.dual.fpga_en,fpga_en,d.dual.wdt_kick,wdt_kick"
bad=0

model() {  # model <top file> <name> <init line> -> writes <name>.ys
    sed -e "s#@TOP@#$1#" -e "s#@INIT@#$3#" "$HERE/prove.ys" > "$2.ys"
}
prove() {  # prove <name> <props>: 0 if proved (induction step proven), 1 otherwise
    "$YOSYS" -p "script $1.ys; sat -tempinduct $2 -set-init-zero -maxsteps 20 $SHOW -dump_vcd $1.vcd" > "$1.log" 2>&1
    grep -q "Induction step proven: SUCCESS!" "$1.log"
}
trace() {  # the counterexample as one line per solver step (seen in hex, the rest in binary)
    sed -n '/model found/,/Dumping SAT model/p' "$1" | grep -E "^ +[0-9]+ [\\]" | awk '
        { t=$1; n=$2; sub(/^[\\]/,"",n); sub(/^d[.]/,"",n); v=(n=="seen")?$4:$5
          if (!(n in seen_name)) { seen_name[n]=1; names[++k]=n }
          val[t,n]=v; if (t>T) T=t }
        END { printf "        %4s", "step"; for (i=1;i<=k;i++) printf " %*s", (length(names[i])>6?length(names[i]):6), names[i]; print ""
              for (t=1;t<=T;t++) { printf "        %4d", t
                  for (i=1;i<=k;i++) printf " %*s", (length(names[i])>6?length(names[i]):6), val[t,names[i]]; print "" } }'
}
had_cex() {  # the base case found a real counterexample trace (not a tool error)
    grep -q "SAT temporal induction proof finished - model found" "$1.log" || grep -q "model found" "$1.log"
}

# 1. the real file, from power-up values and from a counter near its top
for init in power_up near_top; do
    line=""; [ $init = near_top ] && line="$NEAR"
    model "$TOP" real_$init "$line"
    if prove real_$init "$ALL"; then
        echo "PASS real tang25k_top.v ($init): ok_gate ok_hold ok_lock ok_spi proved by induction"
    else
        echo "FAIL real tang25k_top.v ($init): see trace below"; bad=1
        trace real_$init.log
    fi
done

# 2. cover: go can rise at all (so the properties are not true only because go never rises)
model "$TOP" cover "$NEAR"
if "$YOSYS" -p "script cover.ys; sat -seq 14 -set-init-zero -set-at 14 go 1" > cover.log 2>&1 \
   && grep -q "SAT solving finished - model found" cover.log; then
    echo "PASS cover: go reaches 1 (counter started at 0x1fffc: 3 more clk50 edges to the top, 1 to set ok, 2 clk36 edges)"
else
    echo "FAIL cover: go cannot be reached; the proofs would be vacuous"; bad=1
fi

# 3. planted faults: each must make its property fail with a counterexample from a reachable state
fault() {  # fault <name> <property> <sed expression> <what it does>
    sed -e "$3" "$TOP" > "$1.v"
    if cmp -s "$TOP" "$1.v"; then echo "FAIL fault $1: not planted (the text it edits has changed)"; bad=1; return; fi
    model "$WORK/$1.v" "$1" "$NEAR"
    if prove "$1" "-prove $2 1"; then
        echo "FAIL fault $1 ($4): NOT caught, $2 still proved"; bad=1
    elif had_cex "$1"; then
        echo "PASS fault $1 ($4): caught, $2 fails; trace:"
        trace "$1.log"
    else
        echo "FAIL fault $1: the run did not finish with a counterexample (tool error?):"; tail -5 "$1.log"; bad=1
    fi
}
fault ungated_wdt    ok_gate 's/assign wdt_kick   = d_wdt_kick   & go;/assign wdt_kick   = d_wdt_kick;/' \
      "wdt_kick not gated by go"
fault early_fpga_en  ok_gate 's/assign fpga_en    = d_fpga_en    & {2{go}};/assign fpga_en    = d_fpga_en    \& {2{ok36[0]}};/' \
      "fpga_en gated by the first sync register, one clk36 early"
fault hold_inverted  ok_hold 's/\.hold(!go)/.hold(go)/' \
      "dual_top's hold driven by go, not !go"
fault sync_lock_clr  ok_lock 's/always @(posedge clk50 or negedge lock)/always @(posedge clk50)/' \
      "LOCK clears the counter and ok only on a clk50 edge"
fault sync_ok_clr    ok_lock 's/always @(posedge clk36 or negedge ok)/always @(posedge clk36)/' \
      "ok clears the two sync registers only on a clk36 edge"

if [ $bad = 0 ]; then echo "PASS tang25k-gating: all proofs pass, all planted faults caught"; exit 0
else echo "FAIL tang25k-gating"; exit 1; fi
