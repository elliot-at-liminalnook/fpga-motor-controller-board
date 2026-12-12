# Differential receiver to FPGA

Run `python3 sim/28_encoder_path/run.py`. This test builds the same
encoder_guard and quad_enc used by both channels. The host and the rest
of the control loop are outside this test. See [harness](../../board/dual/HARNESS.md)
for the reference sensor and [port checks](../19_encoder_ports/README.md)
for the separate SPICE runs.

A 36 MHz model samples three differential pairs. On each pair it solves
a 20 Ω source on each leg, bias and 4 kΩ receiver input loads, then
the series 120 Ω and 10 nF response. It offsets common mode by ±1.5 V,
injects ±150 mV noise per leg in opposition and applies ±200 mV receiver
thresholds. The test assumes an initial 2 V differential drive, 5 ns
cable delay and 20–26 ns receiver delay. The 6 ns channel skew is from
[TI AM26LV32E](https://www.ti.com/lit/ds/symlink/am26lv32e.pdf) p6.
The ±0.24 count edge variation is a test input. Measure actual jitter,
rise times, reflections and ground offsets on the installed harness.

At 30,000 rpm the 8,192-count model gives 4,096,000 steps/s, or
8.79 clocks per step. Two turns plus 331 steps must end at count
331 forward or 7,861 reverse, regardless of starting phase. The
test repeats at 15,660 and 19,040 rpm. These are sensor stimuli.
Neither the motor nor the mechanical installation is rated here.

Bit 13 of each channel's status now includes an illegal A/B transition,
an index missing over 8,208 counts of signed travel, an index high over
16 counts of travel, and a later index more than 16 counts from the
first one. Bit 14 records a filtered rising edge. Neither an index nor
an idle fault clear resets the position counter. Verify alignment again
after any sensor fault. Do not reuse an offset after unobserved motion.

A stable code with no motion may be a disconnected cable. A loss looking
like one legal transition can go undetected. An offset present from the
first index and small slips inside the acceptance window can also escape.
Check position mechanically and perform a monitored rotation with gate
drive inhibited before using closed-loop torque. A load-bearing joint
needs its independent mechanical support throughout.
