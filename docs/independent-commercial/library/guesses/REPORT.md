# Guess register: which guesses of the virtual joint matter

**Settle three mechanical things first: the arm, the gear kit's shaft, and the largest push the joint must accept.** Nothing here overturns the advice to buy the drive.

2026-12-23, reading and hand sums only, corrected after [three second checks](SECOND.md) and a citation audit. Project numbers are our simulation or estimates. Details: [mechanics](mechanics.md), [electrical](electrical.md), [stops](stops.md), [rank](rank.md), [REVIEW](REVIEW.md), [SOURCES](SOURCES.md). **Where they differ from this page, use this page.**

**Words.** *Play*: free movement before gear teeth touch. *Twist*: how far a loaded gear bends. *Flange*: the torque sensor between gear and arm. *Clamp*: a resistor that burns braking energy. *Permission*: an order's time limit.

## What it changes in our design

1. Describe the arm by mass, balance point and inertia. Predict again before ordering (1).
2. Fit a short steel output shaft **and** allow for 35 mrad of play. Until then, model aluminium (2).
3. Write down the largest push allowed. Subtract the expected twist in the **angle** rule. In the path rule it is optional (3).
4. Test the brake at 1.3 times the load for holding, 1.5 N·m at the motor, and at about 2.8 N·m for stopping. Support the arm (4).
5. Name the exact angle chip, program its pin setting and pulse rate, read both back, and measure the pulses (5).
6. If the owner approves such a test, start with slow brake stops and watch the flange peak (7).
7. State how the arm arrives before reading the holding current (11).

**Fallen:** "Order MA600, not MA600A" (5), and design changes for current noise (6), a longer permission (8) and the battery (9).

## Findings

**1. The example arm is not a weight in a hand.**
- Value: 17.28 N·m with 0.18 kg·m² needs at least 17.2 kg, centred within 0.10 m of the joint. A 4.4 kg weight at 0.4 m has 0.70 kg·m². With that extreme arm, a drive frozen at top speed lets the hand go 31 to 48 % further; with an even bar, about 13 to 21 %.
- Source: `joint/outside/data.py` 21; `studies/faults/joints.py` 9.
- Code reading, estimate. Confidence: high for the geometry, medium for distances.
- Affects: VIRTUALJOINT 34, HOLDARM, the locked prediction.

**2. The gear kit is probably softer and looser than our middle machine.**
- Value: we count its output shaft as steel, 3,100 N·m/rad. The maker sells it as aluminium 7075. That gives 3,100 × 26.9 / 79.3 = about 1,050. In a row with 1,614 for the rest: about 640. This is a low case: the 1,614 comes from a cable drive.
- One user reported about 2.0° (35 mrad) of play on new two-stage units. We draw 2 to 30 mrad.
- With that play, a quick lift (27.5 N·m) reaches the 0.065 rad angle limit at 27.5 / 0.0475 = 580 N·m/rad.
- Source: [REV shaft page](https://revrobotics.com/.5in-Rounded-Hex-Shafts); [REV kit page](https://www.revrobotics.com/rev-25-2109/); [forum post 154](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=8). See [kit](../gears/kit.md), [play](../gears/play.md).
- Maker's specification, user report, estimate. Confidence: high for the material, medium for stiffness, low for play (one person, no method).
- Affects: `data.py` 14 and 22.

**3. A moderate push trips "off its path".**
- Value: about 68 N at the hand on the nominal gear, 43 N on the softest we draw, about 34 N with finding 2. Our simulated pushes stop at 50 N. Men averaged 113 to 136 N at **maximum** effort along a handle, where grip set the limit.
- Subtracting twist gains only 8 to 17 N in the path rule. In the angle rule, twist is about 43 of 60 mrad in a quick lift.
- Source: hand sum from `data.py` and `boards.py`; [push study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6774193), Table 2; [WATCHMORE](../../topics/WATCHMORE.md) 117 to 119.
- Estimate; measured by others. Confidence: medium.
- Affects: STOPBOARD, PARTS, `boards.py`.

**4. The brake numbers are typical, not guaranteed.**
- Value: 20 ms is a mean, "typical" tolerance ±20 %. 4 N·m is very likely, not guaranteed, and 30 % less above 100 °C. The slowest modelled brake grips 2.0 ms before the earliest timer reset.
- Accident insurers ask for 1.3 times the load every 8 hours or shift: 22.5 N·m here. The brake maker says 1 to 1.3. The guidance is for machine tools: our choice, not a duty.
- A brake that just passes 1.3 lets the hand move about 0.3 m, hence the 2.8 N·m. The maker wants the lowest brake torque above 1.25 times the test torque, so 2.8 fits up to 80 °C. Above that, ask the maker.
- Source: mayr B.8981.EN, **23/11/2023**, pp. 15, 18; mayr static test note, 04/26/2022, p. 1; DGUV FBHM-005 (17.08.2021, German copy), pp. 9 and 10, points 2.2 and 2.3; `studies/stopspec/limits.json`.
- Maker's specification, guidance, our simulation. Confidence: high for the text, medium for the distance.
- Affects: STOPBOARD 255, 297.

**5. The angle chip needs programming before it sends any pulse.**
- Value: the MA600's factory pulse rate is 1 kHz, but as delivered no pin carries the pulse signal. Our simulated board calls a sensor dead after 3.5 ms.
- Source: MPS MA600 Rev. 1.0, Tables 10, 24 and 29; `joint/outside/boards.py` 109.
- Maker's specification, code reading. Confidence: high for the sheet. The MA600A is unverified: no public sheet was found.
- Affects: STOPBOARD 71, 328.

**6. The joint's current sensors are perfect. No design change.**
- Value: noise, drift and gain error per phase are zero. The maker's simulator can add noise of 0.36 A RMS a phase. It is off by default and switched on in one test. The amplifier allows ±3 % gain error. The noise moves the hand about 0.4 mm.
- Source: `data.py` 32; `vendor/moteus/fw/test/simulation_fixture.h` 201, 238; `simulation_test.cc` 1352; TI DRV8353.
- Code reading, vendor claim, estimate. Confidence: high.
- Affects: `joint/SPEC.md` 109, which needs correcting.

**7. A brake stop can load the gear above the brake's own torque.**
- Value: the strongest brake gives 105 N·m through the gear. With the arm's bounce, hand sums give peaks of about 95 to 160. The flange is rated 100 N·m, safe to 120, 150 at most.
- Source: hand sums; `joint/outside/sensors.py` 5.
- Estimate. Confidence: high that 105 is no ceiling, low on the peaks.
- Affects: PARTS 20; BENCHDAY, "That the coupling holds a brake stop" (line 274 on 2026-12-23).

**8. Is 20 ms of permission enough? Keep it, and measure.**
- Value: in one published test on a Raspberry Pi 5, the worst delay was 9.4 ms, with the ordinary scheduler under heavy load. With real-time scheduling it was at most 1.8 ms. Each test lasted about 40 s (our sum). A planted 20 ms pause stopped three of three simulated arms, whose time-out was also 20 ms.
- PACKAGE's 50 ms is another setting: the maker's own time limit.
- Source: [arXiv 2604.19275](https://arxiv.org/html/2604.19275), Table 4; [CAPSTONE](../../topics/CAPSTONE.md) 103.
- Measured by others, our simulation. Confidence: medium.
- Affects: VIRTUALJOINT 22.

**9. Our 20 mΩ battery means a large pack. No design change.**
- Value: at 15 mΩ a cell, nine cells are 135 mΩ, two side by side 68, seven 19 (4.4 kg). A full pack reaches our clamp near 95 mΩ when two heavy joints return 647 W each. That needs about 12 rad/s, and the board stops the joint at 10.
- Source: Molicel P45B data sheet 1.2; [PACKAGE](../../topics/PACKAGE.md) 49; hand sum.
- Maker's specification, estimate. Confidence: high for the cell, low for the pack.
- Affects: `joint/outside/supply.py`, PACKAGE.

**10. Fixed friction is probably too low.**
- Value: we use 0.61 N·m. A fair range is 0.6 to about 3. Turn the bare motor first; keep the bench mark.
- Source: [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), III-C; `vendor/moteus/docs/mpat.html`.
- Measured on other hardware, estimate. Confidence: medium for the direction, low for the size.
- Affects: BENCHDAY, table row "Fixed gear friction" (line 83 on 2026-12-23).

**11. The locked holding current depends on how the arm arrives.**
- Value: friction allows 11.4 to 15.6 A. The locked range is 10.8 to 12.9 A.
- Source: hand sum; `joint/predict.py`.
- Estimate. Confidence: high for the bound, medium for a real bench.
- Affects: VIRTUALJOINT 268.

## Unknowns and page errors

- Rotor inertia and drag of the M8325s: not on the maker's page.
- The kit's stiffness, friction and wear at 15:1.
- Brake spread, pack resistance, long-run computer delays.
- Page errors: STOPBOARD 285 pauses after 100 ms of silence, but the drive let go at 20 ms. REVEINJOINT 188 says at most about 0.09 A on sister boards; its CONDITIONS 33 says 0.145 A.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

| Question and method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|
| A. Which distances and flange peaks at 0.18, 0.47 and 0.70 kg·m²? Include the strongest brake | +31 to 48 % at 0.70; 95 to 160 N·m | Under 10 % | heavy, 1 |
| B. Do healthy jobs stop at 500, 640, 1,000 N·m/rad with 35 mrad? | Stops near 580 | None at 500 | heavy, 1 |
| C. Which push trips a rule, 20 to 70 N? | 34 to 70 N | None at 70 N | heavy, 1 |
| D. How often are orders over 20 ms late in 8 hours, without a motor, with and without real-time priority? | Never | Once | hardware, 1 |
| E. Brake alone, cold and hot: time, torque | 24 to 32 ms, 4 to 7 N·m | Over 33.9 ms | hardware, 1 |
| F. Gear alone, unpowered: twist, play | 640 N·m/rad, 35 mrad | Over 1,600, under 10 mrad | hardware, 1 |

## What changed after review

**Withdrawn after the first review:** "the maker states no ±20 %" (true only of the 2022 edition); tuning limits for a 180 N push; "the clamp works in ordinary hard braking"; "three rotor inertias"; "nobody has published play for this gear".

**Fallen after the second checks:** the four items listed at the top, and the claimed conflict between 20 and 50 ms.

## Corrected after the citation audit

All nine corrections were checked at the source and accepted.

- **MA600A (5):** its only sheet found is confidential. Everything taken from it was removed from this folder.
- **MA600 (5):** 1 kHz is a rate setting. No pin sends pulses as delivered.
- **Current noise (6):** off by default in the maker's simulator.
- **Computer delay (8):** scheduler and load added; "worst published" removed.
- **DGUV (4):** pages 9 and 10 in the German copy. The English edition has both points on p. 9.
- **BENCHDAY (7, 10):** both pointers renewed, since the page was edited. The one in 7 is a best match by topic.
- **LAPP cable and Go2 idle power:** corrected in [SOURCES](SOURCES.md) and [electrical](electrical.md).
- **Confidential battery specification:** one figure removed from [REVIEW](REVIEW.md). In [electrical](electrical.md), one test condition that the public sheet does not state was removed. The cell figures here come from the maker's public sheet 1.2.
