# Bringing up the first two-channel board on the bench

**Review draft. All powered stages are on hold.** Resolve the outstanding
fixture, switching stress, calibration and cooling issues in the review
package before using the staged procedure. A calculation in this document
does not authorize a bench test.

The proposed procedure uses eight stages. Each
stage adds one thing, and each has a table of what to read and how far
off it may be. Do not go on to a stage until the one before it reads
right. The hardware trip is proven at a small current, with nothing
relying on the FPGA's code, before any large current flows.

**No board exists yet.** Every "expect" below is what the design says,
not what a board did. Where the design has no figure, the row says so.

**Where the numbers come from.** Every table is written by
`board/dual/bringup_check.py`, which reads `board/dual/circuit.py`, the
FPGA's source and the lessons each time it runs. Run it before using
this document:

    python3 board/dual/bringup_check.py            # fails if a table, or a figure in a sentence, no longer matches the design
    python3 board/dual/bringup_check.py --write    # writes the tables again

The sentences between the tables are written by hand. The script fails
if a sentence holds a figure that is in no table.

## Words used

- **Bus:** the battery's voltage as it arrives on the board. Twelve bulk
  capacitors sit across it.
- **Rail:** a supply voltage the board makes for itself from the bus.
- **Current limit:** a bench supply's setting for the most current it
  will give. When the load asks for more, the supply lowers its voltage.
  On the bench this is what protects a board with a fault on it.
- **Floating:** a supply whose output is not joined to mains earth.
- **Gate driver:** the chip between the FPGA and the MOSFETs' gates.
  There is one for each motor. **Asleep** means its ENABLE pin is low
  and it holds every MOSFET off.
- **Dead time:** the wait, with both MOSFETs of a pair off, between one
  switching off and the other switching on.
- **Hardware trip:** comparators on the board that switch a bridge off
  when a winding's current or the bus voltage is too high. They work
  without the FPGA. A **latch** keeps the bridge off until the FPGA
  clears it.
- **Stop line:** one wire in the CAN cable. High means "run".
- **Watchdog:** a timer the FPGA must keep restarting. If the FPGA
  stops, the timer runs out and both bridges are switched off.
- **Cable side:** the part of the board on the CAN cable's side of the
  isolator. It has its own ground and is powered from the cable.
- **Module:** the bought FPGA board that plugs into the two sockets.

## What stands in the way today

Read this first. Some stages cannot be done as the project stands.

<!-- BEGIN blocked -->
| Stage | What stands in the way today | Source |
|---|---|---|
| All powered stages | Hold for independent electrical review, qualified tooling and owner authorization. No fabrication release. | REV-A-PLAN.md |
| Stage 5 onward | Verify both trip latches, gate blanking, readback, off-state immunity and turn-off voltage on a protected low-energy fixture before proceeding | fpga/dual/DRV8353.md |
| Stages 7 and 8 | Use independent mechanical restraint. Prove calibration, current limits, charge blocking and braking under component variation first | BATTERY.md and BRAKING.md |
| Stage 8 | Hold for measured switching stress under faults and cooling validation with both channels. Never reproduce a cable short on an unprotected supply | COOLING.md and fields/README.md |
| Stage 4 | no open-source tool has been chosen to load the FPGA, and no programmer | `fpga/dual/README.md`, "Loading. NOT DONE". Ask the owner before installing one |
| All | Verify fixture clearance and measurement loading before use | See TEST-POINTS.md |
<!-- END blocked -->

## Safety

Each row is a number from the project, with where it is written.

<!-- BEGIN hazards -->
| Hazard | The number | Source |
|---|---|---|
| The bus capacitors hold charge after the supply is off. Nothing on the board is drawn to discharge them: the only sure path is the voltage dividers | 0.41 J at 24 V, 1.82 J at 50.4 V, 2.77 J at 62.1 V. Dividers: 14.95 kΩ; with 1.44 mF the voltage falls to 37 % every 21 s. To under 1 V by the dividers alone: 68 s from 24 V, 84 s from 50.4 V, 89 s from 62.1 V. The supplies help only down to about 6 V (about 0.4 s from 24 V at the bare board's heaviest load, longer in practice); from there it is 38 s more | `circuit.py`: R33, R34, R35, R149, R150, R151, R226, R227, R228, R229, R82, R83, R84, R155, R156, R157, R237, R238, R239, R240, R163, R164, R165, R170, R171, R172; the bulk and ceramic capacitors on VBUS. LM5164 p1 for the 6 V. Lesson 12 on this board still says 23 s: it counts two dividers and the bulk capacitors only, and `circuit.py` now draws 6 dividers |
| A supply the wrong way round destroys the board. Nothing on it stops that | no number: there is no part. The current runs through the twelve MOSFETs' own diodes and the surge diode, and the bulk capacitors see reverse voltage | `circuit.py`, block 4, "A BATTERY THE WRONG WAY ROUND DESTROYS THE BOARD" |
| Connecting a live, stiff supply rings the bus above its parts' rating. A bench supply with a large output capacitor is such a source | 82 V on the bus with half a metre of lead and a 2 mΩ source, against the 80 V of the gate drivers and bulk capacitors; about 764 A even with the assumed battery. Charge through 4.7 Ω ±5% with verified voltage match and timeout per BATTERY.md | lesson 12 on this board (`sim/12_power_on/DUAL.md`); `circuit.py` REQUIRED_OFF_BOARD |
| Treat the supply as unable to receive charge. Calculate the worst case with both brake loads open. Require qualified external loads and cutoffs before rotation. | from 24 V the capacitors take 2.09 J before the over-voltage trip's lowest level, 59.1 V. A rotor of 1e-4 kg m² (lesson 14's assumption) holds that much at 1,900 rpm; the same motor can reach about 6,100 rpm on 24 V. The trip then switches the bridge off at 59.1 to 62.1 V and the bus STAYS there (see the first row). With a bridge off, a motor turned fast enough charges the bus by itself: the FPGA must keep the motor's own voltage, wire to wire, under 58 V | lessons 04 and 13 on this board; lesson 15 (top speed, scaled by the voltage); `circuit.py` FPGA_MUST and its over-voltage divider |
| No board fuse. A battery requires the qualified harness | Use current limiting on the bench. The candidate external 10NH1GBAT80B is rated 80 A. Require verified clearing for prospective faults up to 10080 A. | BATTERY.md, Mersen battery fuse data p2, lesson 24 |
| Loss of gate driver configuration | On every start, check registers 2 to 6 against 400, 380, 380, 329, 2A3 (hex). Require readback before PWM. Bit 11 flags a mismatch or nFAULT. Verify 550 mA source and 100 mA sink settings, actual gate edges and no simultaneous conduction. See fpga/dual/DRV8353.md. The gate driver cannot limit winding current on its own. | lessons 02 and 08 on this board (`DUAL.md` in each); IPB027N10N5 p4 |
| The bulk capacitors' ripple rating | checked for about 30 A held in both motors at once, not the 60 A the FPGA allows after reset | `circuit.py` FPGA_MUST (lesson 09 on this board) |
| The module can be plugged in turned half a turn | 5 V lands on other pins. Nothing electrical stops it | `circuit.py`, block 2, NOT COVERED (a); OPEN |
| The power-up state of the two trip latches is not defined | TRIP may read high or low until the FPGA has clocked TRIP_RESET once | `circuit.py`: U20, U41 have no power-on reset drawn. No reference: read from the circuit, not from a lesson |
| The oscilloscope's ground clip is earth | clip it to the board's ground only. On a phase node it shorts up to 62.1 V through the scope; on the cable side it joins the two sides the isolator keeps apart | `circuit.py`, block 7 (the isolator) |
<!-- END hazards -->

The rules that follow from the table:

1. **Measure the bus with the meter before touching the board, every
   time.** Switching the supply off does not empty the capacitors. Use
   the discharge resistor across the two battery pads, then measure
   again.
2. **Check the polarity with the meter before the supply's leads touch
   the pads.** Connect with the supply's output switched off, then
   switch it on. The current limit then charges the bus gently. Never
   plug a supply in live.
3. **Keep the current limit at the stage's setting.** It is the only
   thing that limits a fault on the bench.
4. **On a bench supply, do not let a motor spin fast.** Keep it under
   the speed in the hazards table, or use the battery for that stage.
5. **One ground clip, on the board's ground.** Never on a motor pad,
   never on the cable side.
6. **Take "run" away (`clear`) before releasing the stop wire.**
7. **Fit the module the right way round.** Check its marked corner
   against the board's printed outline before pressing it in.

## Equipment

<!-- BEGIN equipment -->
| What | It must do | Why (the design's figure) |
|---|---|---|
| Bench supply 1, floating, with an adjustable current limit and an output switch | 24 V at 1.5 A for stages 2 to 7; a limit that can be set to 500 mA | the settings table |
| Bench supply 2, floating | 5 V at 40 mA for the cable side; in stage 6, 14 A at a volt or two for the static trip test | the cable side is powered from the cable (`circuit.py`, block 7); the scaled trip is at 8.4 to 13.3 A |
| Multimeter | volts to 3 digits after the point on the 3.3 V rail; ohms up to 150.0 kΩ | the 3.3 V rail's band is 3.246 to 3.390 V |
| Oscilloscope with matched differential probes | resolve 12.1 ns edges and 2889 ns command gaps. Confirm common-mode range, transient voltage rating, bandwidth and rejection at edge frequencies | lesson 02 reset transient screen and FPGA timing |
| Current probe or clamp, DC | 14 A for stage 6; 80 A for stage 8 | the trip levels |
| CAN FD adapter that Linux shows as a network device, with the cable's 5 V and stop wire brought out | identifier 0x100 (motor 1) and 0x110 (motor 2) | `dual_top.v` (CAN_ID, a placeholder); `host/motorctl` (python-can, untested on hardware) |
| A programmer for the module's four programming pins | NOT CHOSEN | `fpga/dual/README.md`, "Loading" |
| Two resistors of 1.5 kΩ, 1 % | soldered across R43 and R92 for stage 6 | brings the hardware trip from 80.2 A to 10.8 A |
| A discharge resistor on insulated leads | about 100 Ω: the bus then falls to 37 % every 0.14 s | takes 2.77 J at the very most. Its power rating: no reference, a bench tool |
| The motor, free to turn, and a way to clamp its rotor | for stages 6 to 8 | lessons 15 and 16 |
| For stage 8 only, qualified pack harness and two brake assemblies | External 80.0 A battery fuse, 4.7 Ω ±5% monitored precharge, independent pack isolation and welded switch detection | BATTERY.md and BRAKING.md. No pack test before qualification |
<!-- END equipment -->

## Settings used in the stages

<!-- BEGIN settings -->
| Setting | Value | Where it comes from |
|---|---|---|
| Bench voltage, stages 2 to 7 | 24 V | this procedure's choice: over the 15 V that TI's 12 V design asks (LM5164 p16) and the 15 V the gate driver's full gate voltage is given at (DRV8353 p12), under the flat battery's 36 V |
| Energy in the bus capacitors at that voltage | 0.41 J | ½ C V², C = 1.44 mF (1.4 mF of bulk capacitors and 36 µF of ceramic ones at their printed value, counted from `circuit.py`) |
| Current limit, stage 2 (no module) | 500 mA | three times what the board's 1.0 W at most takes at 6 V, the 12 V regulator's least input (LM5164 p1), rounded up to 50 mA. Lower and the supply may stick in its limit while the rails start |
| Current limit, stages 4 and 5 (module fitted) | 1450 mA | the same rule with the module's allowances added (`circuit.py`, LOADS) |
| Current limit, stages 6 and 7 (current in a motor) | 1.5 A | twice (the board with both drivers awake, and 1.5 × I² × 42.2 mΩ at the scaled trip's highest 13.3 A), rounded up to 0.5 A. 42.2 mΩ is lesson 15's motor and board; another motor changes it |
| Cable-side supply | 5 V, limit 40 mA | twice the most the cable side draws, 19.7 mA (see stage 3) |
| "Discharged" | under 1 V | this procedure's choice: 0.7 mJ left |
<!-- END settings -->

See [the fixture map](TEST-POINTS.md) for low-voltage probe pads.
Other checks identify component pads. A net name such as `M1_INL_A` is the name in
`circuit.py` and on the schematic; `M1_` is motor 1 and `M2_` motor 2.

## Stage 1: look, then measure with no power

Nothing is connected. The module is not fitted.

**Look first.** Under a magnifier: every polarised part the right way
round (the twelve bulk capacitors, the diodes, each chip's pin 1); no
solder bridge between the pins of the gate drivers, the converters or
the two module sockets; the M5 battery posts fitted with correct polarity; nothing metal loose on the
board.

**Then the meter, on ohms.** The "expect" column counts the resistors
drawn and nothing else. The chips are in parallel with them, so a real
reading is the same or lower. A reading that climbs is a capacitor
charging from the meter: wait for it to settle. If a reading looks low,
swap the meter's leads and take the higher of the two.

<!-- BEGIN stage1 -->
| # | Between | Expect (resistors only) | A fault looks like | What it proves |
|---|---|---|---|---|
| 1.1 | battery + and − terminals, harness removed | climbs for some seconds, then 14.95 kΩ or less | stays near 0 Ω | no short on the bus. Inspect the external fuse separately |
| 1.2 | 12 V rail and ground | 11.79 kΩ or less | under 15.4 Ω, which is the rail's heaviest load seen as a resistor | no short on the 12 V rail |
| 1.3 | 5 V rail and ground | 32.62 kΩ or less | under 3.2 Ω | no short on the 5 V rail |
| 1.4 | 3.3 V rail and ground | 1.14 kΩ or less | under 17.8 Ω | no short on the 3.3 V rail |
| 1.5 | 3.3 V rail and 5 V rail; 5 V and 12 V; 12 V and the bus | each well over the two rails' own readings added | near 0 Ω | no rail bridged to its neighbour |
| 1.6 | each of the six motor pads and ground | A 48.23 kΩ, B and C 85.70 kΩ | near 0 Ω: a low-side MOSFET shorted | the phase dividers; no shorted low-side MOSFET |
| 1.7 | each of the six motor pads and the bus | A 48.92 kΩ, B and C 100.6 kΩ, red lead on the bus. The other way round the MOSFET's own diode conducts | near 0 Ω both ways: a high-side MOSFET shorted | no shorted high-side MOSFET |
| 1.8 | each of the twelve bridge gates to its own source | about 60.00 kΩ if the driver presents its sleep resistance. A 100 kΩ local resistor parallels the driver's nominal 150.0 kΩ (DRV8353 pp14, 36). Unpowered silicon can differ | near zero or open. At 100 kΩ check the driver path. At 150 kΩ check the resistor | compare all six legs and inspect local connections, sim/26 |
| 1.9 | each of the 17 lines the module drives, and ground | 1.50 kΩ | open, or near 0 Ω | the pull-downs that keep the bridges off while the FPGA loads |
| 1.10 | ENABLE of each driver (R6, R55) and ground | 9.09 kΩ: the 10.00 kΩ drawn beside the driver's own 100 kΩ (DRV8353 p12) | open | the drivers stay asleep by default |
| 1.11 | the board's ground and the cable side's ground (CAN connector pin 2) | no path (over the meter's range) | any reading | the isolation gap is not bridged |
| 1.12 | CAN connector pins 5 and 2 (cable's 5 V and ground) | 2.70 kΩ, the bleed resistor R145 | near 0 Ω | no short on the cable side |
| 1.13 | CAN connector pins 3 and 4 (CANH, CANL) | no path with the jumper off; 120 Ω with it on |  | the end-of-bus resistor R104 |
| 1.14 | CAN connector pins 1 and 2 (stop wire and cable ground) | 7.73 kΩ; down to 5.54 kΩ if the meter turns the clamp diode on | open: a board that would run with the stop wire broken | R102, which stops the board when the stop wire is open |
| 1.15 | both drivers, CIN positive to +12 V and to CVCC positive | continuity to +12 V. No short to CVCC or VBUS | bridge between 43 and 44, or open VIN | buck disabled, VIN separated from VCC and battery |
| 1.16 | both switched brake returns to GND with resistors removed | no hard short, compare both polarities on both branches | short in both directions | a welded switch could leave nearly 3 kW in one resistor. Inspect gate pull-down and diode polarity separately |
| 1.17 | each disconnected external brake assembly, four-wire meter including its leads | 0.855 to 0.945 Ω over the entire operating temperature range | out of range or case insulation fault | resistance only. Confirm inductance, temperature cutout, pulse energy and pack disconnect separately per BRAKING.md |
<!-- END stage1 -->

*Not covered:* a short between two signal lines; a part of the wrong
value; a chip fitted turned round. The powered stages find most of
those. A wrong meter reading here is a reason to look, not a proof.

## Stage 2: first power, at low voltage, behind a current limit, no module

The module is not fitted. No motor, no CAN cable.

1. Set supply 1 to the bench voltage and the stage 2 current limit, with
   its output off. Check polarity. Connect. Put the meter's leads on the
   3.3 V rail.
2. Switch the output on and watch the supply's own display. The current
   shows the limit for a moment while the capacitors charge, then falls.
   If it stays in the limit, or the voltage does not come up, switch off
   and go back to stage 1.
3. Read each row.

<!-- BEGIN stage2 -->
| # | Measure | Expect | Band | Source |
|---|---|---|---|---|
| 2.1 | supply current once the rails are up | about 41 mA or less | over 81 mA: switch off. That is twice the sum: the sum takes 85 % for each regulator, which is an allowance, and a lightly loaded regulator does worse. Near 0 mA: no rail is running | `circuit.py` LOADS without the module's rows, each a datasheet's most, through three regulators; the dividers; the 12 V regulator's own 0.88 mA (LM5164 p5); the drivers asleep (40 µA each, DRV8353 p12) |
| 2.2 | 12 V rail | 12.20 V | 11.69 to 12.60 V | R132 over R133 on 1.181 to 1.218 V (LM5164 p5); lesson 17's 12.20 V |
| 2.3 | 5 V rail | 5.004 V | 4.92 to 5.09 V | R135 over R136 on 0.788 to 0.812 V (TPS62933 p6) |
| 2.4 | 3.3 V rail | 3.318 V | 3.246 to 3.390 V | R137 over R138 on 0.588 to 0.612 V (TLV62569 p4) |
| 2.5 | ripple on the 12 V rail (scope, AC coupling) | under 50 mV |  | lesson 17 |
| 2.6 | ripple on the 3.3 V rail | about 27 mV, in bursts | the lesson's model gives 12 mV; TI's own picture, scaled, 27 mV | lesson 17, "Things to know" |
| 2.7 | start order (scope: bus, 12 V, 5 V, 3.3 V) | 12 V first; the 5 V regulator starts when the 12 V rail passes 3.6 V; the 3.3 V when the 5 V rail passes 2.4 V, and it is up before the 5 V rail. Nothing starts twice | with a bus that rises in a fraction of a millisecond: 12 V up in 2.9 ms, 5 V in 4.8 ms. Behind a current limit the bus rises far slower and the times stretch; the order must not change | lesson 17, which does not cover a slowly rising bus |
| 2.8 | bus reading at the converters (R35, R84) | 0.924 V | the bus × 0.03851, within 1.9 % | the bus divider; 1 % resistors assumed |
| 2.9 | trip thresholds (R42/R43/R44 and R91/R92/R93) | 2.461 V and 0.857 V | 0.7416 and 0.2584 of the measured 3.3 V rail, within 0.5 % and 1.5 % | which is ±80.2 A (75.7 to 84.7 A over every tolerance: the rail, the resistors, the shunt, the amplifier, the comparator). From your own readings: (upper − lower) / 2 × 100 A for each volt |
| 2.10 | the six current amplifiers' outputs, no current | 1.659 V | half the measured rail, within 2.2 mV | INA240 p5: reference divider accuracy and offset |
| 2.11 | over-voltage reference (OV_TRIP_REF) on each channel | 2.333 V | which trips at 60.6 V on the bus (59.1 to 62.1 V) | the over-voltage divider and reference in `circuit.py` |
| 2.12 | MOSFET temperature reading (TEMP_FET) | 1.66 V at 25 °C | lower when warm. No band: `circuit.py` names no thermistor part, so its curve is not known | R36 with the thermistor |
| 2.13 | each driver's DVDD and VGLS pins | about 0 V | the driver is asleep: both supplies are off | DRV8353 p53, sleep mode |
| 2.14 | six motor pads, motors disconnected | A biased above ground on both bridges, B and C near ground | A near ground or any pad near the bus. Investigate before enable. | Measure each unpowered bridge first. Verify all three readings again with each stationary motor attached and gate drives disabled. See simulation 30. |
| 2.15 | driver VIN at both CIN capacitors | 12.20 V | 11.69 to 12.60 V, stop if unloaded +12 V droops or overheats | DRV8353 pp8–11 and 21, pin 43, RT/SD grounded |
| 2.16 | both brake gate to source voltages, current limited bench input | near 0 V at the low bench voltage | stop on either high gate or unexpected heating | test clamp switching separately with isolated low-energy injection before fitting loads |
<!-- END stage2 -->

A rail outside its band is a fault in that regulator's feedback
resistors or the chip. Do not fit the module on a rail that is out of
band: the 3.3 V rail feeds its pins directly.

*Not covered:* the rails under load (lesson 17 simulates it; the bench
has no load to hand until the module and encoders are there); the heat
in the 12 V regulator; the ripple's effect on a current reading.

## Stage 3: the stop line and the watchdog, with a meter

Still no module. Supply 1 stays on. Supply 2 becomes the cable: its
**Check the [Rev A harness](HARNESS.md) pin by pin. Pins 1 and 5 have
exchanged functions.** 5 V goes to pins 5 (+) and 2 (−) of either CAN connector. Keep supply 2
floating, and do not join its ground to the board's ground: that is the
gap the isolator is there to keep.

The stop wire is pin 1. "High" on the battery side is within a few
tenths of a volt of the 3.3 V rail; "low" is near 0 V. STOP_ISO and
FAR_LOST are the isolator's two outputs; RUN is after the gate that
joins them. SYS_OK requires RUN, a live watchdog and healthy rails.

<!-- BEGIN stage3 -->
| # | Cable side | Stop wire (pin 1) | STOP_ISO | FAR_LOST | RUN | SYS_OK |
|---|---|---|---|---|---|---|
| 3.1 | no power | any | high | high | low | low |
| 3.2 | 5 V | open | high | low | low | low |
| 3.3 | 5 V | to cable ground | high | low | low | low |
| 3.4 | 5 V | to the cable's 5 V | low | low | **high** | low (the watchdog is not fed without the module) |
<!-- END stage3 -->

Only one row may read "run". If RUN is high in any other row, stop: the
board would run with its stop line broken.

<!-- BEGIN stage3b -->
| # | Measure (no module, cable side unpowered unless said) | Expect | Source |
|---|---|---|---|
| 3.5 | current from the 5 V cable-side supply | about 12 mA; at most 19.7 mA | ISO7763 p14 (5.7 typical, 8.6 mA at most), TCAN1044A p5 (4.5, 7.5 mA), the bleed resistor R145, the surge diode's leakage and the stop wire's pull-down |
| 3.6 | the stop wire's level that reads "run" | at least 98% of local cable supply at pin 1. Inverter threshold up to 3.33 V | `circuit.py`, block 7 (SN74LVC1G14 p7) |
| 3.7 | the stop wire's level that reads "stop" | open or ground pin 1. Check below 1.41 V at inverter. Model RUN low 0.081 µs after the wire is driven low | the same; lesson 18 |
| 3.8 | the watchdog's output WDT_OK, and SYS_OK | low, always, without the module | U43: no kick arrives (WDT_KICK is pulled down); its outputs reset at power-up (SN74LVC1G123 p1) |
| 3.9 | ENABLE of each gate driver | low in every row above | ENABLE needs the FPGA's request as well |
| 3.10 | the 17 pulled-down lines; the four chip selects | 0 V; the 3.3 V rail | the pull resistors |
| 3.10a | With power switching disabled, check both trip channels at the measured board supply | Allow initial trip during the voltage ramp. Follow TRIP.md for the disarmed test and both readbacks. | Any missing response, failed reset or diagnostic outside its band blocks motor tests | simulation 29 and TRIP.md. Measure actual thresholds before qualifying the assembly |
| 3.11 | TRIP and TRIP_OK of each channel | one high and one low; which is not defined | U20, U41: see the hazards table |
| 3.12 | encoder outputs to the module (A, B, Z of each port), nothing plugged in | high | lesson 19: an absent encoder reads high, high, high |
| 3.13 | encoder connector, nothing plugged in: pin 1 and pin 10 | pin 1: the 5 V rail. Pin 9 ground. Pin 10: the 3.3 V rail | pin 1 through the supply switch and R143; pin 9 is the motor thermistor's pull-up R37 with no thermistor |
<!-- END stage3b -->

At this stage, scope PG33, RAIL_RAW and RAIL_OK while powering up.
Confirm RAIL_OK goes high with the rails stable. Keep the motor supply
current limited and all motor phases disconnected. With the module
absent, SYS_OK must stay low even with a healthy supply and RUN high.

Before connecting motors, complete the [supply fault tests](RAILS.md).
Repeat stage 4 with RAIL_RAW held low through a current-limited open
drain and RUN high. Check that STOP_OK can rise with watchdog activity,
SYS_OK stays low, and neither bridge receives an enable or PWM.
Record restart behaviour on release. Keep both bridges disabled until
a fresh explicit restart after the stop self-test.

*Not covered:* the cable side's supply between "off" and "on" (lesson 18
simulates it); a second board on the cable; CAN traffic.

## Stage 4: the module fitted, both bridges asleep

**The bridges cannot be left unpowered while the logic is powered.**
The board has one supply input: the rails are made from the bus, and the
bus is on the MOSFETs. What keeps this stage safe is that both gate
drivers are asleep (their ENABLE pins are low until a run command), no
motor is connected, and the supply is behind its current limit.

1. Supply off. Discharge and measure the bus. Fit the module, marked
   corner to marked corner, on its four spacers.
2. **Leave the cable side unpowered** (supply 2 off, no CAN cable)
   until this project's own design is loaded. The module loads whatever
   its own memory holds, and what a new module's memory holds is not
   known here. A design that is not ours may drive any pin. The
   pull-downs only win against pins that are not driven. What still
   keeps both bridges off is the stop line: with the cable side
   unpowered RUN is low (row 3.1), so SYS_OK and both ENABLE pins stay
   low whatever the module does.
   Raise the current limit to the stage 4 setting and power up.
3. Build the design (`python3 fpga/dual/build.py`) and load the file it
   writes. **How to load it is not settled:** see "What stands in the
   way today". The programming header carries the module's own 3.3 V,
   ground and the four programming pins, in the order `circuit.py`
   gives.

What every pin does:

<!-- BEGIN stage4pins -->
| Pins | While the FPGA loads (and with the module blank) | After loading, until the clock generator has locked (2.62 ms and its lock time) | Running |
|---|---|---|---|
| the 17 lines the board pulls down: six INH, six INL, two FPGA_EN, two TRIP_RESET, WDT_KICK | inputs with a weak pull-up. Each line sits at 0.22 V (the pull-up the manual says applies) and no higher than 0.60 V (the strongest in the data sheet); a gate reads low up to 0.8 V | driven low | PWM on INH/INL only after a run command; WDT_KICK a 20 kHz square wave |
| SCLK, MOSI of each channel | pulled up weakly; nothing listens (chip selects high) | driven low | the converters' link |
| CS_ADC, CS_DRV of each channel | high: the board's pull-ups and the FPGA's agree | not driven: the pull-ups hold them high | CS_ADC pulses; CS_DRV pulses after each enable |
| CAN_TX | open: the isolator reads it as high, "bus left alone" | not driven: the same | CAN frames |
| DONE (at its pull-up, R140) | low | high (Gowin UG987, pin table: high once the FPGA is configured) | high |
| RUN, SYS_OK, ENABLE | SYS_OK low: no kicks, so the watchdog's output is low | low | With RAIL_OK high and kicks present, SYS_OK follows RUN. ENABLE requires a run command |
<!-- END stage4pins -->

Then read:

<!-- BEGIN stage4 -->
| # | Measure | Expect | Source |
|---|---|---|---|
| 4.0 | the file to load | Run `python3 fpga/dual/build.py`, check the resulting file and hash. The earlier build in the README was 6,269,796 bytes. Size changes with RTL and routing. | `fpga/dual/README.md` |
| 4.0b | the programming header J14 | pin 1: MOD_3V3, pin 2: GND, pin 3: TCK, pin 4: TDO, pin 5: TDI, pin 6: TMS | `circuit.py`: the order is the board's own choice. MOD_3V3 is the module's own 3.3 V output, for the programmer to sense: never join it to the board's 3.3 V rail |
| 4.1 | supply current, module fitted and loaded, nothing running | about 118 mA or less | `circuit.py` LOADS with the module's ALLOWANCES. This is the figure the design is least sure of: write down what you read |
| 4.2 | the rise in supply current from stage 2 | about 77 mA or less. Roughly, the module's own current at 5 V is the rise × 24 V × 0.72 / 5 V | allowance 200 mA at 5 V; lesson 17's answer changes above about 0.7 A |
| 4.3 | a pulled-down line during loading (scope on an INL line, trigger on the 5 V rail) | never above 0.8 V; about 0.22 V | lesson 20; `board/dual/check.py`, part 10 |
| 4.4 | WDT_KICK once the design runs | 20 kHz square wave, 0 to 3.3 V: a meter reads about 1.66 V | `dual_top.v`: one edge for each channel's finished current sum |
| 4.5 | WDT_OK | high while the kicks arrive; low 1.0 to 1.1 ms after they stop (lesson 14 simulated 0.94 ms) | U43, SN74LVC1G123 p7 |
| 4.6 | SYS_OK with the stop wire high, then low | high, then low | stage 3's table, now with the watchdog fed |
| 4.7 | `python3 -m motorctl --channel 1 status` (from `host/`), and channel 2 | converters ready: yes; multiplier bad: no; gate driver ok: yes; tripped: no after a `clear`; state OFF | `host/motorctl/registers.py`, the status word (bits 8, 10, 5, 7) |
| 4.8 | bus voltage as the FPGA reads it (register 28) | code 1147 at 24 V; one code is 20.9 mV | `registers.py`, VBUS_PER_CODE |
<!-- END stage4 -->

To see the watchdog act (row 4.5): load the design again while watching
SYS_OK on the scope. While the FPGA loads it sends no kicks, so SYS_OK
must fall, and both ENABLE pins with it.

*Not covered:* whether a pin can pulse at the instant the loaded design
takes over (Gowin's documents do not say; row 4.3 is the place to look);
the clock generator's settings, which have never run on a real part;
the multiplier blocks, which check themselves at each start and show a
failure in the status word.

## Stage 5: gate drive, no motor

No motor is connected. The CAN adapter is connected, with the stop wire
high. Current target zero. Ask one channel to run (`torque 0` for a few
seconds, from `host/`), and probe while it runs.

With all power removed and stored energy discharged, connect rated
differential probes directly between each gate and its local source.
Check the probe limits, deskew and reference connections before enabling
the test. Never connect an earth clip to a switching node or defeat the
scope's protective earth. See the
[Tektronix probing guide](https://www.tek.com/en/documents/application-note/probing-techniques-accurate-voltage-measurements-power-converters-oscillos).

<!-- BEGIN stage5 -->
| # | Probe | Expect | Band | Source |
|---|---|---|---|---|
| 5.1 | ENABLE on a valid start | high | Hold PWM off for 24 periods (about 1.2 ms), 11 driver words and ADC initialization. Verify readback | `channel_core.v`, `drv8353_cfg.v`, DRV8353 p18 |
| 5.2 | DVDD | 5 V | 4.75 to 5.25 V | DRV8353 p12 |
| 5.3 | VGLS | 14.5 V | 13 to 16 V | DRV8353 p12, VM at 15 V or more |
| 5.4 | INH and INL of one phase at their pull-down resistors (two probes) | 20 kHz, each high about half the time, never both high | period 50 µs | `dual_top.v`: HALF |
| 5.5 | the gap between INL falling and INH rising, and the other way | 2889 ns | 104 clocks of 27.8 ns; allow one clock either way for the two pins' own delays (an allowance) | `dual_top.v`: DEAD |
| 5.6 | low-side gate (the MOSFET's gate lead) against ground | 0 V and 11 V | 9.5 to 12.5 V; never over 20 V | DRV8353 p13; IPB027N10N5 p3 |
| 5.7 | high-side gate to local source with a suitably rated differential probe | 0 V and 10.5 V | 9 to 12 V | DRV8353 p13 |
| 5.8 | both gates below threshold | positive gap on every edge | At 50.4 V and 76 A the configured model gives about 2272 ns. Verify both directions across load and temperature. Reject overlap | sim/08 dual.py, 550 mA on and 100 mA off |
| 5.9 | the motor pad | a square wave, 0 V to the bus, 20 kHz |  |  |
| 5.10 | the rise in supply current when both channels run with no motor | about 69 mA or less | several times that, or the supply in its limit: both MOSFETs of a pair are on together. Stop | two drivers awake (17 mA each at most, DRV8353 p12), their gate charge (9.9 mA each, lesson 02) and six phase nodes of 5.22 nF charged 20,000 times a second (0.36 W) |
| 5.11 | nFAULT of each driver | high |  | a low means the driver reports a fault: read status |
<!-- END stage5 -->

If row 5.10 reads high, stop at once and look at row 5.8 on a single
shot. Do the same for the second channel.

*Not covered:* the gate waveforms under load current (lesson 08
simulates one hand-over); the driver's own fault thresholds, which are
at their reset values.

## Stage 6: first current, and the hardware trip proven before the code is trusted

**Why scaled.** The real trip level is in the hazards and stage 2
tables. Reaching it on purpose means that current in a MOSFET that is
then switched off hard, on a board whose stray inductance has not been
measured and whose gate drivers are at their strongest setting. That is
the event most likely to destroy the first board. So the trip is tested
in two parts that together cover the whole chain:

- **Its level** is read with a meter as two voltages (row 2.9). That
  proves the resistors.
- **Its action** (comparator, latch, gates, driver, MOSFETs off) is
  proven at a current a bench supply and a motor take without harm, by
  soldering one resistor across the middle resistor of each channel's
  threshold divider. That moves both thresholds towards the middle.

Then the test resistors come off, and row 2.9 is read again.

<!-- BEGIN stage6 -->
| # | Step | Expect | Band | Source |
|---|---|---|---|---|
| 6.1 | fit 1.5 kΩ across R43 (motor 1) and R92 (motor 2); power up; measure the two thresholds | 1.767 V and 1.551 V | the trip is now at ±10.8 A (8.4 to 13.3 A: the band is wide because the two thresholds are now close together). From your own readings: (upper − lower) / 2 × 100 A for each volt | the solver and the hand sum in this script |
| 6.2 | static test, negative side: supply 2 with + on a motor pad and − on the bus, current raised slowly from 0 | TRIP goes high between 8.4 and 13.3 A and STAYS high when the current is taken away | up to 16 W in the MOSFET's diode while it flows: seconds, not minutes | current runs motor pad → shunt → high-side diode → bus; 1.2 V at most (IPB027N10N5 p5) |
| 6.3 | static test, positive side: supply 2 with + on the board's ground and − on a motor pad | the same, through the upper threshold | the motor pad sits up to 1.2 V below ground, inside what the amplifier (-4 V) allows | INA240 p4; ADS7038 p4 |
| 6.4 | `clear` from the host | TRIP low again |  | the latch is clocked by TRIP_RESET |
| 6.5 | motor connected, rotor free: `torque 4 --seconds 1` | 4 A in the clamp and in register 10; the rotor swings to one place and holds | under half the scaled trip's lowest; reading within 1.7 % and one converter step | shunt 1 %, INA240 p5, and the rail being 3.318 V where the FPGA's scale takes 3.3 V |
| 6.6 | `torque 17 --seconds 1`: more than the scaled trip's highest | status: tripped. Every gate off about 2.89 µs after the level is passed; the current peaks about 2.2 A above it | 24 V over two windings of 16 µH for 2.89 µs; another motor: bus / (2 L) × 2.89 µs | lesson 14 (2.89 µs); the trip's own filter is 1.0 µs (TRIP_A), fixed |
| 6.7 | the FPGA's own limits during 6.6 | did NOT act: its over-current fault is at 80 A for 3 periods and register 32 at 60 A | so what stopped the bridge was the board | `safety.v` I_TRIP, TRIP_N; `registers.py` |
| 6.8 | low-side drain to source and high-side drain to source with differential probes | record turn-off peaks at each low-energy step | stop for unexplained ringing or any loss of margin below 100 V. Require independent review before increasing energy | sim/02_gate_drive/extracted.py, geometry-specific R and L |
<!-- END stage6 -->

Rows 6.2 and 6.3 need no switching at all: the bridge is asleep and the
current runs through a MOSFET's own diode. Do them on each of the six
motor pads. Rows 6.5 to 6.8 use the motor as the load: its windings are
the inductance that keeps the current from jumping. Leave the current
filter at its fast setting (register 6, bit 0 clear).

**What this does not prove, and the risk that is left:**

- that the trip acts in time at the real level, with the real rate of
  rise. Lesson 14 simulates it. It is first met for real in stage 8.
- that a MOSFET survives being switched off at the real level. Row 6.8
  measures the spike at a small current so that it can be scaled up
  before anyone tries.
- that the amplifier and shunt read true at the top of their range.
- a short at the board's own pads, with no cable inductance in the way:
  lesson 14 says no trip is fast enough for that.

There is no way to test those at full scale without the risk itself.

## Stage 7: find out the motor, at a safe current

The test resistors stay fitted for the first identification: the
hardware trip is then close above the test current. The command is
under the table, with the test current the script worked out.

**The motor turns.** Its rotor must be free. Compare what it reports
with the motor's own data sheet:

<!-- BEGIN stage7 -->
| Figure | Tolerance against the motor's data sheet | Source |
|---|---|---|
| resistance (with the board's own) | 5 % | lesson 16 |
| inductance | 10 % | lesson 16: the weakest figure |
| pole pairs, sensor direction | exact | lesson 16 |
| sensor offset | 8 electrical degrees | lesson 16 |
| back-EMF constant | 6 % | lesson 16 |
| current afterwards | 5 % | lesson 16 |
| time taken | about 1.1 s | lesson 16 |
| test current | 4 A while the test resistors are fitted (lesson 16 used 10 A for its first motor) | under half the scaled trip's lowest |

    cd host
    python3 -m motorctl --interface socketcan --bus can0 --channel 1 identify --current 4 --save motor1.json
<!-- END stage7 -->

The last step of identification spins the motor. On the bench supply the
speed in the hazards table applies. The project has no figure for how
fast identification spins a motor on the bench voltage, so watch the
supply's voltage display: if it rises above its setting, the motor is
charging the bus. Stop (`clear`) and do this stage on the battery.

*Not covered:* a motor that cannot turn freely; a sensor other than the
one lesson 16 assumes; noise, which the simulated converter does not
have.

## Stage 8: the limits

Take the test resistors off. Read row 2.9 again. From here the supply is
the battery, through its own fuse, its pre-charge and an isolator
switch. Clamp the rotor for the current steps, as lesson 15 does.

<!-- BEGIN stage8 -->
| # | Limit | Figure | Source |
|---|---|---|---|
| 8.1 | hardware trip, test resistors removed, thresholds measured again | ±80.2 A (75.7 to 84.7 A) | row 2.9 |
| 8.2 | winding current (register 32) | 60 A after reset; the most that held in simulation was 76 A with the rotor clamped | lesson 15; `registers.py` |
| 8.3 | PWM before driver readback | prohibited, including after a trip | Stage 5 and DRV8353.md |
| 8.4 | current held in both motors at once | about 30 A | `circuit.py` FPGA_MUST: the bulk capacitors' ripple rating |
| 8.5 | battery current, drawing (register 30) | combined under 40 A sustained and 70 A transient; one channel at 60 A at its corner takes 47 A, two take 95 A | `circuit.py` ENTRY (lesson 15) |
| 8.6 | battery current, charging (register 31) | 0 after reset, which is NO limit. Braking at 60 A from top speed returns up to 26 A | lesson 15; `registers.py` |
| 8.7 | over-voltage trip | 60.6 V (59.1 to 62.1 V). To test it the supply must reach 62.1 V; the bus is then left charged | row 2.11 |
| 8.8 | at a standstill | 60 A in the motor takes under 5 A from the battery | lesson 15 |
| 8.9 | heat | 60 A for as long as wanted only with the frame at 50 °C; 76 A is a short-term figure with no time worked out | lesson 15, quoting lesson 06 |
<!-- END stage8 -->

Go up in steps and stop at the first row that binds. Set registers 30
and 31 before the motor is allowed to spin (`limits --draw ...
--charge ...`). Watch the MOSFETs' temperature: nothing in the FPGA
reads the thermistors yet.

*Not covered:* how long any current above the continuous figure may
last; a battery that refuses charge; field weakening.

## What this whole document does not cover

- It has never been used. The order of the stages is this document's
  judgment, and so are the settings marked as choices.
- The encoder ports with an encoder plugged in, and CAN with a second
  board on the cable.
- Radio noise, heat over hours, vibration.
- Anything the layout adds. The board's stray inductance is the largest
  unknown, and stage 6 is where it is first measured.
