# Review of the brake page: the list is good, but the best cure was left out and three failures are missing

2026-12-23. This attacks [part-04](part-04.md). Reading and hand sums only. Nothing was run, built or measured. Joint numbers are our simulation or estimates.

## Verdict

- **The count is right.** 10 of the 97 cases break the brake: 6 single, 4 pairs. The quoted results match [the full table](../../../../independent/commercial/joint/cases/results/level1-confirmation.md).
- **The best cure is missing.** The *careful handover* lowers the drive's torque slowly and lets go only if the arm stays. It is already simulated in [HOLDARM](../../topics/HOLDARM.md). With a brake that does not grip, the arm fell on 5 of 20 machines instead of 18 of 20. It costs only software.
- **One "not covered" is nearly covered.** *Shuts in motion, current normal* needs no new code, only a new start time.
- **The swapped-plug case would show nothing if played as ordered.** Our simulated board closes *every* brake at a planned stop.
- **Three failures were missed:** a minus wire that rubs through only partly, a stop while the brake is still opening, and shorted turns in the coil.

## Corrections

| Part-04 says | Correct | Evidence |
|---|---|---|
| Row 5: the nearest case has zero current | *Brake never opened* is nearer. The brake grips fully and the reading stays at 0.84 A. It is only ever planted at time 0 | Code reading, high: `outside/brake.py` `does_not_open`, `cases/faults.py` |
| Swapped plugs: "order a planned stop of A while B stands still" | `boards.py` gives a planned stop to all its joints, so both brakes close and nothing falls. Use a **pause** of joint A alone, for example *health wire broken* with no stop ordered | Code reading, high: `boards.py`, `think`, `stop_asked` |
| Swapped plugs: 94 to 120 mm | The sum holds for a pause. A **frozen** drive A is milder: 17 to 27 mm ([sum](#sums)) | Estimate, medium |
| Row 3: nobody sees a dragging brake | True for the stop rules. But the board also compares the force sensor with the motor torque. That advice may appear at a drag of about 0.08 to 0.33 when lifting. It stops nothing today | Code reading and estimate, medium |
| Row 7 is not covered | It is not among the 97. STOPBOARD's paper walk does have it: brake minus to ground, "weaker, at once" | Our logic model, high |
| Row 14, and rank 7, are not covered | The error **sizes** are. *Motor angle sensor slipped* draws 1.1° to 9° at the motor: 13 of 16 stopped, 2 missed, 1 no effect. Only the link to the coil is new | Our simulation, high |
| Row 13: four joints on one board | Not for the 17.3 N·m joint. STOPBOARD puts 2 heavy joints on a branch, 4 arm joints, 8 finger joints | Design page, high |
| Row 13: compare with 45 of 76 falls | That is every joint braked. A cut of one whole leg is closer: 22 of 76 fell under the foot-down rule ([ROBOTSTOP](../../topics/ROBOTSTOP.md)) | Our simulation, medium: still not the same event |
| Failure 6: a slow battery sag shuts the brake unseen at a 11.5 to 17 V rail | For a **battery** sag the board acts first. It closes the brakes when the branch falls below 20 V. The gap is a fault of the 24 V rail alone | Code reading, high: `walk.py`, `rules` |
| Disk screws: "that sum has not been made" | Made below. Tight screws carry about 22 N·m, three times what the brake can ask | Estimate, medium |
| Push to 1.5 N·m | Say **net torque at the brake, with the arm hanging or resting**. With a level arm, 1.5 N·m upwards leaves only 0.35 N·m on the brake | [SECOND-3](../brakes/SECOND-3.md), high |
| Wait 110 ms after "no brake current" | Better: send this pause through the handover, which already waits 180 ms and then watches the arm. Today it serves ordered stops only | Design reading, medium |

**Confirmed:** mayr forbids liquid thread locker on the rotor disk (B.8981.EN, issue 23/11/2023, p. 23). The issue of 15/11/2022, also in our folder, does not say so. That may be why [accidents](../standards/accidents.md) missed it.

**For [part-03](part-03.md):** it gives M4 screws at 2.6 N·m for the brake disk. The 2023 issue says item 12: M3 at 1.1 N·m (pp. 16 and 24). The 2022 issue names item 11, but the 3.4 mm holes do not fit M4.

**Not checked again:** the Japanese lift report, the patents, the recalls and Kendrion's tables.

## Who notices: checked against the board's rules

| Failure | Rule in the code | Result |
|---|---|---|
| Broken coil wire | Below 0.4 A: close | Right |
| Plus switch stuck | Above 1.45 A: close | Right |
| Minus switch stuck | None while running | Right: next start, or the slow stop itself |
| 24 V rail too low | Only "above 28 V" exists. The joint model feeds a fixed 24.0 V | Right. A fully dead rail is still seen through the current |
| Weak or slipping brake | Joint moves 0.05 rad after a stop | Right, and late. The handover sees it before the drive lets go |

## Missed failures

**1. The minus wire rubs through, but badly.** This is worse than the clean short in part-04.
- The current splits between the frame and the board's own path. That path is transistor Q6, at most 0.122 Ω, plus a small resistor of unstated value.
- The reading falls below 0.4 A only if the frame contact is under 0.4 / 0.44 = 0.91 times that path. Without the resistor that is 0.11 Ω.
- At 1 Ω the board reads 0.84 × 1 / 1.122 = 0.75 A. **It sees nothing.**
- The next stop is then slow, like *minus switch stuck on*: 16 / 102 mm (middle / worst) after a planned stop.
- The start test can miss it too. With Q6 open its resistor reads zero, while the coil is still fed through the frame.
- *Cure:* measure the coil's voltage, or repeat the push test with only Q6 open.
- Confidence: medium. The contact resistance is a guess.

**2. A stop while the brake is still opening.**
- STOPBOARD gives 33 to 64 ms to grip then, instead of 24 to 32. The coil needs about 0.6 s to settle.
- The virtual joint skips this. It treats the coil as settled from the start (`squeezed=True`).
- A drive that freezes in this window drops the arm for up to 64 - 4 = 60 ms: 39.5 × 0.060² = 0.14 rad, or **57 mm**. A settled brake gives about 13 mm.
- "No motion for 0.6 s" does not help, because a loaded arm falls anyway.
- Confidence: medium. The coil's inductance is an estimate.

**3. Shorted turns in the coil.** Part-04 names them under Kendrion but gives them no row.
- The board objects only above 1.45 A, so above 8 V / 5.5 Ω. The healthy coil has 9.55 Ω. **Up to 42 % of the turns could be shorted unseen.**
- A shorted turn also tends to keep the magnet alive after switch-off, so the brake may grip late. How late is unverified.
- *Cure:* save each brake's current when new, and compare it with coil heat counted in.

**A related limit: the hot coil.** Copper gains about 0.39 % resistance per degree (textbook value). A coil 100 °C warmer carries 0.84 / 1.39 = 0.60 A. Part-04's highest guess for drop-out is 0.59 A. **At that guess a hot brake has no margin.** Bench card D should be done hot.

## Sums

**Frozen drive, two plugs swapped on one board**
- The drive is reset about 4 ms after the fault. Brake A has not been released, because its order went to B.
- The joint still moves 9 ms after the reset, so the board cuts the branch. It then closes all brakes, A's too.
- Free time: 9 + 24 to 32 = 33 to 41 ms.
- Drop: 39.5 × 0.033² to 0.041² = 0.043 to 0.066 rad, times 0.4 m = 17 to 27 mm.
- With correct plugs: 20 to 29 ms, or 6 to 13 mm. The simulation gives 9.2 / 17 mm, so the method is fair.

**Rotor disk screws, size 80**
- Six M3 screws at 1.1 N·m on a 40 mm circle (mayr 2023, pp. 16, 17, 24).
- Squeeze per screw: 1.1 / (0.2 × 0.003 m) = 1,830 N. The 0.2 is a textbook thread friction factor.
- Slip torque with friction 0.1: 6 × 1,830 × 0.1 × 0.020 m = 22 N·m. The brake can ask 7 N·m.
- To slip at 2 N·m, as part-04 proposes, the screws must have lost 91 % of their squeeze. **So this is a loose-screw failure, not a design weakness.** Lower its likelihood from 2 to 1 if the screws are coated and marked.

**When the force advice would see drag**
- The rule while moving: difference above 1.5 + 9 + 0.3 × motor torque, for 50 ms.
- Drag of share *d* on a 60 N·m brake adds 0.7 × 60 × *d* = 42 *d* to the left side, net.
- The worst healthy machine already uses 7.2 of 10.5: 3.3 / 42 = 0.08.
- A machine with middle friction, 2.66 N·m, sits at -3.3: 13.8 / 42 = 0.33.

**A doubt about rank 1.** At a mean speed of 0.5 rad/s, a drag of 0.1 makes 3 W. The coil itself makes 6.7 W. mayr's own table loses only 30 % at 100 to 120 °C. The drop to 25 % comes from a lift. So a light drag may never cook the brake. Keep the case, but call its likelihood unknown.

## Ranking after review

| Rank | Failure | Change |
|---:|---|---|
| 1 | Minus wire rubs through, partly or fully | Up from 4: partly, it is invisible |
| 2 | Drags, heats, fades | Down one: likelihood unknown |
| 3 | Two brake plugs swapped | Down one: a one-minute start check finds it |
| 4 | Stop while opening | New |
| 5 | Brakes of one board shut together | Same |
| 6 | Shuts in motion, current normal | Same |
| 7 | Shorted turns | New, bench first |
| 8 | Disk slips | Down from 3: needs nearly loose screws |

The order is our judgement. No failure rates were found by either page.

## Final short list to simulate

All are heavy-queue jobs on the virtual joint, 16 machines each, unless noted. **Play ordered stops with the old board and with the handover.**

| # | Case | How to plant it | Expected by hand | Would change our minds | Priority |
|---:|---|---|---|---|---:|
| 1 | **Minus wire to the frame, no stop ordered** | New kind: like `minus_stuck_on`, but the current reads 0 | 45 ms pause: 32 to 63 mm from rest, probably less, since the brake bites early. With 110 ms or the handover: about 0 | Over 25 mm with the longer wait | 1 |
| 2 | **Drag** | No new kind: `does_not_open` together with `weak` at 0.1, 0.25 and 0.4. Record the advice list | No stop rule fires. Advice at 0.4 on most machines, at 0.1 on few | A stop rule fires at 0.1, or no advice at 0.4 | 1 |
| 3 | **Drive freezes while the brake opens** | `squeezed=False` for brake and board. Freeze 0.15 s after opening starts | Up to 57 mm | Under 25 mm | 1 |
| 4 | **Plugs swapped** | Two joints, coil orders crossed. (a) *health wire broken* on A with no stop ordered, (b) *drive program frozen* | (a) 94 to 120 mm, (b) 17 to 27 mm | (a) under 25 mm | 2 |
| 5 | **Brake shuts in motion** | No new kind: `does_not_open` at the drawn moment | Joint stops. Path rule after 40 mm. Arm held | The arm falls, or nobody notices in motion | 2 |
| 6 | **Two or four joints lock while stepping** | Whole-robot model, joints of one board | Unknown | As many falls as the whole-leg cut, 22 of 76: then split a leg over two boards | 2 |

**A limit of case 2:** one share sets both the drag and the later grip. It answers "who notices", not "does it hold later". By hand, below 17.3 / 60 = 0.29 of a 4 N·m brake the arm sinks.

**Leave out of the simulation**
- *Disk slips* and *grip depends on angle:* the hand sum already says the arm falls. Mark the screws and push at several angles instead.
- *Brake field and angle sensor:* the error sizes are played. Only a bench can give the real one.
- *Partly rubbed wire:* once hidden, it is the existing case *minus switch stuck on*.
- *Shorted turns:* measure the grip time on a bench first.

## Do first, without any simulation

1. Use the handover for every ordered stop, and study it for pauses with a healthy drive.
2. At each start, open one brake at a time and check that only this joint moves. STOPBOARD already opens them one at a time, but does not ask for the check.
3. Push against each brake with only Q5 open, then with only Q6 open.
4. Add a "24 V rail too low" rule.
5. Show the force advice to the operator. It may be the only early sign of a dragging brake.

## What this review does not show

- It read the model's code. It did not run it.
- Contact resistance, drop-out current, coil inductance and drag heating are guesses until a bench test.
- It covers one brake type, mayr 8981 size 80.
