# Second review 2 of 3: physics and engineering

2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. I did not read the other second reviews. All joint numbers are the project's estimates or makers' values.

**The answer**

- **The start test at 1.3 times the load is right as a minimum, but it is incomplete.** With a level arm, a push in the wrong direction can pass a brake with 9 % of its torque left.
- **A passed 1.3 test still allows a stop of half a metre or more.** Add a rarer, harder push.
- **24 to 32 ms rests on the maker's 90 ms, not on our guess of the inductance.** A simple coil cannot add more than about 8 ms. 45 ms needs the maker's text to be right and his table wrong.
- **"Drive stops first" is right for ordinary stops, but for the maker's rule and the gear, not for wear.** It needs a time limit. A second brake after the gears must not wait.
- **Do not lower the one-time brake measurement from 4 to 3.2 N·m.**

## Verdicts

| Finding | Change | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | Start test 22.5 N·m at the joint, 1.5 N·m at the motor, 1 to 5 s | **Uphold with correction** | Sum right. State the *net* torque on the brake, the arm position and the direction. Ask for 20 A, not 18 |
| 1 | Repeat after 8 hours or a shift | **Uphold** | Guidance, not physics. It costs about 4 s a joint |
| 2 | Measure the brake's turn before setting the slip limit | **Uphold with correction** | Keep 3.4° until then. A healthy brake needs about 1.4 to 2.1°, and a false alarm leaves the drive holding |
| 3 | Also simulate 45 ms | **Uphold with correction** | A fair stress case. The table bounds us at about 34 ms, the maker's text at about 49 ms |
| 4 | Drops of 16 mm at 32 ms and 32 mm at 45 ms, instead of NEEDS' 32 and 42 mm | **Uphold** | Redone. With gear friction 13 and 25 mm, the first swing on the gear adds up to about 6 mm |
| 5 | Seal between greased gear and brake | **Uphold with correction** | Real failure, right place. Try a shield without contact first, and keep the push test |
| 6 | In an ordered stop the drive stops the arm first | **Uphold with correction** | Wear is negligible. Shock on the gear about halves. Needs a deadline. Not for the second brake |
| 6 | A passed push does not prove a good stop | **Uphold, and stronger** | 0.43 m leaves out the fall before the grip. By hand 0.49 m with gear friction, 0.75 m without |
| 7 | Do not write "buy a 20 ms brake" | **Uphold** | Kendrion's time ends when the brake closes mechanically (manual pp. 45, 46) |
| 8 | Study a brake check before the reset | **Uphold as a study only** | It is the existing handover, used for more kinds of stop. Nothing to build yet |
| 9 | Friction brake stays on the motor side | **Uphold** | No change. 4 N·m there is 60 N·m at the joint |
| Table | BENCHDAY: push to 3.2 instead of 4 N·m | **Not upheld** | That step measures the brake once. At 3.2 it could not show whether the brake reaches its rating |
| Table | "20 ms needs up to 1,200 V" is wrong | **Uphold** | 200 V adds 1.9 ms by the middle case, 3.0 ms at most |
| Table | A counterweight does not save an arm with a broken coupling | **Uphold** | 20 % of the load is left and nothing stops it. It falls slower, but it falls |
| Table | HOLDARM's tables are empty | **Not upheld today** | They are filled in the page I read |

## Inputs

- Load 17.28 N·m at the joint, gear 15:1, so 17.28 / 15 = **1.152 N·m** at the motor.
- Turning mass 0.18 + 5.69 × 10⁻⁴ × 15² = **0.308 kg·m²**.
- Brake 4 N·m × 15 = **60 N·m** at the joint.
- Gear friction, our estimate: 0.609 + 0.1189 × 17.28 = **2.66 N·m** (`joint/outside/data.py`, `FRIC`).
- Fall: 17.28 / 0.308 = 56.1 rad/s². Braking: (60 − 17.28) / 0.308 = 138.7 rad/s².

## Finding 1: the push must be counted at the brake

The brake sits on the motor shaft. It feels the motor's push **plus or minus** what the arm's weight sends back through the gear.

| Arm | Motor push for 1.5 N·m on the brake | Current at 0.083 N·m/A |
|---|---:|---:|
| Hanging | 1.50 N·m | 18 A |
| Level, pushing down | 1.50 − 1.15 = 0.35 N·m | 4 A |
| Level, pushing up | 1.50 + 1.15 = 2.65 N·m | 32 A |

**The trap:** command 1.5 N·m *upwards* with a level arm and the brake feels only 0.35 N·m. A brake with 0.35 / 4 = 9 % of its torque passes. The same command downwards puts 2.65 N·m on it, which a brake above 100 °C (2.8 N·m) only just holds.

- **Correction:** test with the arm hanging. If a joint cannot hang, first measure the drive's holding torque with the brake open, then add the push. [detect](detect.md) says "hanging". The report dropped it.
- **Ask for 20 A.** With the lowest torque per ampere we accept, 1.5 / 0.0755 = 19.9 A. Then the test is never below 1.3 times. Heat is 1.5 × 20² × 0.027 Ω = 16 W, small for a motor listed at 40 A in still air.
- **"22.5 N·m at the joint" misleads.** With a hanging arm the gear and the coupling carry almost nothing. This test says nothing about them.
- **If the brake slips,** 22.5 N·m drives the arm: 22.5 / 0.308 = 73 rad/s². An angle limit must end the push. Nobody near the joint.

**Why 1.3 is a minimum.** From 6 rad/s with the motor off, the arm first speeds up for 28 ms: 6 + 56.1 × 0.028 = 7.57 rad/s, after 0.190 rad.

| Brake left | Stop after the grip | Whole way | Hand, 0.4 m out | With gear friction |
|---|---:|---:|---:|---:|
| 4 N·m | 7.57² / (2 × 138.7) = 0.207 rad | 0.40 rad | 159 mm | 148 mm |
| 1.5 N·m | 7.57² / (2 × 16.9) = 1.69 rad | 1.88 rad | 0.75 m | 0.49 m |

The load is taken as constant, which is pessimistic for such a long way.

- To stop within 0.25 rad (100 mm) *after* the grip from 6 rad/s, the brake needs 17.3 + 5.54 / 0.25 = 39.5 N·m, or 2.6 N·m at the motor. The report's 0.43 m uses the same sum.
- So a brake that lost a third of its rating already matters, and the 1.5 N·m push does not see it.
- **Correction:** add a push to 3.2 N·m on a cool brake (39 A, 60 W for a few seconds) at commissioning and at service. [torque](torque.md) has it, the report does not. 3.2 is the leaflet's own ceiling, 4 / 1.25.

**Every 8 hours.** Source text confirmed: DGUV FBHM-005 p. 9, items 2.2 and 2.3. The physics gives no interval, because nobody publishes how fast the friction is lost.

## Finding 2: 3.4° is probably wide enough

- Limit: 0.004 rad × 15 = 0.060 rad = 3.4° at the motor. Confirmed in `hold.py` line 25.
- If friction grows evenly over mayr's 5°: 1.152 / 4 × 5° = 1.4°. At 2.8 N·m, hot, 2.1°.
- Shaft twist is about 0.1° by hand (8 mm steel, 50 mm long, an assumed length). It does not matter.
- That leaves 1.3 to 2.0° for play between shaft and brake disc. On a 33 mm bore, 1.3° is 0.37 mm. A turned fit should be far tighter. The brake manual gives no value for play.
- By the same rule the limit trips below about 1.152 × 5 / 3.44 = 1.7 N·m. That is a **useful** alarm, not only a false one.
- A false alarm drops nothing. The code goes to `keep`: the drive holds and calls for help.
- **Correction:** do the bench measurement, but do not widen the limit before it. How the friction grows is a guess, so confidence is medium.

## Finding 3: what the coil can and cannot do

The maker's table gives 20 ms with a high voltage and 90 ms with a diode: 70 ms of difference. With a diode at most 8 + 0.8 = 8.8 V pulls the current down. Our clamp pulls with at least 68 V, and about 76 V at the start.

- **Upper bound, whatever the inductance:** 70 ms × 8.8 / 76 = **8.1 ms** added. The usual sum gives 4.3 to 6.5 ms.
- So the mean is at most 28.1 ms, and 1.2 × 28.1 = **34 ms** at the maker's typical +20 %.
- The report says 24 to 32 ms rests on the coil's inductance. **It rests on the 90 ms.** The inductance hardly matters.
- mayr's text (B.8981.EN p. 21) says a diode is 6 to 10 times slower. Ten times means 180 ms of difference, so at most 180 × 8.8 / 76 = 21 ms added. Then (20 + 21) × 1.2 = **49 ms**.
- So 45 ms is possible only if his text is right and his table wrong. It also stands for a stop while the brake is still opening, where [STOPBOARD](../../topics/STOPBOARD.md) already gives 33 to 64 ms.
- Left out: eddy currents (currents in the iron that keep the magnetism alive) and a larger gap from wear.

**Is it large enough to matter?** At rest, no: 16 mm more. While lowering at 4 rad/s, yes. Near 32 ms each extra millisecond costs about (5.8 + 2.3) rad/s × 0.4 m = 3.3 mm, and more later. From 32 to 45 ms that is about 45 mm. A frozen drive that costs 106 mm today (RECOMMENDATION line 113) would cost about 150 mm.

**Correction:** run 45 ms on the *lowering* jobs. The case from rest will show little.

## Finding 4: the drop from rest

½ × 56.1 × t² × (1 + 56.1 / 138.7) = 39.4 × t².

| Grip | No friction | With 2.66 N·m gear friction, 31.3 × t² |
|---:|---:|---:|
| 32 ms | 0.0403 rad, 16 mm | 13 mm |
| 45 ms | 0.0798 rad, 32 mm | 25 mm |

- The arm then swings on the gear (1614 N·m/rad) by up to 1.5 × √(0.18 / 1614) = 0.016 rad, about 6 mm.
- The torque is taken as zero until the grip time, which is slightly pessimistic.
- NEEDS' 32 mm at 28 ms comes back with 30 N·m and 0.2 kg·m²: 101.9 × 0.028² = 0.080 rad = 32 mm. So that page is right for its own brake and wrong for ours.

## Finding 5: grease

- 1.152 / 4 = 29 %. The arm slips once 71 % of the torque is gone. Heat alone (30 %) cannot do that. Grease can, by the maker's words (p. 13). No source says how much is left.
- The path is credible: a greased gear and an open brake (IP20) on the same shaft.
- A rubbing seal adds drag, wears, and is itself lubricated beside the brake. By hand, from an assumed 3 to 10 mN·m at the motor, it costs 0.05 to 0.15 N·m at the joint. That is small against 2.66 N·m.
- **Correction:** write the requirement, not the part: "no grease path from gear to brake". A disc that throws grease outwards, a drip gap and a shield may do it without contact. The push test must stay, because no seal can be trusted for ever.

## Finding 6: who stops the arm

**Wear is not the reason.** A full stop by the brake alone is 5.5 + 17.3 × 0.13 = 7.8 J, 4 % of 200 J. In an ordered stop the drive already slows the arm at 100 rad/s². When the brake grips after 28 ms, 6 − 2.8 = 3.2 rad/s is left, or about 1.6 J. That is under 1 % of the limit.

**Two better reasons:**

1. The maker allows this brake only for holding and a limited number of emergency stops (p. 19).
2. Shock on the gear. Drive alone: 0.18 × 100 + 17.3 = 35 N·m. Drive and a 60 N·m brake together: (48 + 60 − 17.3) / 0.308 = 295 rad/s², so 0.18 × 295 + 17.3 = 70 N·m. With the strongest brake (105 N·m) about 97 N·m. Rigid gear, by hand.

**Two corrections:**

- **Set a deadline on the stop board's own clock.** From 6 rad/s the drive needs 6 / 100 = 60 ms. Order the brake about one grip time earlier, near 30 ms, so that it grips as the arm comes to rest. If the arm does not slow down as ordered, brake at once, as today.
- **Do not delay the second brake after the gears.** [HOLDARM](../../topics/HOLDARM.md) tried a waiting second brake: a coupling that broke during the stop dropped 6 of 20 arms, against 0 of 20 when both closed at the order. That wait was longer than 30 ms, so the number does not carry over. The danger does.

## Finding 8: a check before the reset

- The idea is sound where the drive is healthy, for example when another joint fails or somebody presses stop.
- Our handover already does it for ordered stops. In simulation it cut falls with a dead brake from 18 to 5 of 20.
- The price is known too: a drive that is secretly broken stays on for up to about 0.3 s.
- So this is a rule about *which* stops may use the handover. It needs no new part. Keep it as a study.

## The rows I do not uphold

**BENCHDAY's 4 N·m.** The leaflet's factor of 1.25 keeps a *repeated* pass-or-fail test from slipping healthy brakes. Step 4 has another purpose: to find out how hard this brake holds. mayr's manual p. 25 allows a slow push up to the lower torque limit. The arm hangs, and 4 / 0.083 = 48 A is needed only for seconds. Keep 4 N·m there, once per brake. Use 3.2 for anything repeated, and do not call a first slip between 3.2 and 4 a bad brake before it was run in.

**HOLDARM's empty tables.** Lines 46 to 101 held full tables when I read them.

## What I could not check

- How friction grows with angle on this brake, how much grease leaves, and the real grip time. Only a bench can tell.
- The gear friction, stiffness and rotor inertia. They are project estimates, and I used them as given.
- mayr's test voltage. He states only "smaller than 1200 volts".

## Sources opened

mayr B.8981.EN (2023-11) pp. 13, 15, 16, 18, 25 and parts of 19 to 21. mayr static brake test leaflet (04/26/2022), both pages. mayr DC voltage modules, spark unit. DGUV FBHM-005 (English) p. 9. Kendrion BA 86 611..P00 pp. 45, 46. Project files: `joint/outside/data.py`, `brake.py`, `studies/holdarm/hold.py`, and the pages STOPBOARD, HOLDARM, BENCHDAY, NEEDS, VIRTUALJOINT and RECOMMENDATION. The other reports of this folder were used only to see what the main report left out.
