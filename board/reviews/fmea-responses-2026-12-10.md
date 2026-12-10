# Responses to the FMEA hazards, 2026-12-10

For each group of confirmed hazards in `fmea-2026-12-10.md`, a proposed mitigation (circuit, FPGA or both), its cost, and the check that would prove it. Each proposal was reviewed by a second agent. **None of these is applied.** They are proposals for the owner and for whoever continues; numbers are from the cited datasheets, and figures marked NOT built or NOT simulated are estimates.

## Hazards H0, H1, H2, H3, H37

### H0 and H37 (the same hazard: one ceramic across VBUS-GND cracks into a resistive short of a few ohms to tens of ohms. Neither fuse ever opens). This item is prevention.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** Change every VBUS ceramic to an open-mode part with flexible termination. In open mode a crack opens the part instead of shorting it.
(a) The bridge ceramics C1-C6 and C60-C65 (now 2 x '2.2u 100V X7R' 1210 per half-bridge) become KEMET C1210J155K1RACTU: 1.5 uF, 10 %, 100 V, X7R, open mode with flexible termination, 1210, thickness code FS (2.50 +/- 0.30 mm). Fit THREE per half-bridge instead of two: 4.5 uF nominal against 4.4 uF now, so 18 per channel.
(b) CIN (C20/C79) and the 12 V regulator's two input capacitors (C133/C134) become the same C1210J155K1RACTU. sim/17_supplies must be re-run with 1.5 uF.
(c) CVM1 (C13/C72, 100n 100V 0805) becomes KEMET C0805J104K1RACTU.
(d) CVM2 (C14/C73, '10u 100V' 1210, kind still not settled): KEMET has no open-mode 100 V part above 1.5 uF in 1210. TI says this capacitor 'can be electrolytic', at least 10 uF. So DELETE CVM2 and let the nearest EEHZS1K101UP bulk can serve as the VM bulk. Layout rule: one bulk can within 10 mm of each DRV8353 VM pin (no reference, design decision).
(e) Layout rule in layoutcheck.py, with a planted violation: every VBUS ceramic at least 5 mm from a mounting hole, the board edge and the 6 mm2 battery and motor wire pads, with its long axis parallel to the nearest edge (no reference, design decision). Also Panasonic's cautions for the bulk cans: no copper pattern under the can, nothing over its vent.
WHAT IT DOES NOT CLOSE: a soft short in a bulk can, the SMBJ58A, the LM5164 or a DRV8353 (item 2 detects those). KEMET says a short is 'unlikely' but gives no rate. KEMET's sheet as read gives no DC-bias curve, so the effective capacitance at 50 V is unknown: re-run sim/09_bus_capacitors/dual.py with 3 x 1.5 uF.

**Cost.** 36 bridge ceramics instead of 24 (+12 parts, +12 x 1210 footprints, 2 a half-bridge), minus the 2 CVM2s: net +10 parts. Price not checked. The bridge ceramics are 2.5 mm tall, not about 1.7 mm. One placement rule ties a bulk can to each driver. Also closes the 'CVM2 has no kind' OPEN item (42 i).

**Check that proves it.** New board/dual/check.py part: every capacitor with one pin on VBUS and one on GND that is not the bulk EEHZS part must have a value string naming C1210J or C0805J (open mode, flexible termination), and the bridge ceramics must total at least 4.4 uF nominal per half-bridge. Planted case: put back one '2.2u 100V X7R' and confirm FAIL. layoutcheck.py rule with a planted 1210 at 2 mm from an M3 hole: FAIL. sim/09 dual.py re-run against its hand figure. Today check.py has no such part, so a plain X7R passes.

**Sources.** KEMET 'Open Mode Design (FO-CAP), X7R' C1012_X7R Open Mode (10/25) (docs/datasheets/kemet_c1012_x7r_openmode.pdf): p1, overview ('a short is unlikely because a crack will not typically propagate across counter electrodes') and ordering code; p8, Table 1B (C1210J at 100 V: 68 nF to 1.5 uF, none at 2.2 uF; C0805J 0.10 uF at 100 V, code DG). Table columns were mapped by character position in pdftotext -layout. DRV8353 SLVSDY6A p67 (CVM2 'at least 10 uF, VM-rated'), p78 (bulk on VM 'can be electrolytic ... at least 10 uF'). Panasonic hybrid catalogue 2026.5 p7 (no pattern under the can; leaked electrolyte). FMEA H0 corrected count (20 ceramics).

### H0 and H37 (detection), with secondary help for H1 and H3: the board has no battery-current reading (IMON went with the electronic switch), so a soft short is never seen.

- **Kind:** both  
- **Priority:** before-first-power

**Proposal.** CIRCUIT: read the battery current across the fuse F1 itself, so nothing new sits in the 95 A path. Add one INA240A1PWR (the same BOM line as the phase amplifiers):
- IN+ through 10 ohm 0805 (Vishay CRCW0805, 150 V) to a Kelvin tap on F1's battery-side pad (BATT_P); IN- through 10 ohm 0805 to a Kelvin tap on F1's VBUS-side pad.
- VS = +3V3, GND, REF1 = GND, REF2 = +3V3 (mid-supply, as the phase amplifiers), 100 nF decoupling.
- OUT -> 1 k -> net IBATT, 1 nF C0G to GND, into motor 1's converter 2 AIN4. That input is tied to GND today; in channel 2 it stays grounded and serves as a zero reference.
The 10 ohm on the battery-side tap is also a fusible limit: that tap is AHEAD of F1, so a failed amplifier draws at most about 6 A there before the resistor opens.
FIGURES: Bel gives F1 0.29 mOhm typical cold and a 55 mV typical drop at 100 A (about 0.55 mOhm hot). That is 7.2 LSB/A cold and 13.7 LSB/A hot, with a range of +/-284 A cold and +/-150 A hot. The INA240 offset of 25 uV max is 0.09 A. With F1 blown, 60 V across the inputs is inside the +/-80 V differential absolute maximum.
FPGA: ads7038_link.v gets a third 12-clock frame each period, round-robin over inputs 2, 3 and 4 (SENS_A+SENS_B, SENS_C+TEMP_MOTOR, TEMP_FET+IBATT), so each value is new every 150 us. The same frame serves items 5 and 6 and the FPGA_MUST 'temperature' item. can_regs2.v exposes IBATT and both temperatures. A 'bus leak' status bit is set when both bridges have been off for 100 ms and IBATT minus its calibrated zero is over 1.0 A.
HOST AND REQUIRED_OFF_BOARD: while running, the host compares IBATT with the sum of both channels' i_batt estimates (channel_core.v 192-194) and flags a gap over 3 A + 10 %. Add to REQUIRED_OFF_BOARD: 'an isolator the host can open (a contactor or a BMS output), opened on the bus-leak flag'. The board itself still cannot open the battery.
RESIDUAL, IN NUMBERS: at 50.4 V a fault drawing under 1 A (over about 50 ohm, under 51 W) is not flagged. 2 to 10 ohm faults (1.2 kW to 250 W) are flagged within about 100 ms of the bridges stopping, but only cleared if the host opens the isolator. Bel gives typical resistance only, so gain and zero must be calibrated at bring-up (item 8). The gap between the taps adds copper resistance: calibrated with the fuse.

**Cost.** 6 parts (INA240A1PWR, 2 x 10 ohm 0805, 1 k, 1 nF C0G, 100 nF), about 4 x 6 mm near F1, two Kelvin traces from F1's pads. One spare converter input. FPGA: one frame per period (about 70 of 1800 clocks), about 6 x 12-bit registers a channel and one comparator. Estimate 150-250 LUT4 for both channels: NOT built; fpga/dual/README.md leaves about 1,300 places. A reversed battery (the owner chose no protection) destroys this amplifier with the rest.

**Check that proves it.** check.py part: IBATT traced from both F1 pads through 10 ohm to an INA240 and on to a converter input. From the parts, a 1 A idle leak must give 5 LSB or more cold. Planted case: tap moved to the wrong side of F1 (both on VBUS), expect FAIL. FPGA: new fpga/dual/tests harness drives the ADC model with IBATT = 2 A while both bridges are off and expects the flag within 120 ms; 0.5 A must not set it. Fails today: there is no IBATT net, and ads7038_link.v reads only inputs 0 and 1.

**Sources.** Bel Fuse 0ACH p2, Electrical Specifications: 0ACH-K100 0.29 mOhm typical cold, 55 mV typical drop. Bel p1: 100 % for 4 h, 350 % within 10 s. INA240 SBOS662C p4 (differential -80..80 V; common mode -6..90 V absolute, -4..80 V operating); p5 (VOS +/-25 uV max; IB 90 uA typ; swing to GND 10 mV max; A1 settling 9.6 us); p18 (series input resistance adds error from bias mismatch, keep it small). Vishay CRCW e3 p2 (0603 75 V, 0805 150 V). ADS7038 SBAS979C p5 (offset +/-2 LSB). circuit.py: converter 2 'AIN4': 'GND'; line about 260 'no battery current reading (IMON ...)'. Hand figures: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h0123/calc.py

### H2 (an open between driver and gate leaves the gate floating), and a precondition for item 5 to find H2.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** Add twelve 10 kOhm 1 % 0603 (Vishay CRCW0603; it sees 12 V at most), each from a MOSFET's gate pad to that FET's own source pad: high side M<n>_GH_x to M<n>_PH_x, low side M<n>_GL_x to GND. Layout rule: within 3 mm of the gate pad (design decision).
VALUE: tau = 10k x 7.92 nF = 79 us. Load 1.2 mA each at 12 V, so 3.6 mA for three high sides, against VCP's specified 0-25 mA (VVM = 15 V row; the bus is 36-60 V). VGLS has the same 0-25 mA row.
WHAT IT DOES: after a trace or via between driver and pad opens, the gate goes to 0 V within about 0.1 ms. Without it, the gate holds its last state: with IGSS at 100 nA max, an 8 V gate takes about 0.6 s to lose it (about 60 s at 1 nA typical). With the resistor the FET is reliably OFF, so item 5's test finds it as an open FET.
WHAT IT DOES NOT DO (correcting the review's fix):
- It cannot stop the lift coupled in on the partner's edge: Qgd/Ciss = 2.9 V typical, 4.3 V with Qgd max. The lift happens within the edge (about 100 ns), and only about 10 ohm could act that fast. The typical transfer curve shows almost no current below about 3.8 V at 25 C but some tens of amps at 4 V at 175 C. So a hot, low-threshold FET can still conduct on each of its partner's edges.
- It does not protect a lifted gate lead or a cracked gate joint: the resistor is on the pad side of the break.
Those are left to BRINGUP (measure at the LEAD), item 5 at the next start, and the MOSFET thermistor trip (item 6) in service. Add an OPEN line: 'a gate joint that cracks in service is not detected until the next start or the thermistor trips; it can cause partial shoot-through'.

**Cost.** 12 x 0603 parts, one at each D2PAK gate. 12 mW each in the high sides at 100 % duty. BRINGUP 1.8's expected value becomes 10k || 150k = 9.4 kOhm, measured at the gate LEAD for all twelve. This also catches a lifted lead at manufacture.

**Check that proves it.** check.py part: every IPB027N10N5 G net has a resistor of 100 k or less to that same part's S net. Planted case: remove one, expect FAIL; today all twelve fail. Re-run lesson 08's Miller sum with the 10 k in place and expect it unchanged within 1 %. Load sum: 3 x 12 V / 10 k = 3.6 mA, 25 mA or less (asserted in check.py).

**Sources.** IPB027N10N5 Rev 2.4: p4 (VGS(th) 2.2/3.0/3.8 V; IGSS 1 nA typ, 100 nA max; Ciss 7920 pF typ, 10300 max; Qgd 23 nC typ, 34 nC max); p7, diagram 7, typical transfer (read from the rendered page). DRV8353 SLVSDY6A p12 (VCP and VGLS operating rows, 'IVCP = 0 to 25 mA' at VVM = 15 V); p14 (ROFF 150 kOhm at the driver's pins). Vishay CRCW e3 p2 (0603 75 V). FMEA H2 verifier's point that the resistor is on the pad side of the joint.

### H1, H3 and H2 (a static check, so the pulse test of item 5 is safe): today a shorted low side looks the same as a healthy bridge with all gates off, because every phase sits at 0 V.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** Per channel, two 100 kOhm 1 % 0603 in series (Vishay CRCW0603, 75 V each; each sees 30 V or less at 60.3 V, and one shorted part still leaves 100 k) from VBUS to M<n>_MOT_A. 4 parts on the board.
With all gates off, the three phase dividers (85.7 k each, in parallel through the star winding: 28.6 k) set every phase at 12.5 % of the bus: 6.3 V at 50.4 V. SENS then reads 243 mV = 301 LSB (215 to 360 LSB over 36 to 60.3 V).
- a shorted low side anywhere: all phases about 0 LSB;
- a shorted high side: all about the full bus reading (about 2390 LSB);
- motor unplugged: A at 15.1 V, B and C at 0;
- one motor wire open: that phase at 0.
The ADC offset is +/-2 LSB, so the margins are wide.
WHY IT IS NEEDED: item 5 must never switch on HS_x while LS_x is shorted, which would short the bus through two dies. This static step finds low-side shorts with nothing switched.
LEAKAGE: IDSS is 5 uA max at 25 C but up to 100 uA at 125 C (VDS = 100 V). Against the 221 uA pull-up, a hot bridge may be refused as 'low side short'. That error is on the safe side.

**Cost.** 4 x 0603. 11 mW per channel at 50 V, drawn all the time (no switch on the board). At rest, phase A of each motor sits at about 6 V DC rather than 0: any rest-offset or back-EMF code must allow for it. While the motor turns, the low-impedance back-EMF swamps it.

**Check that proves it.** check.py part: levels worked from the parts for healthy, LS short, HS short, unplugged and one wire open at 36, 50.4 and 60.3 V. Assert healthy is 150 LSB or more and LS short under 20 LSB. Planted case: remove the pull-up, so healthy reads 0 and the check FAILs. A small ngspice case (one channel, FETs as switches or opens, the real divider values) must agree with the hand figures within 5 %.

**Sources.** circuit.py channel(): phase dividers 41.2k + 41.2k over 3.3k on M<n>_MOT_x; ADC inputs AIN2/AIN3. IPB027N10N5 p4 (IDSS 0.1/5 uA at 25 C, 10/100 uA at 125 C). ADS7038 SBAS979C p5 (offset error +/-2 LSB after calibration). Vishay CRCW e3 p2. Hand figures in /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h0123/calc.py

### H1 (a shorted FET found before the vehicle moves), H3 (an open source or drain, which takes its body diode with it), H2 (with item 3, an open gate trace leaves a FET that never turns on).

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** New module bridge_test.v, one shared by both channels as identify.v is (with sel). channel_core runs it on every stop-to-run transition at standstill (|speed| under a register value) and on a host command. While it runs it owns inh/inl, still through the trip gates and the 80 A latch.
(0) All gates off, phase filter in, wait 2 ms. Read SENS_A/B/C and VBUS. Any phase above 0.9 x the bus means a high-side short; any below 3 % of the bus means a low-side short or an open wire (item 4's levels). On either: stop, report the code, switch nothing.
(1) For each of the 6 ordered pairs x != y:
- HS_x + LS_y on for T_p (register; default 46 clocks = 1.28 us, which gives 2.0 A at 50 V in lesson 15's 32 uH line to line).
- Then HS_x off and, after the dead time, LS_x on. The current now circulates through two low sides (tau about 380 us).
- Strobe the converters 15 us later (the INA240 A1 settles in 9.6 us; the 1 k/1 nF adds 1 us).
- Expect |I_x| and |I_y| of 0.5 A or more (about 6 LSB at 12.4 LSB/A) and |I_x + I_y| under 0.3 A.
- All off, wait 500 us.
Total about 3.5 ms. Every FET is the conducting switch in two pairs, so an open channel, source or drain shows as no current, and the failing pair names it. Wrong pairs or sum also show a dead shunt or amplifier, or an open winding. On a fail: refuse to run and report the FET or phase over CAN.
Needs: ads7038_link.v to take an external sample strobe, and item 2's extra frame.
DOES NOT COVER: faults that appear while running (items 6 and 7). A lifted gate LEAD whose floating gate sits high is seen as a short in step 0 or 1, but one that floats in between may pass. If a FET is open, its body diode is gone too, so the freewheel after one pulse can drive SHx past its rating once (2 A or less, about 1 us, under 0.1 mJ). That is far less than running would do, every period.

**Cost.** FPGA estimate 300-450 LUT4 for one shared tester, plus a strobe input on ads7038_link (NOT built; about 1,300 places left, so items 2, 5 and 6 together may not fit: the fit must be re-run). About 3.5 ms more at each start. Four registers: T_p, I_min, speed gate, result. A motor whose line-to-line inductance is much lower than 32 uH needs a shorter T_p: take T_p from identify's L.

**Check that proves it.** New fpga/dual/tests/bridge_test_harness.cpp (Verilator) with a behavioural bridge-and-motor model. Plant each of 12 opens, 12 shorts and one open gate: each gives its own code. A healthy bridge passes. A low-side short must stop at step 0 with no high side switched. Hand figure: I = V x T_p / L_LL = 50 x 1.28 us / 32 uH = 2.0 A, with the harness within 2 %. An ngspice case of one pair with the real FET model gives 2.0 A +/- 10 % at 1.28 us. All fail today: there is no such module.

**Sources.** INA240 SBOS662C p5 (A1 settling 9.6 us to 0.5 %). DRV8353 SLVSDY6A p10 (SHx -5 V continuous, -10 V for 200 ns, the lower of 102 V and VDRAIN + 5 V). IPB027N10N5 p3 (EAS 502 mJ single pulse). Motor figures from sim/15_limits (L 16 uH, R 39 mOhm) as used by the FMEA verifiers. fpga/dual/README.md (18,028 of 23,040 placed; about 1,300 places of room). dual_top.v line 7 ('phase voltage and temperature readings' NOT HERE YET).

### H3 in service (a joint opens while running: about 574 W of avalanche in the healthy FET every period), and H2's in-service partial conduction through the MOSFET thermistor.

- **Kind:** fpga  
- **Priority:** before-full-power

**Proposal.** (a) Keep PHASE_FILTER on (the switch closed) while a bridge runs. Each SENS_x is then averaged with 3.17 k x 100 nF = 317 us, which also keeps the SENS node from going to -2.1 V during an avalanche.
(b) With item 2's frame, each phase is read every 150 us. The FPGA forms expected_x = cmp_x x vbus / period with one time-shared 12 x 12 multiply per channel (in a DSP block if one is free: not checked) and passes it through a first-order filter of about the same time constant. It trips, through the same stop as nFAULT and the 80 A latch, on |SENS_x - expected_x| over 8 V (bus-referred) held for 1 ms.
HAND FIGURE (the verifier's case, d = 0.68 at 50 V):
- healthy average 34 V (SENS 1.31 V);
- low side open: 34 - 0.32 x 55 = 16.4 V (0.63 V), an error of 17.6 V, twice the threshold;
- an open high side with negative current is the mirror case;
- the healthy error is the dead time, 15 clocks of 1800, about 0.42 V. The filter mismatch at 1.2 kHz electrical is about 2 V.
Detection takes about 1.5 ms, so the healthy FET absorbs about 0.9 J, against EAS 502 mJ single-pulse (spread over about 30 pulses, not checked against the transient thermal curve).
(c) FPGA_MUST 'temperature': trip on TEMP_FET past a host-set code. This is the in-service guard against H2's partial conduction and the last line for H3.
RESIDUAL, ACCEPT AND DOCUMENT: during those about 30 periods SHx and the INA240 see -55 V or +105 V, so the driver and that amplifier may be damaged. The bridge stops and the healthy FET survives, so there is no fire. Only an external Schottky across each FET (12 x Vishay V10P10) would prevent it. NOT proposed: 12 parts at the most crowded copper, VF 0.68 V max at 10 A, and 4.5 mA typical leakage at 70 V and 125 C (about 0.2 W each beside hot FETs).

**Cost.** FPGA about 200-300 LUT4 for both channels (estimate, not built). Filter state and comparators, plus one time-shared multiply a channel. The fast phase reading is given up while running: nothing in today's RTL uses it, but recheck if sensorless control is added.

**Check that proves it.** Extend the verifier's open_ls.cir (/tmp/claude-1000/s/375823816851/scratchpad/fmea/power-stage/open/open_ls.cir) into a kept sim case with the phase divider and filter: SENS average 0.63 V +/- 5 % against the hand figure, healthy 1.31 V. RTL harness: replay that SENS trace through the ADC model and expect a stop within 2 ms. Healthy runs at duty 0.05-0.95 and 0-1.2 kHz electrical must not trip. Fails today: dual_top.v reads no phase voltage.

**Sources.** DRV8353 SLVSDY6A p10 (SHx limits). INA240 SBOS662C p4 (common mode -6..90 V absolute). IPB027N10N5 p3 (EAS 502 mJ; RthJC 0.4/0.6 K/W). Vishay V10P10 p2 (VF 0.625 typ / 0.68 max at 10 A, 25 C; IR 4.5 mA typ at 70 V, 125 C). FMEA H3 verifier's ngspice (PH -55.6 V, 574 W, mean 17.8 A). circuit.py: phase filter 100 nF via SN74LVC1G66, 1 M keep resistor.

### H1: a MOSFET that is shorted while the motor turns (coasting, towed, or driven by its load) shorts the windings through the shorted die and two body diodes. Nothing on the board is in that loop.

- **Kind:** accept-and-document  
- **Priority:** before-first-motor

**Proposal.** ACCEPT, and write it down in features.md (power-stage row and row 4's cost), BRINGUP.md, circuit.OPEN, and decisions.md next to 42 d. Suggested text:
'A shorted MOSFET with the motor turning brakes it, with no limit on the board. For lesson 15's motor at 10,000 rpm the shorted phase carries 251 A peak, 154 A rms, 125 A DC: 11.8 W in a 6 W shunt and far over the 32 A phase wire. The diode legs carry 165 A peak. At 3,000 rpm 115 A peak, at 1,000 rpm 34.5 A peak (ngspice).'
Keep the verifier's fetshort/gen.py as a case. Its hand figure is the symmetric short E/|R + jwL| = 171 A at 10,000 rpm.
What the design does instead:
- items 4 and 5 refuse to start a bridge with a shorted FET, so a known-bad bridge is not ridden;
- once drv8353_cfg.v is wired, the FPGA reads the driver's VDS fault bits (registers 0x00/0x01) after nFAULT and reports 'FET short: do not coast at speed' over CAN.
Add a builder's requirement: the vehicle or machine must tolerate an unasked brake from top speed, or fit phase disconnects off the board.
WHY NOT FIX IT:
- A phase disconnect needs two back-to-back FETs in each phase: 12 more IPB027N10N5-class parts with their gate drive, and 2 x 2.7 mOhm more in every phase path.
- The 'all three on' short (ASC) is blocked by the 80 A latch and the 0.5 V VDS monitor. It would still put 7.3 W in each 6 W shunt and still brakes.
The probability is NOT quantified: no maker's failure rate has been read.

**Cost.** Words only. The CAN report depends on drv8353_cfg.v being wired in, which is already planned (dual_top.v: chip select held high, 'NOT HERE YET').

**Check that proves it.** A kept sim case from the verifier's gen.py: the symmetric three-phase short at 10,000 rpm equals E/|R + jwL| (171 A peak) within 5 %. Also a check.py part that fails unless circuit.OPEN carries the shorted-FET braking line with its 10,000 rpm figures. That part fails today.

**Sources.** FMEA H1 verifier's ngspice table (/tmp/claude-1000/s/375823816851/scratchpad/fmea/power-stage/fetshort/gen.py). Bourns CSS2H-2512 p1 (6 W at 70 C terminal). IPB027N10N5 p4 (RDS(on) 2.7 mOhm max). DRV8353 SLVSDY6A registers 0x00/0x01 (fault status) and 0x02 (BRAKE, COAST). circuit.py trip gates ANDed with TRIP_OK, latch at +/-80 A. decisions.md 42 d.

### H0 and H37 (finding a soft short or a damaged part after abuse), and H2 (a lifted gate lead at manufacture).

- **Kind:** bring-up-or-service-test  
- **Priority:** before-first-power

**Proposal.** BRINGUP.md:
(1) Row 1.8: measure gate to source at each of the twelve FETs ON THE GATE LEAD, not the pad. Expect 10k || 150k = 9.4 kOhm +/- 5 %.
(2) New service step, after any reversed connection, surge-diode overstress, dropped board, bus-leak flag or bridge-test failure, before the battery goes back on:
- repeat step 1.1 (bus resistance, both polarities);
- power from the current-limited bench supply and compare the idle current with the logic's allowance. More than 30 mA over it: stop (threshold: design decision).
(3) New calibration step for item 2, with the bench supply. Zero: both bridges off, logic current read on the supply's meter. Gain: hold 5 A DC in one winding with identify's DC step, read the supply's current. The host stores both; the bus-leak threshold of 1 A is applied after calibration.
ALSO WRITE DOWN NOW, in circuit.OPEN, features.md row 4's cost and decisions.md 39 a/b:
'A part across the bus that fails to a resistance (an MLCC, a bulk can, the SMBJ58A, the LM5164 or a DRV8353) draws from the logic's current up to about 350 A. The 100 A fuse promises nothing below 350 %. The FPGA's battery-current limit cannot act on it. The battery-current reading (IMON) went with the electronic switch; item 2 brings back a reading, but only the host's isolator or the battery-terminal fuse can end the fault.'

**Cost.** Bench time: about 15 minutes per service event. Needs the bench supply and meter the bring-up already uses. No parts.

**Check that proves it.** bringup_check.py (board/dual) gets three assertions: row 1.8 names the gate LEAD and 9.4 kOhm; the service step lists its four triggers; the calibration step exists. Each is planted by removing the text, expecting FAIL. Today none exist, so they fail.

**Sources.** FMEA H37 corrected fix (d); FMEA H2 verifier on rows 1.8 and 5.6/5.7. DRV8353 SLVSDY6A p14 (ROFF 150 kOhm). Bel 0ACH p1 (100 % for 4 h; 350 % within 10 s).

**verdicts.** [{"hazard": "H0/H37 prevention: open-mode, flexible-termination VBUS ceramics (KEMET C1210J155K1RACTU, C0805J104K1RACTU), CVM2 deleted, layout rules", "sound": true, "reasoning": "Part figures checked against kemet_c1012_x7r_openmode.pdf. I mapped columns by character position. Table 1B (p8): C1210J at 100 V has 1.5 uF, code FS, and no 2.2 uF. C0805J has 0.10 uF at 100 V, code DG. FS is 2.50 +/- 0.30 mm (p5 thickness table). The ordering code letter J is 'Open Mode with Flexible Termination' (p1). DRV8353 SLVSDY6A Table 21 on p67 says CVM2 is '>= 10 uF, VM-rated'. p78 says the VM bulk 'can be electrolytic ... at least 10 uF'. Both are quoted correctly. The proposal prevents the flex-crack short, the usual cause, but some gaps need writing down. (1) KEMET's claim covers FLEX cracks only (p1: 'when forced to failure in a board stress flex situation'). A short from dielectric breakdown (an overvoltage past 100 V at plug-in, which an earlier audit found can exceed 80 V), a thermal-shock crack from hand rework, or wear-out is still a short. So the residual is not only 'a soft short in a bulk can, SMBJ, LM5164, DRV8353': it is any MLCC short not caused by flex. (2) No DC-bias curve was read, so re-running sim/09 with 3 x 1.5 uF only repeats the nominal value. Get the maker's bias data, or measure at bring-up with an LCR meter under bias, before saying 4.5 uF replaces 4.4 uF. (3) CIN C20/C79 is the input of the DRV8353's own buck, which this board does not use (circuit.py: SW and BST None, RT/SD and FB to GND). The pin table on p? at line 407 asks only for 'a VM-rated ceramic capacitor', with no value. A C0805J104K1RACTU (the same line as CVM1) would be cheaper and smaller than a 1.5 uF 1210. Value: design decision. (4) LM5164 SNVSAU4D p19 recommends 'high-frequency input capacitance 2.2 uF or higher'. Two 1.5 uF give 3.0 uF nominal, which passes on paper, but the bias loss is unknown (the same page asks for a rating of twice VIN max; 100 V is below 2 x 60.3 V, a gap that exists today too). (5) Deleting CVM2 meets TI's text only if a bulk can really bypasses the VM pin. Tie the rule to the copper loop (the can's pads to VM and to the driver's GND or PAD on the same pour), not just a 10 mm distance. (6) The check that relies on value strings is fragile. Key it on the MPN or footprint field. Orienting the long axis parallel to the nearest edge is the usual practice, but it is still logged 'no reference'.", "better": "Use C0805J104K1RACTU for the unused-buck CIN (C20/C79). Keep the C1210J155 only for the bridge and the LM5164 input. Log in OPEN that a dielectric-breakdown short of an open-mode part is not prevented. Make the bias check a bring-up measurement, not a nominal re-simulation."}, {"hazard": "H0/H37 detection (and H1/H3 secondary): INA240A1 across fuse F1 as the battery-current reading (IBATT), bus-leak flag, host comparison, isolator in REQUIRED_OFF_BOARD", "sound": false, "reasoning": "Figures checked: Bel 0ACH p2 gives 0.29 mOhm typical cold and 55 mV typical drop for K100. INA240 SBOS662C: p4 differential +/-80 V; p5 VOS 25 uV max, IB 90 uA typ, A1 settling 9.6 us, and 'Maximum capacitive load 1 nF' (the 1 k isolates it, so that is fine). circuit.py has converter 2 AIN4 tied to GND. 7.2 LSB/A cold and 13.7 hot follow from the figures. The idle bus-leak flag is sound. Five problems remain. (1) The running check, which flags a gap over 3 A + 10 % against i_batt, cannot work as stated. The fuse's own resistance roughly doubles from cold (0.29) to hot (about 0.55 mOhm at 100 A), and lags the current by seconds of thermal time. The gain is therefore uncertain by tens of per cent while running: it would false-flag on a hard run, or need a band so wide that it catches nothing. It needs a fuse-temperature model or a much wider band, and it adds little next to the idle check. (2) Item 8's gain calibration is wrong. Holding 5 A DC in a winding with identify draws only I^2R/Vbus from the supply, about 2 W, or 0.04 A at 50 V, not 5 A.

## Hazards H4, H5, H6, H7, H8

### H7 and H8 (also H4 SHx/GHx open): nothing proves nFAULT can reach the FPGA, nothing reads WHY the driver stopped, and the driver forgets its fault registers when ENABLE falls (SLVSDY6A p53: in sleep 'all the device registers will reset'). Today channel_core.v 325 is fpga_en = run, and run falls one PWM tick after nf2 falls (line 305), so the cause is lost and a FAULT-bit/pin mismatch can never be seen.

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** Three small additions, all on top of drv8353_cfg once it is joined in (DRV8353.md section 6; dual_top.v 31 still holds cs_drv_n high). (1) READ THE CAUSE BEFORE LETTING GO: in channel_core.v make fpga_en = run || cause_hold. cause_hold rises when nf2 falls (or t2 rises) while fpga_en was high, and falls after drv8353_cfg has read register 0x00 (Fault Status 1: FAULT, VDS_OCP, GDF, UVLO, OTSD, VDS_HA..VDS_LC, p57) and 0x01 (VGS Status 2: GDUV, OTW, VGS_HA..VGS_LC, p56): two words, 2 x 14.2 us, plus the 6.2 us chip-select gap = about 35 us. The six commands are already low (pwm3 gates every switch with run), and TRIP_OK and SYS_OK still take M<n>_EN low through the enable gate whatever the FPGA asks, so holding the FPGA's request high for 35 us weakens no hardware stop. Latch the 22 bits as 'last cause' in the status registers (drv8353_cfg already keeps rd_data; it needs a second 11-bit copy). (2) POLL WHILE RUNNING: every 512 PWM periods (25.6 ms), right after adc 'done' (the converter frames take about 6 us of the 50 us period, leaving room for one 14.2 us word), read register 0x00 and latch a new status bit fault_nfline if FAULT (bit 10, 'Mirrors nFAULT pin', p57) is 1 while nf2 is 1, or FAULT is 0 while nf2 is 0. fault_nfline drops the run request like tripped does and is cleared only by clear_fault while stopped. (3) TEST SETTING: one register bit, drv_test, that makes drv8353_cfg write W5T = 0x320 instead of W5 = 0x329 (only VDS_LVL changes, 1001b to 0000b: 0.048 to 0.072 V on the R part, p16; OCP_MODE stays 00b latched, OCP_DEG 4 us, dead time 400 ns). drv_test is refused unless the host also holds i_max at or under 45 A. It is the switch for the bridge self-test (next row).

**Cost.** No board parts. FPGA cells: roughly 60 to 120 LUT4 per channel (a 9-bit poll counter, an 11-bit second copy, a small hold state, a 2-bit constant mux), 120 to 240 for the board: 0.5 to 1 % of 23,040. This is the binding cost: fpga/dual/README.md says the design is at 78 % and nextpnr's ceiling for it lies between 76 and 81 %. SPI time: one word every 25.6 ms per channel; it must never overlap a converter frame (the shared wires, ads7038_link.v). Makes drv8353_cfg's joining-in a prerequisite, which the reset defaults already demand (1 A / 2 A gate currents, DRV8353.md).

**Check that proves it.** New cases in fpga/dual/tests/test_drv8353_cfg.py (or a channel_core bench): (a) a DRV model whose register 0 reads FAULT=1, VDS_HB=1 while the nFAULT input is held high: fault_nfline must set within 513 periods. Fails today (no poll, cfg not joined). (b) nFAULT falls while running: fpga_en must stay high until both registers are read, then fall within 50 us, and status 'last cause' must equal the model's bits. Fails today: fpga_en falls one tick after nf2. (c) drv_test=1: the word written to address 5 must be 0x320 and read back equal; drv_test=0 gives 0x329. Plant: the same bench with the poll disabled must FAIL case (a). Re-run fpga/dual/build.py and fit.py: placement must still succeed with the 10 % speed margin.

**Sources.** SLVSDY6A p53 (sleep resets all registers; GHx/GLx pulled by internal resistor), p56 (register map: 0x00 Fault Status 1, 0x01 VGS Status 2, 0x02 Driver Control with DIS_GDF bit 8), p57 (FAULT bit 10 mirrors nFAULT; VDS_HA..VDS_LC bits 5..0), p16 (VDS_LVL 0000b R part 0.048/0.06/0.072 V), p51 (OCP_MODE 00b latched), p12 (tRST 5-40 us, tSLEEP 1 ms max); fpga/dual/rtl/channel_core.v 266-325, drv8353_cfg.v 1-114, ads7038_link.v; fpga/dual/README.md lines 9-13, 125, 175 (78 % and the 76-81 % ceiling); fmea H7 and H8 corrected fixes.

### H8 (VDS monitor never shown tripping), H7 (nFAULT never shown going low), H4 (an open GHx/GLx/SHx joint or gate lead, or a FET that does not conduct): one bridge self-test proves all three for every one of the twelve MOSFETs.

- **Kind:** bring-up-or-service-test  
- **Priority:** before-full-power

**Proposal.** BRIDGE SELF-TEST, host-driven, using the row above. Motor connected and free to align (it will turn to six positions, one electrical turn in all). Bus 24 V on supply 2 at bring-up; the battery in service. The stage-6 1.5 kOhm across R43/R92 must be REMOVED first (the trip must be back at 80 A). Steps per channel: set drv_test=1 and i_max <= 45 A; re-enable (drv8353_cfg writes 0x320 and reads it back). Then six times, for the directions 0, 180, 120, 300, 240, 60 electrical degrees: raise a DC current along that direction with identify.v's step-1 slow voltage ramp (it already raises a voltage along a fixed direction until a set current flows) until nFAULT falls or the current reaches 45 A. Along direction 0 phase A carries the full current I out of the bridge and B and C carry I/2 in, so HA is the first to reach its VDS level; 180 gives LA, 120 HB, 300 LB, 240 HC, 60 LC. PASS for each step: nFAULT fell; the 'last cause' shows FAULT=1, VDS_OCP=1 and exactly the expected VDS_xx bit; the current at the trip was between 12 A and 45 A. By hand: 0.048 V / 2.7 mOhm = 17.8 A earliest (16 A at 40 C taking x1.1 for heat, an assumption), 0.072 V / 2.4 mOhm typical = 30 A latest typical; 45 A still trips unless RDS(on) is under 1.6 mOhm. A trip UNDER 12 A, or the wrong bit, means that FET is not conducting properly (open gate, open SHx, a joint with resistance): fail. No trip by 45 A: that VDS monitor does not work: fail. Then clear (CLR_FLT or an ENABLE pulse of 5-40 us), drv_test=0, re-enable, and confirm register 5 reads 0x329 again. Run it at bring-up (new row at the end of stage 6 or in stage 8, after the trip is restored), after any repair, and, if the owner agrees, at every power-up before the first run (the owner decides: it moves the rotor through one electrical turn at up to 45 A each time). Note in the row: the 25 us high-side pulses of the zero-current measurement at each start (channel_core.v, three legs at half the bus) are longer than TDRIVE 2000 ns, so the driver's VGS monitor already checks every gate's turn-on and turn-off at each start (p37, p52): that is what catches an open SHx (GDF), as the FMEA verifier inferred.

**Cost.** No parts. Host code (a sequence of existing commands plus drv_test). Rotor motion and up to 45 A for about a second per direction; from a 24 V bench supply the average draw is about 45^2 x 1.5 x R_phase / 24 V: 2.5 A at 20 mOhm a phase, 6.3 A at 50, 12.7 A at 100 mOhm, so supply 2 (14 A) covers motors up to about 100 mOhm a phase; work this out for the real motor first. The motor must be allowed to align. If run at every power-up: a start-up jerk and a delay of a few seconds.

**Check that proves it.** bringup_check.py: add the new row and make it recompute the band from the datasheet figures (0.048/2.7e-3, 0.072/2.4e-3, 0.072/45) and fail if the row's 17.8 A / 30 A / 1.6 mOhm differ by more than 1 %. Fails today: no such row. In simulation, sim/14 bench with a DRV model that trips when I x R_DS > VDS_LVL for 4 us: the host sequence must report six different VDS bits; a planted model with VDS_LA never set must make the sequence FAIL at step 2. Owner's check on the real board: the six bits seen once each.

**Sources.** SLVSDY6A p16 (VDS_LVL R part 0000b 0.048-0.072 V; OCP_DEG 4 us at 10b), p51 (latched mode), p57 (VDS_HA..VDS_LC), p37 and p52 (TDRIVE VGS monitor; GDF 'VGS Stuck > tDRIVE'), p13 (TDRIVE 2000 ns at 10b); IPB027N10N5 p4 (RDS(on) 2.4 typ / 2.7 max at VGS 10 V, 100 A, 25 C); fpga/dual/rtl/identify.v 1-40 (step 1 ramp along a fixed direction), channel_core.v zero measurement; BRINGUP.md stage 6 rows 6.1-6.8 (the 1.5 kOhm scaling must be undone first); fmea H8 verifier ('18-30 A in one FET').

### H8: a driver output stuck on (or an open SHx that leaves a high side on) with the motor turning drives braking current that no stop path can remove, and today nothing reports it: the only current detection is 'tripped' at 80 A.

- **Kind:** fpga  
- **Priority:** before-full-power

**Proposal.** 'Current while the bridge is off' status bit in channel_core.v. pwm3 keeps counting with run = 0 (pwm3.v 22-34 gate only the switches), so 'sample' and the converter readings continue while stopped. Latch fault_offcur when, with run = 0 and at least WAKE periods after run fell, |ia| or |ib| or |ic| is above I_OFF for OFF_N readings in a row. I_OFF = 5 A (the same size as SENSE_LIMIT, above the 0.2 A zero error named at channel_core.v 89), OFF_N = 16 (0.8 ms). Report only: it does not block a run request, because current through the diodes after a trip at high speed (back-EMF above the bus, lesson 15) is real and the host must be told rather than locked out. Use the raw codes against zero +/- a constant (12-bit compares) to keep it small.

**Cost.** No parts. About 40 to 80 LUT4 per channel (three 12-bit window compares, a 5-bit counter, one latch): another 0.3 to 0.7 % of the part, inside the same tight margin as the row above. Will also fire on legitimate diode current after a high-speed trip; the host has to read it together with speed.

**Check that proves it.** New test in fpga/dual/tests: hold run = 0, feed converter codes worth 10 A on phase A for 16 periods: fault_offcur must set; 15 periods must not; 4 A for 100 periods must not. Fails today (no such bit). Plant: the same test with the compare removed must fail.

**Sources.** fpga/trial/rtl/pwm3.v 2-34 (counter free-running, switches gated by run); fpga/dual/rtl/channel_core.v 32-35 (SENSE_LIMIT 5 A), 89 (0.2 A zero error), 324 (status word); fmea H8 corrected fix item 2.

### H8: the gate driver is the one point where all four stops end (FPGA commands, trip gates on INx, ENABLE through TRIP_OK and SYS_OK, the stop line and watchdog). A stuck GHx/GLx output, or VM over 80 V killing the chip, defeats them all.

- **Kind:** accept-and-document  
- **Priority:** before-full-power

**Proposal.** Accept, and record it in board/features.md and in OPEN (circuit.py) in these words: 'U1/U22 is a single point for every stop path. A stuck gate output ties its phase to the bus or to ground; with the motor turning, braking current flows through that FET and the other MOSFETs' diodes, up to about 180 A peak (fmea power-stage row), and nothing on the board can remove it. VM over 80 V (SLVSDY6A p10) is the likely common cause (OPEN: back-EMF, pre-charge; audits 12 and 20). Detected, not prevented: by the bridge self-test (the VDS monitors), the current-while-off status bit, and the hardware trip's 80 A flag.' Cost of closing it, for the owner: (a) LOW SIDES ONLY: one N-MOSFET per low-side gate from GL_x to GND, gates driven by NOT M<n>_EN through one SN74LVC1G14 per channel: 6 MOSFETs + 2 inverters + 6 gate resistors per board, placed at the MOSFETs; covers a stuck GLx only, and the part must be chosen with a datasheet (not done here). (b) HIGH SIDES: needs a floating gate pull-down for each of six high sides (a photovoltaic or isolated driver each): about 6 more parts per channel plus their supplies; (c) a bus disconnect: cut by the owner (features.md cut 4). Claude's recommendation: accept, with the detection above; (a) closes only half and (b) is out of proportion.

**Cost.** Text only. Residual: a stuck output (an IC failure, no failure rate is in the TI datasheet, so none is given) with a turning motor brakes it through the bridge until it stops or a part fails; the host learns of it within 0.8 ms from fault_offcur but can only open the off-board battery switch, which does not stop the braking current.

**Check that proves it.** check.py part that prints OPEN: add a test that the OPEN list contains a line mentioning 'single point' and 'U1/U22' (fails today: grep finds nothing in OPEN, decisions.md or DRV8353.md, per the fmea verifier). features.md row for the driver gains 'single point: accepted' with the owner's mark.

**Sources.** board/dual/circuit.py 161-197 (gates only on U pins), 310 and 366 (trip gates and enable chain end at the driver), OPEN list 1318 on; SLVSDY6A p10 (VM abs max 80 V), p50-53; fmea H8 verifier and power-stage table ('about 180 A peak'); features.md cut 4 (no bus switch).

### H5: a solder bridge between VIN (pin 43, on VBUS today) and VCC (pin 44, 14 V abs max) puts 24 V on VCC and the 16 V CVCC at bring-up stage 2 and 36-60 V in service; the VGLS-CPL half was refuted by the verifier.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** Move the driver's unused buck input off the bus: in circuit.py's drv table set 'VIN': 'GND' instead of 'VBUS' (both channels, U1 and U22). Reason, from the datasheet: the buck is 'a separate internal die that can use either the same or a different power supply from the gate driver' (p21); with RT/SD grounded it is shut down and 'the VCC bypass switch is shut off regardless of the voltage at VIN' (p48); VIN's absolute range is -0.3 to 100 V (p10), so 0 V is allowed; an internal diode from VCC to VIN (p48) then holds VCC near 0 V. After the change VIN's neighbours are SW (42, open) and VCC (44): a bridge to either joins two pins that both sit at 0 V, so the bus no longer sits beside any low-voltage pin of the chip (VM and VDRAIN's neighbours CPH and VCP are bus-referenced already). Keep CVCC (470 nF 16 V) as it is: the pin table asks for it. UNVERIFIED and to log in board/datasheet-log.md: the datasheet never states the unpowered-buck case directly; it is inferred from p21. Bench check at stage 2 (row below). Alternative if the owner wants only stated conditions: VIN on +12V (operating 6-95 V, p11; a VIN-VCC bridge then puts 12 V on VCC, inside 14 V and inside the 'auxiliary voltage of between 7.5 V and 14 V' p48 allows on VCC), at the cost of routing +12V to both drivers (today +12V feeds only the 5 V regulator, circuit.py 807-819) and a 100 nF 25 V capacitor at each pin.

**Cost.** No parts added; one net change per driver; the VBUS track to pin 43 is removed, so less bus copper beside the QFN's logic side. Alternative (+12V): two tracks across the board and 2 capacitors.

**Check that proves it.** New check.py part: for U1/U22, take the RGZ pin order (SLVSDY6A p8) and fail if any pin on VBUS has a neighbour (n-1, n+1) whose absolute maximum is under 60 V and that is not itself on VBUS or bus-referenced (VM-CPH and VDRAIN-VCP allowed by name). Fails today on pins 43-44; passes after. Plant: put VIN back on VBUS in a copy and confirm the part fails. Stage 2 bench row: with VIN grounded, VM current of each awake driver within 8.5-13 mA (p12) and BUCK_VCC at 0 V +/- 0.1 V; replace the fmea's proposed 'VBUS to CVCC pad' meter row by 'pin 43 to GND: 0 Ohm'.

**Sources.** SLVSDY6A p8 and p9 (RGZ pin table: 42 SW, 43 VIN, 44 VCC; 'Place an X5R or X7R, VM-rated ceramic capacitor between VIN and BGND'), p10 (VIN -0.3 to 100 V, VCC -0.3 to 14 V, SW -1 V to VVIN), p11 (VVIN 6 to 95 V recommended), p21 (separate die, same or different supply), p48 (VCC bypass off when shut down; internal diode VCC to VIN; auxiliary 7.5-14 V on VCC); board/dual/circuit.py 175-178, 198 (CVCC 470n 16V); fmea H5 verifier.

### H6: any of the 20 ceramic capacitors from VBUS to GND (C1-C6, C60-C65 2.2 uF 1210; C13/C72 100 nF 0805; C14/C73 10 uF 1210; C20/C79 2.2 uF 1210; C133/C134 2.2 uF 1210) cracking into a few-ohm resistive short dissipates 0.1-1.8 kW with no fuse action and nothing to see it.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** Prevent rather than detect. (1) Fit KEMET 'Open Mode with Flexible Termination' X7R for every ceramic from VBUS to GND: the 2.2 uF 1210 positions (C1-C6, C60-C65, C20, C79, C133, C134; 16 parts) become C1210J155K1RAC (1.5 uF, 100 V, 1210: the largest 100 V value in Table 1B, thickness code FS); C13/C72 become C0805J104K1RAC (100 nF, 100 V, 0805, code DG). KEMET: a crack 'will not typically propagate across counter electrodes within the device's active area' and the flexible termination passes AEC-Q200-005 board flex to 3.0 mm against 2.0 mm for standard termination (p16). The table was read column by column from pdftotext; confirm each code on the PDF before ordering. (2) C14/C73 (10 uF, KIND_NOT_SETTLED): no open-mode part reaches 10 uF at 100 V (Table 1B tops out at 1.5 uF at 100 V in 1210 and 1.0 uF in 1812), so settle it as a non-ceramic (an aluminium hybrid or electrolytic, the kind the bulk cans already are; maker's datasheet to be read) or as several open-mode 1.5 uF parts; the driver asks only for '10-uF local capacitance'. (3) Before the change is accepted, re-run sim/09_bus_capacitors/dual.py with the new ceramic: C_CER (now 1.0 uF left of 2.2 uF at 50 V, dual.py 81) must be replaced by the open-mode part's DC-bias value from KEMET's own part sheet (not yet read: log unverified until it is); checks 3a/3b (the 620 kHz resonance with the copper) and the ceramics' ripple share must still pass.

**Cost.** Capacitance at each half-bridge drops from 2 x 2.2 uF to 2 x 1.5 uF nominal (32 % less, and the open-mode DC-bias loss is not yet known); price premium not stated in the datasheet; C14/C73 change kind (a can needs more area than a 1210). No count change, no new footprints for the 1210/0805 positions (KEMET Table 3B land pattern to be compared with the project's FP['C1210']).

**Check that proves it.** bom.py/check.py: a new part that lists every capacitor with one pin on VBUS and the other on GND and fails unless its value carries a part number from an OPEN_MODE table (each entry with 'KEMET C1012 Table 1B p8' as its source). Fails today on all 20; passes after. Plant: one 2.2u 100V X7R left in, must fail. sim/09 dual.py checks 3a/3b re-run with the new C_CER: pass required.

**Sources.** docs/datasheets/kemet_c1012_x7r_openmode.pdf p1 (open-mode behaviour, flexible termination), p2 (ordering code: J = open mode with flexible termination, 1 = 100 V, R = X7R), p8 Table 1B (100 V availability: 0805 0.10 uF DG; 1210 up to 1.5 uF FS; 1812 up to 1.0 uF), p16 (board flex 2.0 mm standard, 3.0 mm flexible, AEC-Q200-005); board/dual/circuit.py 166, 184-185, 197, 791, 1304 (KIND_NOT_SETTLED); sim/09_bus_capacitors/dual.py 81; Bel 0ACH p1 (100 % for 4 h, 350 % within 10 s); fmea H6 verifier.

### H6 and H4 share a cause: board flex at screws, edges and soldered or pulled wire pads cracks ceramic bus capacitors (resistive short) and, over time, the driver QFN's 0.5 mm joints and the D2PAK gate leads (open SHx/GLx/gate).

- **Kind:** layout  
- **Priority:** before-first-power

**Proposal.** One 'flex keep-out' rule in board/dual/LAYOUT.md and layoutcheck.py: (a) no capacitor with a pin on VBUS, no DRV8353 (U1/U22) and no MOSFET gate pad within 5 mm of a mounting hole's edge, the board outline, or a battery or motor wire pad (J1-J3 and the battery pads); (b) each 1210 and 0805 bus capacitor with its long axis parallel to the nearest board edge (so a bend about that edge strains the part across its width, not between its terminals); (c) no V-score or tab break-off within 5 mm of any of them. The 5 mm and the orientation are 'no reference, design decision' (KEMET gives a flex test, not a distance). Also: X-ray inspection of the two driver QFNs at assembly (open or voided joints under 0.5 mm pins cannot be seen from above), written in BRINGUP stage 1.

**Cost.** Board area: the floor plan puts motor pads at the top edge and the bridges' ceramics close to them (LAYOUT.md 'Floor plan'); a 5 mm keep-out from the motor and battery pads may push the half-bridge ceramics further from the MOSFETs and lengthen the commutation loop. That trade must be measured against lesson 08's 10 nH assumption (BRINGUP 6.8 measures it). X-ray: an assembly-house service, price not known.

**Check that proves it.** layoutcheck.py new rule 'flex keep-out' reporting distance per part; layoutplanted.py plants a 1210 on VBUS 2 mm from a mounting hole and a second one turned 90 degrees, and must report both (the project rule: a custom rule gets a planted violation). Today the rule does not exist, so the planted case is not caught. Run with kicad-cli pcb drc --schematic-parity afterwards.

**Sources.** KEMET C1012 open mode p1 and p16 (flex cracks, AEC-Q200-005 bend test); board/dual/LAYOUT.md 39-55 (floor plan, pads on the top edge, mounting holes); fmea H6 corrected fix item 2 and H4 corrected fix item 4; CLAUDE.md (custom rule needs a planted test).

### H4: a GHx or SHx pin, or the GH trace, opening leaves the high-side gate with no discharge path (after GDF the driver pulls GHx only to its own SHx pin, p53), so the high side stays on and ties the phase to the bus; a GLx crack while the gate is on leaves it at about 11 V for the next high-side turn-on.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** OWNER OPTION: a 47 kOhm 0603 gate-source resistor at each of the 12 MOSFETs, from the gate pad to the source pad (high side: M<n>_GH_x to M<n>_PH_x; low side: M<n>_GL_x to GND), placed at the MOSFET, not at the driver. What it does, by hand: the gate empties through 47 kOhm x Ciss 7.92-10.3 nF, tau 0.37-0.48 ms, from 12 V to under the 2.2 V minimum threshold in 0.63-0.82 ms, so a high side stranded by an open SHx/GHx turns off within 1 ms instead of staying on, and a low-side gate stranded on at a GLx crack falls off before more than about 16 PWM periods. What it does NOT do: it cannot stop the per-edge Miller kick on an open-GLx gate (23-34 nC into 7.9-10.3 nF, 2.2-4.3 V, every rising edge, with the gate back near 0 after each falling edge), so the low-side partial turn-on during the high side's on-time remains until the low-side VDS monitor trips (once current flows into that leg); and it does nothing for an open gate LEAD of the MOSFET itself (the resistor sits on the pad side). Value chosen so BRINGUP 1.8 can still see an open driver pin: 47k // 150k = 35.8 kOhm healthy against 47.0 kOhm with the pin open, 31 % apart. Load: 0.27 mA and 3.3 mW per gate, against 25 mA average gate current (p11) and 0.10 W for a CRCW0603 (Vishay p2).

**Cost.** 12 x 0603 resistors per board, beside each D2PAK's gate and source, and one more via or track per gate; 3.3 mW each. Changes BRINGUP 1.8's expected reading from 150 kOhm to 35.8 kOhm. Closes the high-side half of H4 and the stranded-on low-side case; leaves the per-edge low-side kick as residual.

**Check that proves it.** check.py new part: every MOSFET Q's G net has exactly one resistor to its S net, of 47k, in the same group (fails today: circuit.py 161-162 have none). bringup_check.py recomputes row 1.8's 35.8 kOhm from 47k and 150k (p14) and fails if the row says otherwise. Hand-calc script for tau and decay (scratch calc gives 0.37-0.48 ms and 0.63-0.82 ms).

**Sources.** SLVSDY6A p14 (ROFF 150 kOhm, ISTRONG 2 A, both GHx to SHx and GLx to SPx), p11 (IGATE_HS/LS 25 mA average), p53 (sleep and UV: GHx pulled to SHx, GLx to PGND by internal resistor), p13 (VGSH/VGSL up to 12-12.5 V); IPB027N10N5 p4 (VGS(th) 2.2/3.0/3.8 V, Ciss 7920/10300 pF, Qgd 23/34 nC), p3 (VGS +/-20 V); vishay_dcrcwe3.pdf p2 (CRCW0603 0.10 W); fmea H4 corrected fix option (1).

### H4 at assembly and H7 at bring-up: an open driver-pin joint is found only if a row lists 'open' as a fault, and nothing on the bench shows nFAULT going low.

- **Kind:** bring-up-or-service-test  
- **Priority:** before-first-motor

**Proposal.** BRINGUP.md edits. Row 1.8: fault readings 'near 0 Ohm (shorted gate) OR well over the expected value (open driver pin or gate trace): over 165 kOhm without gate-source resistors, over 42 kOhm with the 47k option'. Stage 1: add 'X-ray of U1 and U22 (assembly house)'. Row 5.11: change 'nFAULT high' to 'nFAULT high, and goes low under a forced fault, and the FPGA status bit nf2 follows'. New row 5.12, forced fault without current: with no motor, lower supply 2 slowly to 8.0 V and back to 9.5 V: nFAULT must go low below the DRV8353R's VM falling lock-out (8.0/8.3/8.6 V, p15) and come back above the rising one (8.2/8.5/8.8 V); register 0 read through the new 'last cause' must show UVLO = 1 (p57). The 3.3 V rail comes from the 12 V regulator which takes the bus: the module may brown out at 8 V; confirm from the LM5164 sheet before the row is used (not checked here, as the fmea verifier also says). A zero-current alternative to evaluate on the bench only: write IDRIVEP_LS = 0000b (50 mA, p13) and TDRIVE = 00b (500 ns): the gate gets about 25 nC, short of 10 V; whether that is short of the VGS monitor's threshold is NOT in the datasheet, so it cannot be relied on until measured.

**Cost.** Bench time; an X-ray service; nothing on the board.

**Check that proves it.** bringup_check.py: rows 1.8, 5.11 and the new 5.12 must exist with their figures (165 kOhm = 150 x 1.1 tolerance assumption; 8.0-8.6 V and 8.2-8.8 V from p15) and fail if a figure differs from the source. Fails today: 1.8 names only 'near 0 Ohm'; 5.11 says only 'high'.

**Sources.** SLVSDY6A p14 (ROFF 150 kOhm), p15 (DRV835xR VM UVLO falling 8.0/8.3/8.6 V, rising 8.2/8.5/8.8 V; 10 us deglitch), p50 (UVLO drives nFAULT low, automatic recovery), p57 (UVLO bit), p13 (IDRIVEP 50 mA at 0000b; TDRIVE 500 ns at 00b); board/dual/BRINGUP.md rows 1.8, 5.6, 5.7, 5.11; fmea H4 and H7 verifiers.

### H6 residual and H4 residual after the changes above: a bus ceramic can still fail resistive (open mode makes it unlikely, not impossible), and a GLx joint can still crack in service between self-tests.

- **Kind:** accept-and-document  
- **Priority:** later

**Proposal.** Write both residuals into OPEN with numbers. H6: 'A bus ceramic failing as 2 to 30 Ohm dissipates 0.1 to 1.8 kW at 60 V; the 100 A fuse carries 100 % for 4 h and is sure to open only at 350 % within 10 s (0ACH p1); there is no bus current reading (IMON cut). After the open-mode parts and the flex keep-out, it is reduced, not removed. Seen at assembly by BRINGUP 2.1 (a 2-30 Ohm leak at 24 V draws 0.8-12 A against a 46 mA limit), not seen in service.' Partial in-service detection, later and cheap: let ads7038_link.v, while run = 0, also read input 4 of converter 1 (TEMP_FET, circuit.py AIN4) once every few ms, and report 'board warming with both bridges off'; it is a report only (no switch on the board, the owner's choice). H4: 'An open GLx joint in service lets the low side half-conduct during each high-side on-time (2.2-4.3 V kick against 2.2 V minimum threshold); caught by the low-side VDS monitor once current flows into that leg (within one electrical cycle under load), not at standstill with the current out of that leg; the self-test finds it at the next power-up.'

**Cost.** Text; the TEMP_FET idle read adds one frame pair when stopped (some tens of LUT4) and is partial.

**Check that proves it.** check.py's OPEN printout: two new lines present (fails today: the OPEN list has no partial-bus-short or in-service GLx line, per the fmea verifiers). For the TEMP_FET read, a test that with run = 0 the link selects input 4 at least once per 64 periods and never while running.

**Sources.** Bel 0ACH p1; board/dual/circuit.py 275 (IMON cut), 252-260 (TEMP_FET on AIN4), OPEN 1318 on; BRINGUP.md 2.1 (46 mA); KEMET C1012 open mode p1 ('a short is unlikely'); fmea H4 and H6 verifiers.

**verdicts.** [{"hazard": "H7 and H8 (also H4): FPGA reads the driver's fault cause before ENABLE falls, polls register 0 while running against nf2, and adds a drv_test VDS_LVL setting", "sound": false, "reasoning": "The aim is right: H7's only real fix is to compare register 0's FAULT bit with the pin. But four of the proposal's points are wrong as written, and one of them adds a new hazard.\n(1) The premise is wrong for the code as it stands. channel_core.v 305 only takes nf2 out of run_req. safety.v then goes RUN to RAMP, not OFF, so run (and fpga_en, line 325) stays high until the ramp reaches zero or RAMP_MAX runs out (2000 periods, 100 ms). While 'fast' is set it never ends (audit 3, audit 8). So run does not fall 'one PWM tick after nf2'. cause_hold only matters once audit 8's fix is in (fault_drv sends the channel straight to OFF). The proposal must say it is built on top of that fix, and test (b) must be written against it.\n(2) The poll while running adds a hazard. fpga/dual/DRV8353.md section 6 joins drv8353_cfg in by holding ads7038_link in reset and then re-running its five set-up writes: 'about four PWM periods with no converter readings'. The link also leaves the ADS7038 chip select LOW between bursts (ads7038_link.v header), so any SCLK edge on the shared wires is clocked into the converter. If the poll uses the joining-in method, every 25.6 ms the loop gets no adc_done for about 200 us. foc_core2 starts only on adc_done and pwm3 keeps its last compare values, so the voltage vector freezes. At 12,000 rpm with 7 pole pairs that is about 100 electrical degrees: enough for a current spike or a sense or 80 A trip. 'Room for one 14.2 us word' is not enough. The poll must cost no converter reading. One way: after frame 2, raise the ADS chip select (an extra, discarded conversion of input 0), send the driver word, and lower it again before 'sample'. That changes ads7038_link and rests on the same unverified chip-select behaviour the link already relies on. The proposal must then include a test that no adc_done is lost while running.\n(3) FAULT is not a pure mirror of the pin. p57 says FAULT 'Mirrors nFAULT pin'. But p50 (UVLO, GDUV) and p53 (OTSD) say FAULT and the cause bit are 'latched high'. nFAULT is released when the condition clears, and the bit 'stays set until cleared through the CLR_FLT bit or an ENABLE pin reset pulse'. So after any fault that clears itself, 'FAULT=1 while nf2=1' can be a healthy state. The poll must send CLR_FLT after it reads the cause, or ignore the mismatch case once nf2 has been seen low. Also compare FAULT with nf2 sampled at the clock where bit 10 is shifted in (slot 5), and drop the word if nf2 changed during it. Otherwise a real fault that lands mid-word is reported as a broken line. OTW is not a problem: p52 says OTW reaches the FAULT bit only with OTW_REP=1, and W2=0x400 leaves it 0 (p59).\n(4) The cost is understated. Keeping the 22 cause bits across later polls needs 22 flip-flops of its own (rd_data is overwritten by every read), plus room in can_regs2 to report them. Together with row 3 that is about 1 to 1.5 % of the part, on a design at 78 % with a 76-81 % ceiling.\nThese figures check out: W5 0x329 is TRETRY 0, DEAD_TIME 11b (400 ns), OCP_MODE 00b, OCP_DEG 10b (4 us), VDS_LVL 1001b (p62 Table 17). 0x320 changes only VDS_LVL, to 0000b, which is 0.048/0.06/0.072 V for the R part (p16). Sleep resets the registers (p53), and tSLEEP is 1 ms max (p12).\nOne correction: register 0x02 with DIS_GDF at bit 8 is on p59, not p56.", "better": "Build it on audit 8's fault_drv, so the channel goes straight to OFF. Then: hold ENABLE for the two-word cause read, write CLR_FLT after it, and only then drop ENABLE. Do the running poll without stopping the converter link: lend the wires between frame 2 and the next sample, with the ADS chip select raised. Add a test that no adc_done is lost while running. Sample nf2 at the FAULT bit's slot. If LUTs are short, read only register 0: it holds FAULT, VDS_OCP, GD

## Hazards H9, H10, H11, H12, H13

### H9. R43/R92 (18.7k middle threshold resistor) open or wrong: all six overcurrent comparators of the channel are lost and nothing can tell. Shares one change with H10, and the same converter frame as H12 and H13.

- **Kind:** both  
- **Priority:** before-first-power

**Proposal.** CIRCUIT (per channel, motor 1 shown; motor 2 is the same with R92/U33): (a) converter 2 (U12/U33, ADS7038IRTER) AIN7 is moved off GND onto a new net M<n>_HI_TEST. (b) Add R 2.2 kohm 1 % 0603 (Vishay CRCW06032K20FKEA) from M<n>_HI_TEST to M<n>_OC_HI_REF. Place it at C51/C100, so the long track to the converter carries only the converter side, which is filtered by 2.2k into 100 nF. Converter 1's AIN7 stays on GND. Converter 2's AIN4 is used by H12/H13.

WHY ONE NODE IS ENOUGH: HI/VS = (R43+R44)/(R42+R43+R44). Any single wrong or open resistor in the divider moves HI, so does a shorted LO capacitor, so reading HI alone sees every single fault in the divider. Nominal 0.7416 = code 3038. The band over 1 % parts is 3022..3053, plus 8 codes for the converter (offset 2 LSB, gain 0.075 % FSR, AVDD 2.4 mV under the rail): band 3014..3061. Out of band: R43 open = 4095; R43 x10 = 3898; R43 x0.1 = 2223; R44 x0.1 = 2717; R42 x10 = 913; LO capacitor shorted = 2669. The reading is ratiometric: the divider and the converter's AVDD are the same +3V3 through 2.2 ohm. Leakage (100 nA, the only figure given, for a GPIO input) times 9.6 kohm is about 1 mV, roughly 1 code. The 12 pF sampling capacitor into the 100 nF moves HI by under 0.4 mV.

FPGA (fpga/dual/rtl/ads7038_link.v and channel_core.v): add a housekeeping frame every N PWM periods (N=16 suggested). Frame 2 asks for input 7, 4 or 3 in turn, and a third frame returns to input 0 before the hold. Results:
- input 7: converter 2 = HI. Converter 1 = GND, a free offset check of converter 1.
- input 4: converter 1 = TEMP_FET; converter 2 = TRIP_OK (see H12/H13).
- input 3: converter 2 = TEMP_MOTOR.
This is the same frame the FPGA_MUST item 'temperature' needs anyway. Rules:
- In OFF, run_req is refused unless the last HI reading is in band.
- In RUN/RAMP, a reading out of band twice in a row goes to OFF and latches a new fault bit 'trip level bad' in status. It is cleared only by clear-faults with HI back in band.

RULE THE RTL MUST KEEP: converter channel 7 is never push-pull. The GPO_DRIVE write (ads7038_link.v line 57, 0x08_09_60) keeps bit 7 = 0. Push-pull high through 2.2k would lift HI to 3.105 V (+145 A). Channel 7 is an output only during the H10 self-test, in OFF.

**Cost.** Per channel: one 0603 resistor and one converter pin moved from GND to a new net, so 2 resistors per board. No module pins. The route is one track from C51 (68,95) to U12 (41,97), about 30 mm, and the same on motor 2. FPGA: one extra 12-bit frame of about 2 us every 16 periods, out of the 50 us period. It costs logic cells for a frame counter, three registers and 12-bit band compares. The count is not measured yet; run fit.py. 5,012 cells are free (fpga/dual/README.md:125, 78 % used). Detection: at start-up, and while running within N periods x 2 (about 1.6 ms) of R43 opening.

**Check that proves it.** (1) New board/dual/check.py rule, which fails today because circuit.py:297 has AIN7 = GND: for each channel, converter 2's AIN7 reaches M<n>_OC_HI_REF through exactly one resistor of at least 1k, and no other part touches that net. Planted case: AIN7 put back to GND must fail. (2) New rule 'hi-band' in fpga/dual/tests/test_channel_core_props.py. The converter stand-in returns 4095 on input 7 of converter 2 (R43 open), and the channel must never leave OFF and must set the status bit. Today it runs. The same in RUN: OFF within 2 housekeeping cycles. (3) A check that greps every 24-bit setup word in ads7038_link.v: address 0x09 never has bit 7 set. Planted case: 0x08_09_E0 must fail. (4) Bring-up row 2.9: read the module's reported HI code beside the meter reading, which must agree within 10 codes. Row 6.1 (1.5 kohm across R43) must show the status bit.

**Sources.** board/dual/circuit.py 291-297 (converters, AIN7=GND, shared SDI/CS), 324-328 (R42/R43/R44, 100 nF), 229 (INA240 REF1=GND, REF2=+3V3), 304 (2.2 ohm AVDD).
ADS7038 SBAS979C:
- p5: CSH 12 pF, offset +-2 LSB, gain +-0.075 %FSR.
- p6: GPIO leakage 100 nA; VOL 0.2xAVDD at 2 mA; IOL 5 mA.
- p16 Table 7-2: PIN_CFG/GPIO_CFG/GPO_DRIVE_CFG, open-drain when 0. GPI_VALUE reads outputs too.
INA240 SBOS662C p5: reference divider accuracy 0.1 % max.
fmea-2026-12-10.md H9 and its corrected fix. BRINGUP.md row 2.9 (+-0.5 % band).
Scratch sums: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/sums.py.
Departure from the verifier's fix: converter 2 AIN4 + AIN7 for LO and HI is replaced by HI only on AIN7 through a resistor, so the same pin also gives the H10 injection, and AIN4 is freed for the H12/H13 readback.

### H10. The trip chain can be held at 'untripped' by one bridge or open, silently: U19/U40 pins 2-3 (A=OC to GND, 0.35 mm gap) and 4-5 (Y to VCC, 1.3 mm), or U19 losing VCC. Siblings with the same effect, found from the placed footprints (dual.kicad_pcb):
- U16/U17/U37/U38 pin 2 (OUT1 = OC_N) to pin 3 (V+), 0.20 mm.
- U20/U41 pin 7 (PRE = OC_N_CLEAN) to pin 6 (CLR = +3V3) and to pin 8 (VCC), 0.25 mm each.

- **Kind:** both  
- **Priority:** before-full-power

**Proposal.** Use the H9 part (R 2.2k CRCW06032K20FKEA from converter 2 AIN7 to M<n>_OC_HI_REF) as a trip injector. Converter 2 AIN7 set as an OPEN-DRAIN output at 0 pulls HI down through 2.2k: HI goes to 1.069 V or below, taking the worst VOL of 0.2xAVDD = 0.66 V. That is under the 1.65 V the amplifiers rest at, by 0.58 V. All three upper comparators (U16 comps 1 and 3, U17 comp 1) pull OC_N low, so the test passes through both comparator packages, the 3.3k pull-up, both Schmitt inverters, and the latch's PRE and Q. Peak sink is 1.1 mA (IOL limit 5 mA). HI crosses 1.65 V about 147 us after the output switches. Converter 1's AIN7 gets the same setting, because the two converters share their settings. It is on GND, so open-drain at 0 or released draws no current.

FPGA SELF-TEST (channel_core.v), only in state OFF with fpga_en and every gate command low. Run it once after reset (where trip_reset is already pulsed), after every clear-faults, and every 1 s while OFF. run_req waits for it to pass, which adds up to 10 ms to a start.
1. HI in band (H9).
2. Write GPO_VALUE bit 7 = 0, then PIN_CFG bit 7 = 1, then GPIO_CFG bit 7 = 1. GPO_DRIVE stays 0x60, so the output is open-drain.
3. TRIP must rise within 1 ms.
4. GPIO_CFG bit 7 = 0, then PIN_CFG bit 7 = 0, back to analog.
5. Wait 6 ms. HI comes back with tau = 0.74 ms, 5.6 ms to within 1 LSB. HI must be in band again, which also proves the pin was released.
6. Pulse trip_reset. TRIP must read low and TRIP_OK (H12/H13 readback) high.
A failure latches status bit 'trip self-test failed' and the channel cannot run. That is the same as the permanent-trip outcome, which is safe and visible.
Every failure of the injection path fails safe: output stuck low = permanent trip; output that cannot sink, 2.2k open or diode-free path broken = test fails = no run; 2.2k shorted = stronger pull-down, still a pass. The over-voltage comparator is NOT exercised; H11's FPGA over-voltage check covers it.

OPTIONAL, 1 part per channel: 100 kohm (CRCW0603100KFKEA) from M<n>_OC_N_CLEAN to GND. Then a U19 that loses VCC mid-run (Hi-Z output, SN74LVC1G14 6.3.4) presets the latch instead of floating it. The load on the LVC output is 33 uA, against VOH >= VCC-0.1 V at 100 uA. Without it the self-test still catches a dead U19 at the next start.

**Cost.** No parts beyond H9's resistor (one more if the optional 100k is fitted). No module pins. FPGA: a sequencer of about 8 states, a 1 ms and a 6 ms counter, and 4 extra 24-bit register writes per test. Cells not measured yet; run fit.py. Start latency up to 10 ms. A fault that appears during a run is found at the next start or clear-faults, not during the run. The 1-2 us trip speed is not tested, only that a trip gets through.

**Check that proves it.** (1) New rule 'selftest' in fpga/dual/tests/test_channel_core_props.py. The harness models the board's chain: TRIP is set when converter 2 channel 7 is an output at 0, and cleared by the trip_reset pulse. It also has a planted flag, 'inverter 2 input grounded' (U19 pin 2-3), under which TRIP never rises. Today the rule fails: the channel runs with the chain dead. With the change it passes, and with the plant the channel must stay in OFF with the status bit set. (2) Planted cases for each sibling: OC_N tied to +3V3 (U16 pin 2-3) and PRE tied to +3V3 (U20 pin 6-7) must each fail the self-test. (3) BRINGUP stage 6: a new row that fits a 0 ohm link across U19 pins 2-3 (or holds them with tweezers) and confirms the module refuses to run and reports the bit. (4) layoutcheck: keep the pad-gap table (scratch prox.py) so that a new silent-to-untripped pair added by a re-place is listed.

**Sources.** Datasheets:
- SN74LVC1G14 SCES (sn74lvc1g14.pdf) p3, DBV pins: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC. Section 6.3.4 Ioff.
- SN74LVC1G74 SCES794G p3, DCT pins: 1 CLK, 2 D, 3 Q-bar, 4 GND, 5 Q, 6 CLR, 7 PRE, 8 VCC. p7: VOH VCC-0.1 V at -100 uA.
- ADS7038 SBAS979C p6 (VOL 0.2xAVDD at 2 mA, IOL 5 mA) and p16 Table 7-2.
- LM339LV SNOSDA4D p5 Fig 4-5 / Table 4-1.
board/dual/circuit.py 345-359.
Pad gaps from board/channel/channel.pretty footprints (TSSOP-14 pads at x=+-2.9, 1.5x0.45 mm; SOT-23-5 pins 2-3 0.35 mm, 4-5 1.3 mm; DCT 0.25 mm) and dual.kicad_pcb placements. Scratch: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/prox.py and sums.py.
fmea H10 and its verifier, who frames it as 'the trip chain has no test in service'.

### H11. The claim: comparator pins 7-8 carry two different nodes (U16: TRIP_A/TRIP_B; U17: TRIP_C/OV_SENSE), so a bridge there averages two phases or moves the over-voltage trip to 116 V.

- **Kind:** accept-and-document  
- **Priority:** before-full-power

**Proposal.** REFUTED AS STATED; DO NOT REORDER THE PINS. LM339LV SNOSDA4D p5 Fig 4-5 places pin 7 (IN2+) at the bottom of the left row and pin 8 (IN3-) at the bottom of the right row. In the drawn footprint (TI_PW0014A, pads at x = -2.9 and +2.9 mm, 1.5 mm long) their pad edges are 4.3 mm apart, across the package body, so a solder bridge cannot join them. The pad scan of dual.kicad_pcb finds NO pair of different TRIP_x / OV nets on any pads closer than 0.6 mm, passives included.

Leakage under the body does not matter either:
- To delay an A-to-B short's trip by 10 %, about 18 kohm or less would be needed between nodes driven through 1 kohm.
- Between a comparator's own two inputs, a finite leakage does NOT move the switching point at all: both nodes are equal at the trip. It only multiplies the 3 mV offset by (10.2k+Rb)/Rb. Only near a dead short (100 ohm gives about 8 V of bus) is it lost.

WHAT IS REAL: one pair of 0.20 mm neighbours, U17/U38 pins 8-9 (OV_SENSE to OV_TRIP_REF, the same comparator's own inputs). A hard bridge there leaves the over-voltage decision to the 3 mV offset, silently. Every other 0.20 mm neighbour pair on U16/U17 fails toward a trip or a nuisance trip. The exception is pins 2-3, which is covered by H10's self-test.

CLOSE THE PIN 8-9 PAIR IN THE FPGA (zero parts):
- In channel_core.v, vbus (converter 2 input 1, read every period) above code 3035 (63.5 V, ratiometric to AVDD) for 2 periods in a row goes to OFF and latches 'fault_ov'.
- If TRIP was low at that moment, also latch 'hardware trip did not act'.
- To make 63.5 V sit between the hardware's highest (63.1 V) and the surge diode's lowest (64.4 V, SMBJ58A), change the converter's bus divider R (41.2k, 41.2k, 3.3k at circuit.py 262-264) from 1 % to 0.1 %. These are the same values and tolerance as the OV divider already drawn (circuit.py 1240-1242). The FPGA level then fires at 63.4-63.6 V; with 1 % parts it would be 62.3-64.7 V, over the diode.
- Add 'ov' to FPGA_MUST.

**Cost.** Pin reorder avoided, which saves re-placing and re-routing 4 ICs. Three resistors per channel go from 1 % to 0.1 %, merged into the BOM lines that already exist. FPGA: one 12-bit compare, a 2-period counter and two status bits per channel.
RESIDUAL, in numbers: the FPGA reads the bus through the converter's 100 nF filter (317 us, circuit.py 335). With the pin 8-9 bridge present and the bus rising fast with no battery, the FPGA stops about 8-14 V late (the figure from sim/13). The SMBJ58A (breakdown at least 64.4 V) clamps meanwhile. That residual needs two events: a hard bridge forming after bring-up, and an over-voltage event.

**Check that proves it.** (1) A layout check built on scratch prox.py, as a new layoutcheck.py rule. List every pad pair closer than 0.6 mm between different nets on U16/U17/U37/U38/U18-U21/U39-U42. Each pair must be in a table saying which way it fails: trip, nuisance, or 'silent' with the check that covers it. A pair not in the table fails the check. Planted case: put TRIP_B on U16 pin 6 (next to TRIP_A on pin 7); the check must fail. Today the table would pass, with 8-9 listed as covered by the FPGA over-voltage check. (2) New rule 'ov' in test_channel_core_props.py: a converter stand-in bus code of 3036 for 2 periods must give OFF, fault_ov, and the 'hardware did not act' bit while TRIP is held low. It fails today, because vbus is only reported (can_regs2.v register 28). (3) check.py part 13: the FPGA level sits above the hardware's upper corner and below the diode's lowest breakdown, both computed from the drawn resistors.

**Sources.** LM339LV SNOSDA4D p5 (Fig 4-5, Table 4-1) and p8 (offset 3 mV). Footprint board/channel/channel.pretty/TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm.kicad_mod (pad coordinates). Pad gaps: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/prox.py on board/dual/kicad/dual.kicad_pcb (U17.8-9 and U38.8-9 at 0.20 mm; no TRIP_x pair under 0.6 mm). circuit.py 262-264, 342-351, 1240-1243. Vishay SMBJ (vishay_smbj.pdf) SMBJ58A row: 64.4 V min breakdown. Sums: sums.py (divider corners 25.48-26.47 at 1 %, 25.92-26.02 at 0.1 %). fmea H11 verifier (the OV pair cannot be fixed by pin order).

### H12. U21/U42 pin 1 (FPGA_EN) next to pin 2 (TRIP_OK), 0.25 mm. While running both are high, so a bridge shows nothing. At a trip, Q-bar fights the FPGA's high and may not reach the 0.8 V low level the gates need. Sibling, 0.25 mm: U21 pin 2 (TRIP_OK) next to pin 3 (EN). At a trip, EN driving high can hold TRIP_OK up through EN_REQ, so the gate can hold itself on.

- **Kind:** both  
- **Priority:** before-first-power

**Proposal.** CIRCUIT (per channel): split M<n>_FPGA_EN.
- Add R 150 ohm 1 % 0603 (Vishay CRCW0603150RFKEA) from the module side (J13-18 / J12-42) to a new net M<n>_FPGA_EN_G on U21/U42 pin 1.
- Move R49/R98 (1.5k pull-down) to the U21 side, so that an open series resistor leaves pin 1 low (safe).
Figures, worst case over the datasheets:
- Bridged and tripped: at most 3.3 x 22.9/(22.9+150) = 0.44 V (VIL 0.8 V), with the strongest FPGA possible (0 ohm) and Q-bar at 0.55 V/24 mA = 22.9 ohm. Fight current at most 19 mA, against the 1G74's 50 mA absolute maximum.
- Not bridged, driven high: at least (3.3-0.4) x 1500/1650 = 2.64 V (VIH 2.0 V).
- Load-time pull-up 400 uA x 1.5k = 0.6 V, unchanged.
- RC with 5 pF input about 1 ns, far inside 10 ns/V.
- Rejected values: 100 ohm gives 0.62 V (thin margin); 1k gives a high of only 1.74 V, under VIH.

FPGA: the hard stop of H13 (fpga_en = run && !hw_trip; pwm3 gated). This ends both fights within about 3-5 clocks of TRIP, and breaks the pin 2-3 hold-on loop, because FPGA_EN low takes EN_REQ, and so EN, low.

DETECTION (shares H13's part): R 10k (CRCW060310K0FKEA) from M<n>_TRIP_OK at U21 pin 2 to converter 2 AIN4 (moved off GND), plus 100k to GND at U21 pin 2. At idle with TRIP low, a healthy TRIP_OK reads at least 3.2 V (code at least 3972). It reads 2.76-2.88 V (code 3577 or less) with the pin 1-2 bridge, and about 1.5 V with the pin 2-3 bridge. FPGA rule: in OFF, and in RUN while TRIP is low, a TRIP_OK code under 3800 latches 'trip path fault' and refuses run.

**Cost.** Per channel: 1 resistor in series (150 ohm), and R49/R98 moved across the split. The detection parts are counted under H13. Layout: one net split near U21 or J13. check.py part 10, the pull-down rule, must follow a pull-down that sits behind a series resistor. The trip now takes the hardware path at once whether or not the bridge is there; the FPGA path adds about 0.1-0.2 us only when the hardware path has failed.

**Check that proves it.** (1) check.py rule: the module's FPGA_EN pin reaches the enable gate's 1A only through one resistor of 100-220 ohm, and the 1.5k pull-down is on the gate side. It fails today: circuit.py 366/368 wire it directly. Planted case: a 0 ohm or 1k value must fail (1k fails the VIH sum). (2) New rule 'trip-en' in test_channel_core_props.py: within N_STOP = 8 clocks of the trip input rising, fpga_en is low in every state. It fails today (channel_core.v:325, fpga_en = run). (3) Harness rule 'tripok-idle': with the converter stand-in returning 3577 on converter 2 input 4 at idle, the channel refuses run and sets the bit. (4) BRINGUP stage 6, new row: bridge U21 pins 1-2 with a wire, force the trip as in 6.6, and every gate is off (scope DRV_INHx and EN); then bridge pins 2-3 and repeat. Also measure U21 pin 2 at idle: about 3.3 V healthy, 2.8 V with the bridge.

**Sources.** SN74LVC2G08 SCES198N p3 (DCT: 1 1A, 2 1B, 3 2Y, 4 GND, 5 2A, 6 2B, 7 1Y, 8 VCC), p5 (VIH 2.0 / VIL 0.8 V at 3-3.6 V; 10 ns/V; note 1, inputs must not float), p6 (Ci 5 pF). SN74LVC1G74 SCES794G p7 (VOL 0.55 V at 24 mA; VOH 2.3 V at -24 mA; VCC-0.1 at -100 uA) and the absolute maximum table (IO +-50 mA). Gowin DS1103 Table 3-23 (printed p61): LVCMOS33 VOL 0.4 V / VOH VCCIO-0.4 V at the drive setting. circuit.py 142 (PULL_DOWN 1.5k), 365-368. channel_core.v 325. Pad gaps: prox.py (U21.1-2, U21.2-3 0.25 mm). Sums: sums.py. Also seen, not in this set: J13 pins 18-20 and J12 pins 42-44 put FPGA_EN next to TRIP at the socket (0.20 mm). A series resistor on the board cannot help there; the H10 self-test would see TRIP read wrongly. Passed to the orchestrator.

### H13. The FPGA answers TRIP with a ramp, not a stop. So if the latch's output side fails (Q-bar stuck high, or TRIP_OK open) while Q still works, the bridge keeps switching. The only quick end is the FPGA's 80 A x 3-period check, and with 'fast' set there is none.

- **Kind:** both  
- **Priority:** before-first-motor

**Proposal.** FPGA (fpga/dual/rtl/channel_core.v and fpga/trial/rtl/safety.v):
- channel_core.v: add `wire hw_trip = t2 || tripped;`. Line 325 becomes `assign fpga_en = run && !hw_trip;`. Line 297 pwm3 becomes `.run(run && awake && !hw_trip)`, which is the 'PROPOSED CHANGE' already written in test_channel_core_props.py:66/194.
- safety.v: add input hard_stop. Beside lines 102-104, `if (state != OFF && hard_stop) begin state <= OFF; id_ref <= 0; iq_ref <= 0; end`, outside the case, so it does not depend on `fast` (line 93). Connect `.hard_stop(hw_trip)`. Recovery is unchanged: tripped is cleared only by clear_fault in OFF, which also pulses trip_reset.
- Also gate fast with !t2 (audit 3, fix 2).
Timing: from the pin, 2 synchroniser flip-flops, then fpga_en is combinational from t2, about 3 clocks (83 ns). inh/inl go through pwm3's flip-flop and the dead-time flip-flop, about 5 clocks (139 ns). That is inside the test's N_STOP of 8 clocks (0.22 us). So when Q-bar or TRIP_OK fails, the trip becomes about 1.2-2.2 us instead of 100-200 us or never.

CIRCUIT, for detection (per channel):
- R 10k 1 % 0603 (CRCW060310K0FKEA) from M<n>_TRIP_OK at U21/U42 pin 2 to converter 2 AIN4. Today AIN4 is on GND (circuit.py 297); converter 1's AIN4 is TEMP_FET, so channel 4 is always an analog input.
- R 100k 1 % 0603 (CRCW0603100KFKEA) from M<n>_TRIP_OK to GND at U21 pin 2. An open between Q-bar and the enable gate then reads 'tripped': EN goes low, which is safe and seen.
FPGA rule, using H9's housekeeping frame: TRIP_OK must read code 3800 or more while TRIP is low, and under 1000 while TRIP is high (in the H10 self-test). Otherwise latch 'trip path fault', which means OFF and no run. That finds a stuck Q-bar or an open trunk, at the next housekeeping cycle when TRIP is low and at the next self-test when TRIP is high.
Branches out to the trip gates U13-U15 (about 60 mm away at x=86, y=24-37) are NOT watched by the readback; an open there is covered by the FPGA's pwm3 gating above. Optional: daisy-chain TRIP_OK Q-bar, U21, U15, U14, U13 and tap the readback at the far end. Not proposed now: it is a route rule the router does not yet have, and it is about 100 mm of track.

**Cost.** FPGA: a few gates and one safety.v input. 2 resistors per channel (4 per board) and converter 2's AIN4 moved from GND to a new net. Behaviour that changes: a trip now goes straight to OFF at any speed, as the hardware already does (channel_core.v comment at 217-218). The 'brake first' path no longer runs after a trip; it still runs for a commanded stop. Over-voltage after such a trip is the H11/audit-12 question, unchanged. Load on Q-bar: 33 uA.

**Check that proves it.** (1) fpga/dual/tests/test_channel_core_props.py: rules 'trip-stop' and 'trip-go' fail today on the real module and pass on the proposed change, as the test's own docstring says. Add 'trip-en' (fpga_en low within 8 clocks) and 'trip-off' (state = 0 within 1 period, including with id_fw nonzero, that is 'fast'). Both fail today. Put this test into `make check`; it is not in the Makefile today. (2) fpga/dual/tests/test_safety.py: hard_stop in RAMP with fast high goes to OFF. (3) sim/14_closed_loop case: TRIP high with TRIP_OK held high, during a 20 A run with field weakening on. Pass if the six commands and fpga_en are low within 1 us and the state reaches OFF. (4) A harness case for the readback: stand-in code 4095 on converter 2 input 4 while TRIP is high must latch the fault. (5) check.py: a 100k pull-down on M<n>_TRIP_OK, and one resistor of at least 4.7k from M<n>_TRIP_OK to converter 2's AIN4. Fails today.

**Sources.** channel_core.v 257 (fast), 270-277, 297, 305, 320, 325. safety.v 40, 88-107. pwm3.v 28-33 (run through two flip-flop stages). test_channel_core_props.py 46-67, 119, 194. circuit.py 296-297, 308-311, 358-359, 365-366. SN74LVC2G08 SCES198N p5 note 1 (inputs must not float). SN74LVC1G74 SCES794G p7. ADS7038 SBAS979C p16 Table 7-2. fmea H13 and its verifier's corrected fix; audit-2026-12-10 findings 3 and 8. Placement from dual.kicad_pcb: U13-U15 at (85.8, 24.5-37.1); U20/U21 at (72.5/80.0, 92.3); U12 at (41, 97). I did not run test_channel_core_props.py here (a Verilator build of a minute or more; the owner asked to keep the load down). The statement that trip-stop fails today is taken from the test's own text and from channel_core.v:297.

**verdicts.** [{"hazard": "H9. R43/R92 open or wrong: all six overcurrent comparators lost, nothing can tell (HI readback on converter 2 AIN7 through 2.2k)", "sound": true, "reasoning": "The principle holds. HI/VS = (R43+R44)/(R42+R43+R44), so every gross single fault in the divider moves HI. I re-derived the nominal 0.7416 (code 3038), the 1 % corners 3022..3053 and the fault codes, and they are right. The 12 pF kickback into 100 nF is 0.4 mV. With the converter in on-the-fly mode (ads7038_link.v line 8) the channel is sampled about 0.78 us after the 5th bit, and 2.35k x 12 pF = 28 ns settles well inside that.\n\nFour things are wrong or missing:\n\n(1) The band of 3014..3061 (about +/-0.8 %) is too tight for real parts and will nuisance-fail. CRCW 1 % parts are +/-100 ppm/K (vishay_dcrcwe3 p1/p2 table), which is +/-1 % each over -40..125 C with no tracking guaranteed. Load-life drift is <=1 % at 1000 h and <=2 % at 8000 h (same datasheet). Widening to roughly 2985..3090 (+/-3 % per resistor) still rejects every fault listed: the nearest are LO cap shorted = 2669, R44 x0.1 = 2717 and R43 x10 = 3898. Coarse mis-stuffing (for example R44 at 8.2k) is left to bring-up row 2.9.\n\n(2) The '2 LSB offset' is the post-calibration figure (SBAS979C p5, 'Post offset calibration'; section 7.3.4). The RTL never sets GENERAL_CFG.CAL: ads7038_link.v writes only 0x05, 0x07, 0x09, 0x0B and 0x10. Either add a CAL write at set-up, or use converter 1's AIN7 = GND reading (which the proposal already gets) as the offset term.\n\n(3) The detection time is wrong. The housekeeping frame rotates through inputs 7, 4 and 3, so HI is read every 3N = 48 periods (2.4 ms), not every N. 'Twice in a row' is therefore about 4.8 ms, not 1.6 ms. That is still acceptable, but state it.\n\n(4) A new pad pair. AIN7 is pin 6 of the WQFN, between AIN6 (pin 5) and AVDD (pin 7) (SBAS979C p3, Fig 5-1). Converter 2's AIN6 is a push-pull output whenever the phase filter is slow (it copies converter 1's settings; circuit.py 286-289).\n- A pin 6-7 bridge, or a 5-6 bridge with the output high, lifts HI to 3.105 V, which puts the upper trip near +145 A.\n- A 5-6 bridge with the output low gives a permanent trip, which is safe.\n- The band check sees the high case (code about 4095), so it is detected, but there is a silent window of up to about 5 ms in RUN.\n- These pairs must go into the pad-gap table proposed under H11, marked 'covered by H9'.\n\nThe same window applies to the forbidden push-pull state. The RTL rule (address 0x09 bit 7 never set) is good: keep it.\n\nCost is right: 1 resistor per channel, no module pins. No passive divider can make every open resistor fail toward a trip (the HI-bottom open is always unsafe), so a readback is the standard answer here.", "better": "Keep the design. Widen the band to about +/-3 % of the ratio (computed in check.py from the drawn tolerances plus TCR x 100 K plus life drift). Add a GENERAL_CFG CAL write to the set-up, or subtract converter 1's AIN7 reading. Correct the detection time to 2 x 3N periods. List converter 2 pins 5-6 and 6-7 in the pad-gap table as covered by the HI band check."}, {"hazard": "H10. Trip chain held 'untripped' by a bridge/open (U19 pins 2-3, 4-5, loss of VCC; U16/U17 pin 2-3; U20 pin 7-6/8): open-drain injection on HI as a self-test", "sound": true, "reasoning": "The numbers check out:\n- HI is pulled to 1.069 V, taking VOL as the worst 0.2 x AVDD (SBAS979C p6; that figure is at 2 mA, and the real sink here is about 0.19 mA, so it is conservative).\n- It crosses 1.65 V after 147 us (tau = 7.42k || 2.2k x 100 nF = 170 us).\n- Recovery tau is 0.74 ms, back within 1 LSB in 5.5 ms.\n- Peak sink is 1.1 mA against the 5 mA IOL limit.\n- The eighth comparator (IN4+ = HI, IN4- = GND) stays off because HI does not reach 0.\n- Every failure of the injection path is either a permanent trip or a failed test. Power-up and converter reset leave the pin analog (SBAS979C p3).\nSo it closes the listed pairs at the next start, clear-fa

## Hazards H14, H15, H38, H39

### H14, part 1 of 2 (FPGA only, can be done first). If one part of the over-voltage path fails (R149/R150 open, R151 short, C165 short, R45/R46 short or open, U17/U38 pins 8-9 bridged, or OUT3 stuck open), that channel's over-voltage trip is gone and nothing shows it. Nothing else limits the bus while the channel brakes into a battery path that takes no current: a full pack whose BMS refuses charge, an open fuse or plug, or a bench supply, which cannot take current back either.

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** A second over-voltage stop in the FPGA, using the channel's own bus reading (VBUS_SENSE on converter 2, input 1). That divider shares no part with OV_SENSE. Files: fpga/dual/rtl/channel_core.v and dual_top.v.

(1) Converter codes: code = V x (3.3/85.7) / AVDD x 4096, which is V x 47.80 at AVDD = 3.3 V. The codes scale with the rail, and so does the comparator's level, so the gap between the two layers holds when the rail moves.

(2) Stop charging at 54.0 V (code 2581) after 2 readings in a row. While the battery-current estimate i_batt is negative, the cut sum (channel_core.v 'room') gets no room for charging. The I_BRAKE path ('a stop above base speed brakes first') is blocked as well, because it would push 10 A more into the bus.

(3) Stop the bridge at 56.5 V (code 2701) after 2 readings in a row. The six commands and fpga_en go low at once, not through the safety ramp or the brake-first path. Status bit 12 (new) latches. Run is refused until clear-faults is given with the bus under 54 V. With the bridge off, the bus can then rise only to the motor's back-EMF, which FPGA_MUST already keeps under 58 V.

(4) Margins:
- Normal running: a full 12S pack is 50.4 V, plus the 1.8 V regen rise in sim/15, gives 52.2 V. That is 1.8 V under the 54 V charging stop.
- Lag: on VBUS_SENSE alone (317 us filter) at sim/15's 21.7 V/ms, the stop acts by about 56.5 + 6.9 = 63.4 V on the real bus. That is under the SMBJ58A's 64.4 V minimum breakdown, but inside the comparator's 58.2-63.1 V band. Part 2 (the H14 entry below) adds the fast OV_SENSE reading: the FPGA then uses max(OV_SENSE, vbus) and acts by about 58.8 V.

(5) Cross-check between channels, in dual_top.v: if M1 and M2 vbus differ by more than 6 % of the larger, for 64 periods, with both above 20 V (code 956), set status bit 11 on both channels and refuse run. This catches a drifting or dead VBUS divider or converter, the FPGA layer's own single point. The 6 % allows 1 % divider parts on both channels plus the converter's gain error (±0.075 % FSR, SBAS979C p5).

**Cost.** No parts.
- FPGA: about 80-150 LUT4 for both channels. This is my estimate. features.md says at most about 1,300 places are left, and fpga/dual/build.py must confirm the fit.
- Two new status bits (11 and 12).
- Braking at a full pack is unaffected below 54 V.
- A bus held between 54 and 56.5 V gets no regenerative braking.

**Check that proves it.** New fpga/dual/tests/test_ov_guard.py (Verilator, built like test_mul_dsp.py).
- Case A: the converter stand-in ramps the vbus code at 21.7 V/ms while the channel brakes. Today the bridge keeps switching past code 2701, so the case fails. With the change, the commands are low within 2 readings of 2701 and status bit 12 is set.
- Case B: a steady 52.2 V with ±0.5 % noise must cause no stop and no charging cut.
- Case C: M2's vbus code 8 % under M1's gives bit 11 on both channels within 64 periods. Fails today: the bit does not exist.
- Hand figures (codes, lag of 6.9 V = 21.7 V/ms x 317 us) are in /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h14_15_38_39/calc.py. The test should assert the same numbers, with a tolerance of 1 code.

**Sources.** - FMEA H14, corrected fixes (1) and (2).
- circuit.py: VBUS_SENSE divider at 262-265; U17/U38 IN3 and the reference at 342-351; OV divider at 1240-1243; FPGA_MUST back-EMF 58 V.
- can_regs2.v 79: vbus goes only to register 28. channel_core.v: the brake-first path and I_BRAKE; regen_max resets to 0.
- Vishay SMBJ 88392 p2: SMBJ58A 64.4 V minimum breakdown.
- sim/15: 26 A of braking, bus +1.8 V (features.md).
- ADS7038 SBAS979C p5: gain error.
- features.md: fit of 18,028 of 23,040 LUT4, about 1,300 places left.

### H14, part 2 of 2 (board and FPGA). The same over-voltage path faults stay hidden, and so do faults that appear in service (a cracked 1 nF). An OUT3 stuck open, and the OC_N, inverter, latch and TRIP chain behind it, is never exercised.

- **Kind:** both  
- **Priority:** before-first-motor

**Proposal.** Circuit, board/dual/circuit.py, converter 2 of each channel (lines 295-297):
- AIN4, today on GND: goes to new net M<n>_OV_SENSE_RD. Add a 1 kΩ 1 % 0603 resistor from M<n>_OV_SENSE_RD to M<n>_OV_SENSE, placed at U17/U38 pin 8.
- AIN7, today on GND: goes to new net M<n>_OV_REF_RD. Add a 1 kΩ 1 % 0603 resistor from M<n>_OV_REF_RD to M<n>_OV_TRIP_REF.
- Converter 1's AIN7 stays on GND. It receives the same channel-7 settings over the shared data-in line. As an open-drain output into ground it draws nothing, and read as an analog input it gives a free zero check.

FPGA, ads7038_link.v:
- Add a third frame each period, after 'done'. Frame 2 asks for a slow input k instead of input 0. Frame 3 returns k's two results and asks for input 0, and chip select then stays low as it does now.
- k = 4 on even periods (OV_SENSE, plus TEMP_FET on converter 1, which FPGA_MUST asks to be read). k = 7 on odd periods (OV_TRIP_REF, plus converter 1's GND).
- This adds 2.0 us to the 50 us period. It comes after the loop's readings, so the loop is not delayed.

FPGA, channel_core.v:
- (i) If |OV_SENSE code - vbus code| > vbus/8 for 64 readings (6.4 ms) with vbus above 20 V: set status bit 11.
- (ii) If the REF code is outside 2881 ± 29 (±1 %) for 8 readings: set bit 11. Both nodes are fractions of the same rail, so the rail cancels.
- (iii) Self-test before the first run after reset, and at each clear-faults while stopped, only with vbus ≥ 23 V:
  - write PIN_CFG 0xE0 and GPIO_CFG 0xE0. GPO_DRIVE stays 0x60, so channel 7 is open-drain. GPO_VALUE bit 7 = 0.
  - converter 2's AIN7 now sinks through 1 kΩ, and REF falls to 0.29 V (0.87 V at the 0.66 V VOL bound).
  - the comparator must trip: at 24 V OV_SENSE is 0.924 V, so it trips above a bus of 7.5 to 22.5 V. TRIP must rise within 1 ms.
  - write PIN_CFG 0x60. Wait 10 ms (REF's time constant is 0.70 ms). Clock the latch. TRIP must stay low.
  - if either step fails: set bit 11.
- Run is allowed only with bit 11 clear and the self-test passed.
- Part 1's over-voltage stop uses max(OV_SENSE reading, vbus).
- New read registers: 33 = OV_SENSE code, 34 = REF code.

What catches each listed fault:
- R149/R150 open, R151 short, C165 short: rule (i), and the self-test fails too.
- R45/R46 short or open: rule (ii). R45 short also fails the self-test.
- Pins 8-9 bridged: the joined node reads 2557 codes at 50.4 V (-11 %), caught by rule (ii), and by rule (i) (+21 % at 36 V).
- OUT3 stuck open, and the inverters, latch and TRIP chain: the self-test, at each power-up and each clear. Between tests, part 1's stop covers.

Faults in the new parts:
- Converter 2's AIN7 shorted to GND: REF goes to 0.29 V and the trip holds. Safe, and visible.
- AIN7 stuck at AVDD: REF goes to 3.18 V (level 82.5 V), but the pin reads full scale, so bit 11 is set.
- AIN4 shorted: the pin reads 0, so bit 11 is set.

Bring-up rows in bringup_check.py, beside 2.11:
- M<n>_OV_SENSE = 0.924 V ± 1 % at 24 V.
- Registers 33 and 34 as expected.
- Planted fault 1: clip 1 kΩ from M<n>_OV_SENSE to GND. Bit 11 must set within 10 ms.
- Planted fault 2: clip 1 kΩ from OV_TRIP_REF to GND. Bit 11 must set.
- The start-up self-test is seen once: a trip, then cleared.

**Cost.** - Parts: 4 x 0603 1 kΩ resistors (2 per channel) and 4 new nets.
- Layout: two short tracks per channel from the comparator side to converter 2.
- FPGA: about 300-500 LUT4 for both channels, by my estimate. build.py and fit.py must confirm it fits.
- Two new read registers. Start-up takes about 12 ms longer.
- ADS7038 sampling kick: its 12 pF lands on the 1 nF, at most 39 mV (1.7 % of the level) for about 3 us, once per 100 us. On REF it is 0.4 mV.
- The start-up overstress already accepted in circuit.py OPEN (bus up before the 3.3 V rail) gains one pin per channel, about 0.32 mA.
- Converter 1's AIN7 can no longer be used for anything else.

**Check that proves it.** New lines in check.py part 13:
- (a) M<n>_OV_SENSE and M<n>_OV_TRIP_REF each reach converter 2's AIN4 and AIN7 through exactly one resistor of 1 kΩ or less. Fails today: both pins are on GND.
- (b) A planted-fault table built from circuit.PARTS: R149 open, R150 open, R151 short, C165 short, R45 short and open, R46 short and open, pins 8-9 bridged. For each, compute both converter codes, apply the rule constants parsed from channel_core.v, and require a flag. The healthy board over its 0.1 % corners and 24-52.2 V must raise no flag.
- (c) Self-test level: REF_test ≤ 0.867 V, so it trips above 22.5 V, under the 23 V gate.

fpga/dual/tests/test_ov_guard.py, new cases:
- OV_SENSE code 0 at vbus 50 V gives bit 11 and refuses run.
- REF code 4095 gives bit 11.
- A TRIP that never rises in the self-test gives bit 11 and refuses run.
- All of these fail today: the bits do not exist.

**Sources.** - ADS7038 SBAS979C:
  - p4: AINx rated GND-0.3 V to AVDD+0.3 V; 10 mA per pin.
  - p5: CSH 12 pF.
  - p6: GPIO VOL ≤ 0.2 x AVDD at 2 mA; IOL 5 mA; leakage 100 nA.
  - p14, Fig 7-1: ESD diodes to AVDD and GND; RSW 150 Ω.
  - p16, Table 7-2: open-drain output configuration.
  - p30: PIN_CFG, GPIO_CFG, GPO_DRIVE_CFG and GPO_VALUE all reset to 0x0.
- LM339LV SNOSDA4D:
  - p6: inputs -0.3 to 6 V absolute; 5.6 V recommended.
  - p8: offset ±3 mV.
  - p20: input range to both rails; inputs not clamped to V+.
- circuit.py: 292-297, 342-351, 1240-1243.
- ads7038_link.v: the frame scheme and its set-up writes.
- FMEA H14, corrected fixes (3) to (5).

### H15. If R151/R157 (the over-voltage divider's lower 3.3 kΩ) opens, the LM339LV's IN3- is driven toward the bus through 82.4 kΩ, far past its 6 V rating. The same package holds phase C's overcurrent comparators. After a later input failure the board can look repaired, with its over-voltage trip dead.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** The 1 kΩ link from M<n>_OV_SENSE to converter 2's AIN4 (H14 part 2) also closes this hazard. No other part is needed.

How the link clamps the pin:
- With R151 open, OV_SENSE is fed through 82.4 kΩ into the 1 kΩ and AIN4's ESD diode to AVDD (SBAS979C p14).
- IN3- = AVDD + VF + I x 1 kΩ:
  - 4.3-4.6 V at 36 V
  - 4.5-4.8 V at 50.4 V
  - 4.8-5.1 V at 80 V
  - 5.0-5.3 V on a 93.6 V surge
- That assumes VF of 0.6-0.9 V. TI gives no figure, so log it as unverified.
- All of these are inside the LM339LV's 5.5 V fault-tolerant range (p20) and its 6 V absolute maximum (p6).
- The current is at most 1.08 mA, under the ADS7038's 10 mA per pin (p4). The ADC pin does pass its own AVDD + 0.3 V rating, current-limited. That is the same kind of overstress already accepted in circuit.py OPEN.

What the board then does:
- The channel latches tripped, which is safe.
- The FPGA reads OV_SENSE at full scale against a normal vbus, sets bit 11, and refuses clear-faults. The 'looks repaired' outcome is gone.
- The capacitor half of H15 is already closed: C165/C169 are '1n 50V C0G' at circuit.py 1243.

Fallback, only if H14 part 2 is not taken (owner's choice): BZX84C5V1LT1G from M<n>_OV_SENSE to GND, one per channel.
- VZ 4.2-5.3 V at 1 mA; IR ≤ 2 µA at VR 2 V; 225 pF at 0 V (onsemi p2).
- It adds up to 6.3 mV (0.27 %) of level error, but its leakage at the actual 2.32 V level is not specified.
- It stretches the filter from 3.2 to 3.9 us.
- With the link fitted it is not needed.

**Cost.** Nothing beyond H14 part 2. The fallback alone costs 2 SOT-23 zeners and the level error above.

**Check that proves it.** New check.py part 13 line: with any one resistor of the over-voltage divider open or shorted, LM339LV IN3- stays at or under 5.5 V up to 93.6 V. Compute it from the netlist plus a clamp model: AVDD + 0.9 V (assumed, marked unverified) behind the series resistor.
- Today, R151 open gives IN3- = VBUS (36-93.6 V), so the line fails.
- With the change it gives at most 5.27 V.
- fpga test_ov_guard.py: an OV_SENSE code of 4095 with vbus at 50 V gives bit 11, and clear-faults does not clear it.

**Sources.** - LM339LV SNOSDA4D: p6 (inputs 6 V absolute, ±10 mA; 5.6 V recommended); p20 (fault tolerant to 5.5 V; 'not clamped to V+').
- ADS7038 SBAS979C: p4 (AVDD + 0.3 V; 10 mA per pin, note 2); p14, Fig 7-1 (ESD diodes to AVDD and GND).
- onsemi BZX84C: p2, BZX84C5V1 row.
- circuit.py: 1240-1243 (C165 already 50 V C0G); OPEN item on the converter inputs at start-up.
- Hand sums: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h14_15_38_39/calc.py

### H38. The pre-charge requirement can be met on paper and still give a plug-in with no pre-charge:
- (i) there is no upper limit on the pre-charge resistor, and a large one stalls the bus near 6 V;
- (ii) there is no dwell time;
- (iii) the plain switch on the battery lead (owner's features.md row 4) closes the main path with no pre-charge;
- (iv) a bouncing contact recloses onto a sagged bus.
Any of these lets the bulk-capacitor inrush pass Panasonic ZSU's 100 A limit.

- **Kind:** bring-up-or-service-test  
- **Priority:** before-full-power

**Proposal.** (1) Rewrite the requirement in four places: REQUIRED_OFF_BOARD['pre-charge'] (circuit.py 1285), the features.md 'Required with that battery' row, BRINGUP.md 116/448, and check.py part 13. New wording: charge the bus through 1 to 10 Ω, hold at least 0.1 s, at every contact that can close the battery path. Cite ZSU p6 ('rush current does not exceed 100 A') beside DRV8353 p10.

Why 10 Ω:
- With EN tied to VIN, the LM5164 starts as soon as its internal bias rails are up (p13-14). TI gives no voltage for that; VIN minimum is 6 V (p4).
- The logic then draws up to 10.8 W (circuit.py 721) as roughly constant power. The bus stalls unless R < Vs(Vb - Vs)/P, which is 16.7 Ω at Vs = 6 V and Vb = 36 V.
- 10 Ω still works for a start voltage down to about 3.4 V.

What is left at 10 Ω:
- The bus settles 3.3 V short of a 36 V battery (2.2 V at 50.4 V).
- Closing onto that gives at most 25 A per capacitor with a 0.01 Ω battery (no-inductance bound). ZSU's limit is 100 A.
- 5RC is 60 ms at 10 Ω.
- The resistor takes 1.5 J and 254 W peak: a pulse-rated part, off the board, the builder's choice.

(2) The plain switch (owner's row 4) is kept, but written as a rule: it must never be the contact that closes onto an empty bus. The cheapest way, off the board, is a push-button in series with the pre-charge resistor, wired across the switch: hold it 0.1 s, then close the switch. The other way is to close the switch only with the anti-spark plug apart. Owner's choice.

(3) A new bring-up row at stage 8, before the main contact first closes: after the dwell, the voltage across the open main contact must be 6 V or less. This is the only check that the builder's own pre-charge works against the board's real load.

(4) An optional FPGA witness (needs H14 part 2's fast reading). Sticky status bit 13 sets if the OV_SENSE reading rises more than 8 V between two readings 100 us apart.
- Closing with no pre-charge rises with a time constant of about 60 us at 0.05 Ω, so it is flagged.
- A 1 Ω pre-charge rises about 2.5 V per 100 us, and regen about 2.2 V, so neither is flagged.
- It records a closure only when the logic was already running: a stalled pre-charge, a bounce, or a switch reclosed within 0.14-0.5 s.

(5) Accept the bounce case (iv) and write it in circuit.py OPEN:
- a 1 ms gap empties the bus at 95 A (79 V) and drops it 25 V at 30 A;
- the reclosure is then an un-precharged closure: up to 82 A per capacitor at 0.05 Ω and 373 A at 0.01 Ω (no-inductance bound);
- the harm is only for a battery plus lead under about 0.041 Ω.
Also correct questions.md row 25: 100 Ω stalls the bus near 6 V.

Considered and rejected: an EN/UVLO divider on the LM5164 (p14 equations 13-14; thresholds 1.5 V rising, 1.4 V falling, p5).
- The hysteresis is only 7 %, so with a large resistor the logic cycles between, for example, 28 and 30 V.
- The main contact can then close onto 28 V from a 50.4 V pack: a 22 V step, 166 A per capacitor at 0.01 Ω.
- It raises the resistor limit only to about 21 Ω at 36 V.

**Cost.** - Board parts: none.
- Off the board: a 1-10 Ω pulse-rated resistor and a push-button (or an anti-spark plug). The builder's parts.
- FPGA bit 13: about 30 LUT4 (estimate).
- One more procedure step at each plug-in.

**Check that proves it.** check.py part 13 (lines 658-665): extend plug_in with a constant-power load (10.8 W, switching on at 6 V over 5 ms, off at 5.5 V).
- At REQUIRED_OFF_BOARD's R_max and 36 V, the bus must settle within 6 V of the battery.
- A planted R = 100 Ω must fail the same rule.
- Today the key has no upper bound and no hold time, so the line cannot pass.

bringup_check.py: the stage-8 'across the open main contact ≤ 6 V' row exists and cites ZSU p6.

Hand figures (16.7 Ω, 10 Ω step 3.3 V, 25 A per capacitor) are in /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h14_15_38_39/calc.py.

**Sources.** - Panasonic ZSU: p6, precaution (2), 100 A rush; p2, EEHZS1K101UP, 15 mΩ.
- TI LM5164 SNVSAU4D: p4 (VIN 6-100 V); p5 (EN 1.45-1.55 V rising, 1.35-1.44 V falling); p13-14 (EN tied to VIN starts at once; internal bias UV not given; equations 13-14).
- circuit.py: 721 (10.8 W), 789 (EN/UVLO on VBUS), 1285 (REQUIRED_OFF_BOARD).
- features.md row 4.
- FMEA H38 and its verifier's stall figures.

### H39. The battery pads (J15/J16, SolderWire-6sqmm, 4.4 mm drill) take at most a 6 mm² lead, rated 54 A. The board is claimed to draw 61.7 A to 95 A. Register 30 resets to 0, which means no battery-current limit, and it covers only one channel; nothing caps the total through the shared lead.

- **Kind:** fpga  
- **Priority:** before-full-power

**Proposal.** A board-total battery-current limit, set as an FPGA build parameter, because it is tied to the pad that is drawn.
- dual_top.v: localparam BATT_TOTAL = 50 A (9930 in the Q15-of-165 A scale). Each channel_core gets the other channel's i_batt through a new port.
- channel_core.v: room = min(the existing per-channel room, BATT_TOTAL - (i_batt + i_batt_other)) when drawing, and BATT_TOTAL + (i_batt + i_batt_other) when charging. Both channels' cut sums then share the total.
- Why 50 A: Stäubli rates 6 mm² at 54 A, and the i_batt estimate leaves out switching and dead-time losses ('a few per cent', channel_core.v).
- Registers 30 and 31 are unchanged; the host can still set lower limits per channel.

Write it down:
- circuit.py block 4, OPEN, BRINGUP row 8.5 (which today says 'under the fuse's 83 A'), and the features.md row 'Battery for both channels at 60 A': the battery pads take at most a 6 mm² lead, 54 A, and the FPGA holds the board to 50 A.
- Log the Stäubli catalogue in datasheet-log.md against J15/J16. This also closes footprints review #25.

Later, the owner's choice:
- a 10 mm² lead (73-75 A, 4.8 mm conductor), or
- a 16 mm² lead (98-100 A, 6.1 mm conductor, 8.5-10.5 mm outside).
Either needs a pad of our own design: about a 5.3 mm or 6.7 mm drill, at the fuse seam. BATT_TOTAL could then rise, but to no more than the warm fuse's 83 A.

**Cost.** - No parts. About 40-80 LUT4 (estimate).
- Battery power only at both channels' corner falls: 50 A instead of the 61.7 A or 95 A claimed.
- One channel alone keeps its 47 A.
- sim/15 runs that show 61.7 A or 95 A must raise the parameter in simulation.

**Check that proves it.** New check.py line beside [42 g]:
- BATT_TOTAL, parsed from dual_top.v, must be at most 0.95 x the WIRE rating of J15/J16's footprint (54 A, so 51.3 A).
- Fails today: there is no total limit, and batt_max resets to 0 (can_regs2.v 88).

fpga test:
- Both channels asked for 47 A from the battery: the sum of i_batt must be held at 50 A (+1 A) after 2 ms.
- One channel alone gets its 47 A.

**Sources.** - Stäubli CAB-Main-11014119:
  - p11: FLEXI-2V 6,0, 3.5 mm conductor, 54 A; 'FLEXI up to 75 °C'.
  - p12: FLEXI-S 6,0 54 A; 10 mm², 4.8 mm, 73 A; 16 mm², 6.1 mm, 98 A.
  - p20: SILI-S 6,0 54 A; 10 mm² 75 A; 16 mm² 100 A.
- KiCad SolderWire-6sqmm_1x01_D3.5mm_OD7mm: drill 4.4 mm.
- circuit.py 1197-1199 and ENTRY: 47, 61.7 and 95 A; fuse 83 A warm (Bel 0ACH p2).
- can_regs2.v 88; channel_core.v (the i_batt estimate and the cut sum).
- check.py WIRE table, 862-866.

**verdicts.** [{"hazard": "H14 part 1 (FPGA-only second over-voltage stop on VBUS_SENSE, regen cut at 54 V, hard stop at 56.5 V, M1/M2 cross-check)", "sound": true, "reasoning": "It closes the harm in H14 (a dead comparator lets braking drive the bus to the 80 V parts). The codes are right: 4096/85.7 = 47.79 per volt, so 54 V is 2581 and 56.5 V is 2701. Status bits 11 to 13 are free: channel_core.v 324 uses bits 0 to 10. The figures need correcting in six places, though.\n\n(a) The cross-check is gated 'both above 20 V'. That misses its own main target. The usual failures of a VBUS divider (upper resistor open, the 3.3k shorted, the 100 nF shorted) make it read 0, and a reading of 0 removes the gate. So a dead VBUS_SENSE goes unflagged, and without part 2 the new layer is then silently gone. The gate must be max(vbus1, vbus2) > 20 V.\n\n(b) The margins leave out tolerances. VBUS_SENSE is 1 % thick film (BOM.md 140: every resistor without a maker's number is 1 %), so the ratio moves by \u00b11.9 %. The rail moves by \u00b12 %: TLV62569 p4 gives VFB 0.588-0.612 V, and the 453k feedback resistor is 1 %. Together the 54 V regen-cut level spans roughly 52 to 56 V. Its low corner meets the 52.2 V regen bus, so braking can be lost on a full pack in normal use. The 6 % cross-check margin is right for 1 % dividers (the FMEA's 3 % assumed 0.1 % parts, which is wrong).\n\n(c) The lag figure is optimistic. '63.4 V, under the SMBJ58A's 64.4 V' leaves out two things: the 2-reading confirmation (up to 100 us, +2.2 V) and the divider's top corner (+1.1 V). It also uses 26 A, but features.md 187 gives about 43 A at first for one channel braking from top speed, about 36 V/ms. The stop then acts at about 67 to 72 V on the bus. That is past the surge diode but still under 80 V, so the hazard is closed, but not with the margin stated.\n\n(d) 'FPGA_MUST already keeps the back-EMF under 58 V' is false. No RTL implements it: a grep of fpga/dual/rtl finds no speed or back-EMF limit, and circuit.py says check.py prints it as OPEN. Also, a hard bridge-off while field weakening is active ('fast') recreates the uncontrolled diode charging that the brake-first rule was written to avoid (lesson 15: 12.5 A).\n\n(e) The FMEA's corrected fix says to add audit's 'skip' flag to ads7038_link.v first (stale vbus = input-0 code after a filter rewrite, audit-2026-12-10 line 995). The flag is still absent from the RTL, and the proposal does not mention it.\n\n(f) 'Shares no part with OV_SENSE' overstates the independence. Both layers take their level from the +3V3 rail and its feedback divider, so a rail drift moves both together, and neither the cross-check nor part 2 can see it.", "better": "- Gate the cross-check on the larger reading. Flag a reading of 0 against the other channel's reading over 20 V.\n- Set the 54 V and 56.5 V codes from the worst-case corners (1 % divider, rail \u00b12 %+), or change the VBUS_SENSE divider to the 0.1 % parts the OV divider already uses. That costs 3 resistors per channel and also tightens the cross-check to about 1 %.\n- When 'fast' is set, answer an over-voltage first with iq = 0 and field weakening held. Cut the bridge only below base speed, or if the bus keeps rising.\n- Do the FPGA_MUST back-EMF limit in the same change.\n- Fix the stale-code skip flag first.\n- Optionally, put a shunt voltage reference (its datasheet to be read) on converter 1's spare AIN7 so the FPGA can check the rail itself."}, {"hazard": "H14 part 2 (1 k\u03a9 links to converter 2 AIN4/AIN7, a third ADC frame, plausibility rules (i) and (ii), comparator self-test by pulling OV_TRIP_REF low)", "sound": true, "reasoning": "This is the only option that detects the listed OV_SENSE and reference faults while running, and it exercises OUT3, OC_N, both inverters and the latch.\n\nI checked the figures, and they hold:\n- ADS7038 SBAS979C: p4 (AINx GND-0.3 to AVDD+0.3, 10 mA, note 2); p5 (CSH 12 pF; GE \u00b10.075 %FSR); p6 (VOL \u2264 0.2 AVDD at 2 mA, IOL 5 mA); p14 (ESD di

## Hazards H16, H17, H18, H19

### H16: the 12 V regulator (U51, LM5164) loses its feedback and +12V runs to 34-56 V, above U52's 32 V and the 25 V capacitors. Corrections to the FMEA from TI's own pin analysis (SFFS340A Table 4-3/4-4): RON open also gives 'VOUT > set voltage'. TI rates a FB-PGOOD bridge with PGOOD left open as class D (no effect), not a latched runaway. An EN/UVLO-RON bridge with EN wired straight to VIN is class A (damage).

- **Kind:** both  
- **Priority:** before-full-power

**Proposal.** ONE NEW BLOCK, SHARED WITH H17: TLV1702 dual comparator plus a TL431B reference, both powered from +12V.
(1) Parts. U_new1 TI TLV1702AIDGKR (VSSOP-8; pins 1 1OUT, 2 1IN-, 3 1IN+, 4 V-, 5 2IN+, 6 2IN-, 7 2OUT, 8 V+): V+ on +12V with 100 nF to GND, V- on GND. U_new2 TI TL431B, I-temp grade, SOT-23-3: cathode and REF tied together, giving a 2.495 V reference on net SUP_REF. It is fed from +12V through 6.8 kOhm (1.4 mA at 12 V, inside the 1-100 mA IKA range), with 100 nF on SUP_REF. Read the TL431's pinout from SLVS543S before drawing it; it is not stated here.
(2) Comparator 1 (OV12): 1IN- = +12V through 48.7 kOhm over 10.0 kOhm, 1 %. 1IN+ = SUP_REF. 1OUT goes on a new net BK12_EN.
(3) U51 EN/UVLO moves off VBUS onto BK12_EN: 1.00 MOhm from VBUS to BK12_EN, and 90.9 kOhm from BK12_EN to GND (TI's divider, SNVSAU4D eq. 13-14). Start 17.4-18.6 V, stop 16.2-17.3 V, so the 24 V bench still runs. EN is 5.0 V at 60 V and 7.75 V at the SMBJ58A's 93 V clamp, under the 100 V rating and under the comparator output's 36 V. The EN-RON bridge becomes TI class C instead of A.
(4) Trip point 14.65 V nominal, 14.11-15.20 V over the TL431B (2483-2507 mV, plus 34 mV over temperature), the 1 % resistors and the comparator's 5.5 mV offset. The rail's normal maximum is about 12.5 V. Once tripped, the comparator holds EN at 0.6-0.9 V or less (TLV170x output swing). That is under the 1.35 V minimum enable-falling threshold, so the LM5164 is in standby and does not switch (p5). +12V then regulates hysteretically near 14.7 V, with a worst peak of about 15.2-15.5 V (L1's energy at 1.75 A dumped into about 30 uF). That is far under U52's 32 V and the 25 V capacitors. The board keeps working in a safe, degraded state.
(5) So the FPGA sees that degraded state: converter 2 AIN7 of channel 1 (now tied to GND) gets +12V through 40.2 kOhm over 10.0 kOhm. That is 2.41 V at 12.09 V and full scale at 16.4 V. Spare inputs 4 and 7 are analog inputs on both converters (the shared SDI makes only channels 5 and 6 outputs: circuit.py 287-290). New FPGA_MUST row: read +12V at least every 10 ms; above 13.5 V, stop both channels and latch a 'supply' fault.
(6) BRINGUP 1.2: recompute the band with the new +12V loads, so that a shorted R133 (453 k) fails it.
NOT CLOSED: U51's own high-side FET stuck on (+12V = VBUS). See the accept-and-document entry.

**Cost.** Shared block for H16 and H17: 1 TLV1702 (VSSOP-8, about 3 x 4.9 mm), 1 TL431B (SOT-23), 6 resistors and 2 x 100 nF on the 12 V side. U51 EN gets 2 resistors. Board area is roughly 35 mm2, one side, near U51. +12V load grows by about 1.6 mA, negligible against the 765 mA budget; add it to LOADS anyway. The board no longer starts below about 18 V of bus. One GND tie on the ADC becomes a divider. FPGA work: one slow read slot on channel 7 and a rail-check block in fpga/dual/rtl (ads7038_link.v and channel_core.v). No new FPGA pins.

**Check that proves it.** Failing today: a lesson-17 case in sim/17_supplies with R132 open at 50.4 V. Known answer today: +12V about 47.4 V (the FMEA's figure). With the block: +12V peak 15.5 V or less (hand figure 14.65 V trip plus about 0.6 V; tolerance +-0.5 V), and never above 25 V. A second case with R131 (RON) open gives the same result. check.py part 13 gets a new row: walk the nets from +12V through the OV12 divider and the comparator to U51 EN/UVLO, and fail unless +12V at 15.2 V puts EN below 1.35 V. Its planted case removes 1OUT from BK12_EN; the row must then fail. The FPGA gets a testbench in fpga/dual with a planted +12V reading of 14.7 V, which must give a latched stop.

**Sources.** LM5164 SNVSAU4D: p4 (EN 100 V, FB and RON 5.5 V), p5 (VEN rising 1.45-1.55 V, falling 1.35-1.44 V, shutdown below 0.45-1.1 V), p13-14 (6.3.9 EN/UVLO, PGOOD), p6 (peak limit 1.25-1.75 A). TI SFFS340A (LM5164 FIT, FMD, pin FMA), Tables 2-1, 3-1, 4-2, 4-3, 4-4. TLV170x SBOS589D: p5 (pins), p6 (40 V absolute maximum, inputs clamped to the rails), p7 (Vos 5.5 mV, output swing 600/900 mV, tpHL 460 ns, tpLH 560 ns). TL431 SLVS543S: p5 (IKA 1-100 mA), p12-14 (B grade 2483-2507 mV, VI(dev) 34 mV I-temp, Imin 1 mA). circuit.py 788-801, 287-297 (spare ADC inputs). Figures: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h16-19b/nums.py. Datasheets downloaded by another agent, not yet in docs/datasheets or logged: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h16-19/{tlv1704.pdf,tl431.pdf,sffs340.pdf}.

### H17: the 5 V regulator (U52, TPS62933) loses its feedback and +5V runs to 11.8 V, above U53's 6 V, the TPS2553s' 7 V and the module's input. Its own OVP watches FB, so it never acts. Hiccup needs current limit as well, so that does not act either.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** A crowbar on +5V, made from comparator 2 of the same TLV1702 (H16 entry), plus a logic MOSFET.
(1) Comparator 2 (OV5): 2IN+ = +5V through 11.5 kOhm over 10.0 kOhm, 0.1 %. 2IN- = SUP_REF (the TL431B). 2OUT goes to net OV5_G, with 2.2 kOhm from +12V to OV5_G.
(2) Q_new: Diodes Inc. DMN3404L-7 (SOT-23, 30 V, +-20 V gate, IDM 30 A, VGS(th) 1.0-2.0 V, Ciss 498 pF, Qg 3.8 nC at 3 V). Gate on OV5_G, drain on +5V, source on GND, placed at C144/C145.
(3) Normal state: 2IN+ is below SUP_REF, the output pulls OV5_G down and the FET is off. Output swing is 0.9 V or less at 4 mA or less (5.5 mA at 12 V is just over that condition: measure VOL at bring-up, it must be under 1.0 V).
(4) Trip point 5.364 V nominal, 5.25-5.48 V over every tolerance. The rail's static maximum is 5.14 V (0.8 V +1 %, 1 % resistors).
(5) On over-voltage the output lets go and +12V charges the gate through 2.2 kOhm. Comparator 0.56 + 0.37 us, gate about 1 us. In current limit the rail rises 0.09-0.18 V/us (IHS_LIMIT 4.2-5.8 A into 30-60 uF), so the peak is about 5.75 V at 45 uF effective and 5.85 V at 30 uF. That is under U53's 6 V.
(6) The FET then shorts +5V. U52 is at its current limit with FB below 65 %. After 256 us it enters hiccup (off for 10.5 x tSS, about 50 ms), and it repeats. The crowbar's average loss is about 0.15 W or less, against the FET's 0.72 W.
(7) +5V collapses, then +3V3, then RAIL_OK (H18 entry). SYS_OK goes low and both bridges are off. The board does not run until repaired, so the fault is detected.
(8) Reliability, both checked: if the comparator loses its supply, its output floats, the gate is pulled up and the crowbar fires (safe and loud). A 2OUT-V+ bridge (pins 7-8) does the same.
Covers: R135 open, R136 short, FB pin open, the SS-FB bridge, and a 12 V runaway feeding through U52 (with the H16 block it stays at 15 V).
NOT CLOSED: U52's high-side FET stuck on. The node +5V = +12V is held only by the LM5164's 1.25-1.75 A limit, and the gate drive falls with it, so the FET may run linear at about 3 W. See the accept-and-document entry.

**Cost.** Shares the TLV1702 and TL431B with H16. Adds 1 DMN3404L (SOT-23), 3 resistors (two of them 0.1 %), about 12 mm2. It draws 5.5 mA from +12V while the 5 V rail is healthy, because the comparator holds OV5_G low. Nuisance-trip margin is only 110 mV between the 5.14 V static maximum and the 5.25 V lowest trip; lesson 17's load step (35-54 mV) and an encoder hot-plug must be shown to stay under it. TPS62933 EN stays open, so U52 is untouched.

**Check that proves it.** Failing today: a lesson-17 case with R135 open. Known answer today: +5V about 11.8 V (0.98 x 12.09 V). With the crowbar: +5V peak 5.9 V or less (hand figure 5.36 V trip plus 0.4-0.5 V; tolerance +-0.15 V), then U52 hiccups (no switching 256 us after the trip). A second case with R136 shorted must give the same. The existing load-step and encoder-short cases must not fire the crowbar (+5V stays at least 50 mV under the 5.25 V lowest trip). check.py part 13 gets a new row: 'TLV62569 VIN 6 V is at least the crowbar's highest trip plus its overshoot'. Its planted case takes 2OUT off OV5_G and must fail.

**Sources.** TPS62933 SLUSEA4D: p3 (pins), p5 (VIN 32 V, EN 6 V), p6 (IHS_LIMIT 4.2/5/5.8 A), p7 (OVP 115 %, UVP 65 %, thiccup_ON 256 us, thiccup_OFF 10.5 x tSS), p24 (OVP compares FB), p25 (hiccup needs FB below 65 % and current limit). TLV62569 SLVSDG1C p4 (VIN, EN, PG 6 V absolute maximum). TPS2553 p5 (7 V). TLV170x SBOS589D p5-p7. TL431 SLVS543S p12-14. Diodes DMN3404L DS31787 Rev. 9-2: p2 (VDSS 30 V, VGSS +-20 V, IDM 30 A, PD 0.72/1.4 W), p3 (VGS(th) 1.0-2.0 V, RDS(on) 42 mOhm at 4.5 V, Ciss 498 pF, Qg 3.8/5.3/11.3 nC). circuit.py 802-826. Downloaded, NOT yet in docs/datasheets or the log: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h16-19b/dl/DMN3404L.pdf. Figures: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h16-19b/nums.py.

### H18: +3V3 running HIGH (U53's high-side FET short: 5.0 V with PG released) is not seen. The trips and the ADC readings all scale by 1.5, and the module's I/O banks get 5 V. A lost U53 feedback gives about 5 V with PG low.

- **Kind:** both  
- **Priority:** before-first-motor

**Proposal.** A window supervisor on +3V3 whose outputs make a new rail-good net, RAIL_OK, as one input of the may-run gate (H19 entry). The FPGA also checks an absolute reference.
(1) U_new3 TI TPS3700DDCR (SOT-6; pins 1 OUTA, 2 GND, 3 INA+, 4 INB-, 5 VDD, 6 OUTB). VDD is fed from +3V3 through 1.0 kOhm, with 100 nF. The series resistor makes a VDD-OUTB bridge (pins 5-6) fail safe: when OUTB asserts it pulls VDD under UVLO, and UVLO drives OUTA low.
(2) Sense string from +3V3: 174 kOhm, then tap INA+, then 4.53 kOhm, then tap INB-, then 22.1 kOhm to GND (1 %, 16 uA).
- Over-voltage (OUTB low when INB- is above 396-404 mV): 3.63 V, 3.56-3.70 V. That is above the rail's 3.44 V maximum (BRINGUP 2.4) and under the GW5A VCCIO's 3.75 V.
- Under-voltage (OUTA low when INA+ is below 387-400 mV): 2.97 V, 2.89-3.04 V. This replaces PG's 90 % (audit 18).
(3) OUTA and OUTB are wired together on RAIL_OK, with a 1.0 kOhm pull-up to +3V3. That is 3.3 mA, with VOL 250 mV or less (p6), under the gate's 0.8 V. The rising edge with 15 pF or less is about 8 ns/V, inside the gate's 10 ns/V.
(4) RAIL_OK goes to input A (pin 1) of the SN74LVC1G11 (H19 entry). With +3V3 at 5 V, OUTB pulls RAIL_OK low, so SYS_OK and both ENABLEs go low within about 20 us (tPHL 18 us), whatever the FPGA does.
(5) U53 PG is left unconnected, which BK3 p7 allows: 'Leave the PG pin unconnected when not used'.
(6) Second, independent path: converter 2 AIN4 of channel 1 (now GND) reads SUP_REF (TL431B, H16 entry) through 10 kOhm. It samples together with converter 1 AIN4 (TEMP_FET), which FPGA_MUST already requires the FPGA to read, so the slot costs nothing. New FPGA_MUST row: if SUP_REF reads outside 2.449-2.541 V against the 3.2-3.45 V AVDD band, AVDD is wrong (or the reference has failed), so stop and latch. This also exposes a dead TL431, which would otherwise silently disable the H16/H17 trips.
Residual, accepted: the module's banks still see about 5 V in both U53 failure modes. The bridges are off; the module may need replacing.

**Cost.** 1 TPS3700 (SOT-6), 3 + 2 resistors, 1 capacitor, about 15 mm2. +3V3 load: 33 uA, plus 3.3 mA only while RAIL_OK is held low. U53 loses its PG connection. One ADC GND tie becomes a 10 kOhm feed. FPGA: a reference check in the existing TEMP_FET read. Not covered: the overstress of the module's VCCIO in either U53 failure mode (category c, damage only).

**Check that proves it.** check.py part 13 gets a new row, 'a 3.3 V rail held at 5 V turns SYS_OK low': walk the nets from +3V3 through the TPS3700 string to RAIL_OK and into the may-run gate, using the thresholds above. It fails today, because nothing on RUN or SYS_OK trips on over-voltage. Its planted case takes OUTB off RAIL_OK and must fail again. Second row: the OV threshold's lowest (3.554 V) must be above BRINGUP 2.4's 3.440 V plus 50 mV of ripple, and its highest (3.704 V) under 3.75 V. Lesson-17 case with R137 open: +3V3 about 5 V and RAIL_OK low within 30 us. FPGA testbench: SUP_REF read as 0.66 of its true code (AVDD at 5 V) must give a latched stop.

**Sources.** TPS3700 SBVS187G: p4 (pins, OUTA and OUTB behaviour), p5 (VDD 20 V absolute maximum), p6 (VITP 396-404 mV, falling threshold 387-400 mV, VOL 250 mV at 3-5 mA, UVLO 1.3-1.7 V with OUTA low, 450 us power-on), p7 (tPHL 18 us, tPLH 29 us). TLV62569 SLVSDG1C p7 (PG may be left unconnected; table 1), p4. GW5A DS1103 table 3-3 (VCCIO 3.75 V). ADS7038 (AVDD is the reference). SN74LVC1G11 SCES487J p4-5. circuit.py 287-297, 836-837, 1250-1265. TPS3700 pdf (another agent's download, to be moved and logged): /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h16-19/tps3700.pdf.

### H19: a bridge or leakage of 15 kOhm or less between U53 VIN (+5V, pin 4) and PG (pin 5, on RUN) holds RUN high through R159's 10 kOhm. That defeats the stop wire, FAR_LOST and the power-good hold.

- **Kind:** circuit  
- **Priority:** before-first-motor

**Proposal.** Take PG off RUN and give the rail condition its own gate input. RUN goes back to being driven push-pull.
(1) Replace the may-run gate SN74LVC1G08DBVR with TI SN74LVC1G11DBVR (3-input AND, SOT-23-6; pins 1 A, 2 GND, 3 B, 4 Y, 5 VCC, 6 C).
(2) Pin assignment, chosen by neighbour. Each assignment was checked against the pinout.
- A (pin 1, next to GND) = RAIL_OK, the open-drain net from H18: a bridge pulls it low, which is fail-safe.
- B (pin 3, next to GND only) = WDT_OK.
- C (pin 6, next to VCC pin 5) = RUN. RUN is driven push-pull by the NOR gate, so leakage cannot move it. Only a hard C-VCC solder bridge can, and bring-up rows 3.2 and 3.3 catch that at assembly.
- Y = SYS_OK, as now.
(3) Delete R159 (the 10 kOhm from RUN_NOR to RUN) and merge RUN_NOR into RUN.
(4) U53 PG becomes unconnected (H18 entry; allowed by BK3 p7). +5V then sits next to nothing on the stop chain at U53. A VIN-PG bridge does nothing.
This also closes OPEN item 42 r (RUN's edge through 10 kOhm into 4 pF is 12.1 ns/V, against the gate's 10 ns/V): RUN is push-pull again.
If H18's TPS3700 is not adopted, RAIL_OK = U53 PG with a 10 kOhm pull-up to +3V3 on input A. A VIN-PG bridge then defeats only the under-voltage hold, not the stop line.
Layout rule to add: RUN, RAIL_OK and WDT_OK copper at least 0.5 mm from any +5V or +12V copper, plus a cleaning and coating note.
Residual of this class, already present: every logic gate's Y (pin 4) sits next to VCC (pin 5). A bridge there holds SYS_OK high. Only the stop test catches it (bring-up/service entry).

**Cost.** Part swap, same footprint size (SOT-23-6 for SOT-23-5); one resistor fewer (R159). The 1.0 kOhm RAIL_OK pull-up is counted in H18. Footprint and symbol: a new KiCad symbol 'channel:SN74LVC1G11', and its datasheet logged. sim/14_closed_loop drives RUN directly and needs no change. check.py parts 7 and 13 must take a third input.

**Check that proves it.** New row in check.py part 7 (the level solver): plant a resistance from +5V to RUN of 0 Ohm and of 15 kOhm, and require RUN and SYS_OK low in every stop row of the isolator table. It fails today (RUN reaches 2.0 V or more through R159). It passes once RUN is push-pull from the NOR gate, at 15 kOhm and above; a 0 Ohm bridge on push-pull is shown as a hard fault, caught at stage 3. A pin-adjacency row (pinlog): no pin on RUN, RAIL_OK or WDT_OK may sit next to a pin on +5V or +12V. It fails today at U53 pins 4-5. BRINGUP stage 1 gets a resistance row '+5V to RUN: open'.

**Sources.** SN74LVC1G11 SCES487J (Rev. Nov 2026): p3 (pin table, DBV), p4 (VI 6.5 V absolute maximum; VIH 2 V and VIL 0.8 V at 3-3.6 V; VI 0-5.5 V), p5 (input edge 10 ns/V at 3.3 V; Ci 3.5 pF). TLV62569 SLVSDG1C p3 (DDC pins), p7 (PG may be left unconnected). circuit.py 389-390, 1119, 1250-1265, 1328-1330. Downloaded, NOT yet in docs/datasheets or the log: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h16-19b/dl/sn74lvc1g11.pdf.

### What H16-H18 leave: a regulator's own high-side FET stuck on. U51: +12V = VBUS, up to 60 V. U52: +5V = +12V, crowbar held only by U51's current limit. U53: +3V3 = 5 V, which H18 catches but the module still gets. The 5 V on the module banks in both U53 modes.

- **Kind:** accept-and-document  
- **Priority:** later

**Proposal.** Accept them, and write each down in circuit.py's OPEN list and decisions.md with its numbers.
(a) U51 FET stuck on. TI's own figures for the LM5164 in a motor-control mission profile: 13 FIT in all, 5 FIT die. 'SW power FET stuck on' is 5 % of die failures, which gives 0.25 FIT: about 2.5e-6 over a 10,000 h life. The figures exclude overstress, so they hold only while the bus stays under the 100 V rating (the SMBJ58A clamps at about 93 V). Closing it would take a 60 V DC fuse in U51's VIN plus a crowbar on +12V: two parts more and a fuse datasheet. That is out of proportion at 0.25 FIT.
(b) U52 FET stuck on. No TI FIT or FMD document for the TPS62933 was found or read, so this is NOT quantified from a source. If it were like the LM5164 (5 % of die failures), it would be of the same order.
(c) U53, either mode: the module's VCCIO sees about 5 V against 3.75 V. The bridges are off (H18), so the cost is a module.
The OPEN text says outright that the H17 crowbar does not cover (b): the FET may run linear at about 3 W until it fails, short or open.

**Cost.** No parts. Three OPEN entries and a decisions.md entry for the owner to confirm.

**Check that proves it.** check.py part 13 prints each item as OPEN, as REQUIRED_OFF_BOARD does. A test fails if any of the three keys is missing.

**Sources.** TI SFFS340A (LM5164 Functional Safety FIT Rate, FMD and Pin FMA, Rev. A, Dec 2025): Table 2-1 (13 / 5 / 8 FIT, IEC TR 62380, motor control), Table 3-1 (FET stuck on 5 %; overstress excluded). LM5164 SNVSAU4D p4 (VIN rating). GW5A DS1103 table 3-3. The fmea's own supplies table rows for U51, U52 and U53. Document copied by another agent, to be moved to docs/datasheets and logged: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h16-19/sffs340.pdf.

### The new monitors (OV12, OV5, the 3.3 V window, and the TL431 they share) can fail silently and stay unnoticed until a second fault. Examples: a comparator output open, a V- to 2IN+ bridge (pins 4-5) grounding the OV5 sense, a sense resistor open.

- **Kind:** bring-up-or-service-test  
- **Priority:** before-first-motor

**Proposal.** Bring-up rows at the 24 V bench, with the module not fitted where stated. Repeat them at each service.
(1) Test point on the OV12 divider tap. Inject 3.0 V through 10 kOhm: U51 must stop (+12V falls under 10 V within 1 ms). Release: +12V returns to 12.2 V.
(2) Test point on the OV5 divider tap, module not fitted. Inject 3.0 V through 10 kOhm: +5V collapses and U52 hiccups (+5V under 1 V, restarting about every 50 ms). Release: back to 5.0 V.
(3) Test point on INB- of the TPS3700. Inject 0.6 V through 10 kOhm: RAIL_OK and SYS_OK go low. Then on INA+, pulled to GND through 1 kOhm: RAIL_OK low.
(4) Read SUP_REF with the meter: 2.449-2.541 V. Then read the FPGA's SUP_REF, +12V and +5V codes against the meter, within 1 %.
(5) Stage-1 resistance rows: +5V to RUN open, +12V to OV5_G 2.2 kOhm, BK12_EN to GND 90.9 kOhm parallel with its loads.
At start-up, the FPGA checks (4) on its own each time, through the REF and rail readings.

**Cost.** 4 test points (about 1 mm2 each), bring-up time about 10 minutes, and BRINGUP.md rows. No parts.

**Check that proves it.** bringup_check.py (board/dual) gets a row for each of the five, with its pass band taken from circuit.py's values. It fails if a test point's net is not on the board (layoutcheck).

**Sources.** Same pages as the H16-H18 entries. BRINGUP.md 1.2-1.5, 2.2-2.4, stage 3 rows 3.2-3.3.

**verdicts.** [{"hazard": "H16: 12 V regulator U51 (LM5164) losing its feedback; shared TLV1702 + TL431B block driving U51 EN/UVLO", "sound": false, "reasoning": "The approach is right: an open-collector comparator on EN/UVLO, with EN fed from TI's divider. It closes every feedback fault (R132 open, R133 short, FB open, RON open). The checks agree with the datasheets: TLV170x has open-collector outputs that may be pulled 'up to 36 V above V-, regardless of supply' (SBOS589D p1). The VSSOP-8 pinout is correct (p5). VOS is 5.5 mV over temperature, and swing from the rail is at most 600 mV at 0 mA and 900 mV at 4 mA (p7). LM5164 EN rising is 1.45-1.55 V and falling 1.35-1.44 V, with no switching under 1.5 V (SNVSAU4D p3 pin table, p5). SFFS340A Table 4-4 rates EN-RON through a resistor as class C and EN shorted directly to VIN as class A. The proposal's figures are right: the 1 M/90.9k start is 17.4-18.6 V and EN is 5.0 V at 60 V; the trip is 14.65 V (14.11-15.20 V); overshoot is about 15.2 V. As written, though, it has two defects. (1) NEW SINGLE FAULT: if the 90.9k is open, BK12_EN rises toward VBUS through 1 M, and the comparator's output pin sees up to 60 V (93 V at the SMBJ58A clamp). The datasheet allows only 36 V on it. Its absolute-maximum table gives 40 V supply and does not list the output. One open resistor can then destroy the shared TLV1702. If its die fails with 2OUT stuck low, the H17 crowbar is lost silently as well. UVLO is gone too. (2) The TL431's 100 nF on SUP_REF is in the oscillation region. SLVS543S Figure 6-18 (p18) is the chart for 'TL431B ... SOT-23'. On curve A (VKA = Vref) at about 1.4 mA, roughly 0.01 uF to about 3-4 uF lies under the curves, which the datasheet calls oscillation-prone. 100 nF is the classic mistake. An oscillating reference makes every trip point in H16, H17 and H18 undefined. Smaller points: (a) Vref is specified at IKA = 10 mA, not 1.4 mA. Add |ZKA| up to 0.5 ohm x 8.6 mA, about 4 mV (p13). Imin is 0.7 mA maximum, not 1 mA. (b) TL431BI is rated -40 to 85 C only (p13; ordering table). TL431BQ (p14) matches the TLV1702's and TPS3700's 125 C. (c) The TLV1702 has no internal hysteresis. A few mV from Rh (SBOS589D Figure 20) stops chatter on the degraded-state edge. (d) The +12V divider into converter 2 AIN7 is 8 kOhm into a 12 pF sampling capacitor (ADS7038 CSH) with no capacitor at the pin. Add one, as the other slow inputs have. (e) Stage-1 resistance rows are needed for both halves of the OV12 divider. If the 48.7k is open or the 10k shorted, the trip is disabled silently, and an injection at the tap does not show it.", "better": "Keep the block, with four changes. (1) Clamp BK12_EN with a Zener of about 10-12 V to GND. BZX84C is already in docs/datasheets: read it for leakage at 5 V. That holds the comparator output and RON's neighbour below their ratings if the 90.9k opens. A second option is to split the 1 M into two series resistors, so one opening fails safe (EN low). (2) Take the 100 nF off the TL431 cathode. Leave SUP_REF bare, or under about 5 nF, which reads as stable on Fig 6-18; confirm on the chart. Put the filter capacitor behind the 10 kOhm into the ADC (H18), which isolates it from the TL431. A shunt reference that is stable with any capacitance would also do, but its datasheet has to be read first. (3) Use TL431BQ. (4) Add capacitors at the new ADC inputs and the stage-1 divider rows. A cheaper alternative was considered and not preferred: a Zener plus NPN on EN removes the reference but is less precise and gives no SUP_REF for H18."}, {"hazard": "H17: 5 V regulator U52 (TPS62933) losing its feedback; crowbar from TLV1702 channel 2 and DMN3404L", "sound": false, "reasoning": "As drawn, the crowbar does not latch, so it is not a crowbar. 2IN+ is +5V through 11.5k/10k, against REF, with no hysteresis. The moment the FET pulls +5V under about 5.36 V, the comparator (tpHL 460 ns typ) pulls OV5_G low again. U52 has lost its FB and sits at maximum duty, so it keeps driving its current l

## Hazards H20, H21, H22, H23, H24, H25

### H20. The stop wire can be cut off from U54 (the far-side inverter), or left with no pull-down, and nothing shows it: R103 open, R102 open with a stop contact that opens to stop, or U54 pin 2 open. RUN_F then floats, and D2's leakage pulls it toward 'run'.

- **Kind:** both  
- **Priority:** before-first-power

**Proposal.** CHANGE A (circuit): add one resistor, 22 kohm 1 % 0603, from RUN_F to GND_F, placed at U54 pin 2. Code: R("can", "22k", "RUN_F", "GND_F", note="pull-down at the inverter's input: stop if R103 or R102 opens"), next to D2 at circuit.py ~1119. The value was checked by sums.py against the G14 limits (SCES218AA p7):
- Wire driven to the cable's 5 V, with resistors 1 % the wrong way and 5 uA out of the input: 3.04 V at 4.5 V, against VT+ max 2.74 V; 3.72 V at 5.5 V, against 3.33 V. It reads run.
- R103 open, or R102 open with the wire open: 35 uA (BAS16 30 uA at 25 V and 150 C, BAS16LT1/D p2, plus G14 II 5 uA) x 22.2k = 0.78 V, against VT- min 1.41 V. It reads stop.
- 33k leaves 0.01 V of margin in the shared-wire case (H21). 47k fails (1.66 V). So 22k.
The wrong-plug sums improve and must be rewritten in block 7 and check.py part 9:
- 24 V on the wire with the cable's 5 V absent: the far rail is now 4.73 V (was 5.2 V).
- 5 V wire broken with the stop wire high: 1.08 V (was 1.19 V).
- 24 V with 5 V present: the new resistor takes 1.8 mW.
The stop driver's load per board rises from 0.55 to 0.72 mA at 5.5 V.
CHANGE C (FPGA, shared with H21/H23-H25) covers what a resistor cannot: U54 pin 2 lifted from its pad. That pin is still undefined, and the start test (H25) sees it only if it reads run during the press. Add to OPEN: 'U54 pin 2 lifted: undefined; found only by the stop test at the next start'.
BRINGUP:
- Row 1.14 (connector pin 5 to pin 2) becomes 7.62 kOhm: 10k in parallel with (10k + 22k). It is no longer 10.00k.
- New stage 1 row: U54 pin 2 to GND_F, nothing plugged, reads 10.48 kOhm: 22k in parallel with 20k. Lower if the meter turns D2 on.
- Add U54 to stage 1's visual list (pin 2 lifted, pins 2-3 bridged).

**Cost.** One 0603 resistor on the far side, beside U54: about 4 mm2, top side, no plane hole. Stop driver current +0.17 mA per board. Block 7's wrong-plug sums must be rewritten. They improve.

**Check that proves it.** Fails today, passes with the change. sums.py (/tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h20-25/sums.py, output sums.out, 26 PASS) has lines 'R103 open: RUN_F = 0.78 V < 1.41 V' and 'wire at 4.5 V reads RUN: 3.04 V > 2.74 V'. On the drawn circuit the R103-open case has no path to GND_F: 'FAIL-AS-EXPECTED'. Proposed for the project: a new part 14 in board/dual/check.py, 'stop-line opens'. It opens R103, then R102 with the wire open, and needs STOP_F high (stop) from the drawn values. It fails on circuit.py as it is now (RUN_F has only U54 and D2) and passes with the 22k. Also redo part 9's wrong-plug sums from the drawn values (4.73 V, 1.08 V).

**Sources.** SN74LVC1G14 SCES218AA p7 (VT+ max 2.74/3.33 V, VT- min 1.41/1.87 V, II +-5 uA). onsemi BAS16LT1/D p2 (IR 30 uA at 25 V and 150 C; the table header says mAdc but the values read as uA, as circuit.py already takes them). Vishay D/CRCW e3 p1 (0603, 0.1 W). circuit.py 456-485, 521-525, 1109-1119. fmea H20 verifier. BRINGUP row 1.14.

### H21. D2 (BAS16, RUN_F to +5V_F) failing short makes that board read 'run' whatever the wire does. On a shared cable it also lifts the wire to 1.50 V at 4.5 V, above VT- min 1.41 V, so a healthy board may not stop either. Nothing detects it in service.

- **Kind:** both  
- **Priority:** before-first-motor

**Proposal.** No clamp redesign. A clamp to GND_F brings back the Zener's fault. Two BAS16s in series put RUN_F at about 7 V, over the G14's 6.5 V limit (SCES218AA p5). A large series resistor before D2 defeats the clamp: about 15 V at RUN_F with 24 V on the wire. Two cheap changes instead.
1. CHANGE A (the 22k from RUN_F to GND_F of H20) also closes the shared-wire half. With D2 shorted on board A and the wire left open, healthy board B's input sits at 1.22 V at 4.5 V and 1.43 V at 5.5 V, under VT- min 1.41 / 1.87 V, so board B stops. Today board B sees 1.50 V at 4.5 V, which fails.
2. CHANGE C (the FPGA start test, H25) finds the shorted board itself. A stop press then cannot pull sys_ok low, so the board never arms and refuses to run. Status reads sys_ok=1, armed=0, which a host can report as 'stop line stuck at run'. In the Verilator model, scenario 3 (D2 short) gives armed=0.
Write 'D2 short: RUN high whatever the wire, while the far side has power' into circuit.py's stop-line case table and check.py part 7 as a planted case whose expected answer is 'run'. Log 'diode fails short' as an assumed failure mode: it is not in onsemi's datasheet.
Accepted residual: a D2 that shorts during a session leaves that board without its hardware stop until the next start test. The FPGA's own stop (CAN, heartbeat time-out 10 ms) and the watchdog still work. The likelihood is low: by design the wrong-plug stress is 1.9 mA against 200 mA continuous (BAS16 p2). No failure rate is quoted, because none was read from a source.

**Cost.** No part beyond H20's 22k. The FPGA share is in H25 (about 57 LUT4 + 44 ALU + 36 FF for all of CHANGE C). One user rule: press and release the stop at each start.

**Check that proves it.** sums.py prints 'D2 short on the other board, 4.5 V: healthy RUN_F 1.22 V < 1.41 V' (PASS). The circuit as drawn gives 'FAIL-AS-EXPECTED ... 1.50 V vs 1.41 V'. Verilator model: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h20-25/tb.v with stop_check.v, run with +scenario=3, prints armed=0 (healthy +scenario=0 prints armed=1). Proposed for the project:
- check.py part 7 gets a planted 'D2 short' case, expected answer RUN high.
- A new part 14 shared-wire case (two boards, one with D2 shorted, wire open) must give STOP on the healthy board. It fails on the drawn circuit and passes with the 22k.

**Sources.** SN74LVC1G14 SCES218AA p5 (6.5 V input limit), p7 (thresholds). onsemi BAS16LT1/D p2 (200 mA, IR). circuit.py 440-461, 1116-1119, 541 (the old Zener went to GND_F). fmea H21 verifier (shared-wire sum Vcc/3).

### H22. Battery-side nets have no defined level when their driver opens. A floating gate input can read 'run', losing the stop, the watchdog or both:
- RUN: R159 or U55's Y, VCC or GND pin open.
- WDT_OK: U43's Q, VCC or GND pin open.
- SYS_OK: U44's Y, VCC or GND pin open.
- Each enable gate's 2B: U21/U42 pin 6 lifted.
- STOP_ISO and FAR_LOST: U45's output pins open, or its VCC2 open.

- **Kind:** both  
- **Priority:** before-first-power

**Proposal.** CHANGE B (circuit), six 0603 1 % resistors. Each value is checked in sums.py against VIL 0.8 V and VIH 2.0 V at VCC 3.0 V (LVC1G08 p5, LVC2G08 p5, LVC1G02 p4), using II 5 uA and Ioff 10 uA from the same datasheets:
- RUN: 33k to GND, at U44 pin 2. Driver open: (5 + 10 uA) x 33.3k = 0.50 V. Driven high through R159: 2.9 V x 33/43 = 2.23 V. The review's 100k FAILS (1.52 V). PG still holds RUN low: it sinks 0.36 mA, now less.
- WDT_OK: 33k to GND, at U44 pin 1. Driver open: 0.50 V. High: 2.9 V.
- SYS_OK: 15k to GND at EACH enable gate's pin 6 (U21, U42), drawn once per channel so check.py part 3 still matches. With a track break leaving one resistor: (10 + 5 + 10 uA FPGA IIL) x 15.15k = 0.38 V.
- STOP_ISO and FAR_LOST: 100k to +3V3 each, at U55 pins 1 and 2. An open U45 output pin then reads 2.50 V, which is stop. The isolator sinks 36 uA when low.
CHANGE C (FPGA): sys_ok gets PULL_MODE=DOWN (H23), and the start test (H25) finds what the resistors cannot: a lifted INPUT pin (U55 1/2, U44 1/2) or U45 VCC2 open. Any of these that gives stuck-run stops the stop press from pulling sys_ok low, so the board does not arm.
Write down as NOT COVERED, and put in OPEN:
- U45 VCC2 open (ISO776x p29 table 7-2: undetermined; the pull-ups are not reliable against a weakly powered dead side).
- U21/U42 pin 6 lifted. It needs a second fault to harm: the FPGA keeping FPGA_EN high on a hang, or not obeying sys_ok.
Later: once drv8353_cfg.v is wired in, hold FPGA_EN high during the watchdog test after sys_ok has fallen, wait more than tWAKE 1 ms, and require the DRV8353's SPI NOT to answer. The SPI is disabled in sleep (DRV8353 p53). That proves each channel's 2B really cuts ENABLE. Which register has a known default to read is not yet read.
BRINGUP stage 1, new rows with no power:
- RUN to GND about 33k.
- WDT_OK to GND 33k.
- SYS_OK to GND 7.5k.
- STOP_ISO and FAR_LOST to +3V3 100k each.
Add U21, U42, U43, U44, U45, U55 to the visual list.

**Cost.** Six 0603 resistors on the battery side, about 24 mm2 on the top side, each beside the pin it serves. No plane holes. Under 1 mA more on +3V3 (SYS_OK 0.44 mA when high, RUN and WDT_OK 0.1 mA each, pull-ups 33 uA each when low): within the rounding of the 3.3 V row in LOADS. U44 now drives 0.84 mA (2 x 15k plus the FPGA pull through R158).

**Check that proves it.** Fails today, passes with the change. sums.py's H22 block (PASS for RUN 33k, WDT_OK 33k, SYS_OK 15k, STOP_ISO and FAR_LOST 100k; 'REJECTED-ALTERNATIVE' for RUN 100k).
Proposed for the project: board/dual/check.py part 14 opens each driver in turn and requires SYS_OK and M<n>_EN low by these resistor sums, using II/Ioff typed with their pages:
- U43 Q, U44 Y, U55 Y outputs;
- R159;
- each of those parts' VCC and GND;
- U45 OUTB and OUTC.
It fails on the drawn circuit (no resistor on these nets: 'undefined') and passes with CHANGE B. Lifted input pins are covered by the Verilator stop-test scenarios (H25).

**Sources.** SN74LVC1G08 SCES217AA p5 (VIH 2 V, VIL 0.8 V at 3-3.6 V), p6 (II 5 uA, Ioff 10 uA, VOH). SN74LVC2G08 SCES198N p5-p6. SN74LVC1G02 SCES213Y p4-p5. SN74LVC1G123 SCES586E p5 (Ioff 10 uA). TLV62569 p4 (PG leakage 0.01 uA typical, no max; PG falls at 90 %; 1 mA sink). Gowin DS1103 table 3-16 p53 (IIL 10 uA, IPU/IPD 400/150/50 uA max), table 3-23 p61 (VIH 2.0 V). ISO776x SLLSER1H p29 table 7-2 and note 2. DRV8353 SLVSDY6A p12 (tWAKE 1 ms), p53 (SPI disabled in sleep). circuit.py 366, 383-391, 1112-1113, 1243, 1254.

### H23. make_cst.py would give sys_ok PULL_MODE=UP. An open R158 or J1-18 contact then reads 'may run' for good, which silently voids FPGA_MUST 'sys_ok' and brings back the restart lurch of audit 0/7. An open U44 output is pulled to 'run' through 1k.

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** 1. fpga/dual/make_cst.py: add INPUT_PULL_DOWN = {"SYS_OK_R"}, kept apart from PULLED_DOWN, whose sys.exit must stay. In cst_text(), inputs on that set get: IO_PORT "sys_ok" IO_TYPE=LVCMOS33 PULL_MODE=DOWN PULL_STRENGTH=WEAK;
- PULL_MODE=DOWN is UG304 3.5.4. PULL_STRENGTH=WEAK is UG304 3.5.11.
- WEAK caps IPD at 50 uA (DS1103 table 3-16), so the drop across R158 is 0.05 V. At STRONG (400 uA) the high level at the pin is only shown to be at least 2.0 V by the loose 16 mA VOH row: exactly VIH.
- NOT VERIFIED: whether nextpnr-himbaechel/apicula honours PULL_STRENGTH. build.py's pack must show it, or it is dropped and the default is accepted with that bound.
- Write the reason in make_cst.py's docstring: an open reads 'stop'.
2. The real closure is CHANGE C (stop_check.v, H25). DS1103 gives IPD only as a maximum, so the pull cannot be proven to win. The start test needs sys_ok to go low and then high with CAN traffic present, then to fall 0.5-2.0 ms after the kicks stop. An R158 or socket contact open with either pull fails this, and the board never arms. Verilator model: scenario 5 (open, pulled up) and scenario 6 (open, pulled down) both give armed=0.
3. Keep CHANGE B's SYS_OK 15k pull-downs. They hold the enable gates low if U44's output opens, whatever the FPGA pin does, including while the module loads. (During loading FPGA_EN is held low by its 1.5k anyway.)

**Cost.** One constraint line and a docstring paragraph. No board part. Its share of CHANGE C is in H25.

**Check that proves it.** fpga/dual/test_cst.py gets two additions:
- a case that fails unless the sys_ok port carries PULL_MODE=DOWN;
- a planted case (text changed to PULL_MODE=UP) that must be caught.
Today it fails, because sys_ok is not yet a port: grep finds no sys_ok in fpga/dual/rtl, and the generator would give UP. It passes once the port and the rule exist. The Verilator scenarios 5 and 6 (/tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h20-25/tb.v) give armed=0 against healthy armed=1.

**Sources.** fpga/dual/make_cst.py 25-33, 66, 92-106. Gowin UG304 3.5.4 p8 (PULL_MODE=DOWN), 3.5.11 p9 (PULL_STRENGTH). DS1103 table 3-16 p53 (IPD max 400/150/50 uA, no min; IIL 10 uA), table 3-23 p61 (LVCMOS33 VIH 2.0 V, VIL 0.8 V). SN74LVC1G08 SCES217AA p6 (VOH 2.4 V at -16 mA, VCC 3 V). circuit.py 1032-1042, 1243, 1282. Audit 2026-12-10 findings 0 and 7.

### H24. The watchdog can fail silently, and nothing checks it after bring-up row 4.5. With R99 open, U43 Q stuck high or U43 GND open, WDT_OK stays high, and a hung FPGA keeps both bridges on its last commands.

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** CHANGE C, the watchdog part of fpga/dual/rtl/stop_check.v (scratch draft: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h20-25/stop_check.v), in dual_top.v. The test runs in state TEST, which is entered only after sys_ok has been high for 1 ms (so RUN is high) with both FPGA_EN low. It sets hold_kick. dual_top.v's toggle becomes `else if (done[turn] && !(hold_kick && !wdt_kick))`, so the kick freezes LOW and no rising edge is added (the '123 triggers on B rising only, table 7-1). A 6-bit counter of PWM ticks (50 us) restarts at each rising edge of the kick.
- sys_ok must fall at 10 to 40 ticks (0.5 to 2.0 ms). The expected pulse is 0.69 to 1.41 ms: p7's 1.0-1.1 ms, widened for -10 %/+10 % tolerance, -15 %/+15 % X7R temperature and -10 % DC bias. Those three are allowances, not a maker's curve.
- If it has not fallen by 40 ticks: LOCK. The board never allows run until reloaded, and status bit 13 is set.
- If it falls earlier: back to waiting, not armed. This fails safe and is a nuisance only.
- Kicks then resume, and sys_ok must return within 4 ticks.
The test reruns at EVERY release of a stop, so it repeats in service, not only at bring-up. It catches:
- R99 open: 0.66 s or never, inferred from the 0.25 uA leakage on p5.
- C119 fitted as 1 uF: about 10 ms.
- U43 Q stuck high.
- U43 GND open, if Q then cannot pull low.
- U44 stuck high, and R158 open (H23).
Sim scenarios: 2 (R99 open) locked=1; 8 (1 uF) locked=1; 9 (Q stuck high) locked=1; 11 (0.2 ms pulse) not armed; healthy armed=1.
Add to FPGA_MUST in circuit.py: 'withhold the kick with sys_ok high and both FPGA_EN low; sys_ok must fall 0.5-2.0 ms after the last rising kick edge, else refuse to run until reload'.
NOT COVERED: the FPGA partially hung while foc_done keeps pulsing (fmea table, 'FPGA, kick source'). That is a different hazard.

**Cost.** FPGA: the whole stop_check.v synthesises (yosys synth_gowin, abc -lut 4) to 57 LUT4, 44 ALU and 36 FF. STATUS.md gives about 1,300 places left. One changed line in dual_top.v. Status bits 13:11 are used (spare today). About 2 ms with the bridges off after each stop release: the bridges are already off then. sim/14_closed_loop's rig must then model sys_ok and a press; that file is not this work's.

**Check that proves it.** Verilator testbench /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h20-25/tb.v (board model: kick toggled as in dual_top.v; '123 retriggered on B rising with pulse TW; SYS_OK = WDT_OK AND RUN). All 13 scenarios gave the expected result: healthy armed=1; R99 open, 1 uF and Q stuck high locked=1. Proposed for the project: fpga/dual/test_stop_check.py runs these scenarios with known answers, plus the sim/14 case 'R99 open must refuse to run' asked for by the verifier. Today it fails: stop_check.v does not exist and dual_top.v has no sys_ok port. With the change it passes.
BRINGUP stage 4: a planted-fault build (HI = 1 tick) must show status 'locked' on real hardware, proving the lock path. The normal build must show locked=0 after a stop press and release.

**Sources.** SN74LVC1G123 SCES586E p5 (Rext/Cext leakage +-0.25 uA; Rext 1 kOhm minimum), p7 (twOUT 1.0-1.1 ms at 10k and 0.1 uF, -40 to 125 C), p12 (glitch-free power-up reset), p13 table 7-1 (B rising triggers). circuit.py 383-391. dual_top.v 108-112. tang25k_top.v 163 (kick gated by go). BRINGUP 4.4-4.5. fmea H24 verifier (time from the last rising edge; test only with sys_ok high). STATUS.md (fit, 78 %).

### H25. Stuck-'run' faults in the stop chain are found by bring-up stage 3 at most once. Nothing tests the stop in service:
- U44 4-5 or 1-2 bridged;
- U55 4-5 bridged;
- U53 4-5 bridged (RUN on +5 V);
- U45 3-4 or 13-14 bridged;
- U45 channel B, U54, U55 or U44 stuck.

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** CHANGE C, the arming part of stop_check.v (one module with H24), in fpga/dual/rtl/dual_top.v.
Inputs: sys_ok (2-flop sync), can_rx, wdt_kick, |fpga_en, and tick = done[0].
Output: allow, ANDed into each channel_core's run_req.
After every reload, and after every sys_ok low, the board accepts run only when all of these hold:
- sys_ok has been LOW for 2000 ticks (100 ms) without a break while kicks run;
- the CAN bus showed traffic in that time (CAN_RX low within 200 ticks = 10 ms);
- sys_ok then stays HIGH for 1 ms;
- the watchdog test (H24) passes.
CAN traffic means the isolator's far side has power, so FAR_LOST is low and the low really came through the stop wire and STOP_ISO, not from a cable being plugged in. Verilator scenario 10 (cable powered late, no press) does not arm.
In use: press and release the stop at each start. If the host drives the stop wire from the cable's 5 V, it can do this itself at each start and whenever both motors are idle. Every later stop re-tests the chain.
Status bits {13 locked, 12 armed, 11 sys_ok} go into each channel's status word (dual_top.v ORs them in before can_regs2). host/motorctl should print them. armed=0 with sys_ok=1 after a press means 'stop chain stuck at run'.
Every fault listed holds sys_ok high through a press. Sim: D2 short, U44 stuck or 4-5 bridged, and the U44 1-2 bridge give armed=0; healthy with two presses armed=1.
Also:
- Add U21, U42, U43, U44, U45, U53, U54, U55 to BRINGUP stage 1's solder-bridge list.
- Add BRINGUP stage 4 rows: after loading, armed=0; press the stop for at least 0.2 s with heartbeats running, release, then armed=1 and locked=0.
- Put both tests in FPGA_MUST.
- Until the RTL lands, add to OPEN: 'a stuck-run fault in the stop or watchdog chain is found only at bring-up'.
Residual, accepted and written down:
- A fault arising mid-session is found at the next stop or start.
- A +3V3 brown-out between about 2.97 V and 3.13 V lasting 100 ms or more with CAN alive could pass as a press.
- U45 13-14 contention is caught only if it settles high.
This departs from the reviewer's 'clear also re-arms'. Here any sys_ok low re-arms, which covers clears that follow a stop, and a clear without a stop needs no new chain test.

**Cost.** FPGA: shared with H24 (57 LUT4, 44 ALU, 36 FF for the whole module). No board part. One operating rule for the owner to accept: a stop press at each start, which is a change of procedure and the owner's decision. sim/14's rig needs a sys_ok model.

**Check that proves it.** Verilator testbench /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h20-25/tb.v with stop_check.v: 13 scenarios, all as expected.
- Arms: 0 (healthy with a press) and 12 (two presses).
- Does not arm: 1 (no press), 3 (D2 short), 4 (U44 stuck high), 5 and 6 (R158 open), 7 (U44 1-2), 10 (FAR_LOST path only), 11 (short pulse).
- Locked: 2, 8, 9.
Proposed for the project: fpga/dual/test_stop_check.py, run by make check, plus a planted variant with the CAN-alive condition removed that must FAIL scenario 10. Today it fails: no sys_ok port and no stop_check.v. BRINGUP stage 4 rows as above.

**Sources.** SN74LVC1G08 p3, SN74LVC1G02 p3, TLV62569 p3 (DDC 4 VIN, 5 PG), ISO776x p5 (3 INB, 4 INC, 13 OUTC, 14 OUTB) and p29 table 7-2. circuit.py 378-391, 400-449, 831, 1112-1113, 1254, 1277-1284. decisions.md 41 a. BRINGUP stage 3 (3.1-3.4), 4.6. fmea H25 verifier. fpga/trial/rtl/safety.v (TIMEOUT 200 = 10 ms).

**verdicts.** [{"hazard": "H20. Stop wire cut off from U54, or left with no pull-down (R103 open, R102 open with an opening contact, U54 pin 2 open): RUN_F floats and D2's leakage pulls it toward run.", "sound": true, "reasoning": "I checked the figures against the pages. SCES218AA p7 (DBV, -40 to 125 C) gives VT+ max 2.74 V at 4.5 V and 3.33 V at 5.5 V, VT- min 1.41 V and 1.87 V, and II +-5 uA. p5 gives the 6.5 V input limit. onsemi BAS16 p2 gives IR 30 at 25 V and 150 C. The table header says mAdc, but p3 Figure 3 plots IR in uA, which supports reading it as uA (cite p3 as well). I reran sums.py's arithmetic and got 3.04 V, 3.72 V, 0.78 V, 4.73 V, 1.08 V and 1.8 mW. The two bring-up values are right: 10k || 32k = 7.62k, and 22k || 20k = 10.48k. Treating the 22k as parallel with the bleed in the 24 V, 5 V-absent case leaves out D2's drop, which makes the estimate safe-side.\nThe change closes the R103-open and R102-open cases. Its own faults are safe or need a second fault: a short gives a permanent stop, and an open only matters together with R103 open.\nThe proposal cannot simply move R102 to RUN_F instead. That would leave A's D2-short pulling the shared wire to about 3.8 V, so H21 would get worse.\nOne real cost is not stated. The run-level margin drops from 'more than 1.1 V to spare' (circuit.py 462) to 0.30 V at 4.5 V. The wire now has to be within about 0.3 V of a 4.5 V rail (about 4.2 V minimum) and within about 0.45 V at 5.5 V. A stop driver that drops a diode or a PNP's VCE(sat), which worked before, may now read STOP. Each board also loads the wire with 7.6k instead of 10k, so with N boards the driver has to source N x 0.72 mA.\nU54 pin 2 lifted stays undefined. Putting it in OPEN, with the start test as the only cover, is correct.", "better": "Keep the 22k. Add a 'stop-wire driver' line to the host and cable interface in circuit.py block 7 and in BRINGUP: high must be within 0.3 V of the cable's 5 V at 4.5 V (4.2 V minimum), and each board loads it with 7.6 kohm. Have check.py part 9 compute this minimum from the drawn values, so the cut margin is visible rather than implied. Cite BAS16 p3 Fig. 3 next to p2 for the uA reading."}, {"hazard": "H21. D2 short makes that board read 'run' whatever the wire does; on a shared cable it lifts an open wire to 1.50 V, above VT- min 1.41 V, so a healthy board may not stop.", "sound": true, "reasoning": "The rejected alternatives are rejected for the right reasons. Two BAS16 in series give 5.5 + 2 x 0.855 = 7.2 V, over the 6.5 V limit (SCES218AA p5; BAS16 p2 VF). A clamp to GND_F brings back the old Zener fault.\nI reran the shared-wire sum. With the 22k, healthy board B sits at 1.22 V against 1.41 V at 4.5 V, and 1.43 V against 1.87 V at 5.5 V. Without it, 1.50 V, which fails. The assumption that both boards' +5V_F are at the same voltage is fair, because they share one cable rail. The margin at 4.5 V is 0.19 V, and more boards on the cable make it larger.\nDetecting the shorted board itself rests entirely on the start test. That is valid only once the stop_check.v gap reported under H25 is fixed. As drafted, a 100 ms channel-2 loop stall can count as a press, so a board with D2 shorted could arm.\nLogging 'diode fails short' as an assumed failure mode, with no failure rate quoted, follows the project's rules. The residual (a mid-session short leaves that board without its hardware stop until the next start test, with the CAN heartbeat and the watchdog still working) is stated honestly.", "better": "As proposed, but make the closure depend on the corrected stop_check.v (H25). For an automatic test with no user press, see the injection option under H25. If adopted, its MOSFET needs a series resistor of about 1k at RUN_F. Without it, a D2 short plus the default-on MOSFET would short the cable's 5 V to GND_F."}, {"hazard": "H22. Battery-side nets (RUN, WDT_OK, SYS_OK, U21/U42 2B, STOP_ISO, FAR_LOST) have no defined level when their driver opens.", "sound": false, "reasoning": "The parts are ri

## Hazards H26, H27, H28, H29, H30

### H26. If the BAS16LT1G clamp (anode on RUN_F, cathode on +5V_F) fails short, RUN_F is held at +5V_F and the stop wire is ignored without any sign. The same silent 'stuck at run' happens if the G14 output sticks low, isolator channel B sticks low, or the NOR output sticks high. Nothing in the FPGA reads sys_ok yet (grep finds no sys_ok in fpga/dual/rtl or fpga/trial/rtl).

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** FPGA proof of the stop chain at every power-up. No parts change. I also propose keeping the BAS16 and not moving the clamp to GND_F.

1. fpga/dual/rtl/dual_top.v:
- Add `input wire sys_ok` and pass it through tang25k_top.v. Its pin is J1 18, ball G8 (circuit.py 985, 1035).
- Synchronise it with two flip-flops.
- Add a small state machine that counts finished channel-1 sums (done[0], one per PWM period, 20 kHz) instead of clock cycles. These sums are the same events that toggle wdt_kick, so counting them also proves the watchdog kept being fed:
  - P0: wait until sys_ok has been high for 200 periods in a row (10 ms). At this point the watchdog is surely up: its pulse is about 1 ms (circuit.py 385-386, 1251).
  - P1: wait for sys_ok to be low for at least 400 periods in a row (20 ms) while done[0] keeps arriving. A shorter low returns to P1. A gap of 40 periods with no done[0] returns to P0, so a stalled loop that drops WDT_OK can never count as a stop.
  - P2: on sys_ok high, set `stop_proven`. Only reset clears it.
- Feed each channel `run_req && stop_proven && sys_ok_s && armed`. `armed` is set on a rising edge of run_req while stop_proven and sys_ok_s are high, and cleared whenever sys_ok_s is low. This also does the existing FPGA_MUST 'sys_ok' item (ask for a new run command after a stop) in the same place.
- Report stop_proven in one of the 5 spare status bits (channel_core.v 324: status = {5'd0, ...}). The host can then tell the operator 'press and release stop'.
- Logic: about 15 flip-flops and 25 LUTs. The design uses 18,028 of 23,040 LUT4 (fpga/dual/README.md 125).

2. make_cst.py: sys_ok gets PULL_MODE=DOWN, not the generator's default UP. This is the same fix as H23. Even with UP, an open pin is still caught: it never shows the low, so the board refuses to run.

3. circuit.py:
- FPGA_MUST gets "stop_proof": (20.0, "no channel leaves OFF until sys_ok has been seen high 10 ms, low at least 20 ms with the watchdog fed, then high, since reset (FMEA H26)").
- REQUIRED_OFF_BOARD gets "stop wire proof": (0.02, "the stop wire can be opened (an NC e-stop, or a host-switched contact in series with it, fed from the cable's own 5 V), and is opened for at least 20 ms once after every power-up before any motor runs").
- OPEN gets a line: a single failed part in the stop chain (BAS16 short, G14 output low, ISO channel B low, NOR output high) can arise during a session and stays hidden until the next power-up proof. How the BAS16 fails is not in its datasheet: unverified.

4. Keep the BAS16. A 24 V wrong plug puts 1.9 mA through it, against IF 200 mA and 1.0 A for 1 s (BAS p1), so a short from overstress is unlikely. A clamp to GND_F would bring back the Zener's fault, and there is no part with sub-mA figures from a datasheet that has been read.

What the proof detects at power-up:
- the BAS16 short; G14 stuck low; ISO channel B stuck low; NOR stuck high; RUN shorted high;
- the series 10k open, and the pull-down open if the stop is an NC switch that opens the wire (see H27);
- an open sys_ok path.

Residual: a fault that appears during a session is found at the next power-up. The CAN stop and the watchdog still work meanwhile. Re-proving in service is H25's work, and can reuse the same stop_proven bit (the host clears it with a command).

**Cost.** No parts and no board area. About 15 flip-flops and 25 LUTs, plus one input pin already drawn (J1 18). Run-time cost: the operator, or the host through a switched stop contact, has to open the stop wire for 20 ms once after each power-up. A robot whose stop wire is tied permanently high will never run, and that is intended. It also depends on the sys_ok port being added to tang25k_top.v and the .cst (H23).

**Check that proves it.** Today: sim/14_closed_loop/rig.py, run requested with sys_ok held high from reset, reaches RUN, so a new case 'no proof, no run' fails. With the change, four cases pass:
1. sys_ok high from reset: the channel stays OFF for 100 ms.
2. 15 ms low, then high: still OFF.
3. 25 ms low, then high, then a fresh run edge: RUN within 1 ms.
4. sys_ok low after proof: OFF, and RUN needs a new edge.
The rig needs to drive sys_ok, which it does not yet.
check.py part 13 fails today because the FPGA_MUST and REQUIRED_OFF_BOARD keys "stop_proof" and "stop wire proof" are missing. Add a grep in check.py that dual_top.v has the sys_ok port and gates run_req with stop_proven. Bring-up: a stage-4 row: after power-up with the stop wire high, a run command is refused and the stop_proven bit is 0; after one 20 ms open it is accepted.

**Sources.** fmea-2026-12-10.md 1310-1364 (H26 and its corrected fix), 2329, 2332. circuit.py 413-453 (stop line), 1109-1119 (G14, BAS16), 1033-1035 and 985 (sys_ok on J1 18, ball G8), 1277-1284 (FPGA_MUST), 385-386 and 1251 (watchdog about 1 ms). onsemi BAS16LT1/D rev 16 p1 (IF 200 mA; 1.0 A for 1 s) and p2 (IR, VF). SN74LVC1G14 SCES218AA p7 (VT+ 2.74 V max at 4.5 V, 3.33 V at 5.5 V). fpga/dual/rtl/dual_top.v 99-112 (done and wdt_kick), channel_core.v 305 and 324 (run_req gating, 5 spare status bits). can_regs2.v 100 (run_req is a level from register 0). make_cst.py 29 and 105 (inputs PULL_MODE=UP). fpga/dual/README.md 125 (78 % LUT).

### H27. RUN_F has no resistor of its own to GND_F. If the 10k pull-down (RUN_F_IN to GND_F) opens, an open stop wire can read 'run'. If the 10k series resistor (RUN_F_IN to RUN_F) opens, the wire is cut off. In both cases RUN_F is held only by the BAS16's leakage toward +5V_F and the G14's input current of up to 5 uA.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** Add one resistor in board/dual/circuit.py block 7: 24 kohm 1 % 0603, from RUN_F to GND_F, placed at the SN74LVC1G14's pin 2:
R("can", "24k 1%", "RUN_F", "GND_F", note="stop line second pull-down at the inverter: either 10k open still reads stop (FMEA H27)").
Add it after the existing parts so that no reference changes.

Why 24k, and not the verifier's 22k or the reviewer's 47k. Each value below meets the 1.5x and 10 % margins check.py part 7 already uses. Figures: G14 p7 (VT+ max 2.74 V at 4.5 V and 3.33 V at 5.5 V; VT- min 1.41 V at 4.5 V; II 5 uA), BAS p2 (30 uA at 25 V and 150 C). Resistors are taken 1 % the wrong way.
- Either 10k open, wire open: (5 + 30 uA) x 24.24k = 0.85 V. The check asks for less than 1.41 / 1.5 = 0.94 V. (27k gives 0.95 V and fails; 47k gives 1.66 V and fails even against VT- itself.)
- Both resistors whole, wire open: 0.38 V (0.70 V today).
- Run, wire at the board's own rail:
  - 4.5 V: RUN_F 3.12 V against 1.1 x 2.74 = 3.01 V;
  - 5.5 V: RUN_F 3.82 V against 1.1 x 3.33 = 3.66 V.
  (22k gives only 3.04 and 3.72 V.)
- The wire must now be at least 0.88 x the board's +5V_F to read run at all, or 0.96 x for the 10 % rule. A wire fed from the cable's own 5 V source always sits at or above the far-side rail, because the rail has the cable's 5 V and ground drops in it. The sentence 'the stop wire's driver must use the cable's 5 V' (circuit.py 463) becomes a hard requirement. Write it in REQUIRED_OFF_BOARD together with H26's entry.

The wrong-plug sums all move toward 'stop':
- 24 V with the cable's 5 V present: the diode carries 1.52 mA (was 1.9) against the bleed resistor's 2.02 mA.
- 24 V with the 5 V absent: the rail is lower.
- 5 V wire broken: the rail is lower.
- The 24k dissipates 1.7 mW at most (RUN_F at 6.36 V).

Failures of the new part:
- open: the board is as today, so a second fault is needed;
- short: RUN_F at 0, which is stop (safe).

Together with H26's proof: an NC stop opens the wire during the proof, which also exercises the pull-downs. Any single open resistor in the stop input now reads stop.

**Cost.** One 0603 resistor and about 1 mm2 next to the G14 on the far side. No change to the cable current: 0.2 mA while running at 5.5 V, much less than the 2 mA bleed resistor. 1.5 to 2 V less margin on a high wire: the stop wire must be driven from the cable's own 5 V and not from a separate 5 V or 3.3 V. One more line in BOM.md and one more part in the schematic. check.py part 7 and sim/18_can sums must be redone.

**Check that proves it.** Add to check.py part 7 (fails today: there is no resistor from RUN_F to GND_F, so the lift is unbounded or NaN):
- 'pull-down open, wire open' and 'series open': lift = (G14_II + BAS_LEAK) x R(RUN_F, GND_F) x 1.01 < G14_VT_DOWN_LEAST[4.5] / 1.5.
- Change the HIGH line to use the divider: 4.5 and 5.5 V x R/(R + 10k) with 1 % the wrong way, minus II x (10k || R), above 1.1 x VT+.
- Planted case: delete the new resistor from a copy of the parts and confirm the new line fails.
- In sim/18_can, add two cases with a known answer of 'stop': R_PD = 1e12 with the wire open, and R_SER = 1e12 with the wire high. Each with the diode modelled at 30 uA leakage.

**Sources.** fmea-2026-12-10.md 1366-1411 (H27 and its corrected fix), 2327-2328. circuit.py 455-485 (stop wire sums), 524-525 (the two 10k), 1109-1110 (G14 on RUN_F), 1118-1119 (BAS16), 1219 (2.7k bleed). check.py 410-450 (part 7 figures and the 1.5x and 10 % rules). SN74LVC1G14 SCES218AA p7 (VT+, VT-, II). onsemi BAS16LT1/D rev 16 p2 (IR 30 uA at 25 V and 150 C; VF 0.855 V at 10 mA). Sums: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h26-30/sums.py.

### H28. On both GH connectors CANL (pin 4) sits next to the stop wire (pin 5). If the two are shorted, the CAN nodes' recessive bias holds an opened stop wire at 2.00 V (2 nodes) to 2.73 V (10 nodes). That is above VT- max, so a board already reading 'run' can keep reading run when the e-stop opens the wire, and the bus comes back at that same moment.

- **Kind:** circuit  
- **Priority:** before-first-power

**Proposal.** Change the pin order of both GH connectors in board/dual/circuit.py line 523 (by_number) to:
{"1": "RUN_F_IN", "2": "GND_F", "3": "CANH", "4": "CANL", "5": "+5V_F", "MP": "GND_F"}.
The stop wire's only neighbours are then pin 2 and the mounting tab, both GND_F, so any bridge from it reads stop.

The new neighbour pairs and what a short does:
- 2-3 (GND_F to CANH): bus dead, which the 10 ms heartbeat time-out already covers.
- 3-4 (CANH to CANL): bus dead.
- 4-5 (CANL to +5V_F): bus dead. Each transmitting node sinks at most 115 mA into its CANL driver (CAN p7, IOS(SS_DOM) CANL), within H29's source limit. The chip's thermal shutdown is CAN p6.
- It also removes the adjacent +5V_F / GND_F pair (old pins 1-2), one of H29's causes.

Why not lower the pull-down: 2.2 kohm with 10 nodes still gives 2.06 V. The 24k of H27 does not help either: the pull-down becomes 7.7k, which gives 1.82 V with 2 nodes, still above 1.41 V.

Why not a 6-pin GH: re-ordering gives the same protection with no new part.

Say it in the circuit.py note at 513 (replacing 'the old board's order'), and as a design decision in decisions.md: the reason is this short; the old board is a reference only.

Not covered, to be written in NOT COVERED:
- Wires shorted inside a crushed cable that are not neighbours.
- An end-reversed cable (pin 1 to pin 5). In both the old and the new order it joins one board's stop input to the next board's +5V_F. That board then reads 'run' whenever its neighbour has power, so pressing the stop does not stop it. Cables must be pin-to-pin. A continuity check of every cable belongs in BRINGUP stage 1, next to row 1.13.

**Cost.** No parts. Every cable is wired in the new order; with straight pin-to-pin GH cables that is just a different pin at the host's end. Old-board cables are not compatible: the old board is a reference only. Layout: the five pad nets of the two GH connectors swap ends. CANH and CANL stay side by side, so the pair is unchanged. The CAN block's short tracks must be routed again.

**Check that proves it.** Add to check.py part 7: for each GH connector, the neighbours of the RUN_F_IN pin (pins n-1, n+1 and MP) must all be GND_F. This fails today (pin 4 is CANL) and passes after the change. Planted case: swap pins 4 and 5 back and confirm the check fails.
In sim/18_can, add 'CANL shorted to the stop wire, wire open' for 2, 3 and 10 nodes at RIN 20k and VO(REC) 3 V, with the known answer 'stop' (RUN_F_IN below VT- min 1.41 V / 1.5):
- with today's order it is 2.00 to 2.73 V, which fails;
- after the re-order the short is to GND_F, 0 V, which passes.
README: the dominant-bit pull-down usually latches 'stop', but that is not guaranteed: VO(DOM) for CANL can be up to 2.25 V (CAN p6) against VT- min 1.41 V (G14 p7).

**Sources.** fmea-2026-12-10.md 1413-1434 (H28, the verifier's refutation attempts and corrected fix), 2316-2319. circuit.py 511-525 (connector pin order, 'no reference, design decision'). TCAN1044A SLLSFJ3D p6 (VO(REC) 2-3 V, VO(DOM) CANL 0.5-2.25 V, TSD), p7 (RIN 20-45 kohm; IOS(SS_DOM) CANL 115 mA max). SN74LVC1G14 SCES218AA p7 (VT- 1.41-1.79 V at 4.5 V; VT+ 2.16-2.74 V). JST eGH p1 (5-pin single row, 1 A, 50 V). Sums: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h26-30/sums.py ('H28 today' lines).

### H29. Nothing limits the cable's 5 V. One shorted far-side part on any board (an MLCC, the SMBJ5.0A, the isolator's side 1) or a GH 5V/GND bridge shorts every node's 5 V. The host's 5 V current then flows through every upstream board's GH contacts and the AWG 26-30 wire, which are rated 1.0 A (GH p1), and through the shorted part itself.

- **Kind:** bring-up-or-service-test  
- **Priority:** before-first-motor

**Proposal.** Close it at the cable's source, the only place that also covers shorts in the connector and the cable. Add one entry to REQUIRED_OFF_BOARD in board/dual/circuit.py:
"cable 5V limit": (1.0, "the CAN cable's 5 V comes from a source that limits its current to 1.0 A or less and switches off within about 10 ms of an overload: the GH contact and wire rating (JST eGH p1). Each board draws 19.3 mA at most (BRINGUP 3.5) and up to 80 mA more while its driver is dominant (TCAN1044A p5). The board passes the 5 V pin to pin with no limit of its own.")
Repeat it in decisions.md 36 g and in features.md row 7.

An example for the builder, from a datasheet that has been read (the host is off the board, so this is guidance, not a drawn part): TI TPS2553-1, the latch-off version, with RILIM = 49.9 kohm.
- IOS is 475 to 565 mA over -40 to 125 C (SLVS841G p7). That is under the 1.0 A rating.
- It is above the 176 mA that 5 boards draw with one sending: 5 x 19.3 + 80 mA.
- When all 5 boards acknowledge at once (one bit, 496 mA), the 4.7 uF on each board carries it: 80 nC droops 17 mV. The latch-off needs an overload lasting the 3 to 11 ms deglitch (p7, p14-15).
- On a real short it holds 565 mA for at most 11 ms, then stays off until EN is toggled (p18). The energy into the shorted part is at most 5.5 V x 0.565 A x 11 ms = 34 mJ, so neither a cracked 0805 nor a contact can heat.
- Input 2.5 to 6.5 V (p5).
- This covers up to 5 boards per limiter. More boards need a second limited feed, not a larger limit.

H28's re-order removes the adjacent 5V/GND pin pair, one of the causes.

Optional, for availability only (the owner decides): feed each board's local far-side loads through its own TPS2553-1 (85 mohm, p1). A board with a shorted part then drops out alone and the others keep CAN and their stop line. Its drop at 100 mA is 8.5 mV, against the TCAN's 4.5 V minimum (CAN p4). It does not replace the source limit, which is the safety measure.

Why no board part is proposed for safety: the far side is isolated and gets its power only from the cable. A local fuse cannot protect the connector or the cable.

**Cost.** Nothing on the board. Off the board: one SOT-23-6 limiter, one resistor and one capacitor at the host's 5 V for the cable (or a fuse of 1 A or less, which is slower and lets more heat into the shorted part). A short anywhere on the far side still stops every node through FAR_LOST, as today, which is the safe direction. The host has to toggle EN to recover.

**Check that proves it.** check.py part 13 fails today because REQUIRED_OFF_BOARD has no "cable 5V limit" key. It passes when the key and its figure (1.0 A or less) are present, and it prints the entry as OPEN as the others are.
Bring-up: BRINGUP stage 3 already powers the cable side from a 40 mA-limited bench supply. Add a stage 3 or 5 row: with the robot's real cable source, short +5V_F to GND_F at the last board's connector through a 1 ohm resistor. Pass if the source current stays at or below 1.0 A, the source turns off within 15 ms, and every board reports FAR_LOST (RUN low) at the same time.
Service: repeat the row whenever the cable's source is changed.

**Sources.** fmea-2026-12-10.md 1436-1479 (H29 and its corrected fix), 2292, 2308, 2310, 2316. circuit.py 496-510, 521-523, 1124, 1219 (parts across +5V_F/GND_F; pin-to-pin pass-through), 1271-1276 (REQUIRED_OFF_BOARD). layout.py 152, 599 (+5V_F plane). BRINGUP.md 129, 243 (19.3 mA). JST eGH p1 (1.0 A for AWG 26; 50 V). TCAN1044A SLLSFJ3D p4 (VCC 4.5-5.5 V), p5 (ICC dominant 80 mA max at RL 50 ohm). TPS2552/3 SLVS841G (rev Oct 2026): p1 (85 mohm DBV; -1 is latch-off), p5 (VIN 2.5-6.5 V), p7 (IOS 475-565 mA at RILIM 49.9k, -40 to 125 C; FAULT deglitch 3-11 ms), p14-15 and p18 (latch-off behaviour). Sums: /tmp/claude-1000/s/375823816851/scratchpad/fmeafix/h26-30/sums.py.

### H30. If CANH or CANL touches battery+ (36-60 V), the ESD2CAN24 (VRWM 24 V, VBRF 25.5-35.5 V, holding voltage after snapback 30 V) conducts with no current limit wherever GND_F is joined to battery negative, for example through a host powered from the battery. 60 V is also over the TCAN1044A's +-58 V bus rating and the GH connector's own 50 V rating.

- **Kind:** accept-and-document  
- **Priority:** before-full-power

**Proposal.** Accept it on the board, and write it down as a wiring requirement. A board-side fix is out of proportion: the JST GH connector is itself rated 50 V AC/DC (GH p1). Battery voltage on any GH pin is outside the connector's own rating, whatever sits behind it. A real fix would mean a different connector, plus a transceiver and an ESD array both rated above 60 V. None has been read from a datasheet, so none is named here. A series PTC in each bus wire would also have to be simulated against CAN FD timing in sim/18_can.

In board/dual/circuit.py:
- REQUIRED_OFF_BOARD gets "CAN harness apart from battery": (50.0, "no conductor at battery voltage runs in contact with the CAN cable, unless one of them is sleeved, so that a chafe takes two insulation failures; no plug of the GH 5-pin kind carries more than 5 V anywhere in the robot. The cable is a 50 V-rated harness (JST eGH p1); its bus diodes break down from 25.5 V and hold at 30 V (ESD2CAN24 p6); the transceiver is rated +-58 V (TCAN1044A p4); the battery is 36-60 V").
- OPEN gets: "the CAN bus pins are not protected against the battery: a CAN wire on 36-60 V conducts through the ESD2CAN24 into GND_F with nothing on the board to limit it, and 60 V is over the TCAN1044A's 58 V".
- Repeat it in decisions.md 36 z and 36 aa.
- Drop 'AWG 26' and 'fails short' from the FMEA effect: neither has a source.

Why the residual risk is small:
- Motion: when the bus dies, both channels ramp down within 10 ms (TIMEOUT 200 periods at 20 kHz, channel_core.v 32), and the stop wire is a separate conductor.
- Heat: with the harness rule kept, it takes two insulation failures at the same spot, or a GH-5 plug at battery voltage, which the rule forbids.
- Grounding: if GND_F is not joined to battery negative (an isolated 5 V source for the cable and an isolated CAN interface at the host), a single touch drives no current, because the ISO7763 barrier holds the far side off. This is a further option for the builder, not required.

If the owner decides the harness can meet battery conductors, this row reopens as a circuit change.

**Cost.** Nothing on the board. One harness rule for the builder: sleeve or route the CAN cable apart from battery conductors, and no GH-5 plugs above 5 V.

**Check that proves it.** check.py part 13 fails today: REQUIRED_OFF_BOARD has no "CAN harness apart from battery" key, and OPEN has no line about the bus pins against the battery. It passes once both are present and printed as OPEN.
A small check.py assertion keeps the numbers honest: battery max (60 V, features.md) is above ESD2CAN24 VBRF min (25.5 V), the TCAN1044A VBUS max (58 V) and the GH rating (50 V). If it ever stops being true, the requirement should be revisited. It holds today, so the requirement is needed.
Bring-up/service: a visual harness inspection row in BRINGUP (CAN cable sleeved or apart from battery leads, no GH-5 at battery voltage) before the first run on the full battery.

**Sources.** fmea-2026-12-10.md 1481-1523 (H30 and the verifier's notes), 2312-2315. circuit.py 519-532 (ESD2CAN24 on CANH/CANL/GND_F, nothing in series), 1271-1276 (REQUIRED_OFF_BOARD), 1307-1324 (OPEN). ESD2CAN24-Q1 SLVSFW5D p6 (VRWM +-24 V; VBRF/VBRR 25.5-35.5 V at 10 mA; VHold 30 V after snapback; VCLAMP 35-37 V). TCAN1044A SLLSFJ3D p4 (VBUS -58 to 58 V). JST eGH p1 (50 V AC/DC, 1.0 A). channel_core.v 32 (TIMEOUT = 200). features.md (36-60 V battery).

**verdicts.** [{"hazard": "H26", "sound": false, "reasoning": "The idea is right: a power-up proof of the stop chain, kept with the BAS16. That is the standard 'manual reset after power-up' practice. The figures check out: BAS16LT1/D p1 gives 200 mA (listed as Peak Forward Current, not continuous) and 1.0 A for 1 s; G14 SCES218AA p7 gives VT+ 2.74/3.33 V and VT- 1.41 V. make_cst.py 105 gives every input PULL_MODE=UP. fpga/dual/README.md gives 18,028 of 23,040 LUT4. channel_core.v 324 has 5 spare status bits. dual_top.v 111-112 toggles wdt_kick on done[turn]. foc_core2 asserts done even while hold is set, so counting done[0] works while the channel is OFF.\n\nDEFECT, as written: a FAR_LOST event counts as proof. The FPGA sees only sys_ok, which is WDT_OK AND NOR(STOP_ISO, FAR_LOST). Take a board whose BAS16 is already shorted (or whose G14 or ISO channel B is stuck) when it powers up. P0 completes with the wire high. Then the cable's 5 V dips for 20 ms or more: a host reboot, the cable being re-seated, or H29's own TPS2553-1 latching off and EN being toggled. sys_ok then goes low with done[0] still arriving and comes back high, and stop_proven is set. The stop-wire path (RUN_F, G14, ISO channel B) was never exercised, and the board runs with a dead e-stop. That is exactly the case the proof exists to catch.\n\nOther points:\n(a) run_req is per channel (each can_regs2 in the generate loop, dual_top.v 57/88), so `armed` must be per channel too.\n(b) Once H27's 24k is fitted, an open 10k pull-down no longer shows in the proof: the wire still reads stop through 10k + 24k. The 'detects pull-down open' line becomes false, and that fault becomes latent.\n(c) The proof does not cover the SYS_OK to DRV8353 ENABLE gating downstream of the FPGA's tap, or a stuck-high gate there. Say so in OPEN.\n(d) It adds no new single-failure hazard. A stuck sys_ok pin, high or low, gives 'never proven', which is safe.\n(e) P0's 'high for 10 ms first' rule refuses the common practice of powering up with the e-stop already pressed: the operator must press it a second time. That is acceptable, but say it in the operating notes.", "better": "Keep everything, but count the low as proof only if the far side was powered during it. While sys_ok is low in P1, require valid CAN frames for this channel (heartbeats) with no gap longer than 10 ms. An unpowered far side leaves CAN_RX recessive, so a FAR_LOST low can never qualify. This needs no new pin; the host must keep sending heartbeats while stopped, which REQUIRED_OFF_BOARD should state. The alternative is decision 41 a: bring STOP_ISO or FAR_LOST to their own FPGA pins. Make `armed` per channel. Add a sim/14 case: 'cable 5 V cycled for 25 ms after P0, wire high', known answer 'not proven'. If H27 is fitted, add a bring-up row that measures RUN_F with the wire high. It should read about 0.70 x the wire; reading the wire's full voltage means the 24k is open. This keeps the now-latent resistors under a proof test."}, {"hazard": "H27", "sound": true, "reasoning": "It closes the single-open-resistor case. I recomputed the sums. With 24k and 1 % taken the wrong way, a lift of 35 uA x 24.24k = 0.848 V is under 1.41/1.5 = 0.94 V. The run level is 3.12 V at 4.5 V against 3.01 V, and 3.82 V at 5.5 V against 3.66 V. In a 24 V wrong plug the diode carries 1.51 mA against the bleed resistor's 2.02 mA. 27k gives a 0.954 V lift and fails. The page figures are right: G14 p7 VT+, VT- and II of +-5 uA; BAS16 p2 IR 30 uA at 25 V and 150 C. A shorted 24k reads stop. An open one leaves the board as it is today.\n\nCaveats:\n(1) The run margin drops sharply. Today the wire must reach about 0.61 x the rail; now it needs 0.87-0.88 x to switch at all and 0.96-0.97 x for the 10 % rule (22k needs 0.98-0.99 x). The binding term is BAS16's 30 uA, which is a 150 C figure. 'Driven from the cable's own 5 V' must therefore also bound the driver's drop. The wire carries about 0.65 mA per board (10k plus 34k), so 6.5 mA with 10 boards. A logic-gate output 

## Hazards H31, H32, H33, H34, H35, H36

### H31. A phase or bus voltage on encoder pin 1 (M<n>_+5V_ENC) reaches the board's shared +5V. The TPS2553 does not need to fail first: its switch stays ON for 3 to 7 ms of reverse voltage (SLVS841G p15 8.3.2; p6/7 table). Through 0.27 + 0.085 ohm into the rail's 59 uF, +5V passes the TLV62569's 6 V absolute maximum (SLVSDG1C 6.1) in about 0.4 us. The hand sum: tau = 0.355 ohm x 59 uF = 20.9 us, and t = -tau x ln(1 - 1/55.3) = 0.38 us from 60.3 V. That rail feeds the module, the 3.3 V regulator and the other channel's port.

- **Kind:** circuit  
- **Priority:** before-first-motor

**Proposal.** Add one reverse-blocking Schottky diode per port: onsemi MBR1H100SFT3G (SOD-123FL; 100 V VRRM; 1 A; datasheet MBR1H100SF/D rev. 3, already at docs/datasheets/onsemi_mbr1h100sf.pdf). It goes in series between the switch and the connector. Nets: the existing 0.27 ohm (CRL1206) moves to run from M<n>_ENC_SW to a new net M<n>_ENC_R. The diode's anode is on M<n>_ENC_R and its cathode on M<n>_+5V_ENC (connector pin 1). TPD4E1U06 D1+ stays on pin 1, on the connector side. Add it in a new end-of-file fixes function, so existing references do not move. Datasheet log entry: pin 1 = cathode (cathode band, p1).
Why it closes the hazard:
- With pin 1 at the bus, the diode is reverse-biased. Steady case: 60.3 - 4.85 = 55.5 V. At the SMBJ58A's breakdown: 71.2 - 4.85 = 66.4 V at most (Vishay SMBJ table, VBR max 71.2 V). Both are under 100 V (p2), and they meet the project's 1.2x rule (79.6 V needed).
- Leakage into ENC_SW is at most 0.5 mA (125 C, rated voltage, p2), and about 10 uA at 25 C and 60 V (Fig. 4, p3). That current flows on to +5V, where the module's and the 3.3 V regulator's load absorbs it, so the rail cannot rise.
- Shorts to ground still work. The 2 us switch-response pulse (14 A at most) is far below IFSM 50 A (p2). Held in the 0.61 A limit, the diode dissipates about 0.3 W (Fig. 6, p3). At RthJA 330 C/W with about 20 mm2 of pad copper (p2 note 3), that is +99 C, so 149 C junction at 50 C ambient, under the 175 C limit (p2).
Layout rule: at least 20 mm2 of copper on each diode pad.
Also correct the comments: circuit.py block 8 says a short on one cable cannot reach the 5 V rail, which is true for ground shorts only. Add a NOT COVERED line: the TPD4E1U06, the encoder and the cable are still lost, and if the TPD fails short, the phase drives the cable's own wires to ground.
The 1.2x rule is NOT met at the TVS's 93.6 V clamping voltage (88.8 V reverse; 106.5 V would be needed). That voltage exists only during a surge into D4. If the owner wants the rule met there too, a 150 V Schottky must be found and its datasheet read. None has been read.

**Cost.** - Parts: 2 SOD-123FL diodes (one per port), about 2 x 3.7 mm each plus 20 mm2 of copper per pad. 2 nets. No FPGA pins.
- Encoder supply voltage: the diode drops up to 0.56 V at 0.1 A and about 0.70 V at 0.6 A (Fig. 2, max, 25 C, p3). At 100 mA the encoder gets 5.004 - 0.1 x 0.413 - 0.56 = 4.40 V, and 4.25 V at the rail's 4.85 V low limit (BRINGUP row 2.3).
- So decision 42 s (4.75 V asked) becomes unreachable. The owner must write down the lowest supply the chosen encoder accepts. An encoder that needs 4.75 V is no longer supported, unless the 5 V set point is raised; that is limited by the TLV62569's and the module's 5.5 V.
- Changes to the existing text: check.py part 12/13 and the LOADS 5 V voltage sum.

**Check that proves it.** - New sim/19_encoder_ports case 'pin1_bus': connector pin 1 driven to 60.3 V (and 71.2 V) through 0.1 ohm. TPS2553 modelled as 135 mohm ON for 7 ms (p6/7 max). TPD absent. +5V loaded by 59 uF and its rail load.
- Pass lines: +5V max below 6.0 V (SLVSDG1C 6.1); diode reverse voltage at or below 100 V / 1.2; ENC_SW below 7 V (SLVS841G p5).
- Hand sum beside it: today +5V crosses 6 V at 0.38 us. With the diode, +5V moves by 0.5 mA x the rail's load resistance, so it stays near 5 V.
- It must FAIL on today's circuit, as the project rule requires.
- check.py part 12: assert a part with VRRM at least 1.2 x (71.2 - 4.85) V sits between M<n>_ENC_SW and connector pin 1, anode toward ENC_SW.

**Sources.** - Hazard: board/reviews/fmea-2026-12-10.md H31 (and the verifier's corrected fix).
- Circuit: board/dual/circuit.py block 8 (~lines 606-661) and encoder_port_fixes (~1212-1220).
- Datasheets: docs/datasheets/onsemi_mbr1h100sf.pdf (p1 ordering and cathode band; p2 VRRM, IO, IFSM, VF, IR, RthJA notes 2/3; p3 Fig. 2, 4, 6); vishay_smbj.pdf (SMBJ58A row: VBR 64.4/71.2 V, VC 93.6 V at 6.4 A); tps2553.pdf SLVS841G p5, p6/7, p15; tlv62569.pdf SLVSDG1C 6.1.
- Earlier records: decisions.md 40 e/f, 42 s; BRINGUP.md row 2.3.

### H32. A phase or bus voltage on an encoder signal pin (3 to 8) exceeds the AM26LV32E's +-14 V input rating (SLLS849E p4, 6.1).
- The + wire's 2.2k bias resistor (since 42 q) carries (60.3 - 3.3)/2.2k = 25.9 mA and dissipates 1.48 W in an 0603 rated 0.10 W.
- The - wire's 4.7k carries 12.1 mA, 0.69 W.
- A destroyed receiver has its Y outputs wired directly to balls F1/F2/A1 (bank 5, which is on the module's own MOD_3V3) and D10/D11/B11 (bank 6).
- Nothing on the board limits this, detects it, or writes it down.

- **Kind:** accept-and-document  
- **Priority:** before-first-motor

**Proposal.** Accept for this board, write it down, and put the containment off the board. Treat this as ONE owner decision together with H31.
1. Add to REQUIRED_OFF_BOARD in circuit.py (so check.py part 13 prints it): 'Encoder cables are run and sheathed apart from the phase leads. The encoder's electronics are insulated from the winding. A motor whose sensor wires share the phase harness or axle (hub motors) is not supported.'
2. Add to block 8's NOT COVERED, and to OPEN: 'a phase or bus voltage on pins 3-8 destroys the receiver (60.3 V against +-14 V, SLLS849E p4) and the + wire's 2.2k (1.48 W in 0.10 W). It may damage module balls F1/F2/A1 (bank 5, MOD_3V3) and D10/D11/B11. It pushes about 26 mA into +3V3 until the resistor opens.'
3. Extend decision 40 f, which today covers static discharge only.
4. Do NOT fit 100-330 ohm resistors between Y and the FPGA as protection: 60 V through 100-330 ohm is 0.18-0.6 A into a ball clamp (verifier's sum).
5. Name the reopen trigger in features.md row J (wheel motor): if the wheel motor chosen has its sensor wires in the axle with the phases, this row is reopened. On-board protection is then required: per wire, a series PTC rated for at least 72 V hold-off, with the bias network moved behind it, plus a clamp that keeps the receiver inside +-14 V. That is 12 PTCs and 4 clamp arrays for the board, and it costs the range below ground. No PTC datasheet has been read, so no part is named here.
Why accept: the robot's joint motors (features.md: D5065 with a rear-shaft encoder) carry the encoder on a separate cable. The parts that would close it on the board cost about 16 parts and the receiver's -7 V range. The residual is a lost port, plus possibly the module. It is not a loss of control of the bridges: ENABLE is gated by SYS_OK, the watchdog and the trip latch, which do not pass through banks 5 and 6. That last point is not traced in full.

**Cost.** No parts, area or pins.
- Text only: an OPEN line, a NOT COVERED line, a REQUIRED_OFF_BOARD entry, and the extensions to decision 40 f and features row J.
- What it gives up: the board does not survive a winding or phase lead touching an encoder signal wire. In numbers: one receiver, three 0603 resistors and possibly the Tang Primer 25K module per event. Nothing on the board reports it.

**Check that proves it.** - check.py part 13: a new assertion. Either a part rated at 72 V or more sits in series between each connector pin 3-8 and the receiver, OR REQUIRED_OFF_BOARD has an entry naming 'encoder pins 3-8' and 'phase'. Today it FAILS: neither exists.
- sim/19_encoder_ports: a 'signal_bus' hand-sum case with a known answer: receiver input 60.3 V against 14 V; + wire resistor 1.48 W against 0.10 W. It prints the loss as DOCUMENTED. It is not a pass, and it fails if the REQUIRED_OFF_BOARD line is removed.

**Sources.** - Hazard: board/reviews/fmea-2026-12-10.md H32 and the verifier's corrected fix.
- Circuit: board/dual/circuit.py block 8 (~lines 563-680): 2.2k + wire bias (42 q), 4.7k/4.7k - wire, Y nets to balls (pin table ~940-965).
- Datasheet: docs/datasheets/am26lv32e.pdf SLLS849E p4 (6.1, VI +-14 V; 6.2 ESD).
- Decisions: decisions.md 40 f, 42 q.
- Features: board/features.md (D5065 joint motors; row J wheel motor open).
- The 0603 0.10 W rating is as cited in circuit.py (RES p1). I did not re-read it.

### H33. Pin 9 (M<n>_TEMP_MOTOR_IN) sits beside pin 8 (Z-). A short there, or to any wire in a hand-made splice, gives a plausible mid-scale motor temperature. Example: 1.65 V with the single-ended bias, the same as a healthy 10k at 25 C. With a hot 1 kohm thermistor it reads 0.68 V against the true 0.30 V. The planned rail check cannot catch it, and a future over-temperature limit would be silently defeated.

- **Kind:** both  
- **Priority:** before-full-power

**Proposal.** Two parts, each needed.
1. CIRCUIT, free and only before layout: swap connector pins 9 and 10 in encoder_port().
- The by_number entries become "9": "GND", "10": m("TEMP_MOTOR_IN").
- The JST GH 10-pin is a single row (footprint JST_GH_BM10B-GHS-TBT_1x10-1MP_P1.25mm), so pin 10's only neighbour is pin 9, now ground.
- A short between the two pins then reads 0 V, the 'shorted thermistor / too hot' side, which the audit's rail check (audit-2026-12-10 finding 27, fix 1) catches. Pin 1 stays next to pin 2 (GND).
- The pin order is logged as 'no reference, design decision' (datasheet-log.md ~1120-1125), so nothing forces it.
- Update to match: block 8's text, datasheet-log.md 1120/1125, BRINGUP 3.13 (pin 10 reads 3.3 V with nothing plugged in), check.py part 27's text, features row 8, decisions 36 (record the splice cost).
2. FPGA, in fpga/dual/rtl/channel_core.v: a winding-heat (I^2 t) fold-back that does not depend on the thermistor. It covers splice shorts the swap cannot.
- Use the shared multiplier's free steps (mstep 7, and extend to steps 9-10; the comment at ~line 187 says 1, 2 and 7 keep nothing) to form id^2 + iq^2 from the measured currents once per adc_done.
- acc <= max(0, acc + (id^2 + iq^2 - Ic^2) >> s), with Ic = register 35 (the motor's continuous current) and A_max = register 36.
- When acc >= A_max, i_max's effective value folds to Ic. Release below A_max/2. Report it in status bit 11.
- Reset values are PLACEHOLDERS until the motor's continuous rating is read from its datasheet. Neither is read here.
- Later, when the thermistor is read: flag a motor reading that has not risen while acc has been above A_max/2 for N seconds.

**Cost.** - Circuit: nothing. Two by_number entries change, plus the text listed above.
- FPGA: about 2 more multiplier steps per period, out of the existing sequence. One accumulator of about 32 bits, a comparator and two 16-bit registers per channel: roughly 100-150 logic cells per channel (an estimate). The FPGA is near full (22,503 of 23,040 at last fit), so build.py's fit must be re-run.
- What it gives up: a motor held above Ic for longer than A_max/(I^2 - Ic^2) is folded back even when it is truly cool.

**Check that proves it.** - check.py, new assertion: on each encoder connector, every pin next to M<n>_TEMP_MOTOR_IN is GND. Today it FAILS: pin 8 = M<n>_ENC_ZN.
- fpga/dual/tests/test_channel_core_props.py, new case: thermistor input held constant (a fake mid-scale reading) and iq asked at 2 x Ic. Pass: iq is limited to Ic no later than t = A_max / (4 Ic^2 - Ic^2) = A_max / (3 Ic^2), within one period. Hand sum in the test. Today it FAILS: there is no limiter.
- Hand figures kept in the check: 10k pull-up against the Z- Thevenin of 2.35k at 1.65 V gives 1.96 V (pad bridge, nothing plugged in); with a 10k thermistor it reads 1.65 V.

**Sources.** - Hazard: board/reviews/fmea-2026-12-10.md H33 and the verifier's corrected fix.
- Circuit: board/dual/circuit.py encoder_port() (~650-661); 10k pull-up and 1k (~272-273); FP gh10 (~75).
- Datasheets: docs/datasheets/jst_gh.pdf p1 (single row, 1.25 mm); tdk_ntc_smd_0603_standard.pdf for the MOSFET thermistor only. The motor's thermistor is not chosen.
- FPGA: fpga/dual/rtl/channel_core.v ~160-190 (mstep), ~222-233 (i_max, iq_lim).
- Earlier records: reviews/audit-2026-12-10.md finding 27; decisions.md 36 i, 41 l.

### H34. J13 pin 50 (MOD_3V3, the module's own 3.3 V output) is the 0.4 mm row neighbour of J13 pin 52 (+5V). A solder bridge or bent contact puts the 3 A 5 V regulator on the module's 3.3 V rail. That is over the GW5A-25's 3.75 V absolute maximum for VCCIO/VCCX (DS1103 p45, table 3-3), so the module is destroyed the moment it is fitted and powered. No electrical bring-up row looks at MOD_3V3, and Sipeed's pinout cannot be moved.

- **Kind:** bring-up-or-service-test  
- **Priority:** before-first-power

**Proposal.** Add rows through board/dual/bringup_check.py, which generates the tables and fails on drift. Do not add 'look' wording: stage 1 already names the module sockets (BRINGUP.md ~141-144).
- Row 1.15 (no power, no module). Meter from J14 pin 1 (MOD_3V3) to the 5 V rail (C150 +), then from J14 pin 1 to ground.
  - Expect no path both times. With no module, MOD_3V3 reaches only R139, R140 and R142 (4.7k each to MOD_READY, MOD_DONE and JTAG_TMS), whose far ends go only to the socket and the header.
  - Fault: near 0 ohm to the 5 V rail means J13 50-52 is bridged. 63.80 kohm or less to ground means the same, read through the 5 V rail (row 1.3).
- Row 2.15 (powered, no module). J14 pin 1 reads under 0.1 V. Reading 5 V means a bridge: STOP, do not fit the module.
- Stage 4 step 1. Just after the first power with the module fitted, J14 pin 1 reads 3.3 V (3.2-3.45 V). This checks the module's own regulator.
- Service rule, written in the manual and the OPEN list. Before ANY module is fitted (new, spare, replacement, or a refit after removal), repeat row 2.15 on the board with no module. Then fit the module with the power off.
- circuit.py socket block NOT COVERED: J2 50 (MOD_3V3) beside J2 52 (+5V), and J2 4 (+3V3) beside J2 6 (M1_INH_A), are Sipeed's pinout; the rows above cover the first.
- No circuit fix is proportionate. A clamp on MOD_3V3 would have to sink the 5 V regulator's current limit.

**Cost.** No parts, area or pins. Three bring-up rows and one service step, about 2 minutes per board. What it gives up: a contact bent DURING the fit itself is not caught before the power-up that does the damage. The residual is one module per event.

**Check that proves it.** - bringup_check.py: new assertions that rows 1.15 and 2.15 exist. Each names J14 pin 1 and the expected 'no path' / under 0.1 V. Today they FAIL.
- check.py: a generic adjacency assertion, using the same pairs adj.py prints. Any socket pin pair (n, n+2) where one pin is MOD_3V3 and the other is a different supply net must be named in a BRINGUP row. Today it FAILS for J2 50-52.
- Planted test: remove row 1.15 from a copy of the project and confirm the check catches it.

**Sources.** - Hazard: board/reviews/fmea-2026-12-10.md H34 and the verifier's corrected fix.
- Circuit: board/dual/circuit.py MODULE_OTHER ('J2','VDD_3V3 Output') 46/48/50 and ('J2','VDD_5V0 Input') 52-60 (~1014-1030); R139/R140/R142 and J14 (~1094-1099).
- Bring-up: board/dual/BRINGUP.md rows 1.3, 1.5, 2.3 and stage 1 lines ~141-144.
- Datasheets: docs/datasheets/gowin_ds1103e.pdf p45 table 3-3; hirose_df40.pdf p1 (0.4 mm pitch).

### H35. An open or intermittent FPGA_EN contact (J13 18 / J12 42) drops a channel's ENABLE, and the DRV8353 sleeps. SYS_OK and TRIP do not change, so the FPGA cannot tell. The foc sums wind up, and when the contact makes again the driver wakes by itself (tWAKE up to 1 ms, p12). It then has its REGISTERS RESET to their defaults (SLVSDY6A p53, 8.4.1.1). The two effects together:
- full voltage reaches the motor, bounded only by the 80 A trip (audit 7's mechanism);
- the default gate drive (1 A in, 2 A out, p60/p61) is used, which lesson 08 says must never be used with these MOSFETs.

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** Close it with the driver's own serial port: no new board pins.
- The DRV8353 resets every register when it sleeps, and its SPI is disabled while it sleeps (p53). Its SDO is open-drain with 4.7 kohm to +3V3 (circuit.py ~195), so a sleeping driver reads as all ones (0x7FF).
- Wire fpga/dual/rtl/drv8353_cfg.v into channel_core.v. This is needed anyway: its header says it must run after every rise of ENABLE.
- Give it a WATCH phase: after 'ok', it reads register 3 (Gate Drive HS) once every K PWM periods. K is the smallest value that fits the 14.2 us word beside the ADS7038 frames on the shared SCLK/MOSI.
- Register 3 is written 0x343. Its default is 0x3FF (LOCK 011b, IDRIVEP_HS 1111b, IDRIVEN_HS 1111b; p60), and a sleeping driver reads 0x7FF. Both differ from 0x343.
- Any mismatch, or FAULT set in register 0, does three things: it latches a new status bit (bit 11, 'driver lost its settings'), takes the channel straight to OFF (run low, so fpga_en low and INH/INL low), and requires clear_fault plus a new run command. That command re-runs the configuration.
- Detection bound: the driver sleeps within tSLEEP (1 ms max, p12), and the next read sees 0x7FF. So the fault is latched within 1 ms + K x 50 us + 14.2 us. The wind-up lasts only K periods. Because fpga_en is then low, a later remake of the contact does not wake the driver.
- What it covers, beyond the FPGA_EN contact: the AND gate U(2G08) and its output, the EN track to the driver's pin, SYS_OK falling (so it backs up 41 a), a driver UVLO reset, and an open MISO/CS_DRV/SCLK contact. A wrong read fails toward OFF.
- In reserve: module J1 pins 20/22 (balls F5/G5, bank 1, no start-up job) stay free. They can take an M<n>_EN tap through 1 kohm if the bus has no room for the watch read.

**Cost.** - No parts, no pins, no area.
- FPGA: drv8353_cfg wired in per channel, plus a watch counter and a compare. The module was written small (11 flip-flops of shift register), so roughly 50-100 cells per channel, an estimate. The fit (22,503 of 23,040 at last count) must be re-run.
- Bus: one 14.2 us driver word every K PWM periods on the bus shared with the converters.
- What it gives up: for K periods after the driver goes to sleep, the loop runs on a dead bridge. If the contact remakes inside the window between sleep and the next read, the driver can switch for up to K x 50 us at its default gate drive. tWAKE has only a 1 ms maximum, and no minimum is given.

**Check that proves it.** - fpga/dual/tests/test_drv8353_cfg.py: extend the driver model. ENABLE low for longer than 1 ms resets the registers to their p59-p63 defaults and answers 0x7FF while asleep. Pass: after ok, a sleep is flagged within 1 ms + K x 50 us + 14.2 us.
- test_channel_core_props.py: a 20 A run, M<n>_EN forced low for 1.5 ms with SYS_OK high, then released. Pass: status bit 11 is set, fpga_en is low before the release, and there are no INH/INL pulses until clear_fault and a new run. Today it FAILS: there is no input and no watch.
- Hand sum in the test: the detection time above.
- sim/14 re-run with the same plant.

**Sources.** - Hazard: board/reviews/fmea-2026-12-10.md H35 and the verifier's corrected fix.
- Datasheet: docs/datasheets/drv8353.pdf SLVSDY6A p12 (tWAKE, tSLEEP 1 ms max; tRST 5-40 us), p53 8.4.1.1 (sleep: SPI disabled, registers reset), p54/55 (frame, open-drain SDO), p60 (register 3 defaults).
- FPGA: fpga/dual/rtl/drv8353_cfg.v header (W3 = 0x343; 'does not watch the driver afterwards'); fpga/dual/rtl/channel_core.v ~263-345 (awake, hold, fpga_en = run, status).
- Circuit: board/dual/circuit.py ~177/195 (SDO on M<n>_MISO, 4.7k pull-up), ~362-368 (EN = FPGA_EN AND TRIP_OK AND SYS_OK), pin table ~999 (J1 20 = F5, J1 22 = G5 free).
- Decisions: decisions.md 41 a.

### H36. A module whose flash holds a design that is not this project's current build can drive FPGA_EN, WDT_KICK, TRIP_RESET and INH/INL on our ball map. Examples: a factory, IO-test or counter image, or an older build of our own with a different pin map. Once the stop wire is released, RUN is high and every ENABLE condition can be met. The bridges then switch at random, with TRIP_RESET re-arming the 80 A trip. The only safeguard is BRINGUP stage 4 step 2, which applies to the first board only.

- **Kind:** fpga  
- **Priority:** before-first-motor

**Proposal.** Make the stop wire the gate, keyed by a build identity that the hardware already depends on.
1. FPGA build identity. fpga/dual/build.py computes 32 bits of SHA-256 over rtl/*.v, tang25k.cst and the make_cst.py output, and passes them as a parameter to can_regs2.v. Registers 33 (low) and 34 (high) are read-only. An image built from different sources or a different pin map cannot carry the same identity.
2. Off-board, in REQUIRED_OFF_BOARD and the manual. The host keeps the stop wire at 'stop' from power-up. It releases the wire only after every node on the CAN bus has answered registers 33/34 with an identity on its release list. It drops the wire again whenever any node misses its heartbeat answer, so a node that re-boots is checked again.
   - A foreign image that does not speak our CAN protocol never gets RUN, so SYS_OK stays low and all ENABLEs stay low.
   - Because the stop wire is shared, one wrong node stops every node, which fails safe.
3. Manual rule for bench use without that host (BRINGUP stage 4 step 2, reworded for any module on any board at any time): fit and power a module only with the cable side unpowered or the stop wire open; write this project's image; read it back; run rows 4.3-4.6 before connecting the cable side or a motor.
4. Add a line to the OPEN list in circuit.py, plus an optional silkscreen note by the socket.
5. Drop the FMEA's 'trial board's design' example: fpga/trial builds for an iCE40UP5K. Drop the unverified UG704 p78 citation and cite circuit.py's UG985 MODE-pin note instead.
There is no cheap hardware fix. Any toggle-based key (the watchdog, edge-triggered enables) is satisfied by a counter image.

**Cost.** - Board: nothing.
- FPGA: two 16-bit constant registers in the read mux, a few cells.
- build.py: one hash step.
- Host software: an identity check before the stop wire is released, and a drop on heartbeat loss. This is a requirement on equipment off the board, and it must be written down.
- What it gives up: on a bench where the stop wire is hard-wired to 'run', only the manual rule protects. A deliberately forged identity is not considered.

**Check that proves it.** - fpga/dual/tests/test_can_regs2.py: reading 33/34 returns the build parameter.
- A build.py test: changing one line of tang25k.cst changes the identity (planted). Today both FAIL: the registers do not exist.
- check.py part 13: REQUIRED_OFF_BOARD contains the stop-wire identity rule, and the OPEN list names 'any module fitted later'. Today it FAILS.
- bringup_check.py: stage 4 step 2's wording covers 'any module, any board'.

**Sources.** - Hazard: board/reviews/fmea-2026-12-10.md H36 and the verifier's corrected fix.
- Circuit: board/dual/circuit.py ~347-378 (trip flip-flop CLK = TRIP_RESET; watchdog B = WDT_KICK; SYS_OK = WDT_OK AND RUN; EN gates), UG985 MODE-pin note (~878-909).
- FPGA: fpga/dual/rtl/can_regs2.v (register map, 6-bit read addresses up to 32 used); fpga/trial/build.sh (iCE40UP5K).
- Datasheet: docs/datasheets/drv8353.pdf p59 (PWM_MODE default 00b = 6x).
- Bring-up: board/dual/BRINGUP.md stage 4 step 2.

**verdicts.** [{"hazard": "H31. Phase or bus voltage on encoder pin 1 reaches the shared +5V rail", "sound": true, "reasoning": "The diode closes the path the hazard names: pin 1 reaching +5V through the TPS2553 during its 3 to 7 ms reverse-voltage delay. I re-checked the delay in tps2553.pdf (the table on p6/7 gives 3/5/7 ms, and 8.3.2 on p15 says the switch stays on until then). I re-checked the diode in onsemi_mbr1h100sf.pdf, rev. 3. VRRM is 100 V and IFSM is 50 A (p2). Fig. 2 (p3) gives about 0.56 V at 0.1 A and about 0.70 V at 0.6 A, at 25 C maximum. Fig. 4 gives about 10 uA at 60 V and 25 C, and about 1 mA at 150 C. Fig. 6 gives about 0.3 W at 0.6 A. RthJA is 330 C/W with about 20 mm2 (note 3). The SMBJ58A row (64.4/71.2 V; 93.6 V at 6.4 A) is right. Your hand sum also holds: tau is 20.9 us, and the rail reaches 6 V in 0.38 us. A shorted diode gives back today's circuit. An open diode gives an encoder with no power, a case that is already listed as NOT COVERED. Neither adds a new kind of hazard.\n\nCorrections:\n(1) Size the reverse voltage with ENC_R at 0 V, not 4.85 V. The rail is at 0 V while the board starts from a motor's back-EMF, or while the TPS2553 is in thermal shutdown. That needs 71.2 x 1.2 = 85.4 V. The diode still passes, and check.py part 12 should assert this figure.\n(2) The p2 table prints IR as '40 mA' at 25 C. Fig. 4 shows 0.04 mA at 100 V, so the table means 40 uA. Cite the figure, not the table.\n(3) 4.25 V is not the worst case. The diode drops more when cold, and the datasheet has no curve below 25 C.\n(4) The 149 C junction figure holds only because VF falls as the diode heats. With 25 C VF (0.70 V) it would be 0.42 W. Say this.\n\nWhat is still not closed:\n- In the hub-motor case that causes this fault, a bus voltage on pin 1 also powers the encoder at 60 V. A destroyed encoder can then pass the voltage onto pins 3 to 8. That is H32's path, and it can also reach board-wide supplies (see H32). So the diode confines the damage to the port only if H32 is also handled.\n- The 0.6 V drop costs a lot: decision 42 s is lost, and many 5 V encoders ask for 4.5 V at least.\n- Make H31 and H32 one owner decision. If the owner takes the off-board cable rule for H32, H31 is covered by the same sentence. The diode then buys only protection of the shared rail.", "better": "If the owner wants this contained on the board without the 0.6 V cost, the standard answer is an ideal-diode controller with an N-MOSFET (for example TI's LM74700-Q1 family). Its datasheet must be read and cited, and its reverse turn-off must be shown to be faster than 0.38 us. That costs a few mV instead of 0.56 V. The cheapest answer is to put H31 under the same REQUIRED_OFF_BOARD cable rule as H32 and add no part. If the Schottky is kept, the check should use 0 V on ENC_R (85.4 V needed)."}, {"hazard": "H32. Phase or bus voltage on an encoder signal pin (3 to 8) exceeds the AM26LV32E's +-14 V", "sound": false, "reasoning": "Accepting this and writing it down is a fair choice for the owner to make. But the reason given for accepting understates what is lost. The figures are right: AM26LV32E 6.1 is +-14 V on A/B (am26lv32e.pdf, SLLS849E p4). For the + wire: 57 V across 2.2k is 25.9 mA and 1.48 W. For the - wire's upper 4.7k: 12.1 mA and 0.69 W. The lower 4.7k is not counted: 60.3^2 / 4.7k = 0.77 W. CRCW0603 is rated 0.10 W and 75 V (vishay_dcrcwe3.pdf p1). The proposal is right to reject series resistors on Y.\n\nWhere the 'not a loss of control' argument fails:\n(a) Bank 6 (M2_ENC on D10/D11/B11) is not separate from the gate commands. circuit.py feeds VCCIO6/7 from the board's +3V3, so bank 6 shares its supply with bank 7, which carries M2's INH/INL, FPGA_EN and TRIP_RESET. +3V3 also feeds the trip comparators and the enable AND gates.\n(b) The current into +3V3 is not '26 mA until the resistor opens'. One port with all six wires at 60 V (likely when the encoder itself is destroyed, see H31) pushes 3 x 25.9 + 3 x 12.1 = 114 mA into +3V3 through the bi

