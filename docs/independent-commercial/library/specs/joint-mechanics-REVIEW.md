# Review of the first joint's mechanics: do not build from it yet

**Verdict: the arithmetic mostly holds, but the page cannot be followed as written.** Its speed ladder stops itself before the top step. Its weight retainers are sized from an average force, not the peak. After a stop with a dead drive, no step brings the arm down. Six changes, all cheap on paper, repair this.

Attacker's review of [joint-mechanics.md](joint-mechanics.md), 2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. All joint torques are estimates.

**Words.** *Frozen stop*: the drive hangs, the motor lets go, and the brake grips about 28 ms later. *Movable stop*: the padded block under the arm. *Ladder*: the page's rising speeds for brake tests. *Peak*: the highest torque during the swing after a stop.

## Ranked findings

| # | Finding | Rows | Severity | Confidence |
|---:|---|---|---|---|
| 1 | Weight retainers can be overloaded in the page's own worst fall | 19, 30, sum 3 | unsafe | medium: pad curve unknown |
| 2 | Nothing limits speed, though safety rests on 2.5 rad/s | 9, states | unsafe | high |
| 3 | No way down after a stop with a dead drive | 29, states | stuck | high |
| 4 | The ladder forbids its own top step | 9, sum 2, card C | contradiction | high |
| 5 | The brake test needs a hanging arm, the movable stop prevents one | 24, 29 | contradiction | high |
| 6 | Most brake stops will look like a broken gear | 11, 28, sum 7 | stuck, hides real faults | medium |
| 7 | The stop energy assumes a supply that no row requires | 30, sum 3 | unsafe if ignored | high |
| 8 | Stops and plates want the same place on the arm | 16, 30 | cannot be built as written | high |
| 9 | The larger flange cannot do the bearing-drag check | 10, 15 | cannot be checked | medium |
| 10 | No sampling speed for the peak reading | 9, card C | cannot be checked | high |
| 11 | "One piece" stub cannot come from a half-inch bar | 6, 7, 8 | needless cost | high |
| 12 | The brake's axial fitting distance is missing | 21 | omission | high |

## The unsafe ones

**1. The retainers use the mean stop force.**
- The page takes 45 J over 20 mm: 45 ÷ 0.020 = 2.25 kN. That is an average.
- A pad that pushes back like a spring peaks at twice that, 4.5 kN.
- The plates then slow at 4,500 ÷ 5.7 kg = 790 m/s² and pull with 4.154 × 790 = **3.3 kN**. Each retainer is only asked to hold 2 kN.
- So the first retainer can fail, and then the second. A 4 kg weight comes loose in exactly the case the stops exist for.
- **Repair:** use a longer pad. The project's own [stand page](../support/stand.md) already lists one: ACE TR100-60, 115 J, 60 mm stroke, 5 m/s at most (ACE TR sheet, project copy `ace_ft_tr.pdf`, size table). The page says "none is chosen" and does not mention it.
- If 45 J uses 40 mm of that stroke, a spring-like peak is 2.25 kN, and the plates pull with about 1.6 kN. The stroke really used needs the maker's curve.
- **Then** state the retainer rating as at least 1.5 times the *peak* pull. The 1.5 is a design decision.

**2. The speed limit is advice, not a requirement.**
- The headline says to stay at or below 2.5 rad/s. No row says who enforces it, and no check exists.
- A drive can freeze at any moment, not only during a planned test. At 4.7 rad/s the page itself gives 116 to 165 N·m, against first yield at 147.
- [BENCHDAY](../../topics/BENCHDAY.md) step 8 closes the brake at **3 rad/s**, twice. By the page's sum 2: grip at 3.55 rad/s, so 17.3 + √(190 + 1,133 × 3.55²) = **138 N·m**. The working limit is 118. Only step 9 is listed as affected.
- **Repair:** a new row. The drive's speed limit is set to the released step and read back before each start. The stop board brakes at a slightly higher speed. Check: order a faster move with the arm removed. BENCHDAY step 8 drops to the released speed.

**7. The outer stops assume 24 V and 1 A.**
- 13 of the 33 J come from "a supply held to 1 A at 24 V for 0.53 s". No requirement row says so. At 5 A the same table gives 64 J ([bench safety](../bench/safety.md)).
- 0.53 s is a mean reaction time. That page gives 1.42 s for the mean plus two standard deviations: 34 J at 1 A. Then (20.1 + 34) × 1.35 = **73 J**, not 45.
- That page also expects the voltage to sag when lifting faster than about 1.4 rad/s on 1 A. A sagging supply can itself cause a fault stop.
- **Repair:** make supply voltage and current limit a numbered row. Size the outer pad for 73 J or more. The TR100-60 covers it on energy, but 73 J arrives at √(2 × 73 ÷ 0.83) × 0.38 = 5.04 m/s, just over its 5 m/s limit. So the 1 A limit and a fast stop button matter too.
- The panel also needs a row. The stand page proposes 6 mm polycarbonate in a clamped frame, while this page says no panel is chosen.

## Sequences that end stuck

**3. Dead drive, arm in the air.**
1. The drive freezes at 2 rad/s near level. The brake closes, as intended.
2. The arm stands some degrees above the movable stop. The drive does not come back.
3. "Work on it" demands an arm at rest on that stop. The brake is closed *because* it has no power, so "lower the arm onto it, unpowered" (row 29) is impossible.
4. Forcing it by hand means slipping the brake: 60 to 105 N·m at the joint. The weight gives 17 of that, so a person must add about 107 to 220 N at the hand, next to a raised, loaded arm.

- The brake manual (B.8981.EN, 28 pages) mentions no hand release in a text search. An [earlier review](../standards/SECOND-2.md) found the same and advised asking the maker.
- **Repair:** add a state "Lowering". Motor supply off, panel closed. A hold-to-run button outside the panel feeds only the brake coil. The arm drops at most 15° onto the pad: 17.28 × 0.262 = 4.5 J.
- **Cost:** a new way to open the brake by mistake. It needs its own supply path and an interlock with the motor supply.
- **Also missing:** the stand page's *service pin*, which locks arm to frame for hands-on work. Without it, moving the stop from the 5° to the 15° place has no safe method, because the arm rests on that stop.

**6. A good brake stop trips the 65 mrad angle rule.**
- The running rule subtracts twist only up to 35 N·m. Half play and sensor error take 23 mrad. So it trips above 35 + 0.042 × 1,120 = **82 N·m**.
- The ladder expects 88, 104 and 121 N·m from its second step on. All three trip.
- After a freeze the drive reports no torque, so perhaps nothing is subtracted. Then even the first step trips: 71 ÷ 1,120 = 63, plus 23 = 86 mrad.
- The brake is closed already, so this is not dangerous at that moment. But the log says "gear, stub or magnet broken" after every healthy stop. A real break then looks the same.
- If a proposed rule is adopted (no clean record after an angle fault, one vote in [angle](../angle/SECOND.md)), each stop also blocks the next start.
- **Repair:** once the brake is ordered closed, judge the angle only after the arm is still. At rest a healthy joint shows 17.28 ÷ 1,120 = 15, plus 23 = 38 mrad.

## Requirements that contradict each other

**4. The ladder.** The page says: go on only if the next step, scaled by speed, stays under 118 N·m.

| From → to, rad/s | Expected peak now | Scaled | Allowed? |
|---|---:|---:|---|
| 1.0 → 1.5 | 71 | 107 | yes |
| 1.5 → 2.0 | 88 | 117 | by 1 N·m |
| 2.0 → 2.5 | 104 | **130** | **no** |

- The expected 121 N·m at 2.5 is over 118 anyway. So by its own numbers the released top speed is **2.0 rad/s**.
- **Repair:** write 2.0 in the headline. Allow 2.5 only if measured peaks come out about 10 % below the sum: 118 ÷ 1.25 = 94 N·m or less at 2.0.
- The input key is judged only at 105 N·m. At 118 the same sum gives 270 × 118 ÷ 105 = 303 MPa, with no limit stated. The page itself says the key now sees more shock.

**5. The brake test.** Row 24 wants the arm hanging. Row 29 puts a stop 5° or 15° below the work, so an arm working near level cannot hang.
- **Repair:** allow the test in place, pushing *down*. Weight already gives 17.28 ÷ 15 = 1.15 N·m at the brake without friction, so a downward push of 0.35 reaches 1.5. The 2.8 test needs 1.65.
- Friction can hide up to about 0.2 N·m of the weight, so use a slightly larger push. A dead brake then costs 5° onto the pad.
- **Make the 2.8 test a condition for the ladder.** A brake that only passes 1.5 gives 22.5 N·m at the joint. From 2.5 rad/s the arm then needs about 30° and hits the 15° stop. Sum: slowing (22.5 + 0.6 − 15.2) ÷ 0.746 = 10.6 rad/s², so 3.05² ÷ 21.2 + 0.078 = 0.52 rad.

**8. The arm's geometry.** The lever is 0.40 m long and the plates are centred at 0.40 m, so the plates sit on its very tip.
- [True arm](../followup/true-arm.md) gives the plates a 70 mm radius. They cover 0.33 to 0.47 m. The stops must touch at 0.35 to 0.40 m, the same place.
- **Repair:** a longer lever with the stop contact inside the plates, for example at 0.28 m. The bearing kick rises to 1 − 1.762 × 0.28 ÷ 0.702 = 30 % of the stop force. Recalculate mass, inertia and bearings, then predict.

**Smaller clashes with neighbouring pages**
- Planned slowing: "at most 70 rad/s²" here, 60 in [virtual joint two](virtual-joint-two.md) row 13. That page says 60 already has no margin in the worst corner. Use 60 or less.
- Coil push: 140 ms here, 200 ms in the [start sequence](start-sequence.md) row 14, because 140 leaves a worn brake no margin. Use one value.

## Requirements nobody can check

- **9. Bearing drag.** 90 g at 200 mm is 0.18 N·m. The project's source table lists repeatability as 0.1 % of full scale (`studies/torquecell/sources.csv` line 24). On the 200 N·m size that is 0.2 N·m. The test came from a page about smaller sensors. **Repair:** measure drag with the stub pulled out, by a thread and a small weight. No flange is needed.
- **10. Peak torque.** The ring lasts 0.157 s. [TORQUECELL](../../topics/TORQUECELL.md) line 119 says the common HX711 board takes 50 ms to settle, about a third of a ring. It would read low, which is the dangerous direction. **Repair:** at least 500 readings a second, and an amplifier delay under 2 ms. Both are design decisions. No amplifier is named or priced.
- **Gear order.** The check "ratio 14.4 to 15.6" cannot find swapped stages, because both orders give 15. Only the look inside can.
- **Key inspection after each step.** The key sits inside the coupling. Taking it apart disturbs zero, play and grease shield, up to four times. **Repair:** watch for growing play with card A, and open it once at the end.
- **Card D, "no lasting twist".** No resolution is given. On a 12.7 mm bar, 1 mrad moves a scribed line by 6 µm, which nobody sees. **Repair:** a 0.5 m pointer and a limit of 2 mrad, 1 mm at its tip. Card D also cannot prove 690 MPa: at 128 N·m any steel above about 600 MPa stays straight. The certificate does that job.

## Needless cost

- **11. Stub and flange in one piece.** Rows 6 and 7 describe a half-inch hexagon bar, with its undersize tolerance. A flange face needs a much wider blank, turned and milled down. The bar's tolerance and price then no longer apply, and a twisted stub costs the whole part.
- It rests on one vote, and the saving is one fit of unknown play. **Repair:** first build with plain bar and a clamped hub, and measure that fit in card A. Order the one-piece part only if it shows more than about 5 mrad. That limit is a design decision.

## Left out of the brake row

- **12.** The manual fixes the axial fitting distance *l2* at **15.65 ± 0.2 mm** for size 80 (B.8981.EN p. 17). It tells the builder to check it first (p. 24).
- If it is wrong, the brake may drag or not open fully. The 0.4 mm feeler check finds that only after the shaft is made.
- The same manual asks for an undercut where the rotor seats, and thread positions within 0.2 mm (p. 23). Both belong in row 21.
- The brake comes with screws from the front or the back (p. 24). The page does not say which.

## Attacks that failed

- **Brake numbers.** I reopened the manual. 33 mm +0.1, f9, six M3 on 40 mm at 1.1 N·m, 0.2 and 0.08 mm, 300 N/mm², 1.5 mm, 0.4 mm, 70 and 140 ms all match pp. 15 to 18 and 23.
- **Stub.** 147 N·m follows from its inputs. 387 mm³ and 1,565 mm⁴ are right for a 12.7 mm hexagon.
- **Peaks.** 71, 88, 104 and 121 N·m repeat by hand. The 116, 150 and 165 are in true arm, finding 7.
- **Arm.** 4.65 kg, 0.38 m, 0.70 kg·m² and 25.3 s for 20 swings agree with each other.
- **Brake heat.** Even from 4.7 rad/s a stop costs the brake under 20 J by hand. The maker allows 200 J per stop (p. 16).

## Six changes before anyone draws it

1. A speed-limit row, enforced in drive and board, starting at 1.0 and ending at 2.0 rad/s.
2. Retainers from peak force, with a pad of long stroke.
3. A "Lowering" state with a guarded brake button, and a service pin.
4. Brake test in place, pushing down. The 2.8 N·m test must pass before the ladder.
5. Angle rule judged only at rest once the brake is ordered closed.
6. Supply limit, panel, amplifier speed and *l2* as numbered rows.

## Experiment cards

| | A. Angle rule during a good stop | B. Pad force |
|---|---|---|
| Question | Does a healthy brake stop trip 65 mrad? | What is the peak force at 45 and 73 J? |
| Why | It would hide real breaks | It sizes the weight's retainers |
| Method | Virtual joint with this arm, frozen at 1, 1.5, 2 and 2.5 rad/s. Log motor and joint angle | Ask the pad maker for the curve. Later a drop test, nobody in reach |
| By hand | Trips from 1.5 rad/s, perhaps from 1.0 | Up to 4.5 kN with 20 mm of travel at 45 J |
| Would change our minds | Difference under 65 mrad at 2 rad/s | Peak under 1.3 times the mean |
| Load, priority | heavy, 1 | light, then hardware, 1 |

## Limits of this review

- The pad's force curve and the flange's real repeatability were not measured or found.
- Only this repository's pages and datasheets were read. No web search was made.
- I did not check prices, the gear forum reports or the motor drawing.
