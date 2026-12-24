# Compared: smallest joint error two angle sensors can detect

Compared 2026-12-23. Blind page: [sensor-slip.md](sensor-slip.md). Ours: [ROBOTPACK](../../topics/ROBOTPACK.md), [WATCHER](../../topics/WATCHER.md) and the [virtual joint's inputs](../../../../independent/commercial/joint/outside/PARTS.md). Ours are simulation, the blind value is hand arithmetic. Nobody measured a joint.

## Answer

**The two pages agree on how far a healthy joint wanders. They disagree on the headline number, because ours is an alarm limit and theirs is an error that is always caught.**

- **Ours:** the alarm trips at **20 mrad** (0.020 rad) on heavy joints and 18 mrad on arm joints, after taking off the gear's twist.
- **Blind:** the alarm line is ±25 mrad, and **50 mrad** is always caught, for a gear with 35 mrad of play.
- **Ours on their scale:** about **33 mrad** always caught on a heavy joint, 25 on an arm. This holds only for our gear, with at most 8.6 mrad of play, and a joint sensor without angle error.
- **Better supported:** the blind page for the rule, sensor error and loose gears. Ours for twist, which the blind page makes too small for our gear.

**Advice:** keep 20 and 18 mrad, but only for a gear with little play. State three conditions beside them, below. **Do not use 20 mrad on the loose kit gear:** by hand a healthy joint would trip it.

## Terms

- **Mrad:** a thousandth of a radian. 17.45 mrad is 1 degree. At a hand 0.4 m out, 10 mrad is 4 mm.
- **Play:** free movement between the gear teeth, given here edge to edge.
- **Twist:** the gear bending under load, like a spring. It is torque divided by stiffness.
- **Healthy spread:** the largest difference between the two sensors when nothing is wrong.
- **Always caught:** limit + healthy spread. The joint may start at the far edge of its healthy range and must first cross all of it.

## The values side by side

| Quantity, mrad at the joint | Blind, loose gear | Blind, tight gear | Ours, heavy | Ours, arm | Virtual joint |
|---|---:|---:|---:|---:|---:|
| Play assumed, edge to edge | 35 | 10 | 1.7 to 8.6 | 1.7 to 8.6 | 2 to 30 |
| Is twist taken off? | counted as 1.3 | counted as 1.3 | yes, stiffness known within 10% | the same | no |
| Largest healthy spread | 25 | 13 | 13 | 6.5 | 42 |
| Alarm limit | 25 | 13 | 20 | 18 | 65 |
| **Always caught** | **50** | **25** | **33** | **25** | **107** |
| The same at the hand | 20 mm | 10 mm | 13 mm | 10 mm | 43 mm |

The "always caught" figures for ours are our hand sums: 20 + 13 = 33, 18 + 6.5 = 24.5, and 65 + 42 = 107. No study of ours planted errors of rising size to test them.

Where ours come from:

- **Play:** 5.76 mrad nominal, times 0.3 to 1.5 (`studies/gearing/catalog.py:73`, `studies/robotpack/pack.py:172-175`). Estimates.
- **Healthy spread:** 12 development robots, five jobs each (`studies/robotpack/results/twist-0.json` to `twist-5.json`). The page prints 0.013 and 0.006 rad. The files give 0.0130 and 0.0065.
- **Limits:** chosen on other simulated machines in the watcher study (`studies/watcher/results/limits.json`), before anybody looked at crouching legs.
- **Virtual joint:** `joint/outside/boards.py:26` and PARTS.md, "Limits of the watching board". Chosen on 20 machines.

## Do they agree?

**On the healthy spread, yes.** Put our largest play into the blind rule: 8.6 ÷ 2 + 7.6 = 11.9 mrad. Our simulation gives 13.0.

**Part of that match is luck.** The two sums contain different things:

- The blind sum has 5.2 mrad of joint sensor error. ROBOTPACK has none: `pack.cpp:70` gives the sensor only 0.1 mrad of noise and 14-bit steps.
- Ours has leftover twist, friction and motion. The blind sum has 1.3 mrad for twist.

**On the headline, only after converting.** 20 against 50 looks like a factor of 2.5. Like for like, at 8.6 mrad of play, the blind rule gives 8.6 + 15.2 = 24 mrad and ours 33. Ours is the looser one, because the limit sits 1.5 times above the healthy spread.

## Which is better supported, point by point

**1. The rule: blind.** It separates the alarm limit from the always-caught error. ROBOTPACK, WATCHER and PARTS do not. Only our [angle review](../angle/REVIEW.md), correction 6, adds 65 + 42 in the same way. "Limit 0.02 rad" is easily read as "finds 0.02 rad", which is wrong.

**2. Joint sensor error: blind.** It uses makers' figures, ours leaves the error out.

- The blind page allows 0.3 degrees (5.2 mrad) after calibration, as its own estimate.
- Our chosen chip supports that. The MA600 sheet gives at most 0.1 degrees after the user's calibration and at most 0.0045 degrees per °C of drift (Rev. 1.0, p. 7). Over 40 °C: 0.1 + 0.18 = 0.28 degrees = 4.9 mrad. Its field and supply-voltage errors are not in that sum.
- Without calibration the same sheet allows 0.6 degrees, or 10.5 mrad. The AS5047P allows 1.2 degrees, or 20.9 mrad, with an off-centre magnet (printed p. 7). I checked both sheets.

**3. Twist: ours.** The blind page took its stiffness from a precise steel gear, 7.9 N·m per arcminute, or about 27,000 N·m/rad. Ours is assumed at 1,614, about 17 times softer.

- 17.3 N·m on our gear: 17.3 ÷ 1,614 = 10.7 mrad. At half the stiffness it is 21.4, not 1.3.
- With 21.4 put in, the blind sum for the loose gear becomes 35 + 2 × 24 = **83 mrad**, not 50.
- So 50 mrad holds only if the twist is taken off first, or the gear is stiff. Neither page has a measured stiffness for our gear.
- With 10% of the twist left at a crouching knee (35 N·m, soft gear), 4.3 mrad replaces 1.3. The blind answer then moves only from 50 to 53.

**4. Play: blind range for a kit gear.** One user reports about 35 mrad on a new gear of the kit we chose, at a 25:1 ratio ([play](../gears/play.md), finding 1). ROBOTPACK never tried more than 8.6. That is a single report, so confidence is low to medium.

**5. A real planted fault: ours.** The twist rule found a wrong gear ratio on 12 of 12 robots. That error is 29 mrad at a knee angle of 0.4 rad (0.4 ÷ 14). It is below our 33, which is no contradiction: 33 is the size that no healthy offset can hide. The blind page tested nothing.

## Should our value change?

**The numbers can stay for a tight gear. The conditions must be written beside them.** I add the missing sensor error and the real play to our simulated spread, in a straight line, which is the cautious way:

| Heavy joint, twist taken off | Sum, mrad | Against the 20 mrad limit |
|---|---:|---|
| As simulated | 13.0 | fits |
| Plus a calibrated sensor, 5.2 | 18.2 | fits, barely |
| Plus an uncalibrated MA600, 10.5 | 23.5 | **trips a healthy joint** |
| Plus an uncalibrated AS5047P, 20.9 | 33.9 | **trips a healthy joint** |
| Catalogue stiffness (20.6) plus a calibrated sensor | 25.8 | **trips a healthy joint** |
| Calibrated, play 10 instead of 8.6 | 18.9 | fits, barely |
| Calibrated, play 35 instead of 8.6 | 31.4 | **trips a healthy joint** |

These are worst cases. They do not say how often a trip would happen.

**Conditions for 20 mrad on a heavy joint:**

1. The gear's own stiffness is measured within 10%.
2. The joint sensor is calibrated in place.
3. Play is at most about 12 mrad: 2 × (20 − 13 + 4.3 − 5.2) = 12.2.

**For arm joints** the same sum allows about 21 mrad of play: 2 × (18 − 6.5 + 4.3 − 5.2) = 21.2.

**For a gear with 35 mrad of play** the limit must be above about 31 mrad. Then about 63 is always caught. The price is a weaker ratio check: a 29 mrad error at a standing knee stays under the limit. The ratio check at set-up, already advised in ROBOTPACK, then becomes necessary.

**The virtual joint's 65 mrad is sound but loose.** By the blind rule its healthy spread is 15 + 24 = 39 mrad with 30 mrad of play and untouched twist. Our simulation gave 42. That is the best agreement between the pages. Taking the twist off could lower the limit, but the size needs a run (card 1).

## What this would move

| File | Suggested change |
|---|---|
| `topics/ROBOTPACK.md`, twist rule | Add the three conditions. Say that the runs had no sensor angle error and at most 8.6 mrad of play. Say "limit 20, always caught about 33" |
| `topics/WATCHER.md`, line 11 onwards | The same conditions beside "keep the tight limits" |
| `topics/STOPBOARD.md`, angle sensor | Calibrate in place. This is a requirement, not a refinement |
| `joint/outside/PARTS.md` | Beside 65 mrad, write "always caught: about 107 mrad, or 43 mm at the hand" |
| ROBOTPACK's "tight limit, not a wide one" | Stays. It is right for a tight gear |

**What does not move:** the choice of drive, the stop boards and the brakes. The falls after a slipped *motor* sensor do not move either. An error of 33 mrad at the joint is 33 × 14 = 462 mrad at the motor, about 1.5 electrical turns (18 degrees each, 20 per motor turn). Smaller motor slips are invisible to this comparison under either page's number. [RECOVER](../../topics/RECOVER.md) already says that the motor's own voltage must find them.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**Card 1: healthy spread with real errors.**
- Question: does 20 mrad still pass healthy robots with sensor error and more play?
- Why it matters: both were left out of the runs that support the limit.
- Method: repeat the `twist` runs with 0.3 degrees of sensor error and play of 6, 12, 20 and 35 mrad.
- Expected by hand: at most about 17, 20, 24 and 31 mrad.
- Would change our minds: under 20 at 35 mrad of play, or over 20 at 6.
- Load: heavy. Priority: high.

**Card 2: planted offsets.**
- Question: is the always-caught size really limit + spread?
- Method: add offsets of 15 to 60 mrad in steps of 5, both signs, to the joint sensor of healthy robots.
- Expected by hand: none missed from 35 mrad up on heavy joints as now modelled, some missed below about 30.
- Would change our minds: any miss at 40.
- Load: heavy. Priority: medium.

**Card 3: the real gear.** Measure play and stiffness of one gear on a bench fixture, with no arm attached. Expected: about 35 mrad for the kit gear. Would change our minds: under 12 mrad, because 20 mrad would then fit. Load: hardware. Priority: high.

## What this page did not check

- The blind page's Neugart, TI, RLS, SEW, patent and paper sources were not opened again.
- The false-alarm rate. Neither page has one for a real joint.
- Whether the drive's reported torque is good enough to work out the twist. ROBOTPACK used its simulated drive's own report.
- Slips while the power is off, which need a stored angle ([angle report](../angle/REPORT.md)).
