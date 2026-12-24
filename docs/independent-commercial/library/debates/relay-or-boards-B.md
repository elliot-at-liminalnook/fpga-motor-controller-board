# For the two boards: the relay works only while the drive tells the truth

*Advocate's page, 2026-12-23. Project numbers are our simulation or estimates; nothing was built or measured. Answers [side A](relay-or-boards-A.md).*

**My case:** the relay may guard a first bench joint with nobody in reach. A joint whose load matters needs a guard that measures the joint itself and can switch the motor off. Watching board first, supply-cutting board second.

**Words.** *Health wire*: the drive flips it at every healthy control step. *Reset lead*: switches the motor off whatever the drive's program does. *Branch*: one supply cable feeding several drives.

## The two worst facts for my side

1. **The only comparison shows almost no gain.** The boards had 13 bad runs of 154, the relay 14, with 8.7 mm less wrong motion on average ([result](../../../../independent/commercial/joint/cases/results/layers-moving-selection.md)). The boards cost about 387 more hours.
2. **Our boards hurt healthy joints.** They stopped 4 of 28 healthy machines ([WATCHMORE](../../topics/WATCHMORE.md)). They also cut the branch at nearly every fault stop of a loaded joint. On stepping robots with one frozen joint, a whole-limb cut felled 16 of 36, against 0 of 36 when only the bad joint was cut ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).

## The case

**1. One stuck wire removes the relay, and we have those runs.**
- Side A calls this "logic, not a run". But the row "both boards taken away" is exactly the relay with a wire that always reads healthy. Nothing else differs ([layers.py](../../../../independent/commercial/joint/cases/layers.py) lines 21–22, [boards.py](../../../../independent/commercial/joint/outside/boards.py) line 66).

| Health wire | Relay: bad runs | Both boards: bad runs |
|---|---:|---:|
| works | 14 of 154 | 13 of 154 |
| always reads "healthy" | **119 of 154** | **25 of 154** |

- Each bad run here needs a second fault on top of the stuck wire.
- Confidence: high for the match (code reading), medium for the size (our simulation, seven machines, 22 chosen faults).
- A start test would find a wire that stuck earlier, not one that sticks later that day.

**2. The wire's pulses come from the part we trust least.**
- That is our own firmware patch, [not cleared for a loaded joint](../../topics/PATCHREVIEW.md).
- The boards use it too, but also read the joint angle, supply current and bus.

**3. Gripping the shaft is half a stop.**
- In 28 of 154 relay runs the motor stayed on, though we scored them "stopped". With the boards, none did ([against](../stopboards/against.md), finding 1).
- A "stop" from the robot computer should cure 21. That needs a working computer, bus and drive program.
- The other 7 are a frozen program with a dead watchdog. The board's reset ended those in 3.4 to 3.9 ms.

**4. Only the supply cut ends the worst case.**
- Wrong voltage, output stage ignoring "off", reset lead broken: the motor let go after 30 ms with the cut, and never without it ([backups](../../../../independent/commercial/joint/cases/results/backups.md)).
- Three faults, one run: it justifies the second board later, not first.

## Side A, point by point

| Side A | Answer |
|---|---|
| 1. The brake did most of the work | Agreed, while the wire is honest |
| 2. A third of the hours | Agreed. But the watching board alone adds 445 − 220 = 225 hours, not 387 ([hours](../../../../independent/commercial/studies/stopspec/hours.csv), low confidence) |
| 3. No rules that stop healthy arms | True. But the relay never ran healthy work, and its simulated timer was too tight. Fewer false stops are likely, not shown |
| 4. It spares healthy joints | True of today's cut rule. With a switch per joint 5 of 39 fell, against 23 of 39 with a branch per limb. That switch is neither designed nor priced |
| 5. Boards not ready to draw | Agreed: the [second review](../stopboards/SECOND.md) says draw neither. That settles when, not which |
| 6. One tested brake is accepted | The sheet covers the brake, not its trigger. It adds that a static test does not prove the emergency stop ([FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), pp. 2–3) |

**Wrong orders:** the relay missed them on 4 of 7 machines. The boards stopped all 4, but 3 were already past 25 mm. A check in the drive would fail together with the drive.

## What I concede

- **Not now.** Repair the comparison first.
- **If the brake does not grip, our simulated board is worse.** It let the drive go blindly and dropped the arm on 16 of 16 machines ([STOPBOARD](../../topics/STOPBOARD.md)).
- **The boards also miss orders that drift away,** 16 of 16.
- **The small board without a processor** (276 hours) would close most of point 3, but not point 1: it believes the same wire.
- **Neither side is shown safe near people.**

## Experiment card

- **Question:** which guard survives a health wire that lies?
- **Method:** relay, small board, both boards. Wire stuck at "healthy", then each of the 22 faults. Plant "output stage ignores off" with value 1, let the robot computer send "stop", count "motor off" separately. Add healthy work.
- **By hand:** relay and small board near 119 bad of 154, both boards near 25.
- **I would give up my case if** the computer's "stop" brings the relay under about 35, or repaired boards still stop more than 1 of 28 healthy machines (my judgement).
- **Load:** heavy. **Priority:** 1.
