# Dry run: `board/dual/BRINGUP.md`, stage 6

**What to take away:** stage 6 as written cannot be done in its written
order. Rows 6.1 to 6.4 (the trip tested with a bench supply and no motor)
are sound once a few details are added: where to clip, the motor
disconnected, how long the test may last, and a separate source for the
cable side. Rows 6.5 to 6.8 (the first current in a motor) fail before they
start. After reset the current loop's gains (registers 3 and 4) are 0,
so `torque` puts no voltage on the motor and no current flows. With an
encoder plugged in, the expected "rotor swings to one place and holds"
is also wrong. Row 6.8 has a wrong probe point, and the way it scales
its reading up to 86 A is not safe.

**How this was done.** I only read files. Nothing was run on the
project, and no board exists. Sources: `board/dual/BRINGUP.md`,
`board/dual/circuit.py`, the pads' nets in
`board/dual/kicad/dual.kicad_pcb`, `fpga/dual/rtl/channel_core.v`,
`can_regs2.v`, `identify.v`, `fpga/trial/rtl/safety.v`,
`host/motorctl/cli.py`, `controller.py` and `registers.py`, and the
datasheets in `docs/datasheets/`. The page numbers are the PDF's own
page count.

**About the task's title.** The task describes stage 6 as "gate drive and
bridge without a motor; test resistors". In the document, gate drive with
no motor is stage 5. Stage 6 is "first current, and the hardware trip
proven before the code is trusted". It uses the test resistors, works
without a motor in rows 6.1 to 6.4, and with a motor in rows 6.5 to 6.8.
This dry run covers stage 6 as written.

## Words used

- **Shunt:** the 0.5 mΩ resistor in each motor wire (R1 to R3 for motor
  1, R50 to R52 for motor 2). It sits between the bridge's middle point
  (net `M1_PH_A`, the "phase node") and the motor pad (net
  `M1_MOT_A`). The current amplifier reads the small voltage across it.
- **Body diode:** the diode built into every MOSFET, from source to
  drain. It conducts even when the MOSFET is off.
- **SO_x:** the current amplifier's output (INA240 pin 8). It sits at half
  the 3.3 V rail with no current, and moves 10 mV for each ampere
  (gain 20 V/V, INA240 p5, × 0.5 mΩ). That is the "100 A for each volt"
  the document uses.
- **Latch:** the flip-flop U20 (motor 1) and U41 (motor 2). Pin 5 is
  TRIP, pin 3 is TRIP_OK, pin 1 is TRIP_RESET, pin 7 is PRE (SN74LVC1G74
  p4, pin table). A low on PRE sets TRIP high. A rising edge on
  TRIP_RESET, with D tied to ground, sets it low again.
- **Coss:** a MOSFET's own capacitance from drain to source. 1210 pF
  typical and 1570 pF at most at 50 V (IPB027N10N5 p4). It is larger at
  lower voltage (the curve on p8).
- **Ringing:** the fast oscillation after a switching edge. The stray
  inductance and the capacitance at the switch make it.

## Where each probe point is (checked against the PCB)

The PCB has no test points (the "blocked" table says so). These are the
easiest pads I found that are already on each net. All parts are on the
top side (F.Cu).

| Net | Motor 1 | Motor 2 | Notes |
|---|---|---|---|
| upper threshold `OC_HI_REF` | C51 pad 1 (0603), R42 pad 2 | C110 pad 1, R91 pad 2 | C51 pad 2 / C110 pad 2 is ground, right beside it |
| lower threshold `OC_LO_REF` | C52 pad 1 (0603), R44 pad 1 | C111 pad 1, R93 pad 1 | |
| middle resistor (18.7 kΩ) | R43 (0603), pads 1 and 2 | R92 (0603) | confirmed 18.7k between OC_HI_REF and OC_LO_REF in the PCB |
| amplifier output SO_A, SO_B, SO_C | R146 / R147 / R148 pad 1 (0603) | R152 / R153 / R154 pad 1 | pad 2 of each is the comparator's input TRIP_x |
| any comparator fired, `OC_N` (low = fired) | R47 pad 2 (0603) | R96 pad 2 | easiest single point for "some comparator acted" |
| TRIP | U20 pin 5 only (SSOP-8, 0.65 mm pitch) | U41 pin 5 only | the other pad on this net is the module socket J13/J12, 0.4 mm pitch: not probeable. Pin 5 sits next to pin 6, which is +3.3 V |
| TRIP_OK | U20 pin 3; trip gates U13 to U15 pins 2 and 6; U21 pin 2 | U41 pin 3; U34 to U36; U42 | all 0.65 mm pitch |
| TRIP_RESET | R48 pad 1 (0603) | R97 pad 1 | good place to see `clear`'s pulse |
| ENABLE | R6 pad 1 | R55 pad 1 | |
| motor pads | J1, J2, J3 (A, B, C) | J4, J5, J6 | 3.5 mm holes for 6 mm² wire, not flat pads |
| battery + (before the fuse, net `BATT_P`) | J15 | (shared) | VBUS is behind F1. J15 is the practical clip point for "the bus" |
| ground | J16 (BATTERY −) | (shared) | |
| phase node (low-side drain) | Q1 pin 3 (high side's source lead), R1 pad 1 (shunt I+) | Q7 pin 3, R50 pad 1 | the low-side drain itself is the tab, under the part |
| gates | Q2 pin 1 (low side A), Q1 pin 1 (high side A), etc. | Q8, Q7 ... | |

**A naming trap:** `circuit.py`'s pin table says "M1_TRIP J2 pin 20".
That "J2" is the module's own connector name. On the board, J2 is
**MOTOR 1 B**. The socket's reference is J13. Anyone probing "J2 pin
20" goes to the wrong place.

## Step by step

### Before 6.1 (missing from the document)

- **Gap:** stage 6 never says to switch off and discharge before
  soldering the test resistors or moving supply 2's leads. Safety rule
  1 applies, but the stage should say so where the soldering happens.
- **Gap:** stage 6 does not say whether a motor is connected in 6.1 to
  6.4. It must not be (see 6.2). The motor pads are holes for 6 mm²
  wire, so connecting and disconnecting means soldering. **Corrected:**
  do 6.1 to 6.4 before the motor's wires are soldered. Or solder a short
  pigtail wire into each of J1 to J6, J15 and J16 once, and connect
  everything to the pigtails.

### 6.1: fit 1.5 kΩ across R43 and R92, measure the thresholds

- **Reachable:** yes. R43 and R92 are 0603 parts on the top side. A
  0603 1.5 kΩ soldered on top of each works. Once the resistor is
  stacked, measure on C51/C52 (C110/C111), not on R43's own pads.
- **Expected:** correct. 1.5 kΩ in parallel with 18.7 kΩ is 1.389 kΩ.
  On the 3.318 V rail that gives 3.318 × 11.389 / 21.389 = 1.767 V and
  3.318 × 10 / 21.389 = 1.551 V. The trip is (1.767 − 1.551) / 2 ×
  100 = 10.8 A.
- **Current limit and stop:** supply 1 at 24 V, 1.5 A (settings table).
  This is a meter reading, so there is no stop condition to add.
- **Gap, no band in volts:** the row gives the band in amperes only.
  **Corrected:** "upper − lower between 0.166 and 0.268 V, that is 8.3
  to 13.4 A at 50 A per volt of difference. The middle,
  (upper + lower) / 2, within a few mV of each amplifier's no-current
  output (row 2.10)."
- **Gap, the formula takes the amplifier's zero to be exactly the
  middle:** the thresholds are now only 0.108 V from the middle, so each
  amplifier's own zero counts. **Corrected:** read SO_A, SO_B and SO_C
  at R146 to R148 pad 1 with no current. For each phase the trip is
  (upper − SO) × 100 A and (SO − lower) × 100 A.
- **A wrong reading means:**
  - 2.461 / 0.857 V: the resistor is not connected (a cold joint).
  - About 2.15 / 1.17 V: 15 kΩ was fitted instead of 1.5 kΩ (trip at
    about 49 A). Remove it.
  - About 1.67 / 1.65 V: 150 Ω was fitted (trip at about 1.2 A). The
    bridge would trip on noise. Remove it.
  - Upper and lower are right but the middle is off by more than 10 mV:
    a rail or divider fault. Go back to row 2.9.

  Do not go on until the band in volts is met on both channels.

### 6.2: supply 2, + on a motor pad, − on the bus, raise the current until TRIP

- **Path and sign:** correct. The current runs motor pad → shunt → phase
  node → the high-side MOSFET's body diode → VBUS. In the shunt it flows
  from MOT to PH. The amplifier's IN+ is on the PH side (`circuit.py`:
  S+ is `SNS_P`, which is on the PH side), so SO falls and the
  **lower** comparator fires. "Negative side" is right.
- **Reachable:** the motor pad is a hole (see above), and "the bus" is
  not named. **Corrected:** "− to J15 (BATTERY +, which reaches the bus
  through the fuse F1)". Use a heavy lead or a soldered pigtail at 14 A,
  not a test hook. Watch TRIP at U20 pin 5 (U41 pin 5 for motor 2) with
  a fine probe tip or a tacked wire. Do not let the tip slip onto pin
  6, which is +3.3 V. To see "some comparator fired", R47 pad 2 (OC_N)
  is easier.
- **Error, the motor must be disconnected:** with a motor connected, the
  current injected at pad A also flows through the windings to pads B
  and C, and on to the bus through their own diodes. Shunt A then
  carries only part of it, and the trip appears at a higher supply
  current, or not by 14 A at all. **Corrected:** "no motor connected".
- **Gap, the bridge asleep has to be made sure of:** no run command, and
  ENABLE low (R6 pad 1). **Corrected:** also hold the stop wire at
  "stop", so that SYS_OK is low as well. `clear` still works over CAN
  with the stop wire low (`clear_faults` only needs the state to be OFF,
  `channel_core.v`).
- **Error in the equipment, supply 2 has two jobs:** stage 3 makes
  supply 2 the cable side's 5 V supply, and stage 6 uses it for 14 A
  into the bus. 6.4 needs CAN, so the cable side must be powered while
  6.2 is set up. If one supply, or a dual supply whose outputs share a
  common, does both, 6.2 puts the cable's ground at the bus (+24 V).
  The CAN adapter's ground usually goes back to the PC's earth, and the
  scope's ground clip on the board's ground is also earth. That shorts
  the bus to ground through earth, and supply 1 goes into its limit.
  **Corrected:** a third floating source for the cable side (or the
  adapter's own 5 V), with no connection to supply 2. Before starting,
  check with the meter that supply 2's − has no path to earth.
- **Expected:** "TRIP goes high between 8.3 and 13.4 A and stays high"
  is right by the latch's design (SN74LVC1G74 p4: PRE sets Q; only a
  clock with D = 0 clears it). Add a check before the current flows:
  **TRIP low and TRIP_OK high.** The FPGA clocks the latch once after it
  loads (`channel_core.v`, `booted`).
- **Gap, the host cannot see this trip:** the status bit "tripped" is
  set only while running (`channel_core.v`: `if (t2 && run) tripped <=
  1`). No register holds the raw latch. With the bridge asleep, only a
  probe on U20/U41 pin 5 shows it. Say so in the row.
- **Current limit, heat and stop condition, missing or vague:** "raised
  slowly" and "seconds, not minutes" are all the row gives. 1.2 V is the
  diode's most at 100 A (IPB027N10N5 p5), so 13.4 A × 1.2 V = 16 W is an
  upper bound. The datasheet's junction-to-air figure is 40 K/W on 6 cm²
  of copper (p3), so 16 W cannot be held. The board's own copper is
  better, but the project has no figure for one MOSFET with 16 W in it
  (lesson 23 counts the whole board). Raising the current slowly is
  exactly what heats the part most. **Corrected:**
  1. Set supply 2 to 3 V, with its current limit at 0. Switch on and
     raise the limit to 5 A. Read SO for that phase. Expect 1.659 V
     − 0.050 V (10 mV per ampere, from the shunt and INA240 p5). Then
     switch off.
     - SO rises instead of falling: the amplifier's sense lines are the
       wrong way round. Stop; the FPGA would then read every current
       with the wrong sign.
     - SO changes by 25 mV instead of 50: a gain-50 part (INA240A2) was
       fitted.
  2. Work out this phase's trip current from SO's step and the measured
     threshold.
  3. Raise the limit to 14 A over no more than about 5 s and note where
     TRIP goes high. **Stop at 14 A** whether it tripped or not. Switch
     the supply's output off.
  4. Let the MOSFET cool between pads. Check it with a finger near it,
     or read the TEMP_FET voltage at the thermistor (row 2.12 gives
     1.66 V at 25 °C, lower when warm).

  A lower-heat alternative is to put supply 2's other lead on the phase
  node (Q1 pin 3, or the shunt's I+ pad, R1 pad 1) instead of J15. The
  current then passes through the shunt only (14 A × 0.5 mΩ = 0.1 W)
  and no diode heats. The cost: a 14 A connection to a component lead,
  which needs a soldered wire, next to the gate lead (pin 1).
- **A wrong reading means:**
  - No trip by 14 A: follow the chain. SO (R146 pad 1) → TRIP_x (R146
    pad 2) under the lower threshold (C52 pad 1)? → OC_N (R47 pad 2) low?
    → OC_N_CLEAN (U19 pin 4) low? → TRIP (U20 pin 5) high? The first
    point that does not follow is the fault.
  - A trip well under 8.3 A: an amplifier offset, a gain-50 part, or a
    threshold divider fault. Compare with step 2.
  - TRIP high before any current flows: a comparator is already over its
    threshold. Look at OC_N and each TRIP_x.
  - The supply cannot reach the current at 3 V: a poor contact or a long
    lead. Do not raise the voltage much. A higher voltage only heats the
    contact.

### 6.3: supply 2, + on ground, − on a motor pad

- **Path and sign:** correct. J16 → ground → the low-side MOSFET's body
  diode → PH → shunt (PH to MOT) → pad. SO rises; the upper comparator
  fires.
- **Voltages at the pad:** correct. The pad sits about one diode drop
  below ground. The amplifier allows −4 V (INA240 p4, recommended
  operating conditions). The phase divider puts −1.2 × 3.3 / 85.7 = −46
  mV on SENS_x, inside the converter's −0.1 V (ADS7038 p4) and the
  switch's −0.5 V (SN74LVC1G66 p5, as `circuit.py` cites it).
- **Reachable:** + to J16 (BATTERY −). Otherwise as 6.2.
- **Gaps:** the same as 6.2: motor disconnected, current limit 14 A,
  time limit, a separate cable-side supply, and probe TRIP at pin 5.
  Step 1 now expects SO = 1.659 + 0.050 V at 5 A.

### 6.4: `clear`, TRIP low again

- **Expected:** right. `clear_faults` writes stop, waits for OFF, then
  writes control bit 1. That makes an 8-clock pulse on TRIP_RESET
  (`channel_core.v`: `pulse <= 4'd8`), 0.22 µs at 36 MHz.
- **Gap, the host's "clear" passing proves nothing about the latch:**
  `clear_faults` checks only the status word. The status word does not
  show the latch while the bridge is asleep (see 6.2). **Corrected:**
  "TRIP low at U20 pin 5 and TRIP_OK high at U20 pin 3, measured. The
  pulse can be caught on a single scope shot at R48 pad 1."
- **A wrong reading means:**
  - TRIP still high, with OC_N (R47 pad 2) low: a comparator is still
    over its threshold. Is current still flowing? Is a lead still
    connected? A latch cannot be cleared while PRE is held low.
  - TRIP still high, with OC_N high: the pulse did not arrive. Check
    R48 pad 1 on the scope. Check that the host is talking to the right
    channel.
  - A later `torque` that says "stopped by itself" with no fault named:
    the FPGA refuses to run while the latch is high (`run_req ... &&
    !t2`). It is the same fault.
- **Gap in the order:** the paragraph says to do 6.2 and 6.3 "on each of
  the six motor pads", but not that 6.4 comes after every trip.
  **Corrected:** for each pad: 6.2, 6.4, 6.3, 6.4.

### 6.5: motor connected, `torque 4 --seconds 1`

- **Error, no current will flow (blocking):** kp and ki (registers 3
  and 4) are 0 after reset (`can_regs2.v`, `if (rst) ... kp <= 0; ki <=
  0`). They are written only by identification (`ident_load`) or by
  hand. With both 0 the current loop outputs no voltage. Clamp and
  register 10 read 0 A. Identification comes in stage 7, after stage 6.
- **Error, "the rotor swings to one place and holds" is true only with
  no encoder plugged in:**
  - Before identification the angle is (count − offset 0) × 7 pole
    pairs (reset values, `can_regs2.v`).
  - With an encoder plugged in, the sensor offset is wrong. A torque
    current then pushes with the same sign at every rotor position, so a
    free rotor **spins up**. On a bench supply that breaks safety rule 4
    (the 1,700 rpm in the hazards table).
  - With no encoder the count stays fixed (lesson 19: an absent encoder
    reads high, high, high), the angle is 0, and the rotor does line up
    and hold.
- **Error, "4 A in the clamp" (which wire?):** at angle 0, which is the
  rotor lined up with phase A ("offset: the sensor's count when the
  rotor is lined up with phase A", `registers.py`), a torque current is
  across phase A. Phase A carries 0 A, and phases B and C carry ±0.866 ×
  4 = ±3.46 A. Register 10 reads 4 A by construction, so it is not an
  independent check. The clamp is the independent check, and the row
  does not say which wire.
- **Gap, the accuracy band leaves out the clamp:** "1.7 %" is the shunt
  (1 %), the amplifier's gain (0.2 %, INA240 p5) and the rail. A DC clamp
  at 4 A usually has a larger error and an offset of its own; no
  instrument is named, so its own specification has to be added.
  Zero the clamp first.
- **Corrected step (preferred):** move rows 6.5 to 6.8 after stage 7's
  identification. Stage 7 already keeps the test resistors fitted, and
  its first part (`identify.v` step 1) uses plain voltage, not the
  current loop, so it needs no gains. Then:
  "6.5: rotor **clamped**. `torque 4 --seconds 1`. Read the angle
  (register 11). The phase currents are ia = −4 sin θ, ib and ic a
  third of a turn apart. Clamp the wire with the largest share. Expect
  that figure within the clamp's own accuracy plus 1.7 %."
  The check of the current reading against the clamp can also be done
  in identification's step 1. There the rotor is lined up with phase A,
  and phase A carries the whole test current.
  - **Alternative:** write kp and ki by hand from the motor's
    datasheet. The project has no recipe for doing that from the host.
- **Stop condition, missing:** if the speed shown by `torque` rises
  (the host prints the speed every 0.25 s), pull the stop wire.

### 6.6: `torque 17 --seconds 1`, expect a trip

- **Expected, mostly right:** with any rotor angle the largest phase
  current is at least 0.866 × 17 = 14.7 A. That is over the 13.4 A
  highest trip, so it trips, with 1.3 A to spare at the worst angle. The
  host does not print "status: tripped". It exits with status 1 and
  "the channel stopped by itself: tripped" (`cli.py`, `_run_for`).
  **Corrected:** say that, then run `status`. Expect "tripped yes,
  fault_over no" (bits 7 and 3).
- **Gap, peak current:** "1.6 A above" is the bound with the whole bus
  across two windings for 2.08 µs: 24 / (2 × 16 µH) × 2.08 µs = 1.56 A.
  The FPGA paces the current target at 8 A per 50 µs period (`I_SLEW`),
  so the real overshoot will normally be smaller. Call it "at most".
- **Gap, how to see 2.08 µs:** a DC clamp is usually far too slow to
  see a 2 µs delay, and the equipment list gives no bandwidth. **Corrected:**
  - scope channel 1 on SO of the phase that carries the most current
    (R146 to R148 pad 1; the amplifier is 400 kHz, INA240 p5);
  - channel 2 on that phase's low-side gate (Q2/Q4/Q6 pin 1);
  - trigger on SO crossing the measured upper threshold.
- **Error in what 6.6 and 6.7 prove, "what stopped the bridge was the
  board":** the FPGA also reads TRIP, and it drops its own run state
  two clocks later (`channel_core.v`, `t1`, `t2`; `run_req ... && !t2`).
  So 6.6 does not show that the board **alone** would have switched the
  bridge off. 6.7 only shows that the FPGA's **current limits** (80 A,
  70 A) did not act. **Corrected 6.7:** in addition, scope the FPGA's
  command line (INL_x at its 1.5 kΩ pull-down, e.g. R8 pad 1) and the
  same line after the trip gate (DRV_INL_A at U13 pin 3). Trigger on
  TRIP. The gate's output must fall first, at TRIP_OK's edge, before the
  FPGA's own line falls. A fully static proof needs a way to hold the
  FPGA's commands high, which the project does not have.
- **Stop condition, missing:** if no trip comes, the current is held
  at 17 A for the whole second, with nothing but the FPGA's 70 A limit.
  **Corrected:** "rotor clamped. If the host shows iq near 17 A and
  RUN, pull the stop wire and do not go on to stage 7 or 8."

### 6.8: the overshoot on the scope

- **Error, the probe point:** the low-side MOSFET's drain is the phase
  node (PH, the tab of Q2), **not** the motor pad. The 0.5 mΩ shunt and
  its copper lie between them, and the spike at the pad is smaller than
  at the MOSFET. **Corrected:** probe at Q1 pin 3 or R1 pad 1 (PH) for
  the tip, with a short ground spring to Q2's source lead (pin 3), not
  the long ground clip.
- **Gap, only one direction is measured:**
  - Current flowing into the bridge: turning the low side off drives PH
    **above** the bus. That stresses the low-side MOSFET.
  - Current flowing out: turning the high side off drives PH **below**
    ground. That stresses the high-side MOSFET.

  Both must be written down.
- **Error, scaling a 4 A reading to 86 A by "volts per ampere" can
  underestimate:**
  - At low current the switch-node edge is set by the load current
    charging the node's capacitance, not by the gate driver. By the
    document's own figures that is 5.22 nF per node (row 5.10) against
    a 12.1 ns edge (the equipment table, lesson 02).
  - The edge becomes gate-limited only above about 5.22 nF × 24 V /
    12.1 ns = 10.4 A. At 4 A the edge takes about 31 ns.
  - A slower edge means a slower change of current, and so less spike
    for each ampere. A small figure measured at 4 A is therefore not
    evidence for 86 A.

  **Corrected:**
  - Take the main reading at the 6.6 trip, which switches about 11 to
    15 A. Treat 4 A as a cross-check only.
  - Read the **ringing frequency f** as well. The stray inductance is
    then L = 1 / ((2π f)² C), with C the off MOSFET's Coss at 24 V,
    read from the curve on IPB027N10N5 p8. For scale, 10 nH with 5.22
    nF rings at about 22 MHz, and with 1.21 nF at about 46 MHz.
  - Put the measured L back into the hand model of lessons 02 and 08,
    rather than scaling volts per ampere.
  - The scope and probes need about 100 MHz or more to show this. The
    equipment table gives no bandwidth.
- **Gap, the stage 8 test is not explained:** "volts per ampere × 86 A
  + 63.1 V under 100 V" needs 0.43 V per ampere or less. The hand figure
  is 1.67 V per ampere, which gives 207 V. So the test passes only if the
  measured figure is a quarter of the hand figure. Say that plainly,
  because stage 8, row 8.3, says to "replace" the 30 A ceiling with this
  measurement.
- **Gap, 86 A is not the current switched:** the current is switched
  off about 2 µs after the level is crossed, so it is the trip level plus
  the rise in that time. With lesson 15's motor at 63.1 V that is about
  63 / (2 × 16 µH) × 2.08 µs = 4 A more. For a short to battery negative,
  lesson 14 gives a 130 A peak. **Corrected:** use the peak, not 86 A.

## After 6.8 (an inconsistency)

The text under stage 6's introduction says "Then the test resistors come
off, and row 2.9 is read again". Stage 7 says they stay fitted, and
stage 8 takes them off. **Corrected:** move that sentence to stage 8.
Also add "repeat 6.5 to 6.8 for motor 2 (J4 to J6, R92, U41)". The
stage names motor 2 only in 6.1.

## Every gap and error, in one list

| # | Row | Kind | What is wrong | Corrected |
|---|---|---|---|---|
| 1 | 6.5–6.8 | error, blocking | kp = ki = 0 after reset (`can_regs2.v`); `torque` makes no current until identification (stage 7) | move 6.5–6.8 after stage 7's identification (test resistors still fitted), or write gains by hand |
| 2 | 6.5 | error, safety | with an encoder plugged in and no identification, a free rotor spins up on a bench supply; "swings and holds" is true only with no encoder | clamp the rotor; after identification expect torque against the clamp |
| 3 | 6.5 | error | "4 A in the clamp" names no wire; at angle 0 phase A carries 0 A and B, C carry 3.46 A | clamp the phase with the largest share from register 11, or check in identify step 1 on phase A |
| 4 | 6.5 | gap | the band leaves out the clamp's own error | add the instrument's specification; zero it first |
| 5 | 6.2, 6.3 | error | the motor is not said to be disconnected; connected, it carries part of the injected current | "no motor"; do 6.1–6.4 before soldering the motor, or use pigtails |
| 6 | 6.2, 6.3 / equipment | error, safety | supply 2 is both the cable side's 5 V and the 14 A source; shared, it can short the bus to ground through earth | a separate floating source for the cable side; check supply 2's − has no path to earth |
| 7 | 6.2, 6.3 | gap | no maximum current, no time limit, up to 16 W in one body diode (1.2 V, IPB027N10N5 p5; 40 K/W, p3) | check SO at 5 A, then reach the trip within about 5 s, stop at 14 A, cool between pads; or inject at the phase node |
| 8 | 6.2, 6.3 | gap | the sign and gain of each amplifier are not checked, though the current flows anyway | SO = 1.659 ∓ 0.050 V at 5 A; the wrong direction means the sense lines are reversed |
| 9 | 6.2 | gap | "the bus" not named; the motor pads are holes, not pads | − to J15 with a heavy lead or pigtail |
| 10 | 6.2–6.4 | gap | TRIP can be seen only at U20/U41 pin 5 (0.65 mm, beside +3.3 V); the host's status cannot show it while asleep | say so; OC_N at R47/R96 pad 2 as the easy point; consider a test point |
| 11 | 6.2 | gap | no check that TRIP is low before current flows | TRIP low, TRIP_OK high first |
| 12 | 6.4 | gap | `clear` passing on the host does not prove the latch cleared | measure TRIP low; see the pulse at R48/R97 pad 1 |
| 13 | 6.2–6.4 | gap | the order per pad is not given | per pad: 6.2, 6.4, 6.3, 6.4 |
| 14 | 6.1 | gap | band only in amperes; the formula takes the amplifier zero to be the exact middle | upper − lower 0.166 to 0.268 V; work out per phase from each SO |
| 15 | before 6.1 | gap | no "supply off, discharge" before soldering the test resistors | add it |
| 16 | 6.6 | gap | the host prints an error and exits 1, not "status: tripped" | say so; then `status`: tripped yes, fault_over no |
| 17 | 6.6 | gap | no way given to see a 2 µs delay; a DC clamp is too slow | scope SO and a gate, trigger on the threshold |
| 18 | 6.6 | gap | 1.6 A overshoot is an upper bound (the target is paced at 8 A per period) | "at most 1.6 A" |
| 19 | 6.6 | gap, safety | no stop condition if the trip fails | rotor clamped; pull the stop wire if iq holds near 17 A |
| 20 | 6.7 | error | the FPGA also reacts to TRIP, so 6.6 does not prove the board alone switched off | scope INL at the FPGA side and DRV_INL after the gate; the gate must fall first |
| 21 | 6.8 | error | "low-side drain (the motor pad)": they are different nodes, with the shunt between | probe PH (Q1 pin 3 / R1 pad 1) with a ground spring to Q2 pin 3 |
| 22 | 6.8 | gap | only the overshoot above the bus; not the undershoot below ground | record both |
| 23 | 6.8 | error, safety | scaling volts per ampere from 4 A is not safe: the edge is current-limited under about 10 A, so the spike per ampere is smaller | take the reading at the 6.6 trip; extract L from the ringing frequency and Coss (p4, p8) |
| 24 | 6.8 | gap | the 100 V test needs 0.43 V per ampere against a hand figure of 1.67 (207 V); not explained | state it |
| 25 | 6.8 | gap | 86 A is the trip level, not the switched peak (+4 A with the motor, 130 A for a short, lesson 14) | use the peak |
| 26 | equipment | gap | no scope or probe bandwidth given; no current-probe bandwidth | about 100 MHz or more for 6.8; a fast current reading from SO |
| 27 | stage 6 text | error | "then the test resistors come off" contradicts stage 7 | move to stage 8 |
| 28 | 6.5–6.8 | gap | motor 2 not repeated | repeat with J4–J6, U41 |
| 29 | `circuit.py` comment | nit | "M1_TRIP J2 pin 20" means the module's connector; the board's J2 is MOTOR 1 B; the socket is J13 | name the board's reference |

## What this dry run does not cover

- Nothing was measured. Every figure is from the design files and the
  datasheets, as cited.
- I did not re-derive the 8.3 to 13.4 A band. A rough sum with 1 %
  resistors, the amplifier's 0.1 % reference and 0.2 % gain (INA240 p5)
  and the comparator's 3 mV offset (LM339LV p8) lands close to it, but
  that is not a check.
- I did not check lesson 14's 2.08 µs for a slow current ramp (it was
  simulated for a short), nor the FPGA's sign convention for phase
  current.
- No figure exists for how long one MOSFET's body diode can carry 16 W
  on this board. The time limit above is a judgment.
- The bus voltage during the 6.6 trip, the clamp's and scope's real
  specifications, and Coss at 24 V (only the curve on p8) are not
  worked out.
