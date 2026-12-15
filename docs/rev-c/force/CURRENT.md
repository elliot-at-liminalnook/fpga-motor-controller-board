# The best software fix depends on the mechanism

**Test how the current sensor rounds its readings. Reject a controller that jumps across the entire estimated friction range.** In the freely moving limit, small variations before conversion helped more than doubling the number of samples. With sticking, the same electronics barely moved the load. A new correction freed the nominal mechanism and then drove an only slightly different mechanism far too hard.

## How a quiet current reading turned into a vibration

[Revision C](CLAMP.md) uses a 20 kHz current loop. On its Arm path, a 12-bit analog-to-digital converter (ADC) represents ±8 A in 80% of its codes. One count is 4.883 mA. An ideal lossless P drive needs only 1.716 mA for a one gram-force (gf) change at 35 mm. Each current calculation averages seven sample groups. Identical rounded readings still lose the same fraction seven times.

I repeated the frictionless 4 N clamp with no requested variation. On axis A the largest unwanted component of load from 160 to 320 ms appeared at 181.25 Hz. The clamped spring and rotor alone have a natural frequency of 175√0.9 = 166 Hz. The current loop, delayed feedback and mechanical resonance can interact.

In a [36-record sweep](../../../revc/force/evidence/current.csv), adding uniformly distributed variation from −½ to +½ of one ADC count **before rounding** reduced that axis's steady command error from 1.08 to 0.19 gf RMS. With a ±2.04 gf sine the same change reduced tracking error from 0.87 to 0.36 gf. Increasing the variation further to ±1.5 counts gave 0.46 gf. The disturbance applies independently per reading including the extra channels, using fixed pseudo-random sequences.

If the true reading lies a fraction p above an integer, uniform variation of this specific width makes the next integer appear with probability p. This removes ideal quantization bias on average. It also adds variance p(1−p). Adding noise after conversion cannot recover a lost fraction. Device noise spectrum, offsets, unequal code widths, interference and reference sharing remain unmeasured. **This is a reason to measure the noise already present.** The study gives no instruction to inject noise into a physical drive.

## Seven readings keep more time than fourteen

I varied sampling phase and count in [96 emulations](../../../revc/force/evidence/sampling.csv). Both directions used the same 1 gf peak, 50 Hz request around 1, 2 and 4 N with gearbox friction removed. The window is 80–240 ms and **includes settling**. All 48 paired comparisons improved with half a count of uniform variation. Median RMS error fell from 0.91 to 0.36 gf. The samples share model assumptions and seeds. This is an intervention on the current loop, not evidence of manufacturing yield.

The [pulse correction](../../../revc/force/carry.inc) saves the lost fraction of each phase's pulse duration and adds it to the next one. Over an unsaturated sequence with exact arithmetic, the accumulated rounding error cannot exceed half a timer step in either direction. At an output limit, the correction drops unrealizable residue. It latches an invalid state or an out-of-range duty request. The [tests](../../../revc/force/tests/carry.cpp) include non-finite and corrupted values. This software check shares the processor with the controller and earns no independent shutdown credit.

| Groups and sampling shift | Mean RMS, quiet input, before → after | Mean RMS, ±½ count, before → after | Least assumed spare clocks, before → after |
|---|---:|---:|---:|
| 6 at 2,068 ticks | 0.847 → 0.723 gf | 0.433 → 0.396 gf | 996 → 776 |
| 7 at 1,680 ticks | 0.786 → 0.678 gf | 0.412 → 0.398 gf | 418 → 202 |
| 14 at 2,016 ticks | 0.746 → 0.658 gf | 0.391 → 0.386 gf | 20 → −200 |

Each entry averages the per-run RMS of the six matching 1 gf trials. The [44 pulse trials](../../../revc/force/evidence/carry.csv) include another eight controls. Some individual trials worsened. Keep the original seven groups in the comparison. Six remain plausible if the [timing and amplifier sensitivities](../TRIGGER.md) check out. Fourteen with carry misses this screen. The timing estimate subtracts 52 system clocks for conversion and 300 for transfers and overhead, then charges two clocks per counted instruction including edge capture. Neither estimate establishes hardware timing.

## One percentage point changed an apparent win into a failure

I asked the proposed host controller to command the highest permitted drive torque while the target rose and the lowest as it fell. That moves across the estimated friction band without removing the [existing authority check](../AUTHORITY.md). At 4 N grip the request jumps by 0.513 A to produce an adjustment that would take just 3.5 mA in an ideal lossless drive. The requested load varies by ±2.04 gf at 50 Hz. The controller always assumes 70% efficiency.

| Modeled efficiency | Axis A amplitude ratio, ordinary controller | Amplitude ratio, jump controller | Jump controller outcome |
|---|---:|---:|---|
| 67% | Stopped | Stopped | Supervisor rejected the torque balance at 36.85 ms |
| 69% | 0.00050 | 0.00026 | Stuck, error 4.11 gf RMS |
| 70% | 0.0095 | 1.039 | Error 0.85 gf RMS |
| 71% | 0.0048 | 6.94 | Error 9.62 gf RMS |
| 73% | <0.0001 | 39.35 | Peak 64.2 gf above the requested maximum, no trip |
| 90% | 0 | Stopped | Angle trip at 77.6 ms, peak 191.6 gf above the requested maximum |

Scoring uses 320–400 ms for tracking and the entire trace for peaks. At 71% the static forward limit alone would allow 4 × 0.71/0.70 = 4.057 N. The 5.8 gf excess is nearly three times the requested adjustment. Dynamics increase the discrepancy. At 69% even the top of the command range fails to reach 4 N in the static model. The error follows from tying correction authority to the same nominal efficiency used in the original friction law.

The [48 records](../../../revc/force/evidence/edges.csv) retain the ordinary controller and two more corrections using the shaft measurement. Switching on the measured error, even with a short prediction, also overdrives the load at 73%. Fourteen episodes stopped. None of the stopped records contribute a favorable tracking score. See the [host policies](../../../revc/force/edge_control.hpp) and [negative tests](../../../revc/force/tests/test_edges.py). The loss law is a hypothesis, not a measurement of static friction. A protective check must limit the effect on the object as well as the requested current.
