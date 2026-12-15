# The switch model changes heat more than mean motor current

**Keep the power and sensing decisions separate.** At 60 A, both current sampling options still tracked the simulated load when we replaced the original switch transitions with voltage integrals from the transistor model. A weak gate supply raised the bridge estimate by 2.67 W. An error shared by the main and checking sensors doubled the current without stopping the controller. The latter is a stronger reason to change the architecture.

## The hot bridge adds 13.70 W at the peak job

The [six-sample controller](BANKS.md) drove the synthetic heavy motor at 48 V with 60 kHz switching. The independent plant reports the component of winding current that produces torque, called q current. Each row uses the last 11 ms of a 22 ms test. The 125 °C switch temperature is fixed. Winding resistance is fixed at 39 mΩ per phase. These short tests cannot predict temperature rise or continuous capacity.

| Command | Joint speed | Mean q current | Variation of 50 µs means | Variation including switching | Bridge | Winding copper |
|---:|---:|---:|---:|---:|---:|---:|
| +50 mA | 0 rad/s | +52.3 mA | 27.5 mA | 29.2 mA | 1.51 W | 0.0002 W |
| 0 | 12 rad/s | −9.4 mA | 36.8 mA | 638 mA | 1.34 W | 0.025 W |
| +50 mA | 12 rad/s | +40.8 mA | 42.7 mA | 639 mA | 1.34 W | 0.025 W |
| +30 A | 12 rad/s | +29.997 A | 60.1 mA | 755 mA | 4.35 W | 52.68 W |
| +60 A | 12 rad/s | +59.997 A | 64.6 mA | 854 mA | 13.70 W | 210.63 W |
| −60 A | 12 rad/s | −60.005 A | 69.4 mA | 365 mA | 13.67 W | 210.63 W |

Variation is the root mean square departure from the mean. The 50 mA increment produced a 50.2 mA change while moving. The variation matters when judging whether the robot can feel and exert a gentle force. Joint compliance, inertia, friction, magnetic harmonics and the force sensor determine how much reaches the load. These currents do not establish force accuracy.

For the 60 A command the largest phase reading was 61.69 A over the entire run. The [weak drive and low bias](REFRESH.md) case used 16.37 W. The seven-sample option gave a similar mean of 59.997 A in the nominal hot test. In a separate 30 A step from rest, both needed 350 µs to report 90% of the new current and overshot by about 0.4%. This test supplies complete data to the control function. The [processor timing estimates](PROCESSOR.md) and [independent check schedule](ALIGNMENT.md) remain separate.

## Forced acceleration can produce current at zero command

The [original screen](../../revc/evidence/area-drive.csv) put 118 of 122 ordinary runs inside 20 mA plus 0.5% of the reading. Four **forced reversals** missed it. We preserved every miss and scored the [motion intervals](../../revc/evidence/reversal.csv) separately. An external source drives the joint from +12 to −12 rad/s in 6 ms. The assumed 0.2 kg m² inertia alone would need 800 N m for that change. The model's 60 A command corresponds to 34.56 N m at 8:1 and 90% efficiency. This speed disturbance probes the estimator. The motor could not generate that motion unaided with the assumed inertia.

| Six samples, hot bridge | Mean q current | Largest magnitude in one 50 µs period | Largest magnitude averaged over 1 ms |
|---|---:|---:|---:|
| Six milliseconds of imposed deceleration | +111 mA | 3.84 A | 1.53 A |
| Original scoring interval including 1.25 ms of the ramp | −105 mA | 990 mA | 542 mA |
| Entire interval at the new speed | −59.9 mA | 990 mA | 542 mA |
| Starting 1.5 ms after the ramp | +0.51 mA | 128 mA | 47 mA |

The last interval looks good on average. Seventeen of its 146 overlapping one-millisecond windows still exceeded 20 mA. A later window cannot erase that reaction. The 1.5 ms split is a diagnostic choice made after seeing the original trace. It does not replace the original test. Compare the controller at feasible accelerations and measure actual joint response before choosing a speed estimator.

## Independent gain errors still matter

The [faults](../../revc/arearun.py) inject eight failures into each combination of two sample schedules and two switching models. A half reading in the three primary sensors, an inverted primary reading, repeated sequence, incomplete acquisition, lost enable, full-scale reading and frozen encoder each stopped all four cases. The simulated inhibit follows the processor's decision at a frame boundary. The fixture also has an idealized overcurrent trip. Neither proves physical interruption.

When the five sensor gains all halved at once, **all four runs continued**. One six-sample result changed a 15 A request into 29.995 A actual modeled q current. Separate sensor technologies can still share software constants, references or calibration mistakes. The [independent monitor](REFEREE.md) needs its own trusted scale and a comparison against truly independent physical data.

## What the processor actually ran

The [emulator](../../revc/m4run.py) executes the compiled single-axis Arm current calculation once per 50 µs update. The host model supplies analog filtering, encoder transitions, timer values, digitized samples, enable and commands. The analog path uses a single pole and quantization. It omits the switch pickup, settling details and bias shifts explored in the [sensing tests](JOINED.md). An injected controller failure is separate from physical gate disabling. These tests have no operating system, communications, closed thermal loop or real gate pins.

The [plant](../../revc/m4/area.cpp) starts each transition when the outgoing switch receives an open command after 14 ns modeled propagation. It replaces that transition with one voltage step giving the [same integrated terminal voltage](SWITCH-MAP.md) for constant current. Each leg uses its own signed current at the command. The transition already includes the interval with both switches off. Adding a second gap or output capacitance would count it twice. The plant retains the original 1.23 mΩ conduction drop for motion. The separate loss calculation uses the hot or cool nonlinear resistance. Supply sag from that loss does not feed back into motion.

The [heat ledger](HEAT-MAP.md) adds three-point integration of conduction loss between voltage changes to half the local switching-pair energy at each transition. Assigning the whole pair at either edge instead moved average loss by up to 0.024 W. The comparison against direct winding energy differed by up to 0.034 W. These are sensitivity checks on the numerical method. Transistor model error can exceed both.

Five baseline cases produced exactly the same frame records as the original plant. The [16 cross-checks](../../revc/evidence/area-validate.csv) also held stop decisions fixed while using one quarter of the integration step, a different current estimate during each transition, or a cubic interpolation grid. Across those changes the largest mean difference was 2.79 mA, the largest bridge difference was 0.034 W and the largest phase peak difference was 0.105 A. During a transition the baseline current moved by up to 0.179 A in the main test set.

Run `python3 -B -m revc.arearun` then `python3 -B -m revc.reversal`. The [manifest](../../revc/evidence/area-drive.json) pins source inputs, compiled code, integrated trace, comparison and plant checks. The [reversal scorer](../../revc/reversal.py) verifies that trace before splitting it into intervals.
