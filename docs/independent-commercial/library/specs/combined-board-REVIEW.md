# Combined stop board: circuit attack

Attack on [combined-board.md](combined-board.md), 2026-12-23. Reading and hand sums only. Nothing was drawn, simulated, built or measured. Joint numbers are our simulation or estimates.

## Verdict

- **The core logic survives.** With the drawn gates, I found no single stuck chip that leaves the motor on after a button press, if the drive obeys its reset.
- **The wiring around it does not yet survive.** One processor pin, or one broken ground wire, can defeat *both* reset transistors. The page calls the ground "shared" but gives no such failure, and it does not mention the pin.
- **The cut for a drive that ignores its reset has no working rule.** The page's 200 mm rests on a decision after 10 ms that no page defines.
- **It is better than the watching board alone in two cases, equal in the worst four, and worse in three.** It is not ready to draw. It is ready for its logic check once M1 to M4 are written in.

**Words.** *A, B, ALL, RUN, ALIVE, W1, latch, Q1, Q3:* as in the specification. *Quiet gate:* the gate that spots "W1 or B fell". *Waking:* latch armed, no pulses yet. *Lead ground:* the ground wire in the reset cable. *Hidden:* no listed test finds it.

## Must fix

### M1. The processor's read wires can hold what they read

The page says the program cannot arm a latch or hold back a reset. **That is true only if every wire the processor *reads* has a large series resistor.** The page lists none. The guard had 100 kΩ in each report wire; the merge lost it.

| Read wire | A mad program turns the pin into an output, high | Result |
|---|---|---|
| **Reset pin,** read on the lead side of the 100 Ω | The pin still gives 2.0 V at 20 mA (3.3 − 1.3 V, ST DS12288 Rev 6 p. 130). 20 mA through 100 Ω is also 2.0 V. Reset needs less than 0.99 V | **Q1 and Q3 both pull, and the drive stays awake.** The brake still closes |
| STOP1, STOP2, read *before* their Schmitt chips | The pin beats the 10 kΩ input resistor | **The button and the computer's switch do nothing. Motor on, brake open** |
| Latch, W1 | Two outputs fight | Level unknown |

- **Repair:** 100 kΩ in series in every read wire. Read the STOP wires after their Schmitt chips. By hand the reset pin then rises by 3.3 V / 100 kΩ × 106 Ω = 3.5 mV.
- **Second reason:** a powered drive can push current into an unpowered board. Pins of type TT_a allow 0 mA of that (DS12288 p. 127).
- **Also state pull-downs** on RUN, ALL, PLUS and MINUS. The processor's pins float during and after reset (DS12288, notes of the pin table). PA15, PA13 and PB4 are then pulled *up*, so never use them for "run".
- *Type:* maker's specification and logic reading. *Confidence:* high for the levels, medium for the case, because the read points are not drawn.

### M2. One broken ground wire blinds both resets

The page lists "ground" as shared and stops there. The guard's R16 asks for two ground wires in the supply plug. The combined page does not repeat it.

- **What happens:** the board's current returns through the lead grounds. Q1 and Q3 then pull the reset pin only down to the *board's* raised ground. Above 0.98 V a reset is no longer sure ([STOPBOARD](../../topics/STOPBOARD.md), our simulation).
- **By hand, four joints, 10 Ω in each lead ground.** One joint trips, three brakes stay open: 3 × 6.7 W / (37.8 V × 0.9) = 0.59 A. Four times 10 Ω in parallel is 2.5 Ω. **1.5 V: reset not sure.** The 90 % is assumed.
- **One joint:** 0.2 A × 10 Ω = 2.0 V, but its own coil current ends at the trip, so the reset should recover.
- **Repair:** two ground wires, each measured. State whether the 10 Ω is fitted. Add the row to the failure table and to card 1.
- *Confidence:* medium. High that the case is missing.

### M3. "Failed reset" has no rule that works

C13 cuts the branch "only for a short or a failed reset". Three pages disagree on how the program knows.

| Rule | Healthy reset, loaded joint falling from rest | Drive that ignores its reset, 60 A |
|---|---|---|
| [Repair 5](../repairs/05-board-false-resets.md), named by C13: 4 angle steps within 15 ms | **Cuts after about 14 ms.** ½ × 56.2 × 0.014² = 0.0055 rad = 3.6 steps. No brake has gripped yet | Cuts |
| [Robot logic](robot-stop-logic.md): lead still high or pulses go on after 4 ms, else still turning 45 ms after the brake order | No cut | A failed driver chip shows *neither* quick sign. **Cut only after 45 ms: about 320 to 480 mm** |
| This page's sum: ordered after 10 ms | Not defined | 200 mm |

- *By hand for 320 mm:* cut done at 48.2 ms. At grip, 32.9 ms: 9.84 rad/s and 0.162 rad. Then 104 rad/s² for 15.3 ms: 11.4 rad/s and 0.325 rad. Stopping 0.472 rad. 0.80 × 0.4 m.
- **A rule that could work, from rest:** after 10 ms a falling joint has moved 1.8 steps. The weakest push that beats the closed brake gives 60 / 0.308 = 195 rad/s², so 6.4 steps. A limit of 4 or 5 steps lies between. A joint that was already moving needs its starting speed taken off. *Estimate, never simulated.*
- **The 200 mm also leaves out the drive's capacitors,** up to 4 ms by the guard's page. With them: about 226 mm.
- *Confidence:* high for the contradiction, low for the millimetres.

### M4. Two outputs and one stop are missing from the logic

- **The stop wire has a transistor but no equation.** In the guard it followed the latch. If only the program drives it, it is no reserve when the program is wrong. "Latch and program" needs one more gate or transistor per joint.
- **The supply order has no equation either.** Say what happens to it when the processor freezes with its pin high. As written, nothing then cuts the supply.
- **STOP1 alone is not remembered in Waking.** The quiet gate needs a *falling* W1 or B. Before the first pulses, W1 is already low. The slow clear listens only to STOP2. So the computer opens its STOP1 switch (C9), closes it again, and the drive wakes without a press.
- **RUN or ALIVE falling in Waking is not remembered either.** The logic block says "cleared when W1 or B falls". That holds only while pulses run.
- **Repair:** write both equations. Let the computer keep STOP1 open until a person has pressed stop, or feed A into the slow clear.
- *Type:* logic reading. *Confidence:* high.

### M5. Nobody says what feeds STOP1 and STOP2

This was a "must" in the [fourth review](small-stop-board-REVIEW4.md) and was closed in the guard's version 5 with separate supplies, diodes and one chip per joint. The merge keeps one line (C10).

- With several boards on one button, a STOP1 wire that touches a high level on one board can hold it high on all of them. STOP2 then stops alone.
- **Repair:** carry over the source circuit and count it, or limit this page to one board.

## Should fix

| No. | Problem | Evidence | Repair |
|---|---|---|---|
| S1 | **Opening the fourth brake can overload the 24 V supply, and now all held brakes feel it.** The guard held brakes from its own 8 V supply. Here 8 V is a chopped share of 24 V, so it sags with the rail | LM5013: **3.0 A nominal, 3.5 A maximum,** not "at least" 3 A. Its peak limit can be 3.7 A (SNVSCB3 pp. 6, 7). By hand 2.5 + 0.84 = 3.35 A at 20 °C, 3.3 + 0.84 = 4.1 A cold. At a 15 V rail a coil holds 0.52 A, under the 0.54 A report level | Shift the four pulses in time, correct their width for the rail, test cold. No issue with one joint |
| S2 | **The health wire and its chip are shared too.** W1 and the program count the same pulses. Noise that looks like pulses blinds both | Logic block. "Shared by both halves" omits it | Add it. The program must also check the pulse *rate*, and bus answers |
| S3 | **The daily press does not test STOP1.** STOP2 clears the latch and pulls reset by itself. A dead STOP1 stays hidden | C5, start sequence | Open the computer's STOP1 switch alone, with RUN high. The reset pin must fall |
| S4 | **Step 9 can pass for the wrong reason.** By C3 the program drops RUN when pulses end. Q3 then hides a dead latch path | C3, step 9 | Hold RUN high during step 9 |
| S5 | **Step 4 raises RUN without a press,** which C4 and C6 forbid | Page | Write the exception, allowed only with STOP1 or ALL proven low first |
| S6 | **The second press wakes four drives at once.** The start gate needs every B high. [STOPBOARD](../../topics/STOPBOARD.md) wants one at a time | C4, step 10 | Arm with ALL low, drop RUN on three, then raise one by one |
| S7 | **A stuck start timer is four stuck latches.** It holds every latch armed while its B is high | SN74LVC1G74 table 8-1, p. 10 | Program check: no latch may arm before the button is let go |
| S8 | **Rail voltages are not reported.** A 3.3 V regulator that passes 5 V stays hidden | C16; guard's R21 asked for it | Report 24, 12, 5 and both 3.3 V |
| S9 | **A logic rail at 5 V probably stops the joint.** Its inputs then want 0.7 × 5 = 3.5 V, and RUN gives 3.3 V | SN74LVC1G11 SCES487J p. 4 | Say "stops", not "works". It is the safe direction |
| S10 | **A dropped contactor closes the brakes, but perhaps slowly.** The minus switch may still be on while 24 V fades, so the current dies through the diode: 90 to 108 ms | Drawing; STOPBOARD brake table | Program drops MINUS at once when 24 V falls |
| S11 | The plus switch's current limit resistor is not carried over. Without it the limit is 7 to 13 A | TPS1H100-Q1 SLVSCM2D p. 6 | Take over the guard's 548 Ω |

## Failure table

One failure at a time, then a stop is needed. *Press:* the button. *Program:* it wants a stop. *Silent:* the drive freezes. **OK** = motor off, brake fast, stop remembered. The drive obeys its reset unless the row says otherwise. From reading, not simulated.

| Part and failure | Press | Program | Silent | Found |
|---|---|---|---|---|
| Health wire or its chip at a level, open | Stops at once | – | – | At once |
| **Health wire open and noisy** | OK | OK | **On, open** until the bus or angle shows it | **Hidden** |
| W1 stuck high, or its resistor open | OK | OK | On about 1 ms, then OK | Step 9 |
| W1's clear input lost | OK, by B | OK | OK | **Hidden** |
| Quiet gate stuck, latch stuck armed, start gate or start timer stuck | Off, fast, **not remembered by hardware**¹ | Same | **On, brake slow** until RUN drops, about 1 ms | Step 9 (see S4) |
| Start gate has lost its B input | OK | OK | OK. A press may arm a joint without RUN; Q3 holds it | **Hidden** |
| Gate B stuck high | OK | **On until ALL drops:** all joints stop | OK | Step 4 |
| Gate A stuck high | OK, by B | OK | OK | Step 3 |
| STOP1 chip stuck high | OK, by STOP2 | OK | OK | **Hidden** (S3) |
| STOP2 chip stuck high | OK. In Waking not remembered | OK | OK | Daily press |
| A, B, ALIVE, STOP wire or watcher output low | Stops at once | – | – | At once |
| ALIVE timer stuck high | OK | OK | OK. **A frozen program is missed** | Step 4 |
| Supply watcher's output open | OK. In Waking not remembered | OK | OK | Daily press |
| Plus gate or switch stuck on | OK. Up to 81 ms to grip if the current had risen | Same | Same | Coil current |
| **Minus gate, driver or switch stuck on, clamp shorted, minus wire to ground** | Off, **slow: 128 to 184 mm** | Same | Same | Next closing |
| Clamp open | OK once; the minus switch may be destroyed | Same | Same | Next closing |
| Freewheel diode open | Plus switch must absorb the coil's energy at every pulse; it may fail | Same | Same | Coil current |
| Freewheel diode shorted, plus wire to ground | 24 V collapses: **all brakes of the board close** | – | – | At once |
| Q1 dead, or the drive's 3.3 V lead open | OK, by Q3 | OK | Brake fast, **motor on about 1 ms** until RUN drops | Step 3; lead at once |
| Q3 dead | OK, by Q1 | OK. In Waking: on until ALL drops | OK | Step 4 |
| Q1 or Q3 shorted | Never starts | – | – | At once |
| **Reset lead or 100 Ω open** | Stop wire, if the drive's program lives | Same | **On, closed** until the cut | At once |
| **Reset pin held up by the processor (M1)** | Stop wire, if it follows the latch | Same | **On, closed** until the cut | **Hidden** |
| **STOP wires held up by the processor (M1)** | **On, open** | Program is the culprit | OK, by W1 | **Hidden** |
| **Board ground open (M2)** | Not sure with four joints | Not sure | Not sure | **Hidden** |
| Stop wire transistor stuck on | OK | OK | OK | Step 9 |
| Supply order stuck on | OK | OK | OK. The branch cannot be cut | Not tested |
| Processor frozen, pins held | OK | – | OK | 2.25 to 3.75 ms: all joints stop |
| Processor runs, decides nothing | OK | **On, open** | OK | Computer, through STOP1 |
| Logic 3.3 V, 5 V or the small fuse gone | Stops at once, all joints | – | – | At once |
| Processor's 3.3 V passes 5 V | Over its 4.0 V limit. Pins unknown, ALIVE should end | Same | OK | All joints stop |
| 12 V gone | Brake closes against working drives | OK | OK | Coil current |
| 24 V passes the battery | Plus switches of all joints over 40 V. Closes, perhaps slower | Same | Same | Only if reported (S8) |
| Supply switch's own capacitor open | Reset and cut together: 57.2 V, limit 54 V (our simulation) | Same | Same | **Hidden** |
| **Drive ignores its reset** | **On,** closed but overpowered | Same | Same | M3 |
| **Wrong push, healthy pulses** | OK | About 12 ms, 108 mm | Never silent | Program |
| **Brake does not grip** | Off, load falls | Same | Same | Step 7 |

¹ With a stuck latch the drive wakes when the button comes out, unless the program holds RUN low.

**No shared clock was found.** W1, ALIVE and the start timer each use their own resistor and capacitor. A slow processor clock spoils only the program's times.

## Data sheets and part count

**Every rating I reopened is on the page cited, with one correction and one caution:** SN74LVC1G00, 1G11, 1G17, 1G74, 1G123, TPS3808, TPS1H100-Q1, UCC27517, BSS138, DMN10H120SE, SMCJ58A, TLV760, LMR38020, TCAN1042HGV and DS12288 pp. 16 and 82.

- **Correction:** LM5013, see S1.
- **Caution:** the "2 kHz" of the plus switch is a row of the *absolute maximum* table (p. 4). 200 Hz is far below it.
- **Not checked:** ES1D, the mayr sheets, and the count of 75 pins.

**The sums are right:** 19 + 12 = 31 and 4 × 19 + 12 = 88. **The list is one short per joint** if the stop wire follows latch *and* program (M4): **32 and 92.** M1 adds resistors only. M5's diodes and chips come on top and sit beside the computer. The four supplies are left out here and in both older counts.

## Is it really better than the watching board alone?

| Case | Watching board alone | Combined | Better |
|---|---|---|---|
| Drive freezes | Brake by hardware at once. Reset by program after 3 ms, else by a timer after 45 ms | Both by hardware in 0.55 ms | **Combined** |
| Button, with one stuck chip | Not shown | Works, on paper | **Combined** |
| Drive ignores reset; brake does not grip; minus switch shorted; wrong push with pulses | Bad | Just as bad | Equal |
| **Program dies, drives healthy** | Drives hold until the brakes grip: about 0 | **Every joint of the board drops 16 mm** | **Watching** |
| Press while an arm sinks at 2 rad/s | About 4 mm, if the drive brakes | 59 mm | **Watching** |
| Health wire breaks | Brake, then a pause | Reset, turn count lost, 16 mm | **Watching** |
| Parts, one and four joints | 22 and 61 | 32 and 92 | **Watching** |

- **One claimed advantage is too strong.** "No program between button and reset" is not new. The watching board's button already drops its run latch without a program, and timers do the rest (STOPBOARD, "The two boards"). What is new: *no single chip* sits there, and no 45 ms wait.
- **The price falls on the likelier fault.** Programs under development probably stop more often than chips fail. That is a judgement, not a measured rate.
- **A cheaper middle way:** keep the 45 ms timer for ALIVE only. A dead program then closes the brakes at once and resets later. Silence and the button still reset at once. Cost: one timer per board and up to one gate per joint. This also removes part of the conflict with the robot logic. *Not simulated.*

**Advice.** For a first loaded joint with nobody in reach: yes, better, *after* M1 to M4, about 6 in 10. For the robot: not shown. Card 2 must include "program dies while four healthy joints hold" and "health wire breaks", or it will favour this board by leaving out its two weak cases.

## Add to card 1 (light, priority 1)

| Planted | Expected by hand | Would change our minds |
|---|---|---|
| Every processor pin, read pins included, high, then low, then floating | With 100 kΩ: no change to any stop | Any motor on after a press |
| Board ground raised by 1.5 V | Reset not sure. With two wires: cannot happen from one break | – |
| STOP1 alone opened and closed in Waking | Today: drive wakes. After M4: stays off | Still wakes |
| RUN held high through silence | Hardware alone resets and remembers | It does not |
| Healthy fall from rest, then a 195 rad/s² push | No cut, then a cut | Either one wrong |
