# Dry run of BRINGUP.md stage 1 (no power): what holds, what is wrong, what is missing

**What to take away.** Every point stage 1 asks you to touch can be reached on the board as laid out. All 429 parts sit on the top side, and there are no test points. Four of the fourteen expected readings are wrong or will mislead on a good board: 1.1, 1.5, 1.6 and 1.7. The cause is the same in each case. The script that writes the table counts resistors only, but the meter also turns on the MOSFETs' own diodes and the regulators' switches. Two faults that matter for safety cannot be caught as written: an open fuse, and a MOSFET gate whose driver pin is not soldered. Nothing says which way round the meter leads go, what the meter itself is allowed to apply, or what to do after a bad reading.

How this was checked (read-only, nothing run): I read `board/dual/BRINGUP.md` (lines 137 to 174) and `board/dual/bringup_check.py` (lines 95 to 340 and 600 to 640, where the stage 1 table is written). I listed every footprint's pads and nets from `board/dual/kicad/dual.kicad_pcb` with a short text parser (scratch file `fp.py` next to this report). I checked the parts against `board/dual/circuit.py`, and read the datasheets in `docs/datasheets/` for every rating used below.

**Fix the table in its script, not in BRINGUP.md.** `B["stage1"]` in `bringup_check.py` (lines 621 to 636) writes the table, and the Equipment row at line 594 likewise. If you edit BRINGUP.md by hand, `bringup_check.py` fails.

Terms used here:
- **Diode test:** a meter mode that pushes about a milliampere one way and shows the voltage it took. A silicon diode shows a few tenths of a volt one way and "OL" (over limit) the other way.
- **Body diode:** every power MOSFET has a diode built in, from its source to its drain. It conducts when the source is higher than the drain.
- **Red lead / black lead:** on ohms and diode test, the red lead is the positive one.

---

## 1. Can each point be reached?

| Row | Point the document names | Pad on the board (from dual.kicad_pcb) | Reachable? |
|---|---|---|---|
| 1.1 | battery + / battery − pads | J15 "BATTERY +" (BATT_P), J16 "BATTERY −" (GND): wire pads with 3.5 mm holes | yes |
| 1.2 | "12 V rail" | not named. Use C138 pad 1 (+12V) or L1 pad 2. Ground: C138 pad 2 or J16 | yes, but the document does not say where |
| 1.3 | "5 V rail" | not named. Use C145 pad 1 (+5V) or L2 pad 2 | yes, but not said |
| 1.4 | "3.3 V rail" | not named. Use C148 pad 1 (+3V3) or L3 pad 2 | yes, but not said |
| 1.5 | rail to rail | the pads above, and J15 (or any bulk capacitor's + pad) for the bus | yes |
| 1.6, 1.7 | "motor pads" | J1 to J3 (motor 1 A, B, C), J4 to J6 (motor 2): wire pads | yes |
| 1.8 | gate and source of Q1 to Q12 | D2PAK leads: pin 1 is the gate, pin 3 the source, the tab (pin 2) the drain (IPB027N10N5 p1). On the board: high side pin 1 = Mx_GH_y, pin 3 = Mx_PH_y; low side pin 1 = Mx_GL_y, pin 3 = GND | yes |
| 1.9 | "the 17 lines the module drives" | not named. The pull-downs are R7 to R12, R48, R49 (motor 1), R56 to R61, R97, R98 (motor 2) and R100 (WDT_KICK). The socket contacts (J12 and J13, DF40, 0.4 mm pitch) are reachable only with a needle probe under a magnifier | the resistor pads yes; the socket hardly |
| 1.10 | ENABLE (R6, R55) | R6 pad 1 = M1_EN, R55 pad 1 = M2_EN | yes |
| 1.11 to 1.14 | "CAN connector pins 1 to 5" | J7 and J8 are JST GH, 1.25 mm pitch. A meter probe cannot get into the housing. Use the parts instead: pin 1 +5V_F = R145 pad 1; pin 2 GND_F = R145 pad 2 or a J7/J8 mounting pad; pin 3 CANH = R104 pad 1; pin 4 CANL = J9 pin 2; pin 5 RUN_F_IN = R102 pad 1. Or use a mating GH cable with flying leads, which also tests the connector's solder joints | through parts, or a cable |
| 1.13 | "the jumper" | J9 "CAN END", a 2-pin 2.54 mm header (CAN_TERM, CANL) | yes |

There are two CAN connectors (J7 "CAN 1" and J8 "CAN 2"), wired in parallel for a daisy chain. The document says "CAN connector" as if there were one.

## 2. Step by step

### 1.1 Battery + to battery − (through F1)

- **Expected value:** 21.42 kΩ is right. It is four bus dividers of 85.7 kΩ each in parallel (R33/R34/R35, R82/R83/R84, R149/R150/R151, R155/R156/R157).
- **Error, the time:** "climbs for some seconds" is too short. The bus holds 1.255 mF: 12 × 100 µF, 16 × 2.2 µF, 2 × 10 µF and 2 × 100 nF, counted from the PCB. Across 21.42 kΩ that gives a time constant of up to 27 s, the same figure as the hazards table. Settling to within 1 % can take **about 2 minutes**.
- **Error, the fault column:** it lists only "stays near 0 Ω". F1 is the only part between J15 and the bus, so a missing or cracked fuse reads **open**. That reading is not listed, yet the row claims to prove "the fuse is fitted".
- **Lead direction not given:** red on J15. The other way round, the surge diode D4 (SMBJ58A, cathode on VBUS, `circuit.py` line 1200) and the twelve body diodes conduct, and the meter shows a diode, not a fault.

### 1.2 to 1.4 The rails to ground

- **Expected values:** 502.9 kΩ (R132 + R133) on the 12 V rail is consistent with the PCB. I did not re-derive 63.80 kΩ and 1.17 kΩ, because that needs the script's solver and running scripts was out of scope.
- **Missing, the probe points.** See the reach table.
- **Missing, the time on the 12 V rail.** 54.1 µF on +12V across 502.9 kΩ is a 27 s time constant, so about 2 minutes to settle. The 5 V rail (59 µF, 63.8 kΩ) takes about 17 s. The 3.3 V rail settles at once.
- **Error, "swap the leads".** The general rule above the table says to swap the leads when a reading looks low. On a rail, that drives the rail below ground at the meter's voltage. The ADS7038 allows −0.3 V on AVDD and DVDD (p4), and the SN74LVC1G74 allows −0.5 V (p5). The meter's current is small, and the parts' own diodes clamp it. But this is not within a datasheet rating. Keep red on the rail and black on ground, and do not swap.
- **Grey zone.** A reading well below "expect" but above the fault floor (15.9 / 3.2 / 18.4 Ω) proves nothing either way. It is normal for unpowered chips to load the meter. Note it, and watch stage 2's current.

### 1.5 Rail to rail

- **Error, the expected value is impossible.** "Each well over the two rails' own readings added" cannot happen. The resistance between two points can never be more than the sum of their resistances to a third point, here ground: the path through ground is always there. The correct expectation is **about the sum of your own two readings, or less**. From the resistors: 3.3 V to 5 V up to 64.97 kΩ, 5 V to 12 V up to 566.7 kΩ, 12 V to the bus up to 524.3 kΩ.
- **Missing, direction.** Red goes on the higher rail. The other way, each regulator's high-side switch has a diode from its output side to its input that conducts:
  - TPS62933 (12 V to 5 V): stated on p39, "discharges through the body diode of the high-side power MOSFET".
  - LM5164 (bus to 12 V): p13 gives an N-channel buck switch. That it has a body diode is general MOSFET physics; LM5164 p13 does not say so.
  - TLV62569 (5 V to 3.3 V): I found no sentence about this in its datasheet. Treat it as unverified.
- **A better test for a bridge:** if two rails are bridged, 1.3 and 1.4 (or 1.2 and 1.3) read the same as each other.
- **Settling:** 12 V to the bus charges both sets of capacitors, so wait about 2 minutes.

### 1.6 and 1.7 Motor pads to ground and to the bus

- **The resistor figures are right:** 85.70 kΩ (41.2 + 41.2 + 3.3 kΩ, e.g. R17 and its partners on M1_MOT_A), and 107.1 kΩ (85.7 + 21.42 kΩ, through ground).
- **Error, 1.7:** "107.1 kΩ, red lead on the bus" will not be seen. With red on the bus and black on the pad, the current goes bus → 21.42 kΩ → ground → **the low-side MOSFET's body diode** (source = GND, drain = pad) → pad. The meter shows something between about 21.4 kΩ and 107.1 kΩ, depending on its test voltage.
- **Error, 1.6:** with red on the pad, the **high-side body diode** (pad to bus) puts the bus dividers in parallel with the phase divider. The reading falls toward 17.1 kΩ (85.7 ‖ 21.42 kΩ). The table gives a flat "85.70 kΩ" with no "or less".
- **Gap, the shunts.** The 0.5 mΩ shunt (R1 to R3, R50 to R52) sits between each MOSFET pair (Mx_PH_y) and its motor pad (Mx_MOT_y), and the phase divider is on the pad side. An unsoldered shunt gives the same ohms readings in 1.6 and 1.7, so it is not detected. Stage 6 would then put current into a phase that goes nowhere.
- **Gap, phase-to-phase.** Nothing checks for a bridge between neighbouring motor pads or MOSFET tabs. They sit 12 mm apart.
- **Wrong reading means:**
  - near 0 Ω in 1.6: low-side MOSFET shorted, or the pad bridged to ground;
  - near 0 Ω in both directions in 1.7: high-side shorted;
  - near 0 Ω in 1.7 only one way round: that is the body diode, so normal.

  **What to do:** stop. Lift the suspect MOSFET's gate or replace the part. Do not power the board.

### 1.8 Gate to source, all twelve MOSFETs

- **Expected value:** about 150 kΩ is right. DRV8353 p36, figure 32, draws 150 k from GHx to SHx and from GLx to SLx/SPx. On this board SPA, SPB and SPC (U1/U22 pins 11, 14 and 21) are tied to GND, which is the low-side sources. It is a block-diagram figure with no tolerance, so compare the twelve readings with each other. The gate's input capacitance (up to 10.3 nF, IPB027N10N5 p4) settles in milliseconds. A meter's few volts is well inside the ±20 V gate rating (p3).
- **Error, the fault column:** only "near 0 Ω" is listed. An **open, or much higher** reading means the driver's GHx/GLx or SHx pin is not soldered. That is a QFN joint you cannot see. Such a gate **floats** from stage 2 on, when 24 V is on the bus, and nothing holds that MOSFET off. This reading must be a stop.
- **Gap:** a gate-to-drain short is not checked.

### 1.9 The 17 pulled-down lines

- **Expected value:** 1.50 kΩ is right. The lines are six INH, six INL, two FPGA_EN, two TRIP_RESET and WDT_KICK.
- **Gap:** the document does not say where to probe.
  - At the resistor's own pads, the reading proves only that the resistor is fitted.
  - At the socket contact (needle probe), it also proves the trace to the module.
  - At the gate input it feeds, it proves that trace instead: U13 pin 1 for M1_INH_A, U20 pin 1 for M1_TRIP_RESET, U21 pin 1 for M1_FPGA_EN, U43 pin 2 for WDT_KICK.
- **Wrong reading means:**
  - open: resistor missing, so that line floats while the FPGA loads. Fit it before stage 4.
  - near 0 Ω: the line is bridged to ground. That is safe, but the bridge will not run, so find the bridge.

### 1.10 ENABLE to ground

- **Expected value:** 9.09 kΩ is right. R6 or R55 (10 k) is in parallel with the DRV8353's 100 kΩ pull-down (p12). Only a typical value is given, with no minimum or maximum. U21/U42 (SN74LVC2G08) drive the line, and their outputs are high-impedance when unpowered (Ioff, p1).
- **Missing:**
  - A reading of **10.0 kΩ** suggests that the driver's ENABLE pin (U1/U22 pin 33) is not soldered.
  - **Near 0 Ω** means ENABLE is held low. That is safe, but stage 4 will fail.

### 1.11 Board ground to cable-side ground

- **Right:** there should be no path. No part is drawn across the gap except U45 (ISO7763).
- **Missing:**
  - **Where to probe:** J16 and a J7 mounting pad (GND_F).
  - **The meter:** use its highest range (20 MΩ or more), not an insulation tester; this row does not need one.
  - **A reading of megohms:** this usually means flux or dirt across the gap around U45. Clean the board and measure again.

### 1.12 Cable 5 V to cable ground

- **Expected value:** 2.70 kΩ (R145) is right, but "or a little less" is missing. The surge diode D3 (SMBJ5.0A) may leak up to 800 µA at 5.0 V (Vishay SMBJ p2). At a meter's lower voltage it leaks less; no figure is given.
- **Direction:** red on pin 1. The other way, D3 conducts like a diode.

### 1.13 CANH to CANL

- **Right:** 120 Ω with the jumper on (R104, 1206).
- **With the jumper off:** "no path" is right enough. An unpowered TCAN1044A is a "passive or no load" on the bus (p19), with up to 5 µA leakage at 5 V (p7). Expect over about 1 MΩ, or no reading.
- **Missing, the fault column is empty.**
  - Near 0 Ω: CANH bridged to CANL, at D1 or at U46 pins 6 and 7.
  - 120 Ω with the jumper off: J9 is bridged.
  - Open with the jumper on: R104 or J9 is not soldered.

### 1.14 Stop wire to cable ground

- **Right:** 10.00 kΩ (R102), and 5.59 kΩ when the diode conducts. That second figure is R103 + R145 = 12.7 kΩ through D2 to +5V_F, in parallel with 10 kΩ. D2 is a BAS16 with its anode on RUN_F and cathode on +5V_F (`circuit.py` lines 537 and 538).
- **Missing, direction:**
  - Red on pin 2 and black on pin 5 gives a clean **10.00 kΩ**.
  - Red on pin 5 gives anything from about 5.6 kΩ to 10 kΩ.
- **Wrong reading means:**
  - open: R102 is missing, so a broken stop wire would read as "run". **Stop**, and fit R102.
  - near 0 Ω: the stop line is stuck at "stop". That is safe, but stage 3 fails.

## 3. What stage 1 does not say at all

1. **The meter's own limit.** Stage 1 has no supply, so the meter is the only source, and the document never says what it may apply.
   - Use ohms and diode test only.
   - Use a digital meter whose ohms test voltage is under 5.5 V, the lowest supply rating of the parts on the 3.3 V rail (ADS7038 p4; INA240 p4 and LM339LV p6 allow 6 V). Check the meter's manual.
   - Do not use an analog meter on its top ohms range, and do not use an insulation tester.
2. **Measure volts first.** If stage 1 is repeated after a powered stage, measure DC volts across J15 and J16 first, and go on only under 1 V. That is the document's own "discharged" level and Safety rule 1. Ohms mode on a charged bus gives nonsense and can harm the meter.
3. **The stop condition.** "A wrong meter reading here is a reason to look, not a proof" contradicts "do not go on until the stage reads right". The rule should be:
   - any reading in a fault column: stop, find and fix it before stage 2;
   - any reading between "expect" and the fault column: compare it with the same point on the other motor channel, which is an identical copy and the best reference the board has, then look;
   - write every reading down, for later stages to compare against.
4. **The equipment row is wrong.** It asks for "ohms up to 150.0 kΩ". Stage 1 needs 566.7 kΩ (1.5) and a 20 MΩ range (1.11, 1.13). It also needs a diode-test mode, and fine needle probes for the 0.4 mm socket and the 0.65 mm logic packages.
5. **The look-first list misses some parts.**
   - The six 2512 shunts: both ends and the Kelvin tabs.
   - The TVS arrays U56 and U57.
   - J9's jumper: note whether it is on or off.
   - The DRV8353 and ADS7038 QFN joints cannot be seen at all; rows 1.8 and 1.10 are the only checks on them.

## 4. Corrected stage 1 table (proposed; for `bringup_check.py` B["stage1"])

Red lead first. "Compare" means the twelve (or six, or two) like points should match each other within a few per cent.

| # | Red lead → black lead | Expect | A fault looks like → what to do | What it proves |
|---|---|---|---|---|
| 1.0 | DC volts, J15 → J16 | under 1 V | over 1 V → discharge with the 100 Ω resistor, measure again | safe to use ohms |
| 1.1 | J15 → J16, ohms | rises for up to about 2 min (27 s time constant), then 21.42 kΩ or less | near 0 Ω → bus short: check D4, the 12 bulk capacitors, the 16 2.2 µF capacitors, the MOSFET tabs. Open → see 1.1b | no short on the bus |
| 1.1b | J15 → F1 pad 2 (or any bulk capacitor's + pad) | near 0 Ω (as the leads touched together) | open → F1 missing, cracked or unsoldered: fix before stage 2 | the fuse conducts |
| 1.2 | C138 pad 1 (+12V) → C138 pad 2 | up to about 2 min, then 502.9 kΩ or less | under 15.9 Ω → find the short on the 12 V rail. Do not swap leads | no short on the 12 V rail |
| 1.3 | C145 pad 1 (+5V) → pad 2 | up to about 20 s, then 63.80 kΩ or less | under 3.2 Ω → find the short | no short on the 5 V rail |
| 1.4 | C148 pad 1 (+3V3) → pad 2 | 1.17 kΩ or less | under 18.4 Ω → find the short | no short on the 3.3 V rail |
| 1.5 | higher rail → lower rail (5 V → 3.3 V; 12 V → 5 V; bus → 12 V) | about your two readings from 1.2 to 1.4 added, or less (resistors alone: 64.97 kΩ, 566.7 kΩ, 524.3 kΩ). Red the other way: a regulator's switch diode, normal | near 0 Ω, or 1.3 equal to 1.4 → rails bridged: find the bridge | no rail bridged to its neighbour |
| 1.6 | each motor pad J1 to J6 → J16 | 85.70 kΩ or less (down toward 17.1 kΩ as the high-side diode conducts). Compare the six | near 0 Ω → low-side MOSFET shorted, or pad bridged: stop, replace | the phase dividers; no shorted low-side MOSFET |
| 1.6b | diode test: J16 → each motor pad; then each motor pad → J15 | a diode's drop each time, the six alike (no figure at a meter's current; 0.92 V typical is at 100 A, IPB027N10N5 p5) | 0.00 V → shorted MOSFET. OL → that MOSFET or its shunt is not connected | the body diodes, through the shunts |
| 1.6c | each motor pad → the tab (pad 2) of its low-side MOSFET (Q2, Q4, Q6, Q8, Q10, Q12) | near 0 Ω | open → the shunt (R1 to R3, R50 to R52) is unsoldered: fix | the shunt connects the bridge to the pad |
| 1.6d | motor pads of one motor, A→B, B→C, C→A | 171.4 kΩ or less (two phase dividers through ground) | near 0 Ω → phases bridged | no bridge between phases |
| 1.7 | J15 → each motor pad | between about 21.4 kΩ and 107.1 kΩ (the low-side diode conducts). Compare the six | near 0 Ω both ways → high-side MOSFET shorted: stop, replace | no shorted high-side MOSFET |
| 1.8 | each MOSFET, gate (pin 1) → source (pin 3), and the reverse; take the higher | about 150 kΩ (DRV8353 p36, figure 32; no tolerance). Compare the twelve | near 0 Ω → gate short. **Open or much higher → the driver's pin is not soldered: the gate would float with the bus live. Stop and reflow U1/U22** | every gate held off by its driver |
| 1.8b | gate (pin 1) → tab (drain), each MOSFET | high: over 150 kΩ | near 0 Ω → gate-drain short: replace the MOSFET | no gate-drain short |
| 1.9 | each of R7 to R12, R48, R49, R56 to R61, R97, R98, R100: pad 1 (or the socket contact, or the gate input) → J16 | 1.50 kΩ | open → resistor missing: fit it. Near 0 Ω → line bridged to ground | the pull-downs that keep the bridges off while the FPGA loads (the trace to the socket only if probed at the socket) |
| 1.10 | R6 pad 1, R55 pad 1 → J16 | 9.09 kΩ | 10.0 kΩ → driver's ENABLE pin (pin 33) likely unsoldered. Open → R6/R55 missing. Near 0 Ω → ENABLE stuck low | drivers asleep by default |
| 1.11 | J16 → J7 mounting pad (GND_F), highest range | no reading | any reading → look for a bridge or flux around U45; clean and measure again | the isolation gap is not bridged |
| 1.12 | R145 pad 1 (+5V_F) → pad 2 (GND_F) | 2.70 kΩ or a little less (D3 leaks, SMBJ p2) | near 0 Ω → short on the cable side | no short on the cable side |
| 1.13 | R104 pad 1 (CANH) → J9 pin 2 (CANL) | jumper off: over about 1 MΩ or no reading (TCAN1044A p7, p19); jumper on: 120 Ω | near 0 Ω → CANH bridged to CANL. 120 Ω with the jumper off → J9 bridged. Open with the jumper on → R104 or J9 | the end-of-bus resistor |
| 1.14 | R102 pad 2 (GND_F) → R102 pad 1 (RUN_F_IN) | 10.00 kΩ (red on pad 1: 5.6 to 10 kΩ, the diode D2) | open → R102 missing: a broken stop wire would read "run". **Stop, fit it** | R102 stops the board when the stop wire is open |
| 1.15 | with a mating GH cable: J7 pin n → J8 pin n, n = 1 to 5 | near 0 Ω each | open → a connector joint: resolder | the two CAN connectors are joined |
| 1.16 | J14 pin 1 (MOD_3V3) → C148 pad 1 (+3V3); then J14 pin 1 → J16 | no reading, both (only pull-ups hang on MOD_3V3; `circuit.py` line 916: "never joined to +3V3") | any reading → a bridge at the sockets: find it before the module goes in | the module's own 3.3 V is kept apart |
| 1.17 | J10 pin 1, J11 pin 1 (encoder 5 V) → J16 | high; compare the two ports | near 0 Ω → short on the encoder supply | no short on the encoder ports |

**Pass rule:** every row in its "expect" column, on both channels, then stage 2. Any fault-column reading means stop. A reading in between: compare it with the other channel, then look.

## 5. What this dry run does not cover

- The rows were checked against the netlist and the parts' positions in `dual.kicad_pcb`, not against copper. Layout is still in progress, so a pad may yet move or be covered.
- I did not re-derive 63.80 kΩ and 1.17 kΩ (1.3, 1.4), or the rail fault floors. They need the script's solver, and running it was out of scope.
- No diode-test figure has a datasheet source at a meter's current. Those rows rely on comparing like points with each other, not on a number.
- The TLV62569's switch diode is not confirmed from its datasheet. The LM5164's body diode is inferred from p13 ("N-channel buck switch"); it is not stated there.
- The meter-voltage advice relies on the meter's own manual, which is not in the project.
- Nothing was run, built or measured. No board exists.
