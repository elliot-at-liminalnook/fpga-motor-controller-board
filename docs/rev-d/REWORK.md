# The best simulated motion lost too many builds at the station

**Move the backing stiffness away from the rejection threshold. Keep every existing check.** Among the first 1,920 [held-out axes](../../revd/evidence/panel_chosen.jsonl.gz), 200 could not proceed. Of these 179 were serviceable assemblies with a final pad refusal. Thirteen other axes incorrectly passed with an out-of-spec pad. Account for those losses in the original result. Any correction needs a separate population.

[Intervention](../../revd/depth.py) · [Development data](../../revd/evidence/depth.json) · [Methods](../../revd/tests/test_depth.py)

## Two objectives conflicted

The motion optimizer [preferred](SEARCH.md) 2.263 times the nominal backing scale. Using a 7,185 N/m base, the corresponding 16,258 N/m nominal added stiffness approaches the hard 18,500 N/m diagnostic boundary. It reduces motion during a strong grip. Ordinary casting variation plus uncertainty in estimating stiffness can then cause replacement of a good pad. A different defect can pass. A soft outer section that travels too far before reaching a stiff backing can fail the engagement requirement of less than 0.60 mm even if total compression and final stiffness look plausible.

On seed 831422913, 250 groups of 48, the original leader yielded just 8,413 correct initial passes. After one repair, 10,894 were good, 59 falsely cleared and 993 serviceable parts were refused. Of those refusals 989 followed retest and exceeded the upper pad reading. Only 37 of 250 groups could use all 48. Feeding those repair, time and yield outcomes into [the same cost model](COST.md) gives $160.06. The earlier $149.19 estimate used the original wide cassette's different backing.

## A second measurement helps a stiff pad more than a moderate one

Read the side marker at the existing nominal 200 g weight and at three times the force with the lever. If high-force displacement follows a straight line, extrapolating back to zero estimates the length of the initial soft motion. The formula is (3 × light displacement − heavy displacement) / 2. The initial web also carries some load. The ideal intercept therefore equals engagement times the added stiffness divided by the sum of added and initial stiffnesses. Tilt, perspective, creep and reading noise can dominate the small correction. Assume 40 µm random error per image and some shared perspective error. Add 1.2 seconds and veto extrapolations outside −0.10 to 0.47 mm. No existing veto can be cleared.

| Backing scale on rounded geometry | Method | Correct first /12,000 | Correct final | Bad accepted | Good refused | Complete /250 systems |
|---|---|---:|---:|---:|---:|---:|
| 2.25 | Existing | 8,515 | 10,956 | 58 | 933 | 42 |
| 2.25 | Extra view | 8,453 | 10,955 | 2 | 973 | 42 |
| 1.60 | Existing | 11,338 | 11,933 | 3 | 11 | 193 |
| 1.60 | Extra view | 11,244 | 11,926 | 0 | 21 | 190 |
| 1.30 | Existing | 11,465 | 11,945 | 0 | 2 | 204 |
| 1.30 | Extra view | 11,368 | 11,937 | 0 | 10 | 199 |

The earlier search used structural feasibility but no station refusal cost for this interaction. Include simulated manufacturing, diagnostic readings, labor and repair yield in future ranking. Repeated exposures share builds within this table. A zero miss count is limited to this development sample.

## Lock a separate test before evaluating the change

As of 21:32 UTC choose **1.30 on rounded geometry with the existing physical screen**. Scales 1.10 through 1.35 tied on correct final passes. Pick toward the stiff end to preserve loaded travel and allow additional casting variation. Test the original winner and rounded version again. Only the change from rounded to balanced isolates the backing effect. [Frozen inputs](../../revd/balanced.json) · [Script](../../revd/rematch.py).

Keep the [first panel](HOLDOUT.md) unchanged. Use 715011367 + 84673 × page for this new comparison only, page 0–7 ordinary (960 pairs), page 8–55 supplementary for family seven (5,760 pairs). Use the same ten families, unchanged reference and intact systems for intervals. Compare each design on the original reference successes within this new population. Also evaluate the balanced design on every supplementary pair to obtain its own successes for comparison after refit. Only those successes determine supplementary service retention. Keep the 90% useful work and 95% repeatability rules unchanged. Charge all station losses. Separately test 48,000 fresh builds per design and lot assumption using seed 49632017. No pooling, continued parameter fitting or substitution into the original study.
