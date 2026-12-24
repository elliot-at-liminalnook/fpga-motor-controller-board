# Second look 3 of 3: would a builder act differently?

**Four changes are upheld, all with corrections. Three are not.** None changes the gear, the motor or what to buy first.

- **Do:** give each leg joint its own speed limit, and do not hold the drive to 10 rad/s. Say "no stairs" on the main page. Keep the held-torque line when the new load list goes in.
- **Do not:** raise the 60 A setting, change the clamp, or add a new hip roll gate. The project already covers these, or a cheaper answer exists.

Written 2026-12-23. I assumed each finding is true and asked whether its change helps. I did not check the outside sources again; that is not this page's job. I did not read the other second looks. Reading and hand sums only. All project numbers are simulation or estimates; nothing was measured.

**Terms.** *Bad day:* motor 10% weak, 30% more winding resistance, double gear friction, battery nearly empty. *Path rule:* the stop board acts when a joint is too far from its ordered angle. *Flat limit:* the board acts above one fixed speed, whatever was ordered. *RMS:* the average that sets motor heat.

| Finding | Proposed change | Verdict | Deciding evidence |
|---|---|---|---|
| 1 (and 2) | Replace "34.6 N·m at 12 rad/s" with the joint list | **Uphold with correction** | The list has no held or RMS torque. `NEEDS.md` 165 has: 17.3 N·m held. Add the list; do not replace the line |
| 2, 4 | Do not promise stairs or a hard catching step | **Uphold with correction** | No main page promises them. But the leg row in `RECOMMENDATION.md` names only crouches. No gear cures it |
| 3 | Eight cells, thin margin; limit loaded speed, not swing | **Uphold with correction** | Purchase unchanged. The real change: do not set the drive's top speed to 10 rad/s |
| 5 | Check hip roll heat before buying leg motors | **Not upheld** as a new gate | Already gated, and our own knee is hotter: 29.9 against 24.4 N·m RMS |
| 6 | Legs get their own overspeed rule | **Uphold with correction** | Raising the number alone does not free a walking leg, and it loosens two other protections |
| 7 | Doubt the 647 W behind the clamp | **Not upheld** | The clamps already advised have room for 726 W |
| 8 | 60 A blocks the fast crouch (`choice.md` proposes about 70 A) | **Not upheld** as a reason to raise it | A one-second crouch works. The project already says not to crouch in half a second |

## Details

### Finding 6: the overspeed rule

**The conflict is real.** `joint/outside/boards.py` sets `over=10.` and `part.c` stops after two readings. That stop is the hardest kind: close the brake and reset at once (`watcher.c`, `WT_NOW`).

**But a higher number does not free the leg.**
- The same settings hold `track=.10`: a path rule of 0.10 rad on heavy joints.
- In [STEPPING](../../topics/STEPPING.md), a limit of 0.22 rad inside the drive let only 5 of 12 robots finish a slow walk. At 0.6 rad, 12 of 12 finished.
- So the board's tighter path rule would probably stop a walking leg before any stair speed matters. This is my inference. No file in `studies/stepping` or `studies/robotstop` names the watching program, so I found no run that joins them.

**What a higher number costs.**
1. *Harder stops.* Energy grows with speed squared. With 0.31 kg·m², 10 rad/s is ½ × 0.31 × 10² = 15.5 J, and 20 rad/s is 62 J. [Another second look](../gears/SECOND-2.md) already puts the kit shaft's lowest yield figure at about 7.4 rad/s.
2. *A weaker sensor filter.* `watcher.c` uses the same number to throw out bad angle readings: a jump over 3 × limit × 1 ms. That is 0.030 rad at 10 rad/s and 0.060 at 20. Nobody would expect that side effect.
3. *Less protection from wrong orders.* The rule "1.5 rad/s faster than ordered" catches an ordinary runaway sooner. It follows the order, so a wrong order passes. The flat limit is then the only speed rule left.

**Cheaper and better change.**
- One limit for each joint. `watcher.h` already stores them that way. Only `part.c` and `boards.py` give every joint the same one.
- Keep 10 for arms and for the first bench joint.
- Give the sensor filter its own constant, still 10.
- Choose the leg's speed limit and path limit together, from logged motion. 15 rad/s is a trial value, 13% above the ankle's 13.3. It is not a result.
- Add the path rule to the report's card 4. Otherwise that card can pass and the leg still trips.

*Type:* code reading and hand sums. *Confidence:* high on the code, medium that the path rule acts first.

**No board changes today.** The first joint is not a leg.

### Finding 3: cells and the drive's speed limit

**The cell count does not move.** `battery-FINAL.md` already says eight, provisionally, and "buy no pack".

**The 3% ankle miss has a free cure that is already written down.** `battery-FINAL.md` advises calling the pack empty at 3.1 V a cell at rest.
- Voltage per phase: 8 × 3.1 × 0.95 × 0.88 ÷ √3 = 11.97 V, against 11.20.
- At 7 N·m the motor takes about 11.5 A, so resistance uses 0.48 V.
- Speed: (11.96 − 0.48) ÷ 0.0553 ÷ 15 = 13.8 rad/s. That is **4% above** 13.3, not 3% below.
- Without the cure, the foot swings slightly late. That alone is not a fall.

**What must change is the wording "held to 10 rad/s".** `battery-VERDICT2.md` applies one top speed to the job, the drive and the board. `CONFLICTS.md` 98 would copy "held to 10 rad/s" into `PACKAGE.md`.
- A builder would then lower `servo.max_velocity`. The maker's `configuration.md` says power is limited above that speed.
- The drive would fade in the middle of a swing at 11 to 13 rad/s.
- Keep today's value: 40.1 motor turns/s at 14:1 is 18 rad/s at the joint. At 15:1 that is 43.0 turns/s.
- Write "10 rad/s near peak torque; swing may be faster".

Also correct "at least 53% spare speed" (`battery-FINAL.md` 22) and "about half the speed spare" (`CONFLICTS.md` 238).

*Type:* hand estimate and maker's documentation. *Confidence:* high on the setting, medium on the 4%.

### Findings 1 and 2: the load list

**Useful, but not as a replacement.**
- `NEEDS.md` 165 has three parts: 34.6 N·m for 0.2 s, 17.3 N·m held, and 12 rad/s. The new list gives peaks and speeds only.
- Heat often sets the limit. In [LEGRATIO](../../topics/LEGRATIO.md) low ratios fail on winding heat. Dropping the held figure would hide that.
- The report calls the list "estimates, not requirements". Used as a pass mark, it fails every option: 94 N·m against 62.

**Do this:** keep the line as the example job that sized the first joint. Put the list beside it. Add two columns: how long, and RMS torque. Where unknown, write "unknown".

The step to pairs of torque and speed is already agreed in `battery-FINAL.md`, "What to do now", item 2.

*Confidence:* high.

### Findings 2 and 4: stairs and catching steps

**The project does not promise either.** [ROBOTSTOP](../../topics/ROBOTSTOP.md) 264 and [LANDCATCH](../../topics/LANDCATCH.md) 320 list stairs as not covered. `RECOMMENDATION.md` already says the motor is too small for a heavy robot.

**One gap is worth closing.** That row blames a fast crouch and a long half crouch. A reader could avoid both and still expect stairs. Add: "Do not expect it to climb stairs or catch a hard stumble."

**No cheap part fixes it.** By the table in [choice](choice.md), 20:1 gives 83.5 N·m on a bad day at 80 A. That is still under 94, and only about 7 rad/s, too slow for a knee that swings at 11. A lighter robot, lower steps, a straighter leg or a bigger motor could help. Card 2, the still-pose sum, is the right cheap test.

*Confidence:* high on the wording, medium on the size of the shortfall.

### Finding 5: hip roll heat

**A builder would do nothing new.**
- `RECOMMENDATION.md` already says not to buy motors for a whole limb until the heat is checked.
- STEPPING already says "Heat is not solved" for the knee, at up to 30 N·m RMS.
- The report's own limit is 25 N·m. In our walk the knee's 29.9 is past it and hip roll's 24.4 is not. A gate on hip roll alone could pass while the knee overheats.
- The missing motor drag is already job 3 in [the queue](../QUEUE.md).

**Cheaper:** widen card 3 to every heavy joint, knee first. Test at about 30 to 33 N·m RMS, not only at the 17.3 N·m bench load.

*Confidence:* high that it is already gated.

### Finding 7: the clamp

**The advised clamps already cover the larger ankle figure.** A clamp burns voltage squared over resistance, starting at 40.8 V.

| Branch | Clamp burns | Asked, with ankle 726 W and knee 640 W |
|---|---:|---:|
| Two heavy and two arm joints, 1.0 Ω | 40.8² ÷ 1.0 = 1,665 W | 1,353 + 72 = 1,425 W |
| Whole leg, 0.5 Ω | 3,329 W | four heavy joints, all at 726 W: 2,904 W, before two small joints |

- 1,353 W is `PACKAGE.md`'s own need: 40.8² ÷ 1.23 Ω. The 72 W is 726 + 640 − 2 × 647.
- Friction and winding heat lower the real figure.
- The one useful edit is a note at `PACKAGE.md` 49: 647 W is not a proven upper bound.

*Confidence:* medium. A faster landing than this one was not checked.

### Finding 8: the 60 A setting

**The sum is right, but raising the setting is the wrong first answer.**
- *Cheaper:* crouch in one second. [ROBOTPACK](../../topics/ROBOTPACK.md) 129 already says not to crouch in half a second, for another reason.
- *New failure:* two heavy joints on a branch draw 77 A at the battery with 56.9 A in each motor (`studies/short/branch.py` 14). At 70 A and the same speed that is at least 77 × 70 ÷ 56.9 = 95 A. The board's limit is 85 A. It would cut a healthy leg if both joints peaked together at job speed.
- *Heat:* the maker gives 60 A with a fan and 80 A for 3 s (`joint/outside/data.py` 10). Winding heat at 70 A is (70 ÷ 60)² = 1.36 times as much.
- A crouch is slow, so it would not reach 95 A by itself. The setting would allow it in other moves.

**Do this:** correct the reason in `PACKAGE.md` 136. "Just above the bad-day burst" is true for the example job, not for the fast crouch.

*Confidence:* high on the cheaper answer, medium on 95 A.

## What I did not check

- Whether the graph readings behind findings 1 to 4 and 7 are right.
- Whether a walking run elsewhere already used the watching program under another name.
- How fast a real brake stops a leg at 15 rad/s, or whether the gear survives it.
