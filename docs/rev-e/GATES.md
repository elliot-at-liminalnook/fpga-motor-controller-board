# Price a stocked driver, then test its own pins

**A $24.72 saving changes the protection and power questions.** [TI LMG1205YFXR](https://www.ti.com/lit/ds/symlink/lmg1205.pdf) had a credible [supply route](SOURCING.md). It kept the four-axis motion. Its gate supply can fall too low during rapid braking and an output pin can exceed the driver rating at ordinary bus voltage. Keep it as a conditional challenger. See the [damping investigation](RETURN-PATH.md) before pursuing it.

[Study definition](GATES-TEST.md) · [Driver sources](../../reve/reference/drivers.tsv) · [Receipt](../../reve/evidence/drivers-sources.json) · [128 groups](../../reve/evidence/driver_check-groups.csv) · [Cost](PRICE.md)

## Matching motion can hide an impossible shutdown budget

Each group has four M8325s motors with the [same demand and short supply paths](PAIRS.md). Eight groups repeat and eight are new. All 96 nominal groups tracked within 0.4% mean error after 2 ms. The largest phase peak was 55.69 A. The older timing definitions reproduced the previous cases exactly. All 16 new challenges at 41.7 V across the LMG1205 and UCC27282 failed the voltage screen. Compare each set of 16 at 42 V below.

| Drive | Assumed propagation / transition / off interval, ns | Lowest local voltage | Assumed withdrawal after comparator | Time left to 72 A |
|---|---:|---:|---:|---:|
| EPC2361 original | 25 / 6 / 60 | 40.452 V | 120 ns | 129 ns |
| CSD19532 original | 80 / 35 / 180 | 40.428 V | 120 ns | 129 ns |
| CSD19532 + DRV8353 | 200 / 42 / 180 | 40.422 V | 265 ns | **−16 ns** |
| CSD19532 + UCC27282 | 30 / 35 / 100 | 40.434 V | 120 ns | 129 ns |
| EPC2361 + LMG1205 | 35 / 9 / 60 | 40.452 V | 120 ns | 129 ns |
| EPC2361 + slower LMG1205 | 50 / 15 / 75 | 40.451 V | 140 ns | 109 ns |

The controller sees the nominal stage parameters. The independent plant varies propagation ±10%, transition time by −30% to +35%, off time ±12% and skew ±7.5 ns. Switching transitions depend on the load. The [forced fault](FORCED.md) calculation assumes up to 256 rad/s at the motor and 55 V, above the 240 rad/s test. Its 10.78 A/µs bound and earlier threshold leave about 249 ns for everything after the comparator. The independent bound ignores any help from digital alarms. The price uses two [TLV3202](https://www.ti.com/lit/ds/symlink/tlv3202.pdf#page=5) channels per phase. The [6 mV offset allowance within 10.7 mV](../rev-c/TRIP-PAIR.md) and 55 ns test point already cover the dual-package figures, subject to actual overdrive, loading and hysteresis. The two channels share failure modes.

- [DRV8353 pp. 11–13 and 37](https://www.ti.com/lit/ds/symlink/drv8353.pdf#page=11) lists 200 ns typical command propagation and up to 2 V/ns switching-node slew. Assume an additional 65 ns transport and gate removal to test the cost of that delay. The estimate reaches 72.18 A. The 42 ns transition screens a 55 V average slope including 30% less time. It does not bound ringing. The [CSD19532](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf#page=2) 62 nC maximum test at 10 V implies 11.16 mA across three gates at 60 kHz, below 25 mA, with actual voltage and package heat still to check. Verify the independent input override separately from enable and fault reset.
- [UCC27282](https://www.ti.com/lit/ds/symlink/ucc27282.pdf#page=6) gives 30 ns maximum command propagation and 7 ns mismatch under stated conditions. Input interlock and enable help. Three [VSON UCC27282DRCR](https://jlcpcb.com/partdetail/C2677035) parts cost $38.39 per axis at 73 from the inspected listing. The cheaper [SOIC route](https://jlcpcb.com/partdetail/C2867844) had only three. Check that the exact package exposes the required inputs.
- [LMG1205 pp. 4–6](https://www.ti.com/lit/ds/symlink/lmg1205.pdf#page=4) lists 35 ns typical turn-on, 50 ns maximum and 8 ns matching. The high and low logic inputs are independent. Provide an independent hard block on both commands. Do not budget a built-in interlock or software-only reset.

These are separate [timing sensitivities](../../reve/evidence/driver_check-stop.csv). No manufacturer guarantees the complete command, sensing and veto path.

## The moving gate supply sets an additional speed limit

A high-side switch needs a supply above its moving source. The driver refills a small capacitor while the lower transistor conducts. At high speed a long upper pulse leaves little time to restore that charge. The LMG1205 specifies 4–5.5 V between its floating supply and switching node. Its internal clamp opens a switch between 4.5 and 5.25 V. An external bootstrap diode would bypass it. Remove the old external diode from the cost estimate and model the internal path separately.

The [supply solver](../../reve/lab/recharge.py) reads 60 kHz pulses from a stiff 42 V dynamometer. This uses the same current requests, gearing and 8 A change limit, with the plain winding controller. The quarter correction and the shared source are absent here. Four new-group motor IDs face 0, ±24, 32 and 36 rad/s. The last eight jobs intentionally challenge speed beyond the selected duty. They confer no authorization.

| LMG1205 assumption | Supply | Effective storage | Lowest at 0 or ±24 rad/s | Paths below 4 V out of 12 |
|---|---:|---:|---:|---:|
| Typical | 5.00 V | 1 µF | 4.373 V | 0 |
| Combined stress | 4.75 V | 1 µF | 3.655 V | 12 |
| Combined stress | 5.05 V | 1 µF | 3.955 V | 6 |
| Combined stress | 5.15 V | 1 µF | 4.055 V | 0 |
| Combined stress | 5.15 V | 2.2 µF | 4.138 V | 0 |

For 1 µF take the worst start, middle or end-current approximation. At 5.15 V, eight ordinary jobs still drew peaks above the 100 mA diode data point. At 2.2 µF the midpoint model reached 94.45 mA. At 36 rad/s the same model reached 189 mA, only 3.70 V and a 92% duty cycle. A 470 nF trial fell to 3.90 V even at the lower speeds. This limits the driver choice even if the voltage across the motor and the measured torque look fine.

Draw a 34 nC switching packet plus 4 nC diode, 0.7 nC dynamics, 9 mA gate leakage, 1 mA reverse allowance and 2.5 mA bias under stress. Use two published diode points and incremental slope at high current, a 0.7 Ω charging path and 53 ns lost refresh. The effective storage is after bias and temperature. A catalog 2.2 µF alone cannot guarantee it. For UCC27282 at 11.4 V, 2.2 µF and stressed assumptions, the ordinary center estimate kept at least 10.13 V, compared with the 10 V transistor characterization point. One microfarad can exceed the 80 mA diode data point. Inspect each [charge estimate](../../reve/evidence/recharge-tests.csv.gz).

The calculation starts charged. It removes the entire charge packet before refill and limits the upper charge by an idealized clamp. The time coverage, upper gate leakage, abrupt clamp opening, per-edge replenishment, startup current and high-side enable require direct tests. The simulated commands keep running after a failed comparison. A [separate midpoint calculation](../../reve/evidence/recharge-fixed.csv) closed 24 periodic checks within 0.08 µV. That agreement verifies arithmetic, not the diode curve.

## Two credible current curves disagree about the output

For 1 nF, fitting the [static examples](../../reve/evidence/small_edge-stages.csv) at 100 mA and peak current predicts rise and fall times of 5.53 and 1.49 ns. Fitting the published 7 and 3.5 ns switching examples instead gives lower peak drive. Compare both smooth approximations and cross their strengths. Neither represents the manufacturer's internal circuit. Both driver output pins are treated as tied with a single external resistor. Output capacitance, transient pin current, internal clamps and interconnect behavior require characterization.

Run [171 pairs of opposing edges](../../reve/evidence/small_edge-cases.csv.gz) including refinements using the previous nonlinear EPC2361 model. All 90 [refinement or second-solver checks](../../reve/evidence/small_edge-comparison.csv) met the previous numerical limits. Maximum discrepancy in pin minimum was 0.032 mV. At 55 V with strong charge, weak discharge and a 3 nH loop the computed minimum was **−0.385 V**, versus −0.3 V absolute. At 47 V a nominally passing case reached −0.299 V. Resolve the [output return path](RETURN-PATH.md) before relying on a driver substitution.

[Regression](../../reve/tests/test_gate_paths.py) · [Original heat calculation](HOT.md) · [Remaining branch issue](SHOCK.md)
