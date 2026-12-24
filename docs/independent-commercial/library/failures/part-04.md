# The spring brake: our cases cover a dead brake, but not one that slowly cooks, sits on the wrong plug, or lets go only in a hard stop

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Joint numbers are our simulation or estimates.

## Verdict

- **A broken coil wire is the harmless kind.** The brake closes, and the board sees the missing current within 1 ms in simulation.
- **Lost friction is the dangerous kind, and nobody sees it while the robot works.** Coil current looks normal. Only a hard push against the closed brake shows it. That start test is on paper, and the virtual joint does not play it.
- **10 of the 97 simulated faults break the brake directly:** 6 single ones and 4 pairs. All concern one joint and break suddenly.
- **Seven failures are missing.** The worst is a brake that rubs, heats up and loses its grip. It happened in a lift with the same kind of brake.
- **The cheapest improvements are rules and tests, not parts.** See [what to change](#what-to-change). Nothing here argues for a custom motor drive.

## Words

- **Coil:** the magnet that holds the brake open. 24 V opens it, then an average of 8 V holds it.
- **Armature plate:** the steel plate the coil pulls. Springs push it back.
- **Drop-out:** the plate falls back, so the brake closes, although nobody ordered it.
- **Dragging:** the brake should be open but rubs.
- **Rotor disk:** the turning part, screwed to the motor shaft.
- **Plus and minus switch:** two transistors in line with the coil. Either one can close the brake.
- **Clamp and diode:** two ways for the coil current to die. The 68 V clamp is fast (24 to 32 ms to grip). The diode is slow (90 to 108 ms).
- **Pause:** the board closes the brake, waits 45 ms, then tells the drive to let go.

## How it fails today

"Seen by" means the paper design as simulated, unless it says otherwise. "Start test" means [STOPBOARD](../../topics/STOPBOARD.md)'s list, which has not been run on the virtual joint.

| # | Failure | How it starts | Who notices, how fast | What the arm or robot does | One of the 97? |
|---|---|---|---|---|---|
| 1 | No friction | Oil, grease or water: the torque "is lost" (S1 p. 13) | Nobody until a stop. Then the watcher, about 146 ms after the fault (96 ms after the stop order), too late. Start test if it pushes hard | Falls when the drive lets go. 0 of 16 stopped | Yes: *brake does not grip*, and *frozen, brake does not grip* |
| 2 | Weak brake | Wear, age, heat (-30 % above 100 °C), idle lining (S1 pp. 13, 15, 25) | The watcher in 3 of 16 | Longer stop. 15 of 16 stopped | Yes: *brake weak*, 20 to 50 % left |
| 3 | **Drags, heats, fades** | Weak holding voltage, hot coil, tilted mounting, screws too long (S1 pp. 19, 23; S2) | **Nobody.** The path error is about 6 mm by hand, under the 40 mm limit | Works normally for a while, then may not hold at the next stop | **No** |
| 4 | Never opens | Worn lining, wrong voltage, broken coil, ice, disk stuck after damp storage (S1 pp. 13, 28) | Watcher in 9 of 16, after about 0.6 s. Six went unnoticed | Drive pushes against the brake | Yes: *brake never opened* |
| 5 | **Shuts in motion, current normal** | Short dip of the 24 V rail; too-long screws, which mayr links to drop-out (S1 p. 23) | Only the path rule, after 40 mm at the hand. At standstill nobody | Hard stop of one joint. The arm stays up | **No.** The nearest case has zero current |
| 6 | Coil wire breaks | Bending, loose plug. The leads are 0.25 mm², smallest bend 6 diameters (S1 p. 11) | Watcher, 0.3 ms | Arm stops, held | Yes: *brake closes by itself* |
| 7 | **Minus wire rubs through to the frame** | Same cable, worn insulation | Watcher, by hand under 1 ms: the current bypasses its resistor | Brake closes *slowly*, but the drive lets go after 45 ms. The arm drops for a moment | **No.** Close to *minus switch stuck on* |
| 8 | Minus switch stuck on | Transistor fails short. An open clamp may cause it | Watcher in 6 of 16. Otherwise the next start test | Slow grip. At top speed with a frozen drive: 258 mm middle, 324 mm worst | Yes, alone and with *frozen* |
| 9 | Plus switch stuck on | Same | Watcher, 34 ms: too much current | Stops well | Yes, alone and with *frozen* |
| 10 | **Two brake plugs swapped** | Assembly or repair. 24 equal plugs | Nobody in normal work, because all brakes open and close together | The wrong joint brakes, the faulty one falls | **No** |
| 11 | **Rotor disk slips on the shaft** | Screws lose tension (S1 p. 23). Similar: a scanner's brake hub recall (S5) | Nobody. A slow push at 1.5 N·m can pass | Holds at rest, lets go in a hard stop | **No** |
| 12 | Grip depends on shaft angle | Shaft slightly off centre (S6) | Nobody, if the test uses one angle | Holds here, slips there | **No.** *Brake weak* is the same at every angle |
| 13 | **All brakes of one board shut** | Shared 24 V rail or board power lost | Board or timers | Four joints lock, or go limp for 24 to 32 ms | Only for one joint: *stop board loses power* |
| 14 | **Brake field disturbs the motor angle sensor** | Brake close to a magnetic encoder (S4) | Drive's error check, if large | Less torque, or a false stop, each time the brake switches | **No.** *Motor angle sensor slipped* is close, but not tied to the brake |
| 15 | Gear or coupling breaks | Overload. A strong brake puts up to 105 N·m on the gear | Watcher | Falls. The brake is on the wrong side | Yes: *gear slips*, *coupling broken* |
| 16 | Motor removed for service | The brake leaves with it. One death, theatre seats ([accidents](../standards/accidents.md), F5) | Nobody | Falls | Cannot be simulated. Needs a stand and a rule |

The fourth pair is *drive supply wire cut, brake weak*: 12 of 16 stopped, up to 310 mm beyond a healthy stop. Simulated values come from [the full table](../../../../independent/commercial/joint/cases/results/level1-confirmation.md) and [VIRTUALJOINT](../../topics/VIRTUALJOINT.md).

## What the list misses, ranked

**The scores are our judgement.** Harm and likelihood run from 1 to 5. We found no published failure rate for small robot brakes, after a few web searches today and those listed in [detect](../brakes/detect.md).

| Rank | Failure | Harm | Likelihood | Product |
|---:|---|---:|---:|---:|
| 1 | Drags, heats, fades | 5 | 3 | 15 |
| 2 | Two brake plugs swapped | 4 | 3 | 12 |
| 3 | Rotor disk slips, or grip depends on angle | 5 | 2 | 10 |
| 4 | Minus wire touches the frame | 3 | 3 | 9 |
| 5 | All brakes of one board shut | 4 | 2 | 8 |
| 6 | Shuts in motion with normal current | 3 | 2 | 6 |
| 7 | Brake field disturbs the angle sensor | 2 | 2 | 4 |

### Numbers used in the hand sums

- Load 17.3 N·m, or 17.3 / 15 = 1.15 N·m at the motor. Turning mass 0.308 kg·m². Position stiffness 400 N·m/rad (`joint/outside/data.py`).
- Free fall from level: 17.3 / 0.308 = 56 rad/s², so angle = 28 t².
- A 4 N·m brake gives 60 N·m at the joint. It slows the fall at (60 - 17.3) / 0.308 = 139 rad/s².
- Whole drop from rest = 28 t² × (1 + 56/139) = **39.5 t²** rad, with t the free time in seconds. Times 0.4 m gives the hand.
- Gear friction, play and the gradual rise of the brake torque are left out.

### 1. The brake drags, heats up and fades

**Proposed fault:** `brake drags`, value 0.1 of its torque (spread 0.05 to 0.3) while the coil is on. A second case adds what is left when hot: share 0.25 (0.2 to 0.3), then a planned stop.

**Expected by hand**
- Drag at 0.1: 0.4 N·m at the motor, 6 N·m at the joint.
- Extra current: 0.4 / 0.083 = 4.8 A.
- Extra path error: 6 / 400 = 0.015 rad, 6 mm. The limit is 0.10 rad, so **no rule fires**.
- The path rule needs about 0.10 × 400 = 40 N·m, or 67 % of a 4 N·m brake.
- Heat at 2 rad/s: 6 × 2 = 12 W. The 0.52 kg brake stores about 240 J/K if it is all steel (460 J/kg·K, textbook value). That is 3 °C a minute with no cooling. The lining itself gets hotter.
- Second case: 0.25 × 60 = 15 N·m, less than 17.3. The weakest machines sink. Brakes above about 4.6 N·m hold, as does one helped by gear friction.

**Would change our minds:** any board rule fires at 0.1.

### 2. Two brake plugs swapped

**Proposed fault:** `wrong plug`, for joints A and B. A's order drives B's coil and the reverse. Play it on one board, then across two boards. Order a planned stop of A while B stands still.

**Expected by hand, same board**
- B's brake closes. A's stays open. After 45 ms the board tells drive A to let go, and A falls.
- The rule "still moves after the stop" starts at 60 ms and allows 0.05 rad more. A has already fallen 28 × 0.015² = 0.006 rad by then. It reaches 0.056 rad after √(0.056 / 28) = 45 ms of falling.
- Reset follows, then the supply cut 8 to 10 ms later. The cut closes every brake on that branch, so A's too.
- It grips 24 to 32 ms later. Free time: 45 + 8 to 10 + 24 to 32 = 77 to 87 ms.
- Drop: 39.5 × 0.077² to 0.087² = 0.23 to 0.30 rad, **94 to 120 mm** at the hand.

**Expected on two boards:** A's own board never reaches A's brake. The arm falls to its end, as in *brake does not grip*.

**Would change our minds:** the start test already opens one brake at a time and checks that *this* joint, and no other, can move. STOPBOARD asks for a small motion, but does not say one brake at a time during that check.

### 3. The disk slips only in a hard stop

**Proposed fault:** `brake lets go above`, value 2 N·m at the motor (1.6 to 3.5). Once passed, 0.2 of the torque is left. A second kind: torque times 0.6 + 0.4 × cos(motor angle).

**Expected by hand**
- Arm at rest: the brake needs 1.15 N·m. Below 2, so it **holds and nobody notices**.
- Push test at 1.5 N·m: passes.
- Emergency stop from speed: the lining asks the disk for at least 4 N·m. Above 2, so the disk slips. Then 0.2 × 60 = 12 N·m is left against 17.3. The arm falls.
- Second kind: the weakest angle gives 0.2 × 4 = 0.8 N·m, below 1.15. The arm slips until the shaft reaches a better angle, or it runs through.

**Would change our minds:** the disk screws can be shown to carry 7 N·m (the brake's upper value) with a margin. That sum has not been made.

### 4. The minus wire touches the frame

**Proposed fault:** `minus grounded`: the coil's minus end goes to ground and the current reading becomes zero. No stop is ordered.

**Expected by hand**
- The watcher reads under 0.4 A and closes the brake. Only the plus switch still works, so the current dies through the diode: 90 to 108 ms to grip.
- The drive lets go at 45 ms. Free time: 45 to 63 ms.
- Drop: 39.5 × 0.045² to 0.063² = 0.080 to 0.157 rad, **32 to 63 mm** from rest. More when moving down. Less in practice, because the brake begins to bite before 90 ms.
- If the frame is not tied to the board's ground, nothing happens until a second fault.

**Cheap cure:** after "no brake current", if the drive's pulses are healthy, wait about 110 ms instead of 45. Then the expected drop is near 0.

### 5. All brakes of one board shut together

**Proposed fault, whole robot:** (a) 24 V lost on one of six boards, drives alive; (b) that board loses all power. Play both while standing and while stepping.

**Expected by hand**
- (a) The coils drop out within tens of milliseconds and four joints lock. The arm model shows little. The robot is the question.
- (b) Reset and cut come together. Four joints are limp for 24 to 32 ms. Each drops 39.5 × 0.024² to 0.032² = 0.023 to 0.040 rad.
- For scale: with **all** joints braked while stepping, 45 of 76 simulated robots fell ([ROBOTSTOP](../../topics/ROBOTSTOP.md)). With four joints it is unknown.

### 6. The brake shuts in motion and the current looks healthy

**Why it can happen:** the 8 V holds an open brake but cannot open a closed one. mayr lists missing 24 V opening as misuse (S1 p. 19). So a short dip can close the brake for good while the current comes back.

**Proposed fault:** `drops out`: full grip from t0, current reading stays 0.84 A. Also tie the 24 V rail to the battery. Today the board model always reads 24.0 V, even in *battery sags*.

**Expected by hand**
- Our guess for the drop-out current is 0.25 to 0.59 A. The board's limit is 0.4 A.
- Coil time constant: 0.43 to 1.35 H / 9.55 Ω = 45 to 141 ms. Both inductances are estimates.
- With the rail at zero, the current falls from 0.84 to 0.59 A in 14 to 45 ms, and to 0.4 A in 29 to 91 ms. **A dip between those times shuts the brake unseen.**
- A slower sag does the same. Holding voltage is a third of the rail, so 0.40 to 0.59 A means a rail of 11.5 to 17 V.
- The joint stops. The path rule fires at 0.10 rad: about 0.1 s at 1 rad/s, 1 s at 0.1 rad/s.
- The strongest push, 60 A × 0.083 = 5 N·m, can drag a 4 N·m brake along when gravity helps. At 2 rad/s that is 60 × 2 = 120 W. mayr's 200 J limit is passed in 1.7 s.

### 7. The brake's field moves the angle reading

**Source:** a patent says a spring brake's field can exceed the encoder's useful field 300 times (S4). It concerns bigger brakes and another sensor. For ours it is unverified.

**Proposed fault:** `enc_jump` tied to the coil: 1°, 3° and 4.5° at the motor, present only while the coil is on, or only while it is off.

**Expected by hand:** the motor has 20 magnet pairs, so the electrical error is 20 times larger. Torque is multiplied by its cosine.
- 1° gives 20°: 6 % less torque. Harmless.
- 3° gives 60°: half the torque. Holding needs 28 A instead of 14.
- 4.5° gives 90°: no torque. The drive's check or the path rule must stop it.

## What to change

1. **Before the first move and once a shift:** open one brake at a time and check that only that joint moves. This finds plugs, stuck brakes and heavy drag. *Rule only.*
2. **Compare the current of a slow move with the value saved when new.** A drag of 0.4 N·m is 4.8 A. *Rule only.*
3. **Push to 1.5 N·m at several shaft angles,** and more rarely to 3.2 N·m. The second value covers more of failure 3, but not a disk that slips between 3.2 and 7 N·m. See [torque](../brakes/torque.md).
4. **Watch the 24 V rail for "too low" while running.** Today it is checked only for "too high" (`studies/stopspec/walk.py`, `rules`). After a dip, treat the brakes as closed.
5. **Wait 110 ms after "no brake current"** with a healthy drive (rank 4).
6. **Label or key the brake plugs.** Costs a few minutes a joint.
7. **Let the drive stop the arm first in a planned stop.** Then the brake only has to hold, which helps with failure 3.

## A correction for another page

[accidents](../standards/accidents.md) F15 says that a word search found nothing about thread locker in mayr's text. S1 p. 23 does cover it. **Liquid thread locker is forbidden on the rotor disk,** because it can reach the lining. mayr recommends screws with a locking coating.

## Sources

| | Source | Used for | Type, confidence |
|---|---|---|---|
| S1 | mayr B.8981.EN, 23/11/2023, pp. 11, 13, 15, 16, 18 to 25, 28. [Maker](https://www.mayr.com). Project copy read as text | Failure causes, times, limits | Maker's specification, high |
| S2 | Japan's transport ministry, Kobe lift accident, pp. 6 to 13. [Report](https://www.mlit.go.jp/report/press/content/001479933.pdf). Read in Japanese | 56 V instead of 70 V; coil pull about 1968 N against 2169 N of spring; grip estimated at 20 to 30 %; gap grew from 0.3 to 0.6 mm; 11 of 108 sister lifts out of range | Measured, plus the panel's estimate. High for the lift, medium for ours |
| S3 | Kendrion fault tables: [High Torque BA 86 611..P00](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating_instructions-high_torque_line-BA_86_611..P00.pdf) p. 42, INTORQ BFK458 pp. 74 and 75 | Same causes: gap, wiring, shorted turns, oil, leftover voltage | Maker's specification. High, but other brakes |
| S4 | [US 11,333,527](https://patents.google.com/patent/US11333527B2/en), read through a web tool | Brake field against encoder | Vendor claim, low for ours |
| S5 | US recalls [Z-1669-2011](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-1669-2011%22) (5,700 brake hubs) and [Z-0979-2015](https://api.fda.gov/device/recall.json?search=product_res_number:%22Z-0979-2015%22) (500 units, wrong assembly of motor and brake) | Wrong brake assembly and a bad brake hub do happen (failures 10, 11). Not swapped plugs | Regulator's record. High that it exists, low as a rate |
| S6 | [US 10,286,552](https://patents.google.com/patent/US10286552B2/en), read through a web tool | Grip depends on shaft angle | Vendor claim, medium |
| S7 | ABB CRB 15000 manual, [collapse at power-off](https://www.manualslib.com/manual/2197785/Abb-Crb-15000.html?page=613) | A robot maker names two causes: bad brake, bad brake supply | Maker's instruction, high |

**Not found:** a published case of swapped brake plugs, of a chafed brake wire in a robot, or of vibration shaking a brake shut. Those three rest on our reading of the design.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| A. Does any rule see a dragging brake? | Rank 1 | Add `brake drags`, 0.05 to 0.7, to the virtual joint | Nothing below about 0.67 | A rule fires at 0.1 | Heavy, 1 |
| B. How far does the arm drop with swapped plugs? | Rank 2 | Two joints, one board, then two | 94 to 120 mm; then a full fall | Under 25 mm | Heavy, 1 |
| C. Does a longer wait cure the grounded wire? | Rank 4 | `minus grounded` with 45 and 110 ms | 32 to 63 mm, then about 0 | Still over 25 mm at 110 ms | Heavy, 2 |
| D. At what current does the brake drop out? | Decides the 0.4 A limit | Bench, brake alone: lower the current slowly, cool and warm, also while tapping it | 0.25 to 0.59 A | Above 0.6 A: raise the holding voltage | Hardware, 1 |
| E. Does the brake move the angle reading? | Rank 7 | Bench: shaft locked, switch the coil, read the angle | Unknown | Over 1° | Hardware, 2 |
