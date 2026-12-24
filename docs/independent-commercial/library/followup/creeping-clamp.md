# The creeping clamp: use a wide screwed flange with a pin, put the joint sensor on the arm, and do not reset a healthy drive

Written 2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Project loads are simulation or estimates.

## The answer

1. **Prevent it with a wide ring of screws, not a small clamp.** Plan seven M6 screws of class 12.9 on a 50 mm circle: 279 N·m by friction (our sum). Six on 45 mm is the minimum: 215 N·m in one gear maker's table. Our worst brake stop is about 128 N·m with the model's load and 165 with the real bench arm. A rougher estimate gives 180.
2. **Add one tight pin.** Friction should carry everything. If it fails, the pin limits the slide to the pin's clearance.
3. **If the gear has a round 20 mm shaft, use a 20 × 47 mm locking ring.** Its catalogue figure is 266 N·m. The slimmer 20 × 38 mm ring gives 206, only 1.25 times our worst stop.
4. **The REV kit cannot take a bought ring.** A round turned from its half-inch hexagon is 12 mm, and that ring carries 50 N·m. Make the hexagon stub and the flange as one piece.
5. **Our listed force sensor has a square plug on one end.** The seller calls it "flange to square drive". A square plug is a loose fit unless it is clamped, so it adds play after the gear. Our 100 N·m version also breaks at 150 N·m. Choose the seller's two-flange type, 200 or 300 N·m, or another one.
6. **Detect it with a sensor magnet on the arm itself,** past the last screw. Compare the offset in the same pose after every hard stop and at every start. This has one blind spot: a slide close to a whole motor turn (step 5).
7. **The stop board's rule:** when motor and arm disagree but the drive still proves healthy, hold, carry the weight in full, slow gently, lower the arm to a rest, then lock out. Reset at once if the drive cannot prove it is healthy. After a reset, use the force sensor, not the silent drive, to decide on the supply cut.

**Limits:** the rule is a proposal and was never simulated. The review found four faults in its first version, and we found two more while repairing it. No source we opened gives a slip or creep rate for a robot joint.

**Words.** *Clamp*: any joint that carries torque by friction. *Locking ring*: two cones pulled together by screws, which squeeze shaft and hub at once. *Slip limit*: the torque where a clamp starts to slide. *Creep*: a small slide at each peak. *Preload*: the pull in a tightened screw. *Flange*: a flat ring with screws; "force sensor" below means the bought torque sensor between gear and arm. *Cross rule*: the watcher's "motor and arm angle differ by over 65 mrad". *mrad*: 0.057°, or 0.4 mm at our hand.

## What to fit, against our worst stop

"128" is the model's load falling with a dead drive ([steel shaft](steel-shaft-or-other-gear.md), sum 2). "165" is the 4.65 kg bench arm at 4.7 rad/s with the strongest brake the maker allows ([true arm](true-arm.md), finding 7). Both leave out damping. We ask for **at least 1.3 × 165 = 215 N·m**.

Why 1.3: the 165 already uses the strongest brake. The rest covers screw torque scatter and our rough gear stiffness. It is our choice, not a standard. The gear maker itself accepts about 1.0: the same gear may see 217 N·m for a moment (HPG manual p. 12) and its screw ring carries 215.

The [guess register](../guesses/mechanics.md), finding 13, reaches 180 N·m by a rougher way (low confidence). Against 180, six screws keep a factor of 1.19 and seven keep 1.55. **That is why seven is our default.**

| Joint | Catalogue torque | ÷ 128 | ÷ 165 | Verdict |
|---|---:|---:|---:|---|
| **Flange, 6 × M6 on 45 mm, 15.3 N·m each** | 215 N·m | 1.7 | 1.30 | **Minimum.** Just passes |
| Flange, 7 × M6 on 50 mm plus 6 mm pin hole | 279 (our sum) | 2.2 | 1.7 | **Default.** The Neugart PLFE090 has this pattern |
| **Locking ring AS, 20 × 47 mm** | 266 | 2.1 | 1.6 | **Passes.** Fits the 20 mm shaft of the PLE080 |
| Locking ring KE, 20 × 38 mm | 206 | 1.6 | 1.25 | Slightly short |
| Locking ring KE, 25 × 43 mm | 343 | 2.7 | 2.1 | Passes, if we make our own shaft |
| Locking ring AS, 25 × 50 mm | 422 | 3.3 | 2.6 | Passes |
| Locking ring KE, 19 × 33 mm | 121 | 0.9 | 0.7 | Slips |
| Locking ring KE, 14 × 28 mm (PLE060 shaft) | 73 | 0.6 | 0.4 | Slips |
| Locking ring KE, 12 × 26 mm (REV bar turned round) | 50 | 0.4 | 0.3 | Slips |
| Key alone, 6 × 6 × 28 mm on 20 mm | 176, or 220 in an emergency (whole gear, 15:1) | 1.4 | 1.1 | Allowed by the gear maker, but it can develop play (sum 4). Prefer a ring |

**Motor side, 8 mm shaft.** The worst torque there is 165 ÷ 15 = 11 N·m. An 8 × 21 mm KE ring carries 24 N·m, 2.2 times that. It could fix the brake hub without relying on a key.

## Hand sums

**1. What one screw carries.** From the gear maker's table (finding 1): 215 N·m ÷ (6 × 0.0225 m) = **1,593 N per M6** at 15.3 N·m.
- Our own check: preload ≈ 15.3 ÷ (0.2 × 0.006 m) = 12,750 N. Times an assumed friction of 0.15 gives 1,910 N. The table is about 17 % lower, so it holds a small margin.
- The 0.2 is a rule of thumb. A test paper on thread adhesives used 50 N·m for 22.75 kN in M10 class 8.8 screws, with the same friction for both adhesives tried ([University of Bologna, 2022](https://cris.unibo.it/handle/11585/836195), test method). That is 50 ÷ (0.010 × 22,750) = 0.22. Our screw then gives 11,590 × 0.15 = 1,740 N, still above the table.
- Seven M6 on 50 mm: 7 × 1,593 × 0.025 = **279 N·m**. This assumes class 12.9 screws in steel at the same torque. Ask Neugart for its own value.
- With weaker screws the same maker's other table gives 428 ÷ (4 × 0.0525) = 2,038 N per M8 at 26.1 N·m, against 2,911 at 37.2. That is 70 %. Six M6 would then carry about 150 N·m, **below 165**. The maker's lower M6 torque, 10.1 N·m in table 33.1, gives 142 the same way.
- **So screw class and torque decide it.** Soft aluminium threads may not stand 15.3 N·m. Use steel or threaded inserts, and check them.

**2. Can the force sensor's own screws do it?** Neither seller table explains its letters, so the hole patterns are **unverified**.
- Square-ended type: 6.5 mm and 45 mm are listed. If that means four M6 on 45 mm, they carry 4 × 1,593 × 0.0225 = **143 N·m**, below 165.
- Two-flange type, 30 to 300 N·m: E 6.5, F 57, N 6. If that means six M6 on 57 mm, they carry 6 × 1,593 × 0.0285 = **272 N·m**. The page also speaks of screws at "all four corners". Four would carry 182.

**3. Play in a square plug.** TORQUECELL gives a 12.5 mm square. Its corner sits about 6.3 mm from the middle of a side. Each 0.1 mm of gap per side allows 0.1 ÷ 6.25 = 16 mrad each way, 32 mrad in all. That is half of the 65 mrad rule. The real gap is not published.

**4. Pin and key.**
- Pin, 6 mm, on a 25 mm radius: 165 ÷ 0.025 = 6,600 N. Over 28.3 mm² that is 233 MPa in shear if friction is gone. A hardened pin may take it a few times. Pin grade is **unverified**.
- Key, 6 × 6 × 28 mm, rounded ends, 2.5 mm of height in the hub: 165 ÷ 0.010 = 16,500 N over 2.5 × 22 mm = **300 MPa** on its side.
- Neugart prints one torque table for the PLE080, with no lower value for the keyed shaft: 176 N·m maximum and 220 emergency at 15:1 (05/2026 catalogue, printed pp. 21 to 24). At 176 the same sum gives 320 MPa. So the maker accepts what we first called too much.
- That a key wears loose under reversing load is the locking-ring maker's statement. It sells the alternative, so it is a **vendor claim**.

**5. Motor screw ring.** The maker's M3 row gives 26.3 ÷ (4 × 0.023) = 286 N per screw at 1.4 N·m. On the motor's 31 mm circle each screw carries 286 × 0.0155 = 4.4 N·m. For 11 N·m we need three screws, and four give a factor of 1.6. The motor's number of screws is **unverified**.

**6. A hard stop cannot stop the arm faster than the clamp allows.**
- The clamp can pull the arm back with at most (slip limit − weight). For 18.2 − 17.28 = 0.9 N·m and the model's 0.18 kg·m² that is 5 rad/s². For the bench arm, 0.70 kg·m², it is **1.3 rad/s²**.
- From 1 rad/s the arm needs 0.10 rad (model) or 0.39 rad (bench arm), whatever the motor does.
- A harder motor stop adds no braking. It turns the same travel into sliding, and sliding may weaken the clamp further.
- From 4.7 rad/s the bench arm would need 8.5 rad. **At full speed a clamp that weak cannot save the arm.** The rule below helps slow or resting arms only.

**7. Can the start test load the clamp?** Pushing against a fixed rest, the motor gives about 40 A × 0.083 × 15 = 50 N·m, or 75 at 60 A before losses. So a push finds a clamp weaker than about 50 N·m. **It cannot prove 165.** The space between is seen only after a hard stop, as a lasting offset.

**8. How well does the "healthy drive" check tell the two causes apart?**
- A motor angle sensor that slipped by the 65 mrad limit has turned 0.065 × 15 = 0.98 rad at the motor. With 20 pole pairs that is 3.1 electrical turns.
- **Sudden jump to a random angle.** The real torque is then the reported torque times the cosine of the electrical error. The test passes if the two differ by less than the band.
- The band in `boards.py` (line 154) is 1.5 N·m plus 30 % of the motor's torque, and 9 N·m more in motion. Today it only gives advice.
- At rest with 17.28 N·m to carry: 18.78 ÷ 0.7 = 26.8 N·m may be reported. 17.28 ÷ 26.8 = cos 50°, so ±50°, or **28 %** of jumps, pass.
- In motion: 27.78 ÷ 0.7 = 39.7 N·m, cos 64°, so **36 %** pass. The force test exposes only about two jumps in three.
- **Slow slide.** This is caught much earlier. At 60 A the motor cannot carry the level arm beyond 17.28 ÷ 75 = cos 77° electrical. That is 77 ÷ 20 ÷ 15 = 0.26° or **4.5 mrad** at the joint. The arm then falls and "the motor follows its order" fails, long before 65 mrad.
- Gear friction is left out, and the drive must steer its currents by that same sensor. Type: code reading and estimate. Confidence: medium.

**9. When does a slide hide behind a whole motor turn?**
- moteus "set output nearest" picks a whole number of motor turns (`registers.md`, 0x130). One turn is 6.283 ÷ 15 = **419 mrad** at the joint.
- A slide of 0.39 rad, as in sum 6, then shows as −29 mrad. A slide of 0.42 rad shows as about 1 mrad.
- Any slide over half a turn, 209 mrad, shows a wrong size. It passes a 20 mrad limit only if it lies within 20 mrad of 419, 838 and so on.

## The rule for the stop board

**Why today's rule hurts.** The cross rule resets the drive at once (`watcher.c` line 53). Nothing holds for 24 to 32 ms, the arm gains speed, and a tired clamp must then stop it. [Part 03's review](../failures/part-03-REVIEW.md) shows that the arm then falls even from rest.

**Step 1. Decide who is guilty, within the present two bad answers.** Call it "load path" only if **all** of these hold:
- the drive answers, reports no fault, and its health wire pulses;
- the motor follows its order within the present limits;
- the force sensor agrees with the motor's reported torque, within the band that `boards.py` uses for advice. This is the weaker guard. "Follows its order" does most of the work (sum 8);
- the arm moves the way its weight pulls, or not at all.

**If one is missing, reset now, as today.** A drive that cannot prove its health gets no benefit of the doubt.

**Step 2. For "load path": hold, do not reset, do not close the brake yet.**
- **Carry the weight in full. Add at most half of what is left for slowing.** The force sensor has just shown the torque at which the clamp slid; "what is left" is that torque minus the weight.
- For 18.2 N·m that is (18.2 − 17.28) ÷ 2 = 0.46 N·m, or 2.6 rad/s² with the model's load and 0.7 with the bench arm. The robot computer uses a fixed 100 rad/s² today (`joint/host.py`).
- **Never code a share of the slip torque as a cap.** Our first version said "80 %". As a cap that is 14.6 N·m against 17.28 at level. The arm would speed up to 32° below level: v² = 2 × (17.28 × 0.535 − 14.6 × 0.564) ÷ 0.18, so 3.3 rad/s, or 1.3 m/s at the hand (no friction).
- If little is left, do not try to hold still. Lower the arm slowly towards hanging or its rest, where the weight pulls less. If the clamp carries less than the weight, no rule can hold the arm.
- Close the brake only when the arm rests. A brake closing in motion can load the clamp with 60 to 105 N·m.
- Then hand over slowly, as in STOPBOARD's stop rule 3.

**Step 3. After a reset, let the force sensor decide on the supply cut.** Neither reset, brake nor supply cut can reach a load beyond the break. Cutting then drops the neighbours onto their brakes for nothing.
- The motor angle cannot help here. The watcher learns it only from the drive's replies (`watcher.c`, lines 45 to 47), and a drive held in reset sends none.
- **Cut** if the arm moves away from where the stop began *and* the sensed torque drives it that way.
- **Do not cut** if the torque resists the motion or is near zero. A clamp sliding on a closed brake still shows up to its slip torque, but against the motion.
- "Away from where the stop began" matters. After a brake catch the arm swings back on its gear, and the torque then points along the motion. Half a swing lasts about 33 ms with the model's load and 65 ms with the bench arm: π√(J ÷ 1,614). The cut timer waits only 4 to 9 ms, so the sign alone would cut a healthy branch.
- Ignore torques under about 2 N·m (first guess; the model's sensor zero error is 0.2).
- **Always cut** if current still flows into the branch after the reset, as today, or if the force sensor is dead or frozen.
- Type: code reading and proposal. Confidence: high that the drive is silent, medium for the rule.

**Step 4. Lock out.** No restart by itself, and none by a simple button press. Somebody must look at the paint marks and tighten or replace the joint.

**Step 5. Look for creep before it reaches 65 mrad.**
- After every hard stop and at every start, compare motor and arm angle at rest, in the same pose and under the same load. The same load presses the gear to one side, so play mostly drops out. Pose matters: the weight alone twists the gear by 17.28 ÷ 1,614 = 10.7 mrad between level and hanging.
- First guess: warn at a change of 10 mrad, refuse to start at 20. Tune both on real joints.
- **These limits find a clamp that has already slid. They do not protect the screws.** 10 mrad on a 45 mm circle is 0.23 mm of sliding. Steel joints in finding 9 lost preload when 0.04 to 0.05 mm, about 2 mrad here, was repeated many times. So any lasting, repeatable shift means "check the screws".
- Store the first healthy offset for good. Use moteus "set output nearest" at start, never "exact", which would erase every slide.
- **"Nearest" hides a slide close to 419 mrad (sum 9).** Record the offset during and after each stop while the drive still answers.
- That is not enough for a fault stop. There, brake and reset come together, so the clamp slides when the drive is already silent. The stop board still sees the arm. If the arm travels more than about 0.2 rad, half a motor turn, *after the brake should grip*, demand an inspection. Fast healthy stops may trip this too, because the brake itself slips. The number is a first guess.
- An outside switch (finding 10) does not cure this. It checks the arm's own sensor, which was right all along. The lost number is the motor's turn count.
- Count hard stops. Neugart allows its emergency torque 1,000 times.

**What this rule costs.** The force sensor must move from "advice" into the decision. If it fails or freezes, the board falls back to reset. A motor sensor that jumps and still passes the force test, about one in three by sum 8, could be held instead of reset. The other limits, speed and path, must stay active during the hold and still reset.

## Findings

**1. Gear makers join the output with a ring of strong screws, and publish what it carries.**
- Value: HPG size 20, output side: 6 × M6 on 45 mm, 15.3 N·m, **215 N·m**. Size 32: 6 × M8 on 60 mm, 37.2 N·m, 524 N·m. Housing side of size 20: 4 × M8 on 105 mm, 428 N·m. Surfaces clean and free of grease, class 12.9 screws.
- Source: Harmonic Drive HPG manual 1019651, 12/2014, pp. 33–34, tables 33.1 to 34.2, local copy `docs/datasheets/library/hd_hpg_us_catalog.pdf`. The manual prints the 105 mm circle under "output flange" and the 45 mm circle under "housing". We think the headings are swapped, because the output flange is the smaller part.
- Type: maker's specification. Confidence: high for the values, medium for using them on our own parts.
- Affects: `joint/outside/PARTS.md`, the parts "to make yourself".

**2. The same maker wants thread adhesive and forbids spring washers.**
- Value: Loctite 243 on all screws. Spring washers and toothed washers "should not be used".
- Source: same manual, printed p. 32. Type: maker's specification. Confidence: high.
- Tsubaki also bans spring and toothed washers, for one ring type (catalogue p. 77).
- Affects: the assembly steps in [BENCHDAY](../../topics/BENCHDAY.md).

**3. A robot-arm maker uses two kinds of joint, both with marks and exact torques.**
- Value: the UR5e's large joints use a two-part clamp at 4.0 ± 0.5 N·m: one side to a gap of 1.0 to 1.5 mm, the other side fully, the first side fully, then a check that both gaps match. UR3e and wrist joints use small screws at 0.9 to 3.0 N·m. New pre-coated screws are preferred; old ones are cleaned and get Loctite 243. The parts must be turned to matching marks.
- Source: Universal Robots, [e-Series joint replacement manual 738-379-00](https://www.universal-robots.com/manuals/EN/PDF/Shared/joint-manual_e-Series_online/738-379-00_e-Series_e-Series_en_Global.pdf), chapters 6 and 7. Type: maker's specification. Confidence: high.
- The dots "must be aligned", which suggests that shape helps to place the joint. Whether that shape also carries torque is not stated.
- Affects: STOPBOARD restart steps, BENCHDAY.

**4. That maker still had an elbow that could loosen, and repeated stops were part of the story.**
- Value: the fix is a plug kit with a lock collar, plus a yearly check of all joints. Returned arms had thousands of protective stops, reset within milliseconds.
- Source: [safety notice for the CB3 UR10](https://universal-robots.com/articles/ur/safety/product-alert-safety-notice-for-cb3-ur10), read again today. Type: maker's safety notice. Confidence: high.
- Meaning: a mechanical lock was added to a friction joint. And the sign was there: many stops that nobody looked into.
- Affects: STOPBOARD, steps 4 and 5 above.

**5. Locking rings are listed by size, and small ones are weak for our load.**
- Value, converted from foot-pounds: AS 20 × 47: 196 ft·lb = 266 N·m, six M6 at 17 N·m. KE 20 × 38: 152 = 206. KE 25 × 43: 253 = 343. AS 25 × 50: 311 = 422. KE 8 × 21: 18 = 24.
- The hub must be thick enough. For AS 20 × 47 at least 58 mm outside at a yield strength of 245 MPa, or 55 mm at 343 MPa. These sizes hold for a single ring only. Pressure on the shaft is 199 MPa.
- Source: [U.S. Tsubaki Power-Lock catalogue L0930000](https://www.ustsubaki.com/pdf/l0930000_power_lock_catalog.pdf), pp. 15, 16, 47 and 48. Type: maker's specification. Confidence: high.
- Limits: the AS type does not centre itself, so the hub needs a guide. The arm's sideways load needs its own bearings.
- Affects: PARTS.md; the PLE080 fallback in [steel shaft](steel-shaft-or-other-gear.md).

**6. Under-tightened rings loosen in use, and the wrong grease weakens them.**
- Value: tightening must be within ±5 %. Below the stated torque the screws can loosen in operation. Silicone and molybdenum lubricants lower the friction. A key slot under the ring costs 10 %. Parts may be reused "a few times".
- Source: same catalogue, pp. 74 to 78. Type: maker's specification. Confidence: high.
- The maker also says reversing and impact loads damage keys but not its rings (introduction). That is a **vendor claim**.
- Affects: BENCHDAY. Buy a torque wrench that reaches ±5 %.

**7. A ready-made gear exists with the joint we want.**
- Value: Neugart PLFE090: seven M6 threads on 50 mm, centring rims, a 6 mm pin hole. At 15:1 it allows 176 N·m maximum and 220 emergency, 1,000 times. At 12:1: 192 and 240.
- Source: Neugart catalogue 2015, printed pp. 39 to 43, local copy `neugart-product-catalog-en-2015.pdf`. Type: maker's specification. Confidence: high for 2015. Whether it is sold unchanged today was not checked.
- The maker says the pin hole gives extra security "during fitting". It does not promise that the pin carries a stop.
- Its cousin PLE080 has a plain 20 mm shaft, 36 mm long, or a 6 × 6 × 28 key (2026 catalogue, printed p. 24). The 26 mm long AS ring fits that length.
- Affects: the gear fallback in PARTS.md. Ask for a price for PLFE090 next to PLE080.

**8. Our listed force sensor is not a flange on both ends.**
- Value: the product with 2 to 200 N·m has one flange end and one square end. Safe to 120 %, last limit 150 %. Listed sizes: A 12.5, H1 55, H2 30, H3 15, and diameters 59, 32, 45 and 6.5 mm. The letters are not explained and the number of holes is not given.
- The two-flange type is listed from $193.92, with the same percentages. No extra charge is shown for 100, 200 or 300 N·m. Its 30 to 300 N·m row gives E 6.5, F 57, N 6 (sum 2).
- The 200 N·m version is safe to 240 and the 300 version to 360. The error grows with the range, so 300 is less exact.
- Source: ATO, [flange to square](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm) and [two flanges](https://www.ato.com/reaction-torque-sensor-20-nm-to-10000-nm), read through a page reader. Type: vendor claim. Confidence: high for the shape, low for the sizes.
- [TORQUECELL](../../topics/TORQUECELL.md) and the [price page](../cost/prices.md) already mention the square end. PARTS.md line 13 still calls it "force flange", so the joint model has no play there.
- Affects: PARTS.md 13 and 20, `joint/outside/sensors.py` header, [FORCESENSOR](../../topics/FORCESENSOR.md).

**9. Screws loosen when the parts slide, not only when they are too weak.**
- Value: M12 class 8.8 screws, sideways motion repeated many times. **Steel plates: 0.04 to 0.05 mm at 10 kN.** Plastic (HDPE) plates: 0.38 to 0.5 mm at 4 kN (table 2). Tests ran until much or all of the preload was gone. Longer screws in thicker parts lasted longer.
- One slide in a hard stop is not the same as many small ones.
- Source: [Materials 2025, PMC11766740](https://pmc.ncbi.nlm.nih.gov/articles/PMC11766740/), sections 2 to 4, through a page reader. Type: measured. Confidence: medium; plain nuts and washers, no adhesive, not a robot joint.
- Meaning: **thread adhesive is the second defence. The first is enough friction that nothing slides.** We found no open measurement comparing adhesive with plain screws.
- Loctite 243 itself: 20 N·m to break an M10 loose after 24 hours at 22 °C ([Henkel sheet](https://datasheets.tdx.henkel.com/LOCTITE-243-SG-en_GL.pdf)). So let it cure for a day before loading the joint.
- Affects: BENCHDAY.

**10. Industrial robots check their position against something outside the robot.**
- Value: ABB's safety controller needs an outside switch as a reference, visited again after a set time, to show "no position drifts have occurred".
- Source: ABB, [SafeMove white paper, 2008](https://library.e.abb.com/public/46e5494b3e5f9da6c12574e1003eb5be/6904%20ROP%20White%20Paper%20SafeMove.pdf), section 5.1, p. 18. Type: maker's document. Confidence: high for the text. It does not name a slipped clamp as the reason; that link is ours.
- Meaning: a rest or a small switch that the *arm* touches in one known pose shows a slip *past* the arm's sensor, which nothing else sees. It does not restore a lost motor turn count (step 5).
- Affects: STOPBOARD start test.

**11. Some legged robots have a slip joint on purpose.**
- Value: a friction clutch at the harmonic gear in the hip, set by a spring. No torque figure in the part we read.
- Source: Boston Dynamics patent [US12320400](https://patents.google.com/patent/US12320400), figures 13A to 13C, first 100,000 characters read. Type: patent. Confidence: high that it is described, none that it is used in a product.
- Meaning: slipping can protect a gear, but only if designed and measured. An accidental clutch is the opposite. For a joint above a person we would not choose it.
- Affects: [HOLDARM](../../topics/HOLDARM.md).

**12. Loose robot joints are reported, but nobody gives a slip angle or torque.**
- A [cobot forum thread](https://dof.robotiq.com/discussion/2309) tells of a UR10 whose accuracy drifted. The elbow screws were so loose that the joint moved by hand. Repairing the elbow cured the drift. The writer *warns* that such a joint can slip in a collision; he does not report one.
- The thread began with a UR5 that was off by a few millimetres after a protective stop. Its cause is not proven.
- Type: user report. Confidence: medium. It is probably the same weakness as finding 4, so not a second independent case.
- One hobby leg kept slipping until screws were driven through it ([log](https://hackaday.io/project/52956/log/148249-non-slip-joint), user report, no torque).
- We made two general searches: robot joint slip, secondary encoders, loosened joint screws, legged-robot flange failures. We found no measured slip past a joint sensor. Confidence: medium that nothing is easy to find, low that it never happened.

## What would change our mind

- **A measured stop above 165 N·m,** or a stiffer gear than the borrowed 1,614 N·m/rad. Then size again from 1.3 × the new peak.
- **A brake with less torque scatter,** or a guaranteed slower stop. Then a 20 × 38 ring may be enough.
- **A clamp that gets stronger as it slides.** Then "reset now" does little harm, and step 2 is not worth its complexity.
- **Simulation showing that holding makes the slipped motor sensor clearly worse.** Then keep the reset, and rely on sizing alone.
- **Good sizing alone may be enough.** At 1.6 times our worst stop, creep needs an assembly mistake. The rule then matters only as a second defence. We think checks after hard stops are still worth it, because they cost no parts.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | Question | Why | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|---|
| **A** | Does "hold and limit the torque" save arms that "reset now" drops? | Decides steps 1 to 3 | Virtual joint: planted `clamp_creeps`, slip limit 18 to 60 N·m, model load and bench arm; both rules. At 18.2 to 22 N·m also try the 80 % cap. Log torque sign, speed, supply cuts and swing-back. Repeat with a slipped motor sensor | From rest: most held instead of dropped. Cap: about 3.3 rad/s. Weight first: under 0.5 rad/s. At 4.7 rad/s: no gain. No supply cut on a swing-back | No gain at rest, the cap stays under 1 rad/s, or more than one in three sensor jumps worse | Heavy | 1 |
| **B** | Which torque does our real flange slide at? | Every margin above is from catalogues | Unpowered bench: lever and force gauge, no hanging load, guarded. Load to 215 N·m, paint marks, then again after 100 reversals at 165 | No mark moves | Any movement below 215 | Hardware | 1 |
| **C** | How loose is the square end of the force sensor? | Decides whether the listed part is usable | Ask the seller for the drawing. If bought, rock it by hand with a pointer | About 32 mrad for each 0.1 mm of gap per side | Under 3 mrad: keep it for slow tests | Light, then hardware | 1 |
| **D** | Can the offset at rest be repeated to 10 mrad? | Sets step 5's limits | Healthy joint, one pose, 50 starts and 20 brake stops; note temperature | Scatter under 5 mrad | Over 10 mrad: warn on a trend only | Hardware | 2 |
| **E** | How often would step 1 blame the wrong part? | A wrong hold keeps a bad drive alive | Read stored healthy and faulty runs. Apply the four conditions. Count sudden jumps and slow slides apart | Jumps: the force test alone resets about two of three. Slow slides: nearly all reset, near 4.5 mrad | Under half of the jumps, or slow slides that reach 65 mrad | Light | 2 |

## Sources opened

| Source | Read |
|---|---|
| Harmonic Drive HPG manual 1019651 | pp. 12, 32–34, local copy |
| University of Bologna paper on thread adhesives, 2022 | Test method and introduction, from the open PDF |
| Cobot forum thread 2309 | Through a page reader |
| U.S. Tsubaki Power-Lock catalogue | Tables pp. 15, 16, 47, 48; notes pp. 69–78. Saved in `docs/datasheets/library/` |
| Neugart catalogues 2015 and PLE 05/2026 | PLFE pp. 39–43; PLE pp. 21–24, local copies |
| Universal Robots joint manual; UR10 notice | Chapters 6 and 7, saved locally; notice through a page reader |
| Henkel Loctite 243 sheet | Cured strength, saved locally |
| Ringfeder, rings with bending loads, 12/2009 | Tables start at 100 mm. Too big, not used |
| ABB SafeMove white paper | Sections 4.2, 5.1, saved locally |
| ATO product pages; PMC11766740; US12320400; hobby log | Through a page reader |
| Project files | Part 03 and its review, true-arm, steel-shaft and holding-stop, STOPBOARD, `watcher.c`, `boards.py`, `host.py`, moteus `registers.md` 0x130 and 0x131 |

**Refused or not found:** a thesis on self-loosening (robot check on the site), the Nabtesco and Harmonic Drive CSG tables, the KUKA SafeOperation manual, a KTR or Ringfeder table for small shafts. **Plain taper joints:** no maker's torque table was opened, so they are unverified. A locking ring is itself a taper pulled in by screws.

**Not sized here:** aluminium threads, sideways load on the flange, landing loads.

## Changed after review

The [review](creeping-clamp-REVIEW.md) was checked at the sources. We accepted it except where noted.

| Place | Change |
|---|---|
| Flange | Seven screws on 50 mm are the default, six on 45 mm the minimum, because of the rougher 180 N·m estimate |
| Key | "Not alone" withdrawn. The gear maker allows it; it can develop play |
| Sum 1 | Torque factor 0.22 from a test paper. The screw table survives |
| Sum 8, card E | "Four of five exposed" was too hopeful. Jumps: about two of three. Slow slides: caught near 4.5 mrad |
| Step 2 | Weight first, then at most half of the rest. The 80 % is gone |
| Step 3 | Decided by the force sensor, since a reset drive is silent |
| Step 5, sum 9 | The 419 mrad blind spot is named. Any lasting shift means "check the screws" |
| Findings 2, 3, 8, 9, 12 | Page number, tightening steps, sensor sizes, steel apart from plastic, forum report |

**Where we differ from the review:**
- **Step 3:** the sign of the torque alone is not enough. An arm swinging back on its gear would cause a false supply cut. We count only motion away from where the stop began.
- **Step 5:** the outside switch does not cure the blind spot, and storing the offset before the reset misses slides in a fault stop. We added a limit on arm travel after the brake should grip.
- **Finding 12:** in the UR10 case the repair did cure the drift. Only the UR5's cause is unproven.

These three points are hand reasoning by one reader. Nobody has reviewed or simulated them.
