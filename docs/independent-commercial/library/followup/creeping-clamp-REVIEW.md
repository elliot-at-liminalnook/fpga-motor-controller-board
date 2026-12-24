# Review of "The creeping clamp": the sizing advice stands, the stop-board rule needs four repairs

Written 2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. "The page" is [creeping-clamp.md](creeping-clamp.md). Joint loads are estimates.

## Verdict

**Build advice: upheld.** A screwed flange sized for 215 N·m, a pin, and a sensor magnet on the arm itself are sound. Every catalogue number we reopened is right.

**The rule for the stop board: not ready.** Four things must change before anyone simulates it:

1. **Step 3 cannot be done as written after a reset.** It asks whether the motor stands still. The watcher learns the motor angle only from the drive's replies, and a drive held in reset sends none.
2. **"80 % of the slip torque" must never be coded as a plain cap.** By hand, a clamp good for 18.2 N·m would then let the arm run to about 3.3 rad/s.
3. **The start check misses large slips.** After a reset the drive picks the nearest whole motor turn. A slide near 419 mrad at the joint, one motor turn, looks like no slide.
4. **"Four of five slipped motor sensors are exposed" is too hopeful for the test the page chooses.** With the band now in `boards.py` it is nearer two of three. A slow slide is a different case, and better.

**One warning limit is also too loose to protect the screws.** 10 mrad on a 45 mm circle is 0.23 mm of sliding. The page's own source lost preload at 0.04 to 0.05 mm in steel.

Words: *preload* is the pull in a tightened screw. *Slip limit* is the torque at which a clamp starts to slide. *Electrical angle* is the motor angle times its 20 pole pairs.

## Findings, one by one

| Finding on the page | Verdict | Our evidence |
|---|---|---|
| 1. Screw ring, 215 N·m | **Upheld** | Tables 34.1 and 34.2 read again. See A |
| 2. Adhesive, no spring washers | **Upheld** | Same manual, printed p. 32, not 33 |
| 3. Robot maker's two joint types | **Upheld** | 4.0 ± 0.5 N·m and the even gap are there. The manual counts four steps, not three |
| 4. Elbow that could loosen | **Upheld** | Notice read again. It also asks owners to retighten joints yearly |
| 5. Locking ring values | **Upheld** | All eight torques and the hub sizes repeat. The hub sizes hold for a single ring only |
| 6. ±5 %, wrong grease, key slot −10 % | **Upheld** | Catalogue pp. 74 to 78 |
| 7. PLFE090 | **Upheld** | 7 × M6 on 50 mm, 6 mm hole, 176 and 220 N·m at 15:1, 192 and 240 at 12:1 |
| 8. Force sensor has a square end | **Upheld, and can say more** | See C |
| 9. Screws loosen when parts slide | **Upheld, but two materials are mixed** | See D |
| 10. Outside reference switch | **Upheld** | Section 5.1 read again |
| 11. Slip joint on purpose | **Not checked** | – |
| 12. No published case | **Weakened** | See E |

## The sums

| Sum | Verdict |
|---|---|
| 1. 1,593 N per M6, 279 N·m for seven | **Repeats.** The 150 N·m for weaker screws is fair, see A |
| 2. 143 N·m through four M6 | **Repeats.** Four holes is still a guess |
| 3. 16 mrad per 0.1 mm of gap | **Repeats:** 0.1 ÷ 6.25 |
| 4. Pin 233 MPa, key 300 MPa | **Repeats.** The verdict on the key is too strong, see B |
| 5. Motor screw ring | **Repeats:** 4.4 N·m a screw, factor 1.6 with four |
| 6. Slowing limit of a weak clamp | **Repeats:** 5.1 and 1.3 rad/s² |
| 7. Start push of 50 to 75 N·m | **Repeats** |
| 8. One slipped sensor in five passes | **Too hopeful,** see repair 4 |

**The 165 N·m load** repeats too: 102 + √(18² + 59²) = 164. It rests on a guessed gear stiffness. The [guess register](../guesses/mechanics.md) reaches 180 by a rougher way. Against 180, the 215 N·m flange keeps a factor of 1.19 and the seven-screw flange 1.55. **So the seven-screw pattern is the better default.**

## The four repairs to the rule

**1. Step 3: use the force sensor and its sign, not the motor angle.**
- `watcher.c` lines 45 to 47 take the motor angle only from a new reply. In reset there is none.
- The page's other test, "the force sensor shows a push", is unclear. A clamp that slides while the brake holds still passes its slip torque, so the sensor reads up to 18 N·m without any push.
- **Proposal:** cut the branch if the sensed torque drives the arm in the direction it moves. Do not cut if the torque resists the motion or is near zero.
- Type: code reading. Confidence: high for the missing reply, medium for the proposal. It fails if the force sensor fails.

**2. Step 2: say which limit wins.**
- The page says "80 %, but never below the weight". Read that way, it works: lowering at steady speed needs only the weight.
- If somebody codes the 80 % as a cap, 0.8 × 18.2 = 14.6 N·m against 17.28 at level. The arm speeds up until cos(angle) = 0.845, at 32° or 0.564 rad below level.
- Speed there: v² = 2 × (17.28 × 0.535 − 14.6 × 0.564) ÷ 0.18 = 11.2, so **3.3 rad/s**, or 1.3 m/s at the hand. The arm stops only near 56° below level.
- **Proposal:** "carry the weight in full, and add at most half of what is left for slowing." For 18.2 N·m that is 0.46 N·m, or 2.6 rad/s² for the model.
- Type: estimate, no friction. Confidence: high for the sum, medium for the proposal.

**3. Step 5: a whole motor turn hides.**
- moteus "set output nearest" chooses a whole number of motor turns (`registers.md`, 0x130). One motor turn is 6.283 ÷ 15 = **419 mrad** at the joint.
- So a slide of 0.39 rad, which the page itself computes for the bench arm, shows up as only −29 mrad. A slide of 0.42 shows as almost nothing.
- "Nearest" is still better than "exact", which hides every slide.
- **Proposal:** the stop board stores the offset during and just after each stop, before the drive is reset. The outside switch of finding 10 also cures it, because it does not depend on counting turns.
- Type: code documentation plus a sum. Confidence: high.

**4. Step 1: the test band is wider than sum 8 assumes.**
- Sum 8 allows a 20 % error. `boards.py` line 154 allows 1.5 N·m plus 30 % of the motor's torque, and 9 N·m more when the joint moves.
- At rest, with 17.28 N·m to carry: the reported torque may reach 18.78 ÷ 0.7 = 26.8. Then cos = 17.28 ÷ 26.8 = 0.644, which is ±50°. That is **28 %** of all angles.
- Moving: 27.78 ÷ 0.7 = 39.7, cos = 0.435, ±64°, or **36 %**.
- This counts a sensor that jumps to a random angle. **A slow slide is caught much earlier by other means.** At 60 A the motor can no longer carry the load beyond cos = 17.28 ÷ 75 = 0.23, or 77° electrical. That is only 4.5 mrad at the joint. The arm then falls and "the motor follows its order" fails, long before 65 mrad.
- So the condition "follows its order" does most of the work. The force test is the weaker guard. **Card E should test jumps and slow slides separately.**
- Type: code reading and estimate, gear friction left out. Confidence: medium.

## Notes on the findings

**A. The screw table.**
- The large circle, 105 mm, stands under the heading "output flange" and the small one, 45 mm, under "housing". The page's swapped reading is sensible: the output flange is the smaller part.
- The same gear's highest allowed momentary torque is 217 N·m (manual p. 12, HPG-20 at 5:1 and up). Its screw ring carries 215. **So the maker works with a factor of about 1.0 on this table.** The page's 1.3 is stricter, not lax.
- A weaker M6 is listed at 10.1 N·m in table 33.1. That gives 10.1 ÷ 15.3 × 215 = 142 N·m, close to the page's 150.
- New measured value: M10 class 8.8 screws with the same adhesive needed 50 N·m for 22.75 kN ([University of Bologna, 2022](https://hdl.handle.net/11585/836195), section 3). The torque factor is 50 ÷ (0.010 × 22,750) = 0.22, not 0.20. Our M6 preload then falls from 12,750 to 11,590 N. Times 0.15 that is 1,740 N, still above 1,593. **The table survives.**

**B. The key.**
- "Not alone, it hammers loose" has no source on the page for this gear. The locking-ring maker says so, and it sells the alternative.
- Neugart sells the PLE080 with that key and gives one torque table for keyed and smooth shafts: 176 N·m maximum, 220 emergency at 15:1 (2026 catalogue, printed pp. 21 to 24). We saw no lower value for the key there.
- By the page's own sum, 176 N·m means 320 MPa on the key. So the maker seems to accept what the page rejects.
- **Better wording:** "allowed by the gear maker, but it can develop play. Prefer a ring." Confidence: medium.

**C. The force sensors.**
- The square-ended type lists its columns as A 12.5, H1 55, H2 30, H3 15, and four diameters: 59, 32, 45 and 6.5 mm. So 45 mm is probably the hole circle. The number of holes is not given.
- **The two-flange type looks stronger.** Its row for 30 to 300 N·m gives E 6.5, F 57 and N 6. If that means six 6.5 mm holes on 57 mm, the screws carry 6 × 1,593 × 0.0285 = **272 N·m**. The meaning of the letters is **unverified**.
- No extra charge is listed for the 300 N·m version ($193.92). Safe to 120 %, it would stand 360 N·m, but its error grows with its range.
- Source: [square end](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm), [two flanges](https://www.ato.com/reaction-torque-sensor-20-nm-to-10000-nm), through a page reader. Type: vendor claim.
- We looked for the standard's gap for 12.5 mm squares (ISO 1174). A search showed a plug of 12.59 to 12.70 mm in the withdrawn 1996 edition. We could not open the table or find the socket size. The play stays **unverified**.

**D. How little sliding is too much.**
- The page quotes 0.04 to 0.5 mm. The steel joints loosened at **0.04 to 0.05 mm**. The larger values, 0.38 to 0.5 mm, belong to plastic parts ([PMC11766740](https://pmc.ncbi.nlm.nih.gov/articles/PMC11766740/), table 2, through a page reader).
- On a 45 mm circle 0.05 mm is 0.05 ÷ 22.5 = **2.2 mrad**. The test repeated that motion many times. One slide in a hard stop is not the same.
- **Meaning:** the 10 mrad alarm finds a clamp that has already slid. It does not protect the preload. Any lasting, repeatable shift is a reason to check the screws.
- "Same pose" also matters more than the page says. The load alone twists the gear by 17.28 ÷ 1,614 = 10.7 mrad between level and hanging, as much as the alarm.

**E. A published case exists, as a user report.**
- In a [cobot forum thread](https://dof.robotiq.com/discussion/2309), one user found UR10 elbow screws so loose that the joint moved by hand. He warns that such a joint can slip in a collision. The thread began with a UR5 whose points had drifted a few millimetres after a protective stop. Its cause is not proven.
- This is probably the same weakness as finding 4, so it is not a second independent case.
- Nobody there reports a measured slip angle or torque. That part of finding 12 stands.
- We also found no open test of adhesive against plain screws under sideways motion. We made two searches. The Bologna authors say that few such studies exist.

## What should change on the page

| Place | Change |
|---|---|
| Answer 7, step 3 | Decide by the force sensor's sign, because a reset drive is silent |
| Step 2 | "Carry the weight in full" first. The 80 % must not act as a cap |
| Step 5 | Store the offset before the reset. Name the 419 mrad blind spot. Any lasting shift means "check the screws" |
| Sum 8, card E | 28 to 36 % for sudden jumps with today's band. Slow slides are exposed at about 4.5 mrad |
| Table, key row | Allowed by the gear maker; can develop play |
| Flange choice | Seven screws on 50 mm as the default, six on 45 mm as the minimum |
| Finding 8 | Add the 57 mm row and the 300 N·m version |
| Finding 9 | Split steel from plastic |
| Finding 12 | Add the forum report |

## Experiment card

| Question | Why | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Do the repaired steps 2 and 3 behave when the clamp has 18.2 to 22 N·m left? | This narrow range is where a wrong cap drops the arm | Add to the page's card A: three versions of step 2 (80 % cap, weight first, reset now), arm level and at rest. Log torque sign and speed | Cap: about 3.3 rad/s. Weight first: under 0.5 rad/s. Reset: the arm falls | The cap version stays under 1 rad/s | Heavy, with card A | 1 |

## What this review does not cover

- No simulation was run. The rule stays a proposal after these repairs.
- The patent (finding 11) and the refused sources were not opened.
- Aluminium threads, sideways load on the flange and landing loads were not sized, here or on the page.

## Sources opened

| Source | Used for |
|---|---|
| Harmonic Drive HPG manual 1019651, pp. 12, 32 to 34; Tsubaki catalogue pp. 15 to 18, 74 to 78 and the KE table; Neugart 2015 and PLE 05/2026; joint manual 738-379-00, chapters 6 and 7; Loctite 243 sheet; ABB white paper, section 5.1. All local copies | Findings 1 to 7, 9, 10 |
| UR10 notice, both ATO pages, PMC11766740, hobby log, cobot forum thread, through a page reader | Findings 4, 8, 9, 12 |
| Bologna paper on thread adhesives, text of the PDF | Note A |
| `watcher.c`, `boards.py` line 154, moteus `registers.md`, `PARTS.md`; [part 03 review](../failures/part-03-REVIEW.md), [true arm](true-arm.md) and its review, [steel shaft](steel-shaft-or-other-gear.md) lines on the peak, [RESETSTOP](../../topics/RESETSTOP.md) lines | Rule and loads |
