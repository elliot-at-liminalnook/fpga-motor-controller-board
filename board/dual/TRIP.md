# What the trip circuit can prove

A hardware latch remembers a current or voltage fault. It cuts the gate
commands even if the FPGA keeps asking for torque. The FPGA must also
withdraw enable, report the fault and wait for a fresh restart request.
Never use this as the sole protection for a suspended load.

## Changes for review

* H12 and H13. A 680 Ω resistor separates the latch output from the enable
  gate input. With an adjacent pin short at the enable gate, the latch
  still drives the separate PWM veto. The calculated maximum bridge
  current through that resistor is 5.35 mA. The enable output itself may
  stay high until FPGA_EN falls. A 22 kΩ return at the input defaults to
  inhibit. ADC2 input 4 sees that input through 10 kΩ with 10 nF to ground.
  Wait at least 1 ms after a transition. Accept a low through code 650
  and a high from 2500. Reject intermediate or inverted results.
* H9, H10 and H14. ADC1 input 7 monitors the voltage reference and ADC2
  input 7 the high current reference. Both connect through 2.2 kΩ. The
  shared command wire permits simultaneous stimulation only. With all
  gates off and the driver disabled, first check the resting levels. Use
  open drain low on both for 2 ms, require the latch to set, restore both
  to analog inputs and allow 13 ms recovery. Verify both readings again,
  clock the latch only while disarmed, and check both outputs. The proposed
  12-bit bands are 2960–3115 for current and 2820–2940 for voltage.
  Confirm ADC calibration and settling on actual boards. A missing or
  failed test must inhibit arming. A manual restart still requires the
  independent stop test.
* H15. Three series resistors total 82.4 kΩ. Two 11 kΩ and two 16.5 kΩ
  resistors in parallel give 3.3 kΩ. This keeps the original threshold
  and filter response. A single upper short or lower open gives at most
  5.497 V at the comparator under the modeled 93.6 V transient, including
  0.1% initial tolerances. With the original divider, a shorted upper
  would give 6.94 V and an open lower could expose the pin to the bus.
  Comparator 4 watches the low side of the window. An open upper or
  shorted lower now pulls the reading below the low current reference
  and blocks the driver. The lowest permitted bench supply is 24 V
  **at the board**. Anticipate a latched trip during power-up.

## Evidence and limits

Run `python3 sim/29_trip_diagnostics/run.py` and
`python3 sim/27_rail_interlock/run.py`. The first counts 896 upward
fault cases per channel and checks an ngspice pulse against the static
divider calculation. The second verifies the veto through actual logic
connections. See [pin sources](../datasheet-log.md) and the
[original review](../reviews/fix-recheck/22.md).

**Release hold.** These checks exercise the circuit. Require a separate
end-to-end FPGA test and bench measurements before relying on diagnostics.
The 1 V sink level, 20 counts of conversion uncertainty, 20% capacitance
increase and 65 °C departure from room temperature on 1% resistors are
engineering allowances. The 0.1% parts still need an aging and solder-shift
budget. The 5.6 V recommended input limit leaves little margin and the
normal common-mode specification ends at the positive rail. Operation
above that rail is unproven. An opened top part can have the whole
transient across its failed joint. Verify spacing and voltage withstand.

### Temperature sensitivity

For a separate 100 K excursion, take initial tolerance plus 25 ppm/K
for the precision resistors and 100 ppm/K for the 1% parts. Use
3.246–3.390 V supply and ±3 mV offset. See [resistor data](../datasheet-log.md)
and the [LM339LV limits on pp. 6 and 12](https://www.ti.com/lit/ds/symlink/lm339lv.pdf).
Under these assumptions, the static low trip spans 20.923–23.667 V.
The upper trip spans 58.686–62.539 V. Keep the wider 58.2–63.9 V
system allowance for brake and surge studies. Offsets at the actual
supply, shared return noise, ADC leakage, temperature gradients,
power-up and fault dynamics require validation.

With a single upper short or lower open and 93.6 V applied, the worst
of 896 high-going corners per motor reaches **5.5226 V**. This leaves
77 mV to the 5.6 V recommended input limit. A static 94.912 V bus
exhausts that margin. The 6 V absolute maximum is a stress limit.
This calculation applies to the bus divider, not the switching node
on an individual transistor. Measure both at their own returns.

The common latch only proves at least one comparator responded. Test
each path separately on a fixture. An input 7 short to supply, a bad
configuration write, sampling kickback, a break at a comparator pin,
or common loss of reference may defeat a protection. Never drive input
7 high. Confirm the veto and readback load experimentally, including
during brownout and with a charged reservoir. The two 47 kΩ biases
on the inverter outputs favor a trip on loss of drive. They cannot
guarantee behavior with floating supply pins or backfeed. Verify
edges at the enable gate against the 10 ns/V limit. The 680 Ω link
with 5 pF typical input load gives a 3.4 ns time constant before
trace capacitance and output resistance. Do not bridge live pins.

## Stationary winding check

Each bridge has two 47 kΩ resistors in series from the bus to phase A.
With an attached motor at rest and all switches off, all three phases
should sit above ground and below the bus. Check the three voltage
dividers before enabling, with independent restraint for loaded joints.
Require each phase between 3% and 70% of the measured bus as an initial
screen. Record the actual range on a fixture with the intended motor.
Require the sensor and physical motion checks independently.

Run `python3 sim/30_rest_bias/run.py`. At 50.4 V the resistance-only
model gives 11.75 V. Adding typical input current to all six amplifier
pins gives 5.56 V. The disconnected phase A model then gives 15.40 V.
Current through driver sense pins, temperature, tolerances, a turning
rotor and the amplifiers' actual 3.3 V bias require measurements.
The hard-short cases are detectable in the stationary model. One
simulated 2 kΩ partial short passes the broad screen under leakage.
An open gate connection is also undetectable this way. No automatic
switching test is authorized by this result.

## Reading the startup result

The FPGA enforces the sequence in [trip_proof](../../fpga/dual/rtl/dual_top.v).
Read register 33 separately on each channel. All time intervals assume the
36 MHz design and a 20 kHz carrier. Never treat elapsed time as permission
to move. Keep the load supported independently.

| Bits | Interpretation |
|---|---|
| 15–12 | Failure code, decoded in [Startup.message](../../host/motorctl/registers.py) |
| 11–9 | 0 waiting for rest, 1 initial clear, 2 pulling references down, 3 recovery, 4 final clear, 5 ready for manual clear or already cleared, 6 failed |
| 8 | Fresh, valid stationary scan |
| 7–5 | Intermediate checks of the three diagnostic pairs, cleared after each scan |
| 4–2 | Open-drain write active, synchronized trip and latch-reset pulse respectively |
| 1 | Local test passed and manual clear accepted. The separate stop input can still block the channel. |
| 0 | No count change for 63 periods with the bridge off |

Registers 34 and 35 report the latest board and motor temperature codes.
The startup test rejects codes at or below 100 or at or above 4050.
This is an open or short screen. It cannot establish safe temperatures.
The three resting phase checks use 1/32 to 11/16 of the bus reading.
Bus codes 1100–2600 are a plausibility screen only. Do not use the test
to set operating limits. The hardware comparator and bench supply limits
apply independently. Movement during proof, a missed transition or missing
samples blocks acceptance. An unchanged encoder can also mean a broken
sensor. Verify motion independently.

An initial clear is needed because the latch can power up set. The proof
then checks both transitions while disabled. At 20 kHz the write and
recovery windows allow ten periods for command latency, then at least
2 ms pulled low and 13 ms after release. Each clear pulse lasts eight
36 MHz clocks. Wait for the next complete diagnostic scan after the
monitor settling interval. A failure requires investigation and a new
test. A clear in the failed state only requests the retest. The subsequent
manual clear and run are separate commands. A combined clear and run
cannot unlock the channel. A successful test cannot certify every
comparator or the mechanical stop.

The [standalone test](../../fpga/dual/tests/test_trip_proof.py) drives
25 feedback scenarios. [The closed-loop model](../../sim/14_closed_loop/sim.cpp)
uses a 30 ms interval before the host timeline, with the actual latch,
monitor path, converter transfers and nominal external 10 kΩ motor sensors.
Check the release evidence for its result on the selected revision.

## Fault current at turn-off

Run `python3 sim/02_gate_drive/short.py OUTPUT full-set.csv` using the
full-board [loop extraction](fields/README.md) for this PCB. The test
shorts a previously unloaded phase to battery negative through 10 mΩ
and 2 µH with its upper switch on. This extends the lesson 03 fault
through the gate and half-bridge model of lesson 02. The shunt adds
0.5 mΩ. The 50.4 V and 60.3 V sources stay stiff throughout. The latter
combines a fault with a raised bus and intentionally omits a possible
earlier voltage trip. Treat it as a stress case.

The nominal 3.3 V divider sets the upper threshold at 2.447 V, or
79.73 A at 10 mV/A about 1.65 V. For a 60.3 V ideal ramp into 2 µH
the slope is 30.15 A/µs. The [INA240](https://www.ti.com/lit/ds/symlink/ina240.pdf)
is represented by a single 400 kHz pole. With the independent 1 kΩ
and 1 nF filter, convolution of those two lags with the ramp predicts
a crossing after 4.012 µs. Check for −1% to +10% deviation, allowing
for the voltage lost in the switch, cable and loop. Also check current
against the ideal slope to 7%, and peak current and voltage against
a half step to 0.25 A and 0.25 V. Halving the time step tests numerical
resolution only.

The nominal 0.8 µs from threshold crossing to gate discharge combines
the [LM339LV](https://www.ti.com/lit/ds/symlink/lm339lv.pdf) 600 ns
typical comparison with the 200 ns driver estimate of lesson 03.
The timer explicitly starts gate discharge, so the 29 clocks in the
digital plant are not added a second time. A 1.4 µs case tests additional
latency. Neither is a guaranteed bound. The [DRV8353](https://www.ti.com/lit/ds/symlink/drv8353.pdf)
overcurrent soft shutdown description applies to its own VDS or VSENSE
detection. Verify the actual response to simultaneous input inhibition
and enable removal. The external trip path includes the pull-up,
Schmitt gates, latch and logic propagation, omitted as individual parts
here. The nominal model assumes the programmed 100 mA sink remains
active. The 80 and 120 mA runs are sensitivities.

The 330 ns RC and 350 ns total latency cases explore redesigns only.
A quicker trip needs a separate false-trigger analysis under switching
noise. No substitution is approved. Check other cable lengths, current
polarities, a loaded motor, common source inductance, switch avalanche,
diode recovery, amplifier common-mode transients and device operating
area separately. Lumped loop inductance cannot establish absolute pin
stress at the driver or amplifier.

### Revision R result · hold

The worst extracted unsplit loop was M2B at 28.820 nH and 1.911 mΩ
on the 0.20 mm mesh. Of 24 simulated combinations, nine exceeded 100 V.
Changing the time step from 0.2 to 0.1 ns changed the peaks by less than
0.0004 V and 0.002 A. This agreement does not bound physical model error.

| Bus | Filter | Detection to discharge | Peak at 100 mA sink | VDS at 100 mA | VDS at 120 mA |
|---|---|---|---:|---:|---:|
| 50.4 V | 1 µs | 0.80 µs | 142.87 A | 93.11 V | 99.67 V |
| 50.4 V | 1 µs | 1.40 µs | 156.97 A | 95.09 V | 102.00 V |
| 60.3 V | 1 µs | 0.80 µs | 155.05 A | 104.89 V | 111.69 V |
| 60.3 V | 1 µs | 1.40 µs | 171.95 A | 107.15 V | 114.36 V |
| 60.3 V | 330 ns | 0.80 µs | 136.81 A | 102.31 V | 108.64 V |
| 60.3 V | 330 ns | 0.35 µs | 124.06 A | 100.40 V | 106.39 V |

At 60.3 V with the nominal path, 119.59 A was flowing when the comparator
input reached threshold at 4.082 µs. Current rose to 142.64 A before the
gate began discharging. The phase took another 455 ns to fall to half
the bus. Even the quickest hypothetical detector still exceeds the device
rating. Keep the present filter until the switching network, return geometry
and device stress have been addressed together.

### Driver supply and drain sense · HOLD

In the [five-port replay](fields/README.md#driver-pin-replay-on-r--hold),
the steepest 1 µs recovery of VDRAIN is 5.61 to 6.75 V/µs across the
nine fine-grid cases. Resolve this separately from the switch rating.
The 150 V switch option alone does not close the driver's slew concern.
