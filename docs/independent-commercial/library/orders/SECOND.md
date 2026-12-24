# Wrong orders: which design changes stand

2026-12-23. Count of reviews [1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md) of the [report](REPORT.md). Two votes of three keep a change. Nothing run; joint numbers are estimates. Code paths are under `independent/commercial/`.

**Build the number check in drive and board together, with a restart rule. As the report words it, a restarted joint could stay locked out.**

## Changes that stand

**1. Drive: only a newer number renews the permission; an old message is dropped whole (findings 1, 2). 3 of 3, corrected.**
- "Newer": `(new − last) mod 65536` is 1 to 10, at 2 ms orders and 20 ms permission.
- A stop order clears the stored number; the next order sets it. The sender empties its queue first.
- Store "last accepted" separately. A contact retreat freezes the only number, so good orders soon look old (one reviewer; confirmed).
- Cost: on a repeated order the drive lets go at 20 ms, but the brake grips at 28 to 36 ms. About 4 mm from rest, more in motion.
- Evidence: `studies/patchreview/patches/0102-permission-latch.patch`; `vendor/moteus/fw/moteus_controller.cc:617-635`.
- Affects: topics/PATCHREVIEW.md, FIRMWARE.md.

**2. Board: same comparison and restart rule; +2 old, −1 good, stop at 4 (3). 3 of 3, corrected.**
- New code: the board never reads the number now.
- Correct our sender `studies/image/image.rs:56`: it wraps at 16,384, which both rules refuse (one reviewer; confirmed).
- Evidence: `studies/watchmore/rules.c:25-26`; `studies/boardfirmware/fw/stopboard.c`, `regs`.
- Affects: topics/WATCHMORE.md, topics/BOARDFIRMWARE.md.

**3. Board: an order without a readable angle must not count as healthy (4). 3 of 3.**
- Today up to 1.5 rad/s passes, 0.6 m/s at the hand.
- Means still open: a fixed field list (2 votes) or +2 on the counter above (1 vote, simpler).
- Our library sends these for torque and speed control.
- Evidence: `stopboard.c`, `hear`; `openstack/interface/drive.py`, `_encode`.
- Affects: topics/BOARDFIRMWARE.md.

**4. Range limit: choose the reaction first, then the distance (6). 3 of 3, corrected.**
- Put the stopping room outside the working range (2 votes).
- Use 42 N·m for the hottest brake, not 54: the maker takes off 30 % above 100 °C.
- Room for the report's fast move: about 0.26 rad (104 mm) with the drive off, 0.10 rad (40 mm) if it follows until the grip. My hand sum, friction left out.
- Evidence: mayr B.8981.EN, page 15, note 2.
- Affects: topics/STOPBOARD.md, box check in [ours.md](ours.md).

**5. This joint only: leave both gain scales and the largest torque out of the order (5). 2 of 3, corrected.**
- No general ban: our library and bench kit use these fields.
- A missing largest torque becomes 100 N·m in the code; the maker's page says otherwise. Harmless here: this motor gives about 5 N·m.
- Evidence: `bldc_servo_structs.h:363`; `moteus_controller.cc:645`.
- Affects: fields check in ours.md.

**6. Lateness: warn only (7). 2 of 3, corrected.**
- A slowly growing delay can pass 18 ms unseen (hand sum). Open for legs.
- Affects: topics/WATCHMORE.md.

**7. If a slow walking program is ever used, something must send at 500 Hz (10). 2 of 3, corrected.**
- It must stop raising the number when the program gives nothing new.
- Evidence: `deploy_real.py`, not reopened by me. Affects: walking plans.

## What fell

- **The bare "1 to N" rule:** it locks out restarts.
- **"The board should act first" as a cure:** the brake is slower than the permission.
- **A required smoother:** only the sending rate is shown.
- **Findings 8 and 9 as changes:** nothing to build.

## Undecided

| Question | Settled by |
|---|---|
| Does the drive rule survive wrap, restart, long stop and retreat? | Four cases in `studies/patchreview/headers.cc` (light, first) |
| Is dropping worse than obeying with a healthy board? | Four-case comparison in SECOND-2 (heavy) |
| Field list or +2? | Deciding whether this board must allow torque control |
| At the range limit: brake while the drive holds, or drive brakes itself? | Card 3 replay with both, at 42 N·m |
| How late are real orders? | MEASURE.md, test 1: also count orders over 10 ms late |

Before card 1, stop both simulator doors counting by themselves (one reviewer; confirmed).
