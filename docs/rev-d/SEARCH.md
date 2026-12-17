# Search on difficult builds before comparing with the reference

**Select a short list, then challenge it on unseen shops.** The [design search](../../revd/search.py) treats automatic tuning as an engineering experiment. Its ranking is separate from the [frozen capability test](CONTRACT.md). This plan precedes the first search. A high ranking cannot authorize an actuator.

## Train on complete paired tasks

| Round | Method | Candidates | New shops per candidate | Purpose |
|---|---|---:|---:|---|
| 0 | Latin hypercube plus four controls | 128 | 24 | Find promising regions |
| 1 | Cross and perturb the top six per mechanism, keep three parents and the control | 80 | 48 | Challenge and refine |
| 2 | Best four per mechanism | 16 | 128 | Select for a new experiment |

Each early shop builds a pair. Draw the same individual challenges, print settings, lot effects and friction histories for all candidates within a round. Preserve selection data as development evidence. The three seeds are 27982681, 212936177 and 531012713. The first generation spreads samples over each parameter range before combining them. Mutation adds 8.5% of each range as a standard deviation and sometimes redraws a coordinate. This approach handles discontinuous trips and categorical designs. It does not establish a global optimum.

Evaluate captive pivots, guided steel cartridges, rack drives and remote tendons. Vary the length of the first elastic element, second engagement distance, additional stiffness, silicone backing, sensor resolution, travel, guide, gearing and controller. Travel design can change clearance. The scored travel limit stays 8 mm. Use 100:1 drive variants and a 75:1 alternative where mechanically compatible. A 4,096-count alternative changes angle quantization only. The steel spring lengths and backing scale require later part and packaging checks.

Each simulated device uses its actual coupled mechanics, measurements and motor. Evaluate the one-point station, with or without repeated adjustment of friction assistance. Structural rejects still run in an offline fault sandbox. Those pairs earn zero selection credit even on individual jobs. Random discrete wiring and build mistakes are studied separately to avoid rewarding chance survival of a rare fault. Carry, lost traction and placement use the frozen contact law with 240 N/s initial recovery ramp and a matched unchanged control. Report detection separately and never credit an undetected hold.

## Score the downside separately

Average the two single-device outcomes for each single-axis task. Score the two-finger tasks once per pair. Evaluate all ten equally, then add 0.20 times the worst quarter's average and 0.08 times each of small adjustments, strength changes and placement. Subtract 0.60 times the share with any trip or exception, 0.20 times the share with travel above 8 mm and 0.30 times the share with a recovery peak above 7.5 N. Subtract 0.002 per dollar of a rough differential allowance. The small penalty breaks close decisions. This is separate from installed cost, which must include labor, replacements, both sensors and infrastructure.

The [sampler](../../revd/shop.py) and [physical effects](BUILD.md) set the search envelope. The [history of failed catches](RECOVERY.md) makes a successful average insufficient. Preserve exceptions, numerical errors, false acceptance of bad builds, overrange, heat trips and any failure of the reference. Final selection uses new populations.

## No candidate in the first round earned a release

[First population](../../revd/evidence/round0.json) · [Per-pair data](../../revd/evidence/round0.jsonl.gz)

All 3,072 matched trials ran. The leading cassette on that screen made 34 of 48 small adjustments and 42 of 48 changes in strength. It passed 22 of 24 lifts and 21 of 24 placements, but failed to rescue any fixed-friction slides. Five pairs exceeded the motion limit somewhere and one exceeded the recovery force limit. Across 768 repeated evaluations per architecture there were only 4, 3, 2 and 1 detected successes for pivot, wide cassette, rack and remote drive. Each involved a moving case. These are related evaluations on the **same 24 objects**. Keep the top designs for further comparison only. The scalar score prioritizes which hypotheses to re-evaluate. It never overrides a violation.

## Two distinct failures account for the recoverable slides

All 3,840 second-round trials ran. The leading [cassette](../../revd/evidence/round1.json) passed 79 of 96 fine steps and 89 of 96 strength changes. Forty-six of 48 lifts worked. No design passed a strict slip rescue among the [80 repetitions on 48 surfaces](../../revd/evidence/round1.jsonl.gz). Eight pairs in that cassette exceeded travel somewhere, three exceeded recovery force and two tripped.

[Replaying each moving or overloaded case](../../revd/room.py) recovered the same peak force within 0.51 µN of the rounded archive. Of 48, 41 needed at most the starting 4.5 N per side under an equal-force static calculation. Two needed over 7.5 N to stay up. One more could stay still but needed over 7.5 N to brake once both sides slid. For the remaining four, divide weight by the sum of the two friction coefficients after the change. Divide again by the kinetic multiplier for the sliding column. This ignores tilt and any additional support.

| Pair | Static N | Sliding N | Ideal delay budget | Cassette outcome |
|---|---:|---:|---:|---|
| 6 | 4.561 | 5.049 | 55 ms | Missed. 19.33 mm accumulated sliding |
| 11 | 4.582 | 5.086 | 53 ms | Missed. 19.82 mm |
| 19 | 4.806 | 5.815 | 32 ms | Detected. 0.46 mm and 8.03 N peak with a trip |
| 32 | 5.326 | 5.811 | 32 ms | Detected. 0.46 mm and 7.67 N peak |

The last two also failed the speed test. [Per-trial evidence](../../revd/evidence/room1.json) preserves the cases. A resting object on the floor can pass a speed test, which is why height matters. For the ideal budget imagine a rigid object beginning to slide on both sides. For t seconds the pinch stays at 4.5 N, giving downward acceleration a. Then it jumps immediately to 7.5 N, giving an upward braking acceleration b. Distance is (a + a²/b)t²/2. Solve for 2 mm. A [separate work calculation](../../revd/tests/test_room.py) checks the result. Real motion includes skin deformation and a changing force. This is an illustrative timing budget for the stated case. It cannot establish a safe delay.

On pair 6 a fully sliding load can still return 4.5/5.049 = 89.1% of weight. A level alarm below 88% can be blind even after slip. On pair 19 the drop is much easier to see, while overshoot becomes the problem. Test threshold changes and force shaping separately. A control that silences the detector to hide a violation loses this family.

## Freeze the leading four mechanisms for unseen tests

The [third comparison](../../revd/evidence/round2.json) reran 16 finalists on 128 fresh pairs each. All 2,048 [individual cases](../../revd/evidence/round2.jsonl.gz) ran. The leading designs changed. For example cassette 016 went from two to 16 pairs with trips as the challenge changed. The number identifies a candidate within its generation. The analytic [headroom table](../../revd/evidence/room2.json) for the new leader has 23 objects between the starting and sliding limits. Its two strict successes both involved real motion, on pairs 5 and 29. It encountered 35 moving objects.

| Mechanism and finalist | Valid pair builds | Small steps /256 | Strength /256 | Lift /128 | Place /128 | Detected rescue /128 | Pairs tripped | Pairs over travel |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cassette 014 | 128 | 161 | 218 | 124 | 119 | 2 | 2 | 22 |
| Pivot 018 | 128 | 148 | 214 | 124 | 118 | 1 | 3 | 22 |
| Remote 019 | 128 | 193 | 214 | 124 | 113 | 0 | 14 | 22 |
| Rack 013 | 116 | 150 | 210 | 112 | 100 | 0 | 11 | 21 |

At **20:43 UTC** freeze these [ten D configurations](../../revd/nominees.json) before testing the [separate comparison populations](HOLDOUT.md). The best training score selected cassette 014. It combines a 6.2 mm effective drum, 100.37:1 gearing, a 25.07 mm nominal elastic length and a spring adding about 5,198 N/m after 0.622 mm. The fitted backing scale is 2.263, encoder resolution 4,096, guide gauge 0.1261 mm, grip approach 70.75 mm/s and hold 0.318 A. These are simulated setpoints. Carry the cost of a full 14-bit reader even in reduced-resolution tests. A 0.125 mm nominal alternative rounds the geometry and restores 14-bit readout. This bundled intervention cannot isolate a resolution effect. The original wide guide with the default control is an additional control.

Include the leading cassette before correction, after a refit, with wear and with stale tuning after wear. D uses a 0.49 Ω electrical path and the physical screening method. All searches used the earlier series resistance. Keep the original C controls on their archived assumptions. Use the frozen [nomination code](../../revd/nominate.py) and the exact settings in its output rather than rounded text.
