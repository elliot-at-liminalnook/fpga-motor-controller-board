# Suggested edits: board/GUIDE.md, section 3 "The gate driver"

Read as an owner new to power electronics. Fifteen edits. Line numbers are from
board/GUIDE.md as of 2026-12-10. Nothing in the project was changed. Datasheets
were not re-read for this pass. Where an edit asks for a page or a condition,
whoever applies it should look it up in the datasheet, not take it from here.

## 1. "Forgets them every time ENABLE goes low" disagrees with sections 2 and 7 (line 285-286)

Original: "It forgets them every time its ENABLE pin goes low."

Suggested: "It forgets them whenever its ENABLE pin stays low long enough for the
chip to go to sleep (up to 1 ms, DRV p12 and p53; see [7](#7-stop-line-and-watchdog))."

Why: section 2 (line 210) says "stays low", and section 7 (line 838) gives up to
1 ms to fall asleep. "Goes low" suggests that even a short pulse wipes the
settings. Line 476 ("the driver sleeps whenever ENABLE is low") needs the same fix.

## 2. "Registers" here are not the 16-bit FPGA registers of section 1 (line 285)

Original: "Its settings live in **registers** (small memories inside the chip)."

Suggested: "Its settings live in its own **registers** (small memories inside the
driver chip, 11 bits each). These are not the FPGA's 16-bit registers that the
host reads and writes ([1](#1-the-whole-board-in-one-page), [11](#11-the-host-side))."

Why: section 1 (line 87) has already defined "registers" as 16-bit numbers held in
the FPGA. A newcomer meets two meanings of the word.

## 3. "High current" has no figure or condition (line 287-288)

Original: "**the board must not be run at high current until the FPGA writes them.**"

Suggested: name the limit and why, for example: "**the board must not be run hot
or fast-switching at load until the FPGA writes them:** at the reset settings a
switching edge can lift the off gate by up to 1.8 V, which a MOSFET above about
87 °C may treat as 'on' (section 2, 'Open: the gate drivers run on their reset
values'), and the turn-off spike can reach 197 V on a 100 V part (table below)."

Why: "high current" is not defined anywhere. The two reasons given elsewhere are
temperature (the gate bump) and the turn-off spike.

## 4. "About 10 V" reads as the switching threshold (line 316)

Original: "To turn the upper MOSFET on, its gate must be about 10 V *above its
source*, so above the bus itself."

Suggested: "To turn the upper MOSFET fully on, its gate must be about 10 V *above
its source* (the on-resistance in section 2 is quoted at 10 V). That is above the
bus itself."

Why: section 2 gives the threshold as 2.2 V. Without "fully", the 10 V and 2.2 V
figures look like they contradict each other. Splitting the sentence also helps.

## 5. The charge pump's 10.5 V and 25 mA have no condition (line 326-327)

Original: "It is held at the bus voltage plus 10.5 V and can supply 25 mA on
average (DRV p34, section 8.3.1.3)."

Suggested: "It holds its output (pin VCP) about 10.5 V above the bus [typical or
minimum: check DRV p34 or the electrical table] and can supply 25 mA on average
[state the condition, for example the VDRAIN range, from the same page]."

Why: the 9.9 mA against 25 mA margin (line 363) depends on whether 25 mA is a
typical or a guaranteed figure. This also introduces the pin name VCP, which
the capacitor table uses without explaining it.

## 6. The pin names in the capacitor table are not explained (lines 333-341)

Original: "On this board the driver's two supply pins for this, VM and VDRAIN, are
both joined to the bus"

Suggested: "On this board the driver's two supply pins for this, VM (the chip's
main supply) and VDRAIN (where it senses the bus, at the upper MOSFETs' drains),
are both joined to the bus. In the table, VCP is the charge pump's output, CPH and
CPL are the two ends of its switched capacitor, and VGLS is the low-side gate
supply." [check each pin's role against the pin table, DRV p8]

Why: VCP, CPH, CPL and VDRAIN appear in the table with no explanation, and VGLS
only in passing.

## 7. The BST paragraph: a double negative, and an unexplained file (lines 351-356)

Original: "That leaving those two pins open is safe has **no reference** in the
datasheet: logged as unverified in `board/channel/circuit.py`."

Suggested: "The datasheet does not say whether BST and SW may be left open when
the regulator is shut down. That is logged as unverified in
`board/channel/circuit.py` (the earlier one-channel board, whose driver circuit
this board copies)." Also explain RT/SD the first time: "its RT/SD pin (the
regulator's frequency-setting and shutdown pin)".

Why: the sentence is hard to read. The guide's sources are otherwise
`board/dual/`, so a reader will not know what `board/channel/` is. RT/SD is not
explained.

## 8. 165 nC has no source or condition (line 360-361)

Original: "With the most charge this MOSFET's gate can need, 165 nC:"

Suggested: "With the most charge this MOSFET's gate can need, 165 nC (IPB027N10N5
datasheet, maximum total gate charge Qg, page and test voltage to be cited):"

Why: every other MOSFET figure in the guide cites a page. A gate charge depends on
the gate voltage it is measured at.

## 9. Driver heat: say these are TI's maximum figures, and match section 2 (line 368-372)

Original: "it is warm: about 1.9 W per driver at 50.4 V ... That lesson proposes,
but does not make, a change that would bring it to about 0.8 W."

Suggested: "it is warm: about 1.9 W per driver at 50.4 V at TI's maximum figures
(1.44 W typical) ... That lesson proposes, but does not make, feeding VM from the
board's 12 V, which would bring it to about 0.8 W (section 2, 'Where the heat goes')."

Why: section 2 (line 250) gives 1.92 W at maximum and 1.44 W typical. Without the
condition, the reader cannot tell which one this is. Section 2 also names the change,
and this section should too.

## 10. TDRIVE sentence does two jobs and is unclear (line 381-382)

Original: "**TDRIVE** is how long the driver keeps applying that current, and holds
the other gate of the pair firmly off (DRV p37)."

Suggested: "**TDRIVE** is how long the driver keeps pushing or pulling that set
current. During that time it also holds the other MOSFET of the pair firmly off
(DRV p37). The proposed setting is 2000 ns (register 4, below)."

Why: it is unclear whether "holds" belongs to TDRIVE or to the driver. The value
appears only in the table, later.

## 11. "Only one under 100 V" depends on the assumed 10 nH (line 410-411)

Original: "Of the five settings that lesson compares, 300 / 300 mA is the only one
that keeps the MOSFET under its 100 V rating."

Suggested: "Of the five settings that lesson compares, 300 / 300 mA is the only one
that keeps the MOSFET under its 100 V rating, with the assumed 10 nH of stray
inductance. Its margin is 5 V (95 V). A layout with more inductance than that
would use the margin up."

Why: the conclusion depends on a figure that is not measured (line 404-405, 484),
and 95 V against 100 V is a small margin.

## 12. The 469 ns versus 417 ns point leaves out the driver's own 400 ns dead time (line 414-418, 459)

Original: "the real pause becomes longer than the FPGA's figure"

Suggested: add: "The driver also adds its own dead time, 400 ns in the proposed
register 5. Whether that adds to the FPGA's 417 ns or overlaps it is not stated
by TI (section 2, 'Dead time': unverified)."

Why: the table (line 459) brings in a second dead time without saying how it
relates to the FPGA's. Section 2 (line 202) says the answer is unknown and that
it changes the diode heat from 1.17 W to about 2.2 W.

## 13. VDS trip currents: say which on-resistance each figure uses (line 434-436)

Original: "earliest trip, on a MOSFET at 175 °C: 95 A ... latest trip, cold: 275 A."

Suggested: "earliest trip, on a MOSFET at 175 °C with its largest on-resistance
(about 6.3 mΩ [cite the datasheet's curve]): 95 A ... latest trip, at 25 °C with
its typical on-resistance (about 2.2 mΩ [cite]): 275 A. Both ignore the tolerance
of VDS_LVL itself [cite DRV, or say unverified]."

Why: "cold" has no temperature. The 0.6 V ÷ current figures imply about 6.3 mΩ
and 2.2 mΩ, but section 2 gives only 2.7 mΩ (maximum, 25 °C). A reader cannot see
where either number comes from.

## 14. OCP_DEG, CSA, "until cleared" and CBC are not explained before the table uses them (lines 428, 456-463)

Original: "for longer than a set time, **OCP_DEG**," / "| 5 OCP Control | ... a
trip stays off until cleared ..." / "| 6 CSA Control |" / "CBC is a bit that ..."
(after the table)

Suggested: "for longer than a set time, **OCP_DEG** (OCP: over-current protection;
DEG: deglitch, the time a reading must last before it counts)". Before the table:
"CSA is the driver's built-in current sense amplifier. CBC (cycle by cycle) is a
bit that decides whether a new switching command can clear a short-circuit trip.
With CBC = 0 a trip stays off until the FPGA clears it [say how: over SPI, or by
pulsing ENABLE, with a DRV page]." Also: "Words are written in hexadecimal (base
16, marked 0x)."

Why: four abbreviations, hex notation and "until cleared" all appear in the table
before they are explained, or are never explained.

## 15. "Pull-up" is used without being explained (line 446-448)

Original: "with a 2.2 kΩ pull-up (R14 / R63) that keeps it unselected while the
FPGA is not driving it."

Suggested: "with a 2.2 kΩ **pull-up** (a resistor to the 3.3 V supply that holds a
wire high when nothing drives it; R14 / R63), which keeps it unselected while the
FPGA is not driving it."

Why: this is the first use of "pull-up" in the guide. It is not explained until
the encoder section (line 1002), and it is not in the glossary.
