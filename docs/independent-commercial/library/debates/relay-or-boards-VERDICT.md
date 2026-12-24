# Verdict: neither as argued. Plan a small board without a processor; draw nothing yet

*2026-12-23, on [side A](relay-or-boards-A.md) and [side B](relay-or-boards-B.md). Read, not run. Project numbers are our simulation or estimates; nothing was measured.*

## Decision

| Question | Answer | How sure |
|---|---|---|
| Build both boards now? | No | High: both sides agree |
| Is the relay alone enough for a loaded bench joint? | No | Medium |
| First candidate? | Relay plus stop memory, doubled timers, reset transistor and stop wire: about 276 hours | Low to medium: never simulated |
| Watching board? | Before anything depends on a stop while the drive may be lying | Medium |
| Supply-cutting board? | Stays on paper: its best case is one run with three things broken | Medium |

Nothing here is shown safe near people.

**Words.** *Health wire*: the drive flips it at every healthy control step; quiet means trouble. *Relay*: here a timer chip and electronic switches.

## What decided it

**1. The relay grips the shaft but leaves the motor on.**
- In 28 of 154 relay runs the motor never switched off, though our score says "stopped" ([stored rows](../../../../independent/commercial/joint/cases/results/layers-moving-selection.json)).
- Counted as bad: 14 + 28 = 42 of 154, against 13 with both boards.
- The motor may win. By hand: 60 A × 0.082 N·m/A = 4.9 N·m, against a 4 N·m brake, 10 % less above 60 °C (mayr B.8981.EN p. 15).
- The cure costs about 276 − 220 = 56 hours, not 387 ([hours](../../../../independent/commercial/studies/stopspec/hours.csv), low confidence).

**2. The relay is only as honest as the health signal.**
- With a signal that always reads healthy, 119 of 154 relay runs were bad, against 25 with both boards. The [code](../../../../independent/commercial/joint/cases/layers.py) confirms B's reading.
- Our own patch once signalled "healthy" while the joint fell ([PATCHREVIEW](../../topics/PATCHREVIEW.md), fault 2). It is repaired, but not cleared for a loaded joint.
- **B overstates one thing.** A wire stuck at one level reads as quiet and stops the joint. The danger is a program that keeps pulsing, noise that counts as pulses, or a stuck timer. So 119 shows how bad, not how often.
- The small board does not cure that.

**3. The comparison cannot carry a build decision.**
- "Output stage ignores off" was planted with strength zero, so 14 of 154 runs did not test it ([REPORT](../stopboards/REPORT.md), finding 1).
- It has no row for the small board, nor for the watching board alone, which B wants first.
- It ran no healthy work. Elsewhere today's board stopped 4 of 28 healthy machines ([WATCHMORE](../../topics/WATCHMORE.md)).

**Set aside.** Falling robots (A) argue against cutting a whole limb, not watching a joint. The German brake sheet (A) covers the brake, not our timer.

## Cheapest evidence that would reverse it

One repaired comparison (load heavy, priority 1).

- **Rows:** relay; small board; small board plus a robot computer that compares angles and can switch the timer off; watching board alone; both boards.
- **Method:** plant the missing fault with value 1. Run each fault with an honest and a lying signal. Count "motor off" separately. Add healthy work and a brake that does not grip.
- **By hand:** with a lying signal, relay and small board stay near 119 bad.

| Result (limits are my judgement) | New decision |
|---|---|
| Lying signal: small board with computer stays above 35 of 154, **and** the watching board stops at most 1 of 28 healthy machines | Watching board first |
| Relay with a computer "stop" leaves under 5 motors on | Relay first |

## What the project should do now

1. Draw neither board. Run the comparison.
2. Never quote "1 of 154" without "and 28 with the motor still on".
3. In RECOMMENDATION step 5, replace "start with the one that watches" by "small board first, if the repaired comparison agrees".
4. Check that the brake holds before the drive lets go. A blind 45 ms delay dropped the arm on 16 of 16 machines whose brake did not grip ([STOPBOARD](../../topics/STOPBOARD.md)).
5. Until the patch is cleared: bare board or unloaded motor only.
