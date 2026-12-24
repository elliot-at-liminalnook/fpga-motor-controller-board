# Second opinion 3 of 3: would a builder act differently?

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Project numbers are simulation or estimates.*

**Most of the paper repairs are worth making, but five need a correction first (1, 2, 3, 7 and 9), and 6 has a cheaper cure.** The two most useful corrections: do not send a blind "stop" 45 ms after the brake order, and keep the brake supply *behind* the contactor.

**None of them changes what to buy or draw first.** [RECOMMENDATION](../../RECOMMENDATION.md) line 44 already says not to start on the boards. It also calls the supply switch unproven.

I assumed each finding is true, then asked four things. Does the change cure it? What does it break? Is it handled already? Is there a cheaper way? I did not read the other second opinions.

**Words.** *Deaf stage*: transistors that go on although the program says off. *Handover*: the drive lowers its torque slowly while somebody watches whether the brake holds. *Precharge*: filling the drives' capacitors through a resistor.

## Verdicts

| Finding | Proposed change | Verdict | Main reason |
|---|---|---|---|
| 1 | Plant the deaf stage properly before choosing a guard | **Uphold with correction** | Real, and one value cures it. But two other studies already plant it correctly |
| 2 | Let the robot computer send "stop"; also count "motor off" | **Uphold with correction** | A blind stop drops the arm when the brake is bad. Use the handover, and count in a separate column |
| 3 | Health timer 0.5 ms, 47 kΩ and 10 nF | **Uphold with correction** | Two parts cure it. The program's own 0.23 ms limit must rise too |
| 4 | Drop the four-filter repair, simulate another driver first | **Not upheld as early work** | No main page proposes that repair, and this board is not in the first build |
| 5 | Shunt inductance in the model; 0.25 mΩ, not 0.5 | **Uphold the parts-list repair.** The rest waits with 4 | The listed part would stop a healthy robot |
| 6 | End precharge on every trip | **Uphold with a cheaper change** | Our program keeps precharge on all the time. Switch it off once the main switch is on |
| 7 | Feed contactor and logic ahead of the contactor | **Uphold with correction** | Do not move the brake supply with them |
| 8 | Program each angle chip | **Uphold** | Cheap. Without it the brake never opens |
| 9 | Protect every wire that leaves the board | **Uphold with correction** | Do not copy the health filter to the angle wire: about 3° error |
| 10 | Reserve in the 24 V supply; brake diode D5 | **Not upheld for the first joint** | One brake takes 2.5 A of 3.0 A. It matters with four |
| 11 | Bought brake module instead of our brake drive | **Not upheld** | Saves about 40 hours, loses the second switch, and has unknown input behaviour |
| Headline 2 | Small board without a processor as leading candidate | **Uphold as a thing to simulate only** | It resets a healthy drive when only its health wire breaks |
| Contradiction, STOPBOARD 255 | Brake test at 22.5 N·m, not 17.3 | **Uphold** | Costs nothing. The page already asks for a supported arm |

## Details

### 1. The deaf stage

- **True.** `faults.py` line 46 plants it without a value, so with 0. `more.cpp` case 8 reads 0 as "not deaf". The stored rows agree: "strong wrong voltage, output stage ignores off" ends in 0.15 to 0.38 ms.
- **"Never simulated" holds for the joint's fault list only.**
  - `backups.py` line 12 plants it with 1. With a weak wrong voltage, the reset ended the push after 3.8 ms, and the supply cut after 30 ms ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md) lines 209–210).
  - [WHOLELEG](../../topics/WHOLELEG.md) line 209 found the same mistake, repaired it there, and says the joint's list still needs it.
- **One more place to repair.** `studies/boardfirmware/injoint.py` line 12 takes the same case by name. So [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) line 117 did not test a deaf stage either.
- **Expect the big boards to lose runs too.** After an ordered stop the drive says "stopped" and its pulses end. The rules in `walk.py` lines 94–98 then see nothing wrong and do not reset.
- **Confidence:** high, code and stored rows read.

### 2. "Stop" from the robot computer

- **The gap is real.** I counted the relay rows: four faults have no motor-off time on any machine.
- **The proposed cure repeats a known mistake.** Card A sends "stop" 45 ms after the brake order without looking. With a brake that did not grip, that dropped 18 of 20 simulated arms. The handover dropped 5 of 20 ([HOLDARM](../../topics/HOLDARM.md)).
- **Better:** let the robot computer run the handover. It costs only software. The drive then stays on for about 0.29 s.
- **Do not merge "motor off" into "stopped".** In a handover with a bad brake, the drive *should* go on holding. A merged score would call that right answer a failure. Use a second column.
- **Confidence:** high for the conflict, medium for the size.

### 3. Health timer

- **True.** TI's pin table gives input A the falling edge and input B the rising one (SCES586E p. 3).
- **The new values work by hand.** 47 kΩ × 10 nF × 1.00 to 1.10, with 1 % and 5 % parts, gives 0.44 to 0.55 ms.
- **The new parts alone do not forgive skipped steps on the big board.** Its program has its own limit, 230 µs (`stopboard.c` line 17), and closes the brake too. It counts both edges, so it has no one-edge fault. But three skipped steps make a gap of about 103 + 3 × 67 = 304 µs. Raise that limit to about 500 µs as well.
- **Side effect.** The locked prediction says "brake coil off after 0.15 to 0.25 ms" ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md), prediction table). With the new timer that row must fail. Make a second prediction under a new name before any test.
- **The simulated board counts every change** (`boards.py`, `edge_t`). It must count one direction, or it will never show this fault.
- **Confidence:** high.

### 4 and 5. The supply switch

- **The advice does not change.** SHORT, LATEST and ARCHITECTURE already call this switch unproven. The four-filter table stands only in this library's own [cutting](cutting.md) page.
- **The other chip brings its own gap.** TPS4810 has no current output: a text search of its sheet (SLUSEW1C) finds none. Three of our rules need that reading: contactor only if current leaves the battery, clamp stuck on, and branch current too high. A separate current amplifier would have to be added.
- **It is also slower.** At 4 µs and 0.1 µH the library's own sums give about 1,250 to 1,310 A, against 1,600 A for four ideal transistors.
- **So:** correct the sentence "supply pin only" on the three pages. Leave the simulation until somebody decides to build this board.
- **Parts list: repair now.** 35 mV ÷ 0.5 mΩ = 70 A, below the 77 A healthy peak. `supervisor_bom.csv` line 4 is the file somebody would order from.
- **Confidence:** high for the parts list. I checked the TPS4810 sense-pin range (−1 to 100 V) in its sheet. Opening times come from the report and [silicon](../switch/silicon.md).

### 6. Precharge

- **Our program makes this worse than the report says.** `stopboard.c` line 217 holds the precharge order on during charging *and* during normal running.
- **After a trip, by code reading:**
  - Loaded joint: brake, reset, then a branch cut because the joint still turns. That ends precharge after some 15 ms, or 95 W × 0.015 s = 1.4 J.
  - Joint at rest that does not turn: I found no rule that cuts the branch. The resistor then takes 95 W until somebody acts.
- **Cheaper change:** order precharge only while charging. The main switch is on by then, so nothing is lost. It needs no fault wire and no fast reaction. A short during charging already ends after about 110 ms.
- **Then run the proofs and searches of that program again.** One line of it changes.
- **Confidence:** medium. Read, not run.

### 7. Start-up loop

- **True as drawn.** STOPBOARD line 34 puts the 24 V supply after the contactor. No page I searched names another supply.
- **The danger in the cure:** today a dropped contactor also takes the 24 V from the brakes, so they close. If the *whole* 24 V supply moves ahead, that last way to close them is gone.
- **So split it.** Contactor coil and logic get a small fused supply ahead of the contactor. The brake supply stays behind it.
- **Price:** a second converter, and a board that stays live. It needs a main switch by hand.
- **For a first joint on a bench supply** the contactor can have its own 24 V supply. Then nothing must be redesigned.
- **Confidence:** medium. The circuit is not drawn.

### 8. Angle chip

- **True.** MA600 Rev 1.0 table 29 marks 000 as the default, and that row has no PWM pin. Table 24 gives 1 kHz for code 1. The MA600A is unverified: its only sheet we hold is marked confidential.
- **It fails safe:** the program opens a brake only after it has seen an angle. So this costs a lost day, not a fallen arm.
- **Add one step:** read the setting back after a power cycle. The chip keeps it only after a separate store command.
- **Confidence:** high for the MA600.

### 9. Wires that leave the board

- **Worth it.** A dead processor lets go of its pins. Then all four joints are reset and cut at once, before the brakes grip (STOPBOARD, unsolved 18).
- **The obvious copy is wrong.** The health wire uses 10 kΩ and 2.2 nF, or 22 µs. The angle is the *width* of a pulse. By hand:
  - rising to about 1.7 V: 22 × ln(3.3 / 1.6) = 16 µs;
  - falling to about 1.05 V: 22 × ln(3.3 / 1.05) = 25 µs;
  - the pulse grows by 9 µs of 1,000 µs, or 3.3° = 0.06 rad.
- **That nearly fills a limit.** The board stops at 0.065 rad between motor and joint angle (`boards.py`, `cross`).
- **Use a series resistor and a clamp, with no added capacitor.** With 10 kΩ and an assumed 20 pF the same sum gives about 0.03°.
- **Confidence:** medium. Thresholds are mid-range values for the health receiver, not for the processor pin.

### 10. 24 V supply and D5

- **One joint has reserve:** 2.5 A to open against 3.0 A nominal. STOPBOARD already says to open one brake at a time.
- **For four joints** shift the brake pulses in the program. That is free. Put it on the list for the four-joint board.
- **An open D5** needs one part to break first, and a second diode is cheap. Decide it when the board is drawn.

### 11. Bought brake module

- **The saving is small.** 220 − 180 = 40 hours belong to the module. The rest of the gap to 276 hours comes from leaving out memory, delay and reset.
- **What is lost:** the second switch in line. Without it, 6 breaks newly lose the stop in our walk of the big board (STOPBOARD, "What each safeguard is worth").
- **What nobody knows:** its input threshold and switch-off delay. The maker also asks for 100 ms of rest between uses, and says it must not be the only safety disconnection.
- **Fine as a bench experiment** once a brake exists. Not a design change.

### The small board without a processor

- **It is the right third candidate for card A.** It closes gaps that the timer alone leaves open.
- **A new failure.** It resets the drive about 3 ms after the pulses stop ([against](against.md)). It cannot ask the drive on the bus first, as the big board does. A loose health wire then switches off a healthy drive that was holding the load.
- **By hand from rest:** about 25 ms without hold is ½ × 9.81 × 0.025² = 3 mm. At top speed, expect something like the frozen-program case: 24 to 44 mm beyond a planned stop.
- **So test two reset delays in card A,** 3 ms and 45 ms, and add "health wire broken" to its faults.
- **Confidence:** medium. Reasoning from pages, not simulated.

## What I did not check

- The mayr module's hours, the brake diode's energy and the processor's pin limits were taken from the report.
- I ran nothing. Every "by code reading" line needs a test before anybody relies on it.
