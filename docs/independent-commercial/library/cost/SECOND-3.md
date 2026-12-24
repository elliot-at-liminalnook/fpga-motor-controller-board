# Cost area, independent review 3 of 3 (lens: consequence)

**Act on four things. Fit heavy parts and a far stronger brake at both lifting joints of each shoulder. Ask mayr for prices by size, not for the report's 8 + 4 + 12 list. Log the hours of the first joint. Settle the arm motor and gear stage before drawing the arm. Drop the c1 wrist: the first bench joint's own parts do that job with less change.**

2026-12-23. Reading and hand sums only. Project figures are estimates or our simulation; nothing was built. I did not read the other two votes in this folder. I did read later project pages on [brakes](../followup/brake-sizes.md), [the real arm](../followup/true-arm.md) and [drive heat](../followup/drive-heat-again.md), which the report does not cite. I opened the mayr sheets and the project files. I did not reopen any shop page, so prices and stock rest on the report.

## Verdicts

| Finding | Change | Verdict | Deciding evidence |
|---|---|---|---|
| 1 | Replace the 14 N·m shoulder and 7 N·m elbow brakes | **Uphold** | 14 is below the 19.8 to 22 N·m load. 7 is below 8 to 9. Not yet fixed in `topics/PACKAGE.md` 28 or `topics/ROBOTPACK.md` 139 |
| 2 | Ask mayr for 8 × size 80, 4 × 70, 12 × 60 | **Uphold with correction** | Asking is right, the list is wrong. Legs were sized from a brake figure, not a load. Ask for sizes 40 to 90, one piece and robot quantity |
| 3 | Heavy parts at shoulder roll, **or** forbid lifting 1 kg sideways | **Uphold the first half only** | The ban does not work: the empty arm held sideways needs 13.8 N·m, and the light joint holds 10.5 at best |
| 4 | No bare c1 at 9:1; study about 25:1 | **Not upheld** | The plan has no c1 at the wrist, so nothing needs forbidding. At 25:1 it needs 2.8 A, and the newer heat sum gives a bare c1 2.5 A |
| 5 | Time the first joint before buying 24 sets | **Uphold with correction** | The buying gate exists already. The new part is a time log, which is free |
| 6 | Find a source for the arm motor, or choose another | **Uphold with correction** | True, but nothing before the two-joint arm needs it. The gear stage is the part that can delay the first joint |
| 7 | Drive chips out of stock | **Not upheld as a change** | `topics/SUPPLY.md` 5, 7 and 71 to 74 already say it, with the same action: buy spares, ask mjbots |
| 8 | Allow $1,000 to $8,500 for frame, battery, computer | **Not upheld as a change** | A budget note. `RECOMMENDATION.md` 62 already says these are extra |
| 9 | Expect loose wires and screws | **Not upheld as a change** | The report proposes no action. [Wiring](../wiring/REPORT.md), change 4, already clamps cables beside each plug |
| Total | $17,200 to $21,300 | Sums repeat; **"High" is not an upper limit** | See the last section |

## Details

### 1. The brakes really are too weak

- **Does the change fix it?** Yes for holding. Cobot size 70 gives 2.7 × 15 = 40.5 N·m, or 28.4 above 100 °C (mayr takes off 30%). Both exceed 22.
- **It does not fix stopping.** Take 22 N·m, a freeze at 4.7 rad/s, and a brake that grips after 28 ms. The method and the inertia, 1.01 kg·m², are from [brake-sizes](../followup/brake-sizes.md). Real parts are heavier, so these are lower values.

| Shoulder brake at 15:1 | Slowing, rad/s² | Angle until it stops | Hand, 0.61 m |
|---|---:|---:|---:|
| Cobot size 70, 40.5 N·m | (40.5 + 0.61 − 19.4) / 1.01 = 21.5 | 0.139 + 5.22² / 43.0 = 0.77 rad, **44°** | 0.47 m |
| Cobot size 80, 60 N·m | 40.8 | 0.139 + 0.334 = 0.47 rad, **27°** | 0.29 m |
| Lean size 80, 82.5 N·m | 63.1 | 0.139 + 0.216 = 0.355 rad, **20°** | 0.22 m |

- **So choose size 80 at the shoulder, not 70.** Size 80 weighs 0.09 kg more (0.52 against 0.43). It sits near the shoulder and adds almost no load.
- **New failure:** a stronger brake hits the gear harder. mayr allows +75% on torque, so a Lean 80 may reach 5.5 × 1.75 × 15 = 144 N·m. The planned 100 N·m force flange must stay out of fast stops ([true-arm count](../followup/true-arm-COUNT.md), change 2).
- **Cheaper helper:** a speed limit with the arm straight. It shortens the stop, but it does not replace the brake.

### 2. The quote list would buy the wrong sizes

- **The leg row is circular.** Its 37.8 N·m is the brake torque our package assumes (`studies/faults/limits.py` 14). It is not a load.
- **Loads from the later page:** hip roll 46 N·m on one leg, knee 40 to 43 in a deep crouch, hip yaw 15.6.
- **Cobot size 80 at hip roll:** 4 × 15 = 60 N·m, 54 above 60 °C, 42 above 100 °C. 54 / 46 = 1.17, under even mayr's mild 1.25 rule. At 42 it slips.
- **Size 60 at the wrist is far too much.** 1.4 × 14 = 19.6 N·m for a 1.4 N·m load. Size 40 weighs 0.11 kg against 0.26. The extra 0.15 kg at each of two wrist joints adds 0.15 × 0.96 × 9.81 = 1.4 N·m at the shoulder.
- **Size 60 at hip yaw is short:** 19.6 / 15.6 = 1.26 cool and 1.13 above 60 °C. The later page picks size 70.
- **mayr has two ranges.** At size 80, Cobot gives 4 N·m and Lean 5.5 N·m, for 0.52 and 0.57 kg. The report compares only Cobot. Source: B.8981.EN p. 15 and mayr's servostop brochure, technical data tables. Maker's specification, high confidence.
- **Better question to mayr:** unit price and delivery for sizes 40, 60, 70, 80 and 90, in Lean and Cobot, for one piece and for a robot set. It costs nothing more and survives any later change of load.
- **Order nothing for the robot yet.** Only the one size 80 for the bench joint is on a parts list (`joint/outside/PARTS.md` 12), and buying waits for the owner.
- **Do not fit the $38.91 brake meanwhile.** Its closing time and hot torque are unknown.

### 3. The ban is not a cheaper way out

- **Motor:** the empty arm held straight out sideways needs (13.8 × 1.0965 + 0.41) / (14 × 0.0615) = 18 A. The n1 holds 13.8 A at best. The [newer heat sum](../followup/drive-heat-again.md) gives about 8 A standing still at 40 °C.
- **Brake:** a 7 N·m roll brake slips under that same empty arm. With friction helping it holds 7 × 1.0965 + 0.41 = 8.1 N·m. That is an arm raised at most 36° from hanging, or 24° with 1 kg.
- **So a rule against heavy sideways lifts would still let the empty arm sink.** Only a limit on the arm's angle would do, and it would give up most sideways reach.
- **New load on the supply:** each arm then has two heavy joints. Two can draw 77 A at an empty battery, and that branch wants a JJN-60 fuse and a 1.0 Ω clamp (`topics/SHORT.md` 7 and 113, `topics/PACKAGE.md`). Recheck the branch layout with this change. The report does not mention it.
- **Weight:** 1.67 − 0.83 = 0.84 kg more per arm, close to the shoulder.
- **Page to fix:** `RECOMMENDATION.md` 69 says "the two joints that lift the arm", while `ROBOTPACK.md` 181 says the two shoulder *pitch* joints. Write "pitch and roll on each side, four in all".

### 4. Leave the c1 out of the wrist

- **Nothing to stop.** `topics/PACKAGE.md` 24 puts an n1 on every other arm joint. The 9:1 c1 was this report's own idea.
- **The replacement idea fails the newer figure.** 25:1 needs 1.92 / (25 × 0.0273) = 2.8 A. A bare c1 with our 5 A limit holds 2.5 A at 40 °C, or 4.3 A only if the drive's heat margins are shortened.
- **What it brings:** a third drive type to set up in the arm, a 24 V converter that can fail alone, and a stack of two 5:1 stages that nobody has checked.
- **Cheaper change:** keep the n1 and fit the smaller mj5208 motor. That pair is already our simulated first joint (`topics/FIRSTJOINT.md`, "The first joint").
  - Hold at 14:1: 1.92 / (14 × 0.0273) = 5.0 A, below the 8 A above, which needs the n1 fan the plan already has.
  - Heat: 1.5 × 5.0² × 0.047 = 1.8 W, times 4.55 K/W is about 8 °C.
  - It needs no new supply rail, and it takes four joints off the motor nobody sells.
  - It keeps the report's motor saving, $104 to $424, and gives up the $280 on drives.
  - *Not checked:* peak torque, speed on an empty battery and the bad day. One light run of the package check would settle it.

### 5. Log the hours; the gate is already there

- `RECOMMENDATION.md` puts one bench joint at step 3 and says not to buy motors for a whole limb before it.
- I searched FIRSTJOINT, BENCHDAY, SCHEDULE and RECOMMENDATION for an instruction to record hours and found none. Add one line to the bench checklist: start, stop and what went wrong, for each step.
- **It does not change the choice of drive.** Fitting a joint takes the same time with a bought or a custom board.
- **It does touch the closed-actuator comparison.** The schedule allows 7 h from a bare motor and 4 h with a finished actuator: 3 h × 24 × $45 = $3,240 more in their favour, if your hours are priced. The reason for leaving them out was openness, so the advice stands.

### 6. Which missing part stops you first

1. **The 5:1 gear stage.** The bench joint's 15:1 is a 3:1 and a 5:1 stage (`PARTS.md` 11). The report's price page shows both out of stock in the US and in stock in Europe. Do not swap in 16:1 from two 4:1 stages: the saved prediction is for 15:1.
2. **The be8108.** It is first needed for the two-joint arm. Mark it "no source" in PACKAGE now, and pick its replacement before drawing the elbow. With the mj5208 at the wrists, 8 joints still need one, not 12.
3. **The contactor.** The bench uses a current-limited supply. The [contactor page](../followup/contactor-choice.md) keeps this family as the candidate and says to buy nothing yet. Add the end-of-life question to the ones it already has for the maker.

### The total

- The sums repeat: ($11,417 + $934 + $1,874) × 1.21 = $17,212, and ($12,595 + $3,154 + $1,874) × 1.21 = $21,324.
- **The brake line is a placeholder, not a range.** Its high case uses a 3 N·m brake on the heavy joints: 3 × 15 = 45 N·m cool, below the 46 at hip roll. A suitable set may cost more.
- Nobody should buy or refuse anything on this total. It supports the present advice and does not change it.

## What would change my mind

- **Finding 2:** real part masses that bring hip roll under 40 N·m.
- **Finding 3:** a robot whose arms never rise past about 30° sideways.
- **Finding 4:** a package check showing the mj5208 too weak at the wrist, plus a named, priced gear near 25:1.
