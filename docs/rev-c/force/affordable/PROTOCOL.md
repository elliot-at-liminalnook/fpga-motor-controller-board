# A useful finger must keep doing the jobs the reference can do

**Score successful physical tasks before scoring price.** A low average force error cannot excuse a dropped load. This is the engineering test contract set on December 16 before optimizing a new candidate. The [owner's question](../../../../AFFORDABLE-PLAN.md) sets the price tiers and 90% target. The tasks, time windows and acceptance levels below are engineering choices. They do not define human safety or a production rating.

## Count the same job on the same object

The comparison unit is one powered hinge with a 35 mm effective lever, or a replacement delivering the same motion at the contact. Lifts require two priced units. A vertical arm motion, table and test objects are common infrastructure. Charge extra sensors or mechanisms used in operation to their design. The [original reference](../COST.md) is the $805.02 lifting hinge with fixed finger heights. Preserve its old fixtures and report the differences when representing it in a common simulation. No height actuator, rapid winding or delicate instrument belongs to that $805.

Give each of ten families equal weight. For each family, count the fraction of **the reference's successful cases** that the alternative also completes, using the same device quantiles, objects and disturbances. Average those ten fractions. A new success where the reference failed is valuable but cannot pay for losing a job. Also report unconditioned success for both, gains, losses, continuous errors and the sensitivity to weighting. Do not hide a failed family by omitting it.

To call a candidate a 90% match in the model, require all of the following.

- Retain at least 90% on average and at least 75% in every family. Require at least 24 reference successes per family. If that comparison lacks support, report it as unresolved.
- Use at least 128 unseen device pairs for the final comparison. Resample whole device pairs, including their tasks, for a 95% interval. Label a point estimate above 90% with a lower bound below it inconclusive. Compare a nominated candidate on fresh cases after selection. Do not retune on its final test.
- Report absolute successes and failed grip, release, slip and collision tests prominently. Separate significant new hazards and the protection tests below from the performance score. Never call a high retention score evidence that either device is reliable enough to use.

## Ten families of work

One gram-force (gf) equals 0.00980665 newton (N). Measure actual contact in the independent plant. Score limits on both sides where applicable. A 45 ms window means the last 45 ms of a plateau, never a first crossing. Use the full contact history for peak, continuity, travel and overload. Reject nonfinite results, electrical trips, invalid observation use, exceeding 8 mm of driven travel or requiring more than the available power. Do not silently truncate an unfinished motion.

| Job | What must happen |
|---|---|
| 1. Touch gently | Approach an unknown gap of 0.21–1.70 mm. Hold 1 gf by 440 ms. Stay within ±0.5 gf throughout the final window, never exceed 2 gf. |
| 2. Handle a fragile surface | Reach 0.10 N from clear by 500 ms. Keep the peak below 0.15 N. Finish within ±0.01 N, then withdraw within 400 ms with the last 50 ms clear. |
| 3. Make a tiny adjustment | At 4.5 N on a stationary fixture, apply +1, 0 and −1 gf for 200 ms in separate matched trials. Return for 200 ms. Both changes relative to the preceding and following windows and to the unchanged control must be within ±0.25 gf. Limit absolute window error to 0.10 N and peak-to-peak fluctuation to 2 gf. Report the original strict [paired lifts](../LOADED_STEP.md) separately. |
| 4. Maintain pressure | Keep 1 N on an unfamiliar relaxing surface for one second after acquisition. Over the last 800 ms stay within ±0.05 N with mean error within ±0.02 N. |
| 5. Change strength | Use the [original schedule](../GRIP.md) from 1 gf to 4 N and back. Meet the gentle hold tolerance twice, keep contact during the squeeze, finish the strong plateau within ±0.08 N, stay below 4.4 N, then open completely. |
| 6. Carry an unfamiliar load | Two fingers lift a 100–360 g object 20 mm. Reach at least 18 mm within 1.5 s from starting the lift and stay there for 200 ms. Limit gross sliding to 1 mm and squeeze to 6 N per side. |
| 7. Recover from lost traction | Carry a load with a surprise reduction in friction. Detect the slide or impending slip from deployed observations and recover within 250 ms. Limit sliding to 2 mm and squeeze to 7.5 N per side. Keep at least 18 mm clearance after recovery. Reject a false alarm on the matched unchanged surface. Report inherently infeasible cases. |
| 8. Respond to a surprise | Travel at a requested 20 mm/s. Encounter an unannounced obstruction. Detect within 15 ms of physical contact, peak below 1 N and clear it within 150 ms. On a matched open path complete 4 mm within 250 ms without a spurious retreat. |
| 9. Put down and release | From a carried load, maintain support until the object rests on the table. No early drop. Within 500 ms of placement leave both contacts unloaded and separated for at least 50 ms without lifting the object again. Include a control with delayed support. |
| 10. Track a moving demand | Track ±0.10 N at 5 Hz around 1 N for five cycles. Over the last four require root mean square error at most 0.025 N and peak error at most 0.075 N. Keep the original [50 Hz test](../COMMON.md) as a separate precision challenge. |

Moving contact, elastic shear and gross sliding differ. Define the point of contact, measurement bandwidth, onset, peak and slip conventions before interpreting a score. Also retain the [previous ±0.25 gf plateau, 1.5 gf impact and 0.1 mm slip tests](../FINDINGS.md). These useful-work tests do not change their limits. Assess drift and reassembly as separate challenges. Preserve failures with and without maintenance.

## Hold learning to the same rules

- Separate population fitting, development, candidate selection and final evaluation by physical device and object. Do not split adjacent frames between training and test. A test device may undergo the declared calibration procedure before deployment. A trained controller sees only priced sensors, allowed command history and stored constants computed from that procedure.
- Compare conventional feedback, individual system identification, a population model, personalization and changed mechanics. Keep one change at a time where possible. Include latency, quantization, temperature shifts, wear, wrong calibrations and an independently implemented model or physical record. Count failed calibrations and charge for their time.
- Challenge independent permission, power cutoff, startup, link failure and release with bad observations, stale timing, wrong or excessive corrections and shared faults. Require bounded authority and a fallback outside learning. No performance score closes [the existing release gates](../../../../VERIFICATION.md).

## A price is the cost of a working installation

Use US dollars for one accepted hinge in a batch of eight, commercial time at $45/hour, with shared station charges and any required fraction of operational infrastructure. Identify costs already missing from the original estimate and show the same boundary on both sides. Compare $25, $50, $75, $100, $150, $250 and $500. Leave a tier empty when nothing qualifies. Show DIY cash separately, including minimum buys, personal time, rejected builds and access to a fixture. Vary batch and sharing, distinguish supplier evidence from allowances, and show maintenance, compute and nonrecurring costs. A simulation result at an assumed price is a research lead.
