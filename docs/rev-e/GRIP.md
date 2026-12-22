# Fast slip detection still left too little braking force

**The commercial finger retained 91.26% of the reference's successes across ten simulated task families. It failed the comparison.** It retained only **34 of 60** reference slip recoveries against a required 45. The lower limit of the average was 89.88%. Require a controller that distinguishes detecting a slide, arresting it, and keeping the object settled. A single alarm cannot demonstrate all three.

[Rules set before this run](HAND-PANEL.md) · [Paired counts](../../reve/evidence/grip_score-tasks.csv) · [All shortfalls](../../reve/evidence/grip_score-movement.csv) · [Score and intervals](../../reve/evidence/grip_score.json) · [Recount](../../reve/lab/grip_score.py)

## Most everyday tasks conceal the weakness

These numbers use 960 pairs of fingers. Single-finger tests use 1,920 axes. Each task starts independently. The reference is the $805.02 modeled hinge. The candidate uses the [commercial Revision D drum](../rev-d/COMMERCIAL.md) with local force sensing, a small geared motor, two-stage compliance and the existing calibration. It receives the same objects, simulated hardware variations where relevant, and schedules. The ordinary 55% event **multiplies** friction by 0.55. The 5.5 N diagnostic remains separate.

| Task | Reference successes | Candidate successes | Shared successes | Fraction retained |
|---|---:|---:|---:|---:|
| Touch at one gram-force | 1,920 | 1,909 | 1,909 | 99.4% |
| Fragile surface | 1,920 | 1,865 | 1,865 | 97.1% |
| Increase and decrease by one gram-force | 994 | 1,309 | 883 | 88.8% |
| Maintain pressure | 1,920 | 1,905 | 1,905 | 99.2% |
| Light, strong, light | 1,505 | 1,613 | 1,426 | 94.8% |
| Carry | 906 | 899 | 899 | 99.2% |
| Recover from lost traction | 5 | 27 | 3 | Insufficient events |
| Unexpected obstacle | 1,920 | 1,910 | 1,910 | 99.5% |
| Place then release | 906 | 715 | 715 | 78.9% |
| Moving target at 5 Hz | 1,920 | 1,900 | 1,900 | 99.0% |

Nine assemblies failed commissioning. They remain failures. No unsafe admission was recorded under this station model. Its timing among reported sessions was 92.46 s median and 134.61 s at the 99th percentile. This does not measure how long a builder takes. One candidate pair tripped on the friction challenge. The ordinary comparison gives 91.59% with only five successes in the denominator for recovery. Twenty-nine of 5,000 resamples had none. This result cannot qualify.

The preset independent supplement contains 5,760 reference pairs. The reference completed 60 detected recoveries in 1,717 actual slides. Only those 60 objects were rerun for the candidate. All 60 count, including one refusal. Replacing only the seventh fraction gives **91.26%** with a 95% interval of **89.88–92.61%**. The recovery interval alone is **43.48–69.23%**. Both the 75% family floor and the lower-end 90% target matter. The mean without recovery would be 95.11%. Counting recovery twice gives 88.12%. None of these fractions is a real-world reliability estimate.

## Detecting trouble in 2 ms was insufficient

In the ordinary test 688 candidate and 692 reference cases held without needing a credited rescue. Actual slides exceeded 20 µm. The candidate recovered 27 of 263 and the reference 5 of 268. This is poor performance even though the candidate rescued objects the reference lost. Seven and a half newtons per finger could not carry 46 objects even under static friction. The quiet trials had no false alarms here. [An arm bump](../rev-d/REACTION.md) invalidates extrapolation to real movements.

In the [60 matched reference wins](../../reve/evidence/grip_score-loads.csv), 25 of the candidate's 59 tested pairs lost clearance. Twenty-four of these exceeded 2 mm sliding. All 25 alarms came at 2 ms, while the reference detected the same 25 at 4 ms. Their median lowest height was 13.84 mm. With equal forces and both contacts sliding, the required normal force per finger to balance gravity is weight divided by the sum of the two kinetic friction coefficients. For these losses the median is 6.43 N, very close to the 6.55 N catch request. For the wins it is 6.03 N. These are hidden diagnostics. The actual motor has to build that force and then arrest the accumulated downward velocity. The median of peak actual squeeze in those losses was 6.88 N. The reference reached 7.45 N under a 7.5 N limit. Raising the request unconditionally risks overshoot. [Earlier challenges](../rev-d/RESPONSE.md) illustrate that risk. The alternative [support motion](BOUNCE-TEST.md) addresses bounce only after a catch.

## A failed placement has two different causes

The original `early` flag combines lost contact or an object already down at the start of lowering with a commanded release before landing. [Separating them](../../reve/evidence/grip_score-place.csv.gz) found zero early open commands. All 52 flagged candidate pairs and 54 flagged reference pairs were already down. Among 899 candidate carries, 184 failed to clear both fingers for the final 50 ms of the half-second deadline. Of these, 173 missed both schedules, two only the ordinary one and nine only the delayed one. Preserve both axes and the two lowering schedules in the test. Check the [separate table physics](../../revd/placement.py) before treating the residual as purely a controller defect.

## Reproduce the cases without touching the prior studies

Use the [serialized commands](../../reve/README.md). The reference and candidate use the inherited compiled control and physical models in an isolated build. This experiment does not execute the Revision E drive, its protection logic or an instrumented physical finger. Keep the original assumptions about contact, 20 kHz integration, readout, mechanical travel and support. The local slip response uses a 1 ms delayed reading, one observation below 94% of the tracked value and a rise of 440 N/s capped at 6.55 N per finger. The [independent recount](../../reve/tests/test_grip_score.py) checks object identity, refusals, trips and detection. Explicitly duplicating whole 24-axis groups reproduced the weighted 5,000-draw interval endpoints within 10⁻¹². This does not test the physical assumptions behind either program.
