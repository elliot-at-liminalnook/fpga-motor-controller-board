# Second review 3 of 3, "two joints at once": does each change help a builder?

**Answer.** Keep one brake rule, one free drawing rule and one later software check. Reject the slower planned stop as written: alone it makes the arm travel further. Do not program an "orders gone" state yet.

*2026-12-23. Lens: consequence. Each finding is assumed true. The question is whether its change cures it, what it breaks, and whether we already have it. Reading and hand sums only: nothing was run, built or measured. Our figures are estimates from a drawn arm, or our simulation. I did not read the other SECOND files. I did not open the outside papers again.*

**Words.** *Planned stop:* the board closes the brake while the healthy drive slows the joint. *Limp:* drive off, brake not gripping yet. *Permission:* the drive lets go 20 ms after the last order. *Branch:* one supply cable with one switch, feeding a few drives.

| No. | Change | Verdict | My evidence |
|---|---|---|---|
| 1a | A shoulder fault also closes the elbow brake; the elbow drive stays on | **Uphold with correction** | It cures the gap when both hold together. It must be a planned stop of the elbow, and the drive may not hand over after 45 ms. Needs the size 60 brake and a supply branch apart from the shoulder's |
| 1b | Design the elbow end stop for about 27 N·m plus shock | **Not upheld** | Our rule already asks for more: motion plus motor push, times 1.2. By hand about 100 N·m at the elbow. 27 invites a part that is too weak |
| 2 | Use 0.27 and 0.37 m for the arm | **Not upheld as a design change** | The rule is already "nobody within reach". CONFLICTS row 21 already removes the old padding advice. Use the numbers as predictions for card R1 |
| 3 | Plan arm stops at 16 to 25 rad/s², not 100 | **Uphold with correction** | 100 is indeed impossible. But 16 alone needs about 0.7 m, against 0.27 to 0.37 m with dead drives. And 16 to 25 is for a pose the end stop forbids |
| 4a | Choose one time-out | **Not upheld** | Already settled: CONFLICTS 139 and row 20 keep 20 ms and ask for one table of four clocks |
| 4b | Give "orders gone" its own state in drive and board | **Not upheld yet** | No run shows fewer falls. Add the agreed path to card N26 and run that first |
| 5 | A self-distance check with a margin that grows with speed | **Uphold with correction** | Nothing we have does it. Needed when an arm can reach a trunk or a second arm, not for the first joint |
| 6 | Say that the simulation cannot show a self-hit; replay stored runs (R3) | **Uphold with correction** | True and not on ROBOTSTOP's list of limits. But ROBOTSTOP's stored results hold no joint angles, so R3 is not light there |
| 7 | Gap shapes first | **Uphold with correction** | Free before a frame exists. Use covers where 25 or 100 mm cannot be kept |

## 1a. The elbow brake: right, with three conditions

**It fixes the gap.** Straight arm moving up, shoulder brake 60 N·m, elbow needs about 27 N·m:

| What holds the elbow | It holds up to | Enough? |
|---|---:|---|
| Drive alone | (17 + 0.4) ÷ 0.9035 = 19 N·m | No |
| Brake alone, cool | (26.6 + 0.4) ÷ 0.9035 = 30 | Just |
| Brake alone, hot (30% less) | (18.6 + 0.4) ÷ 0.9035 = 21 | No |
| Hot brake and drive together | (18.6 + 17 + 0.4) ÷ 0.9035 = 40 | Yes |
| 7 N·m brake (PACKAGE 28) and drive | (7 + 17 + 0.4) ÷ 0.9035 = 27 | No margin |

It also helps a *bent* arm that is being lowered. There the end stop is out of reach. From the table in [REVIEW](REVIEW.md), gravity included, the elbow then needs about 24 N·m at 60° and 19 at 90°.

**Condition 1: send it as a planned stop of the elbow.** If only the brake closes, the elbow no longer follows its orders. Its own board then calls that a fault after 12 ms and resets the healthy drive (STOPBOARD, stop rule 2).

**Condition 2: no handover until the shoulder is still.** STOPBOARD rule 3 lowers the drive's torque from 45 ms. Today's simulated board simply lets go then. A lowered shoulder may brake for over 100 ms. So the drive would leave while it is still needed.

**Condition 3: the shoulder's cut must not take the elbow's supply.** With one branch per limb, as ROBOTSTOP simulated, a frozen shoulder also switches the elbow drive off. STOPBOARD's plan of two heavy joints on one branch and the arm joints on another avoids this.

**Cheapest way:** no new wire. The robot computer already hears of a stop after about 2 ms in our model, and can order the elbow's stop. The drive bridges that delay. If the computer is dead, all brakes close anyway.

**New cost:** one more joint is locked, so a person caught in the elbow stays caught (NEWFAULTS, gap 1). This is another reason to keep people out of reach.

**When:** step 6, the two-joint arm. It changes nothing on the first joint.

## 1b. The elbow end stop is already a bigger job

- `library/guide/mechanics.md`, rule 3: peak = 1.2 × (motion energy + motor torque × stopping angle) ÷ stopping angle.
- Elbow at 5 rad/s: ½ × (0.224 + 0.027) × 5² = 3.1 J. With 17 N·m and that page's assumed 0.1 rad: 1.2 × (3.1 + 1.7) ÷ 0.1 = **58 N·m**.
- If the shoulder stops at the same moment, add 27: about 85 N·m. With 0.05 rad instead of 0.1 it is about 95 + 27 = 122.
- So 27 is a small extra term, not the design load. Useful addition to rule 3: "at the elbow, add the push of a braking shoulder".

## 2. The distances do not change what is built

- RECOMMENDATION already says that nobody may be within reach of a powered joint. The arm reaches 0.61 m, more than either number.
- I repeated the 0.37 m sum. It holds: 41 and 48 rad/s², and 0.365 m when the two movements are added as arrows.
- It remains one pose at top speed on both joints, with gear spring left out. R1 should test it before a page quotes it.

## 3. A slower stop is a longer stop

**The present 100 is impossible for a simpler reason.** The shoulder's own drive gives about 70 N·m. Straight, level and lowering, that allows (70 + 0.6 − 17.4) ÷ 0.989 = **54 rad/s²**, even with a perfect elbow.

**But 16 to 25 is for the wrong case.** It assumes that the elbow drive must keep a straight arm from opening further. Finding 1 of the same report says that the end stop does that. By hand, with the shoulder slowing alone and the elbow drive holding:

| Pose and direction | What limits it | Shoulder can slow at |
|---|---|---:|
| Straight, lowering | Shoulder drive; end stop holds the elbow | 54 rad/s² |
| Straight, raising | Elbow drive: (17 + 0.4 + 7.3) ÷ 0.402 | 61 |
| Bent 60°, lowering | Elbow drive: (17 + 0.4 − 3.6) ÷ 0.303 | 45 |
| Bent 60°, lowering, both joints slowing | (13.8) ÷ (0.303 + 0.229 × 1.06) | 25 |

**The danger of the change:** at 16 rad/s² the hand runs on for about 0.7 m from top speed, by armstop's own sum. Dead drives with brakes give 0.27 to 0.37 m. A builder who only lowers the number makes the healthy stop the worst one.

**What to do instead:**
1. Close both brakes at the same moment as the order to slow down. Our planned stop already does this for one joint.
2. Order about 25 rad/s² for the first 28 ms, with the other joint's torque sent ahead. By hand, bent 60°: 0.12 rad and 4.0 rad/s at the grip, then 0.20 rad. The hand goes about 0.27 m, against 0.37 with dead drives.
3. Better still, limit the speed near a straight arm.

The brakes also wear and heat in every planned stop from top speed. That was not weighed in the report or here.

## 4. Orders gone: decide by a run, not by a new state

- **The clocks are settled.** CONFLICTS 139 keeps 20 ms by three votes. Row 20 says that the four numbers are four different clocks. The report does not mention either.
- **The gap is listed.** NEWFAULTS gap 10, card N26 and drawing rule P2 already say that a dead computer needs another answer.
- **The benefit is not shown.** The report's own numbers: holding felled 8, 11 and 56 robots, braking 3, 2 and 45. The agreed path kept 12 of 12 against 9 of 12, which may be chance.
- **Today is close to "brake everything".** All drives let go, all brakes close. The supply cut that follows acts on joints whose brakes are already closing.
- **New failure:** a drive that nobody commands goes on pushing for 0.3 to 0.6 s. If its program is wrong, only the board's rules are left.
- **For the first joint, keep today's rule.** It stopped 16 of 16 simulated machines with a silent computer.
- **What is worth taking:** add RECOVER's agreed path as a fourth answer in N26, and score it against braking in slow crouch and lifting.

## 5 to 7. Self-hits

- **The check cures only what the computer orders,** plus a joint that falls inside the margin. It does not help when the computer itself is wrong. That is acceptable, because a hit damages the robot and people are kept away.
- **New failure, legs:** such a rule can block a needed step (selfhit, finding 4: simulated). So first let it act on arms only, and report on legs.
- **New failure, work:** 0.29 m of margin is half the arm's reach. So the rule must slow the arm near the body, not stop it.
- **Cheaper first step:** the range box of [orders/ours](../../orders/ours.md), check E, for each joint. It is enough for one arm on a stand.
- **R3:** the files in `studies/robotstop/results/` keep scores, not angles. The program can record angles (`trace` and `rows` in `__init__.py`), but the runs must be repeated. That is a heavy job. It should follow the arm work.
- **Gaps:** `library/guide/safety-CHALLENGE.md`, A8, already says that 24 joints cannot all keep 100 mm, and asks for covers and a list of the rest. The report adds the order of work: shapes before the frame. The elbow's own end stop is also a closing gap, so cover it.

## What I did not check

- The outside sources, the masses, the gear spring, and brake heat in repeated stops.
- How the elbow behaves when brake and drive hold together with gear play.
- My 25 rad/s² with brakes at 28 ms uses the straight-line sums of the report. R1 should include it as a fourth case.
