# Suggested edits: board/GUIDE.md, section 7 "Stop line and watchdog"

Read as an owner new to power electronics. Line numbers are those of board/GUIDE.md at the time of reading. Nothing was edited.

## 1. Line 832: "voltage" where the evidence is about current
- Original: "the bridge starts again by itself, with far too much voltage (lesson 21)."
- Suggested: "the bridge starts again by itself, and its first pulses are far too large: the current reaches the 80 A trip within about 50 to 75 µs (lesson 21, see the table below)."
- Why: the table at lines 879 to 883 gives trip currents and times, not a voltage. A newcomer cannot tell what "too much voltage" means or how bad it is.

## 2. Lines 849 and 865: simulated time shorter than the watchdog's own minimum
- Original (865): "with the FPGA's clock stopped, `WDT_OK` fell and both bridges were off 0.94 ms later (lesson 14)."
- Suggested: "with the FPGA's clock stopped, both bridges were off 0.94 ms later (lesson 14). This is shorter than the 1.0 to 1.1 ms above because [state the reason: e.g. the time is counted from the clock stop, not from the last kick / the lesson's model uses a different R and C]. Lesson 14's model switches the gates off the moment ENABLE falls, so it leaves out the driver's own up to 1 ms."
- Why: line 863 says the one-shot lasts 1.0 to 1.1 ms; a reader sees 0.94 ms and assumes a mistake. The reason needs checking in sim/14_closed_loop/README.md before the wording is fixed.

## 3. Line 849 contradicts section 1, line 78
- Original (section 1): "If the kicks stop for about 1 ms, or the stop line says stop, both channels are switched off"
- Suggested (section 1): "If the kicks stop for about 1 ms, or the stop line says stop, both channels are switched off, within up to about 2.1 ms in all once the gate driver's own sleep time is counted ([section 7](#7-stop-line-and-watchdog))."
- Why: section 7 line 849 gives up to 2.1 ms for the watchdog path; section 1 reads as if 1 ms is the whole delay.

## 4. Line 855: "the cable's far side has power" is unclear
- Original: "U55 drives `RUN` high only when the wire is held high and the cable's far side has power"
- Suggested: "U55 drives `RUN` high only when the wire is held high and the cable-side half of the isolator is powered (from the cable's 5 V)"
- Why: "far side" could mean the far end of the cable (the host). Section 8 says "far side" means the isolator's cable side; say so here.

## 5. Line 856: "one diode drop" has no number or source
- Original: "cannot lift it more than one diode drop above that 5 V."
- Suggested: "cannot lift it more than one diode drop (BAS16L forward voltage: [value] V at [current], datasheet p[n]) above that 5 V."
- Why: a number without its condition. The value must be read from the BAS16L datasheet, not filled in from memory.

## 6. Line 858: one sentence carries three ideas
- Original: "The inverter is only sure to read "run" above 3.33 V (its highest switching level, with the cable's 5 V at 5.5 V: SN74LVC1G14 p7, as cited in `circuit.py`). 3.3 V logic is not enough."
- Suggested: "The inverter switches at a level that rises with its supply. With the cable's 5 V at its highest, 5.5 V, that level can be as high as 3.33 V (SN74LVC1G14 p7, as cited in `circuit.py`). So only a wire above 3.33 V is sure to read "run", and a 3.3 V logic output is not enough."
- Why: the bracket packs the condition (5.5 V supply) and the source into the middle of the claim.

## 7. Line 864: "stalls" can be read as the motor stalling
- Original: "If either channel stalls, the flipping stops and so do the rising edges."
- Suggested: "If either channel's calculation in the FPGA stops running (for example a hung state machine or a stopped clock), the flipping stops and so do the rising edges. A motor that stalls mechanically does not stop the kicks."
- Why: to a newcomer, a "stalled" channel means a stalled motor, which the watchdog does not detect. (Check the last sentence against dual_top.v before adding it.)

## 8. Line 866: "2 A/µs" without its condition, and "35 µs" without its start point
- Original: "the current climbs at 2 A/µs and passes 80 A in 30 µs. The watchdog needs a millisecond. The trip is what stops that (35 µs, peak 84 A, lesson 14)."
- Suggested: "with lesson 14's motor ([inductance] per winding) on a [voltage] V bus, the current climbs at about 2 A/µs and passes 80 A in 30 µs. The watchdog needs a millisecond. The trip is what stops that: the bridge is off 35 µs after the clock stops, about 2 µs after the current passes 80 A, with a peak of 84 A (lesson 14)."
- Why: the rate depends on bus voltage and winding inductance; and "35 µs" next to "30 µs" reads like a 5 µs trip delay, against "about 2 µs" at line 847. Fill the bracketed values from sim/14_closed_loop/README.md.

## 9. Line 873: `run` (FPGA signal) and `RUN` (board net) look like the same thing
- Original: "`channel_core.v` sets `fpga_en = run`, and nothing that sets `run` looks at the stop line."
- Suggested: "`channel_core.v` sets `fpga_en = run`. Here `run` is the FPGA's own \"motor is running\" flag, set by CAN commands; it is not the board net `RUN`. Nothing that sets it looks at the stop line."
- Why: the section has just used `RUN` for the stop line's output; a newcomer will think `run` is that net.

## 10. Line 877 seems to contradict section 10's "No wind-up" (line 1250)
- Original: "its current-loop sums keep growing because the bridge they drive is switched off"
- Suggested: "its current-loop sums (the running totals of current error) keep growing because the bridge they drive is switched off. Section 10's guard against this (\"No wind-up\") only acts when the output reaches the voltage limit, and lesson 21 ran on older code (commit 8d0393e), so it does not help here."
- Why: section 10 says wind-up is fixed; the reader needs to be told why it still happens here. Confirm the explanation against channel_core.v and lesson 21.

## 11. Line 888: "base speed" not explained here
- Original: "\"clear faults\" is ignored until the motor has coasted below its base speed."
- Suggested: "\"clear faults\" is ignored until the motor has coasted below its base speed (the speed above which field weakening is needed; [section 10](#10-the-control-design-in-the-fpga))."
- Why: first use in this section; the term is only defined in section 10 and the glossary.

## 12. Line 892: "the same latch as a trip" is ambiguous
- Original: "Set the same latch as a trip, so only \"clear faults\" brings the motor back."
- Suggested: "Set the FPGA's fault flag that a trip sets (not the hardware latch U20/U41), so only \"clear faults\" brings the motor back."
- Why: section 1 calls U20/U41 "the latch". A newcomer will think the proposal wires SYS_OK into the hardware latch. Check which is meant in lesson 21 proposal B before editing.

## 13. Line 893: "0.2 µs" against "about 2 µs" for the same fast path
- Original: "The six commands then fall within 0.2 µs, not up to 1 ms."
- Suggested: "The six commands then fall within about 0.2 µs of `SYS_OK` falling (gate delays only, [source]), not up to 1 ms. (The 2 µs at line 847 is longer because it includes the current sensing and comparator.)"
- Why: line 847 says the fast path takes about 2 µs; the reader needs to know what each figure is measured from. The 0.2 µs needs a cited source.

## 14. Line 904: "hysteresis" unexplained, and 12.1 ns/V lacks its condition
- Original: "U44 has no hysteresis and wants an input edge of 10 ns per volt or faster (SN74LVC1G08 p5); R159 into its input gives 12.1 ns/V."
- Suggested: "U44 has no hysteresis (unlike a Schmitt input, it has a single switching level, so a slow or noisy edge can cross it several times). It wants an input edge of 10 ns per volt or faster (SN74LVC1G08 p5). R159 (10 kΩ) charging U44's own 4 pF input gives 12.1 ns/V at best, slower than that."
- Why: "hysteresis" is new here; and section 6 (line 800) gives the condition "at best with the gate's own 4 pF", which is missing here.

## 15. Missing: a released stop also wakes the driver with its settings wiped
- Original (line 838): "Low puts the driver to **sleep**: all MOSFETs off, and its settings wiped."
- Suggested addition after the "FPGA side is not done" bullet (line 873): "- **The driver also forgets its settings.** Each stop puts the driver to sleep, which wipes its registers. Because the FPGA does not see `SYS_OK`, it does not rewrite them after a release, so the driver wakes at its reset values (`fpga/dual/DRV8353.md` section 7; [3. The gate driver](#3-the-gate-driver))."
- Why: section 3 (line 478) names this hole; section 7 mentions the wipe but not its consequence, so the reader does not connect the two.
