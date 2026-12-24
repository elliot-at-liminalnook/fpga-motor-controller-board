# What would hold the elbow?

**Of the open-drive sets we can price, use the leg's motor set: M8325s, moteus x1, 15:1 gear, mayr size 60 brake.** The elbow must hold 8.1 N·m. By hand this set holds 18 to 26 N·m expected and 12 to 18 on a bad day. The spread is the motor's cooling, which nobody has published. It passes over the whole spread.

**The lightest cure is a higher gear, about 36:1, on the present small motor.** By hand it holds 16 N·m expected and 10.9 on a bad day, with no added weight. Two things block it: the be8108 motor has no healthy source, and nobody has published the gear's friction or life.

**25:1 is not enough.** It holds about 11 N·m expected but 7.2 on a bad day, which is 11% short.

**The big motor's real cost is weight, not money.** It adds 0.64 kg per elbow, so the shoulder carries 1.6 N·m more. At the be8108's old asking price of about $180, both sets cost about the same.

**For a long still hold, close the brake.** Size 60 holds 26.6 N·m at 14:1 with no motor current. It does not help while the arm moves slowly under load.

**No motor swap covers every braking shoulder.** The usual case asks 27 N·m of the elbow. The brake's upper tolerance could make that 48 to 65. So the elbow brake must still close with the shoulder's.

**The shoulder is the harder problem.** It fails the bad day before we add anything. Lighter wrists help both joints.

*2026-12-23, corrected the same day by a second reader. Reading and hand sums only. Nothing was bought, built, run or measured. Arm masses are estimates from a drawing.*

## Words

- **Hold:** torque kept up for ever at standstill, with the winding at 110 °C in 40 °C air.
- **Bad day:** motor 10% weak, 30% more winding resistance, twice the gear friction.
- **Km:** torque per square root of heat, N·m/√W. Higher is better.
- **K/W:** degrees of warming per watt. Lower is better.
- **Drag:** the motor's own turning resistance. We quote holds before drag, and give the figure after drag where it matters.
- **Frameless:** a bare rotor and stator. You build the housing, shaft and bearings.

## The options side by side

Need: **8.1 N·m** held, about **27 N·m** for roughly 0.1 s, 5 rad/s. "Shoulder" is its load with the arm straight, level and holding 1 kg.

| Option | Hold, expected / bad day | Short peak, expected | Unit mass | Shoulder | Price seen | Drive | Verdict |
|---|---:|---:|---:|---:|---|---|---|
| 0. Today: be8108, 14:1 | 6.2 / 4.1 | about 15 at 20 A | 1.15 kg | 20.7 | $378; $458 at the old motor price | n1 | fails |
| 1. be8108, 25:1 | 11.0 / 7.2 | 27 (21 on a bad day) | 1.15 kg | 20.7 | as option 0 | n1 | expected only |
| 2. be8108, **36:1** (9:1 then 4:1) | **16 / 10.9** | 39 (31 on a bad day) | 1.1 kg, 1.0 with a size 50 brake | 20.4 to 20.6 | $406; $486 at the old motor price | n1 | **lightest pass, if motor and gear can be proven** |
| 3. TQ ILM-E85x13 star-serial, 15:1 | passes if cooling is better than 7.4 / 3.4 K/W | 37 at 20 A | about 1.5 kg, housing guessed | 21.6 | motor €244 in another winding | n1 | good numbers, most work |
| 4. **M8325s, 15:1** | **18 to 26 / 12 to 18** | 63 at 60 A | 1.79 kg | 22.3 | $456 | x1 | **does the job** |
| 5. RobStride 06 | 8 on the maker's plate / unknown | 36 for 1 s | 0.62 kg, **no brake** | 19.4 | $210 | built in, closed | no margin |
| 6. RobStride 03 | 13 on the plate / unknown | 60 for 1 s | 0.93 kg, **no brake** | 20.2 | $225 | built in, closed | strong, but no brake |
| 7. Damiao J4340P, 48 V | 9 rated while turning / unknown | 27 | 0.375 kg, **no brake** | 18.8 | not checked | built in, closed | probably too slow |
| 8. Dynamixel YM070-210-A099 | 14.6 rated / unknown | 31.7 | 0.98 kg **with brake** | 20.3 | $2,390 to $2,748 without the brake | built in, 24 V | complete, dear, closed |
| 9. Keep option 0, **carry less** | 6.2 / 4.1 | 15 | 1.15 kg | falls with the load | $0 | n1 | about 0.3 kg expected; none on a bad day |
| 10. Option 1 **with lighter wrists** | 11.0 / 7.2 against **6.3** needed | 27 | 1.15 kg | **16.7** | not priced | n1 | passes on paper |

- Masses of options 0 to 4 include the brake and a gear of about 0.55 to 0.58 kg. Prices leave out brake and angle sensor.
- The $100 for a be8108 is our estimate and no listing supports it. Old asking prices were about $180 ([prices](../cost/prices.md), finding 8).
- Ratings of options 5 to 8 are the makers' own, in cooler air. RobStride's need a metal plate. Do not compare them directly with our 40 °C sums.

## Hand sums

**1. The load.** Forearm, wrists, hand and 1 kg: 0.828 kg·m × 9.81 = 8.1 N·m with new wrist brakes ([brake sizes](brake-sizes.md)). Empty hand: 8.1 − 1.0 × 0.34 × 9.81 = **4.8 N·m**. The elbow's own motor sits almost on its axis, so its weight hardly loads the elbow.

**2. The heat rule.** Held still, one phase can make twice the average heat. Allowed rise 70 °C; hot copper resists 1.33 times more. So allowed cold heat = 70 ÷ (2 × 1.33 × K/W).
- be8108: Km = 0.0615 ÷ √(1.5 × 0.091) = 0.166. At 2.74 K/W: 9.6 W, so 0.166 × √9.6 = **0.516 N·m** at the motor. Bad day: 0.9 × 0.166 × √(9.6 ÷ 1.3) = **0.407**.
- M8325s: Km 0.437. Its cooling is **not published**. Our guesses run from 1.27 to 2.7 K/W ([motor choice](motor-choice.md), sum 3).
  - At 1.27: 20.7 W, so **1.99 N·m**, bad day **1.57**.
  - At 2.7: 9.75 W, so **1.36 N·m**, bad day **1.08**.

**3. At the joint.** 14:1 friction is 0.406 N·m plus 9.65%. For two bought stages, 0.609 plus 11.9%. A bad day doubles both. Both are borrowed from other gears.
- 14:1: (0.516 × 14 − 0.406) ÷ 1.0965 = **6.2**. Bad day (0.407 × 14 − 0.812) ÷ 1.193 = **4.1**. Both match the project's stored results, so the rule is the same one.
- 25:1: (0.516 × 25 − 0.609) ÷ 1.119 = **11.0**. Bad day (0.407 × 25 − 1.217) ÷ 1.238 = **7.2**. After 0.030 N·m of motor drag: 10.3 and 6.6.
- 36:1: (0.516 × 36 − 0.609) ÷ 1.119 = **16.0**. Bad day (0.407 × 36 − 1.217) ÷ 1.238 = **10.9**. After drag: 15.1 and 10.0.
- M8325s, 15:1: (1.99 × 15 − 0.609) ÷ 1.119 = **26** at best, (1.36 × 15 − 0.609) ÷ 1.119 = **18** at worst. Bad day **18** and **12**. After an estimated 0.165 N·m of drag, the bad day is 16 and 10.

**4. How bad may the M8325s's cooling be?** On a bad day the elbow asks (8.1 × 1.238 + 1.217) ÷ 15 ÷ 0.9 = 0.833 N·m. That is (0.833 ÷ 0.437)² × 1.3 = 4.7 W, so 70 ÷ (2.66 × 4.7) = **5.6 K/W**. After drag it is 3.7. Our guesses end at 2.7. Only the literal reading of the maker's 18 A guide, 5.5 K/W, would spoil it.

**5. The drive's limit.** An n1 with a fan holds about 8 A still in 40 °C air ([drive heat](drive-heat-again.md)).
- be8108, 14:1: (8.1 × 1.0965 + 0.406) ÷ 14 ÷ 0.0615 = **10.8 A**. Too much.
- be8108, 25:1: (8.1 × 1.119 + 0.609) ÷ 25 ÷ 0.0615 = **6.3 A**. Bad day 8.1 A, on the line.
- be8108, 36:1: **4.4 A**, bad day 5.6 A. Fine.
- M8325s, 15:1: 0.645 N·m ÷ 0.083 = **7.8 A**, bad day 10.0 A. That is why it needs an x1, which holds 28 to 36 A.
- ILM-E85x13: 0.645 ÷ 0.141 = **4.6 A**, bad day 5.9 A. An n1 is enough. The sheet's 16.4 W at 9.79 A shows that its amps are peak amps, like ours: 0.75 × 0.228 × 9.79² = 16.4.

**6. The short peak.**
- be8108 at 20 A, 14:1: (0.0615 × 20 × 14 − 0.406) ÷ 1.0965 = **15 N·m**.
- 25:1: (1.23 × 25 − 0.609) ÷ 1.119 = **27**. Bad day (1.107 × 25 − 1.217) ÷ 1.238 = **21**, too little.
- 36:1: **39**, bad day **31**.
- ILM-E85x13 at 20 A: (0.141 × 20 × 15 − 0.609) ÷ 1.119 = **37**. Its 2.8 N·m is below the printed 4.43 N·m peak.
- M8325s at 60 A: (4.72 × 15 − 0.609) ÷ 1.119 = **63**.

**7. Speed at 5 rad/s on an empty 9-cell battery.** We have about 12.6 V per phase.
- be8108, 36:1 at 20 A: 180 rad/s × ⅔ × 0.0615 = 7.4 V, plus 1.8 V in the resistance. Inductance adds 4.0 V at right angles. Together √(9.2² + 4.0²) = 10.0 V. It fits, with less room than 25:1.
- ILM-E85x13 star-serial at the 27 N·m peak: 7.1 V + 1.7 V, with 3.1 V at right angles = 9.3 V. Fine.
- J4340P: 100 rpm × 24.8 ÷ 48 = 52 rpm = 5.4 rad/s with **no load**. Almost nothing is left.

**8. Cooling the ILM-E85x13 needs.** Expected (0.645 ÷ 0.342)² = 3.6 W, so 70 ÷ (2 × 1.33 × 3.6) = **7.4 K/W**. Bad day (0.833 ÷ 0.342)² × 1.3 = 7.7 W, so **3.4 K/W**. Motor drag is not included. TQ publishes no figure and says heat depends on the mounting.

**9. What elbow weight costs.** The elbow motor is 0.25 m from the shoulder: 0.25 × 9.81 = **2.45 N·m per kg**. The 20.4 N·m on file assumes a 1.02 kg unit.
- M8325s: 0.84 + 0.58 + 0.08 + 0.29 = 1.79 kg. (1.79 − 1.02) × 2.45 = +1.9, so 22.3 N·m. Against today's 1.15 kg unit it is +1.6.
- The shoulder motor's best case is 26.1 N·m expected and 18.0 on a bad day. At 2.7 K/W it holds only 17.7 expected.
- So the shoulder passes even the expected day only if its cooling is better than 2.1 K/W at 20.4 N·m. At 22.3 it needs 1.7. Our guess, 1.3 to 2.7, straddles both.
- On a bad day it fails at both weights.

**10. Carrying less.** Each kg in the hand costs the elbow 3.34 N·m.
- Motor limit: (6.2 − 4.8) ÷ 3.34 = 0.43 kg.
- n1 limit at 8 A: (8 × 0.0615 × 14 − 0.406) ÷ 1.0965 = 5.9 N·m, so **0.34 kg**.
- Bad day: 4.1 is less than the empty arm's 4.8. **Even an empty hand fails.**
- Or lower the forearm: 5.9 N·m carries 1 kg only when it hangs about 43° below level (cos 43° = 0.73).

**11. Lighter wrists.** Two wrist units of 0.42 kg (0.30 plus a 0.12 kg brake) replace 0.85 kg each.
- Elbow: 8.1 − 0.43 × (0.20 + 0.22) × 9.81 = **6.3 N·m**.
- Shoulder: 20.7 − 0.43 × (0.47 + 0.49) × 9.81 = **16.7 N·m**. That is under the shoulder's best-case bad day of 18.0, or 16.0 after drag. With poorer cooling it is not.
- 0.30 kg is the mass of a closed geared unit. **We have no open wrist unit that light.**

**12. Brake and ratio go together.** All rows meet the load. Hot means above 100 °C, where mayr takes off 30%.

| Set | Brake torque at the joint | Largest, with the maker's +75% | Stop from 5 rad/s, cool / hot |
|---|---:|---:|---:|
| be8108 14:1, size 60 | 26.6 N·m | 47 | 20° / 28° |
| M8325s 15:1, size 60 | 28.5 | 50 | 21° / 30° |
| be8108 25:1, size 50 | 17.5 | 31 | 31° / 52° |
| be8108 25:1, size 60 | 47.5 | 83 | 15° / not summed |
| be8108 36:1, size 50 | 25.2 | 44 | 25° / 36° |
| be8108 36:1, size 60 | 68.4 | 120 | 14° / not summed |

- A grip that hard throws more load back to gear and shoulder. At 36:1, size 50 is the better match and saves 0.10 kg.
- *Example, 36:1, size 50:* total inertia 0.224 × 0.881 + 0.143 + 0.010 = 0.350 kg·m². Falling (7.14 − 0.61) ÷ 0.350 = 18.7 rad/s² for 28 ms gives 5.52 rad/s after 0.147 rad. Braking (25.2 + 0.61 − 7.14) ÷ 0.350 = 53.3 rad/s², so 0.286 rad. Sum 0.433 rad = 25°.
- The 28 ms was worked out for size 80. For other sizes it is an assumption.

**13. Rotor weight seen at the joint.** It grows with the ratio squared. The loaded forearm is 0.224 kg·m².
- be8108: 0.022 at 14:1, 0.069 at 25:1, **0.143** at 36:1.
- M8325s: 0.120 at 15:1, from an estimated rotor. At 25:1 it would be 0.33, more than the forearm. That is why we do not suggest M8325s at 25:1 with an n1, though its current would fit.
- A knock therefore feels harder with either cure than with today's 14:1.

## Findings

**A. Heat and drive current limit the light elbow, not its peak torque.** A higher ratio cures both, and 5 rad/s leaves enough voltage up to 36:1. *Type:* estimate. *Confidence:* medium; the 2.74 K/W is the drive maker's fit, the friction is borrowed. *Affects:* `topics/PACKAGE.md` ("Other arm joints"), `studies/package/spec.py` (`arm`, ratio 14).

**B. Both 25:1 and 36:1 can be built from one kit, but neither is rated for our job.**
- Base kit $36, 261 g. 5:1 stage $32, 138 g. 4:1 stage $32, 133 g. 9:1 stage $60, 122 g.
- 36:1 from 9:1 and 4:1: $128 and 516 g without shaft. The maker recommends the 9:1 as first stage. Its own 36:1 bundle uses three stages instead: 3:1, 3:1, 4:1, by sum $132 and 704 g.
- Breaking loads, standing still: 9:1 180 N·m, 5:1 240, 4:1 270, hex output 250.
- We could not read the chart of allowed 9:1 pairs, which is an image. We found no efficiency figure.
- *Source:* [kit](https://www.revrobotics.com/rev-25-2109/), [9:1 stage](https://www.revrobotics.com/rev-21-2129/), [load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings). *Type:* maker's specification. *Confidence:* high for the parts, low for life.

**C. Play is a reason for doubt about any kit gear.** One user reports about 2.0° at 25:1 when new. At a hand 0.4 m out that is 14 mm. He also reports about 15° after an hour near 75 N·m. *Source:* [play](../gears/play.md), findings 1 and 2. *Type:* user report. *Confidence:* low. No figure exists for 36:1.

**D. Friction on the motor side decides whether 36:1 works.** The bad day needs 11.25 ÷ 36 = 0.312 N·m from a motor that gives 0.407. So motor drag and gear drag together must stay under **0.095 N·m**. The motor alone is about 0.030. *Type:* estimate. *Confidence:* medium. This is the cheapest thing to measure on a bought gear.

**E. A rated gear does not rescue the small motor.**
- Neugart PLE060, two stages: 40 N·m cyclic and 61 maximum at 25:1, 44 and 65 at 32:1, 1.0 to 1.1 kg, below 12 arcmin (0.2°) of play.
- Its average idle torque is 0.10 N·m at the input. Doubled for a bad day, and with motor drag, a be8108 at 32:1 holds (0.407 − 0.030 − 0.20) × 32 ÷ 1.062 = **5.3 N·m**. That fails.
- With an M8325s at 15:1 it suits the job: 44 cyclic, 70 maximum. It adds about 1.2 N·m at the shoulder.
- *Source:* PLE catalogue, printed pp. 20 and 21, saved copy `docs/datasheets/library/neugart_PLE_2026_05_EN.pdf`. *Type:* maker's specification plus our sum. *Confidence:* high for ratings. The fail is harsh, because friction can also help a still hold.

**F. The TQ ILM-E85x13 star-serial suits an n1.** 0.141 N·m/A, Km 0.342, 1.37 N·m rated, 4.43 peak, 356 g frameless. The shop lists the star-parallel version at €244.38 before tax, 6 to 8 weeks, with Hall and PT1000 sensors. It offers star-serial without showing a price. *Source:* [ILM-E sheet Rev 0107](https://www.tq-group.com/filedownloads/files/products/robodrive/data-sheets/en/DRVA_DB_Servo-Kits_ILM-E_EN_Rev0107_Web.pdf), "Basic data" and "Star-serial"; [shop](https://robodriveshop.tq-group.com/en/ILM-E85x13-VSP/332806-332539). *Type:* maker's specification. *Confidence:* high on data, low on cooling and finished mass.

**G. RobStride publishes a locked rating, which few makers do.** RS06: 8 N·m locked against 11 turning, 615 g. RS03: 13 against 21, 928 g. Both on a 200 × 200 mm aluminium plate, which an arm does not have. *Source:* RS series specification, PDF pp. 19, 21, 31 and 33; [RS06 price](https://www.seeedstudio.com/Robostride-06-Actuator-p-6668.html). *Type:* maker's specification. *Confidence:* high that it is printed. The specification pages and the shop page show no brake option.

**H. One bought unit has motor, gear, brake and drive together.** Dynamixel YM070-210-A099: 14.6 N·m continuous, 31.7 maximum, 980 g, 57.3 rpm unloaded, spring brake. It wants 24 V, so it needs a converter. The part of the page we read gives no brake torque. *Source:* [maker's manual](https://emanual.robotis.com/docs/en/dxl/y/ym070-210-a099-rh). Price: search index only, for the version without a brake. *Confidence:* high on ratings, low on price. Other joint units with a brake option appeared in one search at $1,245 and $1,392. We did not open those pages.

**I. The light motor is hard to buy.** The 135 KV be8108 we modelled is listed as discontinued ([prices](../cost/prices.md)). Hobbywing's [M8108U](https://www.hobbywing.com/en/products/m8108u) is about the same size and mass: 165.2 mΩ at 100 KV, 238 g. The page does not say how the resistance was measured.
- Read per phase, Km is 0.166, the same as the be8108.
- Read between two leads, it is 0.235. Even 14:1 would then hold about 8.9 N·m expected, if it cools like the be8108.
- *Type:* maker's specification plus our sum. *Confidence:* low. One question to the maker settles it.

## What we suggest

1. **Now, for nothing:** add the rule "for a hold longer than a few seconds, close the elbow brake, then let the motor rest". Limit motor-held loads to about 0.3 kg with the forearm level.
2. **Next, on paper:** run 25:1 and 36:1 in the sizing study. They cost no weight.
3. **For a robot that must work with 1 kg held out:** plan M8325s, x1 and a size 60 brake at the elbow. Then recheck the shoulder, fuse and clamp. Switch to 36:1 only if a small motor can be bought and the gear's drag and play are measured.
4. **Before ordering, ask if the wrists can be lighter.** It is the only change here that helps elbow and shoulder together.

## What would change this

- **Real masses.** All loads rest on drawn parts. An extra 0.1 kg in each wrist unit adds about 0.4 N·m at the elbow.
- **A measured M8325s, held still.** Over 3.7 K/W, the elbow's bad day fails after drag. Over about 2 K/W, the shoulder already fails on an ordinary day.
- **A measured be8108.** Under 2.2 K/W, 25:1 would pass the bad day before drag: 7.2 grows to about 8.1.
- **The shoulder brake's real torque.** At its upper tolerance, only the elbow brake helps.
- **Cooler air.** At 20 °C the n1 holds about 14 A still, so today's 14:1 elbow is inside its drive's limit. Its motor still stops at about 7.1 N·m.

## Experiment cards

Proposals only. No hardware step on this page is approved.

| Question | Why | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Do 25:1 and 36:1 pass in our sizing study? | Lightest cure | Run `studies/package/sweep.py` for the arm with hold 8.1, peak 27, ratios 14, 15, 20, 25, 36, two-stage friction and motor drag | After drag: 10.3 / 6.6 at 25:1, 15.1 / 10.0 at 36:1 | 36:1 under 8.1 on a bad day, or short of voltage | light | 1 |
| Does a heavier elbow hurt the two-joint stop? | It adds load to a weak shoulder | Add a 1.79 kg elbow to the planned two-joint run (R1 in the [queue](../QUEUE.md)) | Shoulder hold +1.9 N·m | Hand travels over 10% further | light | 2 |
| How much drag and play has a 36:1 kit gear? | Decides option 2 | Unpowered gear on a bench, no motor: turn the input with a torque gauge; then lock it and rock the output | Drag under 0.06 N·m; play about 2° | Drag over 0.065 N·m, or play over 3° | hardware | 3 |
| How warm does a small motor get, held still? | Decides options 1 and 2 | Locked, guarded bench motor at 6.3 A for 30 minutes, winding sensor, three rotor angles | About 35 °C of rise at the worst angle | Over 50 °C | hardware | 4 |

## Not covered

- Upper-arm twist sees the same 8.1 N·m and needs the same decision. In the drawing its motor sits at the shoulder point, so a heavier one adds no shoulder torque there. It still adds mass to the robot.
- Gear life, how a be8108 mounts to the kit, and brake wear from frequent holds.
- Whether a stiffer, heavier-feeling 36:1 joint is acceptable near people.
- Springs or counterweights at the elbow. We did not study them.

## Other sources

- Loads, 27 N·m and 48 to 65 N·m: [brake sizes](brake-sizes.md); [two joints](../wave3/twojoints/REPORT.md), finding 1. Estimates.
- Motor and friction figures: `studies/gearing/catalog.py`, `studies/legratio/parts.py`; [motor choice](motor-choice.md). Settings and ratios: `studies/package/spec.py`; stored limits: `studies/package/stretch.json`. Arm drawing: `studies/robotpack/pack.py`.
- mayr sizes 50 and 60: brochure P.898000, saved copy `docs/datasheets/library/mayr-p_898000_v06_en_05_10_2023.pdf`, PDF p. 6. Torque, mass, holding power, +75% tolerance, heat reductions.
- J4340P: Damiao selection guide 2025, p. 13 (9 N·m rated at 36 rpm, 27 peak, 100 rpm unloaded at 48 V, 375 g). The [cost study](../cost/cheaper.md), finding 6, reached the same speed doubt.
- Dynamixel prices disagree: $2,389.90 and $2,748.39, both from a search index of the maker's US shop.

## Checked by a second reader

*2026-12-23. All sums were redone by hand.*

**Opened again and upheld:** TQ ILM-E sheet and shop page; mayr brochure p. 6; Neugart catalogue pp. 20 to 22; RobStride specification pp. 19, 21, 31, 33; RS06 shop page; Damiao guide p. 13 and the J4340P manual; REV kit and load pages; Hobbywing page; Dynamixel manual, first three quarters.

**Changed:**
- **M8325s hold.** The page gave 26 and 18 N·m from the best end of our cooling guess. It is now a range, 18 to 26 and 12 to 18. The verdict survives.
- **Shoulder.** "Still passes the expected day" depended on the same best end. It now carries a cooling limit.
- **Cheaper option added:** 36:1 from a 9:1 and a 4:1 stage. The first version stopped at 25:1 and so said only the big motor passes.
- **Money.** "$78 more" rested on a motor price that no listing supports. At the old asking price the two sets cost the same.
- **Weight.** +1.9 N·m is against the 1.02 kg on file. Against today's unit it is +1.6.
- **Stock.** We saw no proof that the M8325s or the 5:1 stage is in stock in the US ([prices](../cost/prices.md)).
- **Peaks.** Today's 14:1 gives 15 N·m at 20 A with friction, not 17. 25:1 misses the 27 N·m peak on a bad day.
- **Neugart.** Its idle torque was left out. With it, the small motor fails the bad day.
- **Added:** play, stopping angles for each brake and ratio, and the rotor weight of the M8325s.

**Not checked:** Dynamixel and RS03 prices, the forum posts on play (taken from our own page), the 27 and 48 to 65 N·m shoulder loads, and the 8 A figure for the n1. Two shop pages refused us, so we do not know whether a be8108 can be bought today.
