# Anticipating a rising force helped more than a harder squeeze

**Keep the low-force approach and test the contact signal separately.** A small forecast of normal force reduced overshoot in two grip challenges. It still lost many objects. The strongest result depends on a demanding assumption about the object's stiffness. These tests supplement the [ten original jobs](PANELS.md).

[Detector](../../revd/events.py) · [Request logic](../../revd/reflex.hpp) · [Combined simulation](../../revd/blend.py) · [First comparison](../../revd/catch.py) · [2,880 recorded cases](../../revd/evidence/catch.jsonl.gz)

## Use a change in shear as a clue, never proof of slipping

An object pulls downward on its fingertips. The controller estimates this shear from the shared suspension, with compensation for wrist acceleration. Compare the latest sample to a slowly adjusted baseline. A sudden change must be below 94% of the baseline and fall more than both 6% of the baseline and 0.055 N in 1 ms. A second path looks for six consecutive samples below 80%. The [earlier wrist study](REACTION.md) shows why a simple force threshold can misinterpret the wrist's own movement. The paired test disqualifies an alarm on an unchanged surface even if the arm actually shook the object loose.

## Limit the request before contact force overshoots

Use the larger of the two installed normal force estimates. Every millisecond measure its change, limit that change to ±0.65 N and give the previous filtered change and the new one equal weight. The soft controller projects a positive increase 3 ms ahead. When the projection exceeds 7.1 N it trims up to 0.8 N off its demand. It approaches 6.65 N, tapering the rise as the remaining error shrinks. Limit the request change to 0.36 N each millisecond, never going below the original 4.5 N during this response. Independent protection must still be able to veto it. The controller cannot use the true force or friction.

The first comparison uses seed 242931761 and 120 pairs per condition. It includes the original stiff search winner's station, [sampled currents](../../revd/sample.py), 0.49 Ω additional resistance, 0.35 µs short-pulse screen, the medium surface with 35 µm weakening and 30 ms recovery, two vertical substeps and strip geometry centered around 5 mm. Impose a 0.25 mm wrist movement and an unexpected change requiring a 4.52–6.05 N static squeeze, capped at the original friction. Compare four times the ordinary vertical object stiffness against the ordinary value. All methods missed 19 starts at the station. A rescue requires detection, actual movement over 20 µm, strict recovery and a suspension within range. Values below give **stiffer / ordinary** counts. Cases overlap.

| Method | False alarms | Rescued | Peak above 7.5 N | Trips |
|---|---:|---:|---:|---:|
| Two samples below 88%, 2 ms delay | 23 / 91 | 29 / 1 | 10 / 11 | 2 / 4 |
| New detector, 240 N/s to 6.9 N | 3 / 2 | 43 / 25 | 13 / 14 | 3 / 2 |
| New detector, 440 N/s to 6.9 N | 3 / 2 | 41 / 25 | 16 / 18 | 3 / 2 |
| Cap at 6.4 N instead | 3 / 2 | 34 / 29 | 0 / 0 | 0 / 0 |
| Forecast 5 ms, trim by up to 1.2 N | 3 / 2 | 48 / 33 | 0 / 0 | 2 / 1 |
| Soft controller, 3 ms | 3 / 2 | 43 / 30 | 0 / 0 | 0 / 0 |

The first row retains mass compensation and the new physical models. It is a detector and response baseline, distinct from the frozen ten-task controller. Static force ratio estimates using early shear readings, alternative tapers, forecasts and simple caps are in the data. The 5 ms forecast got more rescues but incurred trips. Prioritize the soft controller for transfer. Neither target nor measured force is an independent bound on actual peak load.

## Test a second witness outside the command path

Freeze the [transfer comparison](../../revd/transfer.py) on new seed 931624159. Compare the detector at the original rise rate, the simple 6.4 N cap and the 3 ms controller on 96 wide cassette pairs across eight conditions. Keep an out-of-range reading disqualifying. The object can roll in one condition. Only the standard bump trial here includes ordinary and delayed release. No results may replace the earlier panels.

At the first request to squeeze harder, replay a separate permission calculation. Require startup test, arm, live authority, session and pair identity, no latched fault, sample age at most 2 ms, a request within the plan's range and allowed first increment, a normal reading of 3.5–5.5 N and positive shear below 96% of its baseline. Compare using the same suspension reading with a proposed sum of two locally sensed shear forces. Simulate the latter from contact forces through gain, bias, 4 g moving mass per side, 7 mN random noise and 1 mN quantization. Vary the delay between 1 and 2 ms. An unchanged control gets an injected shared false signal at 2.15 s with a plausible first change. Skip trials already reacting before the injection. Count protection refusals separately.

The separate witness costs extra sensing and needs its own failure analysis. The local-plus-shared version is outside the $149.19 allowance. This inspects only the first request and does not actuate the veto in the plant. A rejected request receives no permission credit. No inference is made about subsequent motion, current extinction, stale authorization later in the reaction, independent power, braking or safe restart. The [independent control requirements](../../REQUIREMENTS.md) remain.
