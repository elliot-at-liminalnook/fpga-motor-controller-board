# The brake has plenty of holding torque on paper, but our tests do not prove it, and one of them would reject good brakes

> **Corrected on 2026-12-23.** Where this page and the [report](REPORT.md) differ, use the report. It lists which ideas here have fallen, among them the 3.2 N·m limit for the one-time bench push.

Written 2026-12-23. Reading and hand arithmetic only. **Nothing was built, run or measured by us.** Project numbers are simulation or estimates.

## The answer

- **Holding is comfortable if the brake is dry and clean.** The mayr size 80 needs 1.15 N·m at the motor to hold our 17.3 N·m load. The maker states 4 N·m. The lining may lose about 70 % before the arm slips.
- **The 4 N·m is not a guarantee.** The maker calls it a lower limit that is "very likely to be reached". The same brake may also give 75 % more.
- **Oil or grease is the failure that beats any margin.** The mayr manual says the torque *is lost*, without giving a remaining share. A coil monitor cannot see it.
- **A brake used only for holding can get weaker.** Two other product families say so and ask for regular slipping under power to restore the lining. mayr says its linings may need running in after long storage or standstill.
- **A static test does not prove a stop.** A brake that only just passes a test at 1.3 times our load would let the hand travel about 0.43 m from top speed. A healthy one needs about 0.05 m (hand sums below).
- **We found no published measurement of torque spread, run-in or oil loss for a small spring-applied robot brake.** All the numbers for this brake are its maker's.

## Words

- **Static (breakaway) torque:** what it takes to start a closed brake turning.
- **Dynamic (sliding) torque:** what the brake gives while it slips. This is what stops a moving arm.
- **Run-in** (also bedding-in, conditioning): slipping the brake on purpose so that lining and steel fit each other.
- **Lining:** the friction material on the turning disc.
- **At the motor / at the joint:** the brake sits before a 15:1 gear, so 1 N·m at the motor is 15 N·m at the joint. Gear friction is ignored here.

## What it would change in our design

1. **Raise the start test from 1.0 to 1.3 times the load.** That is 22.5 N·m at the joint, 1.5 N·m at the motor. Hold it 1 to 5 s and raise it smoothly (F6, F7).
2. **Allow the motor to turn at least 5° plus brake play and shaft twist before calling the brake bad** (F6). Our handover allows only 3.4° of motor angle.
3. **Add a second, rarer test for stopping ability.** Push up to 3.2 N·m at the motor (48 N·m at the joint). This is the most that mayr's leaflet allows for a cool 4 N·m brake. Do it at commissioning and at service, not at every start.
4. **In a planned stop, let the drive stop the arm first and close the brake at standstill.** Keep "brake at once" for faults (F5, F8). This saves lining. It also takes away the slipping that keeps the lining fresh, so point 5 goes with it.
5. **Plan a conditioning routine, but do not invent one.** Ask mayr for speed, time and count. The published recipe is Kendrion's and is for a different brake.
6. **Keep the brake dry by construction.** Put a seal or a wall and a drip path between the greased gear and the brake, and a cover against dust. Treat a brake that has met grease as scrap until its maker says otherwise.
7. **Log the brake temperature and the last test result of each brake.** Lower the pass mark when hot.

None of this needs new power electronics. It is firmware, a seal, and a test plan. It does **not** argue for a custom drive.

## Hand sums

Load 17.3 N·m, ratio 15, so the load at the motor is 17.3 / 15 = **1.153 N·m**.

| Brake state | Torque at motor, N·m | At joint, N·m | Times the load |
|---|---:|---:|---:|
| Highest (+75 %) | 7.0 | 105 | 6.1 |
| Stated, 0 to 60 °C | 4.0 | 60 | 3.5 |
| 60 to 80 °C, −10 % | 3.6 | 54 | 3.1 |
| 80 to 100 °C, −20 % | 3.2 | 48 | 2.8 |
| 100 to 120 °C, −30 % | 2.8 | 42 | 2.4 |
| Just holds 1.3 times the load | 1.5 | 22.5 | 1.3 |
| Just holds the load | 1.15 | 17.3 | 1.0 |

The arm slips when the brake is down to 1.153 / 4 = **29 %** of its stated torque.

**mayr's test rule for our joint.** Test torque = 1.3 × 1.153 = 1.50 N·m. The brake's lowest torque must be at least 1.25 × 1.50 = 1.87 N·m. We have 2.8 N·m even at the worst temperature, so the size is right. The largest test the rule allows is 4 / 1.25 = 3.2 N·m, or 3.6 / 1.25 = 2.9 N·m between 60 and 80 °C.

**Stopping from 6 rad/s downwards.** Turning mass at the joint: 0.18 + 5.69e-4 × 15² = 0.308 kg·m². Energy: ½ × 0.308 × 6² = 5.5 J. Angle after full grip = 5.5 J / (brake − 17.3). The fall before the grip is left out, and so is gear friction.

| Brake at joint, N·m | Angle | Hand, 0.4 m out |
|---:|---:|---:|
| 60 | 0.13 rad | 52 mm |
| 48 | 0.18 rad | 72 mm |
| 42 | 0.22 rad | 90 mm |
| 30 | 0.44 rad | 174 mm |
| 22.5 | 1.07 rad | 426 mm |

From 60 to 42 N·m costs 38 mm here. Our simulation, which includes gear friction, says 29 mm ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md), line 297). The two agree in size and direction.

**Heat and wear per stop.** 5.5 J + 17.3 × 0.13 J = about 8 J, against 200 J allowed. Motor speed is 6 × 15 = 90 rad/s = 860 rpm, inside the range where mayr takes nothing off for speed.

## Findings

**F1. The stated torque is a likely lower limit, not a promise.**
- Value: 4 N·m for size 80, tolerance +75 %, so up to 7 N·m. No negative tolerance is given, but the note names mounting, temperature, ambient conditions, run-in, wear, switching work, sliding speed, aging and contamination as reasons for other values.
- Source: mayr B.8981.EN (23/11/2023), p. 15, notes 1 and 3. Project copy `docs/datasheets/revc/mayr-8981.pdf`. The same text is on the [Cobot pages of the product brochure](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop/p_898000_v06_en_05_10_2023.pdf).
- Type: maker's specification. Confidence: high for the wording. The real spread is unknown.
- Affects: `independent/commercial/joint/outside/brake.py`, `data.py`.

**F2. Heat takes off up to 30 %, and cold brings ice.**
- Value: −10 % above 60 °C, −20 % above 80 °C, −30 % above 100 °C, up to 120 °C. Around or below freezing, condensation can cut the torque or freeze the brake shut. Above 120 °C the brake may not open properly.
- Source: B.8981.EN p. 13, 15, 19. Type: maker's specification. Confidence: high.
- Note: the static-test leaflet (F6) gives only the first step and says to contact mayr above 80 °C.
- Affects: `PARTS.md`, [BENCHDAY](../../topics/BENCHDAY.md).

**F3. Oil, grease or water: treat the torque as gone.**
- Value: mayr gives no remaining share. It says the torque is lost on contact, and bans oily or heavily contaminated surroundings. Mechanical protection is only IP20, which keeps out fingers but no water. The disc and surfaces must be free of oil and grease at mounting.
- Source: B.8981.EN p. 13, 19, 23, 24. The German accident insurers also name wear and oil as causes of torque below the stated value: [DGUV FBHM-005, English](https://publikationen.dguv.de/widgets/pdf/download/article/4334), p. 1.
- Type: maker's specification, and an expert body's statement. Confidence: high that it matters, low on how much is left.
- Affects: gear and brake housing (not drawn yet), [HOLDARM](../../topics/HOLDARM.md).

**F4. Makers disagree on whether an oiled brake can be cleaned.**
- Kendrion permanent-magnet brakes: the original torque cannot be restored by cleaning. Source: [BA 86 611..H00](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating-Instructions-permanent-magnet-brake-pm-line-BA-86-611..H00-2022.07.pdf), PDF p. 10.
- Kendrion INTORQ spring brakes: remove oil with brake cleaner, or replace the brake. Source: [BFK458, BA 14.0168](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), PDF p. 67.
- Type: makers' specifications for other brakes. Confidence: medium for ours. The mayr passages we read describe no way to recover an oiled lining.
- Affects: a future service page.

**F5. This is a holding brake with a small number of emergency stops.**
- Value, size 80: at most 200 J per stop. At that energy 1000 stops from 0 to 2500 rpm, 700 from 2500 to 4000 rpm, 500 from 4000 to 5500 rpm. The maker rules out regular stopping as part of the work cycle.
- Source: B.8981.EN p. 16 and 19. Type: maker's specification. Confidence: high.
- Our stops use about 8 J, 4 % of the limit. The maker does not say how many small stops are allowed. Scaling by energy would give 200 000 J / 8 J = 25 000, but that is **our extrapolation**, not a rating.
- Affects: `brake.py` line 8, stop rule 3 in [STOPBOARD](../../topics/STOPBOARD.md).

**F6. mayr publishes a brake-test recipe, and it differs from ours in three places.**
- Value: test torque above load × *s*, with *s* from 1 to 1.3. Lowest brake torque at least 1.25 × test torque. Hold for example 1 to 5 s, with a smooth rise. The allowed angle must cover shaft twist, gear and brake play, **plus 5° of rotor turn for the friction to build up**. If the test fails: inspect, if necessary condition by dynamic braking, repeat.
- Source: [Remarks and recommendations for the static brake test, rotation brakes](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), 04/26/2022, p. 1 and 2.
- Type: maker's specification. Confidence: high.
- It also shows that the stated torque is measured with the brake *slipping slowly* at 20 °C. Breakaway from standstill is a different quantity.
- 5° at the motor is 0.33° at the joint, or 2.3 mm at the hand. That is harmless, but larger than our slip limit.
- Affects: STOPBOARD start test, HOLDARM handover, BENCHDAY step 4.

**F7. Accident insurers ask for 1.3 times the load, at least every 8 hours or shift.**
- Value: automatic test with 1.3 × load torque, after 8 hours or a shift at the latest, or just before access. For long or frequent stays under the load they propose two independent holding devices.
- Source: DGUV FBHM-005, p. 2, 6 and 9 (Table 2, items 2.2, 2.3 and 3.1). Type: expert body's recommendation for machines, not a law for our robot. Confidence: high.
- This **supports** our second brake after the gears where somebody stands underneath.
- Affects: STOPBOARD, HOLDARM.

**F8. A passed static test does not prove the emergency stop.**
- Claim: friction behaves differently at rest and while sliding, so the stopping distance can grow although the test passes. The insurers prefer a controlled stop by the drive, with the brake closed afterwards, to avoid needless wear.
- Source: DGUV FBHM-005, p. 2 to 3 (section 4) and p. 9 (item 1.6). Type: expert body's statement, no data shown. Confidence: high for the principle.
- Our hand sum: a brake weakened to 22.5 N·m passes at 1.3 times the load and then needs about 0.43 m to stop.
- Affects: STOPBOARD, HOLDARM.

**F9. Sliding torque falls with speed, but not at our normal speed.**
- mayr size 80: at least 100 % of the stated torque up to 2500 rpm, 85 % to 4000 rpm, 70 % to 5500 rpm (B.8981.EN p. 16).
- INTORQ BFK458, a different and usually larger brake: 87 to 73 % at 1500 rpm and 80 to 66 % at 3000 rpm, depending on size, with 100 % at 100 rpm (PDF p. 24, Table 4).
- Our joint: 860 rpm at 6 rad/s. At our 10 rad/s limit it is 1430 rpm. mayr takes nothing off at either.
- Type: makers' specifications. Confidence: high for the tables, medium that a worn or damp brake follows them.
- Affects: `brake.py`.

**F10. A brake that only holds can lose torque through idleness.**
- Kendrion permanent-magnet brakes: full torque only after run-in. Torque may drop after long storage, in damp or dirty air, or when the brake only holds. The maker asks for run-in again at regular intervals (BA 86 611..H00, PDF p. 9 to 11). The [High Torque line](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating_instructions-high_torque_line-BA_86_611..P00.pdf) says the same (PDF p. 11 and 12).
- INTORQ spring brakes: stated torque after a short run-in. A pure holding brake must have its lining reactivated regularly (BFK458, PDF p. 19 and 59).
- mayr: stated torque holds for new linings in a standard climate. Run-in may be needed, also after long storage or standstill. A brake that slips in the test needs its lining restored, and the reader is told to contact mayr (B.8981.EN p. 25).
- Published recipe, Kendrion size 06 (3.2 N·m), **not for our brake**: 250 rpm, 0.2 s on, 0.2 s off, about 5 minutes (PDF p. 38, Table 38/2).
- Type: makers' specifications. Confidence: high that it is real across makers, low on its size for ours.
- Affects: a maintenance rule that we do not have.

**F11. Damp can also make a brake grip too hard.**
- mayr: at high temperature with high humidity, the disc can seize to the steel after long downtime (p. 13). INTORQ: higher breakaway torque after long standstill in damp, changing temperatures (PDF p. 19 and 59).
- Consequence: at the first start after storage the brake may stay stuck although its coil is on. Our own study says that a brake that never opened is noticed only after about 0.6 s ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md), line 119).
- Type: makers' specifications. Confidence: high that it happens, no size given.

**F12. Coil monitoring cannot see lost friction.**
- mayr's own brake monitor checks only the switching. Its manual says no conclusion on braking torque is possible, with an oiled lining as the example.
- Source: mayr B.0286002.EN, p. 2 (copy in `docs/datasheets/library/`). Type: maker's specification. Confidence: high.
- So only a torque test finds a weak brake. In our simulation a brake left with 20 to 50 % of its torque was noticed in 3 of 16 planned stops (VIRTUALJOINT, line 131).

**F13. Measured, other brakes: damp moved sliding friction by about 0 to 15 %.**
- A crane drum-brake lining on steel gave friction coefficients from 0.28 to 0.40 over 72 combinations. At the lowest pressure the range fell from 0.32–0.40 at 60 % humidity to 0.28–0.34 at 90 %. At 1 MPa both ranges were 0.31–0.38.
- Source: [Tribological Aspects Concerning the Study of Overhead Crane Brakes](https://pmc.ncbi.nlm.nih.gov/articles/PMC9572129/), Tables 1 to 3. Type: measured. Confidence: low for our brake: other lining, sliding only, no condensation. We read it through an extraction tool, not line by line.
- A rail-brake study also found less sliding friction at 95 % than at 55 % humidity, shown only as curves: [PMC9961943](https://pmc.ncbi.nlm.nih.gov/articles/PMC9961943/). A thesis on car linings concludes the opposite, that friction rises with humidity: [abstract](https://opensiuc.lib.siu.edu/theses/2081). **The direction depends on the material.**

**F14. Measured, space robot arm: friction fell to about 20 % of its run-in value.**
- Asbestos/phenolic pads of the Shuttle arm brake, long slipping in high vacuum. The loss began when the pads dried out. Dust trapped between the flat faces then kept friction low, and recovery was partial.
- Source: H. M. Hawthorne, [Tribomaterial factors in space mechanism brake performance](https://ntrs.nasa.gov/api/citations/19900012780/downloads/19900012780.pdf), 1990, p. 232 and Figure 2. Type: measured.
- Confidence: high for that case, low for ours. We have air, other linings and little slipping. The lesson is only that large losses in real robot brakes have been measured. 20 % would be below the 29 % that our load needs.

**F15. Torque can depend on where the shaft stands.**
- A patent on robot brakes describes torque that meets the limit in some angle ranges and misses it in others, because of shafts slightly off centre. It gives no torque values.
- Source: [US 10,286,552 B2](https://patents.google.com/patent/US10286552B2/en). Type: vendor claim. Confidence: medium.
- mayr allows 0.08 mm of axial run-out at the mounting face and warns that more can lower torque (B.8981.EN p. 23).
- Consequence: one test at one motor angle is one sample. Test at several.

**F16. A robot maker's manual tells the technician to look for oil when an arm sags.**
- ABB CRB 1100 product manual, section 7.4, "Manipulator collapses on power down": the steps include looking for oil leaks at the motor. Source: [page 687](https://www.manualslib.com/manual/3127656/Abb-Crb-1100.html?page=687).
- Type: maker's service instruction. Confidence: medium. It shows a known path, not a rate.

**F17. A close relative of our brake has more reserve.**
- mayr "Lean" size 80: 5.5 N·m, 650 J per stop, 2000 stops, 0.57 kg. Our "Cobot" size 80: 4 N·m, 200 J, 1000 stops, 0.52 kg. Holding power is 6.7 W for both.
- Source: product brochure (link in F1), PDF p. 6 and 10. Type: maker's specification. Confidence: high.
- Against it: +75 % would be 9.6 N·m, or 144 N·m at the joint. That is a harder shock for the gear. **Not recommended on this evidence**, only worth knowing.

## Contradictions with our pages

| File, line | What it says | What the source says |
|---|---|---|
| [STOPBOARD](../../topics/STOPBOARD.md) 255 | Start test at "at least" 17.3 N·m, the load itself | 1.3 times the load, so 22.5 N·m (F6, F7) |
| `studies/holdarm/hold.py` 25 and 71, described in [HOLDARM](../../topics/HOLDARM.md) 32–36 | The brake "slips" once the motor has turned 0.004 rad at the joint, which is 0.06 rad or 3.4° at the motor | A good brake may need 5° of rotor turn, plus play and twist (F6). Our rule could call a healthy brake bad. It errs on the safe side: the drive keeps the arm and calls for help |
| HOLDARM 35 | "The arm stays: the drive lets go" | This shows 1.0 times the load at one angle, helped by gear friction. It is not a brake test in the insurers' sense (F7) |
| HOLDARM 32, STOPBOARD 176, [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) 23 | A planned stop closes the brake first, while the drive slows the arm | Not for cyclic stopping (F5). Controlled stop first is preferred (F8) |
| [BENCHDAY](../../topics/BENCHDAY.md) 31 and 71 | Push to about 4 N·m, pass at 3.6 N·m or more | The leaflet limits the test to 1/1.25 of the lowest torque: 3.2 N·m cool, 2.9 N·m at 60 to 80 °C. A healthy brake might slip and be failed |
| `joint/outside/brake.py` 8 | Lists "torque rising with speed" as left out | mayr's guaranteed sliding torque *falls* above 2500 rpm (F9). No effect at our speeds |
| `joint/outside/brake.py` 3 | "at least 4 N.m" | "Very likely", not guaranteed (F1). `data.py` line 16 says it correctly |
| `joint/outside/brake.py` 8 | One stop is about 5 J | About 8 J by hand from top speed without gear friction. Same conclusion |
| STOPBOARD 355 | Start and test the robot at least once per working day | At the latest after 8 hours or a shift (F7). The same only if the robot runs one shift |

**mayr also contradicts itself.** The manual says to test up to the bottom of the torque tolerance (B.8981.EN p. 25), which would be 4 N·m. The leaflet it points to keeps the test 1.25 times below the lowest torque. Until mayr answers, follow the leaflet for repeated tests.

**What survives the check.** The brake size is right for holding. The advice to buy drives is untouched. The second brake after the gears gains support from F7.

## What remains unknown

- **Real spread between units of this brake.** We found no published distribution. We ran about fifteen web searches in English and German on spread, run-in, humidity, oil and robot brake tests, then the shared search budget ran out. A longer search may still find one.
- **How much torque is left with a trace of gear grease.** No maker or paper we opened gives a number.
- **How fast an idle mayr lining loses torque,** and mayr's conditioning recipe.
- **How many 8 J stops the brake survives.**
- **Brake temperature beside a hot motor.** Not measured, not modelled.
- **Whether the gear kit leaks grease towards the motor side** in our mounting.
- **Breakaway against sliding torque for this lining.** mayr defines both and publishes only one.

## Experiment cards

All hardware cards need an unloaded shaft or a supported arm, and nobody near the joint. None may start without the owner's decision.

**E1. Spread and run-in of new brakes**
- Question: what do three to five new size 80 brakes hold, at 8 motor angles, before and after conditioning?
- Why: the 4 N·m is only "very likely", and torque may vary round the turn.
- Method: brake and motor on a bench, no arm. Slow rise to 3.2 N·m, hold 2 s, record angle. Then a slow slip at about 3 rpm to read the sliding torque. Repeat after mayr's conditioning recipe.
- Expected by hand: no slip at 3.2 N·m, rotor turn up to 5° plus play, sliding torque 4 to 7 N·m.
- Would change our minds: any unit under 3.2 N·m cool, or more than 20 % change round the turn.
- Load: hardware. Priority: **high**.

**E2. Does the handover limit reject good brakes?**
- Question: with 5° of rotor turn before full friction, how often does the handover say "brake slips"?
- Why: false calls for help on every planned stop would get the check switched off.
- Method: in the joint simulation let friction rise linearly over 0.087 rad of rotor turn. Compare limits of 0.004 and 0.010 rad at the joint.
- Expected by hand: the load needs 1.15 of 4 N·m, so 1.15 / 4 × 5° = 1.4° of motor turn if the rise is linear. That is under 3.4°, so most healthy cool brakes pass. At 2.8 N·m it is 2.1°. Play and twist could use up the rest.
- Would change our minds: no false calls even with the widest play. Then keep the limit.
- Load: light. Priority: **high**.

**E3. Weak brake at the start test**
- Question: which test level finds a brake that can hold but not stop?
- Method: simulate brakes at 30, 40, 55, 80 and 100 % of 4 N·m. Test at 1.0 and 1.3 times the load and at 3.2 N·m. Then stop from 6 rad/s.
- Expected by hand: 40 % (24 N·m at the joint) passes at 1.3 times and then travels 5.5 / 6.7 = 0.82 rad, or 0.33 m. The 3.2 N·m test catches everything below 80 %.
- Would change our minds: the 1.3 test alone keeps every stop under 100 mm.
- Load: light. Priority: **high**.

**E4. Grease on the lining**
- Question: how much torque is left after a small, weighed amount of the gear's own grease, and does cleaning restore it?
- Method: one sacrificial brake, no arm. Measure sliding torque before, after, and after cleaning.
- Expected by hand: none possible. No source gives a number.
- Would change our minds: more than 50 % left. A seal would then be good practice rather than a must.
- Load: hardware, destroys one brake. Priority: medium.

**E5. Idle brake over months**
- Question: does breakaway torque drift when the brake only holds?
- Method: weekly test at 1.5 N·m and monthly at 3.2 N·m. Log angle, temperature and humidity.
- Expected by hand: passes throughout. Any trend shows first as a growing turn angle.
- Would change our minds: a slip at 3.2 N·m within six months. Conditioning then becomes a scheduled job.
- Load: hardware. Priority: medium.

**E6. Questions for mayr** (the owner decides whether to send them)
- Which conditioning recipe fits type 8981 size 80? How many stops at 8 J? Is 3.2 or 4 N·m the right test torque? What is the lowest torque after a year of holding only?
- Load: none. Priority: **high**, because it is cheap and answers the most.

## Sources opened

**Read directly as PDF text** (relevant sections, not every page)
- mayr B.8981.EN, 23/11/2023, 28 pages: p. 5, 13–16, 19, 23–28.
- mayr static brake test leaflet, 04/26/2022: both pages.
- mayr servostop brochure: p. 2, Cobot, Lean and Classic data, friction-work tables on p. 10.
- mayr B.8980.EN (Classic): run-in, test and climate passages. Same wording as B.8981 on these points.
- mayr B.0286002.EN brake monitor: p. 2.
- Kendrion BA 86 611..H00 and BA 86 611..P00: conditions, set-up, break-in, technical data.
- Kendrion INTORQ BA 14.0168 (06/2021): planning notes, speed table, commissioning, maintenance.
- DGUV FBHM-005, English translation dated 17.08.2021: sections 1 to 7, Tables 1 and 2.
- Hawthorne 1990, NASA symposium paper: whole text. Figures only as scanned text.

**Read through a web extraction tool, so less certain**
- Crane brake paper PMC9572129, rail brake paper PMC9961943, thesis abstract (SIU 2081).
- Patents US 10,286,552; 8,069,714; 8,686,670; 9,897,156; 12,318,944. Only the first gave anything used here. None contains measured torque loss.
- [ABB joint 5 study](https://www.mdpi.com/2076-3417/10/21/7883): a robot wrist with a damaged permanent-magnet brake needed about twice the drive torque, because the brake dragged. A different fault from lost holding torque, so not used above.
- ABB CRB 1100 manual, p. 687. One [ABB forum thread](https://tech-community.robotics.abb.com/t/irb-2400-brake-issue/4065) in which a user suspects oil on brakes. No cause was confirmed, so not used.
- A third-party article on KUKA brake tests. It contradicts itself and cites no KUKA document, so not used.

**Could not be opened**
- NORD's copies of mayr and INTORQ manuals: the site refused us, twice.
- Two articles on robot brakes at computer-automation.de: refused or blocked by a rate limit.
- Festo's application note and Kollmorgen's paper on vertical axes: the links returned web pages, not the PDFs.
- Trenouth and MacKenzie 1986, on the first Shuttle arm brake fault: known only through Hawthorne's reference list.
- Official KUKA, ABB or FANUC brake-test limits: not found.
