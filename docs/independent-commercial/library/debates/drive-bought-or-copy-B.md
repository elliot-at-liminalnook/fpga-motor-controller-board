# Copy the open board for joints that can drop a load

*Side B of a debate: this page argues one side, against [side A](drive-bought-or-copy-A.md). 2026-12-23, reading only. Project numbers are simulation or estimates. Nothing was built or measured.*

**The copy puts the stop in wiring. It needs no debug pin and no patch of ours to stop, or to stay stopped.** A **changed copy** is our own board, made by editing the maker's published files.

## The case

**1. One wire does what the bought board needs two untested methods for.**

| | Bought, reset pin | Bought, our firmware wire | Copy |
|---|---|---|---|
| Stops a frozen program | Yes | Not by itself | Yes |
| Wire falls out | **Runs on, silently** | Stops | Stops, at most 120 µs |
| Wire released again | Next motion order restarts the motor | Needs stop, then a new order | Needs stop, then a new order |
| Our firmware needed | One-line lock repair | About 170 lines | None |

- After reset is released, a motion order can switch the motor on in about 32 to 59 ms. Our lock misses this until repaired.
- *Source:* [FORK](../../topics/FORK.md), [RESETSTOP](../../topics/RESETSTOP.md), [FAULTWIRE](../../topics/FAULTWIRE.md), [lock study](../followup/lock-after-reset.md). *Type:* our simulation, code reading, hand sums. *Confidence:* medium, no real chip.

**2. Our firmware route has already failed once on paper.**
- The first stop-wire patch went dead without a word after any change to the connector settings. The motor ran on with the wire open.
- It is repaired, but no patch is cleared for a loaded joint.
- The copy's stop worked with unchanged maker's firmware, in the emulator.
- *Source:* [PATCHREVIEW](../../topics/PATCHREVIEW.md), FORK. *Type:* our simulation. *Confidence:* high that the fault existed.

**3. The change is small.**
- It cuts two wires between processor and gate driver, and adds three small logic chips. The x1 has about 1,470 mm² free on top.
- *Source:* FORK. *Type:* reading of the maker's files. *Confidence:* medium that it can be routed.

## Answers to side A

**A1, "it changes one thing."** True, and that is its strength: the power parts and firmware stay known. Both routes still need the current check and the outside watcher.

**A2, "a bought board can already do it."** On paper, in halves (see table). Speed is no argument for us.

**A3, "it costs 900 hours."**
- We accept the size. Likely hours are 200 design + 60 firmware + 50 first power-up + 300 tests = 610. Replacements and a beginner's pace add more.
- The 178 hours saved on the watching board are **already inside** the 900. The model charges a copy 60% of that board, so 900 is the net price.
- *Source:* `independent/commercial/studies/schedule/params.csv` lines 25 to 28; `model.py`, `outside_stop`. *Type:* estimate, code reading. *Confidence:* high on the counting, low on the hours.

**A4, "it gives up the maker's heat measurements."** Correct. The test must be repeated.

**A5, "it does not escape the shortage."** Conceded. The near-twin STM32G473 was also out of stock ([OPEN-HARDWARE](../../OPEN-HARDWARE.md)).

**A6, "buying keeps the copy possible."** Agreed. A copy needs a stock reference anyway.

**Hidden faults and fingers.** We claim no advantage on faults, and leave the c1 to its noise test.

## When the copy wins on value

- With design time free, the average whole-robot cost is $90,900 copied and $89,200 bought. One changed guess can turn that round.
- Still with free time, the cheapest plan uses copies on arms and legs if openness is worth $60,000 to the owner, or usable arms and legs $200,000.
- For a builder learning power electronics, the extra hours are part of the point.
- *Source:* [SHAKE](../../topics/SHAKE.md). *Type:* estimate. *Confidence:* low, the inputs are judgement.

## The two worst facts for this side

**1. The copy loses on our own numbers.** It wins 4% of draws with paid time and 6% with free time. It reaches a tested two-joint arm 13 months later, and 57% of trials replace a motor board.

**2. Its best-sounding gain is smaller than it looks.**
- A frozen drive must be restarted before it runs again, and a restart forgets the motor turn.
- So position survives only if the program was healthy. There the bought board's firmware wire keeps it too.
- The circuit has its own weak points. Its permission wire shorted to a supply defeats it. A stop-board ground 2 V too high may too.

## What would settle it

Side A's reset test, then this one.

*This card is a proposal. No hardware step here is approved; it needs the owner's decision first.*

| Experiment card | |
|---|---|
| Question, and why | Is the bought reset stop as dependable as a wired one? If yes, the x1 copy loses its main reason |
| Method | Bare board, no motor, current-limited supply. Unplug the lead. Release reset while motion orders continue |
| Expected by hand | Unplugged: no stop. Released: switching in 32 to 59 ms without the repair, none with it |
| Would change our minds | The repaired lock always holds, and a start-up test always finds an unplugged lead |
| Load, priority | Hardware, high |

**Our honest limit:** test a bought x1 before drawing anything. Copy it if that test and a simple fix fail, or if the owner values the design work itself.

## Not covered

Neither stop holds a joint. The motor lets go, and the brake needs 24 to 32 ms to grip. Nothing here protects people.
