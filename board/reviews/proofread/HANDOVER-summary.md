# Suggested edits: board/HANDOVER.md, "Where this stands" (lines 14 to 206)

Read as an owner new to power electronics. Read-only; nothing in the project was changed.
General note: the glossary ("Words used throughout", line 227) comes after the summary, so terms such as FPGA,
bus, trip, back-EMF, register 32 and FMEA are used before they are explained. Either move the glossary above
"Where this stands" or add a line under the heading: "Terms in bold are explained in 'Words used throughout' below."

## 1. Unnamed "two safety duties" (line 17)
- Original: "the FPGA design still leaves two safety duties undone"
- Suggested: "the FPGA design still leaves two safety duties undone: it never sets up the gate drivers, and it
  does not read the stop line's `sys_ok` signal (open items 2 and 3 below)"

## 2. Long, self-contradicting sentence about commits (line 18)
- Original: "most of today's work was not committed to git at 15:15. (Since 15:30 it is, in `f89fa19`, but not verified.)"
- Suggested: "At 15:15 most of today's work was not in git. At 15:30 commit `f89fa19` saved it, but nobody has
  checked that what it saved builds or passes its checks."

## 3. "34 commits behind" reads backwards (lines 35 to 36)
- Original: "git's local copy of the remote branch (`origin/mkvi-features-9xjqow`, `db853d3`) is 34 commits behind.
  Nobody checked the server itself."
- Suggested: "The last time this machine heard from the server, the server's copy of the branch was at `db853d3`,
  34 commits older than the work here. So those 34 commits may exist only on this machine. Nobody has asked the
  server since."

## 4. FMEA and hazard numbers used before they are explained (lines 37 to 38)
- Original: "Proposed answers to the failure-mode review: 51 changes, none applied ... hazards H0 to H39"
- Suggested: "Proposed answers to the failure-mode review (FMEA: a review that asks what happens when any one part,
  joint or wire fails; its 40 hazards are numbered H0 to H39): 51 changes, none applied"

## 5. Lesson 05 figure has no condition, and seems to contradict lesson 01 (lines 56 to 59)
- Original: "70 A still keeps about 6 A of room." / "at a 60.3 V bus, 70 A has about −0.35 A of room under the trip"
- Suggested: state lesson 05's bus voltage and part tolerance, e.g. "At [bus voltage, tolerance from lesson 05],
  70 A still keeps about 6 A of room. Lesson 01 below finds no room at 70 A once the bus reaches 60.3 V, so the
  6 A holds only at the lower voltage." Also say what "room under the trip" means once: "the gap between the
  current the board is allowed to carry and the current at which its own trip switches it off".

## 6. Lesson 08 jargon (lines 60 to 61)
- Original: "the FPGA's 417 ns dead time no longer covers the gate twice. The rule fails, so safety then rests on
  the driver's own handshake."
- Suggested: "Dead time is the pause the FPGA leaves between switching one MOSFET of a pair off and the other on,
  so that both are never on together. The project's rule is that this pause be at least twice the time a gate
  takes to switch. At the proposed 300 mA gate drive, 417 ns is less than that, so the rule fails. The board would
  then rely on the gate driver's own check that one MOSFET is off before it turns the other on."

## 7. A trip input measured in amps, pulse length missing (lines 62 to 63)
- Original: "a short pulse pulls the trip input down by about 11 A, not 8.3 A"
- Suggested: "a short current pulse (of [length, from lesson 11]) lowers the current at which the trip acts by
  about 11 A, not 8.3 A"

## 8. Two heatsink figures with no common condition (line 64 against line 155)
- Original: "30 A all day needs a heatsink of about 2.0 °C/W" / "a heatsink target of 1.0 °C/W"
- Suggested: explain the unit once ("°C/W: how many degrees the heatsink warms for each watt it carries away;
  smaller is better") and give the condition for each: "2.0 °C/W for 30 A per channel all day (lesson 23);
  1.0 °C/W is d09's target for [current, channels, air temperature from d09]."

## 9. "Places" and "room" never defined, and seem to clash with "78 % full" (lines 73 to 75, 99, 136, 193)
- Original: "Together that is well over the room `fit.py` allows" / "It is 78 % full" / "about 126 logic places"
  / "over `fit.py`'s 18,000-place limit"
- Suggested: on first use, "A place is one logic cell in the FPGA, as `fit.py` counts them. `fit.py` fails the
  design above 18,000 places. Today's design is 78 % full ([N] of [total] places, `board/STATUS.md`); the planned
  changes would take it to about 18,200."

## 10. "66 A" used with two meanings (line 76 against line 153)
- Original: "Two studies give different power-up values for register 32: 66 A in d05" / "a fold-back to 66 A
  summed across both motors (d04)"
- Suggested: "register 32 (the per-motor winding-current limit, 70 A after reset): 66 A per motor in d05; 60 A or
  less, perhaps 54 A, in d06" and keep "66 A summed across both motors" for d04, with a note that the two 66 A
  figures are different limits.

## 11. "pass 32, 21, 22 and 18 lines" is hard to parse (line 95)
- Original: "Lessons 17 to 20 pass 32, 21, 22 and 18 lines"
- Suggested: "Lessons 17, 18, 19 and 20 print 32, 21, 22 and 18 PASS lines respectively, and no FAIL"
  (confirm against `board/STATUS.md` that there is no FAIL).

## 12. Board cost has no condition and is contradicted later (line 98 against lines 87 to 88)
- Original: "The board costs about $224"
- Suggested: "The parts list prices the board at about $224 ([quantity, seller, date of prices]). The stock check
  of 15:45 found that figure low: the converter chip now costs nearly twice the listed price, and the surge diode
  is priced from the wrong part."

## 13. Gate-drive spike sentence packs four new terms (lines 129 to 131)
- Original: "so they run at reset strength. That gives a simulated 197 V spike on 100 V MOSFETs if the power loop
  has the assumed 10 nH"
- Suggested: "so they switch the MOSFETs as hard as the chip does after reset. Switching that fast makes a voltage
  spike across each MOSFET. The simulation gives 197 V on MOSFETs rated for 100 V, assuming the loop the current
  flows round (capacitors, MOSFETs, back) has 10 nH (nanohenries) of inductance, a figure the finished layout must
  confirm."

## 14. Back-EMF limit and speed ceiling given without source or motor (lines 146 and 152)
- Original: "a speed ceiling must keep the motor's back-EMF under 58 V" / "a speed limit of 15,660 rpm"
- Suggested: "a speed ceiling must keep the motor's back-EMF under 58 V ([why 58 V: source]). For [the motor
  d01 assumed, its rpm-per-volt figure], that is 15,660 rpm (d01)."

## 15. "35 A held in both motors" is ambiguous; "Class T" unexplained (lines 148 and 154)
- Original: "The bulk capacitors allow about 35 A held in both motors" / "one Class T fuse at the battery"
- Suggested: "The bulk capacitors allow about 35 A held continuously [in each motor / summed across both]"; and
  "one Class T fuse (a fast fuse type made for large battery short-circuit currents; see d02) at the battery".
