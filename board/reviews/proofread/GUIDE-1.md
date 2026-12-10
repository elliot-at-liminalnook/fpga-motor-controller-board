# Suggested edits: board/GUIDE.md, section 1 ("The whole board in one page")

Read as an owner new to power electronics. Read-only review; nothing in the project was changed. Line numbers are those of board/GUIDE.md on 2026-12-10.

## 1. Contradiction: bus trip level (line 67 vs line 653)
- Original: "The bus level is 60.3 V on paper, and 58.2 to 63.1 V once every part's tolerance is counted"
- Problem: section 5 (line 653) says the trip level is 60.6 V; 60.3 V is the same sum with the 3.3 V rail assumed exact, while the real rail is 3.318 V.
- Suggested: "The bus level is 60.6 V with the 3.3 V rail at its real 3.318 V (60.3 V if the rail were exactly 3.3 V, the figure the lessons use), and 58.2 to 63.1 V once every part's tolerance is counted"

## 2. Contradiction: which voltage rating limits the board (line 53 vs line 626)
- Original: "six IPB027N10N5 MOSFETs, a 100 V part"
- Problem: section 5 (line 626) says the bus must stay "under the 80 V the parts are rated for". A newcomer reading 100 V here will think the limit is 100 V.
- Suggested: "six IPB027N10N5 MOSFETs, a 100 V part (...). The MOSFETs are not the weakest part on the bus: other parts on it are rated for 80 V, so 80 V is the board's limit ([5. Protection](#5-protection))." (Name the 80 V part from section 5's source when editing.)

## 3. Contradiction / incomplete: watchdog time (line 78 vs lines 849, 863)
- Original: "If the kicks stop for about 1 ms, or the stop line says stop, both channels are switched off"
- Problem: section 7 gives 1.0 to 1.1 ms to notice, then up to 1 ms more for the gate driver to fall asleep: up to about 2.1 ms in all.
- Suggested: "If the kicks stop for 1.0 to 1.1 ms, or the stop line says stop, both channels are switched off. Switching off can take up to about 1 ms more, while the gate driver falls asleep, so up to about 2.1 ms in all ([7](#7-stop-line-and-watchdog))."

## 4. Apparent contradiction: what the fuse is for (line 50 vs line 148)
- Original: "It is there for a short on the board, not for overload"
- Problem: line 148 says "The fuse cannot break a battery short". A newcomer may read these as contradicting each other.
- Suggested: "It is there to open if something on the board shorts, not to protect against overload. It does not protect the battery leads: a short on the leads, before the fuse, needs a second fuse at the battery's own terminals ([5. Protection](#5-protection))."

## 5. Number without its condition: 76 A (line 70 vs line 193)
- Original: "76 A with the rotor held still (2.33 N m with the lesson's motor)"
- Problem: section 2 says the current limit after reset is 70 A, not 76 A, because of ripple. "The lesson's motor" is not identified, and "N m" is not explained.
- Suggested: "76 A with the rotor held still, which gives 2.33 N m (newton-metres, a measure of torque) with lesson 15's test motor (39 mΩ and 16 µH a winding). The FPGA's current limit after reset is 70 A, a little lower, to leave room for ripple ([2](#2-the-power-stage))."

## 6. Number without its range or target (line 73 vs line 244)
- Original: "Heat: the bare board, in still air at 40 °C, holds about 23 A in each channel with both running"
- Problem: section 2 gives the range (14 to 30 A, depending on assumptions) and says this is below the 30 A the board is meant to give all day. Section 1 gives neither, so the reader cannot tell it is a shortfall.
- Suggested: "Heat: the bare board, in still air at 40 °C, holds about 23 A in each channel with both running (14 to 30 A, depending on assumptions). That is below the 30 A all-day target, so a heatsink is expected to be needed."

## 7. Vague number: "thousands of times a second" (line 35)
- Original: "decides, thousands of times a second, when each switch turns on"
- Problem: line 43 gives the exact figure, 20 kHz. "Thousands" understates it by ten.
- Suggested: "decides, 20,000 times a second, when each switch turns on"

## 8. Unexplained term: duty cycle (line 43)
- Original: "How long it stays connected to + in each cycle sets the average voltage on that motor wire."
- Problem: section 2 (line 189) uses "duty cycle" without defining it; this is where it should be introduced.
- Suggested: "The share of each cycle it stays connected to +, called the **duty cycle**, sets the average voltage on that motor wire: 50 % duty on a 50 V bus gives about 25 V on average."

## 9. Unexplained terms: bulk capacitors, mF (line 52)
- Original: "Each channel has six 100 µF bulk capacitors beside its bridge (...). That is twelve in all, 1.2 mF."
- Suggested: "Each channel has six 100 µF **bulk capacitors** beside its bridge (...): large capacitors that supply the bridge's sudden current pulses so the battery leads do not have to. That is twelve in all, 1.2 mF (millifarads; 1 mF = 1000 µF)."

## 10. Unexplained terms and missing condition: the battery model (line 57)
- Original: "The simulations assume a 12-cell battery: full at 50.4 V with 0.05 Ω of resistance, and low at 36 V with 0.10 Ω"
- Problem: "resistance" here is the battery's internal resistance, which a newcomer will not know; the cell type is not stated.
- Suggested: "The simulations assume a 12-cell lithium battery (4.2 V a cell when full; check the cell type in `sim/15_limits/README.md`): full at 50.4 V, low at 36 V. A battery acts like a voltage source with a small resistance inside it, so its voltage sags as current is drawn: 0.05 Ω when full, 0.10 Ω when low."

## 11. Unexplained term: gate (line 63)
- Original: "A MOSFET's gate must be charged to switch it on."
- Suggested: "A MOSFET's **gate** is its control pin. It behaves like a small capacitor that must be charged to switch the MOSFET on and discharged to switch it off."

## 12. Sentence too long: the hardware trip (line 67)
- Original: "Above about ±80 A in a phase, or about 60 V on the bus, they switch the bridge off within microseconds, without waiting for the FPGA (...)."
- Problem: the bullet packs four ideas and five part numbers; "they" is ambiguous; section 2 gives the exact current level, 79.7 A, and lesson 14 gives 2.08 µs.
- Suggested: split into "If a phase carries more than about 80 A either way (79.7 A exactly), or the bus rises above about 60 V, the comparators set the latch. The latch switches the bridge off within about 2 µs (2.08 µs in lesson 14), without waiting for the FPGA."

## 13. Sentence too long: CAN parts (line 79)
- Original: "The parts: an **isolator** U45 (ISO7763, which passes signals across without any wire joining the two sides' grounds), a CAN transceiver U46 (TCAN1044AV), two gates U54 and U55 for the stop line, two CAN sockets J7 and J8, and J9, a jumper fitted only on the last board of the cable, which puts the 120 Ω end-of-cable resistor across the bus"
- Problem: one 60-word sentence; "transceiver" is unexplained; "bus" here means the CAN cable, while everywhere else in section 1 "bus" means VBUS.
- Suggested: make it a sub-list: "- U45, an **isolator** (ISO7763): passes signals across without any wire joining the two sides' grounds. - U46, a CAN **transceiver** (TCAN1044AV): turns the FPGA's logic signals into the cable's signals and back. - U54, U55: two gates for the stop line. - J7, J8: two CAN sockets. - J9: a jumper, fitted only on the last board on the cable, that connects the 120 Ω resistor every CAN cable needs at its end." Replace "across the bus" with "across the CAN cable" to keep "bus" for VBUS.

## 14. Unexplained terms: logic cells, meeting a clock (line 85)
- Original: "The design uses 78 % of the chip's logic cells and meets its 36 MHz clock with the open-source tools."
- Suggested: "The design uses 78 % of the chip's **logic cells** (the small building blocks the FPGA's logic is made from). The open-source tools report that every signal arrives in time for the 36 MHz clock (36 million steps a second), which is what 'meets its clock' means."

## 15. Unclear reference and unstated condition (lines 145 and 156)
- Original (145): "does not yet have the 22 parts the audit added"
- Suggested: "does not yet have the 22 parts added by the audit of 2026-12-10"
- Original (156): "`board/dual/BOM.md` (parts, about $224 for one board)"
- Suggested: "`board/dual/BOM.md` (parts, about $224 for one board: parts only, at one-off prices on the date and from the supplier the BOM states; the bare circuit board and assembly are extra)" (check BOM.md for what the figure includes before editing).
