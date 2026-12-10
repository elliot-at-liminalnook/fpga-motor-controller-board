# Dry run of BRINGUP.md stage 2: first power, 24 V, 300 mA limit, no module

**What to take away.** Stage 2's numbers are mostly right, but the stage as written cannot be carried out safely
or completely by someone new to this. You cannot find several of its probe points on the board. Several of its
"0 V" checks pass even when the probe is on the wrong pad. The switch-on method does not guard against the one
fault that would destroy parts at once: a 5 V rail that runs high. A four-signal scope check is asked of a
two-channel scope. One row carries a stale sentence ("no thermistor part named"). Each gap is listed below, with
a corrected step. A proposed replacement for the whole stage is at the end.

**How this was checked (read only; nothing was run, built or simulated).**

- The procedure: `board/dual/BRINGUP.md`, lines 176 to 214, and the code that writes its tables,
  `board/dual/bringup_check.py` (the stage-2 table is at lines 638 to 655).
- The circuit: `board/dual/circuit.py` (git HEAD f89fa19; the working copy has no changes under `board/dual`).
- The board: `board/dual/kicad/dual.kicad_pcb`, read as text by a throw-away parser. Footprints, pad nets, and
  whether each reference is printed on the silkscreen. **The layout is unfinished** (`board/dual/LAYOUT.md`). The
  references come from `circuit.py` and should stay the same. Which labels are hidden can change each time
  `layout.py` is run again.
- Datasheets: the PDFs in `docs/datasheets/`, read with `pdftotext`. Page numbers are the PDF's own pages.

**What this does not cover.** No board exists, so every "expect" is what the design says. The bench supply's own
behaviour (its output relay, any overshoot) depends on the model, which is not named. Meter accuracy depends on
the meter, which is not named either. Stages 1 and 3 were read only where stage 2 depends on them.

---

## 1. The gaps and errors, most important first

| # | Where | What is wrong or missing | Why it matters | Corrected step |
|---|---|---|---|---|
| G1 | Steps 1 and 2 | Switch-on is "output off, connect, output on, meter on the 3.3 V rail". Nothing catches a 5 V rail that runs high (for example R135 open, or a wrong value) before it does damage. | The 3.3 V regulator's VIN and EN are rated **6 V absolute maximum** (TLV62569 p3), and the encoder switches' IN 7 V (TPS2553 p5). If the 5 V regulator runs at full duty, its output follows the 12 V rail. The 3.3 V rail is the last link in the chain, so watching it shows a 5 V fault only after it has happened. | **Ramp, do not step.** Set the supply to 0 V, limit 300 mA, output on, then connect. Put the meter on the **5 V rail** and turn the voltage up slowly. Below about 12 V the 12 V regulator cannot regulate, so its output follows the bus. The 5 V rail must stop rising at about 5.0 V while the bus keeps going up. If it passes **5.17 V**, turn the supply down and switch off. At that moment the bus is only about 5 to 6 V, under the 3.3 V regulator's 6 V. Then move the meter to the 12 V rail and carry on up to 24 V. The 12 V rail must stop at 12.1 to 12.2 V. |
| G2 | Step 1 | "Connect with the output off, then switch it on" assumes the output switch ramps the voltage. Some bench supplies switch a relay **after** their own output capacitor. Turning that output on then dumps a charged capacitor into the board's 1.26 mF. That is the "live, stiff supply" in the hazards table. | Rings the bus, and passes the gate drivers' 2 V/µs on VDRAIN (`circuit.py` REQUIRED_OFF_BOARD, DRV8353 p10). | Start from 0 V, as in G1. Behind 300 mA the bus then rises no faster than 0.3 A / 1.26 mF = 238 V/s. |
| G3 | Step 2 | "If it stays in the limit… switch off and go back to stage 1" gives no time limit. It also does not say to empty the bus first. Stage 1 is an ohms check, and a meter on ohms across a charged bus reads nonsense. | Stuck in its limit, the supply can put up to V × 0.3 A into a faulty part, for as long as it stays on. On the dividers alone the bus takes **85 s** to fall from 24 V to under 1 V (hazards table). | Stop condition: the supply's current-limit (CC) indicator still lit **2 s after** the voltage stops rising, **or** the voltage stuck below the setting. Then: output off, discharge resistor (100 Ω) across J15 and J16 until the meter reads under 1 V (about 0.4 s), and only then go back to stage 1. |
| G4 | Whole stage | "Each probe point is named by the part whose pad to touch" holds only for rows 2.8 and 2.9. Rows 2.2 to 2.7 and 2.10 to 2.14 name nets, not parts. | A newcomer cannot find the "12 V rail" or "DVDD" on a board of 429 parts with no test points. | Name a part and pad for every row: see the probe map in section 3. |
| G5 | Rows 2.8, 2.11 | Some named parts have **no printed label**. R35 (2.8, motor 1) is hidden on the silkscreen. So are R45, R46, R94, R95, C112 and U38: **every** part on M2_OV_TRIP_REF (2.11, motor 2) is unlabelled. Also hidden: R149/R150/R151 and R155/R156 (the over-voltage dividers) and C51/C52/C110/C111 (the threshold filters). | You cannot find them by looking at the board. | Use a labelled part on the same net where there is one: C40 for M1_VBUS_SENSE, C53 for M1_OV_TRIP_REF, C165 for M1_OV_SENSE. Add to the equipment list **a printed assembly drawing (the F.Fab layer) that shows every reference**. It is the only way to find R95 or C112. Recheck the hidden list after every `layout.py` run. |
| G6 | Rows 2.13 (and 3.9, 3.10) | Every "expect about 0 V" reading taken on a two-pad part (C16, C18, C75, C77, R6, R55) also reads 0 V when the probe is on the part's **ground** pad. Each of these parts has one pad on GND. | The check cannot fail, so it proves nothing. A driver that is awake would go unseen if the probe slipped to the wrong pad. | In stage 1, with the power off, mark the non-ground pad of each such part: it is the pad that does **not** read 0 Ω to J16. Probe that pad in stage 2. Better still, also read a point that should be **non**-zero on the same part, so a probe on the wrong pad shows up. |
| G7 | Row 2.7 | Asks for four traces (bus, 12 V, 5 V, 3.3 V). The equipment list has a **two-channel** scope. | Cannot be done as written. | Three power-ups, two traces each, triggered on the first trace rising: (bus, 12 V), (12 V, 5 V), (5 V, 3.3 V). Empty the bus to under 1 V between them (G3), or the next start begins from a charged bus. |
| G8 | Row 2.12 | "No band: `circuit.py` names no thermistor part". **Stale.** `circuit.py` now names TDK B57330V2103F260 (decisions 42 e). The sentence is a fixed string in `bringup_check.py` line 652, and that script checks only numbers, so it did not notice. The row also names only R36, not motor 2's R85 and TH2. | There is a band to check against now. | Expect 3.318 × r / (1 + r), where r is TDK's R/T table 8509 at the room temperature (p6): **1.816 V at 20 °C, 1.659 V at 25 °C, 1.506 V at 30 °C**. That is about −31 mV for each °C near 25 °C. At a known 25 °C, ±1 % on the NTC (p3, "F") and on R36 gives 1.642 to 1.676 V. Self-heating at 0.27 mW is under 0.1 °C (about 3 mW/K, p2). Read both channels: R36/TH1 and R85/TH2. |
| G9 | Row 2.11 | Gives the expected 2.333 V but no band for the reading itself. Nothing reads the other input of the same comparator, OV_SENSE. | The trip level comes from **two** readings, and only one is checked. | Add: OV_TRIP_REF = 0.7033 × the measured rail, within 0.06 % (0.1 % resistors) plus the meter's error. OV_SENSE (C165 for motor 1, C169 or R157 for motor 2) = bus × 0.038506, within 0.19 %, which is **0.924 V at 24 V**. Then your own trip level = OV_TRIP_REF × bus / OV_SENSE. Expect 60.6 V. The comparator's 3 mV offset (LM339LV p8, as typed in `bringup_check.py`) moves it 0.08 V. |
| G10 | Row 2.9 | "From your own readings: (upper − lower) / 2 × 100 A for each volt" gives the trip current only if the amplifier's zero sits exactly halfway between the thresholds. | With tolerances, the + and − trips differ. | Work out each side separately, using the zero you read in 2.10 for the same phase: positive trip = (upper − zero) × 100 A/V; negative trip = (zero − lower) × 100 A/V. Here 100 A/V comes from gain 20 (INA240 p5) and 0.5 mΩ (`circuit.py`). |
| G11 | Row 2.10 | The ±2.2 mV band counts the reference divider (0.1 %) and the offset (25 µV × 20), INA240 p5. The table on p5 is given at VS = 5 V and VCM = 12 V. Here VS is 3.3 V and VCM is about 0 V. | The power-supply and common-mode terms are left out: ±10 µV/V and 120 dB at least (p5). | Band ±2.7 mV. In practice the meter's own error is larger than this (G12). |
| G12 | Rows 2.4, 2.9, 2.10, 2.11 | Bands of 0.1 % to 0.5 % are tighter than many handheld meters' stated DC accuracy. The equipment row asks only for a resolution ("3 digits after the point"). | A good part can read out of band, and a bad one in band. | Add your meter's stated DC accuracy (from its manual) to each band. Where the band is a ratio to the rail, read the rail and the point on the **same range** of the same meter, so most of the meter's error cancels. |
| G13 | Row 2.14 | "About 0 V", with no figure. | No line between pass and fail. | Expect under 10 mV (0.1 µA typical leakage × 85.7 kΩ). At most **0.43 V**: 5 µA leakage at 100 V and 25 °C (IPB027N10N5 p4), less at 24 V. Volts on a pad means a high-side MOSFET is partly on: stop (section 2, 2.14). |
| G14 | Row 2.1 | The 23 mA adds the datasheets' **maxima**. The source column leaves out two things: the gate drivers' internal buck regulators, held off by RT/SD to ground, which draw "110 µA (typical) at VIN = 48 V" each (DRV8353 p54); and the bulk capacitors' leakage, up to 0.01 CV, 80 µA each, 0.96 mA for twelve at their rated 80 V, two minutes after charging (Panasonic hybrid catalogue p43). Both are small. Also, one awake gate driver adds up to 17 mA at 48 V (13 mA VM and 4 mA VDRAIN, DRV8353 p12) and still stays **under** the 46 mA stop. | The current check alone will not catch a driver that has woken up. | Read 2.1 after 2 minutes. Expect roughly 15 to 23 mA. With typical rather than maximum figures for the two largest loads (INA240 1.8 mA, p5; AM26LV32E 8 mA, p5) the sum is about 18 mA. Under about 2.5 mA means only the dividers (1.1 mA) and the 12 V regulator are drawing: the 12 V regulator is not switching. A reading **10 to 17 mA above** your first board's figure points to a gate driver awake: go to 2.13. |
| G15 | Rows 2.2, 2.5 | 12.20 V and "under 50 mV" are lesson 17's results at running load, with the module and encoders on. In stage 2 the 12 V rail carries only about 35 mA. The LM5164 then skips pulses and sleeps between them (LM5164 p15). Lesson 17 did not simulate this load. | The reading and the ripple's shape may differ from the lesson. Both stay inside the band. | Expect 12.09 V (the divider sum on 1.2 V, LM5164 p5) to about 12.2 V. Ripple comes in irregular bursts, so trigger on the burst. The 5 V regulator (TPS62933 p18, PFM) and the 3.3 V regulator (TLV62569 p6, "the output voltage rises slightly above the nominal") also skip pulses at this load. Expect 3.3 V slightly above 3.318 V. |
| G16 | Stage set-up | The stage does not say to leave the encoder connectors, the JTAG header and the module sockets empty. It does not say how the supply's leads meet the board. | An encoder plugged in changes 2.1. J15 and J16 are 3.5 mm plated holes for 6 mm² wire, 10 mm apart, and a clip on a hole can slip. A probe slipping into the 0.4 mm-pitch module sockets J12/J13 can bridge +5V to a ground pin. | "Nothing on J10, J11, J14, J12, J13. Solder two short leads into J15 (+) and J16 (−) for the bench supply. Clip the meter's black lead to J16 so it needs no hand. Never probe inside the module sockets." |
| G17 | Whole stage | No heat check and no general stop condition. | The board takes about 0.55 W in all. Anything you can feel warm is a fault. | After 1 minute, check the regulators U51, U52, U53, the gate drivers U1 and U22, and the INA240s by IR thermometer or the back of a finger. Stop on any warm part, any smell, or any sound. 24 V is not a shock hazard, but a finger or a tool can bridge pads. |
| G18 | Missing rows | Nothing shows that no trip comparator is pulling at zero current. Nothing checks the bus on the board itself. Nothing reads the drivers' ENABLE directly. | A comparator holding OC_N low would keep a channel tripped. Stage 3.11 calls the latch "undefined" and would not spot it. | Add: **OC_N** at R47 (motor 1) and R96 (motor 2), on the pad that is not +3V3: expect the 3.3 V rail. **VBUS** at D4 pad 1 to J16: expect the supply's setting (proves F1). **ENABLE** at R6 and R55, on the marked pad (G6): expect 0 V. **BUCK_VCC** at C21 and C80: expect 0 V (DRV8353 p54: internal regulator off in shutdown). |

---

## 2. Row by row: can it be reached, is the figure right, what a wrong reading means

Probe points are checked against the board file. "Label hidden" means the reference is not printed on the
silkscreen in the current `dual.kicad_pcb`.

**Step 1 (supply, polarity, connect).**
- Reachable: J15 (BATTERY +, net BATT_P) and J16 (BATTERY −, GND), both plated holes, labels printed. The board has "+" and
  "−" silk marks.
- Limits: 24 V and 300 mA, given. The 300 mA figure is right by the stated rule: 3 × 0.553 W / 6 V = 276 mA,
  rounded up to 50 mA.
- Polarity check: not described. Corrected: with the supply at a few volts and nothing connected, the meter's red
  lead on the supply's red lead must read positive. A reversed supply destroys the board (hazards table).
- Stop condition and the meter's position: see G1, G2, G16.

**Step 2 (watch the display).**
- Expected: "current shows the limit for a moment". Behind 300 mA the bus reaches 24 V in about 0.1 s, too short
  for many displays to show. On a slow ramp (G1) the current stays well under the limit throughout. Either way is
  fine.
- Stop condition, and emptying the bus before stage 1: see G3.

**2.1 Supply current.** Read on the supply (or on a meter in series, if the supply only shows 10 mA steps).
Figure checked: 23.0 mA by hand from LOADS, matching the table. Band and what a wrong reading means: see G14.
- Over 46 mA: switch off. Feel for the hot part (G17); read each rail to find which is loaded.
- Under about 2.5 mA: the 12 V regulator is not switching. Go to 2.2.

**2.2 12 V rail.** Probe L1 pad 2 (large pad, label printed) or C138/C139 pad 1, with the black lead on J16.
Either pad of L1 reads the same at DC, so the side does not matter.
- Figure: 1.2 V × (1 + 453 k / 49.9 k) = 12.09 V; band 11.69 to 12.60 V (LM5164 p5, 1 % resistors as in BOM.md).
  Right. See G15 on 12.20 V.
- Wrong readings:
  - About 0 V: LM5164 off. Its EN/UVLO is on VIN, so check the bus at U51 pin 2 / D4.
  - About 1.2 V: R133 open. The rail regulates to the reference.
  - Following the bus above 12.6 V: R132 open or FB shorted to ground. Switch off. TPS62933 is rated to 30 V
    operating (p6) and the 12 V output capacitors are 25 V parts, so 24 V does no instant harm; but switch off.

**2.3 5 V rail.** Probe L2 pad 2 (label printed) or C145 pad 1 (C144's label is hidden).
- Figure: 0.8 × (1 + 53.6 / 10.2) = 5.004 V; band 4.85 to 5.17 V (TPS62933 p6, 0 to 85 °C row). Right.
- Wrong readings:
  - Over 5.17 V: switch off at once (G1). Above 6 V the 3.3 V regulator is past its absolute maximum (TLV62569 p3).
  - About 0 V: check the 12 V rail is over 3.8 V (UVLO 3.4 to 3.8 V, p6). EN is left open, which is allowed
    (pulled up inside, p16).
  - Low but not zero: R135/R136 value, or the soft-start capacitor C on BK5_SS.

**2.4 3.3 V rail.** Probe L3 pad 2 or C148 pad 1 (both labelled).
- Figure: 0.6 × (1 + 453 / 100) = 3.318 V; band 3.199 to 3.440 V (TLV62569 p4, ±2 % reference). Right. Expect
  slightly high in power-save mode (p6, G15).
- Wrong readings:
  - About 5 V: R137 open. The chip runs at 100 % duty (p6). Every 3.3 V part sees 5 V: switch off.
  - About 0 V: EN is on +5V, so check 2.3 first.

**2.5 and 2.6 Ripple.**
- Probe C138 (12 V) and C148 (3.3 V) **across the capacitor's own two pads**, with the probe's short ground spring,
  not the long ground clip. Use the scope's 20 MHz limit and AC coupling. A long clip picks up the switching edges
  and reads several times too high.
- Wrong readings: much larger ripple means a missing or cracked output capacitor (C138/C139, C148) or an unstable
  loop.
- See G15: the light-load bursts were not simulated for 12 V.

**2.7 Start order.** See G7.
- Probe the bus at D4 pad 1 (SMB, labelled), 12 V at L1 pad 2, 5 V at L2 pad 2, 3.3 V at L3 pad 2.
- Figures checked: the 5 V regulator starts at 3.6 V typical (3.4 to 3.8 V, TPS62933 p6). The 3.3 V regulator's
  lock-out is 2.3 V typical and 2.45 V at most, falling, with 100 mV of hysteresis (TLV62569 p4), so it starts
  near 2.4 V. Both right.
- On a slow bus: LM5164 with EN/UVLO on VIN "begins switching as soon as the internal bias rails are active"
  (p14). That input voltage is not given, so the 12 V rail follows the bus up until the bus passes about 12 V.
- Wrong reading: any rail that drops back and starts again means a regulator is hiccupping (overload or
  lock-out chatter). Switch off.

**2.8 Bus reading.**
- Probe: motor 1 at C40 pad 1 or R34 pad 2 (R35's label is hidden, G5). Motor 2 at R84 pad 1 or C99 pad 1.
- Figure: 3.3 / 85.7 = 0.038506; at 24 V, 0.924 V; ±1.9 % with 1 % parts. Right.
- Read the bus itself at the same moment (D4 pad 1 to J16), not the supply's display.
- Wrong readings:
  - A few % off: a wrong resistor in R33/R34/R35 (R82/R83/R84).
  - About 0 V: the lower resistor is shorted, or an upper one is open.
  - Far high: the lower one is open. Then the converter's input clamps (`circuit.py` OPEN).

**2.9 Trip thresholds.**
- Probe the two ends of R43 (motor 1) and of R92 (motor 2), all labelled. The end next to R42 (R91) is the upper
  level; the end next to R44 (R93) is the lower.
- Figures: 3.318 × 28.7 / 38.7 = 2.461 V; 3.318 × 10 / 38.7 = 0.857 V. Right. See G10 for working out the trip
  current.
- Wrong reading: a wrong value among R42 to R44. A lower level **above** the amplifier's 1.659 V would trip at zero
  current: G18's OC_N row catches that.

**2.10 Amplifier outputs.**
- Probe the amplifier end of each filter resistor. At DC both ends read the same, so either pad will do.
  - Motor 1: R15 or R146 (A), R21 or R147 (B), R27 or R148 (C).
  - Motor 2: R64 or R152 (A), R70 or R153 (B), R76 or R154 (C). All labelled.
- Figure: half the rail, REF1 on GND and REF2 on VS (`circuit.py`; INA240 p5). Band: see G11.
- Wrong readings:
  - At 0 V or near the rail: amplifier unpowered, or a sense line open (shunt Kelvin pads).
  - A few mV to tens of mV off: an amplifier fault. There is no current to blame it on: 10 mV would be 1 A.

**2.11 Over-voltage reference.** See G5 and G9.
- Probe: motor 1 at C53 pad 1 (labelled). Motor 2 at R95 or C112 (labels hidden).
- Figure: 3.318 × 23.7 / 33.7 = 2.333 V. Right.
- Wrong reading: a wrong 0.1 % part. Work out the actual trip level (G9) and stop if it is outside 58.2 to 63.1 V.

**2.12 Thermistor.** See G8.
- Probe R36 pad 2 or TH1 pad 1 (motor 1); R85 pad 2 or TH2 pad 1 (motor 2). All labelled.
- Wrong readings:
  - Near 0 V: thermistor shorted, or R36 open.
  - Near 3.3 V: thermistor open or not soldered.
  - Off by tens of mV: a wrong part or a warm board.

**2.13 DVDD and VGLS.**
- Probe on the marked pads (G6):
  - Motor 1: C18 pad 1 (DVDD), C16 pad 1 (VGLS).
  - Motor 2: C77 pad 1, C75 pad 1.
  - Also BUCK_VCC: C21 pad 1 (motor 1), C80 pad 1 (motor 2).
  - The chip's own pins (U1 pins 40, 2 and 44) are under a QFN and cannot be reached.
- Figure: 0 V. In sleep "the VCP charge pump and VGLS regulator are disabled, the DVDD regulator is disabled"
  (DRV8353 p53). Right.
- Wrong reading: DVDD near 5 V (4.75 to 5.25 V, p12) means that driver is awake, so its ENABLE is high. Read R6 / R55
  (G18). With no module, ENABLE high means the enable gates (U21 for motor 1) or SYS_OK are wrong. Switch off;
  do not go to stage 4.

**2.14 Motor pads.**
- Probe: J1 to J6, plated holes, labelled.
- Figure: see G13.
- Wrong reading: volts, or near the bus, means a high-side MOSFET partly or fully on. Switch off, empty the bus,
  and repeat stage 1.7 and 1.8 on that phase.

---

## 3. Probe map for stage 2 (from `dual.kicad_pcb`; black lead on J16 throughout)

| Net | Touch | Label printed? |
|---|---|---|
| VBUS | D4 pad 1, F1 pad 2 | yes |
| +12V | L1 pad 2, C138 pad 1 | yes |
| +5V | L2 pad 2, C145 pad 1 | yes (C144 hidden) |
| +3V3 | L3 pad 2, C148 pad 1 | yes |
| M1 / M2_VBUS_SENSE | C40 pad 1 / R84 pad 1, C99 pad 1 | yes (R35 hidden) |
| M1 / M2_OV_SENSE | C165 pad 1 / C169 pad 1, R157 pad 1 | yes (R150, R151, R156 hidden) |
| M1 / M2_OV_TRIP_REF | C53 pad 1 / R95, C112 | motor 2: **none printed** |
| M1 / M2_OC_HI_REF, OC_LO_REF | ends of R43 / R92 | yes |
| M1 / M2_OC_N | R47 pad 2 / R96 pad 2 | yes |
| amplifier outputs | R15, R21, R27 / R64, R70, R76 (or R146 to R148 / R152 to R154) | yes |
| M1 / M2_TEMP_FET | R36 pad 2, TH1 / R85 pad 2, TH2 | yes |
| M1 / M2_DVDD, VGLS, BUCK_VCC | C18, C16, C21 / C77, C75, C80, pad 1 | yes |
| M1 / M2_EN | R6 pad 1 / R55 pad 1 | yes |
| motor pads | J1 to J6 | yes |

---

## 4. Stage 2 as it could be written (proposal for the owner; the tables live in `bringup_check.py`)

1. **Before power.** Module out. Nothing on J10, J11, J14, CAN, or the motor pads. Short leads soldered into J15 (+)
   and J16 (−). The meter's black lead clipped to J16. A printed assembly drawing showing every reference. From
   stage 1, the non-ground pad marked on C16, C18, C21, C75, C77, C80, R6 and R55.
2. **Supply.** Voltage 0 V, limit 300 mA, output on, nothing connected. Check with the meter that its red lead is
   positive. Then connect to J15 / J16.
3. **Slow ramp, meter on the 5 V rail (L2 pad 2).** Turn up to about 8 V over several seconds. The 5 V rail must
   settle at 4.85 to 5.17 V while the bus keeps rising.
   - **Stop:** 5 V over 5.17 V; the CC light on for more than 2 s; any warm part; smell.
4. **Meter to the 12 V rail (L1 pad 2), ramp to 24 V.** The 12 V rail follows the bus, then stops at 11.69 to
   12.60 V.
   - **Stop:** 12 V following the bus past 12.6 V.
5. **Wait 2 minutes, then read rows 2.1 to 2.14 with section 3's probe points**, plus the rows added in G18. Use the
   bands as corrected in G8 to G15, with the meter's own accuracy added (G12).
6. **Heat check after 1 minute (G17).**
7. **Any stop:** output off; 100 Ω across J15 / J16 until the meter reads under 1 V; then stage 1 again.
8. **Scope work (2.5 to 2.7):** ground spring on the capacitor's own pads. Start-up taken in three pairs, emptying
   the bus between them.

**What fixing this costs.**
- Prose and table changes in `BRINGUP.md`, and string changes in `bringup_check.py`: the stage-2 table, the stale
  thermistor sentence, the added rows.
- One layout choice for the owner: print the hidden references (R35, R45/R46, R94/R95, C112, R151), or accept an
  assembly drawing as part of the bring-up kit.
- Test points would remove G4 to G6 altogether. `BRINGUP.md`'s "What stands in the way" already lists that they
  are not drawn.
