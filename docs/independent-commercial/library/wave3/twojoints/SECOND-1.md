# Second review 1: sources of "two joints at once"

**The cited sources say what [REPORT](REPORT.md) says they say. Four design numbers still need a correction, because a source we already hold gives a different value or a different condition.**

1. **The elbow end stop must not be sized for 27 N·m.** That sum uses the *smallest* torque the brake maker expects. The same data sheet allows 75 % more. By hand that means about 48 to 65 N·m, before shock.
2. **"Close the elbow brake too" works only with a size 60 elbow brake and the elbow drive left on.** The brake in our parts list (7 N·m) is too weak, and the elbow brake alone slips once the shoulder brake is stronger than its minimum.
3. **"16 to 25 rad/s²" holds only while lowering, and only if the elbow is not to lean on its end stop.** The conclusion that 100 is impossible stands, and is stronger than the report says.
4. **Spot and Digit do not show what a robot with a dead computer should do.** Both stop under control because something on board still controls them.

Written 2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Every figure for our arm is an estimate for a drawn arm.

## Verdicts

| No. | Change it asks for | Verdict | Own evidence |
|---|---|---|---|
| 1a | A shoulder fault closes the elbow brake too, elbow drive stays on | **Uphold with correction** | Sum repeated: 27.4 N·m against 17. Needs the size 60 brake, which PACKAGE line 28 does not list. See A |
| 1b | Elbow end stop as a loaded part, about 27 N·m plus shock | **Uphold with correction** | Right idea, wrong number: 60 N·m is the brake's lower limit. See A |
| 1c | Our 1.5 rad/s rule trips the elbow from 2.3 rad/s | **Uphold with correction** | The elbow's own limit is 2.0 rad/s, not 1.5. Trip from about 2.9 rad/s. The 3.7 for moteus is right. See B |
| 2 | Use 0.27 m (straight) and 0.37 m (60°) instead of one-joint distances | **Uphold** as estimates | Both sums repeated. Elbow range −2.4 to +0.05 rad is in `pack.py` line 54 |
| 3 | Plan arm stops at 16 to 25 rad/s² when straight, not 100 | **Uphold with correction** | 100 is in PACKAGE line 142 and `spec.py` `STOP_ACC`. 16 to 25 is for lowering only. See C |
| 4a | "Orders gone" gets its own state in drive and board | **Uphold** | 19.9, 22.9 and 33.4 ms, cut in 32 of 32: part-11-REVIEW lines 9 and 25. `joint.patch`: a time-out is not in `kHealthy` |
| 4b | Choose one time-out | **Uphold** | 20 ms (VIRTUALJOINT 22), 50 ms (PACKAGE 140), 30 ms (RECOVER 238). They cannot all act |
| 4c | Makers "stop under control first, then cut" as support for our rule | **Uphold with correction** | Both texts opened. They concern a robot that still balances. See D |
| 5 | Distance check with a margin that grows with speed: 59 mm and 0.29 m | **Uphold** | Dietrich 2012 text opened: 302 pairs, 0.3 to 0.4 ms, T7400 at 2.16 GHz. Both margins repeated |
| 6 | Treat whole-robot results as blind to self-hits | **Uphold** | `body.cpp` `collide`: balls against floor and boxes only. README line 62 says links do not touch |
| 7 | Gap shapes on paper first: 25 mm finger, 100 mm hand | **Uphold** | ISO 13854:1996 Table 1 opened. The 2017 preview shows body, head and leg only. See E |
| R1 | Run the three-joint arm first | **Uphold with correction** | Add shoulder brakes of 105 and 144 N·m and the 2.0 rad/s rule |
| R2 | Compare rules for a dead computer | **Uphold** | Marks to beat (3 and 2 of 80) are in ROBOTSTOP, table "rules" |
| R3 | Replay stored angles, "light if stored" | **Uphold with correction** | They are not stored. See F |

## Details

### A. The brake figure is a minimum, and a load on a neighbour needs the maximum

- **Source:** mayr B.8981.EN, 23/11/2023, page 15, held as `docs/datasheets/library/mayr-b.8981.en_23-11-2023.pdf`. Size 80: nominal 4 N·m. Note 1: tolerance +75 %. Note 3: the nominal value is a lower limit that is very likely reached.
- **Second source:** mayr B.8982.EN, same date and notes. Its size 80 has 5.5 N·m. Our [brake-sizes](../../followup/brake-sizes.md) picks this one for the shoulder.
- **What follows.** 60 N·m is right for "how far does the hand go". It is wrong for "how hard is the neighbour loaded".

Straight, level arm, lowering, elbow held. Slowing = (brake + 0.6 − 17.4) ÷ 0.989. Elbow load = 8.0 + 0.445 × slowing.

| Shoulder brake at the joint | Slowing, rad/s² | Load on elbow or end stop |
|---|---:|---:|
| 60 N·m (8981, minimum) | 43.7 | **27 N·m** |
| 82.5 (8982, minimum) | 66.4 | **38** |
| 105 (8981, +75 %) | 89.2 | **48** |
| 144 (8982, +75 %) | 129 | **65** |

- When raising, the sums give nearly the same: 27, 37, 47 and 65 N·m, now against bending.
- **What holds it when raising?** A size 60 elbow brake has 1.9 N·m in the 8982 series (26.6 at the joint) but only 1.4 in the 8981 series (19.6). The report does not say which. Neither holds 38 N·m alone.
- With the 17 N·m drive helping, the 8982 size holds (26.6 + 17 + 0.4) ÷ 0.9035 = 49 N·m. That covers 48, not 65. **So leaving the drive on is a condition, not a bonus.**
- With the listed 7 N·m brake and the drive it is 27 N·m: no margin at all.
- **Confidence:** high for the data sheet, medium for the loads (drawn masses, no gear spring).

### B. The elbow has its own speed limit

- **Source:** `studies/watcher/results/limits.json`. Arm limits for "fast": 1.2, 2.0 and 2.5 rad/s, for shoulder, elbow and wrist. The 1.5 belongs to the heavy joint. `studies/robotpack/pack.py`, `watch_cfg`, gives every n1 joint the elbow's 2.0.
- **Sum:** 2.0 ÷ 101 = 20 ms. 119 × 0.020 + 0.5 = **2.9 rad/s**, not 2.3.
- The conclusion stays: one fault can look like two. It needs a slightly faster arm.
- moteus: 6 motor turns/s × 2π ÷ 14 = 2.7 rad/s, so 27 ms and 3.7 rad/s. Repeated and right (`spec.py` `ERR`; `bldc_servo_control.h`, check on `fault_velocity_error`).

### C. The planned stop depends on direction

- **Lowering:** (17 + 0.4 − 7.3) ÷ 0.402 = 25 rad/s², and 16 with both joints. Right.
- **But finding 1 says the end stop carries this same load** in a forward reach. So 16 to 25 is the limit for a stop that does not lean on the end stop, or for a pose where the elbow can open. The report should say which it means.
- **Raising:** gravity helps. (17 + 0.4 + 7.3) ÷ 0.402 = 61 rad/s², and 24.7 ÷ 0.645 = 38 with both joints.
- **A stronger reason against 100, already on our pages:** the *shoulder* cannot do it either. [true-arm](../../followup/true-arm.md), "The planned stop is the least certain", gives 54 rad/s² at our 60 A limit.

### D. Spot and Digit still have a brain when they stop

- **Spot:** in [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto) the time-outs belong to a check-in with a separate stop endpoint. After `timeout` the robot tries to reach a safe state, then loses power. After `cut_power_timeout` it loses power at once, in any state.
- **Digit:** the [maker's article](https://agilityrobotics.com/content/built-for-the-real-world) (22 June 2026) says a controlled stop comes before power is fully cut, also when communication with the robot is lost. Vendor claim, no times.
- **What they support:** the order "controlled stop, then cut", and a hard second time limit.
- **What they do not support:** that joints alone can do it. In our case the balancing computer itself is silent. Neither text covers that. Both were read through a page converter.
- **Our own run figures are quoted correctly:** 3, 2, 45 and 8, 11, 56 (ROBOTSTOP, table "rules"); 9 and 12 of 12 (RECOVER, "Lost leg bus"). In the ROBOTSTOP runs a living computer gave the "hold" order, and one joint was broken.

### E. Gaps and force

- Table 1 of the 1996 edition, read as text: finger 25, toes 50, hand, wrist and fist 100, arm 120, foot 120, leg 180, head 300, body 500 mm.
- The 2017 edition replaced it. Its public preview stops after the leg row, so **the finger and hand rows of the current edition are unverified**.
- The 140 N comes from DGUV FB HM-080, Table A.2, through our [numbers](../../standards/numbers.md) page. That original was not opened again here.
- 400 N and 100 N follow from `KP` (400 and 100 N·m/rad) × 0.10 rad ÷ 0.10 m. Right. The 100 N at the elbow is under 140 N there. It passes 140 N inside 0.07 m.

### F. Card R3 is not light

- `studies/robotstop/results/final-confirmation.json` lists its columns: scores, joint, moment and task. **There are no joint angles.** None of its 27 columns is a time series.
- So R3 needs the runs repeated with the recorder on. That is a **heavy** card. Only this study was checked, not stepping or robotpack.

## Other sources opened

| Source | Result |
|---|---|
| KUKA KR AGILUS sixx V12, 4.10.1, p. 50 | As reported. No size given |
| Doosan 3.5.0, measurement methods | As reported (page converter) |
| ABB CRB 1300, p. 67 | As reported (page converter). It is document 3HAC083113-001, revision C |
| Dietz and Verl, section IV | As reported: axis 3 halts, then breaks away again. Simulated |
| Täubig 2011, figures 8 and 9, Table I | As reported: 27 to 41 mm is simulated, figure 8 is the real robot |
| arXiv 2511.10448, section 3.4 | As reported: 1 failure by self-hit in 20, unnoticed |

**No contrary source was found in what we opened.** One web search was made, for the brake tolerance. We did not search for newer papers on arm coupling.

## Not checked

- The real masses, the gear spring and the shock at the end stop.
- The 17 N·m of the be8108 at 20 A beyond our own page FALSESTOP line 42.
- The Agility article and the Spot file in their raw text.
- `joint/host.py`, which finding 3 names. Only the pages about it were read.
