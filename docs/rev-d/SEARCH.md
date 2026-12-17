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
