# Second opinion 3 of 3: noise, static, dust and moisture

**Six changes stand, all cheap and all with a correction. A seventh, shading the n1, was already voted in. Four fall. None changes what the project buys.** The most useful correction: the new timer parts should be 24 kΩ and 10 nF, not 20 kΩ, and the same limit should cover all four timers on the stop board.

*2026-12-23. Lens: consequence. I assumed each finding is true and asked whether the change fixes it, what it breaks, and whether the project already handles it. Reading and hand sums only; nothing was built or measured. I did not read the other two reviews. Reviewed: [REPORT](REPORT.md).*

**Terms.** *Timer*: a chip that gives a pulse of set length, here used to notice that something went quiet. *K*: the timer's factor in pulse = K × R × C. *Blind timer*: one that never times out. *Bleed resistor*: joins the metal frame to battery minus. *Shield*: a metal layer round a cable.

## Votes

| Finding | Change | Verdict | Own evidence |
|---|---|---|---|
| 1, 8 | Limit of use: indoors, dry, clean; wait after a cold trip | **Uphold with correction** | mayr B.8981.EN p. 13, opened. It gives no humidity figure. Make "nothing wet, no condensation" the rule. Label 30 and 70 % as our advice |
| 1 | Keep fan air off the brake | **Not upheld** | The same page names forced convection as a remedy for condensation. No source says a fan harms the brake |
| 2 | Shade the n1 | **Uphold, already decided** | `field/SECOND.md` finding 6, 3 of 3. The edit is written in `library/pages/PACKAGE.md` line 62 |
| 2 | Shield every drive from dirt | **Uphold with correction** | moteus `mechanical-setup.md`, "Protection from debris". Use a screen or baffle, not a sealed box: PACKAGE cools the x1 and n1 with fans |
| 3 | Cover the debug plug and unused signal plugs | **Uphold with correction** | The debug plug is not spare. Our reset lead uses pins 2, 4 and 6 (STOPBOARD lines 65–67). Cover the *mated* plug and both ends of that lead |
| 4 | Health timer: 20 kΩ and about 10 nF | **Uphold with correction** | K falls with the larger capacitor (TI sheet, figure 5-6). Use 24 kΩ. Limit the resistor in U1, U3 and U4 too |
| 5 | Leave room for ferrites; test 470 Ω against 10 kΩ | **Not upheld** | No failure of ours to fix, and nobody tested 10 kΩ or 38 V. Rings for 24 joints weigh about 0.7 kg (emission page, estimate) |
| 6, 7 | Short, tied motor wires; twisted supply pairs; leave gate settings alone | **Uphold with correction** | I found no such rule in PACKAGE or FIRSTJOINT by word search. Limit twisting to fixed runs until a moving cable is tested |
| 9 | Leave room for a capacitor from motor body to drive minus | **Not upheld** | The capacitance it depends on is unknown, and a shorted capacitor bonds the frame. Measure first |
| 10 | Add no 24 V diode to the CAN wires | **Not upheld as a change** | True, but STOPBOARD's parts list has no such diode. Record one line |
| 11 | Say how to join a shield | **Uphold with correction** | For the health wire, join it at the stop board only. See below |

## Details

### 4. The timer change works, but not with the values given

**The factor changes with the capacitor.** I read figure 5-6 of the TI SN74LVC1G123 sheet (SCES586E, p. 9) by eye at 3.3 V. K is about 1.11 at 1 nF and about 0.98 at 10 nF. The project uses 1.15.

| Parts | Nominal | With 25 % allowed |
|---|---:|---:|
| 200 kΩ, 1 nF (today) | 1.11 × 0.200 = 0.222 ms | 0.17 to 0.28 ms |
| 20 kΩ, 10 nF (report) | 0.98 × 0.200 = 0.196 ms | **0.147** to 0.245 ms |
| **24 kΩ, 10 nF** | 0.98 × 0.240 = 0.235 ms | 0.176 to 0.294 ms |

- The low end of 0.147 ms still clears the longest healthy gap of 0.103 ms, but it breaks the 0.17 ms floor in STOPBOARD line 280. 24 kΩ keeps it.
- **No new timing trouble.** Figure 5-7 gives a minimum retrigger time of about 1 µs at 10 nF, against about 0.14 µs at 1 nF. Our circuit file studies pulses at 30 kHz, which is 33 µs apart.
- **Leak needed to blind it:** the trip level would be 1 − e^−0.98 = 62 % of the supply. 24 × 0.62 ÷ 0.38 = about 40 kΩ, against about 400 kΩ today. The trip level is still an assumption.

**The report fixes one timer of four.** STOPBOARD's parts table gives U1, U3, U4 and U5 the same chip. If they are built that way, a leak across the capacitor fails each in the bad direction:

| Timer | If blind |
|---|---|
| U1, processor alive, 3 ms | A frozen processor is not noticed by hardware |
| U3, delay to reset, 45 ms | The hardware reset never comes |
| U4, delay to cut, 4 ms | The hardware cut never comes |
| U5, health pulses, 0.23 ms | Lost pulses are not noticed by hardware |

**U3 and U4 are not settled.** Our simulation builds them as plain resistor-capacitor delays of 100 kΩ with 0.45 and 0.043 µF (`circuits.py`, `chain`). The [stop board watching page](../../stopboards/watching.md) finding 10 already reports this mismatch. In that version a leak to ground shortens the delay, so reset could come before the brake grips. A leak to 3.3 V below about 270 kΩ could stop the delay ending: 100 × (3.3 − 0.89) ÷ 0.89.

**Rule to write, whichever circuit wins:** no timing resistor above about 50 kΩ on this board. By hand, 47 kΩ and 1 µF give about 45 ms in the timer chip at K = 0.96 (read at 0.1 µF; the sheet has no 1 µF curve). The simulated version needs its capacitor raised in step.

**How much it matters: a little.** The break-by-break walk already counts a timer stuck at "healthy" as *kept, noticed at the next start*. The start test stops the pulses and checks that chip and processor both see it (STOPBOARD, "Test at every start"). The processor also times the pulses itself. The gap left is one wet board that upsets both while running. Two part values are a fair price for that.

**Cheaper test.** Skip the breadboard card as a high priority. With 24 kΩ, measure the four pulse lengths on the first real board.

### 3. Covering the plug

- **What a shock does today:** the drive resets and lets go, the pulses stop, and U5 closes the brake. That is an unwanted stop with a short drop. It is not an uncontrolled push.
- **So the cover prevents a nuisance and possible damage,** not a new danger. It is still worth doing, because it costs almost nothing.
- **What the report misses:** a cap cannot go on a plug in use. The housing must cover the mated plug. The lead carries the same reset pin to our stop board, so that end needs the same cover.
- **Do not use tape.** The static page itself says to keep tape and plastic away from bare boards. Use the housing wall or a fitted cap.
- **One bracket can do two jobs:** `wiring/wear.md` line 53 already asks for a bracket to hold this plug.

### 1. Fan air and the brake

- mayr p. 13 warns of condensation and suggests forced convection, heating or a drain screw. A rule that bans moving air removes the first remedy.
- The ban on compressed air (p. 26) is a cleaning rule. It says nothing about a cooling fan. The environment page calls the fan point "our inference".
- A walled-off brake also keeps its own heat: 6.7 W while held open (p. 15). Full torque is stated only up to 60 °C.
- **Keep instead:** the change already voted in [brakes/SECOND](../../brakes/SECOND.md), a contact-free shield against gear grease. Add: do not aim a dirty outlet straight at the lining.

### 1, 8. Limit of use

- **It fixes a real gap.** `library/MISSED.md` line 14 already asks for this statement and has no text.
- **Part of the risk is already caught.** The start test pushes against the closed brake, then checks a small motion. A slipping brake fails the first step. A seized one fails the second.
- **What is not caught:** water on live boards. The waiting rule is the only cover, so keep it.
- **New failure if copied as is:** a hard 30 % floor stops the robot in many heated rooms in winter. No brake or drive source asks for it. Write it as "dry air makes more static".

### 6, 7. Wires

- **Mostly true already.** By default the maker's own angle sensor needs the drive centred about 2 mm from the rotor magnet (`mechanical-setup.md`). A drive mounted that way sits at the motor.
- **What is new:** tie the three motor wires, and run supply plus and minus as a twisted pair.
- **What it can break:** a thick twisted pair is stiffer where a joint bends. `wiring/wear.md` line 55 asks for a loop at the joint. Twist the fixed runs. Through the joint, keep plus and minus side by side in one sleeve until a bend test says more.

### 11. Shield

- STOPBOARD's noise model for the health wire is *electric* pickup, in pF per metre. The emission page says one joined end still stops much of that kind. Its 0 dB figure is for *magnetic* pickup.
- Joining both ends makes the shield a second minus wire. If the real minus opens, supply current flows in it. The heavy branch peaks at 77 A.
- **Wording:** "If a shield is needed, join it to ground at the stop board only. Test before joining the far end." I did not open the NASA paper, so confidence is medium.

### 5, 9. Ferrites, bleed resistor, capacitor

- Nothing here tells a builder to act now. The report itself calls the trend "low" confidence for us and the capacitor "unsettled".
- The housing is not drawn, so reserving space decides nothing yet.
- **Cheaper:** when the first motor is owned, measure winding-to-body capacitance and whether the screws touch bare metal. Both are unpowered. Decide after that.
- The laboratory test of 470 Ω against 10 kΩ should wait until our own robot shows a static fault.

### The card marked "first" is largely answered

The report wants "a drive that ignores reset" simulated first. Two studies already cover close cases:

- STOPBOARD's walk has a shorted transistor that ignores reset and the stop wire. The supply cut ends the push at 13.0 ms.
- [VIRTUALJOINT](../../../topics/VIRTUALJOINT.md) line 209 runs an output stage that ignores "off" with a broken reset lead. The cut ends the push at 30 ms, and without the cut it never ends. That is one machine and one moment.

Rule 4 cuts the branch if the joint still moves 9 ms after a reset, whatever the reason. The named fault adds little. **Move the card from "first" to low.**

## What I could not check

- Whether the timer's trip level is what the sum assumes. TI does not print it in the parts I read.
- The NASA, Chin and Ljubljana figures. I took them from the report, as this lens requires.
- Whether any fan in our design would blow at the brake. The housing does not exist.
