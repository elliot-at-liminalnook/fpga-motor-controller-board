# Electrical motion estimates improve disturbed torque and can destabilize it

**Keep absolute position sensing and limit the influence of the electrical estimate.** On 768 new simulated tasks, estimating motion from the voltage and current history lifted the number meeting the [torque target](FIELD-TEST.md) from 317 to 553. With the winding inductance set to 52% of its configured value, **38 of 64** tasks delivered torque in the wrong direction for at least one tick. Six exceeded the exercise ceiling. Reject this version for general use.

## The current record contains a second motion clue

The same magnets that produce torque generate a voltage proportional to speed. Subtract two successive average current measurements. Part of this change follows from the controller's own switch pulses, resistance and magnetic energy storage. The unexplained voltage tells us something about how the rotor moved. The [estimator](../../reve/controller/motion.h) combines this with the encoder and the magnetic pattern measured during setup. Its evidence shares all the power stage and sensing weaknesses of the current loop.

[Integration details](MOTION-TEST.md) · [Reference calculation](../../reve/lab/emf.py) · [Tests](../../reve/tests/test_emf.py). A complex-number calculation with six counted pulses agreed with the three-carrier recurrence within 8 µV on the four test motions with position correction disabled. For nominal 60 kHz switching and an ideal terminal voltage the observer knows the applied area. A real drive has unobserved delays and drops.

## A repeated task consumes one attempt even on failure

[Sixteen configurations](../../reve/evidence/motion-selection.csv) ran 6,912 times on selection devices 2700–2711. The strongest passed 362/432, compared with 201 using slow speed filtering on the same encoder data. It increases gain during unexpected motion. We fixed those settings and evaluated challenge devices 2750–2765, including D63 and MAD for the first time in this search. Each device sees six motions. The comparison uses an imposed rotor trajectory, 1.1 kHz gain setting, 75 simultaneous current samples every 50 µs, synthetic sensor and magnetic variation and no external trip.

| Task | Standard control | Field correction and slow encoder | Field correction and electrical estimate |
|---|---:|---:|---:|
| Steady forward | 1 | 74 | 92 |
| Steady reverse | 0 | 67 | 87 |
| At rest | 19 | 128 | 128 |
| Repeated reversals | 0 | 32 | 86 |
| Sudden slowdown | 0 | 0 | 48 |
| Vibration | 0 | 16 | 112 |
| Total | 20 | 317 | 553 |
| Median root mean square torque error | 7.80% | 2.37% | 0.592% |
| Separate 1 ms moving-average screen | 127 | 434 | 725 |

Score electromagnetic torque averaged over each update against the setup target. Require root mean square error ≤2% and peak ≤5% over the last 100 ms. All 768 nominal trials per policy completed within the test current ceiling. The estimator improved 687 errors, recovered 240 passes and lost four versus slow filtering. It met 96/96 on the wheel BW but clipped the requested voltage at least once in all 96. MAD met 22/96. Individual cases share device and motion assumptions. The counts say nothing about assembly yield or force delivered by a mechanism.

## The estimator can mistake its own commands for motion

The [18 challenges](../../reve/evidence/motion_holdout-conditions.csv) each use one of four motions per motor and device, on the first eight challenge IDs. Repeated trials share the same motion and random draws. Dead time uses instant diode clamping at the current sign, without transistor charge. The two inductance tests hold the actual inductance constant at the changed value for the whole run. They isolate parameter error rather than simulating gradual saturation.

| Change | Slow passes / 64 | Electrical passes / 64 | Electrical median error | Wrong direction after settling |
|---|---:|---:|---:|---:|
| 10 ns pulse skew | 28 | 44 | 0.48% | 0 |
| 60 ns switching gap | 29 | 31 | 1.87% | 0 |
| 180 ns switching gap | 29 | 27 | 3.30% | 0 |
| Winding resistance +32% | 29 | 28 | 2.45% | 0 |
| Winding inductance −20% | 28 | 38 | 0.69% | 0 |
| Winding inductance −48% | 24 | 0 | 59.99% | 38 |
| Magnet strength −6% | 0 | 0 | 6.60% | 0 |
| One tenth requested current | 13 | 28 | 2.59% | 7 |
| Combined disturbance | 0 | 2 | 4.93% | 0 |

N34, challenge 2752, core reader, reversal, 8 A request and 24 A exercise ceiling reached 27.43 A. The first reversed update was number 8 counting from zero. The first current excess was update 162. A torque reversal is possible well before a fixed peak-current trip. Even correct current control cannot observe magnet loss at rest. Retain separate position, independent current limits, power containment and external torque or force sensing where the task requires it.

[Motion](../../reve/evidence/motion_holdout-normal.csv) · [Winding](../../reve/evidence/motion_holdout-machines.csv) · [Paired differences](../../reve/evidence/motion_holdout-changes.csv) · [Every attempt](../../reve/evidence/motion_holdout-trials.csv.gz) · [Reproduce](../../reve/README.md)
