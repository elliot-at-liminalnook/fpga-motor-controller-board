# Buy moteus drives; do not start a changed copy

*Side A of a debate: this page argues one side. 2026-12-23, reading only. Project numbers are simulation or estimates. Nothing was built or measured.*

**Buy first, because the one strong reason to copy the arm and leg board can be tested on a bought one.** A **changed copy** is our own board, made by editing the maker's published files.

## The case

**1. On arms and legs, the copy changes one thing.**
- Our x1 copy adds a stop circuit. Processor, gate driver, power transistors and firmware stay the same ([FORK](../../topics/FORK.md)).
- So it keeps moteus's other weaknesses. As sold, neither stops itself on a strong wrong voltage.
- *Type:* our design. *Confidence:* high.

**2. On paper, a bought board can already do that one thing.**

| Way to stop | Time until off | Works if the program is wrong? | Keeps position? |
|---|---:|---|---|
| Bought, reset pin | 15 µs typical, 61 µs slow parts | Yes | No |
| Bought, our firmware stop wire | not compared here | No | Yes |
| Copy, stop circuit | at most 60 µs; 120 µs if the wire falls out | Yes | Yes |

- Speed does not separate them: the brake needs 24 to 32 ms, and 60 µs is 0.25% of 24 ms.
- The copy's real gain is having both "yes" answers at once.
- *Source:* [RESETSTOP](../../topics/RESETSTOP.md), [FAULTWIRE](../../topics/FAULTWIRE.md), FORK. *Type:* our simulation. *Confidence:* medium, no real chip.

**3. That gain costs about 900 hours.**

| Middle estimate | Bought | Changed copy |
|---|---:|---:|
| Work to a tested two-joint arm | 1,900 h | 2,800 h |
| Time at 15 h a week | 33 months | 46 months |
| Cash to that arm | $8,700 | $12,000 |
| Trials where a motor board is replaced | 0% | 57% |

- By hand: 900 h ÷ 15 h a week = 60 weeks, about 14 months. The table's gap is 13.
- The copy's stop input saves about 40% of the 445-hour watching board: 178 h. That does not repay 900.
- *Source:* [SCHEDULE](../../topics/SCHEDULE.md). *Type:* estimate. *Confidence:* medium on the order, low on exact hours.

**4. A copy gives up the maker's measurements.**
- The firmware's heat limits use constants fitted to the maker's boards on a thermal fixture (`fw/moteus_hw.cc:513` and `:672`, commit `dfd74db`). A new layout needs them measured again.
- *Type:* code reading. *Confidence:* high.

**5. A copy does not escape the parts shortage.**
- It needs the same STM32G474 processor. One distributor showed none in stock and a 52-week lead time on 2026-12-21 ([SUPPLY](../../topics/SUPPLY.md)).
- A finished board already contains one. We do not know the maker's stock.
- *Type:* distributor listing. *Confidence:* medium.

**6. Buying keeps the copy possible.** The files are Apache 2.0, so we can save them now. FORK's own test list starts with a stock board.

## The two worst facts for this side

**1. Nobody has tested the reset stop.**
- A bought moteus has no connector made for stopping it. We would use a debug pin.
- After a reset the drive forgets which motor turn it is on. In the emulator it then drove three full turns towards its old target. At a leg that is 135°.
- Our schedule gives a 16% chance that both bought ways of stopping fail. That is judgement, not data.
- If they fail, a copy fixes it with a few small logic chips.

**2. If design time is free, our cost lead almost vanishes.**
- The average whole-robot cost is then $89,200 bought and $90,900 copied, a gap of 1.9%.
- With paid time it is $145,000 against $204,000 ([SHAKE](../../topics/SHAKE.md)).
- An owner who enjoys board design can fairly choose the copy.

## Replies to the other side

**"Bought boards have hidden faults."**
- True. The maker says a wrong gate-drive setting probably damaged many n1 boards, mostly at 36 V or more with poor soldering ([maker's post](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/)). Our full battery is 37.8 V.
- Firmware 1.1.2 fixed it ([change log](https://github.com/mjbots/moteus/blob/main/CHANGELOG.md)).
- A copy runs the same firmware, so it can share such faults. It adds our own layout mistakes, with fewer users to find them.

**"Fingers need quieter current sensing."**
- This is the copy's best technical case, but only for the small c1 board.
- It matters only if a real c1 is noisy and the owner wants gentle force. We found no usable published noise figure ([evidence](../../EVIDENCE-DRIVES.md)).
- The c1 copy is estimated at 610 hours (240 to 1,500). Measuring a bought c1 is estimated at 12 hours and $298 ([plan](../../RECOMMENDATION.md)).

## What would change our minds

Copy the x1 if the reset pin fails on the bench and a simple fix fails too. Copy the c1 if its measured noise misses the force target.

**Experiment card: does reset stop a frozen bought drive?**

*This card is a proposal. No hardware step here is approved; it needs the owner's decision first.*

| | |
|---|---|
| Why it matters | Main reason for an x1 copy |
| Method | Bare board, no motor, current-limited supply. Freeze the program, pull reset low, record reset, all-off line and gates |
| Expected by hand | Gates empty in about 15 µs |
| Would change our minds | Over 100 µs, a restart without a new command, or no stop |
| Load, priority | Hardware, high |

## Not covered

No stop here holds a joint: the motor only lets go, and the brake must hold. Nothing here protects people.
