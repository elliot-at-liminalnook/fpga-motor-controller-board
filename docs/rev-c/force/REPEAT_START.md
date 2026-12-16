# Remember the correction and its expiry together

**A stored starting correction halved typical settling time to 40 ms. It still missed the first 20 ms on all 16 new fingers.** On an interrupted waveform it could continue to move the finger after the command levelled off. Limit the correction to an authorized pattern and duration. A force bound alone cannot tell whether an oscillation is intended.

[Matched 50 Hz comparison](COMMON.md) · [720 trials](../../../revc/force/evidence/repeat_transfer.csv) · [Training values and signal hashes](../../../revc/force/evidence/repeat_transfer.json) · [Code](../../../revc/force/repeat_transfer.py) · [Rebuild](../../../revc/force/README.md)

The [next experiment](OPENING.md) trained a different correction for the first 80 ms. It exposed a wrong-sign fault that the plan gate alone missed.

## A short movement needs its own test

The request varies by ±2.039 gram-force (gf) around 4 newtons. It changes every 0.5 ms. Both implementations use a light contact sensor and acceleration correction. The Arm case executes the current calculation as C on the host. The field-programmable gate array (FPGA) case uses clocked Verilog. The host runs the force algorithm in both. This is a model of a scheduled finger in contact. Nothing here senses an unannounced object in advance.

Compare each simulated force on the object with the held request. We report root mean square (RMS) error over the first period and the last four periods of a 740 ms test. Settling time is the end of the last 20 ms period above 0.25 gf RMS. It is zero when all periods pass. It is undefined when the final period fails. Even a passing period can contain a larger peak.

| Starting correction | First period, Arm / FPGA | Worst first-period sample, Arm / FPGA | Median settled by | Last four periods, Arm / FPGA |
|---|---:|---:|---:|---:|
| None | 0.818 / 0.815 gf | 2.532 / 2.530 gf | 80 ms | 0.104 / 0.104 gf |
| Average of 12 other fingers | 0.618 / 0.618 gf | 1.594 / 1.593 gf | 40 ms | 0.105 / 0.104 gf |
| This finger’s two earlier practice motions | 0.649 / 0.646 gf | 1.673 / 1.668 gf | 40 ms | 0.105 / 0.105 gf |

Each RMS column gives the median across 16 new fixtures and both starting signs at the original compliance. The time column uses the 31 settled traces per chip and method. On finger 10 the negative start ended above the limit in every method. Each method passed the last four periods for both signs on 15/16 fixtures. The same comparisons at 80% and 125% of the pad compliance coefficient passed 16/16 and 15/16. No start met the first-period criterion at the nominal setting, even looking at signs separately.

The controller stores two numbers, the weights of a sine and cosine. It estimates them from its own last four cycles of correction during each practice motion. It subtracts the negative-start pair from the positive-start pair and divides by two. That rejects offsets common to both. It uses no simulated force truth. We cap the combined amplitude at 0.035 N and use the existing learning law after startup. The calibration describes the settled motion. It cannot reproduce the different transient when the motor first starts moving.

## A changed plan must cancel the extra push

After 600 ms, four fixtures on each implementation received each intervention. The old gate checks sensor validity and bounds on motion and error. The [added gate](../../../revc/force/repeat_start.hpp) also checks the signed target sequence every 50 microseconds and counts the permitted frames. A mismatch latches out the repeating addition. The main force loop continues. We compared identical pre-event histories and checked that the addition stayed zero from the first unauthorized frame.

| Change | Old gate | Also check plan | What the monitor can see |
|---|---:|---:|---|
| End at 4 N with no advance notice | 0.794 gf | 0.068 gf | First difference occurs 0.50 ms later |
| End at 4 N with scheduled expiry | 0.794 gf | 0.073 gf | Cancel immediately, even at a zero crossing |
| End 5 ms later at a wave crest | 0.959 gf | 0.152 gf | Immediate mismatch |
| Flip the waveform | 1.807 gf | 1.006 gf | First difference occurs 0.50 ms later |
| Add 0.00005 N for one update and continue | 0.088 gf | 0.987 gf | A small genuine change also loses the correction |
| Disable the correction for 5 ms and re-enable | 0.987 gf | 0.987 gf | Both remain blocked after the break |

These are medians of actual RMS error **20–40 ms after the event** across eight traces per cell. The unscheduled flat command and the expected wave both request 4 N for the next ten frames. During that ambiguity the correction still added up to 1.489 gf. Giving the expected end time removed that addition immediately. Error over the first 50 ms fell from 0.785 to 0.314 gf. The transient remained.

For this experiment the check compares floating-point commands within 0.00000001 N. A deployed system would need a defined command encoding, separate permission and clock, and independent checks on the resulting motion. An extra authorized correction at the wrong phase could pass a command check. Neither a targeted cancellation nor a bounded extra term proves that the actuator stopped. Keep the [independent checks](PERMISSION.md) and [power-loss tests](AFTER_TRIP.md).

## What the replays establish

The [build](../../../revc/force/repeat_build.py) changes private copies. With the extension idle they reproduce all four original signal histories for both directions on the first 12 matched fingers per chip. The test fixtures use seed 8104573. The repeat changes the random stream by 931733 after practice. All six starting choices on each fixture and compliance share a byte-identical approach within that implementation.

Four fixtures repeated at four times the internal integration rate. First-period RMS moved by up to 0.00594 gf and late RMS by up to 0.00121 gf. No first-period or whole-sequence pass changed. [Tests](../../../revc/force/tests/test_repeat_transfer.py) include a synthetic harmonic, invalid stored coefficients and an independently calculated mismatch frame. Physical timing, calibration changes between visits and sustained motion after interruption remain open.
