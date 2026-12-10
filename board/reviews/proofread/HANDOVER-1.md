# Suggested edits: board/HANDOVER.md, section 1 (lines 266 to 758)

Read as an owner new to power electronics. Fifteen suggestions, in document order. Nothing in the project was
changed, and no figure was re-checked against its source file. Where an edit names a figure, that figure needs to
be confirmed in the cited file before the edit is made.

## 1. Number with no condition (line 319)
- **Original:** "2.0 kW a channel at 50.4 V."
- **Suggested:** "2.0 kW a channel at 50.4 V (a full 12-cell battery), at the 70 A limit with [motor and
  conditions from `sim/15_limits`]."
- **Why:** the power depends on current, duty and motor. "50.4 V" is not explained as a full 12S pack.

## 2. Unexplained term (line 322)
- **Original:** "the shunts at 76 A hold the project's half-power rule only up to a 73.7 °C terminal"
- **Suggested:** "at 76 A the shunts stay within the project's half-power rule (a part may use no more than half
  its rated power) only while their terminals are below 73.7 °C"
- **Why:** neither "half-power rule" nor "terminal" is defined in section 1 or in "Words used throughout".

## 3. Unclear figures that disagree with each other (lines 331 to 332, and line 744)
- **Original:** "\"76 A held, parts at their worst\" should be FAIL, with no room under the trip, not 0.20 A.
  70 A keeps about 6 A."
- **Suggested:** "Lesson 05, part 5: at 76 A with parts at their worst, the current is 0.02 to 0.12 A *over* the
  trip (the lesson said 0.20 A under it), so the check should FAIL. At 70 A there is about 6 A to spare.
  Correction 06 puts the shortfall at 0.16 A instead (1.4)."
- **Why:** "no room" reads as exactly zero; 1.4 later gives a shortfall of 0.02 to 0.12 A (review) or 0.16 A
  (correction 06). The reader cannot match the two places.

## 4. Three heatsink figures, and an unexplained unit (lines 324 to 325, 333, 348, 717)
- **Original:** "30 A all day needs a heatsink of 2.2 °C/W or better" / "about 2.0 °C/W (1.75 to 2.1), not
  2.2 °C/W" / "d09: a 1.0 °C/W sink target"
- **Suggested:** at first use: "°C/W (thermal resistance: how many degrees the sink warms above the air for each
  watt it carries away; smaller is better)". Then one line: "Lesson 23 says 2.2 °C/W, the hand-figure review says
  about 2.0 °C/W, and study d09 sets a target of 1.0 °C/W to leave margin. The 1.0 °C/W target is the one
  proposed for the build."
- **Why:** three figures for the same thing, and a unit the owner has not met before.

## 5. Contradiction: trip range and "below 70 A" (lines 383 and 385 to 386)
- **Original:** "trip level 79.73 A with perfect parts, 74.4 to 86.1 A at the corners." ... "On a corner board
  the hardware trip can act below the 70 A the FPGA may ask for"
- **Suggested:** "Lesson 22: the trip is at 79.73 A with perfect parts, and 74.4 to 86.1 A when every part sits
  at the worst end of its tolerance (a \"corner\"). Add [the switching spike / ripple, per lesson 22], and on such
  a board the trip can act while the FPGA is still asking for less than 70 A."
- **Why:** the lowest stated trip (74.4 A) is above 70 A, so the sentence seems to contradict itself unless the
  missing cause is given. "Corner" is also unexplained.

## 6. Unexplained terms in the gate-drive recommendation (lines 356, 365, 369 to 370, 714)
- **Original:** "reset settings (1 A and 2 A gate current)" ... "the proposed 300 mA words" ... "the loop
  inductance" ... "set VDS_LVL to 0.6 V and CBC to 0."
- **Suggested:** "gate current (how hard the driver pushes and pulls each MOSFET's gate; higher switches faster
  but rings more)"; "the proposed 300 mA settings"; "the loop inductance (the stray inductance of the path from the
  bus capacitors through the two MOSFETs of one leg; it sets the voltage spike at each switch)"; "VDS_LVL, the
  voltage across a switched-on MOSFET at which the driver declares an over-current, to 0.6 V; CBC (cycle-by-cycle
  mode, in which the driver resumes on the next cycle after such a fault) off".
- **Why:** none of these are defined, and the owner must decide on them (d06). Meanings to be confirmed against
  the DRV8353 datasheet before writing, per the project's datasheet rule.

## 7. Unexplained terms and a number with no condition (lines 363 to 364)
- **Original:** "the bump on the gate held off is about 1.43 V, not 1.80 V ... Its FAIL still stands, because of
  the 197 V spike."
- **Suggested:** "the bump on the gate that should stay off (charge pushed through the MOSFET's own capacitance
  when the other MOSFET switches on, which could turn it on by mistake) is about 1.43 V, not 1.80 V ... Its FAIL
  still stands, because of the 197 V spike at switch-off [at what current and loop inductance, from lesson 02]."
- **Why:** "bump" and "held off" are jargon; "197 V" on a 50 V bus needs its condition or it reads as a typo.

## 8. Unexplained terms (lines 422 and 430 to 431)
- **Original:** "so the isolator's undefined band cannot read \"run\"" ... "`RUN`'s slow edge into the may-run gate
  breaks the gate's 10 ns/V input rule"
- **Suggested:** "so that a voltage between the isolator's clear low and clear high levels (where its output is not
  defined) cannot read as \"run\"" ... "`RUN` rises and falls too slowly for the logic gate that decides whether the
  bridge may run: its datasheet asks for edges no slower than 10 ns per volt [cite page]."
- **Why:** "undefined band", "may-run gate" and "10 ns/V input rule" are all new to the reader.

## 9. Number with no condition (lines 466 to 467 and 473 to 474)
- **Original:** "an open-collector encoder on 2 m of cable is good to 314 kHz, too slow for the fastest motor with
  2048 lines" ... "about 415 kHz, not 314 or 648 kHz"
- **Suggested:** "an open-collector encoder (one that can only pull its wire low; a resistor pulls it high) on 2 m
  of cable is good to about 415 kHz (hand-figure review; the lesson said 314 kHz). The fastest motor with a
  2048-line encoder needs [N] kHz at [rpm], so this is still too slow."
- **Why:** the "Not proven" line still says 314 kHz while the later line says 415 kHz; the needed rate is never
  given, so the reader cannot tell whether the correction changes the verdict. "Open-collector" is unexplained.

## 10. Unexplained term and ambiguous number (line 488)
- **Original:** "about 9,900 at Newark, figures from an aggregator site."
- **Suggested:** "about 9,900 in stock at Newark, a figure read from a stock-comparison site, not Newark's own
  page."
- **Why:** "9,900" has no unit, and "aggregator site" is unexplained.

## 11. Unexplained terms (lines 504 and 510 to 511)
- **Original:** "good to 65.7 MHz on seed 1 (68.7 and 71.3 MHz on seeds 2 and 3)" ... "Every delay comes from
  apicula's tables, not from Gowin. ... The multiplier blocks are untimed by nextpnr"
- **Suggested:** "on seed 1 (the starting number for the placing tool's random search; different seeds give
  different layouts inside the chip)" ... "apicula (the open project that documents Gowin chips; its timing figures
  are measured or guessed, not Gowin's own)" ... "nextpnr (the open place-and-route tool)".
- **Why:** seed, apicula and nextpnr are not in "Words used throughout".

## 12. "Places" undefined, and the room-left figures disagree (lines 503, 507 to 508, 519 to 521)
- **Original:** "18,028 of 23,040 logic cells (78 %)" ... "Room left: at most about 1,300 more places; a trial
  1,300 larger did not place" ... "The 1,300 runs from 17,436 up to the 18,759 that was seen to fail."
- **Suggested:** define "place" once ("a place is one logic cell, the FPGA's smallest unit of logic"). Then:
  "Room left: fewer than 1,300 more cells. The build of 13:48 used 18,028; a design of 18,759 did not fit. Counted
  from 18,028 that leaves at most about 730; the studies, using `fit.py`'s 18,000 limit, find 560 to 640. [Explain
  where 17,436 comes from.]"
- **Why:** "places" and "logic cells" are used for the same thing without saying so. "At most 1,300" contradicts
  "a trial 1,300 larger did not place", and the 1,300 is counted from 17,436, not from the 18,028 given three lines
  earlier.

## 13. Contradiction: the fold-back figure (lines 347, 713, 729)
- **Original:** "d04: fold-back at 66 A summed" / d04: "66 A summed across both motors (33 A each), with a budget
  that allows 60 A in both for 2 s" / w04: "a shared current budget that folds both channels to 30 A"
- **Suggested:** "d04 recommends folding back to 66 A summed (33 A each); plan w04 as drafted folds to 30 A each.
  The owner must choose one. (Fold-back: the FPGA lowers the current limit when the board has been near its limit
  for too long.) Note that 66 A here is the sum of both motors; the 66 A in d05 is register 32's per-motor limit."
- **Why:** 33 A versus 30 A is unreconciled, "fold-back" is never defined, and the same 66 A means two different
  things in d04 and d05.

## 14. Sentence too long (lines 660 to 673)
- **Original:** the paragraph beginning "Stages 1 to 3 of `BRINGUP.md` ... need no FPGA code at all, so the first
  power-up is gated by the board" (four sentences of 60 to 90 words each).
- **Suggested:** turn it into a list under three headings:
  "**Before stage 1 (first power, no module):** layout takes in the audit's 22 parts and decision 42's footprints;
  zero unrouted connections, rule-check errors and parity differences; test points; fuse copper and 2 oz rules
  settled; `make check` passes; the owner reviews the files; parts with no stock found.
  **Before stage 4 (FPGA on the board):** a loader chosen; gate-driver setup and `sys_ok` wired in; the WIP branches
  verified and merged.
  **Before stage 6 (current in a motor):** a battery fuse that can break 1206 A or more (its breaking capacity: the
  largest fault current it can safely interrupt); pre-charge; a switch and plug; a heatsink for anything above
  about 23 A held."
- **Why:** the reader has to hold a dozen conditions in one sentence; "breaking capacity" behind "break 1206 A" is
  unexplained.

## 15. Unexplained terms in the study table (lines 710 to 711)
- **Original:** "One Class T fuse (Eaton JJN-100) ... First read the JJN's clearing I²t" ... "Add a UVLO divider on
  the 12 V regulator as a safety net"
- **Suggested:** "One Class T fuse (a fast fuse type made to break very large DC faults) ... First read the JJN's
  clearing I²t (a measure of the energy the fuse lets through before it opens; what the wiring and MOSFETs must
  survive)" ... "Add an under-voltage lockout (UVLO) divider, two resistors that keep the 12 V regulator off until
  the bus is high enough".
- **Why:** Class T, I²t and UVLO are each new to the owner and appear in decisions the owner must make.
