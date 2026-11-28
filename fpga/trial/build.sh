#!/bin/sh
# Build the trial design for the iCE40UP5K (48-pin QFN). Heavy steps run under a memory cap.
set -e
cd "$(dirname "$0")"
mkdir -p build
CAP="systemd-run --user --scope -q -p MemoryMax=2500M -p MemorySwapMax=0"
(cd rtl && $CAP yosys -q -l ../build/yosys.log -p "read_verilog trial_top.v pwm3.v adc_spi.v quad_enc.v uart.v foc_core.v safety.v regs.v; synth_ice40 -top trial_top -dsp -json ../build/trial.json")
if grep -E "implicitly declared|out of bounds|is assigned in a block" build/yosys.log; then echo "yosys warnings that mean a mistake"; exit 1; fi
$CAP nextpnr-ice40 --up5k --package sg48 --json build/trial.json --asc build/trial.asc --freq 36 --seed 1 --timing-allow-fail -l build/nextpnr.log -q 2>/dev/null
icepack build/trial.asc build/trial.bin
