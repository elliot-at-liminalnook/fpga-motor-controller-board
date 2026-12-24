# Drive heat again: what x1, n1 and c1 hold with our own current limits

*2026-12-23, corrected the same day after [a review](drive-heat-again-REVIEW.md). Reading and hand arithmetic only. Nothing was built, run or measured. Follows [the heat check](../heat/SECOND.md), change 3.*

## The answer

**By hand, the x1 with its fan holds the ordinary leg and shoulder loads. Plan on about 31 A when it holds still in 40 °C air. That is not enough to rest in a deep crouch or on one leg on a bad day. The n1 with its fan holds the wrists, and an elbow that lifts 1 kg now and then. It does not reliably hold 1 kg still at the elbow, and it does not hold a sideways straight arm. A bare c1 needs a fan or cool air.**

| Endless current, peak of one phase | Fan, 20 °C | Fan, 40 °C | No fan, 20 °C | No fan, 40 °C |
|---|---:|---:|---:|---:|
| **x1, limit 60 A**, motor turning | 48 A | **40 A** | 21 A | 17 A |
| x1, turning, shortened tapers | 50 A | 42 A | 22 A | 18 A |
| **x1, held still** (rough: expected / pessimistic) | 40 / 32 A | **36 / 28 A, plan on 31** | 22 / 17 A | 18 / 14 A |
| **n1, limit 20 A**, motor turning | 16.9 A | **9.6 A** | 7.4 A | **1.7 A** |
| **n1, held still**, unluckiest angle (rough) | about 14 A | **about 8 A** | not worked out | not worked out |
| n1, turning, shortened tapers | 20 A, the limit (60 °C) | 15.2 A (**68 °C**) | 9.9 A (69 °C) | 5.1 A (70 °C) |
| n1, turning, board kept to 60 °C | 19.9 A | **11.6 A** | 8.0 A | 0.9 A |
| **c1, limit 5 A**, own 24 V supply, turning | 5 A (the limit) | 5 A (the limit) | 4.8 A | **2.5 A** |
| c1, turning, shortened tapers | 5 A | 5 A | 5 A (52 °C) | 4.3 A (**67 °C**) |

*Figures in brackets are the board temperature.*

- **Every n1 and c1 figure is for a turning motor unless it says otherwise.** Turning spreads the heat over all six switches. A joint that holds still does not.
- **There is no separate 10-minute rating for these boards.** Bare, they settle with a time constant of 2 minutes. With a fan it is about half a minute. After 10 minutes less than 1% of the warming is left, worth under 0.1 A.
- **The 10-minute allowance belongs to the motor**, which warms more slowly.
- **Shortened tapers give the n1 back part of its loss, at a price.** The board then lives at about 68 °C. The maker's calculator plans the n1 and c1 for 60 °C by default. At 60 °C the n1 gives 11.6 A, not 15.2.
- **They do not make the n1 a shoulder drive either.** Its be8108 motor reaches its own limit at about 8 to 12 A.

*Conditions: x1 and n1 at 37.8 V and 20 kHz with the 12 V and 5 V fan. c1 at 24 V and 30 kHz with a 5 V fan. Air means the air at the board, not in the room.*

**Why the maker's table looks better.** Its README lists 9 A bare and 26 A cooled for the n1, and 25 and 62 A for the x1, without conditions. The maker's own heat tables give about those figures in 20 °C air near 30 V, with the board at 60 °C (n1) or 100 °C (x1) and the strongest cooling listed. Our air is hotter, our voltage higher and our fan weaker. The two agree.

## Terms

- **Taper**: the temperature range where the drive lowers its current, before it stops.
- **Our tapers**: our 60, 20 and 5 A with the maker's taper widths. Lowering the limit also lowers the current allowed inside the taper.
- **Shortened tapers**: the fix proposed in [SECOND-1](../heat/SECOND-1.md). It narrows the range, so we never exceed the maker's own line.
- **K/W**: degrees of warming per watt.
- **Bad day**: motor 10% weaker, 30% more winding resistance, twice the gear friction (`studies/robotpack/pack.py:76`).
- **Junction**: the hot spot inside a switch. The drive cannot measure it. It uses a **junction guess**: the board sensor plus a calculated rise.
- **Held still**: one or two switches take most of the heat. The junction guess may then act before the board sensor.

## Which joints can each board carry?

40 °C air, with fans, our tapers. Holds only, except where the table says lifting or walking; bursts are in finding 6. The loads are our simulation or hand estimates for the 43.5 kg, 24-joint example robot.

**Where a current is a range, gear friction makes the difference.** The low figure is our simulation, where friction costs the motor almost nothing at rest. The high one is by hand, with the motor paying all the friction. Single figures in the bad-day column are by hand and pay it all.

| Joint | Task held | Current, expected | Current, bad day | Board limit, held still | Verdict |
|---|---|---:|---:|---:|---|
| Knee, x1 | Standing | 8 A | 10 A | 28 to 36 A | Yes |
| Knee, x1 | Example load 17.3 N·m, 15:1 | 16 A | 20 A | 28 to 36 A | Yes |
| Knee, x1 | Half crouch, 15:1 | 21 to 23 A | 22 to 29 A | 28 to 36 A | Yes. **No margin** at the harsh end of a bad day |
| Knee, x1 | **Deep crouch**, 15:1 | 29 to 32 A | 30 to 39 A | 28 to 36 A | **No margin, and no on a bad day.** Do not rest there |
| Hip pitch, x1 | 1 kg held in front | 11 to 12 A | 15 A | 28 to 36 A | Yes |
| Hip roll, x1 | Standing on two legs | 2 A | 3 A | 28 to 36 A | Yes |
| Hip roll, x1 | **Standing on one leg, trunk upright** | 31 to 35 A | 34 to 43 A | 28 to 36 A | **No margin, and no on a bad day** |
| Ankle pitch, x1 | Every logged task | 3 to 8 A | up to 10 A | 28 to 36 A | Yes |
| Shoulder pitch, x1 and M8325s | Straight arm, 1 kg | 18 A | 23 A | 28 to 36 A | Yes |
| Shoulder pitch, n1 | 1 kg in front, elbow bent | 15 to 16 A | 20 A | 8 to 9.6 A | **No** |
| **Shoulder roll, n1** | Straight arm out sideways, **empty hand** | 18 A | 22 A | 8 to 9.6 A | **No** |
| Shoulder roll, n1 | Arm hanging or working in front | 1 to 2 A | not worked out | 8 to 9.6 A | Yes |
| Elbow, n1 | 1 kg in front, bent | 9.1 to 9.9 A | 12.5 A | 8 to 9.6 A | **No**: fails at an unlucky motor angle, and on any bad day |
| Elbow or shoulder yaw, n1 | Forearm level, straight wrist, 1 kg | 10.7 A | 13.4 A | 8 to 9.6 A | **No** |
| Elbow, n1 | Lifting 1 kg every 3 s, averaged | 6.8 A | about 8 to 9 A | 8 to 9.6 A | Yes. **No margin** on a bad day |
| Wrists, n1 | 1 kg | 1.5 to 2.2 A | 3 A | 8 to 9.6 A | Yes |
| Hip yaw, ankle roll, n1 | Walking | **not logged** | **not logged** | 8 to 9.6 A | Unknown, see finding 5 |

| Finger, c1 bare, 13:1 | Hold, then burst | Allowed at that moment | Verdict |
|---|---:|---:|---|
| Expected | 1.5, then 3.6 A | 3.64 A | No margin |
| Bad day | 2.1, then 5.0 A | 3.0 A | **No**, the burst is cut |

**In 20 °C air** the n1 with its fan passes both elbow rows. On a bad day the level forearm (13.4 A) has almost no margin against the rough 14 A held still. The n1 still fails the sideways arm (18 against 16.9 A at best).

**The motor agrees about the two hard leg poses.** Our stored runs of the deep crouch at 15:1 end with the winding at 88 to 147 °C expected and 114 to 228 °C on a bad day, against a limit of 110 °C.

**What this suggests:**

1. **Treat shoulder roll like shoulder pitch** if the arm must reach sideways. That means an x1 and an M8325s on both.
2. **Do not plan to rest in a deep crouch, on one leg or in a long sideways reach.** Moving through them is a different, shorter load.
3. **Shorten the tapers on n1 and c1 only after the rerun, and decide the board temperature on purpose.** Kept to 60 °C, the n1's 11.6 A leaves the elbow 8 to 27% of room on expected loads, for a turning motor. It does not cover the elbow's bad day (12.5 to 13.4 A). The elbow motor may still overheat.
4. **A fan or cool air is a condition of using an n1 on any loaded joint.** With shortened tapers the wrists can do without one, on paper. A bare n1 already sits at 59 °C with no current at all.

## Hand sums

**The two lines.** The board settles at `T = air + R × (k0 + k1·I + k2·I²)`. The drive allows `I = limit − (limit − end) × (T − start) / width`. The endless current is where they meet.

| | R fan / bare, K/W | Heat in W | Allowed current, our tapers | Shortened tapers |
|---|---|---|---|---|
| x1 | 2.1 / 8.1 | 1.522 + 0.1362·I + 0.01145·I² | 60 − 5.33·(T − 90) | 60 − 9.33·(T − 96.4) |
| n1 | 4.1 / 11.7 | 1.603 + 0.1069·I + 0.01525·I² | 20 − 1.6·(T − 50) | 20 − 4.8·(T − 66.7) |
| c1 | 2.55 / 11.3 | 0.986 + 0.107·I + 0.051·I² | 5 − 0.32·(T − 50) | 5 − 0.92·(T − 66.3) |

*The x1 and n1 heat terms are 15% of the way from the maker's 36 V column to the 48 V one.*

**Checks at 40 °C, our tapers:**

| | Current | Heat | Board | Drive allows there |
|---|---:|---:|---:|---:|
| x1, fan | 40.3 A | 25.6 W | 93.8 °C | 39.9 A |
| x1, bare | 17.0 A | 7.15 W | 97.9 °C | 17.9 A |
| n1, fan | 9.58 A | 4.03 W | 56.5 °C | 9.6 A |
| n1, bare | 1.71 A | 1.83 W | 61.4 °C | 1.8 A |
| c1, fan | 5 A | 2.80 W | 47.1 °C | 5 A, no taper yet |
| c1, bare | 2.51 A | 1.58 W | 57.8 °C | 2.5 A |

The bare x1's allowed current is steep in temperature: 0.2 °C moves it by 1 A.

**The n1 kept to 60 °C.** With the fan in 40 °C air the heat allowed is 20 / 4.1 = 4.88 W, which is 11.6 A. At 15.2 A the heat is 6.75 W, so the board is at 40 + 4.1 × 6.75 = 67.7 °C.

**The n1 held still.** The sums above assume that the sensor reads the board's average. It does not: it sits beside switches 0 and 1, at one end of the row (`fw/moteus_hw.cc:432-505`).
- Each degree the sensor reads high costs 1.6 / (1 + 1.6 × 4.1 × 0.40) = 0.44 A.
- At 9.6 A, with the peak in the phase beside the sensor, that phase makes about 0.5 W more than an even share: 0.2 W from resistance and 0.25 W from switching.
- In the maker's still-air network that lifts the sensor by about 4 °C. This step is rough.
- 4 × 0.44 = 1.8 A, so about **8 A**. A fan should shrink the effect. At lucky angles the drive allows more than 9.6 A.
- In 20 °C air the same method gives about 14 A.

**Ten minutes.** Time constant = R × heat capacity.
- x1: 2.1 × 14.8 = 31 s with a fan, 8.1 × 14.8 = 120 s bare.
- n1: 4.1 × 10.3 = 42 s, 11.7 × 10.3 = 121 s.
- c1: 2.55 × 10.7 = 27 s, 11.3 × 10.7 = 121 s.
- Bare, 600 s is five time constants. What is left is e⁻⁵ = 0.7% of the rise. For the x1 that is 0.4 °C, or 0.09 A.

**x1 held still.**
- Our own simulation gives 42 A expected and 34 A pessimistic: 37.8 V, 15 kHz, 40 °C, fan, maker's 120 A limit ([THERMAL](../../topics/THERMAL.md)).
- I assumed the junction guess is what limits it there. The allowed junction at 42 A is then 115 + 78 / 5.6 = 129 °C, a rise of 89 °C.
- At our 60 A limit the line is 60 − 3.2 × (T − 115). Scaling the rise with board heat, the lines meet near 40 and 32 A.
- 20 kHz costs 11 and 13% in the stored heat study (32.1 to 28.6 A, 29.5 to 25.6 A). That gives about **36 and 28 A**.
- In 20 °C air the same sum gives 45 and 37 A at 15 kHz, so 40 and 32 A at 20 kHz.
- Bare: 21 and 16 A in THERMAL, about 3% less for our taper and 11 to 13% less for 20 kHz, so 18 and 14 A. The 20 °C figures use the 1.24 ratio of the turning rows.

**Why plan on 31 A.** Two other routes land near the middle of the 28 to 36 A range.
- *From the maker's 36 A.* A code comment says a locked x1 with a fan holds 36 A. It most likely belongs to the delivered 120 A limit, because the comment describes checks with the delivered taper. That taper allows 36 A at a junction guess of 130 °C. Ours allows it only at 122.5 °C.
- If the maker's air was 25 °C, its 36 A becomes about 34.5 A with our limit, and about 31 A in 40 °C air. If its air was already 40 °C, it becomes about 34 A. The comment gives no air temperature, voltage or switching rate.
- *From the firmware's own network.* The reviewer solved it by hand, with the peak current far from the sensor. The lines meet at 30.6 A. I repeated the heat of the hottest switch at 36 A and got 5.9 W, against the review's 5.7 W. I did not repeat the temperatures.
- That second route leans low, because it lets the sensor read the board average. [THERMAL](../../topics/THERMAL.md) shows that this cuts too early on the x1. It also tried one angle only.
- So 31 A is a planning figure inside a wide range, not a better measurement.

**Loads.** Motor current = (torque × (1 + load loss) + fixed loss) / ratio / torque per ampere. On a bad day both losses double and torque per ampere falls by 10%.
- Elbow, forearm level, 1 kg: weight moments beyond the elbow are 0.044 + 0.349 + 0.087 + 0.340 = 0.820 kg·m, so 8.04 N·m. (8.04 × 1.0965 + 0.41) / 14 / 0.0615 = **10.7 A**. Bad day: (8.04 × 1.193 + 0.82) / 14 / 0.0554 = 13.4 A.
- Elbow, 1 kg in front, bent: 7.43 N·m. Our simulation gives 9.1 A. By hand, 9.9 A, and 12.5 A on a bad day.
- Shoulder roll, straight arm, empty: 13.8 N·m. (13.8 × 1.0965 + 0.41) / 14 / 0.0615 = **18 A**. With 1 kg, 19.8 N·m would need 26 A, above our 20 A limit.
- Shoulder on x1, 15:1, two-stage gear: (19.8 × 1.119 + 0.61) / 15 / 0.083 = **18.3 A**. Bad day: (19.8 × 1.238 + 1.22) / 15 / 0.0747 = 23 A.
- Hip roll, one leg: 26.2 kg of trunk and arms at 0.09 m and the 8.6 kg free leg at 0.18 m make 3.92 kg·m, or 38 N·m. (38 × 1.119 + 0.61) / 15 / 0.083 = **35 A**. Bad day: 43 A. With no friction at all: 31 and 34 A.
- Deep crouch: 34.7 N·m. (34.7 × 1.119 + 0.61) / 15 / 0.083 = **32 A**. Bad day: (34.7 × 1.238 + 1.22) / 15 / 0.0747 = 39 A. Our stored 15:1 runs give 29.0 and 30.4 A.
- Half crouch: 25.1 N·m, so 23 A by hand and 29 A on a bad day. Our stored runs give 21.1 and 22.0 A.
- **Why the two methods differ:** in the simulation the resting gear carries its own friction. A real joint that has just pushed upward may not get that help.
- Lifting on a bad day is only scaled: 6.8 A × 1.13 (the rise in our stored crouch cycle) to × 1.27 (by the rule above).

**The motors, for comparison.** 40 °C air, 110 °C winding, copper 33% more resistive when hot. The low figure is held still at the worst angle with no heat shared between windings. The high one shares it fully.

| | Endless | 10 minutes from cold, if the whole motor soaks up heat |
|---|---:|---:|
| be8108: 91 mΩ, 2.74 K/W | 8.4 to 11.9 A | 10 to 14.5 A |
| M8325s: 24 mΩ, 1.27 K/W (guess from weight) | 24 to 34 A | 35 to 49 A |

- be8108: 70 / 2.74 / 1.33 = 19.2 W cold, and √(19.2 / (1.5 × 0.091)) = 11.9 A.
- If only the copper soaks up heat, ten minutes gains 1% on the be8108 and 6% on the M8325s. Treat the last column as the kind end.
- With our 20 °C motor taper the drive cuts earlier than this.

## Findings

**1. With our settings, an n1 with its fan gives 9.6 A at 40 °C and 16.9 A at 20 °C while turning. Held still at an unlucky angle, about 8 A at 40 °C.**
- *Value and conditions:* 37.8 V, 20 kHz, 5 V fan, 20 A limit, maker's taper width. Our stored heat study says 13.8 A, for a hold that must still allow a double burst, with a 100 A limit.
- *Source:* heat and cooling tables, `vendor/moteus/docs/mpat.html:3019-3045`. Taper, `fw/bldc_servo_control.h:1021-1029`. Delivered values, `fw/bldc_servo_structs.h:539-546, 673-686`. Sensor position, `fw/moteus_hw.cc:432-505`. Repository: [mjbots/moteus](https://github.com/mjbots/moteus).
- *Type:* estimate from the maker's table and code reading.
- *Confidence:* high on the rule, medium on the turning amps, low on the 8 A. The maker's table is a fit with scatter: its current-squared term is 0.016 at 36 V, 0.011 at 48 V and 0.018 at 54 V. With 0.018 the 9.6 A becomes about 9.2 A.
- *Affects:* `topics/PACKAGE.md:23`, `topics/ROBOTPACK.md:181`, `studies/robotpack/runs.py:180`.

**2. The boards have no useful 10-minute rating.**
- *Value:* time constants of 27 to 42 s with a fan and about 120 s bare. The gain at 10 minutes is under 0.1 A.
- *Source:* the R and C pairs in `mpat.html:2582-2586, 3039-3045, 3130-3137`.
- *Type:* estimate from the maker's table.
- *Confidence:* high for a board in open air. Low in a closed joint, where the housing and motor warm the air for much longer.
- *Affects:* `topics/PACKAGE.md`, `topics/THERMAL.md`.

**3. The x1's room is smaller when held still than when turning. Plan on about 31 A.**
- *Value:* 28 to 36 A against 40 A, at 40 °C, 37.8 V, 20 kHz, with the fan. Read 36 A as a ceiling.
- *Source:* [THERMAL](../../topics/THERMAL.md), "The answer at 8:1"; `studies/package/heat.json`; the maker's 36 A comment and network, `fw/moteus_hw.cc:576-655`; `fw/fet_thermal_model.h`.
- *Type:* our simulation, scaled by hand, and code reading.
- *Confidence:* medium on the range, low on any one figure in it. The scaling assumes the junction guess limits first, and that its rise follows total board heat.
- *Turning is different:* by the reviewer's hand sum the hottest junction guess at 40 A is about 106 °C, below the 115 °C where that taper starts. The board sensor acts first, as the answer table assumes.
- *Affects:* `topics/THERMAL.md:13`, `topics/PACKAGE.md`.

**4. Shoulder roll is a heavy joint when the arm reaches sideways, and our parts list gives it an n1.**
- *Value:* 18 A with an empty hand, 26 A with 1 kg, against 8 to 9.6 A for ever and a 20 A setting. The motor fails too: 18 A is above its 8.4 to 11.9 A.
- *Conditions:* straight, level arm of the example robot, 14:1 one-stage gear, no help from friction.
- *Source:* arm masses and moments in [true-arm](true-arm.md), arm B; `studies/robotpack/pack.py` for the joints; motor data in `studies/gearing/catalog.py:51`. Our stored heat runs keep the arm in front, so they show only 1 to 2 A here.
- *Type:* estimate.
- *Confidence:* medium. The masses are partly guesses, but the gap is nearly double.
- *Affects:* `topics/PACKAGE.md:23-24`, `topics/ROBOTPACK.md:181`.

**5. The loads on hip yaw and ankle roll were never logged.**
- *Value:* by hand, standing on the edge of one foot asks the ankle roll for 43.5 kg × 9.81 × 0.035 m = 15 N·m, or 19 A. The n1 may give 19 A only while its board is below 50.4 °C.
- *What that means:* at 40 °C the average heat must stay under 10.4 / 4.1 = 2.5 W, which is about 5 A of average (root-mean-square) current.
- *Source:* contact points in `pack.py`; joint names in `studies/robotpack/results/heat-0.json` to `heat-3.json`, which list eight joints and not these two.
- *Type:* estimate and code reading.
- *Confidence:* high that they are missing, medium on the amps.
- *Affects:* `topics/ROBOTPACK.md`, `topics/STEPPING.md`.

**6. Bursts from a warm hold.** At 40 °C, our tapers, fans on:

| | Hold, then burst | Allowed at that board temperature |
|---|---|---|
| Arm joint, expected | 4.5, then 13.3 A | full (49.8 °C) |
| Arm joint, bad day | 6.0, then 16.5 A | 17.7 A (51.5 °C); slightly cut with 10% more heat |
| Largest n1 hold with a double / triple burst | 7.4 / 5.9 A | 14.8 / 17.8 A |
| Heavy joint, 15:1, bad day | 20.3, then about 55 A | board allows it (59 °C). **Junction not settled by hand** |

- *Source:* burst currents from `studies/package/passes.csv`; the rest as in finding 1.
- *Type:* estimate.
- *Confidence:* medium for the n1. For the x1 our 60 A limit starts its junction cut at 115 °C instead of 126. Only the rerun can say if that bites.
- *Affects:* `topics/PACKAGE.md:136`.

**7. Shortened tapers help the n1's elbow, but the board runs hotter than the maker plans for. Then the motor takes over.**
- *Value:* the n1 rises from 9.6 to 15.2 A turning, with its board at 68 °C. Kept to 60 °C it gives 11.6 A. The c1's 4.3 A bare means 67 °C; kept to 60 °C it gives 3.0 A.
- *What 60 °C is:* the default top temperature in the maker's calculator for the n1 and c1. The x1's is 100 °C. The maker gives no reason. It is not a ban: the delivered firmware tapers from 50 to 75 °C, and the shortened taper never allows more current than that one does.
- *Motor:* the be8108 holds 8.4 to 11.9 A. Our stored run of the elbow at 9.1 A ends at 77 °C with shared heat, or 124 °C with the hottest winding alone, passing 110 °C after 6 to 21 minutes.
- *Source:* `mpat.html:2511, 2963, 3053, 5474`; `studies/robotpack/results/heat-2.json`, "hold 1 kg in front", left elbow; margins from [SECOND-1](../heat/SECOND-1.md).
- *Type:* maker's default, our simulation and estimate.
- *Confidence:* high on the temperatures from the sums, medium on the motor. How much heat the windings share at standstill is unknown.
- *Affects:* `topics/PACKAGE.md:23`, [SECOND-1](../heat/SECOND-1.md).

**8. A dead fan.** 40 °C air, our tapers unless stated:

| Joint | Bare, for ever | Need | Time until cut |
|---|---:|---:|---|
| n1 arm, expected | 1.7 A | 4.5 A | about 95 s ([drive](../heat/drive.md), card 3) |
| n1 arm, shortened tapers | 5.1 A (70 °C) | 4.5 / 6.0 A | never, but the board settles at 68 °C / about 230 s |
| x1 knee, 15:1 | 17 A turning, 14 to 18 A still | 16.1 / 20.3 A | borderline / about 150 s |

- *Check, x1 bad day:* the board heads from 59 to 113 °C and the cut comes at 97 °C. 120 s × ln(54 / 15.5) = 150 s.
- *Type:* estimate. *Confidence:* medium.
- *Affects:* `topics/ROBOTSTOP.md`, `topics/FAULTTREE.md`. **The leg also needs a fan alarm, not only the arm.**

**9. A bare c1 on the 37.8 V robot supply would be worse than on 24 V.**
- *Value:* 1.8 A for ever at 40 °C with our tapers, 3.3 A with shortened ones. Idle heat alone brings it to 54 °C.
- *Source:* `mpat.html:2566-2586`, between the 36 and 48 V columns at 30 kHz.
- *Type:* estimate. *Confidence:* medium.
- *Affects:* `topics/FINGERS.md`, `topics/PACKAGE.md`.

## Where our pages differ

| Page | It says | This page |
|---|---|---|
| `topics/PACKAGE.md:23` | Holding 1 kg passes the 13.8 A an n1 can hold | Still true, but the figure is 8 to 9.6 A for ever, or 7.4 A before a double burst (turning) |
| `topics/PACKAGE.md`, "Other arm joints" | n1 on all arm joints but the shoulder that holds 1 kg | Shoulder roll with a straight arm fails even empty. The elbow cannot be trusted to hold 1 kg still |
| `topics/ROBOTPACK.md:181` | The smallest cure is heavy parts at the two shoulder pitch joints | Enough for work in front. Not for sideways reach |
| `studies/robotpack/runs.py:180` | Limits of 28.6 / 25.6 and 13.8 A | These include a double burst and the maker's 120 and 100 A |
| [SECOND](../heat/SECOND.md), change 5 | A stopped **arm** fan is a timed fault | On a bad day the knee's fan is one too |

I changed none of these pages.

## What would change our mind

- A rerun of the heat study that puts the n1 above 12 A or below 8 A.
- An x1 that holds 36 A still for 10 minutes at 40 °C and 37.8 V without cutting. The drive would then pass both hard leg poses on expected loads, but still not at the harsh end of a bad day (39 and 43 A). The motor would still be too hot in the deep crouch.
- Air at the board above 40 °C. Each extra 5 °C costs the n1 about 2 A (9.6 to 7.2 A at 45 °C).
- A real arm much lighter than the example. An empty arm of 7 N·m at the shoulder would bring shoulder roll down to 9.4 A.
- A measured K/W more than 20% from the maker's.

## What is not covered

- Closed housings, dust, height above sea level, and fans facing a wall.
- Spread between boards. The maker gives no sample size.
- Where the sensor sits. Held still, it reads high or low depending on the motor angle.
- The first minute after power-up, when the junction guess starts hot. Shortened tapers make that start hotter still.
- The gate driver chip, which may be the hottest part.
- Lower battery voltage, which helps: less switching heat below 37.8 V.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**1. Rerun the heat study with both tapers**
- *Question:* do these hand figures hold in the maker's own estimator, bursts included?
- *Why:* every drive-heat margin in the package depends on it, and hand sums cannot settle the x1's junction.
- *Method:* set 60, 20 and 5 A in `LIMITS`, `studies/package/heat.py:18`. Run at 20 and 40 °C, fan and bare, with the maker's and the shortened taper widths. Add endless holds with no burst, and a cold power-up case. Hold the n1 and x1 still at 36 angles. Print the sensor and the junction guess separately. The study gives the n1 one sensor temperature for the whole board, so the n1 also needs the maker's network with a real sensor position.
- *Expected by hand:* the answer table. Held still at 40 °C with the fan: x1 near 31 A, n1 8 to 9.6 A. n1 double burst 7.4 A.
- *Would change our minds:* n1 above 12 A, or x1 below 23 A for ever.
- *Load:* light. *Priority:* **first**.

**2. Log all 24 joints, and add three poses**
- *Question:* what do hip yaw, ankle roll and shoulder roll really draw?
- *Why:* no stored run shows the first two, and none puts the arm out sideways.
- *Method:* add the missing joints to `heat_case` in `studies/robotpack/runs.py`. Add one-leg standing, a sideways arm with 0 and 1 kg, and a straight arm in front.
- *Expected by hand:* 35, 18, over 20, and 18 A on an x1 shoulder. Walking ankle roll under 5 A average.
- *Would change our minds:* one-leg hip roll under 25 A, or ankle roll above 5 A average.
- *Load:* heavy. *Priority:* high.

**3. One n1 and one x1, clamped, ten minutes**
- *Question:* are the maker's cooling figures right for boards we buy?
- *Why:* everything here rests on one maker's table.
- *Method:* locked motor, no load that can fall. Hold constant current for 10 minutes, fan on, then off. Log board temperature and the allowed current the drive reports. Repeat at three rotor angles 120 electrical degrees apart, so that each phase in turn carries the peak. The sensor sits beside one of them.
- *Expected by hand, 37.8 V, 20 °C:* n1 with fan at 9 A settles near 36 °C, half-way there in 30 s. Bare at 7 A, near 56 °C. x1 with fan at 25 A, near 45 °C.
- *Expected spread between the three angles, n1 at 9 A:* a few °C.
- *Would change our minds:* more than 20% off in temperature rise, or still climbing after 10 minutes.
- *Load:* hardware. *Priority:* high.

## Sources opened

- moteus source at `dfd74db6`: `fw/bldc_servo_structs.h:530-575, 665-690`; `fw/bldc_servo_control.h:226-272, 985-1060`; `fw/moteus_hw.cc:430-680`; `fw/fet_thermal_model.h:1-420, 440-700`; `docs/mpat.html` heat, cooling and default-temperature entries for c1, n1 and x1; `README.md:12-26`.
- Our heat pages: [SECOND](../heat/SECOND.md), [SECOND-1](../heat/SECOND-1.md), [drive](../heat/drive.md), [REVIEW](../heat/REVIEW.md) in part.
- Our pages: [THERMAL](../../topics/THERMAL.md), [PACKAGE](../../topics/PACKAGE.md), [ROBOTPACK](../../topics/ROBOTPACK.md), [LEGRATIO](../../topics/LEGRATIO.md) in part, [true-arm](true-arm.md) and [motor-choice](motor-choice.md) in part.
- Our data: `studies/package/heat.py`, `heat.json`, `passes.csv`, `settings.csv`, `spec.py`; `studies/robotpack/pack.py`, `runs.py`, `results/heat-0.json` to `heat-3.json`, `results/gear.json` (the 15:1 and bad-day runs); `studies/gearing/catalog.py`; `studies/legratio/parts.py`.
- No web page was opened for this one. The maker's blog posts behind the tables are listed in [drive](../heat/drive.md). The [review](drive-heat-again-REVIEW.md) searched for user measurements of an n1 or x1 held still for minutes and found none.

## Changed after review

| Point | Before | Now | Settled by |
|---|---|---|---|
| Deep crouch and one-leg stand, x1 | "Unproven" | No margin, and "no" on a bad day | Accepted. Both need 30 A or more on a bad day even with friction helping, and 39 and 43 A without |
| Half crouch, x1 | "Yes" | Yes, no margin at the harsh end of a bad day | The review's 22.8 N·m and 26 A are too low. The stored torque is 25.1 N·m, so 29 A by hand. Our stored bad-day run gives 22 A |
| How sure the bad-day currents are | Not shown | A range | New: `results/gear.json` holds bad-day runs at 15:1 that neither page had used |
| n1 and c1 figures | Not labelled | Labelled "motor turning"; n1 held still about 8 A | Accepted. The extra 0.5 W repeats from the firmware constants. The 4 °C does not have a check beyond plausibility |
| Elbow holding 1 kg, n1 | "No margin" | "No" | Accepted, and firmer than the review had it: 9.9 A by hand and 12.5 A on a bad day |
| x1 held still | 28 to 36 A | The same range, plan on 31 A | Accepted as a planning figure. Its second route assumes an averaged sensor, which our own THERMAL page calls an error, so it leans low |
| Shortened tapers | "About 40% of room" at the elbow | 8 to 27% with the board kept to 60 °C, none on a bad day | Accepted. The 60 °C default is in the maker's calculator |
| x1 with shortened tapers | Missing | 42 A with the fan at 40 °C | Worked again by hand |
| The maker's 26 and 62 A | Not mentioned | Explained | Repeated by hand from the maker's tables: 24.5 A for the n1 at 36 V |
| Experiment cards 1 and 3 | Angles left open | Angles, expected spread and separate readings named | Accepted |

**Still open:** the x1's junction during bursts, the n1 held still, and the 10-minute motor column. No simulation was rerun.
