# Final: one joint fails near a person

**Lock the failed joint, put the lifted foot down, stop the plan, keep balancing. Side A wins this 3 to 0. Side B wins a slow crouch for some joints. Its last step, braking with nobody holding the robot, waits for a test.**

No stop rule protects a person. Distance or an overhead support does.

2026-12-23. Project numbers are simulation or hand sums; nothing was built. I wrote my view before opening verdicts [1](stop-near-people-VERDICT.md) and [2](stop-near-people-VERDICT2.md).

**Cut:** the supply switch opens. **N·s:** size of a push, force times time.

## The vote

| Question | Votes | Confidence |
|---|---|---|
| No braking in mid step | 3 of 3 | High in our model, medium for a real robot |
| Failed knee, ankle pitch or cut leg: balance until supported | 3 of 3 | Medium |
| Other single joint: slow crouch allowed | 3 of 3 | Medium, flat floor |
| Balance program silent: close the brakes | 3 of 3 | Low: not simulated |
| After the crouch, brake with nobody holding | 1 of 3 (mine) | Low: never bumped |

I now drop my lone vote. By hand a braked crouch tips at 9.6 N·s, standing and balancing at 11 to 14.

**Deciding numbers** ([ROBOTSTOP](../../topics/ROBOTSTOP.md)):
- Stepping: all brakes felled 45 of 76 robots. Foot down and balance felled 2, or 22 with the whole leg cut.
- Crouching felled 1 of 220 with the allowed joints, 82 of 96 with a knee or ankle pitch.

## Conditions for the crouch

- The failed joint is a hip, ankle-roll or arm joint, and its name is certain.
- Both feet stand, weight settled.
- Both legs have supply. With a leg cut, 24 of 24 fell.
- Hip pitch is doubtful: all 24 robots ended leaning 9 to 12 degrees ([code reading](../code-studies/robotstop.md)).

## Where judges differ

- **Joint switches.** Both sides said the "2" needs a switch per joint. Judge 2 says no: in the code the bad drive is off before the cut. Judge 1 and I want that tested.
- **When to cut the leg.** Judge 2 would wait until the robot is still and held. The [switch review](../switch/SECOND.md) leaves this open. Meanwhile one rare fault may push about 120 A (hand sum).
- **First test.** Judge 2: a 60 s trial. Judge 1 and I: bumps, which are shorter.

## What to do now

1. Keep ROBOTSTOP steps 1 to 6. Add: joint name in doubt means no crouch.
2. Specify a hardware timer that brakes after a short silence, length open. It cannot save a robot in mid step. Affects `topics/STOPBOARD.md`.
3. Do not design joint switches. Test a late leg cut first.
4. State in `RECOMMENDATION.md`: nobody near a stepping robot; overhead support in every test.

## Cheapest evidence that would reverse it

**Card: bump the braked crouch.**
- **Question:** is it as hard to tip as standing and balancing?
- **Method:** 24 robots, one stopped hip, ankle-roll or arm joint. Bumps of 8, 10 and 12 N·s from four sides, on our floor and a rigid one.
- **By hand:** 9.6 N·s on our floor. Rigid floor: 6.15 − 0.75 − 3.08 = 2.32 J, so √(2 × 2.32 × 22) / 0.90 = 11.2 N·s (method of [pushes](../fall/pushes.md)). That reaches balancing's low end.
- **Changes our mind:** it falls no more often than balancing.
- **Load:** heavy. **Priority:** 1.

**Still open:** a safe way down with a failed knee or ankle pitch, and balancing for minutes.
