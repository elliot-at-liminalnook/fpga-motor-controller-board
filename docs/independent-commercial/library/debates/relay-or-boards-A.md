# For the relay: closing the brake is most of the stop, so build only that first

*Advocate's page, 2026-12-23. Project numbers are our simulation or estimates; nothing was built or measured.*

**My case:** for the first joint, with nobody in reach, let the health wire hold the brake open, and build neither board yet. Our two boards cost about 390 more hours. Our own comparison does not yet show what those hours buy.

**What "relay" must mean.** Not a bare contact. The version we simulated was an ideal timer with our fast brake drive ([code](../../../../independent/commercial/joint/cases/layers.py)). I defend that: a timer chip and an electronic switch. A mechanical contact adds 10 to 50 ms ([relay](../stopboards/relay.md)).

**Words.** *Health wire*: the drive flips it at every healthy control step. Quiet means trouble. *Branch*: one supply cable feeding several drives.

## The two worst facts for my side

1. **The relay never tells the motor to let go.** In 28 of 154 runs the motor was still on at the end, though our score said "stopped" ([against](../stopboards/against.md), finding 1). With both boards it was 0. A "stop" from the robot computer should cure 21 of them. But a fault that ignores "off" was listed and never really planted. Once it is, up to 21 may remain, by hand ([report](../stopboards/REPORT.md), findings 1 and 2).
2. **The relay believes the drive.** If the health wire sticks at "healthy" and the drive then lets go, the brake never closes and the arm falls. That is logic, not a run. Wrong orders passed it on 4 of 7 machines, all jumps under 0.21 rad.

So "1 of 154" below is a provisional score, not a verdict.

## The case

**1. Closing the brake did most of the work.**
- With nothing in place of the boards, 106 of 154 runs turned bad. With the relay, 1 did. "Bad" means not stopped, not noticed, or over 25 mm of wrong motion.
- Source: [stored result](../../../../independent/commercial/joint/cases/results/layers-moving-selection.md).
- Confidence: medium for "most", low for the exact 1: seven machines, 22 chosen faults.

**2. It costs about a third of the hours.**
- Timer and own brake drives for four joints: 220 hours. Both boards: 445 + 162 = 607. Difference: 387.
- Source: [hours list](../../../../independent/commercial/studies/stopspec/hours.csv), likely column, by subtraction. Low confidence. Stop memory and reset are not included.

**3. It lacks the rules that stopped healthy arms.**
- In one study today's board stopped 4 of 28 healthy machines. In another it stopped 1 of 28. The cause was motion rules, such as "off its path" while a person pushes ([WATCHMORE](../../topics/WATCHMORE.md), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md)).
- The relay has no such rules. But healthy work with it was never run, and its present 0.23 ms timer has too thin a margin. Confidence: medium. The [second review](../stopboards/SECOND.md) proposes 47 kΩ and 10 nF, about 0.5 ms.

**4. It cannot take healthy joints down with it.**
- Stepping robots with one frozen joint fell in 16 of 36 cases when the whole limb lost its supply. When only the bad joint did, 0 of 36 fell ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- As designed, our boards cut the branch in nearly every fault stop of a loaded joint ([STOPBOARD](../../topics/STOPBOARD.md)). One relay per joint has no such cut.
- Confidence: medium. That simulation had no relay in it. A better cut rule would remove this advantage.

**5. The boards are not ready to draw.**
- The second review keeps the supply-cutting board on paper.
- The relay has not been drawn or simulated as a circuit either.

**6. One brake with a regular test is an accepted pattern, within limits.**
- The German accident insurers' sheet on gravity-loaded machine axes accepts a cyclic test of a *single* brake where nobody can get their whole body under the load and stays are short. Where people must work under it, the sheet asks for redundancy ([FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), pp. 2 and 6).
- Test load: 1.3 times the load (p. 9). For our joint: 1.3 × 17.3 = 22.5 N·m.
- This is guidance for factory machines, and it covers the brake, not our timer. It also prefers a guided stop to stopping on the brake, which counts against me.

## What I concede

- **Conditions:** bench, nobody in reach, a fuse, a main contactor and a stop button that work without the relay.
- **Our drive patch must work.** Without it there is no health wire, and it is [not cleared for a loaded joint](../../topics/PATCHREVIEW.md).
- **The brake reopens if pulses return.** The relay has no memory.
- **Near people, I do not claim the relay is enough.**
- **A third option may beat both sides:** the relay plus stop memory, reset transistor and stop wire, about 276 hours. Nobody has simulated it.

## Experiment card

- **Question:** does the relay still do nearly as well once the missing fault is planted and "motor off" is counted? It decides the first build.
- **Method:** plant "output stage ignores off" with value 1. Let the robot computer send "stop" only after a careful handover to the brake. Compare all three options.
- **By hand:** up to 21 of 154 relay runs never switch off. So my case may well lose.
- **I would give up my case if** more than about 10 stay on with the relay and the boards end nearly all of them (my judgement).
- **Load:** heavy. **Priority:** 1.
