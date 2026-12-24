# Limbs, second opinion 2: physics and engineering

**The sums in the report are right. Few of them change what we build first.** The first bench joint has a solid 12 × 40 mm bar as its arm, a 118 N·m limit and a 2.0 rad/s top step ([joint mechanics](../../specs/joint-mechanics.md), rows 9, 17, 35). The tube, the 210 and the 290 N·m belong to a later robot.

- **Upheld for now:** certified 6061-T6; tight pins in the screw ring; a stiffness test at real load; a definition of "standing still"; retuning the drive.
- **Not upheld:** 60 × 2 mm tube for stiffness; lowering the loop stiffness to 80 to 145 before a simulation.
- **One danger in the report:** a 210 N·m test must not pass through our joint. The steel stub starts to yield at 147.

Written 2026-12-23. Reading and hand sums only. All loads are simulation or estimates; nothing was built or measured. I did not read the other second opinions.

**Words.** *Yield*: the stress where metal stays bent. *Stub*: the short steel output shaft. *Structure*: hub, clamp and arm, beyond the joint sensor. *Damping ratio*: 0 rings for ever, 1 does not swing.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Arm tube 40 × 2 mm, 6061-T6, is strong enough | **Uphold** | Sums 1 and 2. 76 MPa against 241: factor 3.2 |
| 1 | Buy tube with a certificate | **Uphold** | 6063-T5 leaves 1.4 at 165 N·m and 1.15 at 206. The two look alike |
| 1 | Leg tube 60 × 3, brake load 230 | **Uphold with correction** | Sum 2 gives 206 to 228. Later work: no leg is on the first bench |
| 1, change 1 | 60 × 2 for the arm, for stiffness | **Not upheld** | Sum 3. It gains about 1.3 mm in a stop of 41 mm or more. The 16,000 target is a choice, not a need |
| 1 | Joint must hold 210 (arm), 290 (leg) | **Uphold with correction** | Structure only, on its own fixture. First bench: 118 × 1.25 = 148 |
| 3, change 2 | Test at 118 N·m, not 10 N | **Uphold with correction** | Sum 3. The 3.0 mm pass line would reject a sound 40 × 2 arm. Use about 6 mm, no slip, straight line |
| 4, change 3 | Pins that hold alone | **Uphold with correction** | Sum 4. Two tight pins. The reason is weaker for the first bench: friction has 1.17 to 1.56 at 118 |
| 2, change 4 | Pad that keeps the tube under 165 | **Uphold with correction** | Sum 5. A 0.1 rad stop cannot do it at 4.7 rad/s. It needs 0.21 rad, or 3.2 rad/s |
| 2 | A runaway holds 385 J | **Uphold with correction** | Sum 6. Not reachable in one swing at 60 A; about 230 J is. The conclusion stands |
| 5, change 5 | Retune the drive for the real arm | **Uphold** | Sum 7. Damping falls to 0.30 if only the arm changes |
| 5 | Lower stiffness from 400 to 80 to 145 | **Not upheld** as a setting | Sum 7. Correct the damping first. Simulate 200 and 400 |
| 7 | No hole on the stretched side of a leg tube | **Uphold with correction** | Sum 8. Right for a 40 × 2 leg. In the arm a hole passes at normal load |
| 1, 7 | Clamp without holes | **Uphold with correction** | Sum 8. Sensible, but needs a plug inside the tube. Denting is the open question, not friction |
| 10 | Rules must not simply wait for stillness | **Uphold with correction** | Sum 9. Define it: under 0.2 rad/s for one whole swing |
| 6 | Pads for falls | **Could not check** for our robot | The sum is right (3 × 113 × 9.81 = 3.3 kN; × 0.35 ÷ 4 = 291 N·m). It puts all the mass at mid-tube, so it is an upper value |
| 8, 9 | Spend effort on the ends; carbon is not stiffer | **Uphold** | No change to the first order. 64 against 68.9 GPa |

## Sums

**1. Tubes.**
- 40 × 2: I = π ÷ 64 × (40⁴ − 36⁴) = 43,216 mm⁴. Z = 2,161 mm³. Yield at 521 N·m.
- 60 × 2: I = 153,400 mm⁴. Z = 5,114 mm³. Yield at 1,232 N·m.
- **Wall buckling, which the report leaves open, is not a limit for the plain tubes.** The textbook value is about 0.6 × E × wall ÷ radius. For 60 × 2 that is 0.6 × 68,900 × 2 ÷ 29 = 2,850 MPa. Even a third of it is far above 241. A dent under a clamp is a different question and stays open.

**2. Are 165 and 230 real loads for us?** I followed arm, gear spring and rotor by hand. The brake slips once the gear torque passes (brake + 0.6) ÷ 0.881.

| Case, 4.7 rad/s, strongest brake | Peak, N·m |
|---|---:|
| Bench arm, 0.70 kg·m², gear 1,614 N·m/rad | 165 |
| Same, gear 1,170, the stiff end of our plan | 151 |
| Shoulder arm, 0.98 kg·m², size 80 brake | 173 |
| Shoulder arm, size 90 brake (151 N·m at the joint) | 206 |
| Heavy leg, 3 kg·m² (my guess), size 90 brake | 228 |

- Worked line, bench: slips at 120 N·m. Arm speed then: √((19.35 − 6.5 + 0.1) ÷ 0.702) = 4.3 rad/s. Peak = 102 + √(18² + 60²) = 165.
- So 165 and 230 hold as upper values. A slipping brake limits the peak, so a heavier arm adds little.
- **At the bench's real top step, 2.0 rad/s, the upper peak is 104 N·m.** The bar sees 104,000 ÷ 3,200 = 33 MPa.

**3. Does the arm need 60 × 2?**
- Stiffness seen at the joint is 3 × E × I ÷ length. At 0.4 m: 22,330 N·m/rad for 40 × 2 and 79,300 for 60 × 2.
- With equal ends of 20,000: 10,550 against 15,970 N·m/rad in all.
- Unseen bend in a 104 N·m stop: 3.9 against 2.6 mm. At rest under 17.3 N·m: 0.66 against 0.43 mm.
- Our resting error is 2.7 mm and play is up to ± 7 mm. The difference at rest disappears in that.
- Bend at rest is also predictable: weight ÷ measured stiffness. Software can subtract it.
- The report's target, 16,000, is ten times a gear of 1,614. Our plan expects 640 to 1,170. Ten times that is 6,400 to 11,700, which 40 × 2 meets with good ends.
- **60 × 2 is a fair choice if it fits and costs nothing. It is not a requirement.** For a stretched 0.8 m arm, ask again.
- Pass line for the test: 118 ÷ 8,000 × 0.4 m = 5.9 mm. The report's 3.0 mm means 15,700 N·m/rad. A 40 × 2 arm then needs ends of 53,000.
- **The fixture must hold the arm's own hub.** Through the joint, 210 N·m bends the stub (first yield 147) and exceeds the 200 N·m flange.

**4. Screw ring.** Seven M6, 12,750 N each, 25 mm radius.
- Friction 0.10, no scatter: 223 N·m. With scatter over the group: × 0.868 × 0.95 = 184. With full scatter on every screw: 138.
- I opened the standard. Equation 5 does divide by √n. A twist loads all screws on one circle equally, so the group sum still makes sense.
- The standard's 0.10 is a ceiling for untested surfaces, not a measured value for ours. So 184 does not disprove the maker's table. It says: do not count on more until tested.
- Needed: 206 for a robot arm (fails), 148 for the first bench (passes with 184, fails with 138).
- One pin at 206 N·m: 8.2 kN, or 291 MPa in 28.3 mm². It also pushes the ring sideways. Two pins: 4.1 kN and 146 MPa each. Pressure on 8 mm of aluminium: 86 MPa.
- A pin acts only after its gap closes. 0.05 mm at 25 mm is 2 mrad, so the holes must be reamed together. Pin strength: **unverified**.

**5. End stop, shoulder arm, stop at the hub.**
- I get the same values: 12.2 + 7.0 = 19.2 J, 230 N·m at the stop, 161 in a stiff tube.
- **The doubling is real for a damper that bites at once.** The arm on its tube swings in 2π√(0.976 ÷ 22,330) = 42 ms. The stop lasts about 4.7 ÷ 145 = 32 ms. That is longer than half a swing, so the full factor of 2 is reached: 303 N·m.
- A softer force rise lowers it. This is a reason to prefer a gradual pad with long travel.
- Tube at most 165 with doubling: 145 = 0.976 × a × 2, so a = 74 rad/s². Stop torque 74 × 1.104 + 69.8 = 152 N·m.
- Travel x from 1.2 × (12.2 + 69.8x) = 152x: **x = 0.21 rad, 12°.** Or keep 0.1 rad and arrive at no more than √(2 × 5.7 ÷ 1.104) = **3.2 rad/s**.
- Rubber over 0.05 rad: the pulse lasts π × 0.05 ÷ 4.7 = 33 ms, 0.8 of a swing. The rise is then about 1.7 times: 495 × 1.7 + 20 = 860 N·m. **That bends the tube.** "Factor 1.0" is too kind.
- **Better place:** on the arm, not at the hub. Then the hub clamp carries mainly the rotor's push. Our bench already does this at 0.27 m.
- Cutting motor push as the stop is reached saves 5 of the 19 J.

**6. Runaway.**
- ½ × 1.104 × 26.4² = 385 J is right as motion energy.
- At 60 A the motor gives 60 × 0.083 × 15 = 75 N·m. Over 3.1 rad of swing that is 232 J, or 20 rad/s. A drive that no longer limits its current could exceed this.
- 232 J over 0.1 rad still puts over 2,000 N·m into the tube. No tube here survives.
- **The nearer problem is the board's speed trip.** `boards.py` line 26 trips at 10 rad/s. That is 55 J: 746 N·m at the stop and 617 in a stiff 40 × 2 tube, which yields at 521.
- With doubling and a factor of 1.25, 40 × 2 allows about 5.6 rad/s on a 0.1 rad stop. The bench page already asks for 2.3.

**7. Position loop, bench arm** (0.702 kg·m² plus rotor 0.128).
- The report's sums hold: 6.3 and 4.7 Hz with the motor locked. One third gives 146 and 82 N·m/rad.
- I opened the handbook. The rule is there, for "enough damping". **The same chapter proves that control from the motor's own angle is stable at any positive gain** in its ideal model (section 11.1.3). Delay, play and a second bend are not in that proof.
- So I solved the two-mass equation by hand. Gear friction and delay are left out.

| Loop stiffness, damping (N·m/rad, N·m·s/rad) | Gear and tube, N·m/rad | Damping ratio of the slow swing | Overshoot of a step |
|---|---:|---:|---:|
| 400, 15.5: our file as it is | 1,112 | 0.30 | 37 % |
| 400, 25.5: damping retuned | 1,112 | 0.52 | 15 % |
| 400, 25.5 | 622 | 0.34 | 32 % |
| 200, 18.0 | 622 | 0.55 | 13 % |

- `data.py` line 31 sets damping from an arm of 0.18 kg·m². That causes most of the ringing.
- Resting error is 2.66 ÷ stiffness × 0.4 m: 2.7 mm at 400, 5.3 at 200, 7.3 at 145. Halving only for the softest gear is the smaller sacrifice.
- **Order of work:** correct the damping, measure the gear, then choose 200 to 400. This matches [true arm](../../followup/true-arm.md), which already asks for new damping.

**8. Holes and clamps.**
- Leg, 0 to 73 N·m: 33.8 MPa × 3.08 ÷ 2 = 52 MPa (40 × 2) and 15 MPa (60 × 3). The source allows 21.8 at 10 million. The finding holds.
- Arm, 0 to 20 N·m: 9.3 × 3.08 ÷ 2 = 14 MPa. A hole passes there. So "no holes" is good practice for the arm, not a need.
- Clamp, 210 N·m in the bending direction, 50 mm long: a tight sleeve carries this by pressure, not friction. Edge pressure is 6 × 210,000 ÷ 50² ÷ 40 = 12.6 MPa. That is low for metal but can flatten a 2 mm wall. An inner plug prevents it.
- Friction matters for twist and pull along the tube. The report's card tests bending only; add twist.

**9. Shaking after a brake stop.**
- Model damping: time to 5 % = 3 × 2 × 0.702 ÷ 0.95 = 4.4 s, whatever the gear stiffness.
- Gear friction is left out and removes about the same torque every swing. With 0.6 N·m plus 12 % of 17 N·m, 84 N·m of swing loses roughly 10 N·m per swing: gone in about 8 swings, 1.3 s. That is an upper guess, because a locked gear may not slide. **So 1 to 4 s is my range.**
- After 0.5 s at 2 % damping, 63 % is left. From 2.0 rad/s that is 87 × 0.63 ÷ 1,120 = 49 mrad. With 38 mrad of healthy offset it is 87, over the 65 limit. **A good stop could still be judged broken.**
- The arm's speed is zero at each turning point, so one slow reading proves nothing.
- Proposal: "still" means under 0.2 rad/s (5 mrad × 40 rad/s) for 0.2 s, one whole swing. Or average the angle difference over one swing. Add a time limit of 5 s.

## What I would change first

1. One line in PARTS: aluminium for the arm only with a 6061-T6 certificate or a stated yield of 230 MPa. The bench page has this for the bar.
2. Two tight pins in the ring drawing.
3. A number for "standing still" in row 34 and in the "Parked" state of the bench page.
4. New damping in the bench-arm simulation before any change of stiffness.
5. Leave tube width, leg tube and robot end stops open until a limb is drawn.

## Not checked

- Clamp denting, pin grade, the size 90 brake's real spread, fall loads.
- The equation in sum 7 has no delay, play or friction. Card C should decide.
- Sources opened by me: NASA-STD-5020B (eq. 5, 4.4.6, A.10) and the Handbook chapter (11.1.3). The other sources rest on the first review.
