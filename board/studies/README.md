# Decision studies and FPGA wiring plans, 2026-12-10

`d01`-`d12`: one study per decision waiting for the owner (options with numbers from datasheets and lessons, a recommendation, the check that would confirm it). `w01`-`w08`: one plan per FPGA wiring item (the change as an unapplied diff, the test that proves it, the cost in logic). Each was reviewed by a second reader who corrected the file; their notes are below. **Recommendations are Claude's; the decisions are the owner's. Nothing here is applied, and nothing was run.**

## d01-brake (decision)

Recommendation: keep the FPGA speed limit (option A) at 15,660 rpm for the D5065 and leave the chopper off this board. Below that speed the bus never passes 56.6 V, so no current reaches the surge diode. The limit leaves room for a flux error of 13.4 %, more than twice the 6 % lesson 16 measures, and costs no parts or area. Its price is speed above 1.18 × base (field weakening past about 35 A), and it does not cover a motor driven by its load, a bad speed reading, or braking with no battery. A chopper that would allow 60 A of field weakening (19,040 rpm) must sink about 35 A and 2 kW through a resistor of 1.5 Ω or less. That is far beyond lesson 04's 4 Ω, 15 A example. It costs about $9 plus a gate driver that is not priced, and roughly 700 to 1,000 mm² of a board already laid out. It also needs a heat path to the frame and a fuse against sticking on. So if the owner wants more speed or bench-supply braking, the advice is both (option C), not the chopper alone. The chopper current and power figures are my own hand estimate from a rectifier formula, not simulated, and good to about ±30 %. The study ends with the checks that would confirm each choice (lesson 21's deep case re-run, a planted flux-error case, and `check.py` part 13).

The study is at /tmp/claude-1000/s/375823816851/scratchpad/studies/d01-brake.md

**Review:** sound; corrected in the file: True.

- 58 V speed-limit default credited to lesson 21 proposal A, which says only '60 V less a margin'; the 58 V is from circuit.py FPGA_MUST and decisions.md 41 d
- Flux margin '13.4 % low' was the wrong way round: 13.4 % is how far the true flux may sit above the FPGA's figure; the FPGA's figure itself may be 11.9 % low. 'Lesson 16 finds within 6 %' is really lesson 16's check tolerance; lesson 22's 6.1 % on one board was missing
- 'Unblocks fabrication with the board as laid out' overstated: the layout is only started, partly routed and failing its checks (STATUS.md)
- MOSFET LCSC price was read on 2026-11-30, not 2026-11-29 (out/bom.csv)
- SMBJ 600 W is for the 10/1000 us test pulse, and its 100 C/W is a typical figure on the smallest recommended pads; RDS(on) 2.7 mOhm is the maximum, at 100 A
- Not said: circuit.py and 41 d give 17,390 and 21,600 rpm because they leave out the diode drops
- Lesson 04's 67.5 V worst case is for braking from 12,900 rpm. Braking from the 15,660 rpm limit with no battery is not simulated on the circuit as drawn: lesson 21 part 4's 70.3 and 74.2 V come from a rig that still has the old 100 nF trip filter
- Lesson 04's 36.5 A comes from its battery-joined run at 11,080 rpm, but it was presented as a no-battery figure
- Rectifier table: R is really 42.2 mOhm (motor plus MOSFET plus shunt), not the 39 mOhm stated; the 15,660 rpm row's 0 was not explained; the source of the 1.6 to 2.0 kW range was not stated
- Old chopper's off level: the old file says about 55.5 V, and its resistors work out to 55.44 V. The study left out that the old comparator was the spare trip comparator, and the OR gate
- The spare comparator 4's inputs are parked too, so its inputs need rewiring as well as its output

## d02-fuse (decision)

The battery short current (1206 A or more) is above the 1000 A the on-board Bel 0ACH-K100 can break, and no fuse on any board protects the MOSFETs: they are rated 664 A for about 10 µs, the fuse takes milliseconds, and the 2 µs trip is what protects them. The recommended option is one Bussmann JJN-100 (Class T) fuse at the battery's + terminal, rated 160 V DC and 10 kA DC by my reading of Data Sheet 1025, with the on-board fuse removed. This also removes the fuse-copper problem (24 % of what Bel asks for) and a new one: two fuses in series must open in the right order, and the JJN's I²t has not been read. The owner should also know that the 6 mm² battery lead is rated only 54 A (Stäubli p11) against the 61.7 to 95 A the board draws, and that the current Eaton data sheet must be read before ordering; two new datasheets are in `docs/datasheets` and their `board/datasheet-log.md` rows are written out in the study but not added.

Files:
- /tmp/claude-1000/s/375823816851/scratchpad/studies/d02-fuse.md
- /home/elliot/Projects/fpga-motor-controller-board/docs/datasheets/bussmann_jjn.pdf
- /home/elliot/Projects/fpga-motor-controller-board/docs/datasheets/littelfuse_midi_498.pdf

**Review:** NOT sound as first written; corrected in the file: True.

- MOSFET safe-area curves (IPB027N10N5 p6 Diagram 3) were read one curve off. At 1 ms the limit is about 400 A, not 250 to 300 A. At 10 ms it is about 275 A, not 170 A. DC is about 165 A. The 10 us curve allows 664 A from about 4 V to 20 V. The conclusion that no fuse protects the MOSFETs still holds.
- The 11 ms melt time at 664 A came from 5000/I^2. Bel measured the I^2t at 10 x rated current (1000 A), so that sum only holds near 1000 A. Bel's average curve on p2 gives about 25 ms at 664 A.
- The JJN-100 coverage was put as 'a pack of 5 mOhm or more at 50.4 V'. But 50.4 V / 5 mOhm = 10,080 A, which is over 10 kA. The correct limits are more than 5.04 mOhm at 50.4 V and more than 6.03 mOhm at 60.3 V. The example floor of 5 mOhm suggested for the check would fail, so I changed it to 7 mOhm.
- Recommending a JJN-60 for a 54 A lead broke the study's own rule (60 A is over 54 A). Changed to a JJN-50, with a note that the 35 to 60 A JJN fuses are ferrules needing a clip-type block.
- Hot loss of 5.5 W was the 100 A figure. At 95 A, 55 mV gives 5.2 W. Bel's table does not say at what current the 55 mV applies.
- A reversed battery was said to be 'also above 1000 A'. For a 0.05 Ohm pack at 50.4 V it is about 970 A after the diode drops; it goes over 1000 A only for a stiffer pack or at 60.3 V.
- On series coordination, 'the big fuse did not help' was too strong. The JJN still breaks the circuit. The real risk is the 0ACH arcing above its rating on the board.
- Missing point: in Option 2 the board copper (about 61,600 A^2s) and the lead are protected only by the JJN-100's clearing I^2t, which was not read. The 'copper is not the weak point' comparison had used the 0ACH's 5000 A^2s.

## d03-precharge (decision)

The study is in /tmp/claude-1000/s/375823816851/scratchpad/studies/d03-precharge.md, and nothing in the project was changed. Plugging the battery straight in puts about 800 A into the 1.24 mF of bus capacitors (1008 A at most) and stores 1.57 J. That can break the gate driver's 2 V/µs limit on its VDRAIN pin (DRV8353 p10), go over Panasonic's 100 A rush limit per capacitor (ZSU p6), and spark the plug; a pre-charge resistor of 1 to about 15 Ω, held for at least 5 RC (resistance times capacitance, the charging time constant), avoids all three with room to spare, but above about 16.7 Ω the board's own 10.8 W logic load stalls the bus near 6 V (LM5164 p14), so the 100 Ω in questions.md row 25 would not work. I recommend a 4.7 to 10 Ω pulse-rated resistor on a button around the isolator switch on the battery lead, plus two resistors on the 12 V regulator's enable pin as a cheap safety net. The anti-spark plug is not recommended as the only answer, because no maker's datasheet could be found (its resistor value and current rating are unverified) and an XT90-size plug is likely under the 95 A. Active pre-charge on the board would mean reopening the owner's cut 4 and sizing a 95 A switch (18 W in one MOSFET); its figures come from the channel board's record and were not re-read, because the PDFs are no longer in docs/datasheets.

**Review:** sound; corrected in the file: True.

- Table 'What is left at closure', 22 ohm at 36 V / 10.8 W: 'stalls at about 9 V' is wrong. 8.7 V is the unstable lower root. With the load coming on at once the bus stalls near 6 V (a 30 V step); a slow load ramp lets it settle with an 8.7 V step.
- Option 2b: 'the bus reaches the battery's voltage with no load' is wrong. With the divider the logic starts at 30 V. The meaning of the 20.7 ohm limit was explained: above it the logic cycles between 28 and 30 V.
- Option 2b and the recommendation claimed the divider also bounds 'too short a dwell / press' by V_batt - V_off. It does not: a press that is too short leaves the bus wherever it had reached. This was removed, and the 8 V bound at 36 V was added.
- The 6 V start and the constant-power load were stated as fact. FMEA H38 calls both assumptions. The 3.1 W 'typical' was cited to H38 without its correction (d), which says 3.1 W has no source. H38 correction (a), that the stall depends on how fast the load ramps up, was missing.
- Citation: the VDRAIN tie is at dual/circuit.py line 175, not 170. The study's 170 is the audit's figure from an older copy.
- Citation: the channel board's battery-entry block runs to line 876, not 866.
- Citation detail: the ZSU rush rule is on p6 of the ZSU sheet (the catalogue's p6 says the same). Panasonic's worst case is 'explosion or ignition'. The fuse's 5000 A2s is a typical figure, measured at 10 times the rating (Bel p2).
- Missing context: the rush figures were given without their voltages. From rush.py: 65 A at 50.4 V; the others at 60.3 V. The 4.3 kA spark is at 60.3 V. The real VBUS capacitor list was added (16 x 2.2 uF, 2 x 10 uF, 2 x 100 nF, not 18 x 2.2 uF), and check.py uses 1.2 mF.
- Wording: a 1 s press is about 80 time constants at 10 ohm, not 'more than 15'.

## d04-held-current (decision)

The twelve 80 V hybrid capacitors on the bus are rated 2.98 A of ripple each (zsu p2: 3.5 A × 0.85 at 20–50 kHz). Because the two channels' PWM counters run together, both motors' ripple adds in full: that limits held current to about 35.5 A in both motors, or about 66 A in one motor alone, with no margin if one capacitor is lost. Panasonic makes no 80 V surface-mount hybrid with a higher ripple rating (catalogue pp22–44), so this part is already the best on offer. Adding more of them would take 8 more cans (about 11.7 cm² of board, roughly 11 mm more board height, and a full re-route) to reach the wire's 54 A, and no seller has been found for this part number. I recommend a fold-back in the FPGA: it lowers the shared limit to a summed 66 A (33 A each) once a budget is used up, the budget being sized to row O's existing owner decision of "30 A all day, 60 A for a few seconds". It costs no board area and an estimated 100–150 LUT4 (not built), and it would be confirmed by a new `dual.py` sum, a `sim/14` run with a planted failure, a PASS in `check.py` part 13, a `build.py` fit, and later a thermocouple on a real can. The study also notes that `circuit.py` line 1292 and `decisions.md` 41 k wrongly say "half a period" for the PWM-shift alternative, where `DUAL.md` finding 5 shows only a quarter period helps.

Study written to /tmp/claude-1000/s/375823816851/scratchpad/studies/d04-held-current.md

**Review:** NOT sound as first written; corrected in the file: True.

- Row O was cited as sim/baseline_vesc6/mkvi-features.md line 418, but that file has only 81 lines. Row O is at board/features.md line 418.
- The quote 'short-circuits and ignites or explodes' comes from caution (5) on zsu p6, where it describes a can used past its service life. The warning about excessive ripple is the p6 paragraph above cautions (1) to (5), which says 'explosion or ignition incident'.
- The study said the FMEA finds that nothing would notice or clear a can failing short. That is too broad: the FMEA says a hard short is cleared by the fuse below 1000 A (line 1958). Only a resistive or leaking short is neither cleared nor seen (lines 36 and 1959).
- The study said Panasonic's catalogue has 'only four' 80 V surface-mount hybrids. It has eight: ZA and ZC each at 22, 33 and 47 uF, ZS at 82 uF and ZSU at 100 uF. There are also radial-lead ZA-A and ZC-A parts, up to 47 uF (PDF p54 and p56). The ZA ripple figure's condition was marked 'not read', but it is given: 100 kHz and 105 C (p22 footnote). The conclusion still holds: no 80 V part is rated above 3.5 A.
- The study said layout.py follows a larger BULK_CAPS by itself. It does not: the can positions come from a fixed list of six in one row (BULK_U and Y_BULK, layout.py lines 129-130), so more than six cans per channel would stop layout.py with an error.
- The study said the FPGA has no multiplier blocks to spare, with five used. The README (line 129) shows 5 of 28 used. The real limit for the fold-back is logic cells.
- One lost can with both motors at 33 A gives 3.02 A, not 3.03 A. The FMEA's 3.14 A differs from the study's 3.21 A because it scales 2.47 A rather than 2.52 A; this was left unexplained.
- The 'about 66 A' for one motor alone is an estimate that DUAL.md does not give. It also depends on the bus copper between the two rows of cans being as planned: with copper five times worse, it is about 3.5 A per can, over the rating. Neither caveat was stated.
- Lesson 22 offers 66 A as one of two fixes, and only on an unmerged branch (README line 123). The study presented it as a plain proposal. The fold-back is already on the integration list (line 5); the study said it 'joins' the list.
- Smaller inaccuracies: the quarter-period change takes a few lines in three files, not 'three lines'. The can height is 16.5 +/- 0.3 mm (zsu p1), not 16.8 mm as stated. The 13.3 x 11 mm keep-out comes from the single-channel board, while this layout spaces the cans 10.9 mm apart.
- Left out: Panasonic does give a life equation (zsu p6) and says that 10 C cooler doubles the life (p5). The study said only that there is no ripple factor for cooler air.

## d05-trip-vs-limit (decision)

The real comparison is a lowest trip of 77.6 A, measured in the FPGA's own amperes (lesson 22), against peaks of 78.2 to 78.5 A at the 70 A limit (the 63.1 V braking ripple and lesson 22's field-weakening run). The study explains why the brief's 77.5 A is a slightly wrong way to sum it: the shunt and amplifier-gain errors move the FPGA's reading and the trip together, so they cancel. On the options: 0.1 % divider resistors alone gain only +0.2 A of room. A 20.5 kΩ middle resistor gives +2.9 A (trip 83.5 A nominal, 90.2 A at most, still under the shunt's 109.5 A and the MOSFET's 127 A), but it makes the switch-off spike at a trip larger when the spike margin on the 100 V MOSFETs is already near zero on an assumed 10 nH. Register 32 at 66 A gives about 3 A of room and needs no board change. I recommend 66 A now (67 A at most), with the inductance rule written beside register 32, and the 20.5 kΩ change looked at again only after the real switching spike is measured. The check that confirms it is lesson 22's corner board rerun at 66 A with no trip and at least 2 A of room.

Files:
- /tmp/claude-1000/s/375823816851/scratchpad/studies/d05-trip-vs-limit.md
- /tmp/claude-1000/s/375823816851/scratchpad/d05/sums.py (the arithmetic used in the study; it copies lesson 22's formulas)

**Review:** NOT sound as first written; corrected in the file: True.

- Register 32 at 66 A was given as 13108 (13902 x 66/70). The host's own rule, round(66/165 x 32768), gives 13107, and the host tests would refuse 13108.
- It said identify.v caps register 32 at 70 A (copied from the lessons-dual review). identify.v never touches i_max. The study's list of what changes for option C also missed the comments, host constants and tests that hold 13902 or 70 A.
- The list of lessons that use the trip level was incomplete. Lessons 03 and 10 also read the divider from circuit.py. Lessons 02, 09 and 13, not only 15, have I_TRIP = 80 A written into their code. 'Several places' in STATUS.md and features.md is in fact once in each.
- The lowest true trip, 74.4 A, was described as lesson 22's corner 'plus' 0.18 A. It is 74.57 A less 0.18 A.
- The loop's 0.88 A of hunting was taken off lesson 22's simulated 78.5 A peak, which already includes it. That counted it twice in options A and C. Option C's room is 3.1 A (simulated case) and 2.5 A (braking hand sum), not 2.2 to 2.5 A. The trip filter's 0.6 A was written as if it adds to the peak, but it works in the board's favour.
- The shunt's 6 W rating applies with the terminals at 70 C (Bourns p1, footnote 1). The 5x power for 5 s figure is from an overload test, not a rating.
- Option B left out a cost: the DRV8353's own trip (95 A at its earliest, at 175 C, per DRV8353.md) would be clear of B's 90.2 A highest trip by about 5 %, not 18 %. The claim that a short circuit is caught first by the driver's trip was wrong: it waits 4 us and acts at 95 A or more.
- The 270 to 245 uH energy figures were credited to lesson 22. They are the study's own arithmetic at 63.1 V (269 to 246 uH). Lesson 22 printed about 249 uH at 64.5 V.
- Minor: the study said all its figures match lesson 22's, but 78.71 A does not match lesson 22's 'about 78.9 A'. The 12.9 uH minimum is measured against the nominal trip; against the lowest trip it is 16.5 uH, which the 16 uH test motor is already under. 60.3 V is the over-voltage level at a rail of exactly 3.3 V; with the real rail it is 60.6 V. Several lesson 22 line ranges were wrong.

## d06-gate-drive (decision)

I recommend writing the gate-drive words the module already holds: 300 mA on and 300 mA off (0x343 / 0x243), with VDS_LVL at 0.6 V (W5 = 0x329, or 0x129 if the driver's dead time is set to 100 ns) and CBC = 0. Leaving the driver at its reset values (1 A on, 2 A off) is not an option: by TI's own limit of 2 V/ns on the switch node (SLVSDY6A p11), it breaks that limit on both edges, turn-off by about 2.6 times. 300/300 is the only setting that stays under the MOSFET's 100 V rating with the assumed 10 nH of loop inductance (95 V, lesson 02). Its cost is more heat at high held currents, so the FPGA's power-up current limit (register 32) should drop from 70 A to 60 A or less; the motor wire already limits held current to 54 A. A later step to 600 mA off (0x344 / 0x244) should wait until the layout's loop inductance is worked out and BRINGUP test 6.8 shows the spike stays under 100 V. VDS_LVL at 0.6 V is the lowest level that cannot trip before the board's own 80 A trip when a MOSFET is at 175 °C, and CBC = 0 keeps a short-circuit trip latched under either reading of the datasheet's conflicting text (p50 / p61).

The study is in /tmp/claude-1000/s/375823816851/scratchpad/studies/d06-gate-drive.md.

**Review:** sound; corrected in the file: True.

- The CBC sentence in DRV section 8.3.6.3 is on p51, not p50 (the section starts on p50). It was cited as p50 in the source list, the table, Part 3, recommendation 4 and the bench test.
- 'ENABLE low for 1 ms' was cited only to DRV p53. The 1 ms is the most tSLEEP can be, which is on DRV p12; p53 says only that the registers reset in sleep.
- Rule 1: the 23.4 nC of Qgd is for the 61.2 V swing (60.3 V bus plus the diode's 0.92 V), not 60.3 V, so the slews are about 1.5 % low. The 1.35 factor (1.34 by recalculation) is a ratio of slew rates, not an edge time. The rule was called 'no assumption' although its figures use the driver's typical IDRIVE and the MOSFET's typical Qgd.
- The study states the 1.34 factor but never applies it. On the 10-90 % measure a 600 mA turn-off is about 2.1 V/ns, over the 2 V/ns limit. So '300/600 passes slew by a wide margin', and the slew pass for 550/600, hold only on the average figure.
- 300/300's 'under 100 V with 5 V to spare' is on lesson 02's basis of 60.3 V and 80 A. On BRINGUP test 6.8's basis of 86 A and 63.1 V, which recommendation 2 itself uses, the same 10 nH gives about 100.4 V: no spare at all.
- Recommendation 2 says 600 mA needs 'roughly 6 nH or less' on the BRINGUP 6.8 basis. The 6 nH reading was made at 80 A and 60.3 V; scaled to 86 A and 63.1 V it is about 5.2 nH. It also said 600 mA 'restores' the dead-time cover, but at 209 ns against 208 ns it only nearly does.
- The lesson 21 case said the VDS trip acts 'only when the MOSFET is warm'. A worst-case part needs about 85 °C before it may trip at 145 A and about 130 °C before it surely does (FET p8 diagram 9, read by eye).
- The latest VDS trip used 2.4 mΩ without saying this is the typical figure at 25 °C. A part colder than that trips later still.
- The features.md quote 'its level is not chosen yet' is on line 80, not line 79.

## d07-encoder5v (decision)

The 4.748 V figure understates the problem: it starts from an exact 5 V, and with the 5 V regulator at its lowest (4.822 V, from the 784 mV reference on BK5 p6 and 1 % feedback resistors) the encoder gets 4.570 V at the switch's 610 mA limit, so no series resistor (0.27, 0.22 or 0 Ω) or raised set point fixes it without new problems. I recommend lowering the encoder current limit (ILIM resistor 47.5k to 100k, giving 234/266/303 mA per LIM p16-17) and fitting 0.1 % feedback resistors, keeping the 0.27 Ω: that gives 4.771 V at the limit with the regulator's tolerance counted (about 4.753 V after the GH connector's contacts), costs no board area, and frees about 0.3 A on the 12 V rail; two things are unverified, whether 53.6k and 10.2k come in 0.1 %, and the real encoder's needs, since none is chosen. For the pull-ups, keep the 2.2 kΩ already applied (decision 42 q): with no encoder plugged in and unequal receiver inputs (RX p5) the worst case is +479 mV against the 200 mV needed, where 4.7 kΩ gives -133 mV, which the receiver cannot read; the confirming checks are lesson 19's 4.75 V line rewritten to start from the regulator's lowest output (it must pass, not print OPEN), check.py [42 s] and parts 5 and 13, lesson 17's 5 V lines, then `make check`. The full study is in /tmp/claude-1000/s/375823816851/scratchpad/studies/d07-encoder5v.md.

**Review:** sound; corrected in the file: True.

- Option A: the encoder current at which 4.75 V is still met was given as 174 mA; worked exactly it is about 175 mA ((4.8223 - 4.75) / 0.413)
- Option F was called the only option that meets 4.75 V at every current once the regulator's tolerance is counted, but option C also meets it before the connector (4.752 V). Reworded: F is the only one that meets it with the connector counted and without raising the top of the rail
- Option F's margin was not shown to be thin. With the ILIM resistor's 1 % the most current is 306 mA, which leaves 4.751 V with the connector (1 mV of room). Drift in the feedback resistors could take more than the 21 mV of room; the drift figure used is marked as an example, not a datasheet value
- Option D left out the ILIM resistor's own 1 %, which TI says to count (LIM p16): the limit is 232 to 306 mA, not 234 to 303 mA. It also missed that check.py types LIMIT_MOST = 0.610 by hand (line 483), so that line must change with the resistor
- Recommendation: 'its 300 mA limit is six times the 50 mA guess' used the most the switch may let through. An encoder can only count on the least, 234 mA, which is a little over four times the guess
- Pull-up table: the 2.7 kOhm open-collector speed was 'about 550 kHz (scaled)'. Lesson 19's own hand formula (run.py lines 277 to 281) gives about 534 kHz. The 3.3 kOhm (about 441 kHz) and 1.5 kOhm (about 923 kHz) rows, which said 'not worked', were filled in by the same formula
- The pull-ups were called 'the only common value with more than twice the 200 mV'. That is false: 1.5 kOhm gives +750 mV. Now reads 'the largest such value in the table'

## d08-module (decision)

The study is written to /tmp/claude-1000/s/375823816851/scratchpad/studies/d08-module.md. SparkFun and Core Electronics list the Tang Primer 25K as retired, though DigiKey and Mouser listings (search summaries only, Sipeed's own shop not read) suggest a little stock is left, and no other module fits its socket (the nearest, Sipeed's Tang Mega 60K, is 35 × 45 mm on a different connector). The recommendation is to buy spares at about $25.53 each for the first boards, and to plan the board others build with the same GW5A-25 chip mounted directly on it: in the MG121N package, the pin file stays unchanged and the chip is listed at LCSC; in the LQ144 package, the legs can be hand-soldered and there are 109 pins. Both packages are in apicula 0.36's tables, and the chip needs only one new core rail (0.87–1.03 V, DS1103 table 3-6 p48), which the TLV62569 already on the board can make. Moving to the 60K or to an ECP5 is not worth it for supply alone; it becomes the real question only if the roughly 1,300 logic places left run out, which the planned additions will probably cause.

**Review:** sound; corrected in the file: True.

- Module regulators misdescribed: the Sipeed 52300 schematic shows three chips (TMI7003C triple buck for 1.8/2.5/3.3 V; two SY8089AAC single bucks, alternates ETA3409A/TCS4201, for 1.2/0.9 V), not 'four buck regulators, ETA3409A/TCS4201'
- 'Only the core needs a new rail' holds for C2 (LQ144) only; the MG121N has MIPI supplies, VDD12M (K3, 1.14-1.32 V) among them, which Sipeed feeds from 1.2 V (UG985-1.9.5E p17-18), so C1 probably needs two new rails. The parts estimate, Blocks line and recommendation were updated to match
- Sipeed spec citation: the 3.6-5.5 V supply is in section 1.4 'Working Conditions', p5, not section 1.2
- UG985 LQ144 pin list runs p19-25, not p19 alone
- C2 area: 400 mm2 is the body only (DS1103's 20x20); the legs add to it, and the package drawing was not read
- 'Every timing figure carries over' for option C was overstated: C2 moves the pins, so it must be rebuilt. Fit and logic still carry over
- Build reference: the latest build/report.txt is 14:57 with the same figures; 13:48 is the report STATUS.md cites
- The apicula 'work in progress' note for larger Gowin parts dates from apicula 0.29; apicula 0.36 ships a GW5AT-60B table
- 'Integration list will very likely exceed ~1,300 places' softened: only the gate-driver block (~110 places) is sized

## d09-thermal (decision)

Lesson 23 says the board cannot hold its decided rating (30 A all day) without a heatsink: bare in 40 °C air both channels hold only about 23 A (14 to 30 A), no heatsink, pad or frame is specified anywhere, and the FPGA reads neither thermistor. The study recommends keeping the robot frame as the eventual sink, but first setting a 1.0 °C/W sink-to-air target, which covers the ~35 A the bulk capacitors already cap held current to in either gate-drive setting. It also recommends naming an insulating pad of at most 1.67 °C·cm²/W, giving the board its own 5 mm aluminium plate (plus a fan on the bench), and requiring FPGA thermistor fold-back plus a held-still time limit before any test above about 14 A. The TDK B57330V2103F260 thermistor is accurate to about ±1.7 °C at 100 °C, but it reads the board 11 mm from the MOSFETs with a ~4 s lag, so it cannot catch the 3 to 4 s held-still case. Study written to /tmp/claude-1000/s/375823816851/scratchpad/studies/d09-thermal.md; read-only, nothing was run, and no heatsink, fan or pad datasheet exists in the project.

**Review:** sound; corrected in the file: True.

- Lesson 23 was called untracked and not yet committed; it is committed in f89fa19 (two places)
- Thermistor fault reading wrong: with the pull-up to +3V3 and the NTC to GND (circuit.py 266, 271), an open pull-up reads 0 V, not full scale; full scale means an open thermistor only
- Thermistor placement cited the comment at layout.py line 463; the placement is line 469 (x0 + 12.5, Y_LOW - 11.0), and the 11 mm is from the MOSFET's reference point, about 9 mm from the tab's edge
- FPGA rule said the junction is up to 20 C over 'the board'; lesson 23's 5.27 W x 3.74 C/W is over the sink
- Recommendation 4 said '14 A per board'; lesson 23's bare worst case is 14 A on each channel with both running, at reset gate drive (8 A at 0.3 A gate drive)
- Option 3 claimed the plate makes '60 A bursts last minutes'; lesson 23 works 70 A bursts only (146 s turning at 1.0 C/W), and the plate does not help 70 A held still at 0.3 A gate drive
- Recommendation 2 set the pad's voltage against the 63 V trip only; the project's own records give a 93.6 V surge-diode clamp (circuit.py 1169), a 103 V plug-in peak (decisions.md 41) and no limit on back-EMF with the bridge off, so the pad must be judged against about 100 V or more
- The pull-up's 1 % cited BOM.md vaguely; now cites BOM.md line 140 and bom.csv BOM line 16

## d10-can-loss-estop (decision)

I wrote the study to /tmp/claude-1000/s/375823816851/scratchpad/studies/d10-can-loss-estop.md. Nothing was run, so every figure comes from lessons 14, 18, 21 and 22 or from the datasheets already in docs/datasheets. It finds that pulling the CAN cable cuts both bridges in hardware within 0.32 µs plus the gate driver's 1 ms sleep time, so the motors coast and the 10 A brake never acts; that brake only runs when the host goes quiet with the cable's 5 V still present, which is the reverse of what decision 36 b says. It recommends keeping that split (coast at once on cable loss, FPGA brake for a quiet host, plus the 58 V speed ceiling) and latching `sys_ok` low in the FPGA straight to OFF with 'clear faults' then 'run' required and a pull-down on the pin, which fixes lesson 21's three "starts by itself" failures. It also recommends one SN74LVC1G08 per channel putting TRIP_OK AND SYS_OK into the trip gates (4 parts, about 25 mm² by estimate), so a stop cuts the commands in about 0.2 µs instead of up to 1 ms, and it lists the re-run lesson 21 cases, the check.py and test_cst.py cases and the safety test-bench case that would confirm the choice.

**Review:** sound; corrected in the file: True.

- DRV8353 fault-reset pulse: cited 'pin table p3'. The pin table is on p5 and says 8 to 40 us; p12's tRST row says 5 to 40 us.
- DRV8353 registers: the study said they are forgotten 'whenever ENABLE is low'. The datasheet (p53, 8.4.1.1) says they reset in sleep mode, which follows tSLEEP after ENABLE falls. DRV8353.md section 6 rewrites them after a rise of `run`, not of ENABLE. Its section 7 names the SYS_OK hole.
- 'Comes back' row: the study gave lesson 21's three FAIL lines as covering the cable too. They are the stop line twice and the watchdog line. A re-plugged cable was not simulated. It restarts the bridge only while the FPGA has not reached OFF.
- Cable-pulled row left out a case: with field weakening, 'fast' can hold the FPGA in its ramp for good with fpga_en high (audit findings 3 and 7).
- Restart pulse given as 'up to the 80 A trip level'. Lesson 21 part 3 shows 83 to 84 A at the peak.
- Option 1A: the 0.32 us is when RUN goes low (lesson 18), not when the bridge is cut. The gates follow up to tSLEEP later.
- Option 1B: the 73 ms runs from the link being counted lost to the bridge off, brake and then ramp. The rig also has friction of 1e-4 N m s/rad, not 'no load'.
- FMEA H22's corrected fix gives 10 to 47 kohm for the SYS_OK pull-down, not 10 to 100 kohm.
- FMEA H24's corrected fix uses 0.85 to 1.3 ms, not 0.9 to 1.5 ms. It needs sys_ok high first, and it catches an open R158 only with the pull-down.
- FMEA H13 asks for a straight-to-OFF on TRIP, not on sys_ok. The 2B heading and the recommendation ('every review') overclaimed this.
- Pull-down citation: DS1103 table 3-16 gives the pull-down current. The PULL_MODE=DOWN option comes from UG304 3.5.4, as listed in make_cst.py.
- Lesson 22: 78.5 A is the current a winding reaches with perfect parts, not 'the FPGA's 78.5 A' limit.
- Minor: the trip gates are circuit.py lines 306 to 312, not 307 to 311. The watchdog's 1.0 to 1.1 ms now also cites SN74LVC1G123 SCES586E p7. The 3B watchdog path now reads 'about 1.1 ms at most'.

## d11-bulkcap-esd-misc (decision)

The study is written to `/tmp/claude-1000/s/375823816851/scratchpad/studies/d11-bulkcap-esd-misc.md`. Bulk capacitors: the Panasonic datasheets are now in `docs/datasheets` and logged, so only buying the part is open; the recommendation is to keep EEHZS1K101UP and get a quote, with EEHZS1K820P (82 µF, same footprint, same 2.98 A ripple rating, catalogue pdf p42) as the fallback, which would mean re-running lessons 04, 12, 13 and 21 for 984 µF. Static protection: keep the ESD2CAN24 on the CAN pair and write down its 24 V steady limit (the 5 V wire, stop wire and 50 V GH connector fail at battery voltage anyway), and add the two missing clamps, a second ESD2CAN24 on the stop wire and a TPD4E1U06 plus 100 nF at the programming header (UG987 fig. 4-1). For the programming port, the recommendation is no board change and an off-board USB isolator chosen along with the programmer; for the motor wire, the 6 mm² pads stay but the build notes should name silicone wire, because Stäubli's PVC rating holds only to 40 °C (about 44 A at a 50 °C frame, catalogue pdf p27) and decision 42 g compared an RMS rating with a peak current, and the 54 A held-still limit is still under the FPGA's 70 A, so a current fold-back is needed.

**Review:** NOT sound as first written; corrected in the file: True.

- 1B (EEHZS1K820P fallback): the study said the ripple limit was unchanged and lesson 09's ~35 A stands. Panasonic's ZS table (hybrid catalogue pdf p42) gives a 0.80 frequency factor for 82-150 uF at 20-40 kHz, against ZSU's 0.85. So the rating is 2.80 A a can, not 2.98 A, and the held limit is about 33-34 A, not 35 A. The reasoning 'equal ESR shares current the same way' was also wrong: at 40 kHz the reactance (40 to 49 mOhm) is larger than the 15 mOhm ESR.
- 1B check-after-choice: said lesson 09's ripple rows should not move. In fact the rating column changes to 2.80 A, and circuit.ENTRY['held_current_bulk_caps_A'] (35.0, circuit.py line 1291) must fall to about 33 A.
- 1D: ZC needs about 2.6 cans for each one now (~31 cans), not 2. Size G's land is in the catalogue (same as G16, printed p17), so 'land not read' was wrong.
- '16 references' to the 6 mm2 pads in dual.kicad_pcb is really 8 pads: each is counted twice, as a footprint and as its 3D model.
- 2a: the SMBJ5.0A note was paraphrased as 'the diode does not survive a steady over-voltage'. circuit.py actually says it does not make a steady 12 V or 24 V on the 5 V pin survivable.
- 2b: SN74LVC1G14 was given as rated '2000 V HBM only'. It is 2000 V HBM and 1000 V CDM, with no IEC figure. Also not mentioned: the 24 V wrong-plug case sits exactly at the ESD2CAN24's 24 V stand-off, with no margin.
- 2 recommendation: the cost was given as 'three small parts and one capacitor'. The new parts are two small parts and one capacitor.
- 4: the 0.459 A RMS quote from lesson 09 line 66 was given as if it were the wire's current. It is the capacitors' ripple. 'The bridge's corner' was replaced with what features.md line 182 says. Using the 50 C frame as the wire's ambient temperature was not marked as an assumption. 'That stays under the FPGA's 70 A' was reworded to be clear.

## d12-fab-spec (decision)

I wrote the study to /tmp/claude-1000/s/375823816851/scratchpad/studies/d12-fab-spec.md. It recommends ordering 2 oz outer and 1 oz inner copper with both written into the order (JLCPCB uses 0.5 oz inside unless told otherwise), ENIG finish, epoxy- or copper-filled and capped vias under every soldered pad, one 0.12 mm stencil as Hirose asks (DF40 datasheet p21), three global fiducials plus two by the module sockets J12 and J13, and 5 mm rails. JLCPCB is the reference maker, because PCBWay's "normal" 2 oz rules do not fit the 0.15 mm tracks; one question goes to the maker first, whether its 2 oz "0.254 mm PTH annular ring" covers our 0.6/0.3 mm vias, since a yes means bigger vias and a re-route. The new risk is hole plating: JLCPCB states an 18 µm average where lesson 06 assumes 25 µm, and scaling the lesson's own printed figures by hand puts the worst MOSFET case at about 122 °C against the 125 °C limit, so lesson 06 should be rerun at the maker's figure (I did not run it) and the confirming checks listed in the study should be added (maker limits in limits.json, board-file stackup and via-fill settings, stencil area ratios, fiducials, each with a planted fault).

**Review:** sound; corrected in the file: True.

- DF40 pad size and gap were cited to footprints.py line 56 (which is the paste opening) and LAYOUT.md line 860 (that file has only 118 lines). The correct sources are board/dual/footprints.py lines 42 and 44 (Hirose p8) and ship-readiness line 70.
- '1567 of 2249 segments at 0.15 mm' was presented as the board today. It comes from the routed snapshot. The current dual.kicad_pcb is mid-layout: 96 segments, all 0.6 mm.
- JLCPCB's epoxy-fill range '0.15 to 0.55 mm' was read as hole size ('ours 0.2 and 0.3: inside'). The same page uses 'via diameter' to mean the copper, and read that way the 0.6 mm MOSFET vias fall outside the range. Now marked ambiguous and added to the question for the maker.
- The study said lesson 06's 35 um back copper (run.py line 73) is a pessimism that 'helps; not quantified'. In fact it only sets the island's heat capacity (lines 74 and 159), so it does not change the steady 110 C or 141 C.
- Lattice's stencil quote dropped 'dual-row' behind an ellipsis. The note was written for the channel board's Lattice SG48 part, not the dual board's QFNs. The area-ratio explanation is general knowledge, not taken from a source.
- Recommendation 3 said JLCPCB 'refuses HASL' for pads like the DF40's. JLCPCB's rule covers 0.2-0.25 mm BGA pads and exposed 1 oz traces at 0.25/0.25 mm, so it applies here only as an analogy.
- The study claimed test_audit.py line 113 tests a planted fiducial removal. That line only counts the marks, the not-in-a-line check is at lines 212-215, and no planted removal exists. The fiducial footprint name comes from board/channel/circuit.py line 112.
- The datasheet finish search did not have 'none matched'. Four PDFs matched 'immersion', but only in cleaning or flux wording. None of them recommends a finish.
- E1 said the LM5164 'asks' for a 0.10 mm stencil. 0.10 mm is just one of four rows in TI's table, and TI draws 0.125 mm. The LM5164 opening point from ship-readiness line 30 was missing and has been added.
- The study left out that PCBWay lists a 30-50 um 'medium' hole-plating band, which matters for recommendation 4. It has been added.
- Recommendation 7 claimed the Gerber job file carries the filling and capping settings. That was never verified, and the study now says so.

## w01-drv-cfg (wiring)

To wire `drv8353_cfg` in, `channel_core.v` counts the existing 1.2 ms wake period and then raises `drv_go`. The converter link is held while the driver has the shared wires (they clock on opposite edges, so they take turns), and `awake` rises only after all five registers read back right; otherwise a latched `drv_bad` (status bit 11) drops the run request. The proposed diffs are refreshed DRV8353.md §6 hunks with a registered link hold and an optional `ads7038_link` change, so bus voltage does not read 0 for 0.2 ms each start. They cannot land alone: they need a driver serial-port model in `sim.cpp`/`netlist.py` (shared with the unit test via a new `drv8353_model.h`), drv8353_cfg.v added to seven file lists, and updates to deliberate fail-on-change checks in lessons 02, 06 and 08. Lesson 23 also has a detection bug that would keep reporting reset values. The Makefile already runs the unit test, so DRV8353.md's "line to add" is stale. Cost is about 126 logic places, roughly a quarter of the ~560 left under `fit.py`'s 18,000 line, and the new paths are short next to the 15.2 ns critical path. The proof is lesson 14 showing zero clocks with a gate on while the registers are unset, zero clocks with both chip selects low, and first switching about 1.375 ms after ENABLE. On interactions: the SYS_OK hole stays open unless the sys_ok item clears `drv_go`/`awake` directly, since the safety RAMP keeps `run` high, and lesson 21's part 3 should reproduce it as a known-fail case; lessons 21/22 must merge first because all three rewrite `struct Drv`, and lesson 21's `.fast(...)` hunk edits the same `channel_core.v` line as the `run_req` change.

Study: /tmp/claude-1000/s/375823816851/scratchpad/studies/w01-drv-cfg.md

**Review:** sound; corrected in the file: True.

- tDIS_nSCS was given as 'at most 10 ns'. SLVSDY6A p18 lists it as 10 ns typical (NOM column) and gives no maximum, so the claim that both sides let go of MISO within 15 ns does not hold for the driver's side.
- Lesson 03 was said to change what it reports. It does not read the RTL: VDS_DEFAULT is a fixed constant, so the lesson goes stale and keeps passing. Three lessons fail on purpose (02, 06, 08), lesson 23 has the detection bug, and lesson 03 is stale text.
- The room left was put as about 564 places under fit.py's 18,000 line. That line applies to fit.py's own count, which leaves out the top (about 17,361 places today), so about 639 places are left and the change uses about 20 %, not 23 %.
- Flip-flops were given as 66. The count is 2 x (31 + 3 new registers) = about 68.
- The Verilog was put at 'about 60 lines'. The hunks add up to about 35.
- Wrong line numbers: fit.py FILES is at line 46, not 45. The harness model to move is at lines 35-135, not 36-133. DRV8353.md has more drifted circuit.py references than the study listed (172 -> 177, 339 -> 375), plus a stale README line 127.
- The study said the harness model 'checks every row of the p18 timing table'. In fact tD_SDO is used as a delay, not checked, and tDIS_nSCS is not modelled.
- Wording: the 120 V spike is above a 50 V bus, not 'on a 100 V MOSFET'. The RAMP duration in risk 9 was garbled. Line 108 of tang25k_top_harness.cpp is a stand-in for the converter, not random MISO. Decision 35 i is about the old board. The sim.cpp diff left out removing the existing off_for.fill line (234).

## w02-sysok-latch (wiring)

I've written the w02 study to /tmp/claude-1000/s/375823816851/scratchpad/studies/w02-sysok-latch.md; no project file was changed, and nothing was built or simulated. The plan adds a `sys_ok` input with a pull-down, synchronised once in `dual_top.v` with a check that it is seen low after every reset, and a per-channel `stopped` latch that drops the six gate commands about 0.14 µs after the pin, drops `fpga_en`, and is cleared only by clear-faults when the channel is off and `sys_ok` is high; it answers audit findings 0 and 7, fmea H23, claims finding 40 and lesson 21 finding 2, with unapplied diffs to `channel_core.v`, `dual_top.v`, `tang25k_top.v`, `make_cst.py`, `test_cst.py`, `build.py` and `sim.cpp`. The proof is lesson 21 part 3, where stop, stop_still and watchdog must no longer restart by themselves and gates must be off within 1 µs; a planted `sysok_forced 1` run must bring back the 83 A restart, and the cost is estimated at about 15 LUT4 and 5 flip-flops, off the slowest path. It must land in one commit with the `sim.cpp` line and three bench edits, or everything that runs the design fails. It must be merged by hand with w01 (status bits 11, 12, 13), lesson 21 D (`fast`) and H13 (`hard_stop`), and whether GW5A pull-down and pull strength reach the bitstream is unverified.

**Review:** NOT sound as first written; corrected in the file: True.

- 3.2: claimed `fast && !stopped` is needed because the field-weakening latch-up would hold RAMP for ever; wrong for today's code: clearing awake clears zeroed (channel_core.v 284), which puts foc_core2 in open mode (vd = vq = 0, foc_core2.v 208/210), so id_fw unwinds by 972 per period and fast falls in 7 to 34 periods. The term is a safeguard, needed only once lesson 21 C keeps zeroed at 1 while !awake
- 3.2 and 4.1: the stop-to-OFF time was 100 periods (5.0 ms) from 30 A for stop_still; wrong: safety.v copies iq_cmd on the RUN->RAMP tick (lines 88-90) when iq_paced is already 0, so stop_still reaches OFF in 1 to 2 periods. About 5.0 ms is right only for the field-weakening d-axis target at speed (5940/60 = 99 periods, fw_max = 30 x 198, not 5958). There is also a rare 2-in-1800 timing case
- 4.1: the planted case forced sys_ok = 1 from t = 0; with the study's own boot check the channels then never start, so the restart could not come back. It must be forced after start-up
- 3.7: `top->sys_ok = 1` in the tang25k_top harness's benign() would fail that test's 'no gate command rose' check (harness 403-409), because the line is never seen low (and lock loss resets dual_top). The harness must model the watchdog
- SN74LVC1G123 table 7-1 (p13) gives Q = L for B held LOW (after any pulse, note 1), not 'B held steady'
- 6.11: 'circuit.py comment at line 448 (The FPGA's side is not done here)' is wrong: that sentence is in decisions.md 41 a; the relevant circuit.py comments are at lines 444 and 488-491
- Line references corrected: test_cst.py PLANTED is at 187-191 (not 186-191); test_mul_dsp.py C++ is at 90-126 (not 96-122); random_inputs() is at line 130 (not 132); lesson 21's 1.94 ms is measured from the kicks stopping, not from WDT_OK falling
- Status bit 13 shows may_run, which reads 0 until the boot check has passed; the comment now says so
- Departure from audit finding 7 corrected fix point 2 (go to OFF at once) was not stated; added

## w03-speed-bound (wiring)

The study is written: the speed bound compares the feed-forward product `ff_w` (speed times `kff`) with a new register 33, `emf_max`, and above the limit sets torque that would speed the motor up to zero. It has to read the product before it is held to 16 bits, because the 16-bit `ff` already tops out at about 13,620 rpm on a 50.4 V bus, where 58 V needs 37,709. Braking torque and field weakening carry on, and field weakening is only allowed when `kff` was non-zero at the start of the run (audit finding 12, lesson 21 finding 1, `circuit.py` `FPGA_MUST`). The study gives the unapplied diff for `channel_core.v`, `can_regs2.v` and `dual_top.v` and exact bench answers for `test_channel_core_props.py` (107 or more encoder counts per period at `kff` 1613 gives zero torque; braking is unchanged). In lesson 21's `trip_open_deep` it should settle at 15,520 to 15,700 rpm, not 19,040, and the bus after the trip should be at most 56.6 V with 0 W in the surge diode; by hand it costs about 190 of the roughly 600 places left, off the slowest timing path; the risks are a low `kff` plus bus-reading error (up to 65.7 V worst case), the reset default for register 33 (an owner decision), and test rigs that must set register 33 or `kff` before the merge.

File: /tmp/claude-1000/s/375823816851/scratchpad/studies/w03-speed-bound.md

**Review:** NOT sound as first written; corrected in the file: True.

- PWM period cited to channel_core.v line 108; the source is lines 31 (HALF = 900) and 35 (the 50 us text).
- Audit finding 12, point 3 was misquoted. 'Take the torque to zero or to braking' belongs to point 2. Point 3 is 'bound register 6 itself (30 A)', which the plan does not do.
- Arithmetic table: ff_w at 13,300 rpm is 32,039 (not 32,036); at 15,480 rpm it is 37,288 (not 37,287); at 15,660 rpm it is 37,722 (not 37,709, because turn is rounded). ff saturates at about 13,600 rpm, not 13,620. ff is held to +32767/-32768, not +-32767.
- The taper option jumps by 28 A per encoder count (16 x 353 = 5,645 Q15 units), not 57 A.
- Status bit 11 is already promised to drv_bad in fpga/dual/DRV8353.md (lines 323-327 and 399-402), and study w02 takes bits 12-13. Moved `over` to bit 14 throughout.
- The claim that the default 31,676 is never reached without field weakening is wrong. The 95% hold (31,130) applies only to field weakening. Without field weakening the top speed on 50.4 V is 13,300 rpm (ff_w 32,039), which is above the bound at 13,154 rpm. So the default binds on a full battery and slows every lesson rig by about 1%.
- 'Lessons 15 and 21 run unchanged at 37,709' is only half true. Lesson 15 part 5 reaches 15,600 rpm, which is 106.5 counts a period, so about half its periods read 107 counts (ff_w 37,754) and are over the bound. Its 'within 0.5%' check may fail.
- Section 3b: the -1.5/+0.3 V tolerance belongs to lesson 21's 30 A row (README line 128, run.py line 186), not the 60 A row. The 60 A row's check (run.py line 202) needs the bus above 64.4 V, so the change would make it FAIL. It must be rewritten in the same change.
- The speed at the default register value would settle at 13,040 to 13,190 rpm (89 to 90 counts a period), not '13,154 rpm or less'. The bus after the trip is about 56.7 V at most, not 56.6 V.
- Minor: the seed spread is 'about 8%' (README line 138), not +-8%. The plant mechanism is at lines 62-67 and 122-192, not 145-153. emf_max = 0 still gives torque at rest. ff_big reads all 16 bits, because yosys cannot see the sign copies through the multiplier block. host/motorctl/registers.py was missing from the documents to change.

## w04-foldback-temp (wiring)

I wrote the wiring plan for the held-current fold-back and the over-temperature guard to `/tmp/claude-1000/s/375823816851/scratchpad/studies/w04-foldback-temp.md`; it closes FPGA_MUST `held_current_bulk_caps_A` and `temperature` (`circuit.py` lines 1291 and 1294) with a proposed diff, not applied and not run: a third converter frame every 32 PWM periods reads `TEMP_FET` (converter 1 input 4) and `TEMP_MOTOR` (converter 2 input 3) after `done`, so the current loop's timing does not change, the MOSFET limit falls in a straight line from 70 A at 80 °C to a latched stop at 100 °C with a 10 A floor so a stop can still brake, and a new shared `cap_fold.v` folds both motors to 30 A each once 60 A in both has lasted 2.000 s (it departs from d04's 33 A, where the budget would never empty), all feeding one registered limit so the slowest path does not grow. The tests are a new `test_cap_fold.py` with exact integer answers (fold at tick 40,000 for 60 A in both, 29,171 for 70 A, release at tick 351,579 at 30 A), new rules and planted faults in `test_channel_core_props.py` (for example 586 gives 13,826 counts, 380 gives the 1,986 floor, code 363 latches a fault on the second reading), and a scaled-budget closed-loop part in lesson 14 (an 85 °C thermistor gives 48.7 A ± 1.5 A), which is the heavy kind of run and should wait for an idle machine. The estimate of about 750 to 1,150 places is over the roughly 640 left under `fit.py`'s pass line and near the about 1,320 nextpnr was seen to place, so room must be made first (sharing one `can_fd` would free about 500); timing should stay near 65 MHz but nothing is verified until `fit.py` and `build.py` run, and the plan clashes with `drv8353_cfg`, `sys_ok`, lessons 21 and 22, the FMEA responses (status bits 11 to 13, registers 35 and 36, four claims on converter 2's input 4) and the existing test stand-ins, with owner decisions W1 to W6 listed.

**Review:** sound; corrected in the file: True.

- Place estimate total: the table rows add up to 810 to 1,200, not the stated 750 to 1,150 (sections 1 and 7). The conclusion still holds.
- The 10 A floor on the temperature line does not guarantee a 10 A brake. iq_lim is what is left of the limit beside |id_cmd + id_fw| (channel_core.v lines 227-231 and 258). Above base speed, braking can be under 10 A, or zero once field-weakening current reaches 10 A. This is a design gap, now flagged for W3.
- d09 gives the junction at 20 °C / 56 °C above the heatsink, not above the board or thermistor (sections 4.2 and 8).
- Register 44 bits 15:10 (budget >> 17) read 0 to 50 when full, not 0 to 63 '64ths', because B_FULL is 6,680,000 against 2^23.
- The square-law time at 70 A in both is 1.32 s, not 1.33 s. Register 32 is already 70 A after reset, so 'a host that raises it to 70 A' was wrong.
- FMEA-responses line 1011 is H25 (not H26). Line 784 is in H18's entry (not H16's).
- Lesson 23 (sim/23_thermal_dual) is committed in f89fa19, not uncommitted.
- Section 4.3 said it 'departs from d09's rule 2 ... so the two agree'. It actually agrees with d09 (rule 2 covers the board thermistor; rule 5 leaves the motor's limit to a setting).
- The FMEA H33 short gives a plausible mid-scale reading, not a 'cold' one.
- Line citations: the sim.cpp LU cache is at lines 55-56 and 74-112 (not 52-71). The harness converter stand-in is at lines 67-68 (not 66-67). Line 134 also logs t.i_max.
- Minor items: ±2 codes at 8.6 codes/°C is about ±0.23 °C, not ±0.25. The 1.32 A per own can comes from DUAL.md's table line 65. The note on the TDK cold rows said 'rows above 25 °C'. The timing margin is +82 % today (seed 1), not '+60 to +80 %'.

## w05-restart-fixes (wiring)

The study is written to `/tmp/claude-1000/s/375823816851/scratchpad/studies/w05-restart-fixes.md`: it plans three fixes from lesson 21 and FMEA H13, with unapplied diffs to `fpga/dual/rtl/channel_core.v` (lines 6-10, 92-96, 282-286, 297, 304-305, 325), `fpga/trial/rtl/safety.v` and `fpga/trial/rtl/trial_top.v`. The changes:
- **Turning motor:** watch the encoder from the moment 'run' rises and skip the zero measurement if the rotor moved, which stops the 63 µs overcurrent trip at 11,950 rpm.
- **Trip handling:** add a `hard_stop(t2 || !nf2)` input to `safety.v`, gate `.fast(fast && !t2 && nf2)`, and gate both `pwm3` and `fpga_en` with `!t2 && !tripped`, so a trip goes straight to off (gates low 4 clocks, 0.11 µs, after the trip) and 'clear faults' is taken at once.

Proof is lesson 21's two failing part-8 checks turning to pass: `heartbeat` should be back at 30 A in 1.99 ms, and `trip_batt` should drive again about 1.3 ms after 'run' with no second trip. Two existing tests and one lesson 21 check must change in the same commit:
- `test_channel_core_props.py` would otherwise exit "not run" and fail `make check`.
- `test_safety.py` needs the new input and a rule for it.
- Lesson 21's `conv_amp` check must change from "clear ignored for 9.9 ms" to "off within one period".

New rules (`trip-off`, `drv-off`, `zero-skip`, `stop`), each with a planted fault, and a stuck-TRIP_OK sim case with a bound under 1 µs are also proposed. By reading only, the cost is about 20-90 places of the roughly 560 left under `fit.py`'s 18,000 line, with nothing on the 15.2 ns `i_max`→`iq_paced` path. The main risks:
- **Restart above base speed (14,940 rpm):** a rough sum suggests up to about 55 A, so the margin to the 80 A trip is unknown until lesson 21 is run.
- **Clash with `drv8353_cfg`:** the compare values and feed-forward are stale at the first period after its 0.25 ms gap, so `awake` must wait for two fresh readings.
- **`kff` = 0, uncalibrated zeros on a moving first start, and the unlatched nFAULT restart (audit 8):** each needs an owner decision.

**Review:** sound; corrected in the file: True.

- hard_stop was t2 || !nf2. FMEA H13's corrected fix asks for t2 || tripped so a short TRIP pulse is not missed, and section 2.2 quoted the reviewer's first fix instead. Corrected to t2 || tripped || !nf2 in 2.2, 3.1, 4.1 and 5.5, with a new trip-short test row.
- The claim that nFAULT low means the whole bridge is off left out OCP_ACT. At its reset value 0, a VDS overcurrent shuts only its own half-bridge (SLVSDY6A p51). DRV8353.md's 0x02 = 0x400 is OCP_ACT = 1, which the study had described only as OTW_REP = 0.
- tSLEEP was cited to p53 table 6. tSLEEP is on p12, and the sleep register reset is on p53 section 8.4.1.1.
- The study said Verilator would warn about the missing hard_stop pin in trial_top. The trial is checked with iverilog and yosys/nextpnr-ice40 (check.py lines 56, 224, 230), where the pin would float, so tying it to 0 is required.
- The lesson 21 branch starts at commit 8d0393e, two commits back, so its results came from an older channel_core.v (311 lines; the zero measurement is at line 271 there and 284 now). The study did not say this.
- 'Above base speed it can ramp for ever' overstated lesson 21 finding 4. The ramp is held until the motor coasts below base speed, and for ever only in audit 3's case. Fixed in section 1 and in the 3.1 header comment.
- 'Eight failing checks become six' depends on the 14,940 rpm restart not tripping, which section 5.1 says is not known. A qualifier was added.
- Planted faults 12, 16 and 18: only 12 holds the old .run string. 16 and 18 act through fixon and gate_p, so they must be reworked, not simply re-pointed.
- test_safety stop rule: a lost link in RUN also sets fault_link in the same tick (safety.v line 89). Also noted that the safety harness's flag byte is full.
- Small figures: id about -27.4 A, not -27.5. The id_fw step is at most -436, not -434. The id_fw reset also includes rst and aux==0. The zero line is 284, not 284-285. The fast-branch line is 93, with the else at 94-98. The ADS7038 ±2 steps are SBAS979C p5 (CAL bit in 7.3.4). The 110 places come from DRV8353.md section 6, while section 1 gives 53 per channel and 106 for two.
- Added sources: kp = 2335 is lesson 14's gain (the register resets to 0), and identification also sets kff. The FMEA verifier gives 150-200 us for the FPGA's 80 A stop and notes the VDS monitor. FMEA H13's own sim case is 20 A with field weakening.

## w06-detect (wiring)

The study proposes a d-axis check (with an optional q half) in `channel_core.v`: the loop's voltages are multiplied by the bus reading to get volts. When the residual stays over 1.0 V + |ff|/2 + |i| × 0.075 Ω for 20 net PWM periods, it sets `fault_sense` and a new status bit 11. Nothing was run to test it: I replayed the check over lesson 21's saved logs, which caught a cable pulled out at 1,960 rpm in 1.1–1.4 ms (hand: 1.6 ms) and the 400-count slow drift at 12.5 ms (hand: 11.8 ms), before the torque reversed. It set no false fault in any normal run, while a fractions-of-bus version did, on the 36 V battery and 18 V brown-out runs. The limits are D5065-only (lesson 16's servo and hub motors would get false faults), a rotor held still at the frozen angle cannot be detected by any voltage, and the hand estimate of about 200 logic places a channel for the d half (about 350 with q) nearly fills the room `fit.py` leaves, so `fit.py`/`build.py` and a closed-loop re-run of lessons 21, 16 and 22 must decide.

Study: /tmp/claude-1000/s/375823816851/scratchpad/studies/w06-detect.md
Replay scripts: /tmp/claude-1000/s/375823816851/scratchpad/w06/

**Review:** sound; corrected in the file: True.

- Drift hand sum: ff at 2,400 rpm is 5.13 + 0.31 = 5.44 V, not 5.64 V. Corrected chain: sin δ 0.890, δ 62.9° then 69.0°, hand time 11.4 ms (11.2 ms without the safety block's 3 periods), not 11.8 (11.6). The replay is 12 % later, not 8 %. At detection the torque is down to a third by hand but to a fifth in the replay (true iq 6.3 A of 30 at 72.53 ms in the log).
- Drift speed was about 1,700 rising to 2,500 rpm (scenarios.py docstring and the log), not '2,000 to 2,500 rpm'. The false counts add in the direction of rotation.
- Sweep claims did not match the cited replay scripts. With a 1.5 V floor the 500 rpm case was caught after 25.3 ms, not 'not within 30 ms'. With k_d = 5/8 the worst margin is 0.65, not 0.69; the d half then never caught the drift, and both halves caught it at 77.8 ms, not 76.3 ms.
- Take-away mixed replay times without the safety block's 3 periods and hand times with them. Now made consistent: 1.3 to 1.6 ms, 4.3 ms, 12.7 ms.
- Lesson 16 motor claim: at 70 A the joint motor also gets false faults (d ratio 1.60; q 7.2 V against 6.25 V). At lesson 16's own test currents only the servo motor is at risk. The hub at 70 A is not a lesson 16 condition.
- Cable out: on this board the steady high comes from the bias resistors on each pair (circuit.py lines 570-582). The AM26LV32E fail-safe is promised only for open inputs (SLLS849E p1 and p8, section 8.3.2). Also, channel_core.v line 177 is `turn`, not `speed` (`speed` comes from motion.v).
- Lesson 22 kff error is not '2 to 3 %'. That figure is the part left unexplained on the hub and servo motors. kff follows the bus reading's error, up to +6.1 % on one servo board. Lesson 22's branch does not change channel_core.v, so the SENSE_LIMIT change causes no merge conflict.
- The 0.98 ratio at start-up belongs to the q half, not the d half. The d-only column's worst is 0.79, steady.
- A bus of 42 to 46 V at identification makes ff x VB0 read 10 to 20 % high (50.4/46 to 50.4/42), not '9 to 17 %'.
- drv8353_cfg cost is 106 places for both channels (DRV8353.md line 25), not about 110.
- The 17,361 figure comes from fit.py's docstring (the top level adds about 75 places), not from the README, and the README and fit.py disagree on this.
- A current reversal at the 8 A-a-period slew limit takes up to 15 periods, not 'at most 8'.
- Test B: the d-only replay gives 1.57 ms, not 1.27 ms (1.27 ms is with both halves). B3's 'never set' holds only with POS_Q = 0. The 8 ms lower bound is a chosen margin, not something the hand sum says.
- Replay table: added conv_a and conv_b (no fault set; the counter peaked at 2). 'What the replay does not show' now lists two differences from the proposed FPGA code: the `going` stand-in (skips 45 periods where the code would skip 40), and measured id used where the code uses aid. 'Not covered' now has Z going high when the cable comes out, which zeroes the count once.

## w07-timing-misc (wiring)

The study is at `/tmp/claude-1000/s/375823816851/scratchpad/studies/w07-timing-misc.md`: unapplied diffs for all six items, nothing run except a small scratch Python model of one PWM leg. A second, 9-bit read delay of 292 clocks for the slow filter (latched once per period) still finishes about 398 clocks before the valley. SENSE_LIMIT 1271 (6.4 A) is a one-line change, but should be re-derived after the C_LATE fix, since much of its 4.05 A at-speed term is probably C_LATE overcorrection. A minimum on-time held inside `deadtime`, with the counter sized from DEAD (which also closes the DEAD>255 item), is needed because clamping the compare value still lets a 1-clock pulse through when the value changes at a valley. For the ADS7038 CAL bit, the link must poll GENERAL_CFG bit 1, because the datasheet gives no calibration time; all three converter models in the tests and sim must change in the same commit, or the benches hang or pass by chance. For L noise, 64 steps in `identify.v` are proposed over lesson 22's "second half less first half" option, which by hand is biased about −16 % on the 900 µH servo; the cost is ~3 s more identification, ~3–4× longer lessons 16/22, and the −14.7 % board does not fit noise alone. All six together are estimated by hand (`fit.py` not run) at about +70 to +90 places, with no change to the slowest timing path.

**Review:** NOT sound as first written; corrected in the file: True.

- B: the proposed deadtime diff has a logic bug. The turn-on branches (`want_h && !l`, `want_l && !h`) fire again while the switch is already on, so `t <= MINON` reloads every MINON+1 clocks. The minimum on-time hold then delays the end of every pulse by 0 to MINON clocks. In a scratch cycle model at MINON=8: c=9 gives a pulse only every other period, c=892 gives no low pulse, and long pulses get a duty error. Fixed by adding `&& !h` / `&& !l` guards, plus a second planted fault for the guard.
- D: adc_ready is status bit 8, not bit 7 (channel_core.v:324). Wrong in two places.
- D: ADS7038 p28 is the autonomous-mode flowchart (fig 7-17), not auto-sequence. Turbo comparator is p29, fig 7-18.
- D: the plant at test_quad_enc_adc.py line 803 (`default: setup = 24'h08_10_02;`) still finds its text after the diff. Only the line 823 plant needs rewriting.
- D: 'poll frames start a conversion, which does no harm' had no source and contradicted the study's own list of unverified points. Now marked as not confirmed.
- A: 502 and 268 clocks were labelled 'done'. They are when the compare values are written; done is at about 435 and 201 clocks.
- F: the repeat offset is an eighth of a converter step, not a quarter-step. The noise formula was missing the division by tau. The servo's 51-period citation pointed to the wrong place.
- Totals: places add to about +70 to +100, not +70 to +90. A fpga/dual/README.md 'quote' ('somewhere between 17,436 and 18,759') was not its actual wording.

## w08-merge-order (wiring)

I merged the five branches in a throw-away scratch copy of the repository, with `git merge-tree` only (nothing compiled or run). In the order lesson 21, lesson 22, identify, protection, then top (top as a filtered diff without its build output and symlink), the only text conflicts are seven hunks in `sim/14_closed_loop/sim.cpp` and one hunk each in `dual_top.v` and `channel_core.v`; all are resolved in `/tmp/claude-1000/s/375823816851/scratchpad/w08/`. The real dangers are eight merges that go in cleanly but come out wrong: a `struct Amp` field order that would silently stop lesson 21's stuck-amplifier fault from acting, `test_channel_core_props.py` checking the current-limit rules protection replaced, `test_build_pins.py` running before `build.py` in the Makefile, lessons 21 and 22 failing on purpose inside `make check`, a scratch path hard-coded in `test_protection_audit.py`, status bit 11 claimed both by protection and by `DRV8353.md`, plus missed flag bit 8 in tests, lesson 22 and the host library. By hand estimate the merged design is about 18,185 places (18,015 to 18,365), likely over `fit.py`'s 18,000 line and 400 to 750 below the 18,759 that failed to place; timing should still pass with as little as 4 ns to spare, and the one-at-a-time re-runs (checkpoints, test benches, `fit.py`, `build.py`, lessons 14, 15, 16, 21, 22) take about 50 to 60 minutes on an idle machine, plus `make check`.

Files are in /tmp/claude-1000/s/375823816851/scratchpad:
- studies/w08-merge-order.md
- w08/simcpp_resolved.cpp
- w08/res_channel_core.v
- w08/res_dual_top.v
- w08/top.patch
- w08/repo.git (merged result at `refs/trial/d3`)

**Review:** NOT sound as first written; corrected in the file: True.

- 5.2: a missing planted-fault anchor is not reported as a failure. The test prints 'not run' and exits 2 before it simulates anything (test_channel_core_props.py lines 1083-1085). Step 4's checkpoint and section 8 row 3 assumed a FAIL.
- 5.2/7.9: the test sets i_max to 13903 (line 207; harness line 216), not the reset value 13902. The new known answer is -12,879, not -12,878.
- 5.2: the 'turning' unit was marked as assumed and the risk as unchecked. channel_core.v states the unit (line 170, and 670 rpm at lines 314-319). All three waits on 'fast' run at rate 2560, which is 10 counts a period, a step of 560, over the 256 needed. So the waits are not at risk.
- 5.7/7.11: the study proposed moving drv_bad to bit 15 and giving sys_ok a second register. Protection's own comment (merged channel_core.v lines 344-351) keeps bit 15 for the stop line (sys_ok) and puts drv_bad on bit 11 with fault_drv. DRV8353.md has no section called 'the status word'.
- 5.8/section 10: identify.v's bit 8 'did not settle' is a 0.82 s time-out on a wait (identify.v lines 36-37). It is not lesson 22's noisy 16 uH inductance figure. The claim that lesson 22's figures may change because of it was wrong.
- 5.5/7.4: only lesson 21's README says 'not in the Makefile' (line 31). Lesson 22's README does not mention the Makefile at all.
- Sections 1, 8 and 9: fit.py synthesises dual_top without tang25k_top.v. 17,436 and the 18,185 estimate include the module's top (about 75 places, per fit.py's docstring), and top's PLL-reset counter also sits there. fit.py's own count would be about 18,070 (17,900 to 18,250), right at the 18,000 line, not 'most likely' over it.
- 5.3: -Wno-WIDTH is on line 797 of test_can_regs2.py, not 799.
- 4.4: there are four baseline commits, not three. The top branch has two: 6a9132b and 12d633c.
- Section 8 row 16: '664 s logged' had no log behind it. The source is README line 28 and commit 2175c2e ('11 minutes'). Row 20: board/channel/check.py runs before board/dual/check.py, and STATUS.md says each of them stops make check.
- Section 10: channel_core.v gains 135 lines and loses 30. It is not '+165 lines'.
- 4.3: the proposed comment points to ident_i_test, which clamps the test-current setting. Identification's own currents are clamped through id_pick and iq_src. The resolved copies in w08/ and refs/trial/d2 still have the old wording.
- Minor: in 4.1 row 1, three of lesson 22's eight doubles are running values, not error figures. Row 7 left out lesson 21's slip update line. The handover's terms are in 'Terms used here', not 3.1.
- Reviewer's own slip: three early git merge-tree --write-tree calls ran in the project's own repository. They wrote a few unreferenced objects to .git/objects but changed no branch, file or index. This is disclosed in the note.

