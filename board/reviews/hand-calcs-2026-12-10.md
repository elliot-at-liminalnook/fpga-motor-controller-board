# Independent hand calculations, 2026-12-10

Each lesson's hand figures were re-derived by a reviewer who read only what each check claims, not the lesson's own working. Where the two disagreed, a third reviewer derived the figure a third way and judged which was right. No simulation was run for this review; simulated figures are as printed in each README.

Totals: 478 figures re-derived, 405 agree, 55 where the lesson was judged wrong.

| Lesson | Re-derived | Agree | Lesson wrong |
|---|---|---|---|
| 01_half_bridge | 37 | 36 | 1 |
| 02_gate_drive | 25 | 22 | 3 |
| 03_switchable_filter | 25 | 25 | 1 |
| 04_brake_resistor | 17 | 15 | 1 |
| 05_motor_plant | 25 | 20 | 3 |
| 06_heat_path | 42 | 40 | 2 |
| 07_buck_regulator | 43 | 41 | 0 |
| 08_dead_time_and_overcurrent | 20 | 14 | 4 |
| 09_bus_capacitors | 19 | 18 | 1 |
| 10_current_sensing | 20 | 20 | 2 |
| 11_inline_current_sensing | 18 | 15 | 4 |
| 12_power_on | 22 | 17 | 3 |
| 13_overvoltage_ladder | 26 | 23 | 2 |
| 14_closed_loop | 15 | 11 | 2 |
| 15_limits | 16 | 11 | 3 |
| 16_identify | 12 | 8 | 2 |
| 17_supplies | 22 | 17 | 2 |
| 18_can | 24 | 16 | 7 |
| 19_encoder_ports | 17 | 10 | 6 |
| 20_module_socket | 13 | 12 | 1 |
| 23_thermal_dual | 20 | 14 | 5 |

## Where the lesson was judged wrong

### 01_half_bridge: How far 1 % divider resistors move the over-current trip, and so whether 70 A keeps any room under the trip at the 60.3 V bus (DUAL.md finding 3; dual.py comment above SHUNT_TOL: '1 % parts would move the level by about another 1 %')

- **Lesson's hand figure:** The divider adds 'about another 1 %'; it is not counted. Only the shunt (1 %) and the gain (0.2 %) are counted: lowest trip 78.8 A, 'Still room, about 0.9 A' over the 77.9 A peak at 60.3 V. The script prints ENOUGH.
- **Lesson's simulation:** -
- **Independent figure:** Trip = (3.3*(Rmid+Rbot)/(Rtop+Rmid+Rbot) - 1.65)/(20*0.5 mohm). The nominal 10k/18.7k/10k gives 79.73 A, which agrees with the lesson. Worst corner with 1 % parts (Rtop +1 %, Rmid and Rbot -1 %): 3.3*28.413/38.513 = 2.4346 V, so (2.4346-1.65)/0.01 = 78.46 A. That is -1.59 %, not about 1 %. Stacked with shunt 1 % and gain 0.2 %: 79.73 - 0.96 - 1.27 = 77.50 A. Peak at 60.3 V, 70 A: 70 + 60.3/(24*16uH*20kHz) = 77.85 A. Room -0.35 A. At 50.4 V the room is still +0.94 A. The INA240 offset (25 uV max, SBOS662C table, about 0.05 A) is negligible.
- **Why they differ:** The lesson guessed the divider's share as 'about 1 %' and left it out of the sum. board/dual/BOM.md line 140 says every resistor without a maker's number is 1 % thick film, so the 10k/18.7k/10k divider is 1 %. A centre-tapped three-resistor divider has a worst-case sensitivity of about 1.6 % at this ratio. Every other figure in the chain matches mine: trip 79.73 A, ripple V/(12Lf) and the peak 77.85 A.
- **Does it matter:** Yes for a design choice, not for any scripted PASS/FAIL, because this sum is printed as a note and not checked. With worst-case 1 % parts, 70 A at the 60.3 V over-voltage edge (hard braking) can reach the trip, so finding 3's 'no fault' and its ENOUGH verdict do not hold at the corner. The proposed register-32 rule (79.7 A - Vtrip/(24 L f) - 2 A gives 77.85 - 2 = 68 A for this motor) would restore about 1.6 A of room. Also, the 'room' figures put the ripple on exactly 76 or 70 A. The loop hunts by about one PWM step, 0.88 A (finding 5), which uses more of the room. The lesson does list 'the loop's own error' as not covered.
- **Third check (medium confidence):** The second calculation is right. The lesson's "about another 1 %" for the divider is wrong: with 1 % resistors the divider can move the trip by about 1.6 %, and that is enough to remove the room at 60.3 V.

The parts (dual.py lines 115-119, circuit.py lines 324-326): the divider is 10k / 18.7k / 10k, and its values carry no tolerance. BOM.md line 140 says every resistor without a maker's number is a 1 % part. The trip is TRIP = (3.3*(Rmid+Rbot)/Rsum - 1.65)/(20*0.5 mohm). Both the divider and the INA240 REF2 run from the same 3.3 V rail, so the rail's own error cancels.

Third way, by sensitivity instead of plugging in corner values: v_hi = 3.3*28.7/38.7 = 2.4473 V. A relative change in v_hi is (Rtop/Rsum)*(dRtop - d(Rmid+Rbot)) = (10/38.7)*2 % = 0.517 %. That is 12.65 mV. It acts on only 0.797 V of headroom above 1.65 V, so the trip moves by 1.586 %. The exact corner (Rtop +1 %, Rmid and Rbot -1 %) gives 78.46 A against 79.73 A nominal, -1.59 %. Both agree with the second calculation.

Stacking it with the shunt (1 %) and gain (0.2 %), as the lesson does for those two: the lowest trip is 77.50 A, whether the terms are added or multiplied. The peak at 70 A and 60.3 V is 70 + 60.3/(24*16 uH*20 kHz) = 77.85 A, which agrees with DUAL.md's 77.9 A. The room is -0.34 A. At 50.4 V the room is still +0.95 A.

So finding 3 ("could put it at 78.8 A. Still room, about 0.9 A. No fault") does not hold at the worst corner of the board's own 1 % parts. Its 0.9 A came only from leaving out the divider, whose share the code comment sized at "about 1 %" when it is 1.6 %. Even the comment's own 1 % would have left about 0.1 A.

What softens this: the omission is disclosed, both in the dual.py comment and in DUAL.md's "not covered" list. Only a printed note says ENOUGH; no scripted PASS/FAIL depends on it. The lesson's arithmetic for the trip (79.73 A), the ripple and the peak is correct. That is why I give medium confidence that the lesson is wrong, not high. The error is in the narrative: the size given for the divider's share, and the "no fault" conclusion.

Not checked: the accuracy of the INA240's internal REF divider, and the offsets of the amplifier and comparator, which lesson 10 covers. These would only lower the worst-case trip further.

I ran no simulations, only single python arithmetic lines in /tmp/claude-1000/s/375823816851/scratchpad/hand/01_half_bridge.
- **Correct figure:** The 1 % divider moves the trip by up to about 1.59 % (79.73 A down to 78.46 A), not "about 1 %". Stacked with the shunt (1 %) and gain (0.2 %), the lowest trip is 77.50 A. Against a 77.85 A peak at 70 A and 60.3 V, the room is -0.34 A, so the result is NOT ENOUGH. At 50.4 V the room is +0.95 A.

### 02_gate_drive: Bump on the gate held off, worst-case part (RG max 1.8 ohm), reset setting 1000 mA, the hot rule (under 1.55 V at 125 C)

- **Lesson's hand figure:** 1 A x 1.8 ohm = 1.80 V, which is OVER the 1.55 V hot threshold, so dual.py fails this rule. The largest setting under the limit is given as 850 mA.
- **Lesson's simulation:** Not simulated at 1.8 ohm. At 1.2 ohm the simulation gives 1.10 V against the hand figure's 1.20 V.
- **Independent figure:** The held-off gate's inside node has Cgs+Cgd = 8.33 nF to source and R_G to the held-down pin. The injected current is Cgd x dV/dt = I_P for the swing time T = Cgd x 51.3 V / I_P = 23.6 ns. The bump is I_P x R_G x (1 - exp(-T / (R_G x 8.33 nF))). At 1.2 ohm, tau is 10.0 ns and the bump 1.087 V, which matches the simulated 1.10 V within 1 %. At 1.8 ohm, tau is 15.0 ns and the bump 1.8 x 0.793 = 1.43 V, under 1.55 V. Inside the lesson's own linear model, every IDRIVEP code stays under (1000 mA gives 1.43 V, 850 mA gives 1.29 V). At 300 mA the gate reaches the ceiling, 0.54 V, as the lesson says.
- **Why they differ:** Formula. The lesson uses the steady-state ceiling I_P x R_G and leaves out that the gate's own input capacitance (RC about 10-15 ns) filters a 23.6 ns edge. At the reset setting the edge is too short for the bump to reach the ceiling. My figure differs from the lesson's 1.80 V by 20 %, beyond its 15 % bump tolerance.
- **Does it matter:** Yes, for the stated verdict and the '850 mA' limit. In the lesson's model, rule 1 of DUAL.md ('lifted by up to 1.80 V ... over 1.55 V') would pass, at 1.43 V with 0.12 V to spare. Two caveats keep the conservative FAIL defensible. First, the real Cgd of the held-off MOSFET is about 1800 pF near 0 V (FET p8 diagram 11), so early in the swing the injected current can be many times I_P. That makes the real bump worse than the linear model, and DUAL.md's 'not covered' section only says the nonlinearity makes HEAT an upper estimate; it is silent on the bump. Second, 1.55 V is itself an estimate. The overall FAIL stands anyway because of the 197 V spike. Suggested fix: state 1.80 V as a ceiling, give the RC figure, and add the nonlinear-Cgd caveat for the bump.
- **Third check (medium confidence):** I read sim/02_gate_drive/dual.py (hand(), NETLIST, the rule at lines 409-415) and DUAL.md. I ran no simulation, only single-line arithmetic in the scratchpad.

The lesson's hand formula is out["bump"] = i_p * r_gate. That is the steady-state voltage across the resistance inside the gate. Applied at 1.8 Ω, it gives 1.80 V, the "OVER 1.55 V" verdict, and the "largest setting 850 mA" figure.

Third derivation, straight from the netlist. Inside the held-off MOSFET, the gate node gli has Cgs2 (7867 pF) to ground and Cgd2 (460 pF) to the phase node ph. It also has Rg2 to gl. Bhold holds gl down with I = 2 A x v/0.05, which acts as a 25 mΩ resistance in its linear range. While the high side's gate sits on its plateau, ph rises at I_P/Cgd1 for T = 460 pF x 51.3 V / I_P (23.6 ns at 1 A). Cgd2 equals Cgd1, so the drive into gli is Cgd2 x dVph/dt = I_P. The node equation is (Cgs+Cgd) dV/dt + V/R = I_P, so the bump is I_P R (1 - exp(-T / (R x 8.33 nF))).

This reproduces the lesson's own simulated figures almost exactly:
- At 1000 mA, 1.2 Ω + 25 mΩ: 1.104 V, against 1.10 V simulated. The lesson's hand figure there is 1.20 V, 8.7 % off.
- At 300 mA: 0.367 V, against 0.37 V simulated.

So the RC-filtered formula is the right reading of the lesson's model, and I_P x R_G is only its ceiling. At 1.8 Ω, tau is 15 ns, against an edge of 23.6 ns. The bump is 1.8 x 0.793 = 1.43 V (1.44 V with the hold). That is under the 1.55 V hot estimate, and 20 % below the lesson's 1.80 V, which is beyond its 15 % bump tolerance. Every IDRIVEP setting passes inside the model: 850 mA gives 1.29 V. So the stated 1.80 V figure and the 850 mA limit do not follow from the lesson's model. The second hand calculation ("mine") is right.

Caveats that keep this at medium confidence and keep a conservative verdict defensible:
1. The model's Cgd is linear. In the real part, the held-off MOSFET's Cgd is about 1800 pF near 0 V, while the switching MOSFET's is 53 pF near 50 V. That figure is DUAL.md's citation of FET p8 diagram 11; I did not open the datasheet. Early in the swing, the injected current can then be many times I_P, so the real bump could exceed the linear figure. DUAL.md's "not covered" section applies the nonlinearity only to heat, not to the bump.
2. 1.55 V is itself an estimate, scaled with no source.
3. The board-level FAIL stands anyway because of the 197 V spike.

Suggested correction: call 1.80 V a ceiling, give the RC figure (1.43 V), make the hand formula include the RC term, and add a nonlinear-Cgd caveat for the bump.
- **Correct figure:** About 1.43 V (1.44 V counting the hold's 25 mΩ) in the lesson's own linear model, at 1000 mA and RG 1.8 Ω. That is under the 1.55 V hot limit by about 0.11 V. 1.80 V is only the ceiling the bump approaches when the edge is long. At 850 mA the model gives 1.29 V, and at 300 mA 0.54 V.

### 02_gate_drive: Avalanche energy per turn-off at the reset setting (10 nH, 80 A, 60.3 V bus)

- **Lesson's hand figure:** 0.5 x 10 nH x 80^2 = 32 uJ per edge, 0.64 W at 20 kHz
- **Lesson's simulation:** none (hand-only note)
- **Independent figure:** While the MOSFET clamps at V_BR, the inductor current falls at (V_BR - V_bus)/L, and the bus keeps feeding energy in. E = 0.5 L I^2 x V_BR / (V_BR - V_bus). With V_BR = 100 V that is 32 x 100/39.7 = 80.6 uJ, or 1.61 W. With V_BR = 110 V it is 70.8 uJ (1.42 W); with 120 V, 64.3 uJ (1.29 W).
- **Why they differ:** Formula. 0.5 L I^2 is only the energy stored in the inductor. It leaves out the energy the 60.3 V bus delivers during the avalanche time, which is large here because V_bus is 60 % of V_BR.
- **Does it matter:** No PASS/FAIL changes, because this is a note. It understates the cost of running at the reset setting by 2 to 2.5 times, which strengthens the lesson's conclusion. The avalanche-rating comparison (FET p3, p9 diagram 13) should use the larger figure.
- **Third check (high confidence):** I checked this by energy balance in the lesson's own circuit. The lesson's 32 uJ is wrong: that is only the energy stored in the inductance, and the MOSFET takes more than that.

Where the inductance sits: in sim/02_gate_drive/dual.py (lines 217-238), Vbus connects to Lstr (10 nH), then to d1, the high-side drain. The source is at ph, which carries the 80 A load. At turn-off the low-side body diode D2 picks up the motor current, so ph sits near -0.7 V. Lstr is therefore in series with the stiff 60.3 V source and the switching MOSFET.

What happens during avalanche:
- The MOSFET holds V_BR across itself. The inductance then sees V_BR - V_bus (less about 0.7 V for the diode, which is negligible).
- So i_L falls in a straight line from 80 A to 0 in t_av = L*I/(V_BR - V_bus). That is 20.2 ns at V_BR = 100 V.
- Energy in the MOSFET = integral of V_BR * i dt = V_BR * I * t_av / 2.
- The two sources of that energy, at V_BR = 100 V:
  - the inductance: 0.5 L I^2 = 32.0 uJ
  - the bus, which keeps driving the falling current through the clamp: V_bus * I * t_av / 2 = 48.6 uJ
  - total: 80.6 uJ = 0.5 L I^2 * V_BR/(V_BR - V_bus).

This is the standard unclamped-inductive-switching result, the same circuit Infineon uses to rate E_AS. The bus share is large here because V_bus is about 60 % of V_BR.

Results from /tmp/claude-1000/s/375823816851/scratchpad/hand/02_gate_drive (single python arithmetic):

| V_BR | Avalanche time | Energy per edge | Heat at 20 kHz |
|---|---|---|---|
| 100 V | 20.2 ns | 80.6 uJ | 1.61 W |
| 110 V | 16.1 ns | 70.8 uJ | 1.42 W |
| 120 V | 13.4 ns | 64.3 uJ | 1.29 W |

All three match the second calculation exactly.

Datasheet (docs/datasheets/ipb027n10n5.pdf):
- p4: V(BR)DSS is at least 100 V (VGS = 0 V, ID = 1 mA).
- p9, diagram 15: V(BR)DSS rises with temperature, on an axis that runs from 95 V to 110 V. So 100 V is the lowest V_BR to use, and the actual breakdown in avalanche is likely higher. That gives 64 to 81 uJ per edge, 2.0 to 2.5 times the lesson's figure.
- p3: E_AS = 502 mJ, single pulse, at ID = 100 A, RGS = 25 ohm.
- p9, diagram 13: I_AS against t_AV.
- Both ratings are for single pulses, so the lesson's point stands: repeating this 20,000 times a second is outside the datasheet.

What is wrong in the lesson:
- DUAL.md lines 167-169 say the MOSFET "would avalanche at every turn-off and take the inductance's energy as heat: 0.5 x 10 nH x 80² = 32 µJ, 0.64 W". That understates the heat by 2 to 2.5 times.
- The note() in dual.py (lines 437-438) prints the same figure.
- This is a printed note, not a compared check, so no PASS/FAIL changes. The corrected figure makes the lesson's conclusion stronger: the reset setting is unacceptable.

What this does not cover:
- The energy that charges the MOSFET's own capacitance (1.21 nF) from 60 V to V_BR. It is under 4 uJ, a few percent of the total.
- Any change in V_BR during the 20 ns pulse.
- The 1 kohm damper resistor (Rstr) across the inductance, which takes almost no current.

No lesson script or simulator was run.
- **Correct figure:** E = 0.5 L I^2 x V_BR/(V_BR - V_bus) = 80.6 uJ per edge, 1.61 W at 20 kHz, with V_BR = 100 V (the datasheet's least, p4). It falls to 70.8 uJ (1.42 W) at 110 V and 64.3 uJ (1.29 W) at 120 V. That is 2.0 to 2.5 times the lesson's 32 uJ (0.64 W).

### 02_gate_drive: Time for the largest gate to empty to threshold (dead-time rule), 2 A and 300 mA

- **Lesson's hand figure:** (QG_MAX + CISS_MAX x 2.5 V - QGS x 3.0/4.6) / I_N = 140.6 nC: 70 ns at 2 A, 469 ns at 300 mA
- **Lesson's simulation:** none (hand only)
- **Independent figure:** A worst-case figure should also use the lowest threshold. 164.75 nC - 37 nC x 2.2/4.6 = 147.1 nC gives 73.5 ns at 2 A and 490 ns at 0.3 A. With the hot least threshold of 1.55 V (the lesson's own estimate), 152.2 nC gives 76 ns and 508 ns.
- **Why they differ:** Value. The 'most' case pairs the largest gate charge with the TYPICAL threshold (VTH_TYP), not the least or hot one. The difference is 4.5-8 %; no tolerance is stated because this is hand-only.
- **Does it matter:** No PASS/FAIL changes. 2 A still passes (76 ns, under 208 ns), and 300 mA already fails. The 300/300 mA cost in the DUAL.md table should read about 490-510 ns, not 469 ns, so the driver's handshake stretches the dead time a little more than stated.
- **Third check (medium confidence):** I read the code at sim/02_gate_drive/dual.py line 197: emptied_most = (QG_MAX + CISS_MAX*(VGS_MOST-10) - QGS*VTH_TYP/V_PLATEAU)/i_n. DUAL.md line 204 calls the result an upper bound: "The gate takes up to 469 ns to empty".

I checked the FET values against the datasheet (docs/datasheets/ipb027n10n5.pdf, p4 tables 4-6). VGS(th) is 2.2 / 3.0 / 3.8 V (least / typical / most). Ciss is 7920 pF typical and 10300 pF at most. Qgs is 37 nC. The plateau is 4.6 V. QG_MAX = 139 nC is as the lesson's code has it.

Third derivation, by capacitance rather than by scaling Qgs: when the MOSFET turns off, conduction stops once the gate falls to threshold. The charge that must leave is the total charge on the gate minus the charge still there at threshold. On the way up, the drain sits at high voltage until the plateau. So the charge below threshold is about Ciss(50 V) x Vth. With typical Ciss and typical Vth that is 23.8 nC, which matches the lesson's QGS x 3.0/4.6 = 24.1 nC. The method is therefore consistent with the lesson's, and it gives 470 ns at 300 mA in the typical-threshold case.

The direction of the error is plain: a lower threshold leaves less charge on the gate, so more must be removed and the gate takes longer to empty. The longest time therefore needs the least threshold, not the typical one. With 2.2 V the charge left is 7.92 nF x 2.2 V = 17.4 nC, so 164.75 - 17.4 = 147.3 nC to remove: 73.7 ns at 2 A and 491 ns at 300 mA. With the hot estimate (VTH_MIN_HOT[125] = 1.55 V) the charge left is 12.3 nC: 152.4 nC, 76 ns and 508 ns. These match the reviewer's 147.1 nC / 490 ns and 152.2 nC / 508 ns to within rounding.

The lesson is inconsistent with itself here. Section 5 (the bump check) correctly uses VTH_MIN and the hot least threshold for its worst case. The "most" gate-empty figure pairs the largest charge with the typical threshold, so it is not the "up to" figure it claims to be: it is 4.5 % short cold and about 8 % short hot.

One point against: a part with the largest gate charge may well also have a large Ciss, which would raise the charge left at threshold. Ciss_max x 2.2 V gives about 474 ns. The datasheet states no such link between its limits, and taking each limit separately is the usual conservative convention (the lesson does this elsewhere). That is why confidence is medium rather than high: the gap is small, and a hand-only figure has no stated tolerance.

The pass/fail results do not change. The 300/300 mA row in DUAL.md (lines 195-196 and 204) should read about 490-510 ns rather than 469 ns, so the handshake stretches the dead time a little more than stated.

I ran no lesson script. The only thing run was arithmetic in python3 (the result was printed, not saved, so /tmp/claude-1000/s/375823816851/scratchpad/hand/02_gate_drive/ is empty), plus pdftotext to read the datasheet's page 4.
- **Correct figure:** Largest gate emptied to the least threshold: about 147 nC, so 73.5 ns at 2 A and about 490 ns at 300 mA (25 C, VTH_MIN 2.2 V). With the lesson's own hot least-threshold estimate (1.55 V at 125 C) it is about 152 nC, so 76 ns and 508 ns. The verdicts stay the same: 2 A passes (under 208 ns) and 300 mA fails.

### 03_switchable_filter: Switch on-resistance used for the slow filter (datasheet figure)

- **Lesson's hand figure:** 7.5 ohm typical, 15 ohm at most (dual.py SW_RON; DUAL.md line 260)
- **Lesson's simulation:** -
- **Independent figure:** SCES323R p7 gives 7.5 typ / 15 max only for VI = VCC or GND. For a signal between the rails (here about 1.65 V) the table's ron(p), DBV, 3 V gives 11.5 typ / 25 max. Slow cutoff, with Cio(on): 9.873 kHz at 7.5 ohm, 9.840 at 11.5 ohm, 9.729 at 25 ohm. Against the hand figure of 9.947 kHz these are 0.7 %, 1.1 % and 2.2 % low.
- **Why they differ:** Datasheet figure: the rail-voltage ron is cited where the mid-rail peak figure ron(p) applies.
- **Does it matter:** Not for any current PASS/FAIL, because the sim uses 7.5 ohm and passes. With the worst-case 25 ohm the slow cutoff would sit 2.2 % under the hand figure, just outside the 2 % tolerance. The real-world effect on the filter is small (Ron x 15 nF adds 0.1 to 0.4 us to 16 us).
- **Third check (high confidence):** The challenger is right. I read SCES323R p7 (docs/datasheets/sn74lvc1g66.pdf, Electrical Characteristics):

- The row the lesson cites, "ron 7.5 typ / 15 max at 3 V", has the test condition "VI = VCC or GND". So it holds only with the signal at a rail.
- The next row, ron(p), "Peak on resistance", has the condition "VI = VCC to GND". For DCK/DBV at 3 V it gives 11.5 typ / 25 max. The board fits the DBV package (circuit.py FP["sw"] = TI_DBV0005A_SOT-23-5).
- The current-sense signal sits around VMID = 1.65 V, between the rails. That makes ron(p) the only guaranteed bound that applies. "15 ohm at most" is not a datasheet guarantee here.

Third check: the typical curve. I rendered Figure 5-1 on p10 ("Typical ron vs VI"). The VCC = 3.0 V curve is about 5 ohm at 0 V, about 9 ohm at 1.65 V, peaks at about 11.5 ohm near 2.2 V, and is about 7.5 ohm at 3 V. So the table's 7.5 is the worse rail, and the true typical at 1.65 V is about 9 ohm, not 7.5. There is also a lesson-internal pointer: README line 177 itself concedes "Changes with temperature and signal level are not modelled".

Fourth check: the cutoff, worked out a different way. I used an exact complex-impedance calculation of the filter (scratch file /tmp/claude-1000/s/375823816851/scratchpad/hand/03_switchable_filter/ron3.py). The circuit is 1 kohm into 1 nF, then the switch's on-resistance in parallel with 100 kohm and Cio, in series with 15 nF. The hand figure 1/(2 pi x 1k x 16n) = 9947 Hz. Results:

| Ron | Cutoff | Against hand |
|---|---|---|
| 7.5 ohm | 9882 Hz | -0.65 % |
| 9 ohm | 9870 Hz | -0.78 % |
| 11.5 ohm | 9849 Hz | -0.99 % |
| 15 ohm | 9820 Hz | -1.28 % |
| 25 ohm | 9738 Hz | -2.10 % |

Cio, at 6 pF or 15 pF, makes no visible difference. The 7.5 ohm result matches the 9.88 kHz the README/DUAL.md report from the simulation. The challenger's figures (9.873 / 9.840 / 9.729 kHz) are slightly lower than mine, but their conclusion holds: at the 25 ohm worst case the gap is just outside the 2 % tolerance (2.10 % by my calculation).

So the citation in the lesson is wrong. dual.py line 87 says "SW_RON = 7.5 ... typical at a 3 V supply (15 at most), SW p7", and DUAL.md line 260 and the README repeat 7.5 / 15. That figure is quoted outside its test condition (VI at a rail).

Impact is small:
- No current PASS/FAIL changes, since the simulation uses 7.5 ohm and the hand sum leaves Ron out.
- The realistic typical (about 9 ohm) moves the cutoff only 0.1 % further.
- Only the guaranteed worst case (25 ohm) would push part 1's slow cutoff to about 2.1 % below the hand figure, just past the 2 % tolerance.
- The README's "Things to try" calls 15 ohm "the datasheet's maximum". For a mid-rail signal that should be 25 ohm.

All of the above is read from the datasheet and the code. I ran no lesson script or simulator.
- **Correct figure:** For a signal between the rails, the guaranteed figure is ron(p), DBV package, VCC = 3 V: 11.5 ohm typical and 25 ohm at most (SCES323R p7). The typical curve (Fig 5-1, p10, VCC = 3.0 V) reads about 9 ohm at VI = 1.65 V, peaking at about 11.5 ohm near 2.2 V. Slow cutoff, worked out third way: 9882 Hz at 7.5 ohm (-0.65 %), 9870 Hz at 9 ohm (-0.78 %), 9849 Hz at 11.5 ohm (-0.99 %), 9738 Hz at 25 ohm (-2.10 %), against a hand figure of 9947 Hz.

### 04_brake_resistor: Battery-plus-lead resistance at which the worst battery-joined braking case (both channels 76 A from 12,900 rpm, 5,558 W) reaches the trip

- **Lesson's hand figure:** 0.107 ohm (by hand only; no simulation)
- **Lesson's simulation:** none
- **Independent figure:** 0.107 ohm at the nominal 60.3 V level: (60.3 - 50.4) x 60.3 / 5558. But the trip can act as low as 58.2 V: (58.2 - 50.4) x 58.2 / 5558 = 0.082 ohm. Likewise 'the bus 4.9 V under the trip's middle level' uses 60.3 V, the level at a rail of exactly 3.3 V. On the real 3.318 V rail the nominal level is 60.6 V, so the margin is 5.2 V. The 2.8 V margin to the lowest level is right.
- **Why they differ:** Same arithmetic, different trip level. The lesson uses circuit.py's nominal figure at exactly 3.3 V, where the safe bound is the lowest corner it computes itself (58.2 V).
- **Does it matter:** No PASS/FAIL changes; the check against the lowest level (55.41 V < 58.2 V) is in the script and passes. It matters for the battery requirement in prose: to be sure of no nuisance trip while braking hard, the battery and its lead need under about 0.08 ohm, not 0.107 ohm.
- **Third check (medium confidence):** I worked it a third way, from the current. At the trip level Vt, the battery takes I = P/Vt, and the lead resistance that lifts the bus to Vt is R = (Vt - 50.4)/I. With P = 5,558 W (the lesson's value):
- Vt = 58.2 V: I = 95.5 A, R = 0.0817 ohm
- Vt = 60.3 V: I = 92.2 A, R = 0.1074 ohm
- Vt = 60.6 V: I = 91.7 A, R = 0.1112 ohm
- Vt = 63.1 V: I = 88.1 A, R = 0.144 ohm
As a check, with R = 0.05 ohm the bus comes out at 55.41 V, which matches the lesson. So both earlier calculations do the arithmetic correctly. They disagree only on which trip level to use.

The lesson uses 60.3 V. In sim/04_brake_resistor/dual.py (line 167, TRIP = V_REF / K_DIV) that level is taken at a rail of exactly 3.3 V. DUAL.md (lines 86-91) says itself that on the real rail the level is 60.6 V and the lowest is 58.2 V. circuit.py (lines 337-339) agrees: the real rail is 3.318 V. dual.py already works out TRIP_NOM (60.6 V) and TRIP_LEAST (58.2 V), and its pass/fail check compares against TRIP_LEAST. Only the printed note (line 399-401, r_trip) and the prose in DUAL.md (lines 120-122) use 60.3 V.

The prose says "the trip would be reached only if the battery and its lead had more than 0.107 ohm". That is a promise about every board. With the lesson's own band of 58.2 to 63.1 V, a board at the low end trips at 0.082 ohm. So the promise is not true for every board. Calling 60.3 V the "middle level" is also off: the middle of the band, and the real nominal level, is about 60.6 V, so the margin there is 5.2 V, not 4.9 V.

No pass/fail result changes. The simulated 55.41 V is below 58.2 V, and that check is in the script. What changes is the battery requirement in the prose: to be sure of no nuisance trip, the battery and its lead need under about 0.08 ohm, not 0.107 ohm.

I did not open the datasheets (TLV62569 p4, LM339LV p8). I took the 58.2 V lowest level from DUAL.md and dual.py, which cite those pages. My arithmetic was a single python3 -c command; I saved no files. I ran no simulations and edited nothing.
- **Correct figure:** About 0.082 ohm if every board must be safe (lowest trip level, 58.2 V). At the real nominal level (60.6 V, 3.318 V rail) it is 0.111 ohm. 0.107 ohm holds only at the 3.3 V-rail figure of 60.3 V. Margin to the nominal level: 5.2 V, not 4.9 V. The 2.8 V margin to the lowest level is right.

### 05_motor_plant: Part 5: room under the trip, 76 A held, parts at their worst

- **Lesson's hand figure:** Trip as low as 78.16 A, against 77.96 A seen: room 0.20 A (PASS)
- **Lesson's simulation:** -
- **Independent figure:** Room is -0.02 A, or -0.12 A with the converter's non-linearity counted at both points. Trip_low = 78.16 - 0.165 - 0.05 = 77.945 A. The 0.165 A is the INA240's reference divider accuracy: 0.1 % max over -40 to 125 C (INA240 p5), so 1.65 mV on the 1.65 V centre at 10 mV/A. The 0.05 A is the input offset: 25 uV x 20 = 0.5 mV (INA240 p5). Drift adds up to about 0.05 A more when hot (250 nV/C). The converter's INL is up to 1.3 LSB at each code (ADS7038 p5). Because the zero is read by the same converter, the difference between the zero reading and the 76 A reading can be 2.6 LSB, not 1.3. That adds 0.105 A to the 77.96 A seen. Room: 77.945 - 77.96 = -0.015 A, or 77.945 - 78.065 = -0.12 A.
- **Why they differ:** The worst-case count leaves out two INA240 errors. The FPGA's zero reading removes them from the loop, but not from the trip: the trip levels are fixed fractions of the rail, not tied to the amplifier's actual centre. It also counts the converter's INL once where the measured difference can carry it twice. Everything else in the count matches mine: the divider (1.27 A), the comparator (0.30 A) and the converter gain error (57 mA).
- **Does it matter:** Yes. The check '76 A held, parts at their worst' goes from PASS to FAIL, and DUAL.md's headline '0.20 A with the parts at the edges of their tolerances' becomes no room at all. The conclusion that 76 A is marginal does not change. The proposed 0.1 % divider still leaves about 1.0 A of room: 79.30 - 0.215 - 78.07. The 70 A case still passes, with about 5.97 A of room instead of 6.29 A.
- **Third check (high confidence):** I worked it a third way, in volts at the comparator input, using the datasheet figures and the lesson's own constants in dual.py lines 150-160 and 583-596. I ran no lesson script, only one line of arithmetic.

How the board works: the INA240 has one reference pin on 3.3 V and one on ground, so its output at zero current sits at half the supply (INA240 p14, section 8.4.3.2). The FPGA measures that zero itself with the converter and subtracts it, so the loop holds the true current whatever the amplifier's real centre is. The comparators do not use that zero. They compare the same amplifier output against fixed fractions of the rail: a 10k / 18.7k / 10k divider. Any error in the amplifier's real centre, or in its input offset, therefore moves the trip in amps and leaves the loop alone. dual.py's "what cancels" list covers the shunt, the amplifier's gain error and the rail, but not these two. d_divider, d_cmp and d_adc are the only terms subtracted, and none of them is the INA240's centre.

Datasheet, INA240 p5, read this session:
- Reference divider accuracy: 0.1 % max at VOUT = |VREF1 - VREF2|/2, over -40 to 125 C. That is 1.65 mV on 1.65 V.
- Input offset: 25 uV max, times a gain of 20, is 0.5 mV.
- Offset drift: 250 nV/C max, so hotter parts are worse still.

The sum in volts, positive side, worst parts:
- The divider tap with three 1 % resistors the wrong way is 3.3 x 28.413/38.513 = 2.4346 V. Take off the comparator's 3 mV offset (LM339LV p12): it fires at 2.4316 V.
- The amplifier output at zero current can be as high as 1.65165 + 0.0005 = 1.65215 V.
- The gap between them is 0.7794 V, which at 10 mV per amp is a trip as low as 77.94 A. The lesson has 78.16 A.

The loop side: the comparators see 77.76 A (the lesson's own simulated figure) plus d_adc = 0.075 % x 76 + 1.8 steps x 80.6 mA = 0.202 A, which is 77.96 A. That gives room = 77.94 - 77.96, about -0.02 A, so "76 A held, parts at their worst" fails. The rounding in the README's 77.76 A changes this by under 5 mA, so the sign cannot flip.

The other point, that the converter's non-linearity (INL) of up to 1.3 steps (ADS7038 p5) can fall in opposite directions at the zero reading and at the 76 A reading, is correct in principle: 2.6 steps, a further 0.105 A, giving room of about -0.12 A. It is second-order, and the verdict does not depend on it.

The other figures check out: trip by the printed values 79.73 A, divider 1.27 A, comparator 0.30 A, converter gain 57 mA. With these corrections the 70 A case still passes with about 5.97 A of room. 0.1 % divider resistors give 79.30 - 0.215 = 79.09 A, which still leaves about 1.1 A at 76 A. DUAL.md's headline "0.20 A with the parts at the edges of their tolerances" should read "none". The lesson's broader conclusion, that 76 A is marginal and 70 A is the usable limit, still holds.

Not covered: noise, the comparators' and latch's delay, and the amplifier's power-supply rejection (PSRR) and reference voltage rejection (RVRR). These are small, and they would only make the room smaller.

The scratch work is in /tmp/claude-1000/s/375823816851/scratchpad/hand/05_motor_plant. One printed column there ("with INA240") has a units slip and should be ignored. The numbers above are the corrected ones.
- **Correct figure:** Trip as low as about 77.94 A (78.16 - 0.165 - 0.05), against 77.96 A seen: room about -0.02 A (FAIL), or about -0.12 A if the converter's non-linearity is counted at both the zero and the 76 A reading. The 70 A case keeps about 5.97 A of room.

### 05_motor_plant: Part 4: what the comparators see on the slow filter setting (also part 2's doubled-gain notes)

- **Lesson's hand figure:** No hand figure. The simulation gives 76.01 A, with the comparators modelled on the same switchable 1 k / 16 nF filter as the converter. The docstring says 'the same filtered signal goes to six comparators'.
- **Lesson's simulation:** -
- **Independent figure:** On the board as now drawn, the comparators read their own fixed 1 kOhm / 1 nF filter from each amplifier output: M<n>_TRIP_x, circuit.py lines 1235-1236 and the audit note near line 337, findings 16 / 28 / 31. On the slow setting they therefore see the current through about 1.4 us of lag, as on the fast setting. With the smooth inverter that is about the true peak, roughly 76.0 A. With switching it would be the same 77.75 A as part 5, not a slow-filtered value.
- **Why they differ:** dual.py's Chain feeds the comparators x[2], the converter's filter, so its comparator model predates the 2026-12-10 rewiring in circuit.py.
- **Does it matter:** The PASS does not change; the verdicts stay the same (no trip at 76 A paced, trips with doubled gains). The model and its text are out of date with circuit.py, and part 4's 'comparators see' figure and the slow-setting overshoot notes (98 A) describe the old wiring.
- **Third check (high confidence):** I did the third derivation from the wiring itself, reading files only. I ran no lesson script or simulator.

1. **The board as now drawn.** In board/dual/circuit.py, `audit_fixes()` (lines 1233-1236) adds a 1 kohm resistor from M<n>_SO_x to M<n>_TRIP_x and a 1 nF C0G capacitor to ground, one pair per phase. Both LM339LV parts (lines 347-351) take IN1/IN2/IN3/IN4 from M<n>_TRIP_A, TRIP_B and TRIP_C. They do not read CURR_x. The audit note at lines 329-333 (findings 16, 28, 31; decision 41) says the same and gives the reason: on the 16 nF setting the trip was 11 us late, and "THE TRIP'S SPEED MUST NOT DEPEND ON ANY SETTING OF THE FPGA". The 15 nF switched capacitor (line 234) sits only on the converter's CURR_x/CF_x net.

2. **What the lesson models.** In sim/05_motor_plant/dual.py, `Chain.advance` puts the comparators' top and bottom on `self.x[2]`. That is the output of the second stage, whose time constant is the `tau` passed in. Part 4 calls `loop(..., tau=TAU_SLOW)`, so the comparators are modelled behind 1 k x 16 nF = 16 us. The docstring (line 21, "the same filtered signal goes to six comparators") and the Chain docstring describe the wiring before the audit. dual.py and DUAL.md (13:54) do not mention the fixed trip filter anywhere.

3. **Third calculation.** On either setting, the comparators see the winding current after the INA240 (400 kHz, about 0.4 us) and the fixed 1 us filter, about 1.4 us of lag in total. Effects:
   - **Paced, slow setting, smooth inverter:** overshoot is 0.0 %, so the comparators see about the true peak, about 76.0 A. The lesson's 76.01 A is numerically right but for the wrong reason. The PASS stands.
   - **Doubled gains, slow setting, not paced:** the true current goes 32.6 % past, 76 x 1.326 = 100.8 A. A 1.4 us lag barely shaves a slow overshoot, so the comparators would see about 100.7 A, not the 98 A in DUAL.md, which is a 16 us-filtered view. It still trips, so the verdict does not change.
   - **Fast setting, doubled gains (87 A):** unaffected, because that filter is already 1 k / 1 nF.
   - **With switching on the slow setting:** the comparators would see the same ripple-rounded peak as part 5. DUAL.md prints 77.76 A (the other calculation quoted 77.75 A), not a slow-filtered value.

The other calculation ("mine") is therefore right. The lesson's comparator model, its docstring line, part 4's "comparators see" figure and the 98 A in DUAL.md describe the old wiring. Every PASS and trip/no-trip verdict is unchanged. The fix is to give Chain a separate comparator stage with tau = 1 k x 1 nF fed from the amplifier stage, and to reword dual.py line 21 and DUAL.md part 4.
- **Correct figure:** Slow setting, paced: the comparators see about 76.0 A through their own fixed 1 k / 1 nF filter (about 1.4 us of lag with the amplifier), not a 16 us-filtered value. Doubled gains, slow setting, not paced: about 100.8 A seen (76 x 1.326), not 98 A; it still trips. With switching, the same about 77.76 A as part 5.

### 05_motor_plant: Part 2: steady current, 76 A paced (and part 5's average)

- **Lesson's hand figure:** 75.944 A. The simulation gives 75.988 A, and the 44 mA gap is not explained.
- **Lesson's simulation:** -
- **Independent figure:** 75.984 A. The gain shift is 76 x V_AVDD / 3.3 = 75.944 A, with V_AVDD = 3.3 - 2.2 x 2 x 550 uA = 3.29758 V. On top of that the zero reading is rounded: 1.65 / 3.29758 x 4096 = 2049.503 codes, which the converter reports as 2050. That is 0.497 code x 80.5 mA = +40 mA held. Left over: 4 mA.
- **Why they differ:** The hand sum leaves out the rounding of the FPGA's zero reading. The rounding sits on a knife edge, 0.003 code from flipping. At the typical IAVDD of 455 uA the centre is 2049.24 codes, the zero reads 2049, and the bias becomes -19 mA.
- **Does it matter:** No PASS/FAIL change; the gap is within one step. It answers the project rule 'explain any remaining gap', and shows that the simulated 44 mA depends on the assumed IAVDD.
- **Third check (high confidence):** Third derivation, worked through the code path in sim/05_motor_plant/dual.py.

(1) Where the zero comes from. Chain.__init__ starts every filter state at V_CENTRE = 1.65 V. loop() then sets zero = chain.codes() before any current flows. codes() rounds v / avdd x 4096, with avdd = V_AVDD = 3.3 - 2.2 x 2 x 550e-6 = 3.29758 V. The 550 uA is the ADS7038 maximum (ads7038.pdf p6: IAVDD 455 typical, 550 max, full throughput). So the stored zero is round(2049.503) = 2050 on both converters. Nothing in the lesson accounts for the 0.497-code difference between that stored zero and the true centre.

(2) How the reading is used. Each channel's reading is (code - 2050) x STEP, with STEP = 3.3 / 4096 / 0.01 = 80.566 mA. Before rounding, each reading is therefore the true current x 3.3 / V_AVDD, minus 0.497 x 80.566 = 40.04 mA. Phase c is formed as -a - b, so the error in abc is (-40, -40, +80) mA. The rotor is locked where q lies along winding A. Projecting onto that axis, (2/3)(a - b/2 - c/2), leaves q read 40.04 mA low. (The d part is corrected by the d loop and adds nothing along A.) The integrator makes the measured q equal 76 A, so the true current is I = (76 + 0.04004) x 3.29758 / 3.3 = 75.984 A.

(3) Cross-check on the run without the zero reading (zero = 2048, which needs no rounding). It gives (76 - 1.503 x 80.566 mA) x V_AVDD / 3.3 = 75.823 A. That matches the lesson's own hand figure, and the simulation's 75.831 A to 8 mA. The method that is right where no rounding is involved also gives 75.984 A for the zeroed run.

Result: the lesson's 75.944 A leaves out the rounded zero, and that explains 40 of the 44 mA. The remaining 4 mA is the same size as the 8 mA residual in the unzeroed run; a likely cause, not tested, is the quantised limit cycle of the integrator. Three statements in DUAL.md are therefore wrong:
- "the loop holds 76 A, 56 mA low". With the zero reading, the model holds about 12 mA low.
- "settles a further 121 mA low". Against the zeroed run, the simulated gap is 157 mA.
- "the 44 mA gap" is left unexplained, which goes against the project's "explain any remaining gap" rule.

No PASS/FAIL changes, because every gap is under one step (80.6 mA).

The knife edge is real. 2049.503 is 0.003 code above the .5 boundary. At the typical 455 uA, V_AVDD = 3.297998 V and the centre is 2049.243, so the zero reads 2049. The bias then reverses (+19.6 mA on the reading) and the hand figure becomes 75.934 A. The simulated 44 mA therefore depends on the assumed IAVDD.

Part 5: the same correction applies. The 31 mA left over may come from the 3 ms run not having settled, or from the mid-period reading versus the true average under dead time; neither is proven.

Arithmetic only; nothing was run. Workings are in /tmp/claude-1000/s/375823816851/scratchpad/hand/05_motor_plant/ (a python one-liner, not saved).
- **Correct figure:** 75.984 A in part 2 (the simulation gives 75.988 A, so 4 mA is left over). The part 4 slow-filter figure is the same. Part 5's hand figure should also become 75.984 A. Its simulation gives 75.953 A, a 31 mA gap, still within one step.

### 06_heat_path: README/run.py: 60 A held still, 'one MOSFET takes it all' bound (110 °C), and the claim that 60 A never passes 125 °C on a 50 °C frame

- **Lesson's hand figure:** 16.0 W, so 110 °C (run.py heat_still = I² × Ron × share, with no switching term). The simulation gives the same, so the check passes.
- **Lesson's simulation:** -
- **Independent figure:** Held still the bridge is still switching at 20 kHz. With run.py's own gate model (Qgd 23 nC / 0.3 A = 76.7 ns per edge), one leg's switching heat is 0.5 × 50.4 V × 60 A × 2 × 76.7 ns × 20 kHz = 4.64 W, and all of it is in the hard-switched MOSFET. So a MOSFET's heat is share × 16.04 + 4.64 W. Share 1 with that switching heat kept (dual.py's own convention): 20.7 W, 50 + 20.7 × 3.739 = 127 °C. The steady temperature reaches 125 °C at a share of about 0.96. Only a literal duty of 1, with no switching at all, gives 110 °C.
- **Why they differ:** Formula. run.py's heat_still has no switching term, although run.py's heat_turning does have one. README 'does not cover' says only 'part of the switching heat'. In fact none is counted when held still. dual.py corrects this: it keeps the switching heat at a share of 1 and gets 120 °C at 60 A with 1 A / 2 A gate drive.
- **Does it matter:** Yes for the README's headline. With its own assumption of 0.3 A gate drive, the single-channel claim 'never past 125 °C' fails near a share of 1 (127 °C), so the 110 °C 'bound' is not a bound. It does not change the two-channel result: there the gate driver stays at its reset values (1 A / 2 A), and dual.py already counts the switching heat (60 A one-takes-all, 120 °C, PASS). DUAL.md part 5 shows that 0.3 A would make 60 A held still with this motor 120 °C and 76 A 150 °C. The README text should say that held-still switching heat is left out, or be marked as superseded by DUAL.md.
- **Third check (medium confidence):** Third derivation: from the physics of a centred PWM leg held still, using dual.py's model of how a leg shares the heat. Nothing was run except one line of python arithmetic in /tmp/claude-1000/s/375823816851/scratchpad/hand/06_heat_path.

1. Code: in /home/elliot/Projects/fpga-motor-controller-board/sim/06_heat_path/run.py, line 139, heat_still = amps^2 x R_ON_25 x 1.65 x share. It has no switching term. heat_turning (line 131) does have one: 0.5 x V x I x 2 x (Q_GD / I_GATE) x F_PWM. The constants come from run.py's own lines 47-64: Q_GD 23 nC, cited to datasheet page 4 table 6; I_GATE 0.3 A, a placeholder; F_PWM 20 kHz. Every held-still figure in run.py, the "shared" case included, therefore counts no switching heat at all.

2. Physics: held still, the phase current is DC, but the bridge keeps switching at 20 kHz whenever the leg's duty is strictly between 0 and 1. For a sourcing leg, the high side is the hard-switched device and takes all of the edge loss: 0.5 x 50.4 V x 60 A x 2 x 76.7 ns x 20 kHz = 4.64 W. It also conducts for the duty share: share x 60^2 x 2.7 mOhm x 1.65 = share x 16.04 W.

3. Which shares can happen: dual.py's still_share (FPGA min-max centring) gives share = 0.5 + 0.75 x I x R_loop / V. At 60 A and 50.4 V the share runs continuously from 0.5 up to 1 as the winding loop resistance rises to 0.56 ohm, and switching continues the whole way until exactly 1. The worst case is therefore the limit as the share approaches 1 from below: 16.04 + 4.64 = 20.67 W, giving 50 + 20.67 x 3.739 = 127.3 C. 125 C is reached at a share of 0.962. At a share of 0.5 ("shared by the pair") it is 12.66 W and 97 C, not the README's 80 C. Only a leg clamped at exactly a duty of 1, with no edges, gives the README's 16.0 W and 110 C.

4. The project's own later code agrees: dual.py keeps switching heat at a share of 1 ("duty 1, with its switching heat kept", line 443). DUAL.md says the lesson's 80 and 110 C "are higher here because of the heat now counted", and that at 0.3 A gate drive 60 A reaches 120 C even at a share of 0.55.

Verdict: the lesson's 110 C is correct arithmetic for a literal duty of 1, and its sim-vs-hand check passes, because both sides use the same formula. But the README presents it as the worst case ("the worst case keeps 15 C below our limit"; "60 A never passes 125 C, however long it lasts"). Under the lesson's own 0.3 A assumption that is not a bound: about 127 C is approached. Its "does not cover" note says only "part of the switching heat" is left out, when for held-still cases none of it is counted. The excess is small (2 C over the limit), it depends on a placeholder gate current and on a high-resistance motor (about 0.5 ohm of loop), and it does not change the two-channel result, where dual.py already counts the switching heat. Hence medium confidence rather than high. The fix is documentation: say that held-still cases omit switching heat (about 4.6 W at 60 A and 0.3 A), or mark the single-channel headline as superseded by DUAL.md.
- **Correct figure:** 60 A held still, worst case with run.py's own 0.3 A gate model: conduction share x 16.04 W + 4.64 W of switching in the hard-switched MOSFET. That tends to 20.7 W, 127 C (50 + 20.67 x 3.739) as the share approaches 1, and reaches 125 C at a share of 0.962. The "shared" case is 12.66 W, 97 C, not 80 C. Only a leg clamped at a duty of exactly 1, with no switching at all, gives 16.0 W, 110 C.

### 06_heat_path: README/run.py: 60 A held still, shared by the pair (80 °C)

- **Lesson's hand figure:** 8.0 W, so 80 °C
- **Lesson's simulation:** -
- **Independent figure:** 8.02 W conduction + 4.64 W switching (0.3 A gate drive, Qgd only) = 12.66 W, so 50 + 12.66 × 3.739 = 97 °C
- **Why they differ:** Same missing switching term as above (run.py heat_still)
- **Does it matter:** No change to PASS/FAIL (still under 125 °C), but the 17 °C of margin the README reports is overstated. DUAL.md's 92 °C (share 0.539, 1 A / 2 A gate drive, all heat counted) is the figure that applies to the current board.
- **Third check (medium confidence):** I read the lesson's code and README and did a third calculation by hand. I ran no lesson scripts, only one line of arithmetic in /tmp/claude-1000/s/375823816851/scratchpad/hand/06_heat_path.

1. What run.py does. In /home/elliot/Projects/fpga-motor-controller-board/sim/06_heat_path/run.py, `heat_still(amps, share)` returns only `amps**2 * R_ON_25 * R_ON_HOT * share`. At 60 A with share 0.5 that is 60² x 2.7e-3 x 1.65 x 0.5 = 8.019 W, so the junction sits at 50 + 8.019 x 3.739 = 79.98 °C. That matches the README's "8.0 W" and "80 °C", so the lesson's arithmetic is right. What it leaves out is the switching heat.

2. A third way, from what happens in one PWM period. "Shared by the pair" with share 0.5 means the leg switches at a 50 % duty at 20 kHz while the phase current stays a steady 60 A. Two edges happen every period. At each one, one MOSFET has the full current in it while the full battery voltage is across it. That one is the hard-switched MOSFET; its partner only takes over current that is already flowing, and the current's direction decides which is which. With the current held still, the same MOSFET is hard-switched at both edges, every period.
   - Energy per edge: 0.5 x V x I x t.
   - t = Qgd / I_gate = 23 nC / 0.3 A = 76.7 ns.
   - Power: 2 x 0.5 x 50.4 x 60 x 76.7e-9 x 20e3 = 4.64 W.
   - Hottest MOSFET: 8.02 + 4.64 = 12.66 W, so 50 + 12.66 x 3.739 = 97.3 °C.
   This agrees with the second hand calculation, not the lesson's.

3. The lesson's own turning case agrees with this. `heat_turning` applies the same edge formula. It averages the sine (2I/π) and halves the result because the MOSFETs take turns. At 60 A it gives 5.485 W and 70.5 °C, which matches the README's 5.5 W and 71 °C. So the lesson counts switching heat when the motor turns and drops all of it when the motor is held still. Put a steady current into that same formula, with no taking turns, and you get exactly the 4.64 W above.

4. Datasheet. I checked page 4 of docs/datasheets/ipb027n10n5.pdf: Qgd is 23 nC typical and 34 nC maximum (conditions VDD = 50 V, ID = 100 A). The 23 nC used here is the typical value.

5. Why I call the lesson wrong. The README states "Heat in one MOSFET: ... 8.0 W held still and shared" and that it settles at 80 °C. Under "What this does not cover" it says only "Part of the switching heat" is missing. For the held-still cases all of it is missing, about 4.6 W, and that is 17 °C at this operating point. DUAL.md says the same thing indirectly: it calls run.py's count "a little switching" and gives 92 °C as the figure for the current board.

6. What does not change.
   - No PASS or FAIL changes. The checks compare the simulation with the hand value using the same heat on both sides.
   - The headline claim that 60 A never passes 125 °C still holds: 97 °C is under 125 °C.
   - The "one MOSFET takes it all" case (share 1, 110 °C) is unaffected. At 100 % duty that MOSFET never switches, so it has no switching heat. The README's "worst case keeps 15 °C below our limit" refers to that case and still stands.
   - The fix is to the stated 80 °C shared figure and to the "Part of the switching heat" wording.

7. Why my confidence is medium. run.py's docstring calls heat_still "thermal.py's figure". That suggests leaving switching out was a deliberate choice, made so the copied figures still match thermal.py. That would make it a scope choice rather than a mistake in the sums. But the README presents 8.0 W and 80 °C as the heat and temperature of the real part, without that caveat, and those figures are understated.
- **Correct figure:** About 12.7 W in the hottest (hard-switched) MOSFET: 8.02 W conduction plus 4.64 W switching. That gives 50 + 12.66 x 3.739 = 97 °C, not 80 °C. These use the lesson's own assumptions: 0.3 A gate drive, Qgd only, 20 kHz, 50.4 V, R_on 2.7 mΩ x 1.65. The 92 °C in DUAL.md uses different assumptions (share 0.539, 1 A / 2 A drive, diode and stored charge counted) and is the figure for the current board.

### 08_dead_time_and_overcurrent: Dead-time rule: FPGA's 417 ns >= twice the time for the off-going gate to stop conducting (proposed words, IDRIVEN 300 mA)

- **Lesson's hand figure:** t_tail = Qgs / IDRIVEN = 37 nC / 0.3 A = 123 ns, so 2x = 247 ns, PASS (as built 37 ns). The simulation does not check this rule.
- **Lesson's simulation:** -
- **Independent figure:** Here the gate has to go from full (11 V) down to below threshold. If the turn-off is hard (current flowing into the bridge, which the lesson only treats by symmetry), it crosses the Miller plateau. Charge = Qg(11 V) max 151 nC - Qg(th) 24 nC = 127 nC, and 127 nC / 0.3 A = 423 ns; 2x = 846 ns > 417 ns, so FAIL. If the turn-off is soft (Vds about 0, no plateau): 8 V x 9.6 nF (the slope after the plateau, (112-60)/5.4) = 77 nC typical, 96 nC maximum, giving 257 to 319 ns; 2x = 514 to 638 ns, still FAIL. As built (2 A): 63 ns, 2x = 127 ns, PASS.
- **Why they differ:** Wrong quantity in the rule (carried over from run.py lines 161 and 171). Qgs is the charge put IN to carry 100 A, not the charge to take OUT of a full gate before it stops conducting. dual.py's own note (t_th = (QG_FULL_MAX - QGTH)/i_n = 417 ns) and DUAL.md finding 4 ('covered once, not twice') already contradict the PASS in the results table.
- **Does it matter:** Yes. With the proposed words this counted rule turns from PASS to FAIL. The proposed setting then depends on the driver's VGS handshake (DRV p36) and its own dead time, which DUAL.md calls unverified. The table should not show a PASS here.
- **Third check (high confidence):** I settled this by working out where the gate actually is after the lesson's charge has been removed. I ran no simulation; this is datasheet arithmetic only. Datasheet figures are from IPB027N10N5 p4 tables 5 and 6: Qgs 37 nC, Qgd 23/34 nC, Qsw 36 nC, Qg 112 typ / 139 max nC (0 to 10 V, 50 V, 100 A), plateau 4.6 V, Ciss max 10.3 nF.

(1) Qg(th) can be read from the table without the lesson's straight-line reading of the diagram. Qsw = Qgs - Qg(th) + Qgd, so Qg(th) = 37 + 23 - 36 = 24 nC. This matches the lesson's 24 nC.

(2) Above the plateau the gate stores (112 - 60) / 5.4 = 9.63 nF. That puts a full 11 V gate at 121.6 nC typical. dual.py's maximum is 139 + 10.3 = 149.3 nC.

(3) The lesson's rule removes Qgs = 37 nC from that full gate. That leaves 84.6 nC, which is Vgs = 4.6 + (84.6 - 60) / 9.63 = 7.2 V. The MOSFET is still fully on. So Qgs / IDRIVEN (123 ns) is not the time for the off-going MOSFET to stop conducting. Qgs is the charge put in from 0 V to carry 100 A, not the charge taken out of an 11 V gate.

The right quantity is (Q(11 V) - Qg(th)) / IDRIVEN. At 300 mA every way of counting it gives more than half of 417 ns:
- hard turn-off, maximum charge: 125.3 nC, 418 ns
- hard turn-off, typical: 97.6 nC, 325 ns
- soft turn-off, no plateau: 8 V x 9.63 nF = 77 nC, 257 ns
- the lesson's own model capacitance (CG about 8.33 nF x 8 V, the t_off line in dual.py): 222 ns

Twice these is 444 to 835 ns, all over the FPGA's 417 ns, so the rule FAILS with the proposed words. As built (2 A) it is 63 ns, twice is 125 ns, and it PASSES.

The lesson's own files agree with this. dual.py's note computes t_th = (QG_FULL_MAX - QGTH) / i_n = 417 ns, and DUAL.md finding 4 says "covered once, not twice". The PASS in the DUAL.md results table ("417 ns >= 247 ns") comes from the wrong quantity, carried over from run.py lines 161 and 171. The same error is in README.md lines 50 and 272, which say the driver's 400 ns dead time is more than twice a 123 ns "time to empty the gate".

The other calculation ("mine") is right in substance. Its 151 nC should be 149.3 nC (418 ns, not 423 ns); this does not change the verdict.

Not covered: nothing is measured. Whether the driver's VGS handshake (DRV p36) makes this safe in practice is unverified, as DUAL.md says.
- **Correct figure:** Time for the off-going gate to fall below threshold at IDRIVEN 300 mA: about 418 ns at maximum charge ((149.3 - 24) nC / 0.3 A), 325 ns typical for a hard turn-off, 257 ns for a soft one. Twice is 514 to 835 ns, over the FPGA's 417 ns, so FAIL with the proposed words. As built (2 A): 63 ns, twice is 125 ns, PASS. The lesson's 123 ns (Qgs / IDRIVEN) is the wrong quantity.

### 08_dead_time_and_overcurrent: Phase-node rise time (gate-drain charge / IDRIVEP) at 60.3 V and at 36 V

- **Lesson's hand figure:** t = (Qgd/50 V) x swing / IDRIVEP, treating Cgd as a constant 460 pF: 28.2 ns (1 A, 60.3 V), 93.9 ns (0.3 A, 60.3 V), 56.6 ns (0.3 A, 36 V). The simulation agrees within 1 %.
- **Lesson's simulation:** -
- **Independent figure:** Plateau lengths read from diagram 14 at 20, 50 and 80 V: about 18, 22 to 23 and 23 to 24 nC. So Qgd barely grows above 50 V (Crss is 53 pF at 50 V and about 40 pF at 80 V, diagram 11). Qgd at 61.2 V is about 23.4 nC, giving 23.4 ns (1 A) and 78 ns (0.3 A): -17 % against the lesson. Qgd at 36.9 V is about 21.3 nC, giving 71 ns (0.3 A): +25 %. At 50.4 V the two agree (-2.4 %).
- **Why they differ:** Formula: Qgd is assumed to scale linearly with voltage (constant Cgd). The real Crss is strongly nonlinear, and most of Qgd is gathered below 20 V. The simulation uses the same constant capacitor, so it agrees with the hand figure only because both share the assumption.
- **Does it matter:** No PASS/FAIL changes; this is a comparison of the simulation with the hand figure. Beyond the stated tolerances (10 % for the 1 A cases, 5 % for 0.3 A): the 60.3 V edges are faster than stated, the 36 V edge slower, and the V/ns and bump figures based on them move a little. In dual.py the printed edge note (Qgd/IDRIVEP, the same at every voltage) and the simulation model disagree with each other.
- **Third check (medium confidence):** The third method was to integrate the Crss curve itself (IPB027N10N5 Rev 2.4, page 8, diagram 11). I read it at 17 points: 1792 pF at 0 V, 527 at 10, 292 at 20, 148 at 30, 74.6 at 40, 52.3 at 50 (table 5 on page 4 gives 53, so the reading is good), 43 at 60 and 37 at 80. I interpolated log-linearly between them. The charge from 0 V up to each swing comes to 15.3 nC at 36.9 V, 16.1 at 50 V, 16.2 at 51.3 V and 16.7 at 61.2 V.

The raw integral is about 7 nC below table 6's 23 nC. That gap fits the plateau's last 4.6 V, where VDG goes negative and Cgd is large. So I scaled the integral so that 50 V gives 23 nC. That gives:
- 23.7 ns at 1 A and 60.3 V (-15.8 % against the lesson)
- 79.2 ns at 0.3 A and 60.3 V (-15.7 %)
- 72.5 ns at 0.3 A and 36 V (+28 %)
- 23.1 and 77.0 ns at 50.4 V (-2 %)

This agrees with the plateau-length estimate to within a few percent. I also zoomed diagram 14 (page 9) myself. The plateau starts at about 37 nC and ends at about 55 nC for 20 V, and at about 59.5 to 60 nC for both 50 V and 80 V. So Qgd is about 18 nC at 20 V and about 23 nC at both 50 and 80 V. If Qgd grew in proportion to voltage, the 20 V figure would be 9.2 nC. So two separate datasheet diagrams show that Qgd almost stops growing above about 40 V.

The lesson's t = (Qgd/50 V) x swing / IDRIVEP is in run.py and dual.py (CGD = QGD / 50.0; t_slew = CGD * swing / i_p). It assumes a constant 460 pF, so the result grows in proportion to the bus voltage. The simulation uses the same constant capacitor. So its 1 % agreement only shows the arithmetic is right, not the physics. DUAL.md says the simulation "does not check the datasheet". The README's limits list "Capacitances that change with voltage", but DUAL.md's "What this does not cover" does not list it. And DUAL.md's table presents 28.2, 93.9 and 56.6 ns as the rise times.

So the claimed edge figures at 60.3 V and 36 V are outside the lesson's own tolerances (10 % at 1 A, 5 % at 0.3 A). The note dual.py prints is Qgd/IDRIVEP, the same at every voltage (23 ns at 1 A). It is closer to the datasheet than the simulated hand figure, so the two parts of dual.py disagree with each other.

The error is narrow:
- No PASS/FAIL changes.
- The arithmetic and the comparison of simulation with hand figure are internally right.
- The 50.4 V rows are right.
- The bump with the driver not holding (swing x Cgd/CG) is probably not made worse. The gate stays near 0 V there, so VDG does not go negative, and the raw integral (15.3 nC at 36.9 V) is below the model's 17.0 nC.

If the 10-90 % time scaled by 1/0.8 is measured on a real nonlinear Cgd, it would differ even more (about 17.5 ns at 1 A and 60.3 V). The edge is fast at the top of the swing and slow near the bottom. I count that as a separate limit of the metric, not part of this dispute.

Diagram readings are by eye from a 400 dpi render, about +/-5 % on each Crss point. No lesson script or simulator was run, only single-process arithmetic. The work is in /tmp/claude-1000/s/375823816851/scratchpad/hand/08/ (plateau.png, crss.png).
- **Correct figure:** The datasheet supports these rise times, taken as Qgd(V)/IDRIVEP: about 23.5 ns at 1 A and 60.3 V (lesson 28.2), about 78 to 79 ns at 0.3 A and 60.3 V (lesson 93.9), and about 71 to 72 ns at 0.3 A and 36 V (lesson 56.6). That is roughly -16 % at 60.3 V and +25 to +28 % at 36 V. The 50.4 V figures (23.6 and 78.7 ns) stand, within about 2 %.

### 08_dead_time_and_overcurrent: Time with both gates below threshold, proposed words (and the diode heat for that edge, which follows from it)

- **Lesson's hand figure:** gap = 417 - CG x (11 - 3)/0.3 + CG x 3/0.3, with CG = Ciss - Crss + Qgd/50 = 8.33 nF: 417 - 222 + 83 = 278 ns (sim 279). Heat 21.1 uJ (sim 21.3).
- **Lesson's simulation:** -
- **Independent figure:** The low side turns off with Vds about 0 (its current moves to the body diode with no voltage swing), so its gate capacitance is the slope after the plateau: 8.8 to 9.6 nF (diagram 14 curve, or the table's (112-60)/5.4). t_off = 8 V x 8.8 to 9.6 nF / 0.3 A = 234 to 257 ns. t_on to 3 V = 24.1 nC / 0.3 A = 80 ns. Gap = 240 to 263 ns (-5 % to -14 %). Heat = 0.913 V x 76 A x (gap + 2/3 x 39 ns) = 18.5 to 20.1 uJ (-5 % to -12 %). As built the gap is 404 ns against 408, which agrees.
- **Why they differ:** Value: the model uses the gate capacitance measured at Vds = 50 V, where Cgd is small, for a gate discharging at Vds about 0, where Cgd is large. The simulation shares the model, so it cannot catch this.
- **Does it matter:** Beyond the 5 % tolerance on gap and heat for the proposed cases. No PASS/FAIL changes: the gap stays positive, so there is still no shoot-through, and the diode heat is a little lower. The pessimistic 1.17 W dead-time loss (full 417 ns) still stands as an upper bound.
- **Third check (medium confidence):** The lesson's 278 ns gap and 21.1 uJ heat are a faithful hand calculation of its own model, and its simulation agrees with them (279 ns, 21.3 uJ). But the model uses the wrong gate capacitance for the low-side MOSFET as it turns off, so neither figure describes the datasheet part. The gap comes out about 10 to 14 % too long and the heat about 10 to 12 % too high. Both are outside the stated 5 % tolerances.

Why the capacitance is wrong: in this case current leaves the phase node, so the low side is carrying current backwards through itself. When its gate is turned off, that current just moves to its body diode. Its drain-source voltage only goes from about -0.2 V to about -0.9 V, so it stays near 0 V the whole time (dual.py line 335 says so itself: "no voltage swing"). Yet the model's gate capacitance, CG = Ciss - Crss + Qgd/50 V = 8.33 nF, uses figures measured at 50 V across the part. There the gate-drain capacitance is small (Crss 53 pF at 50 V, FET p4 table 5).

Third derivation, using the datasheet's capacitance curve rather than the gate-charge figures the two earlier calculations used. FET p8, diagram 11: at 0 V drain-source, Ciss is about 9.5 nF and Crss about 1.8 nF, against 7.92 nF and 53 pF at 50 V. Two other readings give the same size:
(a) the table's charge after the plateau, (112 - 60) nC / 5.4 V = 9.63 nF (p4 table 6);
(b) the slope of the 50 V curve in diagram 14 (p9), read as about (108 - 59) nC / 5.4 V, which is roughly 9.3 nF.
All three give 9.3 to 9.6 nF, not 8.33.

The charge to threshold also comes straight from the table: Qgs + Qgd - Qsw = 37 + 23 - 36 = 24 nC (p4 table 6, defined on p9). That matches the lesson's 24.1 nC. So the high side reaches threshold in 24 nC / 0.3 A = 80 ns, where the model's CG gives 83 ns.

With C = 9.3 to 9.6 nF:
- low side falls from 11 V to 3 V in 248 to 257 ns (the model says 222 ns);
- gap = 417 - (248 to 257) + 80 = 240 to 249 ns, against the lesson's 278 (-10 % to -14 %);
- heat = 0.913 V x 76 A x (gap + 2/3 x 39 ns) = 18.5 to 19.1 uJ, against 21.1 (-10 % to -12 %).
This matches the second calculation ("mine", 240 to 263 ns and 18.5 to 20.1 uJ) at its tighter end. The simulation shares the model's capacitors, so it cannot catch this.

What it changes: no PASS or FAIL result. The gap stays well above zero, so there is still no shoot-through, and the diode heat is a little lower. The 1.17 W dead-time loss (full 417 ns) still stands as an upper bound. The as-built cases change little, since at 2 A the gate empties quickly.

Limits of this check:
- curve readings are by eye (about ±0.3 nF);
- diagram 11 is measured with 0 V on the gate, while the low side's gate starts at 11 V with the part switched on;
- reverse conduction near -0.9 V has no datasheet curve of its own;
- the driver's 300 mA is taken as constant.
Confidence is medium because of these readings. All three methods still agree that the capacitance is at least 10 % above 8.33 nF.
- **Correct figure:** Gap about 240-250 ns (not 278 ns); diode heat for that edge about 18.5-19.1 uJ (not 21.1 uJ). Basis: the low side's gate capacitance with about 0 V on its drain is 9.3-9.6 nF (FET p8 diagram 11, Ciss about 9.5 nF at 0 V; p4 table 6, (112-60)/5.4 = 9.63 nF). Charge to threshold is 24 nC (Qgs+Qgd-Qsw), so 80 ns at 0.3 A.

### 08_dead_time_and_overcurrent: Bump on an un-held low-side gate at 60.3 V (shown, not counted; it carries the claim 'the driver's hold is what prevents this')

- **Lesson's hand figure:** (60.3 + 0.9) x 460 pF / 8327 pF = 3.38 V, above the typical 3.0 V threshold. The model's low side conducts 5 A.
- **Lesson's simulation:** -
- **Independent figure:** Charge through the low side's Cgd = the integral of Crss from about 0 to 58 V (diagram 11) = about 17 nC, giving 17 / 7.9 nF = 2.2 V. Upper bound using the Qgd from the plateau: 23.4 / 8.0 = 2.9 V. Both are below 3.0 V typical. At 36 V: 15.5 / 7.9 = 1.96 V, close to the lesson's 2.04 V.
- **Why they differ:** The same constant-Cgd assumption (460 pF), against about 50 pF real above 40 V. It overstates the charge put onto the gate at a high bus.
- **Does it matter:** Changes no PASS/FAIL. The '5 A for a moment' result is an artifact of the model, not a datasheet-backed finding. The hold is still needed for a minimum-threshold part (2.2 V cold, lower when hot), so the conclusion survives for a different reason.
- **Third check (high confidence):** I derived the bump a third way from FET diagram 11 on PDF page 8 (Typ. capacitances, VGS = 0). I read Crss myself, point by point on the log axis: about 1780 pF at 0 V, 490 at 10 V, 310 at 20 V, 170 at 30 V, 77 at 40 V, 53 at 50 V and 44 at 60 V. The 53 pF at 50 V matches table 5 on page 4, which confirms the reading. Integrating Crss from 0 V to the bus voltage gives the charge pushed through the low side's Cgd. That is 15.2 nC at 36 V, 16.3 nC at 50.4 V and 16.7 nC at 60.3 V. Dividing by the gate's capacitance (Ciss 7.92 nF, or the model's 8.33 nF) gives a bump of 1.9 / 2.05 / 2.1 V, or 1.83 / 1.95 / 2.0 V with the model's figure. This was single-process arithmetic in the scratchpad; no simulation was run.

The lesson's figure comes from dual.py, lines 168 and 360. It uses CGD = QGD / 50 V = 460 pF as a constant, so at 60.3 V it puts (60.3 + 0.9) x 460 pF = 28.2 nC onto the gate. The datasheet's own typical Qgd is 23 nC (table 6, page 4, VDD = 50 V), and that is already an upper bound. It is measured with the gate at the 4.6 V plateau, so it includes the region of large Cgd where the channel is on, which an off gate never sees. Adding about 10 V more at about 45 pF gives about 23.5 nC, or 2.9 V at most. The model's 28 nC is above even that bound, so 3.38 V is clearly an overstatement.

At 36 V the constant capacitance happens to match the curve well (17.0 nC in the model against 15.2 nC from the curve). That is why the compared case, 2.03 / 2.04 V, still sits close to my 1.9 to 2.0 V.

The lesson's arithmetic is correct for its model, and the line is marked 'shown, not counted'. But DUAL.md (lines 120 to 122) and the INFO line in dual.py present it as a physical finding: 'above the typical 3.0 V threshold', with the low side conducting 5 A. The datasheet does not support that.

No PASS/FAIL changes. The conclusion that the hold is needed survives for a different reason. A part at the minimum threshold, 2.2 V cold (table 4), sits only about 0.1 to 0.2 V above a 2.0 to 2.1 V bump. When warm, its threshold falls below the bump (diagram 10 and the lesson's 175 °C scaling to 1.06 V).

What this check does not cover: Crss with the drain slightly negative (the phase node starts at -0.9 V), the max Crss (93 pF at 50 V), the max Qgd (34 nC), and the rise of the gate during the edge reducing VDG slightly. The first two would raise the figure a little; the last lowers it slightly. Typical-curve reading by eye is good to about 10 %.

Files: /home/elliot/Projects/fpga-motor-controller-board/sim/08_dead_time_and_overcurrent/DUAL.md, /home/elliot/Projects/fpga-motor-controller-board/sim/08_dead_time_and_overcurrent/dual.py, /home/elliot/Projects/fpga-motor-controller-board/docs/datasheets/ipb027n10n5.pdf (p4 tables 4 to 6, p8 diagrams 10 and 11).
- **Correct figure:** About 2.0 to 2.1 V on a typical part at 60.3 V: roughly 16.7 nC from the Crss curve divided by about 8.0 to 8.3 nF. The upper bound from the 23 nC typical Qgd is about 2.9 V. Both are below the typical 3.0 V threshold, so the 3.38 V figure and the '5 A for a moment' are artifacts of the model.

### 09_bus_capacitors: Capacitor ripple rating 2.98 A, 15 mOhm, 80 V: is it verified? (The status only; the number agrees)

- **Lesson's hand figure:** 2.98 A = 3.5 A x 0.85. DUAL.md 'What this does not cover' and the dual.py docstring say the catalogue timed out, no copy is in docs/datasheets, and the figures are UNVERIFIED in this run.
- **Lesson's simulation:** -
- **Independent figure:** 2.975 A = 3500 mA x 0.85. docs/datasheets/panasonic_zsu.pdf p2 (footer dated 11-May-26): the EEHZS1K101UP row reads 3500 mA rms at 100 kHz and 125 C, ESR 15 mOhm, 80 V, size G16. The frequency correction table on the same page gives 0.85 for 20-30 kHz and for 30-50 kHz.
- **Why they differ:** The value is right, but the lesson's text is out of date. The datasheet is now in docs/datasheets, and board/datasheet-log.md lines 1707-1708 already close this item ('read in panasonic_zsu.pdf p2'). DUAL.md's 'Changes proposed' bullet to fetch the catalogue, its 'not re-read' caveat, and the dual.py docstring and comment 'figures as lesson 09 cites them; not re-read' still say otherwise.
- **Does it matter:** No PASS/FAIL changes and no design choice changes: every figure agrees. It is a documentation fix. The 'unverified' caveat in DUAL.md and dual.py can now cite panasonic_zsu.pdf p2. The 1 uF left of the 2.2 uF ceramic at 50 V and its 35 mOhm are still read by eye and were not re-checked here. They carry under 0.1 A at 40 kHz, so they do not move any verdict.
- **Third check (high confidence):** I ran no simulations. For the third derivation I read the datasheet text directly with pdftotext on page 2 of docs/datasheets/panasonic_zsu.pdf.

**What the datasheet says**
- Line 47 is the row for EEHZS1K101UP: 80 V, 100 uF, 10.0 x 16.5 mm, size G16, ripple 3500 / 2400 mA, ESR 15 mOhm, tan delta 0.08.
- Footnote *1 says the ripple figure is at 100 kHz and 125 or 135 C. Footnote *2 says the ESR is at 100 kHz and 20 C.
- The frequency correction table, for 100 uF and larger, gives 0.85 for 20 <= f < 30 kHz and 0.85 for 30 <= f < 50 kHz. The lesson's 40 kHz case therefore gets 0.85 as well.
- 3.5 A x 0.85 = 2.975 A. Every figure the lesson uses (3.5 A, 0.85, 15 mOhm, 80 V) matches.

**Why the lesson is wrong on status**
The lesson's status text is factually out of date, so on the question asked ("is it verified?") the lesson is wrong:
- sim/09_bus_capacitors/dual.py lines 19-21 say "no copy is in docs/datasheets" and "UNVERIFIED".
- Line 74's comment, the print on line 387 and the plot label on line 468 all say "not re-read".
- DUAL.md lines 146-149 say "The capacitor's figures were not re-read ... no copy is in docs/datasheets ... unverified". The bullet at line 141 still proposes keeping the catalogue in docs/datasheets.

The PDF does exist in docs/datasheets (alongside panasonic_hybrid_catalog_2026.5.pdf). board/datasheet-log.md already closes the item: "Read since; closed 2026-12-10: the 2.98 A ripple figure is 3,500 mA x 0.85, both read in panasonic_zsu.pdf p2".

**What this does and does not change**
- No number, no PASS/FAIL result and no design choice changes. Only the documentation is wrong.
- The fix is to cite panasonic_zsu.pdf p2 in place of the "unverified / not re-read" caveat in dual.py and DUAL.md.
- Not checked here: the derated figures for the ceramic capacitor (2.2 uF at 50 V, its 35 mOhm), and the catalogue page numbers 41-42 that the first lesson cites.
- **Correct figure:** 2.975 A (shown as 2.98 A) = 3,500 mA x 0.85, now VERIFIED in docs/datasheets/panasonic_zsu.pdf p2 (footer 11-May-26). The EEHZS1K101UP row gives 80 V, 100 uF, G16, 3500 mA rms ripple at 100 kHz / 125 C (2400 at 135 C), and ESR 15 mOhm at 100 kHz / 20 C. For 100 uF and larger, the correction factor is 0.85 for 20-30 kHz and also 0.85 for 30-50 kHz.

### 10_current_sensing: Hardware trip level, and the chain's scale (range, amps per count). The board's 3.3 V rail is not 3.3 V.

- **Lesson's hand figure:** +/-79.73 A trip; 80.57 mA per count; range +145 / -160 A. dual.py line 133 fixes VS = 3.3.
- **Lesson's simulation:** -
- **Independent figure:** The rail is 0.6 V x (1 + 453k/100k) = 3.318 V (circuit.py line 828, TLV62569 p4/p9; sim/17 reads 3.318 V). The trip comes from a divider on the rail and the amplifier's zero is half the rail, so the trip in amps scales with the rail: 3.318 x (28.7/38.7 - 0.5) / (20 x 0.5 mOhm) = 80.16 A, which is +0.55 %. One count = (3.318 - 0.0024) / 4096 / 0.01 = 80.95 mA, +0.47 %. Range +145.9 / -160.9 A.
- **Why they differ:** Wrong input value: the nominal rail is 3.318 V, but the script hard-codes 3.3 V. It already allows for the 2.4 mV AVDD drop, and circuit.py uses 3.318 V for the over-voltage level (60.6 V; DUAL.md still says 60.3 V). The trip check's tolerance is 0.2 %. Against the board's nominal rail the hand figure is 0.55 % off. The simulated figure is the same arithmetic model at 3.3 V, so it still agrees with the hand figure.
- **Does it matter:** No PASS/FAIL in the lesson changes, because hand and simulation share the assumption. The 80 A trip and the 76 A margin still hold (80.2 A trip). It does matter wherever the FPGA turns counts into amps with a fixed 80.57 mA, a 0.5 % gain error the same size as the shunt's 1 %. Both should use 3.318 V, or DUAL.md should say the figures are at exactly 3.3 V. The regulator's own reference tolerance (not read) could be larger than this.
- **Third check (medium confidence):** This is a third derivation, done as a ratio and from the datasheet. I ran no lesson scripts, only one small python arithmetic call.

1) The rail's nominal value. The TLV62569 datasheet (SLVSDG1C) gives the output voltage as VOUT = VFB x (1 + R1/R2) with VFB = 0.6 V (p9, eq. 2; p4 gives VFB = 0.588 / 0.6 / 0.612 V min/typ/max). circuit.py fits 453k over 100k, so the rail is 0.6 x 5.53 = 3.318 V. The sim/17 README reads 3.318 V. circuit.py lines 337-339 already say the rail's real value is 3.318 V and that its "60.3 V" is the same sum at exactly 3.3 V. Lesson 10's dual.py line 133 hard-codes VS = 3.3.

2) The trip scales with the rail. The trip divider (10k / 18.7k / 10k, circuit.py lines 324-326) hangs from +3V3, and the INA240's zero is VS/2. So the trip in amps is VS x (28.7/38.7 - 0.5) / (20 x 0.5 mOhm), which is directly proportional to VS. At 3.300 V that gives 79.73 A, the lesson's figure. At 3.318 V it gives 80.16 A (+0.55 %).

3) The scale. The ADC's reference is the same rail (through R_AVDD) and the amplifier's zero sits at half that rail, so the zero cancels and only the scale changes. One count is VS/4096/(G x R). The lesson's own model (LSB = VS/2^BITS, line 193, which ignores the 2.4 mV drop) gives 81.01 mA at 3.318 V. Including the 2.4 mV AVDD drop gives 80.95 mA. The lesson's 80.57 mA is the figure at 3.3 V only. The range at 3.318 V is +145.9 / -160.9 A, against +145 / -160 A.

So "mine" is right about the nominal: the lesson's quoted trip and scale are figures for a rail of exactly 3.3 V, not for the board's nominal 3.318 V. The error is small and changes no PASS/FAIL, because hand and simulation share VS. The lesson's qualitative claims still hold: the trip is about 80 A, inside the range, with margin over the 76 A the board holds.

Two caveats. First, the regulator's reference tolerance (p4: plus or minus 2 %) alone puts the rail at 3.25 to 3.38 V and the trip at about 78.6 to 81.8 A. That is a larger spread than the 0.55 % nominal error, and neither calculation carries it. Second, "mine" mixes two conventions: its trip ignores the AVDD drop while its count includes it. That makes no material difference.

Verdict: the input value is wrong, a minor nominal error. The fix is to set VS = 3.318 (or derive it from circuit.py), or to state in DUAL.md that the figures are at exactly 3.3 V. The FPGA's fixed amps-per-count should also be checked against both the nominal and the plus or minus 2 % tolerance.
- **Correct figure:** At the nominal 3.318 V rail: trip +/-80.16 A; one count 81.01 mA (lesson's VS/4096 convention), or 80.95 mA with the 2.4 mV AVDD drop; range +145.9 / -160.9 A. With the TLV62569 VFB tolerance of plus or minus 2 % (p4), the trip spans about 78.6 to 81.8 A.

### 10_current_sensing: Hardware trip delay with the slow (16 nF) filter selected

- **Lesson's hand figure:** DUAL.md line 112, and the FINDING text in dual.py's check 2d: 'The hardware trip sees the same filtered signal, so it is 16 us slower too.'
- **Lesson's simulation:** -
- **Independent figure:** Not slower. Since the audit of 2026-12-10, circuit.py (lines 329-333 and 1235-1236) gives each phase's comparators their own fixed 1 kOhm / 1 nF on M<n>_TRIP_x, taken from the amplifier's output. The comparators do not read CURR_x. The trip's lag is about 0.4 + 1.0 = 1.4 us in both filter settings.
- **Why they differ:** The statement is stale. It describes the circuit before the audit fix. It is not a computed figure, so no check catches it.
- **Does it matter:** No PASS/FAIL changes. But a reader making a design choice (whether the slow setting is safe to use) would be misled. DUAL.md line 112 and the finding string in dual.py should be corrected.
- **Third check (high confidence):** The third check was the netlist itself, read in board/dual/circuit.py. I ran no simulations.

(1) Comparator inputs. Both LM339LV parts in channel(), at about lines 347-351, have their inputs on m("TRIP_A"), m("TRIP_B") and m("TRIP_C"), each against OC_HI_REF and OC_LO_REF. No comparator pin is on CURR_x.

(2) Where TRIP_x comes from. audit_fixes(), lines 1235-1236, builds it with R 1k from M<n>_SO_x to M<n>_TRIP_x and C 1 nF C0G from TRIP_x to GND. SO_x is the amplifier's output. There is no switch on that net.

(3) The switched filter. The 16 nF (1 nF fixed plus 15 nF switched in by the filter switch, lines 231-240) sits only on CURR_x. CURR_x goes only to the ADC inputs (lines 293-296).

So the trip's RC delay does not depend on the filter setting. The comment at lines 329-333 says this in so many words, and board/decisions.md line 1336 (decision 41, finding [16]) records the same change: '11 us late instead of 0.7 us'. The schematic also carries the M1_TRIP_A net.

The stale text is in two places. One is the last sentence of the slow-setting FINDING string in sim/10_current_sensing/dual.py, around line 394: 'The hardware trip reads the same filtered signal, so it is {TAU_S*1e6:.0f} us slower too.' The other is DUAL.md, around line 112. Both describe the circuit before the audit.

The 16 us figure itself (1 kOhm x 16 nF) is still right as the ADC reading's lag in the slow setting. Only its link to the trip is wrong. Neither sentence is a computed check, so no PASS/FAIL changes.

The other calculation's exact total of about 1.4 us (0.4 us for the amplifier plus 1.0 us of RC) was not checked here: I did not read the amplifier's or the LM339LV's datasheet timing. The verdict does not depend on it. The trip's delay is set by the fixed 1 us filter (0.7 us to threshold, per decision 41) and is the same in both settings.
- **Correct figure:** The trip is no slower in the slow setting. Its delay is the same in both settings, because the comparators have their own fixed filter: 1 kOhm and 1 nF, a time constant of 1 us. Decision 41 [16] in board/decisions.md gives about 0.7 us to threshold for this fixed filter, against 11 us when the comparators read CURR_x. The '16 us slower' claim should be removed.

### 11_inline_current_sensing: Deepest dip at the trip comparator from two edges of a short pulse (DUAL.md finding 2: 'Two edges of a short pulse together: 8.3 A'), and the figures built on it: '~71 A into the bridge trips' and 'about 65 A turning' as the FPGA-limit option

- **Lesson's hand figure:** No hand figure. 8.3 A is a simulated value from a duty sweep that runs only from 4 % to 96 % (np.linspace(0.04, 0.96, 47)). The only hand figure is the one-edge bound, under 12.4 A.
- **Lesson's simulation:** -
- **Independent figure:** I filtered the lesson's own CM_RISE and CM_FALL tables (INA240 SBOS662C p9, figs 7-21 and 7-22) through 1 kΩ and 1 nF (τ = 1 µs) and added two edges at a gap. One edge gives 7.16 A for a rising edge and 4.79 A for a falling one, which matches the lesson's 7.2 A. For current flowing in, node_high makes the node's high pulse d·T + 417 ns long, so it is never shorter than 0.42 µs. A rising edge followed by a falling edge dips 7.2 A at a 2 µs gap, 8.6 A at 1 µs, 10.6 A at 0.5 µs and 10.9 A at 0.42 µs. A falling then rising pair dips 9.3 A at 1 µs and 11.5 A at 0.42 µs. Duties under 4 % or over 96 % occur at depth 0.92 and above, which includes all of field weakening. Worst plausible dip is about 11 A, not 8.3 A.
- **Why they differ:** The duty grid stops at 4 and 96 %. The pulses that make the deepest dips are cut off by that range, so 8.3 A is the worst value inside the grid, not the worst on the board.
- **Does it matter:** It does not change any PASS or FAIL: the two trip checks with the disturbance already fail. It does change a design choice. The safe current flowing into the bridge drops from 79.73 − 8.3 − 0.3 ≈ 71 A to about 79.73 − 11 − 0.3 ≈ 68 A. The 'lower the FPGA limit' option drops from about 65 A to about 62 A turning (subtracting the same 6.5 A ripple). The 'raise the trip to 24.3 kΩ (±90.5 A)' option still clears, since 76 + 11 + 0.3 = 87.3 A is under 90.5 A. The DUAL.md text '8.3 A' and '76 + 8.3 + 0.3 = 84.6 A' should be re-stated.
- **Third check (high confidence):** I worked it out a third way in the scratchpad (/tmp/claude-1000/s/375823816851/scratchpad/hand/11_trip_dip/h.py). That script is plain arithmetic and runs no simulation. It reads CM_RISE and CM_FALL as text from sim/11_inline_current_sensing/dual.py; these tables were read by eye from INA240 page 9, figures 7-21 and 7-22. It runs each one through the lesson's own filter: one pole, τ = R_FILT × C_FAST = 1 kΩ × 1 nF (circuit.py lines 231-232), with the same step (DT = 13.9 ns) and the same averaging of the two ends of each step as one_pole(). The result is scaled by K_V_PER_A = 20 × 0.5 mΩ = 10 mV/A. It then adds two edges at a chosen gap.

One edge alone gives 7.16 A (rising) and 4.79 A (falling). That matches the 7.2 A in the DUAL.md table and the lesson's bound of under 12.4 A, so my model agrees with the lesson's.

Rising then falling, by gap: 7.16 A at 1.5 µs or more, 8.57 A at 1 µs, 10.61 A at 0.5 µs, 10.92 A at 0.42 µs.
Falling then rising, by gap: 8.43 A at 1.5 µs, 9.29 A at 1 µs, 11.48 A at 0.42 µs.

The shortest gap the board can make comes from node_high in dual.py. For current flowing in (positive=False) the node is (cmd | late(cmd, N_DEAD)). So a high pulse lasts d·T + T_DEAD, where T_DEAD = 15/36 MHz = 417 ns (DEAD = 15 in channel_core.v). It can never be shorter than 0.42 µs.

The lesson's 8.3 A comes from duties = np.linspace(0.04, 0.96, 47). At 96 % duty the low pulse is 0.04 × 50 − 0.417 = 1.58 µs, and falling-then-rising at that gap gives about 8.3 A, so the lesson's number is reproduced. But the deepest dips need pulses shorter than about 2 µs, which means duties under 4 % or over 96 %. The grid never reaches them. Yet dual.py prints the result as 'over all duties the deepest is 8.3 A', and hold_ok, the 'about 71 A', the 'about 65 A turning' and the '76 + 8.3 + 0.3 = 84.6 A' text are all built on it.

Those duties do happen on the board. With min-max injection the lowest duty is 0.5 − (vmax − vmin)/2, and that reaches 0 to 0.067 at depth 1.0, where field weakening runs all the time. The lowest-duty phase is the one with the most negative voltage. In the lesson's model the current is in step with the voltage, so that phase is carrying its largest current INTO the bridge. So the short-high-pulse case (rising then falling, about 10.9 A) lands exactly where the trip margin is smallest. It is not a corner case.

What this changes: no PASS or FAIL moves. The two trip checks with the disturbance already fail, and the '70 A turning' sweep covers depth 1.0, so it already includes these pulses. What does move is the design-option arithmetic: about 68 A into the bridge instead of 71 A, and about 62 A turning instead of 65 A. DUAL.md lines 19, 152, 155, 168 and 172, and the dual.py text 'over all duties', should be re-stated.

What I did not check: whether the INA240 really adds up two edges 0.42 µs apart in a straight line, which the model assumes. Everything here still rests on the datasheet picture read by eye. If that picture is of the gain-200 part, every figure here is ten times smaller.
- **Correct figure:** About 10.9 A (call it 11 A) for a rising edge followed by a falling one, current flowing in, at the shortest pulse node_high allows (0.42 µs). Using that: about 79.73 − 10.9 − 0.3 ≈ 68.5 A into the bridge can trip, and about 62 A turning for the lower-FPGA-limit option. The 24.3 kΩ option still clears: 76 + 10.9 + 0.3 = 87.2 A, under 90.5 A.

### 11_inline_current_sensing: Phase lag of the chain at 15 600 RPM (1 820 Hz), and the same lag read 1.61 µs after the middle

- **Lesson's hand figure:** 0.916° and −0.140° (simulated 0.915° and −0.141°; tolerance 0.02°)
- **Lesson's simulation:** -
- **Independent figure:** Amplifier alone: atan(ωτa) + atan(ωτf), with τa = 1/(2π·400 kHz) and τf = 1 kΩ·1 nF, gives 0.9159°. Subtracting ω·58/36 MHz = 1.0556° gives −0.1397°, so I agree with the lesson's model. The board as drawn (circuit.py lines 231-240) also has the 100 kΩ 'kept charged' resistor and the 15 nF on the converter's node. Working the full network with complex numbers (the same network the lesson uses for its 0.994 % gain check) adds 0.0265° of lag. That makes the real chain 0.942° and −0.113°.
- **Why they differ:** The numpy chain() and the hand formula both leave out the 100 kΩ / 15 nF branch. The ngspice AC check includes it, but that check compares magnitude only. Hand and simulation agree with each other, but both miss a board effect larger than the check's own 0.02° tolerance.
- **Does it matter:** No. 0.026° is about 0.03 A at 70 A. The check's agreement is not evidence for the board as drawn, though; it only shows hand and sim share the same simplified model.
- **Third check (high confidence):** I read sim/11_inline_current_sensing/dual.py, DUAL.md, dual_chain_ac.cir and board/dual/circuit.py lines 225-240. I ran no simulation; I did one single-process python calculation in the scratchpad.

**Where both lesson figures come from.** The hand figure (dual.py line 424) is atan(ωτa) + atan(ωτf). The simulated figure (fitted_lag, line 428) runs chain() (line 260), which is amp_linear followed by one_pole(TAU_F) and nothing else. So the two only share one simple model. The 100 kΩ "keeps the switched capacitor charged" resistor and the 15 nF (circuit.py, near line 237) appear in only two places:
- the ngspice AC netlist (dual_chain_ac.cir), which writes vp(curr) but compares only vm(curr), in the 0.994 % gain check;
- filter_gain() (line 337), which is used only for that magnitude check.

**Third derivation: an impedance divider, not the admittance form used in filter_gain.** At ω = 2π × 1 820 Hz (15 600 RPM × 7 pole pairs / 60), with s = jω:
- the 100 kΩ in series with the 15 nF: Zk = 100 kΩ + 1/(s × 15 nF);
- the 1 nF: Zc = 1/(s × 1 nF);
- the two in parallel: Zp = Zk ∥ Zc;
- the filter: H = Zp / (1 kΩ + Zp).

The results:
- |H| = 0.99006, which reproduces the lesson's 0.994 % gain loss, so this is the same network.
- The filter's lag is 0.6817°. The 1 kΩ / 1 nF alone gives 0.6552°, so the branch adds 0.0265°.
- The amplifier adds atan(ω / (2π × 400 kHz)) = 0.2607°. The total is 0.9424°.
- 58 clocks / 36 MHz is a 1.0556° wait, which leaves −0.1132°.

**Why the branch adds lag rather than lead.** The branch is the series pair, admittance jωCs / (1 + jωRkCs), with ωRkCs = 17.15. That admittance is (1/Rk)(0.9966 + j0.0581). Its imaginary part has the same sign as the 1 nF's jωRfCf term, so it adds lag. A cruder estimate of the same effect gives 0.033°.

**Verdict.** The reviewer's figures (0.942° and −0.113°) match this third derivation to three decimals. The lesson's figures are correct arithmetic for the simplified model, and its check passes because hand and simulation share that model. But DUAL.md labels the row "Phase lag of the chain", and dual.py's header says it uses the parts circuit.py draws. For the board as drawn, the figure is off by 0.0265°, which is more than the stated 0.02° tolerance. So the lesson's figure is wrong for the board it claims to describe. The size is negligible in practice (about 0.03 A at 70 A).

**What a fix would look like.** Either compute the hand lag from the phase of filter_gain(), or compare the ngspice vp(curr) it already writes. The time-domain chain() has the same omission; it also leaves out the 0.99 % gain drop.
- **Correct figure:** For the filter network as drawn in board/dual/circuit.py, the lag is about 0.942° at 1 820 Hz, and −0.113° when read 1.61 µs after the middle. The lesson's 0.916° and −0.140° are right only for a simpler chain: the amplifier as one 400 kHz lag plus the 1 kΩ / 1 nF filter, with the 100 kΩ / 15 nF branch left out. The extra 0.0265° is more than the check's 0.02° tolerance. In practice it is very small: about 0.03 A of phase error at 70 A, and well inside the error the amplifier model already carries.

### 11_inline_current_sensing: What the trip comparators watch (the 'trip sees the same 0.99 %, a fast-rising current trips at 80.5 A' finding, and the claim that the comparators watch 'the same filtered signal' as the converter)

- **Lesson's hand figure:** dual.py section 5 comment says the comparators are on CURR_x. The section 2 finding says the trip sees the same 0.99 % loss, so a fast-rising current trips at 79.73/(1 − 0.0099) = 80.5 A. The DUAL.md table says 'six comparators on the filtered signal'.
- **Lesson's simulation:** -
- **Independent figure:** circuit.py audit_fixes() [16] (lines 1233-1236), with the comparator pins at lines 348 and 351, puts the comparators on M<n>_TRIP_x. That node is its own fixed 1 kΩ and 1 nF C0G from SO_x, with no 100 kΩ / 15 nF branch. So the trip has no 0.99 % loss and trips at ±79.73 A (V_HI = 3.3·28.7/38.7 = 2.4473 V; V_LO = 0.8527 V). The disturbance dip at the trip input comes out about 1 % deeper than the lesson's figure (7.23 A against 7.16 A).
- **Why they differ:** The lesson's text and model predate the audit fix of 2026-12-10. τ is still 1 µs, so the trip's dynamics are effectively unchanged.
- **Does it matter:** No PASS or FAIL changes. The '80.5 A' finding and the 'same filtered signal' wording are out of date and should be corrected.
- **Third check (high confidence):** I worked it out a third way, straight from the netlist in /home/elliot/Projects/fpga-motor-controller-board/board/dual/circuit.py.

1. Where the comparators are wired. In the LM339LV part() calls (lines 345-351), IN1-/IN2+/IN3-/IN4+ connect to M<n>_TRIP_A, TRIP_B and TRIP_C. They do not connect to CURR_x. audit_fixes() at lines 1233-1236 builds each TRIP_x node from 1 kΩ, SO_x to TRIP_x, plus 1 nF C0G, TRIP_x to GND. Nothing else sits on that node. The comment at lines 329-333 says the same thing: the comparators "read M<n>_TRIP_x, a FIXED 1 kohm and 1 nF of their own ... not CURR_x". board/decisions.md line 1336 (decision 41, item f, audit finding [16]) records the change.

2. The 0.99 % loss belongs to CURR_x only. It comes from the 100 kΩ "keeps the switched capacitor charged" resistor and the 15 nF at CF_x (circuit.py lines 231-240). That network does not touch TRIP_x. At TRIP_x the transfer is a single pole, 1/(1+sRC) with RC = 1 µs. At the top-speed frequency of 1820 Hz, 1 - 1/sqrt(1+(2π·1820·1e-6)²) = 0.0065 %, which is effectively no loss.

3. The trip levels. The divider is 10k / 18.7k / 10k on 3.3 V (lines 324-326), so V_HI = 3.3·28.7/38.7 = 2.4473 V and V_LO = 0.8527 V. With 10 mV/A that gives ±79.73 A. A fast-rising current therefore trips at about 79.7 A, plus a small lag from the 1 µs filter. The figure 79.73/(1-0.0099) = 80.5 A applies only to the old wiring.

4. The disturbance dip. On CURR_x at fast frequencies the 15 nF acts as a short. That leaves 1 kΩ into (1 nF in parallel with 100 kΩ), which divides by 100/101 = 0.990 and gives τ ≈ 0.99 µs. TRIP_x has no such divider, so the dip there is about 1 % deeper: 7.16 × 1.01 = 7.23 A, not 7.16 A. DUAL.md shows "7.2 A" at its precision, so the bound check (under 12.4 A) and every other PASS/FAIL stays the same.

The lesson is out of date on three points: the dual.py docstring at line 261 ("it is the same net"), the comment at line 713 ("IN- / IN+ on CURR_x"), and the check-2 finding at line 364 ("The trip sees the same 0.99 % ... trips at 80.5 A"). DUAL.md has the same error in the table at line 44 ("six comparators on the filtered signal") and at line 147. The second hand calculation is right. Its effect is limited to wording and one figure. No pass or fail result changes. I ran no lesson script or simulator, only one-line arithmetic.
- **Correct figure:** The trip comparators watch M<n>_TRIP_x, which has its own fixed 1 kΩ / 1 nF from SO_x. There is no 0.99 % loss there (0.0065 % at 1820 Hz). The trip levels are ±79.73 A (V_HI 2.4473 V, V_LO 0.8527 V), so a fast-rising current trips at about 79.7 A, not 80.5 A. The edge dip at the trip input is about 7.23 A, not 7.16 A.

### 11_inline_current_sensing: Bus voltage after both channels trip at about 80 A from 63.9 V

- **Lesson's hand figure:** 65.77 V (simulated 65.77 V). It assumes the winding energy is 2 × ½·L·1.5·I² with I = 79.73 A, L = 16 µH, and 1 255 µF on the bus.
- **Lesson's simulation:** -
- **Independent figure:** Under the lesson's assumption I agree. C = 12×100 µF bulk + 2×(6×2.2 + 0.1 + 10 + 2.2) µF + 2×2.2 µF = 1 255.4 µF. E = 0.1526 J. √(63.9² + 2E/C) = 65.77 V. But a fault current whose vector sits 30° off a phase axis reaches the trip with two phases at ±79.7 A and the third at 0. Then Σi² = 2I² and the result is 66.39 V. With the electrolytics 20 % low as well, it is 67.0 V.
- **Why they differ:** 1.5·I² holds only for a balanced set whose largest phase sets off the trip. The trip limits the largest phase, not the size of the current vector.
- **Does it matter:** No. The margin to the INA240's recommended 80 V (SBOS662C p4) is still about 13 V, not 14 V. It is worth one line in 'What this does not cover'.
- **Third check (high confidence):** The lesson's arithmetic is right; its assumption is not the worst case. The second calculation is correct, but the error is small and the conclusion does not change.

What I read:
- sim/11_inline_current_sensing/dual.py, lines 369-403. The hand formula is e_wind = 2 x 0.5 x L_M x 1.5 x I_TRIP^2. The ngspice netlist models each channel as a single coil of 1.5 L carrying I_TRIP. So the "simulated 65.77 V" uses the same 1.5 I^2 assumption as the hand figure. It checks the capacitor energy sum, not the assumption, which is why the two agree exactly.
- board/dual/circuit.py, lines 314-351. There are six LM339LV comparators per channel, one window on each of TRIP_A, TRIP_B and TRIP_C. Each phase is limited on its own to |i_k| <= 79.73 A. The size of the current vector is not limited.
- sim/05_motor_plant/motor.py: L = 16 uH, phase to neutral.
- INA240 datasheet page 4 (docs/datasheets/ina240.pdf): recommended common-mode range -4 to 80 V, absolute range -6 to 90 V. This confirms the margin figures.

Third derivation (circuit path, not phase-energy sum):
- When the vector sits 30 deg off a phase axis, the currents are (+I, -I, 0). After the bridge switches off, that current flows through two phase windings in series (2L) and through the body diodes into the bus.
- Energy per channel is 1/2 x 2L x I^2 = L x I^2 = 16e-6 x 79.73^2 = 0.1017 J. Both channels give 0.2034 J.
- Bus voltage is sqrt(63.9^2 + 2 x 0.2034 / 1.2554e-3) = 66.39 V.

Is (+I, -I, 0) really the worst case?
- With i_a + i_b + i_c = 0 and every |i_k| <= I, the largest possible sum of i^2 is 2 I^2, at (I, -I, 0). A balanced set at its peak gives only 1.5 I^2.
- A sweep over every vector angle in the scratchpad confirms the maximum ratio is 2.000.
- The formula E = 1/2 L sum(i^2) with the phase-to-neutral L stays exact when the windings couple to each other, as long as the three currents sum to zero.

Can the board reach that case? Yes, easily. A motor held still (the lesson's own "76 A held still" case) has its current vector at whatever angle the rotor sits. Whenever that angle is 30 deg off a phase axis, two phases reach the trip together and the third carries nothing. This is not an exotic fault.

Where the lesson is affected:
- DUAL.md finding 4 and dual.py's finding treat 65.8 V as the high end of the switch-node range, with a 14 V margin to the INA240's recommended 80 V. Its "What this does not cover" list names inductance, field weakening and capacitor tolerance, but not the shape of the currents.
- The bound is understated by about 0.6 V. The true worst case is 66.39 V, a 13.6 V margin. With the electrolytics 20 % low it is 67.0 V and about 13 V.
- The same correction applies to the "Raise the trip" option in DUAL.md (90.5 A). That would be about 67.1 V, not the stated 66.3 V.

The conclusion stands: the margin is still about 13 V, far wider than lesson 11's 5 V. The fix is to use 2 I^2 (or 2L in the netlist), or to add one line to "What this does not cover". No lesson script or simulator was run. The only file written was a one-line arithmetic check in /tmp/claude-1000/s/375823816851/scratchpad/hand/11_inline_current_sensing/.
- **Correct figure:** 66.39 V worst case: both channels trip with one phase at +79.73 A, one at -79.73 A and the third at 0. E = 2 x L x I^2 = 0.2034 J, C = 1 255.4 uF, from 63.9 V. About 67.0 V if the electrolytics are 20 % low. The lesson's 65.77 V holds only for a balanced set whose largest phase hits the trip.

### 12_power_on: How far the threshold falls from 25 to 100 C (VTH_HOT_DROP), and from it the worst-case leg current at 100 C

- **Lesson's hand figure:** 0.55 V drop, so a threshold of 1.65 V; 39 x 0.43^2 = 7.1 A through the leg (simulated 6.0 A)
- **Lesson's simulation:** -
- **Independent figure:** 0.62 V drop, so a least threshold of about 1.58 V. I traced the 184 uA curve on FET p8 diagram 10 (gridlines calibrated): 3.00 V at 25 C (the table's typical 3.0 V), 2.385 V at 100 C, 2.75 V at 60 C. Gate 2.081 V, so 39.06 x (2.081 - 1.584)^2 = 9.65 A, 36 % above the lesson's 7.1 A.
- **Why they differ:** A by-eye reading of diagram 10. The lesson's 0.55 V is about 0.07 V too small. That is a datasheet-figure difference, not a formula difference.
- **Does it matter:** It goes past the 30 % tolerance between hand and simulation for this row. A re-run with the corrected threshold would probably still pass. The simulated current would scale to about 8 A, against 9.5 A (half of the lesson's 19 A SOA). But DUAL.md's 'factor of three to spare' shrinks to about 2.4 with the lesson's SOA reading. The stiff-source rows, and the edge where the margin is gone ('below about 20 milliohm'), move toward higher source resistance, because the current grows as the square of the overdrive. The same correction makes the typical-Crss case thin on a hot board. As drawn, a least-threshold MOSFET has 1.51 V simulated on its high-side gate against about 1.58 V hot. That is 0.07 V of margin, and the lesson never checks it (it compares typical gates only with the 2.2 V threshold at 25 C).
- **Third check (high confidence):** Third method: I measured the pixels instead of reading diagram 10 by eye. The plots on IPB027N10N5 Rev. 2.4, page 8, are raster images, not vectors (pdftocairo SVG showed only the frame lines). So I rendered just diagram 10 at 400 dpi with one pdftoppm call. A small Python script then found the gridlines from the image itself: 13 vertical lines, 100 px apart (5 px per degree C), and 17 horizontal lines, 83.5 px apart (0.25 V each). It read the centre of each dark curve run at the columns for each temperature.

Results for the 184 uA curve, which is the condition the page 4 table uses:
- 25 C: 3.000 V (matches the table's typical 3.0 V)
- 60 C: 2.744 V
- 100 C: 2.387 V
- The 1840 uA curve reads 2.689 V at 100 C. Its label text was the other dark run in that column, which confirms the curves were identified correctly.

So the drop from 25 to 100 C is 0.613 V. The stroke is about 6 px wide, so the reading is good to about +/-0.02 V. This matches the second hand calculation (0.62 V; 3.00, 2.385 and 2.75 V) and not the lesson's by-eye 0.55 V (dual.py line 137, VTH_HOT_DROP = 0.55). The lesson's figure is about 0.06 V (10 %) too small.

Effect on the leg current, using the same square law as dual.py:
- KP/2 = 100/(4.6-3.0)^2 = 39.06 A/V^2.
- The gate is about 2.08 V (from the lesson's own 0.43 V overdrive above 1.65 V).
- With a hot least threshold of 2.2 - 0.613 = 1.587 V, the hand current is 39.06 x 0.49^2 = 9.5 A, against the lesson's 7.1 A.

That is about a third more, because the current goes as the square of a small difference.

What this does and does not change:
- The formula is the same. Only the datasheet reading is wrong.
- The README's simulated 6.0 A was computed with 1.65 V, so it would also rise, probably to about 8 A. Nothing was rerun, as the task asked.
- The pass/fail at 50 mohm (under half of the 19 A SOA reading) probably still holds. The "factor of three to spare" in DUAL.md shrinks to about 2.4.
- The stiff-source table moves the same way.

One caveat: the lesson takes the typical part's absolute drop and applies it to a least-threshold part. A proportional scaling would give 1.75 V instead. The datasheet gives only the typical curve, so that is a modelling assumption either way. It is separate from the question asked here, which is the reading of diagram 10, and that reading is 0.61 V, not 0.55 V.

Files: /tmp/claude-1000/s/375823816851/scratchpad/hand/12_power_on/d10trace.py and the rendered crop /tmp/claude-1000/s/375823816851/scratchpad/hand/12_power_on/d10png-08.png.
- **Correct figure:** The threshold falls by about 0.61 V from 25 to 100 C (within +/-0.02 V), so the least threshold is about 1.59 V hot, not 1.65 V. The hand leg current is about 39.06 x (2.08 - 1.59)^2, roughly 9.5 A, not 7.1 A.

### 12_power_on: Safe operating area at 25 V (FET p6 diagram 3), the SOA_25V allowance

- **Lesson's hand figure:** 70 A for 100 us and 7.5 A for 1 ms at 25 V. That gives 'the MOSFET stands 19 A' for 0.18 ms at 100 C.
- **Lesson's simulation:** -
- **Independent figure:** 94.5 A for 100 us and 10.0 A for 1 ms at 25 V. I traced the lines with the log axes calibrated (decade 225 px in x, 200.6 px in y). The 100 us line reads 68.9 A at 30 V and 8.1 A at 100 V, the latter matching the lesson's own 8 A anchor. With the lesson's own interpolation and its (175-100)/150 derating: 53.2 A x 0.5 = 26.6 A allowed, not 19.8 A.
- **Why they differ:** A datasheet reading. The lesson's 25 V figures match the lines at about 29 to 30 V. The lines fall as V^-1.8 there, so 5 V makes a difference of about 35 %.
- **Does it matter:** No PASS/FAIL changes, because the error is conservative: the lesson understates what the MOSFET stands by about 25 %. It roughly cancels the threshold error above. Both are by-eye readings, and the script has no cross-check for either. The stiff-source table's 'MOSFET stands' column (19/25/21/17 A) is about 25 % low, so some 'over the limit' verdicts there may be too strict.
- **Third check (high confidence):** Third derivation. I rendered datasheet p6 at 300 dpi and found the axes from the gridlines with a script, not by eye. Columns that are dark from top to bottom sit at x = 37, 262.5, 487.5 and 712, so one decade is 225 px. Full-width rows sit at y = 64, 264.5, 465, 666 and 866.5, so one decade is 200.6 px. A check: the minor gridline for 90 A is predicted at y = 273.7 and found at 273/274. This matches the other reader's calibration, but it was measured on its own.

Which line is which. Six lines reach the 100 V edge, each next to its label: 1 us is the flat line at about 660 A, then 10 us (about 114 A at the edge), 100 us (about 9.8 A), 1 ms (about 1.0 A), 10 ms (0.32 A) and DC (0.1 A). The 100 us line is the one the lesson anchors at "8 A at 100 V", so both readers mean the same line.

Reading the black pixel runs in each column:
- 100 us line at 25 V (x = 577): centre y about 269 to 270, so I = 10^(2 - 5/200.6) = 94 to 95 A. It crosses the 100 A gridline at about 24 V. At 30 V (x = 594.85) the centre is y = 297.5, which gives 68.5 A. That is the lesson's 70 A.
- 1 ms line at 25 V: y = 465, which is 10.0 A. At 30 V it reads 7.3 A, which is the lesson's 7.5 A.
- Slope of the 100 us line, from x = 577 to x = 700: 0.985 decades down over 0.547 decades across, so I falls as V^-1.80. The lesson's 70 A at "25 V" and 8 A at 100 V would give a slope of 1.57.

So both of the lesson's 25 V figures are the 30 V readings, which means they were read about 0.08 decade too far to the right.

Consequence for dual.py soa(), at a width of 0.18 ms and 100 C:
- Lesson's figures: exp(ln70 + 0.2553 x (ln7.5 - ln70)) = 39.6 A, times 0.5 = 19.8 A. This matches the README's "19 A".
- Corrected figures (94.5 A and 10.0 A): 53.3 A, times 0.5 = 26.6 A.

The error is conservative: the lesson understates the allowance by about 25 %. No PASS changes for the 25 C or 100 C cases, since 6.0 A is still under half the limit.

The stiff-source table's "MOSFET stands" column (19/25/21/17 A) is also low. Part of that error cancels, though: the table scales by (25/(Vpeak/2))^1.57, and the true slope of 1.80 falls faster above 25 V. Some "over" verdicts there may be too strict, but I did not recompute them, because the per-row widths come only from the simulation, which I may not run.

What this check does not cover: it reads the drawn lines (about ±1 px, roughly ±1.5 %). It does not cover how Infineon itself drew the SOA, nor the linear temperature derating, which the lesson assumes from diagram 1.

Files: /home/elliot/Projects/fpga-motor-controller-board/sim/12_power_on/dual.py (lines 37, 138, 139 and 388 to 391), /home/elliot/Projects/fpga-motor-controller-board/sim/12_power_on/DUAL.md (the SOA tables), and the crop I traced, /tmp/claude-1000/s/375823816851/scratchpad/hand/12_power_on/d3_300.png.
- **Correct figure:** At 25 V, case at 25 C (IPB027N10N5 p6 diagram 3): about 95 A for 100 us (94 to 95 A) and about 10 A for 1 ms. With dual.py's own log-log interpolation at 0.18 ms and its (175-100)/150 derating, the MOSFET stands about 26.6 A, not the 19 to 20 A the lesson gives. The lesson's 70 A and 7.5 A are what the 100 us and 1 ms lines read at about 30 V. The true slope of the lines is about V^-1.80, not the V^-1.57 in SOA_SLOPE.

### 12_power_on: Worst-case drain-to-gate charge: how far to scale the typical Crss curve

- **Lesson's hand figure:** Crss x 1.48 (Qgd 34 nC at most against 23 typical). The worst gate reaches 2.08 V: off at 25 C, 7.1 A at 100 C.
- **Lesson's simulation:** -
- **Independent figure:** Scaled by the table's Crss ratio instead (93/53 = 1.75, at 50 V), the leaked gate peak is 2.451 V (my integration). That conducts at 25 C (39 x 0.25^2 = 2.5 A). At 100 C it gives 25 A with the lesson's threshold and 29 A with mine, over the 19 to 27 A the MOSFET stands.
- **Why they differ:** A modelling choice, not an arithmetic error. Both maxima are 'defined by design', and neither bounds the low-voltage Crss that delivers most of the charge here (about 8 of 13 nC arrive below 10 V). I think the Qgd ratio is the better proxy, because Qgd also integrates Crss through the low-voltage region. But it is not a bound, and DUAL.md presents the 1.48 case as 'the worst MOSFET the datasheet allows'.
- **Does it matter:** A design choice. It decides whether the 25 C worst-case row is 'no current' or 'a few amps', and whether the 50 mohm hot row stays within the SOA. Both point the same way as the lesson's own recommendation: a pre-charge step, or gate-to-source resistors. DUAL.md should say the 1.48 is a proxy, not the datasheet's worst case.
- **Third check (medium confidence):** I read the datasheet (docs/datasheets/ipb027n10n5.pdf, p4). Crss is 53 pF typical and 93 pF at most, at VDS 50 V, VGS 0 V. Qgd is 23 nC typical and 34 nC at most, at VDD 50 V and ID 100 A. Both maxima are "Defined by design. Not subject to production test" (footnote 1, which covers all of Table 5 and also Qgd). The arithmetic in dual.py is right: bump(25.2 V, 1.48) = 2.32 V, x LEAK 0.90 = 2.08 V. The dispute is about which scale factor counts as the worst case.

My third derivation looks at what Qgd actually measures. In the gate-charge test the drain falls from 50 V to near 0 while the gate sits at its 4.6 V plateau. So Qgd integrates Cgd over a drain-to-gate voltage from about +45.4 V down to about -4.4 V, with the gate above the drain at the end. I integrated the lesson's own by-eye Crss curve (CRSS_PF, p8 diagram 11) from 0 to 45.4 V and got 14.9 nC. That leaves about 8.1 nC of the typical 23 nC in the region where the gate is above the drain. There Cgd is set by the gate oxide overlap. The plug-in event never reaches that region: it only sweeps the drain-to-gate voltage from 0 to about 23 V.

This gives two ways to read Qgd max = 34 nC:
- If the whole curve scales evenly, the factor is 1.48 (the lesson's figure).
- If the spread lies in the part above 0 V (the depleted region, which is also where Crss is measured), that part scales by (34 - 8.1) / 14.9 = 1.74. This matches the table's own Crss ratio, 93/53 = 1.75, almost exactly.

So both datasheet maxima allow a part whose low-voltage Cgd is about 1.75 times typical. Uniform scaling gives the smallest factor the maxima allow. It is not the largest.

With 1.75, the gate reaches 2.72 V undrained and 2.44 V after LEAK. The critic's 2.451 V agrees. At 25 C that is about 2.4 A. At 100 C it is about 25 A, against the 19 A the MOSFET stands (by eye). This changes the lesson's stated results: the 25 C worst-case row becomes "a few amps", and the hot 50 mohm row goes over the safe operating area (SOA, the current and time the MOSFET can survive). The lesson says it is "inside the MOSFET's limit with a factor of three to spare".

What I did not check:
- The 8 nC split rests on a curve read by eye, and on where the Qgd endpoints fall (the gate-charge waveform definition).
- 1.75 is also not a proven bound.
- The square-law current near the threshold is crude. The lesson's own simulation gave 6.0 A where its hand sum gave 7.1 A.

So the hot-row current is uncertain by a factor of two either way. Even so, the lesson's description of 1.48 as "the worst MOSFET the datasheet allows" (DUAL.md line 71; dual.py lines 380-383) is not supported. The datasheet is consistent with a worse part, and on that part the 25 C row conducts.

The recommendation still stands, and it gets stronger: a pre-charge step, or gate-to-source resistors. With the pre-charge the gate stays far below the threshold: by dual.py's own bound, 0.71 V x 1.75/1.48, about 0.84 V. DUAL.md should either use 1.75, or present 1.48 as a proxy with 1.75 as the upper case.

I ran nothing but one small arithmetic script in /tmp/claude-1000/s/375823816851/scratchpad/hand/12_power_on/.
- **Correct figure:** For a worst case, scale Crss by about 1.75, not 1.48. Two separate readings of the datasheet agree on this. The worst gate then reaches about 2.44 V (2.72 V before the 150 kohm drains any; LEAK is 0.90). At 25 C that is about 0.24 V over the 2.2 V least threshold, so about 2.3 to 2.5 A flows (39 x 0.24^2). At 100 C, with the lesson's 1.65 V threshold, about 25 A flows, over the 19 A the MOSFET stands (read by eye). Neither scale factor is a true datasheet bound. The 1.48 figure is the low end of what the datasheet allows, not its worst case.

### 13_overvoltage_ladder: Before the audit: the braking current in each motor at which the bus just reaches 80 V (DUAL.md 'What it found' item 6, and the before-the-audit table)

- **Lesson's hand figure:** 63 A (80 V 'by construction' at 63 A)
- **Lesson's simulation:** 79.3 V at 63 A
- **Independent figure:** About 66.5 to 69 A. At 63 A my hand chain gives 79.2 to 79.5 V; at 66 A, 79.7 to 79.9 V. Method: stage 1 integrated exactly for constant power into 1.2 mF with the ESR, the 3,173 ohm x 100 nF = 317 us filter and the 64.51 V level, plus 0.8 us of delay: gates off at 77.3 V at 63 A. Then the averaged dq run-down. 80 V is reached at about 66.7 A at the worst angle and about 68.6 A on average.
- **Why they differ:** The lesson's stage 1 treats the bus as a straight ramp at the middle voltage's slope. With a 317 us lag that overstates the gates-off voltage by about 0.7 V (case C: 79.0 hand against my 78.37 and the simulated 78.3). That pulls the computed 80 V point down by about 4 to 6 A. The voltage check (1.5 V tolerance) still passes, and at 63 A my figure matches the simulation. The stated current is low.
- **Does it matter:** No PASS/FAIL changes: the circuit is retired and the drawn circuit has no such point below the 80 A overcurrent trip. Only the 63 A in the narrative is affected (it should read about 66 to 69 A, or be stated as the hand sum's figure).
- **Third check (medium confidence):** The second calculation (66.5 to 69 A) is right and the lesson's 63 A is low. I checked this three ways. I did not run any simulation; all values come from dual.py, circuit.py, sim/14_closed_loop/netlist.py and DUAL.md. My script is /tmp/claude-1000/s/375823816851/scratchpad/hand/13_overvoltage_ladder/third.py.

**Where the 63 A comes from.** It is found by `limit()` (dual.py lines 466 to 476). That function uses `peak_by_hand`, which feeds the hand stage-1 "gates off" voltage into `hand_stage2`. The stage-2 hand sum is accurate: in the checks it is fed the simulated gates-off voltage, and it lands within about 0.2 V of the simulation (DUAL.md item 5). So any error in the 63 A comes from stage 1.

**Way 1: why stage 1 runs high.** `hand_stage1` (line 301) treats the bus as a straight ramp. Its slope is P/(C x middle voltage), which is the exact average slope over the interval. But the real bus with constant power bends downward, so it sits above that straight line at every moment in between. The 317 µs filter averages over the recent past. So the real reading crosses the trip level earlier than the straight line predicts, and the gates go off at a lower voltage. The bias is about +0.6 V, and with the 317 µs filter it is large enough to matter.

**Way 2: stage 1 worked out exactly.** I stepped the circuit through time in small steps. Constant power goes into 1.2 mF with an ESR of 1.25 mΩ, and the 3,173 Ω x 100 nF filter follows the bus. The trip level is 64.51 V (the 1 % corner, as the code computes it), followed by 0.8 µs of delay.
- At 76 A (case C) this gives gates off at 78.37 V. The simulation gives 78.3 V; the lesson's hand gives 79.0 V.
- At 63 A: gates off at 77.27 V (lesson's hand 77.86 V), and a peak of 79.44 V with the lesson's own stage 2. The simulation gives 79.3 V.
- The peak reaches 80 V at about 66.6 A (79.91 V at 66 A, 80.06 V at 67 A).
- Stage 2 by hand reads about 0.1 to 0.3 V above the simulation (81.40 V against 81.1 V at 76 A). So the simulated circuit itself reaches 80 V slightly higher, at about 67 to 68 A.

**Way 3: interpolating the lesson's own simulations.** Both runs use the same trip level (64.5 V), the same surge diode setting (latest start) and the same 100 nF. At 63 A the simulation gives 79.3 V; at 76 A it gives 81.1 V. A straight line through those reaches 80 V at about 68 A.

All three ways agree. The lesson's figure is low by about 4 to 5 A (about 7 %).

**What this does and does not change.**
- No PASS/FAIL result changes. The "just reaches 80 V" check (79.3 V against 80 V, within 1.5 V) still passes, and the circuit concerned is the retired one.
- The conclusion in item 6 still holds. Before the audit, 80 V was reached below the 80 A overcurrent trip, so the FPGA's register 31 charging limit would have been needed. The point was about 67 to 68 A, not 63 A.
- In its defence, the lesson labels 63 A as "by hand" and prints the 79.3 V simulation beside it. But the table row calls 63 A "where the bus just reached 80 V", and the lesson's own simulation contradicts that.
- Suggested wording: "about 67 to 68 A (the straight-ramp hand sum says 63 A; it overstates the gates-off voltage by about 0.6 V with the 317 µs filter)".
- **Correct figure:** About 67 to 68 A per motor, not 63 A: roughly 66.6 A with an exact stage 1 plus the lesson's own stage 2, and roughly 68 A by interpolating the lesson's own simulations. At 63 A the bus reaches about 79.3 to 79.4 V.

### 13_overvoltage_ladder: The largest filter capacitor on the over-voltage divider that keeps case C under 80 V at the 0.1 % level (DUAL.md 'What it found' item 7)

- **Lesson's hand figure:** 99.9 nF
- **Lesson's simulation:** none (hand only)
- **Independent figure:** About 103 to 107 nF. Stage 1 integrated exactly (63.07 V level, filter 3,173 ohm x Cf), then the averaged-dq run-down. At 100 nF: gates off at 76.35 V, peak 79.2 to 79.5 V. At 110 nF: peak 79.9 to 80.2 V.
- **Why they differ:** The same straight-ramp stage 1, which overstates the gates-off voltage when the lag is long. The conclusion holds either way: with 0.1 % parts alone, 100 nF sits at the edge.
- **Does it matter:** No. It is a narrative note, not a checked figure, and the design choice (1 nF and 0.1 % parts) is unaffected.
- **Third check (medium confidence):** My check: I wrote a small hand script, /tmp/claude-1000/s/375823816851/scratchpad/hand/13_overvoltage_ladder/third.py, and ran no lesson scripts or simulators. It takes its inputs from sim/13_overvoltage_ladder/dual.py, the saved .cir files and board/dual/circuit.py: 5,558.078 W; 55.415 V at the start; 1.2 mF; 1.25 mOhm ESR; 82.4k + 3.3k, which gives 3,173 ohm; a delay of 600 + 200 ns. The trip level at its highest is 63.070 V with 0.1 % parts and 64.512 V with 1 %, the same as the lesson's 63.1 and 64.5.

1. It reproduces the lesson's figure. The lesson's straight-ramp stage 1 (hand_stage1) followed by its hand_stage2 gives exactly 99.9 nF. At 100 nF that method puts gates-off at 76.86 V and the peak at 80.01 V.

2. The third way: integrate stage 1 exactly rather than as a ramp. This is a single first-order equation, with the bus fed constant power through the ESR and a filter of 3,173 ohm x Cf. At 100 nF the trip comes at 295.9 us, not 305.4 us. Gates-off is 76.26 V on the capacitors (76.35 V on the bus), against the ramp's 76.86 V. From there the lesson's own hand_stage2 gives a peak of 79.46 V. Searching for the edge with the exact stage 1 gives 107.5 nF.

3. Which stage 1 is right is settled by the lesson's own simulation, without running anything. The README's "before the audit" row for case C (100 nF, trip 64.5 V) gives gates-off as 79.0 V by hand and 78.3 V simulated. My exact integration gives 78.37 V on the bus for that case, which matches the simulation. The ramp gives 78.97 V, which matches the lesson's hand figure and is 0.7 V high. The integration also matches the saved stage-2 file for case C at 1 nF: 63.25 V against ic=63.2595.

4. The second stage does not move the answer down. In event(), the README's hand peak is worked out from the simulated gates-off voltage. On that basis hand_stage2 comes out 0.2 V above the simulation (81.3 against 81.1 V). So the lesson's second stage, if anything, makes the bus look worse than it is. Calibrated that way, the edge moves up a little further, to about 110 nF. (At 100 nF the peak rises about 0.07 V per extra nF.)

Conclusion: the lesson's 99.9 nF comes from its straight-ramp stage 1. The README itself says that ramp makes the hand trip time late, by up to 3 %. With the long 317 us lag, that lateness overstates the gates-off voltage by about 0.6 V. The true largest filter is about 105 to 110 nF, and the other calculation's 103 to 107 nF is close to it. The error is on the safe side: every filter up to 99.9 nF does keep the bus under 80 V. The broad conclusion also stands: with 0.1 % parts alone, 100 nF has only about 0.5 V of room, and the 1 nF filter with 0.1 % parts is unaffected. Only the 99.9 nF figure and "right at the edge" in item 7 of DUAL.md overstate the case. It is a narrative note, not a checked figure, so no check in dual.py changes.
- **Correct figure:** About 107 nF by hand (exact stage 1, the lesson's own stage-2 sum); about 105 to 110 nF counting the stage-2 sum's known 0.2 V overstatement against the simulator. At 100 nF the bus is off at 76.3 V and peaks near 79.5 V, so 100 nF is near the edge but not at it.

### 14_closed_loop: Clock stops with the bus across motor 1: time from the stop to the overcurrent trip

- **Lesson's hand figure:** 30.6 us = (80-20) A / (50.4/(1.5*16uH) = 2.1 A/us) + 2 us. Tolerance is half the climb (+-14.3 us). The gap is put down only to the starting current not being exactly 20 A.
- **Lesson's simulation:** -
- **Independent figure:** 33.7 to 34.4 us. Motor 1 is locked at theta=0, so with 20 A on the q axis the phases carry 0, +17.32 and -17.32 A. A freeze that leaves 'outputs differ' (B alone high, or A and B high with C low) puts one of the 17.3 A windings in series, so the climb is 62.4 A, not 60. di/dt = (2/3 Veff - Rleg*i)/L, with Rleg = 0.039 + 2.7m (IPB027N10N5 p4, max) + 0.5m = 42.2 mOhm, which is about 2 V at 50 A. That gives 31.7 us at 50.4 V and 32.4 us with about 1 V of bus sag. Add the 2.0 us of lag to the latch (0.40 + 1.00 + 0.60) and it is 33.7 to 34.4 us. Simulated: 35 us.
- **Why they differ:** The lesson's formula leaves out the IR drop in the winding, FET and shunt (about 6 % of the 33.6 V across the winding). It also assumes 20 A where the series winding carries 17.3 A. Both errors make the true time longer, so the lesson's hand figure is low by about 11 %, while mine is within 1 us of the sim.
- **Does it matter:** No PASS/FAIL change: it is inside the +-14.3 us tolerance. But the stated reason for the gap is incomplete, and the tolerance is loose enough (16 to 45 us) that a much worse result would also pass. Suggest V/(1.5L) with the IR term, starting from 20*sin(60 deg), and a tolerance of a few us.
- **Third check (medium confidence):** This was a third derivation, done from the rig's own circuit. I ran no simulations. The arithmetic is in /tmp/claude-1000/s/375823816851/scratchpad/hand/14_closed_loop/t.py.

1. **Where the shunts are.** In board/dual/circuit.py, each shunt sits in line with its phase, between PH_x and MOT_x. So the shunt current is the phase current. The 80 A check in sim.cpp (around line 464) uses |shunt current| > 80 on each phase.

2. **Currents at the freeze.** Motor 1 is locked at theta = 0. In sim.cpp, motors_after works out torque as -pairs·flux·sum(i_k·sin(theta - k·120°)). At theta = 0, positive torque means i_b > 0 and i_c < 0. With 20 A of q-axis current, the phases carry (0, +17.32, -17.32) A. The second calculation has this right.

3. **What the freeze leaves on.** The freeze ("how" = 2) happens on the first clock where all three half-bridges each have one switch on and the high sides differ. At a locked rotor the duty cycles barely differ. So the frozen state is either B high alone, or A and B high with C low. In both cases one 17.32 A winding is in series with the other two in parallel. Taking the star point as n, with equal leg resistance R in each leg: V_n = V/3, so di/dt = (2V/3 - R·i)/L. That is the lesson's V/(1.5L) plus an IR term. The winding that reaches 80 A climbs 80 - 17.32 = 62.68 A. The second calculation wrote 62.4 A, a small slip that does not change its times.

4. **Leg resistance.** 0.039 (winding) + 2.7 m (FET) + 0.5 m (shunt) = 42.2 mOhm. The 2.7 mOhm is the IPB027N10N5 maximum at VGS = 10 V, 100 A, from datasheet p4, which I read. It is also the value the sim uses (netlist.py fet_ron). The exponential solution with i_inf = 2V/(3R) and tau = L/R gives a 31.8 us climb. Adding the 2.0 us lag to the latch (0.40 + 1.00 + 0.60) gives 33.8 us. Adding the rig's bus gives 34.2 us. The bus is 12 × 100 uF bulk, 1.25 mOhm ESR, 0.05 Ohm supply, 0.259 uH lead, and it sags to 49.2 V at the trip.

5. **Where the gap comes from**, from the lesson's 30.6 us to the 35 us simulated:
   - starting at 17.3 A instead of 20 A: +1.3 us
   - IR drop: +2.0 us
   - bus sag: +0.4 us
   - about 0.6 to 0.8 us left over, plausibly the lag figures not fitting a ramp that is not steady (the lesson says this of its own ground-fault test).

**Verdict.** The second calculation is right. The lesson's arithmetic is correct for its own model, and the check correctly PASSES: the 4.4 us gap is inside ±14.3 us.

I still mark the lesson wrong (medium confidence) because its hand figure is about 11 % low. Its stated reason for the gap is "starting current not exactly 20 A", which covers only about a third of the gap. The IR drop is larger and is not mentioned, which goes against the rule to explain any remaining gap.

**Smaller points:**
- The code comment says "the trip's 2.2 us" while the code uses 2 us. (2.2 us is the time to gates off; 2.0 us is the time to the latch.)
- The README says the current "passes 80 A in 30 µs". About 32 us is closer.

**Suggested fix:** start from 20·sin(60°), include the R·i term, and use a tolerance of a few us. No PASS/FAIL result changes.
- **Correct figure:** About 34 us (33.8 us with a stiff 50.4 V bus, 34.2 us with the rig's bus capacitors and lead). The README's simulated figure is 35 us. The lesson's 30.6 us is about 3.5 us low.

### 14_closed_loop: Watchdog: time from the clock stopping to 'fed' going low (run C, how=1)

- **Lesson's hand figure:** 'under 1.0 ms'. Its message says the last kick 'was up to one PWM period before', which implies 0.95 to 1.00 ms. The check's lower bound is only T_PWM (0.05 ms).
- **Lesson's simulation:** -
- **Independent figure:** 0.90 to 1.00 ms. The pulse is 1.0 to 1.1 ms (SN74LVC1G123 p7, 10 kOhm and 0.1 uF), and only the B input's rising edge retriggers it. dual_top.v:111-112 toggles wdt_kick on done[turn] and then flips turn. Both channel_core instances are identical and share clk and rst, and foc_core2's done is a one-clock pulse at a fixed step (oh[65], line 233), so done[0] and done[1] coincide. The done for the other channel is then missed: one toggle per period, so one rising edge per 2 periods (100 us). Simulated: 0.94 ms, which fits this and does not fit 'up to one period'.
- **Why they differ:** The lesson's narration assumes two toggles per period, one for each channel 'in turn'. With the channels in lockstep the kick rate is half that. The lower bound of the check (T_PWM) is not a hand bound at all.
- **Does it matter:** No PASS/FAIL change. The design still works, because a stalled channel still stops the toggling. Explanation and bound: say 'up to two periods' and check 0.90 to 1.0 ms. Whether the designers intended a kick every 100 us, and whether 0.1 uF X7R tolerance can bring the pulse below the datasheet's 1.0 ms minimum, is worth recording. This analysis is from reading the RTL, not from running it.
- **Third check (high confidence):** Third derivation: from the run's saved output, which I read but did not re-run. I ran nothing.

(1) The model of the watchdog. build/board_gen.hpp:232 is `b.oneshot("U43", b.dig("WDT_KICK"), "WDT_OK", WDT_TIME)` with WDT_TIME = 0.001. sim.cpp:221-224 restarts the timer only on a rising edge of the B input. So 'fed' goes low exactly 1.000 ms after the last rising edge of wdt_kick. netlist.py:51 cites SCES586E p7 for 1.0 to 1.1 ms; I did not open the datasheet again myself.

(2) The RTL. dual_top.v:111-112 toggles wdt_kick only on done[turn], then flips turn. Both channel_core instances share clk and rst. foc_core2's done is a one-clock pulse at a fixed step (oh[65], line 233), so the two dones arrive in the same clock. The other channel's done is never seen. That gives one toggle per PWM period, so one rising edge every 2 periods. T_PWM = 2*900/36 MHz = 50 us, so one rising edge every 100 us.

(3) The saved run confirms this independently. sim/14_closed_loop/build/frozen.events:
- WDT_OK goes to 1 at 0.000039639 s, the first rising edge.
- freeze at 0.020000361 s.
- WDT_OK goes to 0 at 0.020939639 s.

frozen.summary says 'kicks 200', the rising edges counted at sim.cpp:450. The last edge was at 20.939639 - 1.000 = 19.939639 ms, which is 0.039639 ms + 199 x 0.100 ms exactly. So there were 200 edges spaced exactly 100 us apart.

Freeze to low = 20.939639 - 20.000361 = 0.939278 ms. 'Up to one period before' would allow only 0.95 to 1.00 ms; 0.939 is outside that. 'Up to two periods' allows 0.90 to 1.00 ms; 0.939 is inside.

So the lesson's narration (run.py:314, and the dual_top.v comment that the line changes 'when channel 1's sum has finished, then when channel 2's has, in turn') is wrong about the kick rate. The pass/fail result is unaffected: the check is T_PWM < dt <= 1.0 ms + 2/CLK. Its lower bound T_PWM is not a hand bound; a hand-derived one would be 0.90 ms. The safety behaviour is still right: if either channel's done stops, its turn never comes, the toggling stops, and the watchdog fires. But the kick is half as frequent as the narration says.

Worth recording but not settled here: whether the designers meant one kick every 100 us, and whether capacitor tolerance (0.1 uF X7R) could take the real pulse below the datasheet's 1.0 ms minimum. Neither changes this verdict.
- **Correct figure:** 0.90 to 1.00 ms after the clock stops. The kick has one rising edge every 2 PWM periods (100 us), and the one-shot is modelled at 1.0 ms. The run's own output gives 0.939 ms. The README's 'under 1.0 ms' is still true, but its reason ('the last kick was up to one PWM period before') is wrong. Say 'up to two periods' and bound the check at 1.0 ms - 2*T_PWM - 2/CLK, not at T_PWM.

### 15_limits: Battery current and bus voltage while channel 2 brakes at 60 A from top speed

- **Lesson's hand figure:** Bus = battery V + simulated ib x supply_r. Full battery: 50.4 + 25.8 x 0.05 = 51.7 V. README: 'returns up to 26 A', 'The bus rose 1.8 V'
- **Lesson's simulation:** -
- **Independent figure:** Braking channel alone, full battery. ω2 averaged over the window (T_BRAKE+4 to +10 ms) is about 1351 - 19,700 rad/s² x 6.6 ms = 1221 rad/s. Power into the bus = Kt x 60 x ω - 1.5 x 60² x R = 2244 - 228 = 2016 W. If channel 1 draws only its friction power (~5 A, ~207 W): about 35 A back, bus 52.1 V. With channel 1 idle: 38.5 A back, bus 52.3 V. At the very start of braking: about 43 A. Low battery: ω about 841, 1318 W into the bus, about 33 A back (simulated: 18.7 A). The simulated 25.8 A x 51.7 V = 1.33 kW is net of channel 1, which is still asked for 30 A. As the bus rises, channel 1 gets voltage headroom, and near top speed its current rises roughly 12 A per volt of bus. It then absorbs about 0.7 kW.
- **Why they differ:** The lesson's hand check uses the simulated ib, so it only checks Ohm's law of the rig's battery model. Nothing derives the regenerative current independently. The README presents 26 A as what braking returns, but that figure depends on the other channel soaking up power at the same moment.
- **Does it matter:** PASS/FAIL does not change: the over-voltage margin holds at any of these currents. The battery-sizing narrative does change. One channel braking at 60 A from top speed returns about 35 to 43 A, not 26 A. Both channels braking together return about 86 A peak. On a full 50.4 V battery that gives a bus of about 54.7 V at 0.05 ohm, and about 58 V at 0.10 ohm. The bus reaches the 60.3 V over-voltage trip at about 0.15 ohm. 'Accept charge: up to 26 A' should read about 40 A per channel, and the source-resistance advice should include a braking limit.
- **Third check (medium confidence):** Third derivation: I solved the full-battery case so that power and voltage are self-consistent, with every figure taken from run.py. The battery is 50.4 V with 0.05 ohm. R is 42.2 mohm, Kt is 0.0306, J and B are both 1e-4, and corner_by_hand's voltage limit is used. Arithmetic only, in /tmp/claude-1000/s/375823816851/scratchpad/hand/15_limits/h.py. No simulation was run.

Channel 2 brakes at 60 A. It slows at (Kt*60 + B*w)/J, about 19,700 rad/s^2, so over the 4 to 10 ms window w2 is about 1217 rad/s. It then puts Kt*60*w2 - 1.5*60^2*R, about 2.01 kW, into the bus.

Bus V = 50.4 - ib*0.05, with ib = (P1 - P2)/V. Three cases for channel 1:
(a) Channel 1 idle: 38.4 A back, bus 52.3 V.
(b) Channel 1 drawing only its friction power, about 4.4 A: 35.0 A back, bus 52.15 V.
(c) Channel 1 as it really is in the run: still asked for 30 A and held at its voltage limit, so its current follows the bus. I offset the hand top speed (about 1381 rad/s) to the simulated 1351, so that before braking it carries friction current. Then: 24.3 A back, bus 51.62 V, channel 1 rising to about 18 A and absorbing about 0.9 kW.

Case (c) matches the simulation's 25.8 A and 51.7 V closely. So the simulation is self-consistent and the lesson's Ohm's-law check is arithmetically right. But that check is circular: it uses the simulated ib, so nothing derives the braking current itself. The 25.8 A is a net figure, after channel 1 has soaked up power. It is also a 6 ms window average, not a peak.

At the first instant of braking (w = 1351), the braking channel alone sends back about 39 to 43 A. The low battery behaves the same way: about 31 to 33 A from braking alone, against the simulated 18.7 A net. My case-(c) estimate there, 13 A, is rougher, because channel 1 is close to its 30 A cap.

So the README's battery-sizing statement, "Braking at 60 A from top speed returns up to 26 A", is wrong as guidance. One channel braking returns about 35 to 43 A. Both channels braking together from top speed return about 83 A:
- 0.05 ohm: bus about 54.5 V
- 0.10 ohm: about 58.2 V
- The 60.27 V over-voltage trip (V_OV in run.py, from the two dividers) is crossed at about 0.13 to 0.15 ohm of source resistance.

The run's PASS/FAIL does not change: run 2's bus stays far below V_OV either way. The README table row is correct for the scenario as run, but it should say the figure is net of channel 1 still being asked for 30 A. No datasheet page applies: the figures are the motor's from docs/system-map.md and the rig's from netlist.py.

Caveat: my case (c) treats channel 1 as quasi-static at its voltage limit, ignoring its control-loop dynamics, so it reproduces 25.8 A only approximately.
- **Correct figure:** One channel braking at 60 A from top speed on a full 50.4 V / 0.05 ohm battery returns about 35 to 38 A averaged over the 4 to 10 ms window, about 40 A at the first instant, with the bus at about 52.2 to 52.3 V. The simulated 25.8 A is net of channel 1 still drawing about 0.9 kW. Both channels braking together return about 83 A: bus 54.5 V at 0.05 ohm, 58.2 V at 0.10 ohm, and the 60.3 V trip is reached at about 0.13 to 0.15 ohm. Low battery, one channel braking: about 31 to 33 A from braking alone, against 18.7 A net in the simulation.

### 15_limits: Current that flows unasked through the MOSFET diodes after the stop line at about 15,600 rpm with field weakening

- **Lesson's hand figure:** Assumes current starts when the phase peak back-EMF exceeds 2/π x bus. (33.4 - 32.1) V / 188 mOhm = about 6.5 to 6.9 A. Simulated: 12.5 A. The check allows 3x, or 10 A.
- **Lesson's simulation:** -
- **Independent figure:** With all six MOSFETs off, the bridge is a six-pulse diode rectifier. Current flows once the line-line peak, √3 x λ x p x ω, exceeds bus + 2 x Vf. At 1634 rad/s: 57.8 V vs 50.5 + 1.4 = 51.9 V. Conduction is discontinuous, through two windings (2L = 32 µH). Peak current = (1/(2 L ωe)) x ∫(57.8 cos φ - 51.9) dφ over ±0.454 rad = 3.57 V·rad / 0.366 Ohm = about 9.8 A. At 15,200 rpm the same method gives about 6.5 A (simulated: 7.7 A). Current starts at a phase peak of (Vbus + 1.4)/√3, about 0.58 x bus, which is 1468 rad/s here. The lesson's threshold is 0.64 x bus, about 1574 rad/s, roughly 7 % too high in speed.
- **Why they differ:** Wrong model. 2/π x bus is the fundamental of a continuously conducting six-step wave. It is not the level at which diode conduction begins, and it underestimates the peak near the threshold. (The FPGA's own let-go rule uses bus/√3, which is right.)
- **Does it matter:** No PASS/FAIL change, because the check is deliberately loose. It does matter for narration and design: the speed above which a hard stop pumps current is about 7 % lower than the lesson implies, and the hand figure is about 2x low against the simulation (my estimate is within about 25 %). Part 6's 'by hand none' still holds with the correct test, but the margin is 45.4 vs 50.7 V, not 26.2 vs 31.4 V.
- **Third check (high confidence):** What I read: sim/15_limits/run.py part 5 (lines 289-298) and part 6 (lines 336-340), the README's printed results, and the simulator's diode model. The diode is a 0.70 V knee plus 2.2 mOhm (sim/14_closed_loop/netlist.py lines 34-35, from IPB027N10N5 p5; the 0.70 V knee is marked ASSUMED). The motor constants are FLUX = KT/(1.5*7) = 2.917 mV s/rad and L = 16 uH. The lesson's printed figures agree with these: 33.4 V peak per phase, 32.1 V = 2/pi x 50.4 V.

The third derivation: a small Python script steps a three-phase diode bridge in time (dt 2 ns, four electrical periods, stiff bus at 50.5 V). The resistance in the loop is 39 + 0.5 + 2.2 mOhm and each winding is 16 uH. Each phase's terminal sits at bus + Vf when its current is positive and at -Vf when it is negative. A phase with no current floats, and it joins when its open-circuit voltage passes either rail. The neutral comes from requiring the currents to sum to zero. Results: 0.00 A at 13,900 rpm, 0.14 A at 14,100, 2.25 A at 14,600, 8.86 A at 15,200, 11.0 A at 15,360, and 14.2 A at 15,600. That is about 2 A per 1 % of speed; the lesson says 1.8. Script: /tmp/claude-1000/s/375823816851/scratchpad/hand/15_limits/rect.py (threshold checks in chk.py beside it).

1) The lesson's threshold is wrong, and the reviewer is right about it. With all six MOSFETs off, current can flow only through two diodes between two terminals. That needs the line-to-line voltage, sqrt3 x phase peak, to exceed Vbus + 2Vf. 2/pi x bus is the fundamental of a six-step wave that is already conducting; it is not the point where conduction starts. The time-step confirms this. Current starts near 14,000 rpm. The lesson's rule would show none until about 15,040 rpm, about 7 % too high in speed. The lesson's 6.9 A is 1.8 times below the simulated 12.5 A. The check passes only because of the deliberate 3x / 10 A allowance, and the README does not explain the gap, which the project's verification rule requires.

2) The reviewer's 9.8 A rests on a wrong assumption: that conduction is discontinuous through one pair of windings. With A = 57.8 V and B = 51.9 V, one pair's current, started at phi = -0.455 rad, only returns to zero at about +0.92 rad. Solving A(sin x + sin 0.455) = B(x + 0.455) gives that end point. So each pair conducts about 79 electrical degrees, more than its 60-degree sector, and the next pair starts while the last is still carrying current. The three phases overlap, and the peak is higher than the single-pulse integral gives. The full bridge model is 14.2 A against the simulated 12.5 A. The remaining difference is consistent with things the model leaves out: the bus rises a little while current flows into the battery's resistance and capacitors, and 15,600 rpm is a rounded speed. At about 2 A per 1 %, a 1 % difference in speed accounts for most of it. The 0.70 V diode knee is an assumed value and adds a small further uncertainty.

3) Part 6 ('by hand none' after letting go at 12,250 rpm) still holds with the correct test. The line-to-line peak is 45.4 V, below bus + 1.4 V, about 50.7 V. The reviewer's margin is right; the lesson's 26.2 vs 31.4 V comparison is the wrong form, but it reaches the same answer.

No PASS/FAIL changes. What should change is the hand figure in run.py lines 293-297 and in the README text on 'the speed above which a hard stop pumps current'. The threshold should be (Vbus + 2Vf)/sqrt3 on the phase peak. The figure should come from a model that lets the diode pairs overlap, or the lesson should state that its estimate is low and say why. Nothing in the project was edited and no simulator was run.
- **Correct figure:** Current begins at about 14,000 rpm (1,468 rad/s at 50.5 V), when the line-to-line peak of the motor's voltage passes bus + 2 x 0.70 V. That is 0.577 x bus on the phase peak, not the lesson's 0.637 x bus (about 15,040 rpm). At 15,600 rpm a third hand derivation, a time-stepped three-phase diode bridge, gives a peak of about 14.2 A (simulated 12.5 A, within about 14 %). At 15,200 rpm it gives 8.9 A (simulated 7.7 A). Both the lesson's 6.9 A and the reviewer's 9.8 A are low.

### 15_limits: Clamped-rotor heat: the explanation for the simulation being 2 to 3 % above 2 x 1.5 x I² x 42.2 mOhm

- **Lesson's hand figure:** 731 W at 76 A. The README says the 2 to 3 % excess is 'switching loss and the diodes during dead time'.
- **Lesson's simulation:** -
- **Independent figure:** I agree with 731 W. Extra-loss budget per run:
- Diodes during dead time: (0.70 V knee + 2.2 mOhm x I - 2.7 mOhm x I) x I x 2 x 15/1800 per leg, about 1.7 W per channel, about 0.5 %.
- Bus capacitor ESR (about 1.1 mOhm effective; about 45 A rms of input ripple for the two channels together): about 2 W, 0.3 %.
- Winding ripple, about 4.5 A peak to peak: about 0.1 %.
Total about 1 %. The sim has no switching loss: its MOSFETs are instant switches with RON (sim.cpp fet()). A 1 % error in the true current gives 2 % in I² heat. The check allows iq within 1 % but uses the asked current in the hand figure.
- **Why they differ:** The stated explanation names a loss the simulator does not model. The hand formula uses the asked I instead of the measured id and iq.
- **Does it matter:** No PASS/FAIL change (tolerance 6 %). The rule 'explain any remaining gap' is not met: about 1 to 2 % is unexplained. Fix: use 1.5 x (id_true² + iq_true²) x R, add the diode term, and drop 'switching loss'.
- **Third check (medium confidence):** Third derivation. I did not run any simulation. I read the ladder CSV that already exists (sim/14_closed_loop/build/limits_ladder.csv, written 13:42 today) and did a small arithmetic and Fourier calculation in /tmp/claude-1000/s/375823816851/scratchpad/hand/15_limits/.

1) Power in the windings, from the CSV, over the 4 to 8 ms window of the 76 A step:
- Measured power: mean(ibatt) x mean(vbus) = 15.12 A x 49.63 V = 750.4 W.
- Hand formula: 2 x 1.5 x 76^2 x 42.2 mOhm = 731.2 W.
- Real winding heat: sum of the mean of (ia^2 + ib^2 + ic^2) x R = 732.3 W.
- Using the measured id and iq: 1.5 x (id^2 + iq^2) x R = 731.5 W. The measured iq is 76.01 A and id is 0.1 A.

So the challenger's idea that a 1 % current error gives 2 % more heat does not apply here. The currents are exact to 0.05 %, and switching to the measured currents moves the hand figure by under 0.1 %. The excess is about 2.6 % at every step: 20 A 3.4 %, 40 A 2.7 %, 60 A 3.0 %, 70 A 3.1 %, 76 A 2.6 %. That matches the README's "2 to 3 %".

2) What the simulator models (sim.cpp line 174, fet(); build/board_gen.hpp):
- Each MOSFET is an ideal switch with FET_RON = 2.7 mOhm, plus a body diode of 0.7 V and 2.2 mOhm. Nothing else, so the simulator has no MOSFET switching loss. The lesson's phrase "switching loss" names a loss that is not in the simulation.
- Dead time is 15 of 1800 clocks per edge (run.py's DEAD).
- The bus capacitors are lumped. Ceramics: 39.6 uF with ESR 35 mOhm / 18. Then 10 nH of trace inductance. Bulk: 1.2 mF with ESR 15 mOhm / 12. The battery lead is 259 nH. ibatt is the current in the lead, so the ESR losses of both capacitor groups fall inside the measured power.
- The shunts are in series with the phases (R1 to R3, phase to motor), so adding 0.5 mOhm to every winding, as the hand formula does, is right.

3) Diodes during dead time:
- With the rotor clamped, the phase currents are 76, -38 and -38 A. Each leg's diode conducts for 2 x 15/1800 of each period.
- Per channel: (1/60) x (0.7 x 152 + (2.2 - 2.7) mOhm x 1.5 x 76^2) = 1.70 W.
- Both channels: 3.4 W. This agrees with the challenger.

4) Bus capacitor ESR, which the challenger estimated far too low:
- The two bridges run from the same counter, in step. sim/09 DUAL.md confirms they add in full.
- The current drawn by the two bridges is a train of 152 A pulses, two per 50 us period, at T/4 and 3T/4. Each pulse is D/2 x T wide, with D = 0.0995 (from the measured input current). That is 45.5 A rms of ripple, matching the challenger.
- I summed the harmonics through the actual network: ceramics, then the trace inductance, then the bulk cans, with the lead in parallel. The result is 6.64 W in the ceramics' ESR and 6.85 W in the bulk ESR, 13.5 W in all.
- The pulses are short and have instant edges, so most of the rms is in higher harmonics. The ceramics carry those, and the trace inductance against the ceramics rings near 600 kHz. A single tone of 45 A through about 1.1 mOhm (the challenger's 2 W) leaves that out.
- Cross-check: sim/09 DUAL.md gives 0.59 W per can at 6.25 A at its worst speed. Scaled to this ripple, the bulk part alone is about 3 W before the harmonics are counted.

5) Adding it up:
- 731.2 W (hand) + 1.1 W (ripple) + 3.4 W (diodes) + 13.5 W (capacitors) + about 0.1 W (dividers) = about 749.3 W.
- The simulation gives 750.4 W. That leaves about 1 W (0.15 %) unexplained.

Verdict:
- The hand number (731 W) and the 6 % tolerance are fine. Nothing changes from PASS to FAIL.
- The README's explanation (sim/15_limits/README.md lines 45 and 46) is wrong. It names switching loss, which the simulator does not have. It leaves out the largest cause, the ESR of the bus capacitors, which is about 70 % of the gap.
- The challenger's three points are right: no switching loss, a diode term of about 0.5 %, and drop "switching loss". Its claims that about 1 to 2 % is unexplained, or comes from current error, are wrong. Its capacitor estimate is about 7 times too low.

Suggested README wording: "the simulation is 2 to 3 % higher: about 70 % of that is the bus capacitors' ESR (ceramics and cans), about 20 % the body diodes during dead time, the rest winding ripple. The simulated MOSFETs have no switching loss."

What this does not cover:
- I read no datasheets. The diode, on-resistance and ESR figures are the simulator's own model values, which is what explaining the simulation's gap needs. Real switching loss and reverse recovery are absent from both the simulation and the hand figure.
- The capacitor figure assumes an ideal pulse train. The real dead-time edges and the motor ripple change the ripple by under 1 % (sim/09 DUAL.md, finding 8).
- **Correct figure:** The hand figure of 731 W at 76 A is right. The simulation gives 750.4 W, so the excess is about 19 W (2.6 %). It splits into four parts. Bus capacitor ESR: about 13.5 W (ceramics 6.6 W, bulk cans 6.9 W). Body diodes during dead time: about 3.4 W for both channels. Winding current ripple: about 1.1 W. The resistor dividers: about 0.1 W. Together these come to about 18 W of the 19 W. There is no switching loss: the simulator's MOSFETs are ideal switches with only an on-resistance. The measured currents match the asked currents to within 0.05 %, so using them changes nothing.

### 16_identify: Servo motor (motor 5): the loop gains kp and ki, and how many times the loop is slowed to fit the gain register

- **Lesson's hand figure:** The check works kp_hand and ki_hand from the model's R and L, then divides by 2^(flags>>5). That halving count comes from the board's own simulated flags. The script does not print the result for the servo, but it would be about 131340/4 = 32835 for kp and 20617/4 = 5154 for ki. The check passes within 11 % and 6 %.
- **Lesson's simulation:** -
- **Independent figure:** The rule in identify.v is kp(Q12) = L*FS_I/Vbase*2pi*1000*4096, halved until it is at most 32767. FS_I is 165 A: 1.65 V / (20 x 0.5 mohm), from INA240 p5 (REF1 to GND, REF2 to 3.3 V, so the output rests at mid-supply) and ADS7038 p14 (the reference is AVDD). Vbase is 50.4/sqrt3 = 29.10 V. With the model's 900 uH, kp = 131340 (131463 with the RTL's 161/8192 constant). After 2 halvings that is 32835, still over 32767, so the rule needs 3 halvings: kp 16417, ki 2577, loop at 125 Hz. The board measured 886 uH: 129418/4 = 32354 fits after 2 halvings, so the board runs at 250 Hz with kp about 32350 and ki about 5190.
- **Why they differ:** The hand figure takes the halving count from the simulated result instead of applying the halving rule to the model's figures. Applied fully by hand, the rule gives gains half the board's, which would FAIL the 11 % and 6 % limits. The board's choice is lawful, but the margin is 0.2 %: an inductance 0.2 % under the model, or a bus about 0.2 % lower, sets the bandwidth at 250 Hz or 125 Hz.
- **Does it matter:** It changes PASS to FAIL if the hand figure is made independent of the simulation. It is also a design point: a 900 uH motor sits on a knife edge between 250 Hz and 125 Hz bandwidth. Either the check should work the halving count from the model (and accept either count within the tolerance), or the README should say that the count is taken from the board.
- **Third check (medium confidence):** I made the third derivation from the RTL itself, fpga/dual/rtl/identify.v:
- Lines 254-262: ki(Q15) = R x 643/256 and kp(Q12) = R x tau x 161/8192. In physical units that is ki = R*FS_I/Vbase * 2pi*1kHz*T_PWM*32768 and kp = L*FS_I/Vbase * 2pi*1kHz*4096, the same formula run.py lines 113-114 use.
- Line 266 (FIT): if kp_w > 32767 or ki_w > 32767, halve both and add one to `slower`. The count goes to flags[7:5] (line 268).

Constants:
- T_PWM = 1800/36e6 = 50 us (rig.py).
- FS_I = 165 A: rig.py, and circuit.py line 229 (INA240A1, REF1 to GND, REF2 to +3V3). The INA240 datasheet gives the A1 gain as 20 V/V (p1 feature list and the gain table). With REF1 and REF2 split across the supply, the output rests at VS/2 = 1.65 V (datasheet p5 conditions and the VOUT definition).
- Bus: 50.4 V (netlist.py line 56), so Vbase = 29.10 V.

Arithmetic, a single python call in the scratchpad:
- Model, L 900 uH: kp = 131340 and ki = 20617 unhalved; 32835 and 5154 after 2 halvings; 16417 and 2577 after 3.
- Measured, L 886 uH and R 355.8 mohm (README results table): kp = 129297, which is 32324 after 2 halvings (fits); ki 5192.

So:
- The other hand's 32835 cannot come out of the rule. It is larger than the register limit the rule enforces.
- run.py line 113-114 divides by 2**(flags>>5), the board's simulated halving count. So the hand figure is not independent of the simulation. This goes against the project rule that every simulation has its own hand calculation.
- The README says the gains are "worked out from the model's figures". For the halving count that is not true.

Applied fully to the model, the rule gives 3 halvings and gains half the board's. The board's 2 halvings are correct for what it measured (886 uH is 1.6 % low, inside the 10 % L tolerance). The 11 %/6 % check passes only because it borrows the board's count.

Why medium and not high confidence:
- The script prints PASS honestly for the comparison it actually makes, and that comparison does confirm the gain multiplication.
- The defect is that the hand figure is not independent, plus a misleading README sentence. No printed result is false.

One correction to the "mine" text: it says a bus about 0.2 % lower could flip the count. A lower bus raises kp, so on the model's 900 uH (already 0.2 % over at 50.4 V) a lower bus only goes further over. The 0.2 % margin belongs to the model's 900 uH. For the board's measured 886 uH the margin is about 1.4 %: L at or above about 898.1 uH, or the bus at about 49.7 V, would give 3 halvings and 125 Hz.

The design point stands: a 900 uH motor sits right on the line between 250 Hz and 125 Hz. Either the check works out the halving count from the model and accepts a count one either side, or the README says the count is taken from the board.

Nothing was run except one small python arithmetic call, in /tmp/claude-1000/s/375823816851/scratchpad/hand/16_identify/.
- **Correct figure:** If the gain rule is applied to the model's own figures (R 353.2 mohm with the board's share, L 900 uH, FS_I 165 A, Vbase 50.4/sqrt3 = 29.10 V), it gives unhalved kp = 131340 and ki = 20617. After two halvings kp is 32835, which is still over 32767, so the rule halves a third time: kp about 16417, ki about 2577, loop at 125 Hz. The board did not do that. It measured 886 uH, so its own rule gives kp about 129300, which becomes about 32324 after two halvings (fits), with ki about 5192 and the loop at 250 Hz. The lesson's hand figures, 32835 and 5154, come out within 2 % of the board's only because the check divides by the board's own halving count. Without that count, the rule applied to the model gives 3 halvings, and the board's gains are about 2x the hand figures, so the check would FAIL. The tipping point at 50.4 V is a measured L of 898.1 uH.

### 16_identify: The PWM's voltage step (README finding 1; foc_core2.v header)

- **Lesson's hand figure:** 28 mV of phase voltage on a 50 V bus: 'one step is over 1 A' for the 25 mohm motor.
- **Lesson's simulation:** -
- **Independent figure:** pwm3.v counts 0 -> HALF -> 0 with HALF = 900, and the high switch is on while cnt < cmp, so duty = cmp/900. One compare count is 50.4/900 = 56 mV of leg voltage, or 2/3 of that, 37 mV, phase to neutral. In 28.2 mohm that is 1.3 A, not 1.0 A.
- **Why they differ:** Wrong count span: 28 mV is 50/1800, as if the compare spanned the whole 1800-clock period instead of 900. The same headers also still say 'voltages Q15 of half the bus', but foc_core2 DUAL (HSV = HALF*18919/32768) makes 1.0 = Vbus/sqrt3. I checked this, and it agrees with run.py's v_half = Vbus/sqrt3.
- **Does it matter:** Narrative only. It makes the finding stronger (the step is coarser than stated). Neither PASS/FAIL nor the fix changes.
- **Third check (high confidence):** Third derivation, by counting clocks instead of using a duty formula. In fpga/trial/rtl/pwm3.v (HALF = 900; channel_core.v and dual_top.v use the default 900 and do not override it), the counter runs through 0,1,...,899,900,899,...,1 in one period. That is 1800 clocks, or 20 kHz at 36 MHz. The high switch is wanted while cnt < cmp. I counted the clocks in one period where cnt < cmp, for cmp = 450 and for cmp = 451 (one line of python in the scratchpad). One count more gives exactly 2 more on-clocks out of 1800, so the step is 1/900 of the period. Each value below the top of the count is passed once going up and once going down. Dead time takes off a fixed amount and does not change the step. So one compare count moves the leg's average voltage by Vbus/900 = 56.0 mV on 50.4 V, or 55.6 mV on 50 V. The stated 28 mV is exactly 50.4/1800 (27.8 mV on 50 V), as if one count were one clock of the 1800-clock period. That is the same factor-of-2 error the second calculation found. The scaling also agrees: HSV = 900*18919/32768 = 519, so 1.0 of loop voltage is 519/900 x 50.4 = 29.06 V, which matches Vbus/sqrt3 = 29.10 V. So in foc_core2, 1.0 = bus/sqrt3, and the header line "voltages Q15, 1.0 = half the bus" is stale for DUAL. The DUAL note in the same header says so, and run.py's v_half uses bus/sqrt3. Phase to neutral, with only one leg moving, the step is 2/3 x 56 = 37 mV. In R + BOARD_R (about 28.2 mohm) that is 1.3 A; in the 25 mohm motor alone it is 1.5 A. The lesson's conclusion "one step is over 1 A, too coarse", and the fix (carrying the leftover from one period to the next), both still hold, and the step is coarser than the lesson says. Only the 28 mV figure is wrong, in sim/16_identify/README.md finding 1 and in the fpga/dual/rtl/foc_core2.v header line 13. The header's "40 milliohm at 5 A is 200 mV, seven steps" would be about 3.6 leg steps (5.4 phase-to-neutral steps), not seven. No PASS/FAIL result changes. Not checked: I ran no simulation or RTL, by instruction. I also did not check the trial foc_core.v header, which may carry the same figure.
- **Correct figure:** One compare count is Vbus/900: 56 mV of leg voltage on 50.4 V (55.6 mV on 50 V). If only one leg moves, that is 37 mV phase to neutral (2/3 of 56 mV), which is about 1.3 A in 28.2 mohm (motor plus board) or 1.5 A in 25 mohm. The lesson's 28 mV is Vbus/1800, which is half a step, not one step. "One step is over 1 A" stays true.

### 17_supplies: 3.3 V regulator light-load (power-save) pulse rate at 130 mA, and the ripple that follows from it

- **Lesson's hand figure:** Single pulses to 0.6 A, each carrying 0.355 uC, give 368 thousand a second. The model agrees within 15 %. Ripple: hand 10.7 mV, model about 12 mV.
- **Lesson's simulation:** -
- **Independent figure:** BK3 p11 figure 12 (3.3 V out, 5 V in), read by eye, shows about 170 kHz at 0.13 A. BK3 p12 figure 15 (0.1 A) shows bursts of two pulses, each about 0.65 A peak, about 8 us apart. Two 0.355 uC pulses per burst give 0.13 / 0.71 uC = 184 kHz, which matches figure 12. Each burst therefore carries about twice the charge, and the ripple is about 0.05 V x 10 uF / 18.7 uF = 27 mV.
- **Why they differ:** The hand figure and the model share one assumption: one 0.6 A pulse per event. The check compares them with each other, so it cannot catch that assumption. TI's own curves give about half the event rate and about twice the charge per event. The lesson's note already says to take the picture's 27 mV for ripple, but the pulse-rate check still certifies the single-pulse figure.
- **Does it matter:** No PASS/FAIL changes. The README's 'about 12 mV in the model' should not be read as the expected ripple: about 27 mV (0.8 % of the rail) is the figure to carry into the current-reading error budget, since this rail feeds the converters' reference.
- **Third check (medium confidence):** I found the third derivation in TI's own curves (TLV62569, SLVSDG1C), cross-checked against each other. I ran no simulations, only pixel reads of the rendered pages and single-line arithmetic.

1) Figure 12 counts events (bursts), not individual pulses. Default conditions on p10 are VIN 5 V, VOUT 1.8 V, L 2.2 uH, so figure 15 (p12) is a 1.8 V picture. Reading it at 2.5 us/div and 0.5 A/div: bursts come every 6.9 us, about 145 kHz. Each burst is one merged event: the current rises to about 0.73 A, dips to 0.45 A, peaks again at 0.64 A, then falls to zero over 1.89 us. Its area is about 0.75 uC, and 0.75 uC x 145 kHz = 0.109 A, which matches the stated 0.1 A. The slopes also match L = 2.2 uH: rising (5 - 1.8)/L and falling 1.8/L. Figure 12's 1.8 V (red) curve at 0.1 A reads about 140 kHz, the burst rate. The lesson's model (one 0.6 A pulse) would predict 291 kHz at 1.8 V and 0.1 A, twice the measured rate.

2) At 3.3 V out and 0.13 A, figure 12's 3.3 V (blue) curve reads about 160 kHz. It runs flat from about 144 kHz at 0.1 A to about 177 kHz at 0.16 A. The lesson's hand figure is 0.13 A / 0.355 uC = 366 to 368 kHz, about 2.3x too high. That makes the charge per event 0.13 / 160k = 0.81 uC, the same as a single triangle peaking near 0.91 A. The charge above the load current is about 0.60 uC, which gives about 32 mV on the printed 18.7 uF. Across the reading range of 145 to 185 kHz it gives 27 to 36 mV.

3) The model and the hand figure share the C_PSM = 0.6 A single-pulse assumption (run.py lines 152, 461 to 463, 486). The 15 % check therefore only compares the two with each other. The note at run.py line 490 already says figure 15 shows two pulses per burst. Even so, the README still says "the chip sends single pulses and waits", and the pulse-rate line still reports 368 kHz.

Corrections to both inputs:
(a) Figure 15 is at 1.8 V out, not 3.3 V. Its 0.6 to 0.65 A peak is a 1.8 V reading, so it should not be carried to 3.3 V without saying so.
(b) Figure 15's VOUT swing is about one division at 0.1 V/div: about 93 to 98 mV peak to peak, not the 50 mV used by both the lesson's note and the second calculation. The rise and fall are about 110 px against 115.5 px per division. The fall between bursts (0.1 V in 5.27 us at 0.1 A) implies TI's nominal 10 uF part works as about 5.5 uF. Scaling the picture by nominal capacitance gives about 50 mV on 18.7 uF. The charge method on printed capacitance gives about 30 mV. Ceramics on a 3.3 V rail will lose some capacitance, so the true figure probably lies between the two.

Verdict: the second calculation is right that the event rate is about half and the charge per event about twice the lesson's figures. Its 170 to 184 kHz is close to my roughly 160 kHz. Its 27 mV is near the low end of the plausible range, and it rests on the misread 50 mV.

No PASS/FAIL changes. The lesson's 368 kHz single-pulse claim, and the README's "about 12 mV in the model", should not be carried forward. For the reference error budget, use at least 30 mV, about 0.9 % of the rail, with up to about 50 mV possible.

Not covered: no simulation was run. Figures 12 and 15 were read by eye and by pixel, with about 10 to 15 % uncertainty. Capacitor derating curves were not read.

Files: /home/elliot/Projects/fpga-motor-controller-board/sim/17_supplies/run.py (lines 152, 461 to 465, 486 to 492), /home/elliot/Projects/fpga-motor-controller-board/sim/17_supplies/README.md (lines 59 to 60, 122 to 127), /home/elliot/Projects/fpga-motor-controller-board/docs/datasheets/tlv62569.pdf (pp10 to 12). Crops are in /tmp/claude-1000/s/375823816851/scratchpad/hand/17_supplies/f12zoom.png and f15zoom.png.
- **Correct figure:** About 160 kHz event rate at 0.13 A (TI figure 12, 3.3 V curve, read by eye, roughly 145 to 185 kHz), not 368 kHz. Each event carries about 0.8 uC, the same as one triangle peaking near 0.9 A. Ripple is about 30 mV (27 to 36 mV) on the printed 18.7 uF, and could reach about 50 mV once the ceramics lose capacitance under DC voltage. The lesson's 10.7 mV hand figure and 12 mV model figure are both too low by about 3x.

### 17_supplies: Heat in the 12 V chip. The README says 'about 32 °C above the board at 48 V in'.

- **Lesson's hand figure:** (12.09 V x 0.673 A) x (1/0.91 - 1) = 805 mW, less 61 mW in the coil = 744 mW in the chip, x 43.4 °C/W (RθJA) = 32 °C. The script adds it to the 60 °C ambient.
- **Lesson's simulation:** -
- **Independent figure:** Same sum: 32.3 °C, using RθJA, junction to ambient (BK12 p5, table 5.4). Figure 5-2 (48 V curve at 0.67 A) reads closer to 92 % to my eye, which gives 28 °C. Above the board, using ΨJB = 16.3 °C/W from the same table: about 12 °C.
- **Why they differ:** The README says 'above the board', but the figure uses junction-to-ambient. The script itself is consistent (ambient plus rise). The efficiency reading is within by-eye error.
- **Does it matter:** No PASS/FAIL changes (about 92 °C against the 125 °C budget). The wording should be 'above the surrounding air (TI's test board)'. The board-referred rise is about 12 °C.
- **Third check (high confidence):** Both hand calculations get the same number: 32 °C. They disagree only on what the number is measured from.

1. The table. I read the LM5164 datasheet (docs/datasheets/lm5164.pdf, p5, table 5.4 Thermal Information, DDA package):
   - RθJA, junction to ambient: 43.4 °C/W
   - RθJB, junction to board: 16.1 °C/W
   - ΨJB, junction to board: 16.3 °C/W

   The script's THETA12 = 43.4 (run.py line 161, commented "junction to air") is the junction-to-ambient figure.

2. The script. It computes tj = T_AMBIENT + in_chip * theta, with T_AMBIENT = 60 °C (an allowance). It prints the result as "C of rise, junction 92 C". So the script itself is consistent: the 32 °C rise is measured from the surrounding air.

3. My own arithmetic.
   - Loss: 12.09 V x 0.673 A x (1/0.91 - 1) = 805 mW.
   - Coil: 0.673² x 0.135 Ω (DCR12, run.py line 155) = 61 mW.
   - Chip: 805 - 61 = 744 mW.
   - Rise above the air: 744 mW x 43.4 = 32.3 °C.
   - Rise above the board: 744 mW x 16.3 (ΨJB) = 12.1 °C. Using RθJB (16.1) gives 12.0 °C.

4. The error. README line 70 says "about 32 °C above the board at 48 V in". That label is wrong. 32 °C is the rise above the air around TI's test board, not above the board. Measured from the board, the rise is about 12 °C.

5. The efficiency reading. Reading 92 % instead of 91 % off figure 5-2 gives 28 °C instead of 32 °C. That is within by-eye error. 91 % is the more cautious reading, so it can stay.

6. Outcome. No PASS or FAIL changes: the junction is about 92 °C, against the 125 °C budget (150 °C limit minus 25 °C). Only the README wording needs fixing.
- **Correct figure:** About 32 °C above the surrounding air: 744 mW x RθJA 43.4 °C/W, for TI's test board (LM5164 datasheet p5, table 5.4). Measured from the board, it is about 12 °C (744 mW x ΨJB 16.3 °C/W). The junction is about 92 °C at the 60 °C ambient allowance, so it still passes.

### 18_can: 2 Mbit/s SENDING margin (own bit seen before the fast sample point)

- **Lesson's hand figure:** 47 ns (t_dsp 361.1 ns - loop 313.9 ns, where loop = 2x18.5 + 210 + 11.3 + 2 clocks SYNC); not simulated
- **Lesson's simulation:** -
- **Independent figure:** 19 ns. In fpga/can/can_fd.v the bus is driven "one clock into each bit": bd_r is set at the clock where tq becomes 0, and can_tx is updated at the next clock (lines 172-173), so launch is at E1. smp = (tq == DSP-1 = 12), b <= rs[1] at E13, and rs[1] then holds the pin from E11. Budget = 10 clocks = 277.8 ns. Analog loop = 18.5 + 210 + 18.5 + 11.3 = 258.3 ns (ISO p20; CAN p8 tPROP(LOOP) 210 ns; 1 kohm x 8 pF to 0.8 V). 277.8 - 258.3 = 19.4 ns
- **Why they differ:** The lesson's sum treats the bit as launched at tq=0. The RTL launches one clock (27.8 ns) later, so the lesson is one clock optimistic. It does count the two synchroniser clocks correctly.
- **Does it matter:** PASS is unchanged (still > 0), but the spare is less than half the stated figure. This matters if fast sending (tx_brs) is ever switched on: the note's 'the 47 ns above is all the room there is' should read about 19 ns.
- **Third check (high confidence):** This is a third derivation, made by stepping through the register transfers in fpga/can/can_fd.v. No simulation was run. The only thing run was a one-line python arithmetic check.

Call the clock edge where bd is true (tq == bt_last = DBT-1 = 17) E0.
- At E0, tq becomes 0 and bd_r becomes 1 (lines 153, 157). So after edge Ek, tq = k.
- The bus is driven only "if (bd_r)" (lines 173-176), so can_tx takes wb_r at E1. The bit leaves the FPGA pin at E1, not E0.
- The sample flag smp = (tq == sp_last = DSP-1 = 12) is true between E12 and E13, so b <= rs[1] at E13 (line 148).
- rs is a two-stage shift register, rs <= {rs[0], can_rx} (line 140). rs[1] just before E13 is the can_rx value captured at E11.
- So the node's own bit must be settled at the pin by E11. If it arrives just after E11, b gets it at E14, which is too late.
- The time from launch to the deadline is therefore E11 - E1 = 10 clocks = 10 x 27.78 = 277.8 ns.

The analog loop has the same parts both calculations use: isolator 18.5 + driver chip loop 210 (tPROP(LOOP), CAN p8) + isolator 18.5 + the pin's RC 11.3 (1 kohm into 8 pF falling to 0.8 V) = 258.3 ns. The margin is 277.8 - 258.3 = 19.5 ns.

The lesson (sim/18_can/run.py lines 243, 252, 262) computes own = DSP*TQ - (analog + SYNC*TQ) = 361.1 - 313.9 = 47.3 ns. That budget is 13 - 2 = 11 clocks, which assumes the bit leaves at E0 (tq = 0). The RTL launches it one clock later, at E1. Its two synchroniser clocks are counted correctly.

So the second calculation is right and the lesson is one clock optimistic. The PASS result does not change (19 ns > 0). But the README line "47 ns to spare when sending" and the run.py note "the 47 ns above is all the room there is" should say about 19 ns. Both calculations, and mine, leave out the FPGA's clock-to-out and input setup times, which would take a little more from that 19 ns.

I did not check whether the "- TQ" rounding term in the 1 Mbit/s cable formula (line 257) was meant to cover the same one-clock launch delay. That is a separate question.
- **Correct figure:** About 19 ns (19.5 ns): a budget of 10 clocks, 277.8 ns, less the 258.3 ns analog loop. The lesson's 47 ns is one clock (27.8 ns) too high. It still PASSes.

### 18_can: 2 Mbit/s RECEIVE margin from another of these boards (cases a and b)

- **Lesson's hand figure:** (a) 218 ns, (b) 45 ns, so 45 ns. The sample is taken as t_dsp -/+ 1 clock = 12 to 14 clocks after the bit's start at the pin. Planted case: DSP 13 -> 15 gives -10 ns, FAIL.
- **Lesson's simulation:** -
- **Independent figure:** (a) 163 ns, (b) 129 ns, so 129 ns. The bit lengths agree: short = 500 - 5.9 - 50 (tBIT(BUS) 450, CAN p9) - 50 (dtREC) - 5.9 - 3.4 = 385 ns; long = 500 + 5.9 + 25 + 20 + 5.9 + 9.1 = 566 ns. The sample point differs. On an r->d edge the RTL loads tq <= SYNC+1 two clocks after the pin is captured, so tq=0 lines up with the pin edge (to within 1 clock). The sample (b <= rs[1] at E_DSP) then reads the pin from E_(DSP-2) = E11, which is 10 to 11 clocks (277.8 to 305.6 ns) after the pin edge. (a) 277.8 - (500 - 384.8) = 163 ns. (b) (500 - 65.9) - 305.6 = 129 ns. With DSP = 15: (b) = 73 ns, still positive.
- **Why they differ:** The lesson's sample instant ignores that the synchroniser delay is compensated in the bit alignment (tq <= SYNC+1) and then shows up again as rs[1] lag at the sample. The pin-referred sample point is (DSP - SYNC) clocks, 61 %, not 72 %. The figures differ by 2 to 3 clocks.
- **Does it matter:** PASS is unchanged. However, the printed 45 ns, and the planted 'DSP 15 -> FAIL' that is meant to show the check can fail, both rest on this sample-point model. Under the RTL as written, DSP = 15 would still pass. It also changes the choice of DSP: there is room to sample later on receive, while sending (above) is the tight side. The same analysis applies to the 1 Mbit/s sample point: 27 of 36 clocks at the pin, 75 %, not 81 %.
- **Third check (high confidence):** Third derivation: a clock-by-clock trace of fpga/can/can_fd.v (lines 88-98, 140-169, 185-186). No simulation was run.

Notation: the pin's r->d edge is caught by rs[0] at clock edge E0, so it happened somewhere in (E-1, E0].
- rs <= {rs[0], can_rx} and rs_was <= rs[1] mean rs[1] goes dominant at E1 while rs_was still holds recessive. So edge_ (= rs_was && !rs[1]) is true in (E1, E2].
- At E2 the code sets tq <= SYNC+1 = 3, on a hard sync, or on a resync inside the jump limits. A nominally placed edge gives edge_ at tq = 2, which is not greater than SYNC, so tq is left alone. Either way the counter settles at tq = k during (E(k-1), E(k)]. tq = 0 is therefore the clock in which the pin edge fell. The SYNC+1 load is exactly the synchroniser's delay compensation, and the comment on line 61 says so.
- The sample: smp = (tq == DSP-1 = 12) holds in (E11, E12], and at E12 the code does b <= rs[1]. rs[1] in that clock holds can_rx as caught at E10. So the pin is read 10 to 11 clocks after its edge: (DSP-3) to (DSP-2) clocks, 277.8 to 305.6 ns.
- The lesson instead puts the sample at t_dsp -/+ 1 clock, 12 to 14 clocks. That leaves out the 2-clock rs[1] lag that comes back at the sample after the bit alignment has already cancelled it.

Bit lengths: both hand figures agree, and I checked them against run.py lines 266-272. The short bit is 384.8 ns and the long one 565.9 ns, which leaves the dominant bit before the long one at 434.1 ns. In the Figure 7-4 pattern the last sync edge is at the start of the five dominant bits. bd reloads tq every 18 clocks, and 18 x 27.78 ns is exactly 500 ns, so the sample offset inside the bit carries over unchanged with no oscillator error.
- (a) 277.8 - (500 - 384.8) = 162.6 ns
- (b) 434.1 - 305.6 = 128.5 ns
- With DSP = 15, (b) = 434.1 - 361.1 = 73.0 ns

The lesson's own formulas reproduce 218.1 ns and 45.2 ns, which confirms its numbers come from the 12-to-14-clock model.

Effect on the lesson:
- PASS is unchanged.
- The printed 45 ns is pessimistic for case (b). Case (a)'s 218 ns is optimistic: the true figure is 163 ns.
- The planted check in README note [27] (DSP 13 -> 15 gives -10 ns, FAIL) does not show a real failure. Under the RTL as written, DSP = 15 still receives with 73 ns to spare.

I did not re-derive the send-side 47 ns, which uses its own loop model with SYNC added in. I did not re-check the datasheet rows either (tBIT(BUS) and dtREC on CAN p9). Both hand figures already agreed on those, and the disagreement does not depend on them.

Files: /home/elliot/Projects/fpga-motor-controller-board/fpga/can/can_fd.v, /home/elliot/Projects/fpga-motor-controller-board/sim/18_can/run.py (lines 262-280), /home/elliot/Projects/fpga-motor-controller-board/sim/18_can/README.md (lines 59-71, 189-191).
- **Correct figure:** (a) 163 ns, (b) 129 ns, so the minimum is 129 ns (not 45 ns). With DSP = 15: (a) 218 ns, (b) 73 ns, so it still passes and the planted -10 ns FAIL is not real.

### 18_can: 1 Mbit/s longest cable, two boards arbitrating (worst / typical)

- **Lesson's hand figure:** 15 m worst, 35 m typical: (805.6 - 2 x 313.9 - 27.8) / 2 / 5 ns/m
- **Lesson's simulation:** -
- **Independent figure:** 17.8 m worst, 37.4 m typical. A launches at E1; B's bit clock lines up on the arrival at B's pin (SYNC compensated) and B launches at its E1, which is 0 to 1 clock after arrival. A reads the pin at E27. Budget 26 clocks = 722.2 ns >= 2 x 258.3 (analog loops, no SYNC) + 27.8 (rounding) + 2 x cable x 5 ns/m, giving 17.8 m. Typical analog loop 160.3 ns gives 37.4 m.
- **Why they differ:** The lesson's 2 x loop counts the 2-clock synchroniser twice (once is compensated by tq <= SYNC+1) and omits the 1-clock late launch. Net, it is 1 clock conservative.
- **Does it matter:** No. The check (> 5 m) passes either way, and the lesson's figure is the safe side.
- **Third check (medium confidence):** Third derivation: I went through fpga/can/can_fd.v one clock edge at a time. Nothing else touches the signals on the way to the pins. tang25k_top.v and dual_top.v pass can_rx straight through and only AND and tri-state can_tx, with no extra flip-flops.

Label the clock edges Ek, where tq becomes k at edge Ek.

(1) When does A drive its bit? At E0, bd (tq == 35) sets bd_r. At E1, can_tx <= bit (lines 174-176). So A's pin changes at E1.

(2) When does A read its pin? smp is tq == sp_last == NSP-1 == 28. At E29, b <= rs[1]. rs[1] was loaded at E28 from rs[0], and rs[0] was loaded at E27 from can_rx (line 140). So the pin is effectively read at E27. That gives a window of 26 clocks between A's launch and A's read.

(3) When does B drive its bit, relative to A's edge? A's edge reaches B's pin at time p. B's rs[0] catches it at the first edge F >= p, so F is 0 to 1 clock after p. rs[1] goes low at F+1, and rs_was is still 1. At F+2, edge_ is true and tq <= SYNC+1 = 3 (line 186; the late-edge resync on line 162 does the same thing). So B's E0 is at F-1 and B's E1 is at F. B drives its pin 0 to 1 clock after the edge arrived, and its 2-clock synchroniser is cancelled by the SYNC+1 preset.

Putting it together: A drives at 1 clock, B sees it and drives at most 1 clock after it arrives, and A reads at 27 clocks. So d_AB + d_BA <= 25 x 27.78 = 694.4 ns, where each d is the analog path only: isolator + driver + isolator + the pin's RC. Each board's analog loop is 2 x 18.5 + 210 + 11.3 = 258.3 ns at the most (160.3 ns typical), plus the cable each way. That gives 17.78 m at the worst and 37.38 m typical.

The lesson (run.py lines 252-258) subtracts 2 x (analog + 2 clocks of SYNC) + 1 clock from 29 clocks. That takes away 5 clocks where the code above takes away 4, leaving 24 clocks: 15.0 m / 34.6 m.

When the bus is late, A's own resync only moves its sample later, so it cannot undo B's dominant bit; the 25-clock budget stands.

So the second hand calculation's model and figures are right, and the lesson's stated limit is 1 clock conservative. This does not matter for the result. The check (more than 5 m) passes either way, and the lesson's figure is on the safe side.

Two caveats.
- Neither calculation counts the FPGA's input and output buffer delays, flip-flop setup time, or the small clock difference between the two boards. I did not read datasheet figures for these, so they are unverified. They are likely a few ns each, which would pull 17.8 m down somewhat but probably not below 15 m.
- The lesson's spare clock may cover these delays, but its text gives the spare clock a different meaning: it calls it "one clock of rounding" and counts SYNC in both loops. That is why I give medium confidence rather than high.

Nothing was run except one python arithmetic line in /tmp/claude-1000/s/375823816851/scratchpad/hand/18_can.
- **Correct figure:** 17.8 m worst, 37.4 m typical. The budget is 25 clocks = 694.4 ns for both boards' analog paths plus the cable there and back: (694.4 - 2 x 258.3) / 2 / 5 ns/m = 17.8 m, and with the typical 160.3 ns path, 37.4 m. The lesson's 15 m / 35 m uses 24 clocks, so it is one clock (27.8 ns, about 2.8 m) short, on the safe side.

### 18_can: Dominant bus level, 'weakest driver the datasheet allows', both end resistors (60 ohm)

- **Lesson's hand figure:** 1.68 V (4.2 V behind 90 ohm, fitted through 1.5 V at 50 ohm and 1.4 V at 45 ohm); sim agrees within 2 %
- **Lesson's simulation:** -
- **Independent figure:** 1.50 V. CAN p6 VOD(DOM) gives 1.5 V minimum over the whole range 50 ohm <= RL <= 65 ohm, so a compliant driver may give exactly 1.50 V at 60 ohm. A stiff 1.5 V source meets every VOD row (1.4 V at 45-70 ohm, 1.5 V at 2240 ohm). With one resistor or none, the weakest is likewise about 1.5 V, not 2.39 V or 4.18 V. The arithmetic of the lesson's own Thevenin reproduces: 1.677 / 2.395 / 4.183 V.
- **Why they differ:** The datasheet row is a range of loads, not a point at 50 ohm. The two-row Thevenin is one compliant driver, not the weakest.
- **Does it matter:** No change to PASS (a receiver needs 0.9 V, CAN p7), but the wording 'weakest' overstates the margin by 12 %. With a 1.5 V start, the no-resistor let-go is also shorter (about 6 us); still more than 1 bit, so that conclusion holds.
- **Third check (high confidence):** I worked it out a third way, straight from the datasheet table, with no source model. I extracted TCAN1044A-Q1 (SLLSFJ3D) p6 with pdftotext. Its VOD(DOM) rows are: 1.5 V minimum (3 V max) for 50 ohm <= RL <= 65 ohm; 1.4 V minimum (3.3 V max) for 45 ohm <= RL <= 70 ohm; 1.5 V minimum (5 V max) at RL = 2240 ohm. RL = 60 ohm lies inside the first row's range, so the datasheet guarantees only 1.5 V there. A driver that gives exactly 1.5 V at 60 ohm is compliant: a stiff 1.5 V source meets every minimum and stays under every maximum. So the weakest allowed level at 60 ohm is 1.50 V.

The lesson (run.py lines 36, 128, 192-193; README line 44) treats the first row as a single point at 50 ohm. It fits one Thevenin source through 1.5 V at 50 ohm and 1.4 V at 45 ohm, which gives 4.2 V behind 90 ohm. I re-evaluated that source in scratch arithmetic: 1.68 V at 60 ohm, 1.76 V at 65 ohm, 4.04 V at 2240 ohm. Every one of these is above the datasheet minimum for the same load. So it is a compliant driver, but not the weakest, and calling it 'the weakest chip the datasheet allows' is wrong. The lesson's arithmetic is right for its own model (1.677 / 2.395 / 4.183 V reproduce). The mistake is in the model: it overstates the guaranteed level by about 12 % at 60 ohm, and by much more with one resistor or none, where the guarantee is only about 1.5 V.

The conclusion does not change: 1.5 V is still more than the 0.9 V a receiver needs (CAN p7). I did not check the reviewer's let-go estimate of about 6 us for the no-resistor case. It depends on the starting level, so it should be redone with a 1.5 V start, but the README's conclusion (a bus with no end resistor fails, so the jumper must be fitted) holds whichever start is used. I ran no lesson script or simulator, only scratch arithmetic. The datasheet text is in /tmp/claude-1000/s/375823816851/scratchpad/hand/18_can/p6.txt.
- **Correct figure:** 1.50 V between the wires at 60 ohm (both end resistors) for the weakest driver the datasheet allows. The lesson's 1.68 V is what one compliant driver gives, not the weakest. For one resistor or none, the guaranteed floor is likewise about 1.5 V (the 2240 ohm row), not 2.39 V or 4.18 V. PASS against the 0.9 V receiver threshold (CAN p7) still holds.

### 18_can: Letting go, NO end resistor: time for the far end to fall under 0.5 V

- **Lesson's hand figure:** 12.1 us: tau = 253 pF x 22.5 kohm = 5.7 us, x ln(4.18 / 0.5); sim 12 us within 15 %
- **Lesson's simulation:** -
- **Independent figure:** 10.8 to 24.2 us. CAN p7 gives RID (differential input resistance) 40 to 90 kohm and RIN (single-ended) 20 to 45 kohm. These are the same resistors seen two ways (RID about 2 x RIN). One node is therefore 40 to 90 kohm between the wires, and two nodes 20 to 45 kohm. Slowest case: tau = 253 pF x 45 kohm = 11.4 us, x ln(4.19 / 0.5) = 24.2 us.
- **Why they differ:** The netlist and the hand sum put RIN-to-mid on each wire AND RID across the pair (node_r = RID || 2 x RIN = 45 kohm), which halves the node's differential resistance. Hand and sim match only because both carry the same double count.
- **Does it matter:** No. Every figure is many bit times, so 'a bus with no end resistor does not work' stands. The stated 12 bit times is not the worst case; it can be about 24.
- **Third check (medium confidence):** Third way, measured at the pins. TCAN1044A-Q1 (SLLSFJ3D) p7 gives two rows. RID, the differential input resistance, is 40 to 90 kohm. RIN, the single-ended resistance on CANH or CANL, is 20 to 45 kohm. Both are measured from outside the chip. Whatever the chip's inside looks like, one node must therefore show RID between its two pins. It must not show less than 40 kohm or more than 90 kohm.

The lesson's node (sim/18_can/run.py line 198) puts RIN = 45k from each wire to `mid` and also RID = 90k across the pair. In the no-resistor case `mid` is a fixed 2.5 V source, so between the pins this node shows 90k in parallel with (45k + 45k), which is 45 kohm. That is half the RID maximum. Line 131 says the "at most" values are being used. The hand sum on line 210 copies the same structure: node_r = 1 / (1/RID + 1/(2 RIN)). So the hand sum and the simulation agree with each other only because both carry the same double count. Neither checks the model against the datasheet.

The lesson's node also misses the single-ended row. With CANL held at mid, CANH sees 45k in parallel with 90k, which is 30 kohm, not 45k.

RID max = 2 x RIN max and RID min = 2 x RIN min. That fits a common bias network: one resistor per wire to the bias point, seen once single-ended and twice in series differentially. So the right model is either RIN to mid on each wire, or RID alone, not both.

Arithmetic, a single small python run in the scratchpad. The capacitance is the lesson's own: c_all = TD/Z0 + 2((CI + C_ESD)/2 + CID) = 253.3 pF. The driver is the lesson's: 4.2 V behind 90 ohm.
- Lesson's model (45k per node, 22.5k for two nodes): tau 5.70 us, v0 4.183 V, t = 12.11 us. This reproduces the lesson's printed 12.1 us.
- Corrected, RID max (90k per node, 45k for two): tau 11.40 us, v0 4.192 V, t = 11.40 x ln(4.192/0.5) = 24.24 us.
- Corrected, RID min (40k per node, 20k for two): tau 5.07 us, t = 10.76 us.

The lesson's 12.1 us does fall inside the true range, 10.8 to 24.2 us. But the script's comment says it uses the "at most" values, and the "twelve bit times" in the README (lines 48 to 50) is presented as the figure. With the datasheet's maxima the time is about 24 us. So the claim as stated is wrong by a factor of 2.

What does not change: the lesson's conclusion. Every case is many bit times (the bit is NBT x TQ, about 1 us), so "a bus with no end resistor does not work, fit the jumper" stands. The other lines in section 1 also use node_r, but there it barely matters: in the dominant-level lines the end resistor or the 90 ohm driver dominates, and in the none case v0 is 4.18 V against 4.19 V.

What this check does not cover:
- I did not run the simulation. Per the task, I relied on the README's printed results and on rebuilding the hand figures.
- I did not see the chip's internal bias network. The datasheet gives only the pin-level rows, and the argument above rests on those rows.
- Files read: /home/elliot/Projects/fpga-motor-controller-board/sim/18_can/run.py (lines 128 to 236), /home/elliot/Projects/fpga-motor-controller-board/sim/18_can/README.md, and /home/elliot/Projects/fpga-motor-controller-board/docs/datasheets/tcan1044a-q1.pdf p7.
- **Correct figure:** 10.8 to 24.2 us. The slowest case, with the datasheet's maximum resistance, is 24.2 us, about 24 bit times at 1 Mbit/s. The lesson's 12.1 us is half of that.

### 18_can: Letting go, both end resistors: far end under 0.5 V after the driver lets go

- **Lesson's hand figure:** 25 ns (the cable delay alone), sim 32 ns, tolerance 30 % (limit 32.5 ns)
- **Lesson's simulation:** -
- **Independent figure:** About 31.5 ns: 2.5 ns for the TXD stimulus ramp to cross mid-scale + about 0.7 ns for the switch-control RC (100 ohm x 10 pF) + 25 ns cable + 2 x 60 ohm x 22.5 pF x ln(1.68 / 0.5) = 3.3 ns for the two ends' RC edges
- **Why they differ:** The hand figure leaves out the stimulus timing and the two RC edges that are in the model. The 28 % gap goes unexplained, against the rule 'explain any remaining gap'.
- **Does it matter:** Not PASS/FAIL today, but the line passes with about 0.5 ns to spare under a 30 % tolerance that is absorbing an explainable 6.5 ns. A fuller hand sum would allow a tight tolerance.
- **Third check (high confidence):** I read sim/18_can/run.py (the bus() netlist builder, lines 194-205, and the let-go check, lines 220-229) and the README. I ran no simulation. The arithmetic was a single python3 -c in /tmp/claude-1000/s/375823816851/scratchpad/hand/18_can.

What the model actually does:
- Time is measured from T_REC, the start of a 5 ns TXD ramp from 0 to 1 (PWL). The B-source flips 'dom' to 0 once txd passes 0.5, which is 2.5 ns in.
- 'dom' then falls through Rdom 100 ohm and Cdom 10 pF (tau 1 ns).
- The switches are SW(vt=0.5, vh=0.1), so they open when the control falls below vt - vh = 0.4 V. That takes 1 ns x ln(1/0.4) = 0.92 ns. The reviewer's 0.7 ns used 0.5 V and ignored the hysteresis. Either way it is small.
- So the driver really lets go about 3.4 ns after T_REC.

The third derivation, a wave picture:
- The driver is 4.2 V behind 90 ohm (both from CAN p6 rows, as the script solves them), so the bus sits at 1.677 V.
- Each node puts 22.5 pF across the wires: 25 pF per wire to ground, two in series make 12.5 pF, plus 10 pF between the wires.
- When the switch opens, the near end is a 28 mA current step into 120 || 120 ohm || 22.5 pF. That launches a down-step shaped by one RC pole, tau = 60 ohm x 22.5 pF = 1.35 ns.
- After TD = 25 ns that wave meets the far end: a matched 120 ohm with the same 22.5 pF, which is a second pole of the same 1.35 ns.
- With two equal poles, the far end crosses 0.5 V when 1 - e^-x(1+x) = 1 - 0.5/1.677, which gives x = 2.45, or 3.3 ns. The reviewer's 2 x tau x ln(1.68/0.5) gives nearly the same number by a different, approximate route.

Total: 2.5 + 0.92 + 25 + 3.3 = 31.7 ns, against 32 ns simulated. So the reviewer's ~31.5 ns is right to within the 0.5 ns time step.

The lesson's 25 ns is only the cable term. It leaves a 28 % gap (6.7 ns), which the 30 % tolerance absorbs and the lesson never explains. close() is relative to the hand figure, so the limit is 32.5 ns, and the line passes with under 1 ns to spare.

Today's PASS/FAIL does not change: the bus does let go in far less than a tenth of a bit. But the hand figure does not describe what is simulated, which breaks the rule 'explain any remaining gap'. A fuller hand sum would allow a tolerance of a few per cent.

A minor wording issue: the README says 'recessive 32 ns after the driver lets go', but the timer starts at the TXD edge. The model's switch actually opens about 3.4 ns later, so the bus is recessive about 28 ns after the driver lets go.

Not covered: the 0.5 ns maximum time step and the first-sample-below detection add up to about 0.5 ns of uncertainty. The near-end node's 22.5 k ohm receiver resistance is ignored as negligible.
- **Correct figure:** About 31.7 ns from the start of the TXD edge, which matches the simulated 32 ns. It breaks down as 2.5 ns (TXD ramp to 0.5) + 0.92 ns (control RC down to the switch's 0.4 V off level) + 25 ns (cable) + 3.3 ns (two cascaded 1.35 ns RC poles, 1.68 V down to 0.5 V). The lesson's hand figure is 25 ns.

### 18_can: Same case with the far-side chips drawing typical current

- **Lesson's hand figure:** 'about 2 ms': 459 ohm x 5.1 uF x ln(5 / 2.25) = 1.87 ms
- **Lesson's simulation:** -
- **Independent figure:** 2.78 ms. RUN is only sure to be low below UVLO- = 1.7 V (ISO p7), and the stop wire's feed holds the rail toward Vinf = 5.5 x 481 / (10k + 481) = 0.25 V. tau = 5.1 uF x (10k || 2.7k || 585) = 2.34 ms; t = 2.34 ms x ln((5 - 0.25) / (1.7 - 0.25)) = 2.78 ms.
- **Why they differ:** The lesson's sum runs to the top of the undetermined band (2.25 V) and drops the stop wire's feed.
- **Does it matter:** No. It is a printed note, not a checked line, but the figure is about 40 % short of the worst case.
- **Third check (medium confidence):** My own derivation, done a third way, agrees with the challenger's 2.78 ms. I read the code and README only; no simulation was run.

1. How the circuit behaves. This is the case in sim/18_can/run.py lines 437-450 and README line 85: the cable's 5 V wire is broken and the stop wire is held at RAIL_MOST = 5.5 V. Current flows through R_SER (10k) into RUN_F, and the BAS16 diode clamps RUN_F to v5f plus one diode drop. RUN_F therefore always sits above the inverter's switching level, which scales with its supply. So the inverter keeps saying "run" and STOP_F stays low. In the model (line 343), STOP_F is also 0 when v5f is below G14_MIN_VCC, which again means "run". Channel C ("far side lost") outputs low while it works. So RUN = NOR(outb, farlost) stays high until one isolator channel gives its default. That is guaranteed only once v5f is below UVLO- = 1.7 V (ISO_UV, ISO p7 and p29 note 1). The 2.25 V figure is the earliest RUN can go low, not the latest.

2. Values. C_FAR = 4.7u + 4 x 100n = 5.1 uF (circuit.py lines 499-510 and 1117). R_FAR = 5 / (4.05 mA + 4.5 mA) = 585 ohm. R_BLEED = 2.7k and R_SER = 10k. The stop wire's feed is a Thevenin source: 5.5 V through 10k into a load of (2.7k || 585) = 481 ohm. That gives a final voltage of 0.252 V and a resistance of 10k || 2.7k || 585 = 459 ohm. tau = 2.34 ms.

3. The times:
- to 1.7 V: 2.34 ms x ln(4.748 / 1.448) = 2.78 ms
- to 2.25 V: 2.02 ms

The lesson's own formula (run.py line 450) puts 1/R_SER in parallel as though the 10k went to ground, but drops the 5.5 V it is fed from. It also stops at 2.25 V. The same line's checked worst-case figure, "within 21 ms" (t_stop_hand), runs to ISO_UV[0] = 1.7 V and does include the feed. The typical-current note is therefore inconsistent with the bound printed next to it. Its 1.87 ms falls outside the real range of 2.0 to 2.8 ms, and is about 33 % short of the worst case.

Severity is low. It is a printed note, not a checked line, and the bounding figure of 21 ms for chips drawing nothing is right. Leaving the diode's drop out overstates the feed slightly, which makes 2.78 ms a little long, so it is a safe upper figure.
- **Correct figure:** about 2.8 ms at the latest (2.78 ms to 1.7 V). The time RUN goes low lies between 2.0 ms (2.02 ms to 2.25 V) and 2.8 ms, so 1.87 ms is below even the earliest case.

### 19_encoder_ports: Voltage between the wires with nothing plugged in, receiver inputs at their least resistance (both 4k; +4k/-17k; +17k/-4k; +4k/- open), as the README states it, plus the README headline '20 PASS, 2 FAIL, exit code 1'

- **Lesson's hand figure:** README 'What else it shows' and finding 30: 0.48 V (both 4k), +68 mV (4k/17k), +1.55 V (17k/4k), -133 mV (4k/open), so 2 lines FAIL
- **Lesson's simulation:** -
- **Independent figure:** circuit.py now has the + pull-up at 2.2k (line 672), - at 4.7k/4.7k. Both 4k: 3.3x4/6.2 = 2.129 V minus 3.3/4.7 x (4.7||4.7||4) = 1.039 V, giving +1.09 V. 4k/17k: 2.129 - 1.450 = +0.68 V. 17k/4k: +1.88 V. 4k/open: 2.129 - 1.65 = +0.479 V. All HIGH, so the unequal-inputs line passes. The 4.75 V line prints OPEN (circuit.OPEN line 1333 has the entry, 100 mW < 250 mW), so no line fails
- **Why they differ:** The README's body and headline still give the 4.7k figures from before decision 42 q. Only its last section (+479 mV worst) uses the board as drawn. The script reads circuit.py, so its output would differ from what the README tells the reader
- **Does it matter:** No PASS/FAIL change in the script. The README's headline (2 FAIL, exit 1) and its level figures are wrong for the board as drawn. This is the narration a future reader will trust.
- **Third check (high confidence):** Third derivation: I treated each wire as a divider, which the code's levels() also does. + wire: 3.3 x Ri+ / (R_P + Ri+). − wire: 3.3 x (4.7k || Ri−) / (4.7k + 4.7k || Ri−). With the jumper made the result is the same, because the 4.7 nF in series carries no steady current. I worked it for R_P = 2.2k and R_P = 4.7k.

- R_P = 4.7k gives +478 mV, +68 mV, +1.546 V and −133 mV. These match the README's 'What else it shows' (lines 73-79) and finding 30 (lines 192-193) exactly. So the README's figures are for the old resistor.
- R_P = 2.2k gives +1.090 V, +0.679 V, +1.883 V and +0.479 V. This matches the challenger.

The board as drawn uses 2.2k:
- board/dual/circuit.py, around line 672: R(enc, "2.2k", "+3V3", p_net, note="encoder {sig} bias, +"), with 4.7k/4.7k on the − wire.
- board/decisions.md 42 q records the 4.7k to 2.2k change and says 'lesson 19 passes all 22 lines'.
- run.py reads R_P from circuit.PARTS (line 102), so its printed numbers follow circuit.py.

The datasheet input resistance used (4 kΩ least, 17 kΩ typical, no maximum) was confirmed from docs/datasheets/am26lv32e.pdf, p5, 'ri Input resistance'.

The two FAILs are also stale:
- Finding 30: the unequal-inputs line needs every case HIGH. With 2.2k all six cases are over 200 mV, so it passes.
- Finding 32: run.py lines 432-436 pass the 4.75 V line when circuit.OPEN holds an entry containing 'encoder' and '4.75 V' and the watts are under half. circuit.OPEN has 'the encoder's 5 V at the switch's 610 mA limit is 4.748 V ... against the 4.75 V asked', and 0.61² x 0.27 = 100 mW against 250 mW. Decision 42 s records this OPEN status.

What is wrong in the README:
- The headline (lines 13-20: 2 FAIL, exit 1).
- 'What else it shows', lines 73-79: 0.48 V, +68 mV, −133 mV UNDEFINED.
- Item 1, line 106: '0.48 V with both receiver inputs at 4 kΩ'.
- Line 131's '22' is consistent with the new count.
- Only the 'Applied 2026-12-10' paragraph (lines 204-206) and the 42 s paragraph describe the current board.

The open-collector speed figures (4.7 kΩ, 0.77 µs, 314 kHz) are stale too. The README says so itself.

Not verified: I did not run the script, as the task instructed. The PASS count of 22 rests on decision 42 q's statement and on the code's logic, not on a fresh run.
- **Correct figure:** With the board as drawn (+ wire pulled up by 2.2k, − wire 4.7k up and 4.7k down), nothing plugged in, jumper made or cut: both inputs 4k: +1.090 V. +4k/−17k: +0.679 V. +17k/−4k: +1.883 V. +4k/− open: +0.479 V. All read HIGH. The 4.75 V line prints OPEN and passes (circuit.OPEN has the entry, and the resistor takes 100 mW of its 0.5 W, under half). So the expected result is 22 PASS, 0 FAIL, exit code 0, not '20 PASS, 2 FAIL, exit 1'. This assumes the simulation still agrees with the hand sum within 1 %, as it did before. Not run here.

### 19_encoder_ports: Open-collector rising edge delay and speed limit (2 m, 200 pF), including the README motor table

- **Lesson's hand figure:** README table and text: 4.7k, 0.77 us, 314 kHz, 5065 'no (1382 lines)'. The proposal and run.py's model with 2.2k give 0.36 us and 648 kHz. The run.py report text still says an open-collector encoder 'is not [within the limit], on the fast ones'
- **Lesson's simulation:** -
- **Independent figure:** With 2.2k and the receiver unloaded: tau = 0.44 us; t = 0.44 x ln(3.285/1.45) = 0.36 us; f = 1/(4 x (27.8 ns + 0.36 us - 1.6 ns)) = 648 kHz. That agrees with the script, but it leaves out the receiver input. With + at its least 4k and - open (the case the lesson itself calls worst for levels): the + wire tends to 2.129 V through 1.42k, so tau = 0.284 us and t = 0.284 x ln(2.129/0.279) = 0.58 us, giving 415 kHz. With - at 17k: 0.42 us, 556 kHz. The 5065 at 464 kHz is then still NO (1829 lines at most). The 6374 (292 kHz) is yes
- **Why they differ:** The hand and the simulation both model the open-collector edge with no receiver input resistance (pair(x, False) with ri=None). Finding 30 showed that unequal inputs matter, and they also slow this edge. The README table was not redone after 2.2k
- **Does it matter:** No check changes: the line compares sim with hand using the same model. The design claim changes: the README proposal says the limit rises to 648 kHz, which would put all five motors in. The worst-case figure (415 kHz) keeps the 5065 out. The report sentence 'not, on the fast ones' is false under the script's own 648 kHz figure but true under the worst case.
- **Third check (high confidence):** My third derivation reproduces the second hand calculation ("mine"). The lesson's figures are wrong or stale in three places.

Inputs checked:
- board/dual/circuit.py lines 672-674 give the + pull-up as 2.2k, and the − wire 4.7k over 4.7k, so VN = 1.65 V.
- run.py line 124 gives C_CABLE = 200 pF and R_OC = 10 ohm (both allowances).
- docs/datasheets/am26lv32e.pdf p5 gives the threshold as +-0.2 V. It gives the input resistance ri as 4 kΩ minimum and 17 kΩ typical (other input at 0 V), with no maximum.

The third method: each wire is replaced by a single equivalent source and resistance (its Thevenin equivalent), and every corner of the datasheet's ri range is tried in one plain python3 -c arithmetic run in the scratchpad. No simulator or lesson script was run.
- No receiver load (what run.py's pair(x, False) with ri=None models): tau 0.44 us, rise 0.360 us, fall 1.64 ns, 648 kHz. This matches the script and the README proposal.
- + at 4k, − open: the + wire heads for 3.3 x 4/6.2 = 2.129 V through 2.2k||4k = 1.419k, so tau = 0.284 us. It must reach 1.85 V, which takes 0.575 us, giving 416 kHz. The 5065 can then use at most 1834 lines.
- + at 4k, − at 17k: 0.421 us, 559 kHz.
- + at 17k, − open: 0.389 us, 603 kHz.
- Both at 17k: 0.322 us, 719 kHz.
- Both at 4k: 0.246 us, 923 kHz.
- Pattern: a load on the + wire slows the edge because it lowers where the wire settles. A load on the − wire speeds it because it lowers the threshold.

The figures given in the task are right to within rounding (415 vs 416 kHz, 1829 vs 1834 lines, 556 vs 559 kHz).

Why the lesson is wrong:
1. The README speed section still shows 4.7k, 0.77 us and 314 kHz, and its motor table was worked out from those. The README says itself (finding 30, "Applied 2026-12-10") that these are the old figures, but the table was never redone, so as printed it is wrong for the board as drawn.
2. The proposal says the open-collector limit "rises to 648 kHz". That figure leaves out the receiver's input resistance. The lesson itself treats + at 4k with − open as the worst case for levels (finding 30). The datasheet gives no maximum ri and no promise that the two inputs match, so that corner is allowed. At that corner the limit is about 416 kHz, so 648 kHz is an optimistic, best-case figure, not a limit.
3. The run.py line 326 report sentence is fixed text: "An open-collector one is not, on the fast ones". Under the script's own f_oc of 648 kHz, all five motors (464 kHz at most) would print "yes", so the sentence contradicts the script's own numbers. It is true only under the worst-case 416 kHz.

What still holds:
- No check changes. The close(t_up, t_up_hand, 0.05) line compares the simulation and the hand calculation within one model with no receiver load, so it stays consistent.
- The 5065 stays "no" for open-collector over 2 m, as the old table said, but the reason and the numbers are now about 416 kHz and 1834 lines, not 314 kHz and 1382.

What this does not cover: the encoder's own output capacitance and its leakage current, cable capacitance other than the 200 pF allowance, and the effect of ri on the falling edge (that edge is about 2 ns, so it does not matter).

Files: /home/elliot/Projects/fpga-motor-controller-board/sim/19_encoder_ports/README.md (lines 51-63 and 195-206), /home/elliot/Projects/fpga-motor-controller-board/sim/19_encoder_ports/run.py (lines 147-156, 276-281, 288 and 326), /home/elliot/Projects/fpga-motor-controller-board/board/dual/circuit.py (lines 672-674).
- **Correct figure:** With the 2.2 kΩ pull-up fitted, 200 pF of cable, and the receiver's inputs at their datasheet limits (+ at 4 kΩ, − open), the rising edge is about 0.58 us late (tau = 1.42k x 200 pF = 0.284 us, t = 0.284 x ln(2.114/0.279)). The speed limit is about 416 kHz, so the 5065 at 464 kHz is NO (1834 lines at most) and the 6374 at 292 kHz is yes. The script's 0.36 us / 648 kHz only holds with both receiver inputs left out, and it is the optimistic end. With both inputs typical (17k, 17k) the edge is 0.32 us and the limit 719 kHz. With + at 4k and − at 17k it is 0.42 us and 559 kHz.

### 19_encoder_ports: Time for a pair to read HIGH after an encoder holding it LOW (-2 V) is unplugged, jumper made

- **Lesson's hand figure:** README: 31 us. circuit.py: settles in (4.7+2.35)k x 4.7 nF = 33 us
- **Lesson's simulation:** README: 31 us (4.7k era)
- **Independent figure:** tau = (2.2k + 2.35k + 120) x 4.7 nF = 21.9 us. vd(t) = 1.65 - 3.65 x (4550/4670) x e^(-t/tau). Starts at -1.91 V and crosses +0.2 V at t = 21.9 x ln(3.556/1.45) = 19.7 us, in one edge
- **Why they differ:** The README and the circuit.py comment use the old 4.7k pull-up. The formula itself is the same as mine
- **Does it matter:** No PASS/FAIL change (sim and hand both follow R_P). The stated figure is out of date by 37 %.
- **Third check (high confidence):** I ran nothing except one line of arithmetic, in /tmp/claude-1000/s/375823816851/scratchpad/hand/19_encoder_ports.

Board values: in board/dual/circuit.py lines 672-674 the + wire pull-up (R_P) is 2.2k. It was changed from 4.7k on 2026-12-10, decisions 42 q. The - wire is held by 4.7k up and 4.7k down, which is 1.65 V through 2.35k. The end resistor is 120 ohm (R_T) in series with 4.7 nF (C_T). The receiver reads high above +0.2 V. The netlist run.py last wrote, sim/19_encoder_ports/enc_unplug.cir, already has Rap = 2200, and its time step is TAU_T/2000 = 10.97 ns, so TAU_T = 21.9 us. The code is using 2.2k.

Third derivation, a Thevenin loop:
- Replace the - wire's divider with 1.65 V behind 2.35k. The loop is then 3.3 V, R_P, R_T, C_T, 2.35k, 1.65 V. That is 1.65 V net driving R_tot = 4670 ohm into a capacitor that starts at -2 V.
- The capacitor voltage is vc(t) = 1.65 - 3.65 e^(-t/tau), with tau = 4670 x 4.7 nF = 21.95 us.
- The receiver sees the capacitor plus the drop on R_T: vd = vc + i R_T = 1.65 - 3.65 x (4550/4670) x e^(-t/tau).
- At t = 0, vd = -1.906 V. It reaches +0.2 V at t = 21.95 x ln(3.556/1.45) = 19.69 us. It rises without turning back, so the receiver changes once.
- This is the same formula as t_high_hand in run.py line 231, and the same as the challenger's.

The same formula with R_P = 4.7k gives tau = 33.7 us and t = 30.5 us. That is the README's "31 us". The circuit.py comment's "(4.7 + 2.35) kohm x 4.7 nF = 33 us" is also the old value, and it leaves out the 120 ohm. So the README (line 80) and the circuit.py comment (line 582) both still give the 4.7k-era figure. The README itself says its open-collector figures are old until the speed section is redone; this unplug figure is stale in the same way and has no such note.

This is a stale figure, not a wrong method. The check in run.py takes R_P from circuit.py, so its hand calculation and simulation both follow the change. No PASS or FAIL changes. Only the stated 31 us (and 33 us) is about 37 % too long. The correct value is about 19.7 us to read high, with a time constant of 21.9 us.

Not covered:
- I did not rerun the simulation, so there is no new simulated figure.
- The receiver's own input resistance (4 kohm or more, RX p5) is left out here, as it is in the lesson's unplug case.
- **Correct figure:** tau = (2.2k + 2.35k + 120) x 4.7 nF = 21.9 us; the pair reads HIGH about 19.7 us after the unplug, in one edge (not 31 us; circuit.py's 33 us should be about 22 us)

### 19_encoder_ports: Planted case: the old pair (plain 120 ohm, nothing plugged in)

- **Lesson's hand figure:** README: 28 mV
- **Lesson's simulation:** -
- **Independent figure:** run.py's levels(plain=True) uses R_P from circuit.py, now 2.2k: 1.65 x 120/(2200+2350+120) = 42 mV. The real old circuit (4.7k) gives 1.65 x 120/7170 = 28 mV
- **Why they differ:** The planted case now mixes the new 2.2k pull-up with the old plain 120 ohm, so it is no longer 'the pair as it was'
- **Does it matter:** It still reads UNDEFINED (< 200 mV), so the planted line still passes. The README figure and the line's description are inaccurate.
- **Third check (medium confidence):** I checked this a third way by solving the two-node network directly, not with the Thevenin shortcut. The + node goes to 3.3 V through R_P. The - node goes to 3.3 V through 4.7k and to ground through 4.7k. 120 ohm joins the two nodes, and the receiver inputs are open. With R_P = 4.7k the gap between the wires is 27.6 mV. With R_P = 2.2k it is 42.4 mV. This matches both earlier hand calculations exactly.

Which pull-up the planted case uses:
- In sim/19_encoder_ports/run.py, levels(plain=True) and pair('old', ..., plain=True) both take R_P from circuit.py (run.py line 102).
- circuit.py now sets the + bias to "2.2k" (line ~673, decision 42 q).
- The generated netlist sim/19_encoder_ports/enc_levels.cir line 70 reads 'Roldp v33 oldp 2200.0'.

So the planted case's own hand figure and its simulation agree with each other at about +42 mV. But the circuit they model is a mix: the new 2.2k pull-up with the old plain 120 ohm. That is not "the pair as it was until 2026-12-10", which is what run.py line 225 prints, and README line 11 says the old circuit is kept as planted cases.

README line 100's "28 mV" is correct as history: it describes the real old circuit, with 4.7k, from the run before the change, and circuit.py line 576 repeats it. So the 28 mV figure is not wrong for the circuit it describes. What is inaccurate is the planted case. It no longer reproduces the old circuit, and if rerun it would print +42 mV, not the 28 mV the README attaches to the old circuit.

The planted check still does its job: 42 mV is under the 200 mV threshold, so it reads UNDEFINED and the line passes. The error is in what the line and the README say it models, not in whether the test can fail. The fix would be for the plain=True path to use the old 4.7k pull-up, or for the label to state the mix.

Confidence is medium because the README's own 28 mV statement is historically right. The inaccuracy is in the planted case's description and the value it now produces.
- **Correct figure:** The planted case as the script now runs it gives +42 mV (1.65 x 120/(2200+2350+120) = 42.4 mV). The real pre-2026-12-10 circuit, with a 4.7k pull-up, gives 27.6 mV, about 28 mV. Both are UNDEFINED, under 200 mV.

### 19_encoder_ports: Peak current, power and energy in the 0.27 ohm series resistor during a dead short at the connector (2 us)

- **Lesson's hand figure:** circuit.py and README: 5/0.355 = 14 A 'at most', 53 W for 2 us, 0.1 mJ. For the 0.22 ohm proposal: 16 A
- **Lesson's simulation:** -
- **Independent figure:** The port's own 10 uF sits on the switch side of the resistor (net ENC_SW) and discharges straight through it. Initial current = 5 V/(0.27 + 0.01 short) = 17.9 A, so peak 0.27 x 17.9^2 = 86 W. The two-capacitor solution gives 13.4 A at 2 us and 0.12 mJ over the 2 us. With 0.22 ohm: 21.7 A peak, 104 W, 0.13 mJ
- **Why they differ:** The 14 A figure treats the switch's 85 milliohm as in series with the resistor from the start. The lesson's own two_caps model puts the 10 uF between the two resistances, which contradicts it
- **Does it matter:** No check: the pulse rating is already listed as not verified. The figure to compare with a pulse rating is about 27 % higher in current and 61 % higher in peak power than stated. This matters when choosing the resistor, or between 0.27 and 0.22 ohm.
- **Third check (high confidence):** The topology is not in doubt. The lesson's own netlist in sim/19_encoder_ports/run.py, short() at lines 381-388, puts the port's 10 uF (Co, 3 milliohm ESR) on node 'out'. The switch (RDS 85 milliohm, a B-source) runs from v5 to out, and Rs runs from out to the shorted pin. circuit.py line 658 agrees: the 10 uF is on M<n>_ENC_SW, the switch's output, ahead of the resistor. Both capacitors start at 5 V, so when the short closes the switch carries nothing at first. The resistor sees the 10 uF's full 5 V straight away. So 5/(0.27+0.085) = 14 A is not an "at most". The switch's 85 milliohm only joins the path after the 10 uF has sagged.

Third derivation: I solved the two-capacitor, two-resistor circuit in closed form with my own eigenvalues. I used C5 = 59 uF and 103 uF (the latter after the audit's two 22 uF), Co = 10 uF, RDS = 0.085 ohm, and a 0.01 ohm short.
- With 0.27 ohm: the current starts at 5/0.28 = 17.9 A, with a fast time constant of about 0.59 us. The resistor's peak power is 86 W. At 2 us the current is 13.4 A (13.6 A with 103 uF). Energy in the resistor over 2 us is 0.120 mJ (0.121 mJ).
- With 0.22 ohm: 21.7 A, 104 W, 15.4 A at 2 us, 0.134 mJ.
- The lesson's figures (14.1 A, 53.6 W, 0.107 mJ) are in effect the current reached at about 2 us, presented as the maximum.

One refinement to the second calculation. The short model's 20 nH plus 3 milliohm ESR gives an L/R time of about 71 ns against the 0.59 us decay. A rough filtered estimate puts the true simulated peak near 16 to 17.7 A, so about 70 to 85 W. That is still well above "14 A at most, 53 W".

So the lesson understates the peak current by roughly 15-27 % and the peak power by roughly 30-60 %. Energy is only about 12 % low (0.12 against 0.107 mJ). The 0.22 ohm proposal's "16 A, not 14 A" is the same mistake: its true start is 21.7 A. This is a wording and figure error in circuit.py lines 614 and 622 and in README lines 128 and 218. No check fails because of it, and the pulse rating is already flagged "not verified". It matters only when the figure is compared with a resistor's pulse rating.

I ran no simulation. The arithmetic is in /tmp/claude-1000/s/375823816851/scratchpad/hand/19_encoder_ports/h.py.
- **Correct figure:** Peak current in the resistor at the start of the short is about 17.9 A (5 V / 0.28 ohm), and 0.27 x 17.9^2 = 86 W. The 20 nH short inductance brings the simulated peak down to about 16-17.7 A, or 70-85 W. Current at 2 us is about 13.4 A. Energy over 2 us is about 0.12 mJ. With 0.22 ohm: 21.7 A, 104 W peak, 0.13 mJ.

### 19_encoder_ports: Differential pair voltage just after an edge (ground-shift line)

- **Lesson's hand figure:** 2 x 120/(120 + 40) = 1.50 V; settled 1.96 V (README)
- **Lesson's simulation:** min > 0.95 x 1.5 V, in a run where the driver never switches and the capacitor starts empty
- **Independent figure:** In real quadrature the 4.7 nF is charged to the previous level (about -1.99 V; settled, with 2.2k: 1.993 V at 0 V, 1.993 at +3.5 V, 1.999 at -8.5 V shift). At the edge: vd = 2 - (2 + 1.99) x 40/160 = 1.00 V, decaying back toward 2 V with tau = 160 ohm x 4.7 nF = 0.75 us
- **Why they differ:** The hand assumes an uncharged capacitor. Only the first edge after power-up sees that. The simulation steps the ground, not the data, so it cannot see this
- **Does it matter:** Not a PASS/FAIL change: 1.0 V is far above 0.2 V. The stated '1.5 V is left just after an edge' is wrong for every edge after the first, and the check's 0.95 x 1.5 V floor does not test an edge. The settled 1.96 V figure is the 4.7k one; the 2.2k figure is 1.99 V, well within the 8 % tolerance.
- **Third check (high confidence):** Third derivation: a nodal solve, not the series-divider shortcut, in /tmp/claude-1000/s/375823816851/scratchpad/hand/19_encoder_ports. It is a two-node linear solve using the values in circuit.py: 2.2k to +3V3 on the + wire, 4.7k/4.7k on the - wire, 17k receiver inputs, and 120 ohm in series with 4.7 nF across the pair (circuit.py lines 668-674 and 1217). It uses the lesson's driver allowance: 2.5 +/- 1 V behind 20 ohm per wire. The capacitor is modelled as a voltage source equal to the previous settled differential voltage.

Results at ground shifts of 0, +3.5 and -8.5 V:
- Settled high: 1.995, 1.993 and 1.999 V.
- Settled low: -1.966, -1.968 and -1.961 V.
- Rising edge after a settled low: 1.012, 1.010 and 1.017 V.
- Edge from an empty capacitor: 1.500, 1.498 and 1.503 V.
- Falling edge after a settled high: about -0.98 V.

So the lesson's 2 x 120/160 = 1.50 V is exactly the empty-capacitor case. That happens only on the first edge after power-up. On every later edge the capacitor still holds about -1.97 V, and the step leaves 2 - (2 + 1.97) x 40/160, about 1.0 V. This agrees with the 'mine' calculation. At high encoder rates the capacitor is only partly charged, so the value lies between 1.0 and 1.5 V. 1.0 V is the worst case.

The simulation cannot see this. In run.py, shift() never switches the driver: Vhi and Vlo are fixed relative to cm. pair() starts the capacitor at ic=0 because charged=None. The check cm['d'].min() > 0.95 x vid_edge therefore tests start-up from empty, not a data edge.

Not a PASS/FAIL change: 1.0 V is well above the receiver's 0.2 V threshold, which run.py takes from RX p5. The datasheet was not reopened here. The question is only network arithmetic. The narration is still wrong in two places:
1. README line 85 says 1.5 V is left just after an edge. It should be about 1.0 V for edges in normal running, and 1.5 V only for the first edge.
2. README line 86 says 1.96 V once charged. That is the 4.7k pull-up value. With 2.2k, run.py's vid_hand is the high-state minimum, 1.993 V. The low state is about -1.97 V. The 1.96 V matches the 4.7k pull-up value of 1.960 V, which shows the README was not updated after finding 32 changed R_P.

No lesson script or simulator was run. The figures are from the code, the stored enc_shift_diff.cir and single-process arithmetic.
- **Correct figure:** Just after a data edge in normal running, with the 4.7 nF already charged to the previous level: about 1.0 V between the wires. By node analysis with bias and receiver loads included, it is +1.01 V on a rising edge after a settled low and -0.98 V on a falling edge after a settled high, at 0, +3.5 and -8.5 V of ground shift. It recovers toward the settled level with tau of about 160 ohm x 4.7 nF = 0.75 us. The 1.50 V figure holds only for the first edge after power-up, when the capacitor is empty. With R_P = 2.2k the settled level is 1.993 V high and -1.966 V low; README's 1.96 V is the old 4.7k figure.

### 20_module_socket: README part 3 says 'Writing and chip-select times have ten times what they need'

- **Lesson's hand figure:** ten times what they need (README, section 3); the run.py check itself only tests have > need
- **Lesson's simulation:** -
- **Independent figure:** TQ = 1/36 MHz = 27.78 ns. Data setup and hold: 2 TQ = 55.6 ns against 1.5 ns and 2 ns (37x, 28x). CS low before the first rising edge: 2 TQ = 55.6 ns against 3.5 ns (16x). Last falling edge to CS high: 1 TQ = 27.8 ns against tD_CKCS 6 ns (4.6x). CS high: GAP 22 x TQ = 611 ns against tWH_CSZ 200 ns (3.1x). Limits are from ADS7038 SBAS979C p6. I read the clock counts myself from ads7038_link.v (S_GAP, S_SHIFT, S_LATCH).
- **Why they differ:** The wording, not the arithmetic. Every figure the script prints is right, but two of the five timings have only 3x to 5x margin, not 10x.
- **Does it matter:** No PASS/FAIL changes, because all five still pass with room. It is a sentence that overstates the margin, so it should read 'at least three times'.
- **Third check (high confidence):** Third derivation: I traced each edge cycle by cycle through the state machine in fpga/dual/rtl/ads7038_link.v (DIV=4, GAP=22) instead of relying on the counts given in the comments. TQ = 1/36 MHz = 27.78 ns.
- Chip select falls on the S_GAP edge where div==GAP-1. That edge also resets div to 0. sclk rises on the S_SHIFT edge where div==DIV/2-1=1, which is 2 clocks later. So CS before the first rising edge is 2 TQ = 55.6 ns.
- mosi changes on the falling-edge clock (div==DIV-1). The next rising edge comes 2 clocks later and the next change 2 clocks after that, so data setup and hold are each 2 TQ = 55.6 ns.
- The last sclk fall (div==DIV-1, bits==1, which moves to S_LATCH) is followed on the next edge by cs_n<=1 in S_LATCH. That is 1 TQ = 27.8 ns.
- S_LATCH and S_HOLD set div to 0 and raise CS. S_GAP lowers it again at div==GAP-1, which is GAP clocks later: 22 TQ = 611 ns.
I checked the limits in docs/datasheets/ads7038.pdf, page 6: tSU_CKDI 1.5 ns, tHT_CKDI 2 ns, tSU_CSCK 3.5 ns, tD_CKCS 6 ns, tWH_CSZ 200 ns. These match the ADC dict in run.py.
The margins come out as 37x, 28x, 16x, 4.6x and 3.06x. The script only tests have > need, and every one passes, so no PASS/FAIL changes. But the README sentence in part 3 (line 53), "Writing and chip-select times have ten times what they need", is wrong for two of the five: the CS-high pulse has only about 3x and last-edge-to-CS-high has about 4.6x. Only the wording is wrong; every figure the script prints is correct. The reviewer is right.
- **Correct figure:** Smallest margin 3.06x (CS high: 22 x 27.78 ns = 611 ns against tWH_CSZ 200 ns), then 4.6x (1 TQ = 27.8 ns against tD_CKCS 6 ns). The other three are 16x to 37x. The sentence should read "at least three times what they need".

### 23_thermal_dual: Sink-to-air needed for 30 A on both channels all day, and the 30 A / 2.0 C/W cell (limited by the board under the gate driver staying below 114 C)

- **Lesson's hand figure:** 2.18 C/W, with the sink temperature standing in for the board under the driver (30 A at 2.0 C/W: junction 113 C, sink 107 C, a pass)
- **Lesson's simulation:** -
- **Independent figure:** About 1.75 to 2.0 C/W. The 114 C limit is right: 130 - 2.29 W x 7.1 C/W (DRV8353 p11 psi-JB, p16 TOTW) = 113.7. But the driver's own 1.9 to 2.3 W has to pass through the board and a pad to reach the sink. Its exposed pad is 5.15 x 5.15 mm (DRV8353 mechanical page). A pad of 0.5 mm at 3 W/m/K over that area, plus thermal vias, puts the board under the driver roughly 5 to 15 C above the sink. My figure for the vias alone is larger, 27 to 53 C with 9 to 16 vias, but the copper planes spread the heat, so I used the smaller range. That gives (113.7 - rise - 40) / 33.8 W = 2.03 C/W for a 5 C rise, 1.89 for 10 C and 1.74 for 15 C. At 2.0 C/W and 30 A the sink is at 107 C, so the board under the driver is at about 112 to 122 C, at or over the 114 C limit.
- **Why they differ:** The model sets the board under the driver equal to the sink temperature. The driver's own path to the sink (its centre pad, the vias, its share of the pad) is not in the network, and 'What this does not cover' does not list it. The lesson's 30 A figures (34.1 W total, 1.78 W per MOSFET) agree with mine.
- **Does it matter:** Yes, for a design choice. It changes layout requirement e (the sink spec for 30 A all day) and the 2.0 C/W column of the 'current held' table (32 A at 40 C would drop to about 28 to 30 A). No script line fails, because the check compares the network with a hand formula that share this assumption.
- **Third check (medium confidence):** Checked against the files (read-only, nothing run). In run.py, sink_limit() and sink_needed() test t_sink <= drv_board_warn, and the docstring says "The sink's temperature stands for the board's: the board is no cooler than the sink". So the model treats the board under the driver as being at the sink's temperature. That is a lower bound on that board temperature, not an estimate of it. The README's "does not cover" list includes "All the other parts' heat is put into the sink. That is the safe side for the MOSFETs", but that choice is the unsafe side for the driver, and the list never says so. The limit is right: DRV8353 p11 gives psi-JB = 7.1 C/W (48-pin column) and p16 gives TOTW min = 130 C, so 130 - 2.29 x 7.1 = 113.7 C. The arithmetic is right too: (113.7 - 40) / 33.8 W = 2.18.

I worked the driver's own path a third way, as a disc-shaped heat source on a copper sheet that loses heat into the sink through the pad. Inputs: 210 um of copper at 390 W/m/K, 50 to 100 % of it unbroken; pad conductance 3/0.5 mm = 6000 W/m2/K; source radius 2.7 to 3.95 mm (the exposed pad up to the 7 x 7 mm body). The heat spreads about 2.6 to 3.7 mm and the resistance comes out at 0.94 to 1.94 C/W. At 1.92 W that is a 2 to 4 C rise, the floor even with ideal vias and a pad directly under the driver. Ideal is unlikely. The footprint (board/channel/footprints.py, TI p95) has 12 vias of 0.2 mm under a 4.6 x 4.975 mm pad, not 5.15 mm square or 9 to 16 vias of 0.3 mm. With the lesson's own 25 um wall that is 298 C/W per via, 24.9 C/W for all 12, or 48 C if all the heat took that route. The pins and the top-layer copper take some of it round, but a rise of 5 to 15 C is believable. The lesson also gives each MOSFET only its own 162 mm2 of pad, so it is not clear there is any pad under the driver at all.

Sink needed: (113.7 - rise - 40) / 33.8 gives 2.15 / 2.09 / 2.03 / 1.89 / 1.74 C/W for a rise of 1 / 3 / 5 / 10 / 15 C. That agrees with the other calculation's 1.75 to 2.0. Requirements e (2.18 C/W) and f (board under the driver below 114 C) can only both hold if the rise is zero, which no real layout gives, so e is optimistic.

Two things soften this. First, the 114 C limit uses the driver's heat at the 60.3 V trip (2.29 W), while the sink sums use 50.4 V (1.92 W). That hides about 2.6 C of margin, enough to cover the ideal-case rise but not a realistic one. Second, the size of the error depends on a layout and a sink outline that are not yet fixed, which is why confidence is medium rather than high. The other calculation's description of the gap is right: it changes requirement e and the 2.0 C/W column of the current-held table (32 A at 40 C becomes roughly 28 to 31 A), and no check catches it because the network and the hand formula make the same assumption.
- **Correct figure:** About 2.0 C/W (likely range 1.75 to 2.1) for 30 A all day. 2.18 is only an upper bound that assumes the driver's path to the sink has zero resistance. Even with an ideal pad under the driver and perfect vias, its 1.92 W puts the board 2 to 4 C above the sink, which already means 2.09 to 2.12 C/W. The footprint's real 12 vias of 0.2 mm push it lower. At 2.0 C/W and 30 A the 113.7 C limit has only about 6.7 C of margin, so whether that cell passes depends on the layout.

### 23_thermal_dual: Shunt rating above 70 C terminal temperature (OPEN item 6)

- **Lesson's hand figure:** OPEN: 'Bourns's curve for hotter terminals is a drawing and was not read'; 6 W is good only at a 70 C terminal
- **Lesson's simulation:** -
- **Independent figure:** The CSS2H-2512 datasheet's derating curve (Terminal Temperature Derating Curve, p3) is labelled at 70 C (100 %) and 130 C, on a 0 to 170 C axis. Read as a straight line from 100 % at 70 C to 0 at 170 C, which board/dual/circuit.py line 1319 already uses citing 'CSS2H p3': allowed power = 6 x (170 - T)/100. For 1.2 W the terminal may reach 150 C; for 0.9 W, 155 C; for the half rule at 2.4 W, 130 C. The board under the hottest parts is held to 114 to 125 C by the other limits, so the shunts pass with margin.
- **Why they differ:** The lesson treats the curve as unread, while another project file reads it from the same page. Both cannot stand.
- **Does it matter:** Yes, for the OPEN list. OPEN 6 can mostly be closed: at 60 to 70 A turning the shunts are inside the derated rating wherever the MOSFETs and drivers are inside theirs. No PASS/FAIL changes.
- **Third check (high confidence):** Third derivation: I rendered page 3 of docs/datasheets/bourns_css2h-2512.pdf to an image at 150 dpi and read the "Terminal Temperature Derating Curve" directly from it. pdftotext also returns the axis and the two labels as text. The curve is a plain piecewise-linear drawing:
- flat at 100 % power ratio from 0 C up to a dashed marker labelled "70 °C";
- a straight line from there down to 0 % at about 170 C on the 0 to 180 C axis;
- a second dashed marker labelled "130 °C", which meets the line at 40 %.

That second marker settles the end point without having to read the axis. A straight line from 100 % at 70 C that is at 40 % at 130 C loses 60 % in 60 C, so it reaches 0 % at 170 C. That gives allowed power = 6 W x (170 - T)/100 for T from 70 to 170 C, the same formula board/dual/circuit.py's OPEN list already uses, citing "CSS2H p3". As a check, (170 - 130)/100 = 0.40, which is the marker.

Terminal temperature limits that follow (scratchpad arithmetic):
- 0.9 W (60 A turning): 155 C
- 1.2 W (70 A turning): 150 C
- 2.4 W (the half rule for 1.2 W): 130.0 C
- 2.45 W (70 A held still, the full rating): 129.2 C
- 2.888 W (76 A held): 121.9 C for the full rating, 73.7 C for the half rule. These match circuit.py.
- 4.9 W (the half rule at 70 A held): 88.3 C, also matching circuit.py.

So "mine" is right. The lesson's OPEN 6 has the curve wrong in two ways: it says the curve "is a drawing and was not read", and it treats 6 W as good "only at a 70 C terminal". The curve is readable, with two labelled points, and another file in the project already reads it from the same page. 6 W holds up to 70 C and falls linearly above that.

The lesson's numbers are not wrong. Its shunt watts (0.9 to 1.2 W turning) and its PASS/FAIL results stand. Only the open item's wording and conclusion are stale. Three places would need updating: sim/23_thermal_dual/run.py lines 76 and 771-772 (cite p3 and work out the derated rating), and README lines 293-296 and 391 (add p3).

Caveats on "mine":
1. Its "close OPEN 6" applies to turning currents only. Held still (one shunt carrying the full DC), circuit.py's own OPEN item is still open: the half rule fails above 73.7 C at 76 A and above 88.3 C at 70 A.
2. Closing it assumes the shunt terminal sits no hotter than the board limits the README sets elsewhere: 114 C under a driver, 118 C under the 12 V regulator, and the 125 C junction limit. Nothing has worked out the shunt terminal's own temperature. circuit.py only assumes 82 C. Even so, 150 to 155 C at 0.9 to 1.2 W leaves wide margin. At the half rule the 130 C limit sits just above the 125 C junction limit, so even on that reading "with margin" is thin.
- **Correct figure:** Derated rating = 6 W x (170 - T_terminal)/100 for 70 to 170 C (CSS2H p3: 100 % to 70 C, 40 % at the 130 C marker, 0 % at 170 C). Turning at 60 to 70 A (0.9 to 1.2 W per shunt), the terminal may reach 155 to 150 C, or 130 C under the half rule. Held still at 70 A (2.45 W) the limit is 129 C; the half rule holds to 88.3 C.

### 23_thermal_dual: Bus capacitor ripple when held still at 70 A (still_others in run.py: 'no ripple to speak of in the capacitors')

- **Lesson's hand figure:** 0 W in the capacitors when held still
- **Lesson's simulation:** -
- **Independent figure:** About 20 A RMS of ripple per channel. Duties under space-vector modulation: D_A - D_B = 1.5 x 70 A x (39 + 0.5 + 4.46 mOhm) / 50.4 V = 0.092. The bridge draws 70 A for 9.2 % of each period, so its input is 21.2 A RMS with 6.4 A DC: 20.2 A of ripple. That is 3.36 A in each of 6 capacitors, against the 2.98 A all-day rating, and 12 x 3.36^2 x 15 mOhm = 2.0 W.
- **Why they differ:** The hand assumption is wrong. With a small duty difference, a stalled bridge still pulls 70 A pulses from the bus.
- **Does it matter:** Not for the burst times: 2 W out of 108 W changes the 53 s figure by about 1 s. It does matter for OPEN 4: when held still the capacitors are also over their all-day rating, which the lesson does not say.
- **Third check (high confidence):** I checked this without running any lesson script. I read run.py lines 247-256 and 656-670, plus README sections 5 and "What it found", and did one line of Python arithmetic.

The lesson's own model of the held-still case already implies ripple. In still_watts, winding A carries 70 A out and B and C each carry 35 A back. still_share gives A's node a duty of 0.5 + x and gives B and C 0.5 - x, where x = 0.75*I*R/V_BUS. So D_A - D_B = 1.5*I*R/V. R is 39 mOhm (motor) + 0.5 mOhm (shunt) + 2.7 mOhm x 1.65 (hot on-resistance) = 43.96 mOhm, and V_BUS is 50.4 V. That gives D_A - D_B = 0.0916.

The third derivation looks at the switch states. The PWM pulses are centred (lesson 09 README, line 46). B and C share one duty, so in each period there are only three states: all high, all low, or A high with B and C low. In the first two, no current flows from the bus. In the third, the bus supplies i_A = 70 A. That state lasts D_A - D_B = 9.16 % of the period. So the bridge's input current is a 70 A pulse train:
- DC = 6.41 A
- RMS = 70 x sqrt(0.0916) = 21.2 A
- AC (ripple) = 70 x sqrt(D(1-D)) = 20.2 A per channel. The battery supplies the DC, so the capacitors must carry this AC part.

Using the lesson's own convention (all of it in the six electrolytics per channel, as with CAP_A_PER_A):
- 3.36 A each, above the 2.98 A all-day rating (run.py line 81)
- 12 x 3.36^2 x 15 mOhm = 2.04 W for the board

For comparison, turning at 70 A gives 5.78 A each and 6.0 W. So held still has less ripple than turning, but not zero. The comment "no ripple to speak of in the capacitors" (run.py line 670) is wrong, and still_others leaves out about 2 W.

The other hand calculation's figures are right. As it says, 2 W out of 108 W barely moves the 53/39/34 s burst times. What does matter: OPEN item 4 in the README should say that at 70 A held still the capacitors are also over their all-day rating (by about 13 %).

Caveats:
- The 1210 ceramics and the other channel's capacitors share the ripple. That would lower the current in each electrolytic. The lesson ignores this sharing for the turning case too.
- The ESR is the 100 kHz, 20 C figure.

Neither caveat brings the ripple to zero.
- **Correct figure:** Per channel the bridge draws 70 A for 9.16 % of each period: 6.4 A DC, 21.2 A RMS, 20.2 A of ripple. That is about 3.36 A in each of the 6 capacitors, over their 2.98 A all-day rating, and 12 x 3.36^2 x 15 mOhm = about 2.0 W for the board (6.0 W when turning at 70 A).

### 23_thermal_dual: Board heat with the bridges switching and no current

- **Lesson's hand figure:** 9.4 W, of which 3.2 W is the MOSFETs' stored charge (12 x 50.4 V x (332 + 189 nC) x 20 kHz / 2)
- **Lesson's simulation:** -
- **Independent figure:** About 8.6 W. With no current the body diodes never conduct, so the reverse-recovery charge (Qrr) is zero. Each leg has two hard edges per period, each costing V x Qoss. That is 50.4 x 189 nC x 20 kHz = 0.19 W per MOSFET, 2.29 W for twelve (IPB027N10N5 p4 table 6, Qoss max). 2.29 + 3.83 + 2.46 = 8.6 W.
- **Why they differ:** The charge term uses Qrr at full rating (332 nC at 100 A, p5 table 7) whatever the current. That is conservative while current flows. At zero current it is simply not there.
- **Does it matter:** No. It is a narrative figure, about 0.9 W too high, and on the safe side. No check uses it.
- **Third check (high confidence):** Lesson 23_thermal_dual is wrong here: no-current board heat is about 8.6 W, not 9.4 W. It is wrong on the safe side, by about 0.86 W, and no check depends on the figure. I did not run the lesson; the 9.4 W and its parts come from its README.

Where the lesson's figure comes from: sim/23_thermal_dual/run.py line 629 reports the no-current heat as 12 x fet_turning(0, I_GATE). At zero current, fet_parts (line 236) leaves only V x (Q_RR + Q_OSS) x f / 2 per MOSFET, once a period per pair. That gives 12 x 50.4 x 521 nC x 20 kHz / 2 = 3.15 W, which the README (lines 85-87) rounds to 3.2 W. Add 3.83 W for the gate drivers and 2.46 W for logic and the total is 9.4 W. That formula fits a bridge carrying current. There, one edge per period is hard switched and pays V x Qoss plus V x Qrr (Qoss: the MOSFET's output charge; Qrr: the stored charge the body diode gives back). The other edge is soft, because the load current swings the node itself.

Third derivation, at zero current:
1. No current means the body diode never conducts, so no charge is stored in it and Qrr is 0. The datasheet's 332 nC (ipb027n10n5.pdf p5 table 7) is measured at IF = 100 A and 100 A/us, conditions that do not exist here.
2. With no current to move the node during the dead time, the node stays where it was. Both edges of each half-bridge are therefore hard. Take the high side switching on with the node at 0 V:
   - The high side's own output capacitance dumps its stored energy Eoss into its channel.
   - The supply charges the low side's output capacitance, delivering V x Qoss. Of that, Eoss is stored and V x Qoss - Eoss is lost.
   - The total lost at that edge is V x Qoss. The opposite edge is the mirror case.
3. So each leg loses 2 x V x Qoss x f, which is V x Qoss x f per MOSFET. Qoss max is 189 nC at VDD = 50 V, VGS = 0 (p4 table 6, typical 142 nC). That gives 50.4 V x 189 nC x 20 kHz = 0.19 W per MOSFET and 2.29 W for twelve.
4. Total: 2.29 + 3.83 + 2.46 = 8.58, about 8.6 W.

This matches the second calculation exactly. Arithmetic, done as one-line Python (nothing stored in the scratchpad folder): the lesson's charge term is 3.151 W, the zero-current term is 2.286 W, and the difference is 0.865 W. That difference has two parts: the Qrr term the lesson includes (2.01 W) minus the second hard Qoss edge it leaves out (1.14 W).

Why the lesson's figure is counted as wrong: the README states 9.4 W as what the board makes (README line 85, run.py line 629), not as a bound. One of its parts is physically absent at zero current.

What this does not cover:
- Stray inductance, ringing, and a slower than instantaneous Coss charge. The lesson also ignores all three.
- Any small current that might flow in a real motor at zero command. With all three legs at equal duty the windings see no voltage, so there is none in this ideal case.
- The driver and logic figures, which were copied from the README without re-deriving them.
- **Correct figure:** About 8.6 W (2.29 W of charge loss in the twelve MOSFETs + 3.83 W gate drivers + 2.46 W logic), using datasheet maximum Qoss. Using typical Qoss (142 nC) the MOSFET part would be 1.72 W, about 8.0 W in all.

### 23_thermal_dual: Extra 12 V current if each driver's VM pin is fed from 12 V (the proposed circuit change)

- **Lesson's hand figure:** about 76 mA more from the 12 V regulator ('TI's sums')
- **Lesson's simulation:** -
- **Independent figure:** About 59 mA. Current into VM per driver = IVCP + IVGLS + IVM = 8.34 + 8.34 + 13 mA = 29.7 mA, so 59.4 mA for two drivers. The equations (26/45: PVCP = IVCP x (VVM + VVDRAIN)) mean the charge pump takes IVCP from VM and IVCP from VDRAIN. The lesson's 76 mA equals 2 x (2 x 8.34 + 8.34 + 13), so it counts the charge pump's VM draw twice.
- **Why they differ:** TI's equations give power, not current drawn from VM. The lesson's current appears to double-count the charge pump's draw from VM.
- **Does it matter:** Slightly, for the proposal. Lesson 17 found 12 V to be the rail with least margin, and the extra load is about 22 % smaller than stated. It is not a check line. The 0.78 W per driver at 12 V agrees with mine.
- **Third check (medium confidence):** This was worked out a third way: split TI's own power sums by which pin supplies each term, then checked against how the charge pump moves charge. No simulation was run; this was arithmetic only, in /tmp/claude-1000/s/375823816851/scratchpad/hand/23_thermal_dual/.

Sources (docs/datasheets/drv8353.pdf, SLVSDY6A):
- Page 76, "Dual Supply Power Dissipation", eq 45-47: PVCP = IVCP x (VVM + VVDRAIN); PVGLS = IVGLS x VVM; PVM = IVM x VVM. TI's worked example uses VM = 12 V and VDRAIN = 48 V, so these are the equations for the proposed change.
- Section 8.3.1.3 and Figure 29: the charge pump "operates from the VM and VDRAIN voltage supply inputs". It is referenced to VDRAIN, and its output is regulated to VDRAIN + 10.5 V. It works in full doubler mode only when VM is below 12 V.
- Same section: VGLS is a linear regulator fed from VM.
- Page 12: IVM is 13 mA at most. With VM = 12 V, VCP is 7.5 to 11.5 V above VDRAIN, which is below VM, so one push of the flying capacitor per cycle is enough.

Charge counting: in each cycle the flying capacitor's top plate is charged with q from VDRAIN, and that q goes out through VCP. Its bottom plate (CPL) is pushed up to VM, which takes q from VM, and that q later goes to ground. So the pump draws IVCP from VM and IVCP from VDRAIN. The input power is IVCP x VM + IVCP x VDRAIN, which is exactly TI's eq 45. The single VM term in eq 45 means one IVCP from VM, not two.

Splitting TI's sums by pin for one driver at 12 V (gate current 3 x 139 nC x 20 kHz = 8.34 mA):
- From VM (the 12 V rail): 8.34 mA (pump) + 8.34 mA (VGLS) + 13 mA (IVM) = 29.7 mA, or 0.356 W.
- From VDRAIN (the battery): 8.34 mA x 50.4 V = 0.42 W.
- Total: 0.78 W. This matches both the lesson's 0.78 W (run.py line 326) and the reviewer's figure.

So the 12 V rail gives 59.4 mA more for two drivers. The README's "about 76 mA" (line 306) is exactly 2 x (2 x 8.34 + 8.34 + 13) = 76.04 mA. It counts the pump's draw from VM twice, which is right for a ground-referenced doubler but not for TI's equation. No line in run.py computes the 76 mA, so it is prose only and no check line depends on it.

Caveat, and why confidence is medium: if the 12 V rail sags below 12 V, the pump may enter its doubler mode. It could then draw up to 2 x IVCP from VM, which would bring the figure towards 76 mA. TI does not give VM current against mode. But the README says the 76 mA comes from TI's sums, and TI's sums give 59 mA.

Effect: the extra 12 V load in the VM-on-12 V proposal is about 22 % smaller than the README says (59 vs 76 mA). Lesson 17 found 12 V to be the rail with least margin, so this matters a little for the owner's decision. It does not change any check line or the 0.78 W heat figure.
- **Correct figure:** About 59 mA for the two drivers: 2 x (8.34 + 8.34 + 13) mA = 59.4 mA. That is IVCP + IVGLS + IVM from VM for each driver, worst-case IVM. The README says about 76 mA.

