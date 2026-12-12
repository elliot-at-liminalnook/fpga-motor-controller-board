# Lesson 15: how much the board can do

**Characterization only.** The ladder lifts the software clamp in a simulation fixture to
measure trip headroom. Its 76 A plateau is not a usable current rating. The speed sweeps
also bypass the production governor. Use the separate production tests for the governor
and consult the Rev A release holds before drawing any operating conclusions.

`governor.py` runs the production top in both directions. It commands 8 A of opposing
torque after acceleration. With a receptive test source and a 10 A return allowance
per channel, each must deliver more than 5 A opposing current. With zero permission,
the controller should reduce that torque while retaining more than 1 A and slowing
each axis by over 300 rpm. The bare-source control prints the residual reverse current
and energy as a release hold. An independent ideal return blocker and two dump branches
must keep return under 0.1 mA and 0.1 mJ with peak bus below 60.3 V. Hardware verification
remains open. The speed regression is separate from the energy protection check.

`python3 run.py` runs it (about three minutes) and fails if any figure leaves its tolerance.

![torque against speed](limits.png)

## Words used

- **Back-EMF:** a turning motor is also a generator. The voltage it makes grows with speed and opposes the board.
- **Corner speed:** the speed at which back-EMF plus the windings' own voltage drops use all the voltage the board
  can make. Above it the current asked for can no longer be pushed, and torque falls away.
- **Bus:** the battery voltage as it arrives on the board, after the battery's and the lead's own resistance.

## What was run

Everything runs in lesson 14's simulation: the FPGA's own Verilog, the two-channel board as drawn, two motors.

1. **Rotors clamped, current raised in steps** (20, 40, 60, 70, 76, 86 A) on both channels, at the rotor angle
   where one winding carries the whole current.
2. **Full battery, 50.4 V with 0.05 ohm.** Channel 1 asked for 30 A, channel 2 for 60 A, from rest until neither
   goes faster. Then channel 2 brakes at 60 A.
3. **Low battery, 36 V with 0.10 ohm.** The same.

## What it shows

| | Full battery | Low battery |
|---|---|---|
| Largest current held, clamped | 76 A (2.33 N m) | not run; the limit is the trip, not the voltage |
| 86 A asked | board's own trip, 0.25 ms | |
| 60 A (1.84 N m) held up to | 11,080 rpm | 6,600 rpm |
| 30 A (0.92 N m) held up to | 12,220 rpm | 8,200 rpm |
| Shaft power at the 60 A corner | 2,025 W | 1,208 W |
| Top speed, almost no load | 12,900 rpm | 9,250 rpm |
| Battery current, both channels (30 A + 60 A) near the corner | 61.7 A | 59.3 A |
| Battery voltage lost in the battery and lead then | 3.2 V | 6.0 V |
| Braking at 60 A from top speed | 25.8 A back into the battery, bus 52.2 V | 18.7 A back, bus 38.4 V |

Each is checked against a hand figure in `run.py`:

- **Heat when clamped** includes 2 channels × 1.5 × I² × 42.2 mΩ (motor 39, MOSFET 2.7,
  shunt 0.5). During two dead intervals per period, replace each conducting FET drop with
  0.70 V + 2.2 mΩ × |phase current|. The compare offset recovers duty but leaves this
  diode loss. The acceptance band remains 6%.
- **Loaded corner speed** uses the voltage magnitude √((back-EMF + R I)² + (ω L I)²)
  at 95% of requested current. The linear estimate assumes full compare correction.
  At a rail, two phases of opposite current sign each need one physical gap G of
  duty headroom. At sector offset a, the largest line demand is √3 × phase peak × cos(a).
  Average the lesser of the linear ceiling and (1 − 2G)/cos(a) over 0–30° by symmetry,
  and multiply by bus / √3. This approximation ignores ripple and phase lag. Keep the
  linear result visible and check the loaded prediction within 5%.
  Compare speed, current and bus voltage over the same 20 samples.
  On 976bd41 the old speed window lagged by ten samples. It reported
  1,185.5 rad/s when the current averaged 29.85 A, while the window
  crossing 28.5 A actually averaged 1,189.3 rad/s and 28.32 A.

### Current reserve trials

On 976bd41 the 120 ms bridge average was 16.583 A for a 15 A draw
request. Reconstructing power from the simultaneous sampled dq words
gave 15.10 A. With a separate 70 A torque request and field weakening
the peak 1 ms winding average was 63.43 A at 75.125 ms. The q request
at that point was 60 A. Retain both original acceptance tests. Reserve
one eighth of positive draw in the integrator and one sixteenth of
the torque ceiling when field weakening is enabled. The d-axis and
combined vector limits still apply. The ungoverned speed run also
removes pack allocation for characterization. Verify the production
governor independently.

- **Battery power:** torque x speed + 1.5 x I² x R for the two channels. Within 5 % (it came out within 0.3 %).
- **Bus while braking:** battery voltage + current returned x its resistance. Within 0.5 V.

## What battery it takes

- **Voltage sets speed.** Corner speed is close to proportional to the bus. 36 V gives 60 % of the speed of 50.4 V.
- **Current sets torque, and the battery supplies power, not phase current.** At a standstill 60 A in the motor
  takes under 5 A from the battery. At the corner it takes about 47 A per channel
  (2,025 W + 228 W of heat, at 47.3 V). Two channels at 60 A at the corner would take about 95 A.
- **Resistance costs speed twice.** Every 0.01 ohm of battery and lead loses about 1 V at 95 A, and with it
  about 2 % of the corner speed. The low-battery run lost 6 V of its 36 V this way.
- **The battery must accept charge.** Braking at 60 A from top speed returns up to 26 A. The bus rose 1.8 V. The
  over-voltage trip is at 60.3 V. A battery that refuses charge is lesson 13's subject, not this one's.

So for full power from both channels: 12 cells, able to give 100 A, with 0.05 ohm or less including the lead.

## What it found, and what was changed

All six are in the FPGA's code (`fpga/dual/rtl`, `fpga/dual/make_foc_core2.py`). None is in the circuit.

1. **15 % of the voltage could not be asked for.** The loop's "1.0" of voltage was half the bus. The PWM can make
   bus / √3 without distortion. Now 1.0 is bus / √3. Top speed on 50.4 V rose from 11,660 to 12,900 rpm.
   Gains worked out for the old scale are divided by 1.1547 (lesson 14's are).
2. **Hard braking from top speed tripped the board (81 A).** At the voltage limit the controllers' sums kept
   growing ("wind-up"), then overshot when the target reversed. Now a sum is held while its output is at the limit
   and the error pushes further. The current target also moves by at most 8 A per PWM period.
3. **Hard braking at speed then stopped with a false sensor fault.** Phase C is read 5.3 µs after A and B. At
   12,000 rpm and 60 A that is 2.8 A of the 5 A the "three currents add to zero" check allows. Now phase C is
   put back to A and B's moment before the check.
4. **The loop trailed a motor that was speeding up** by 15 to 20 % of the torque asked, when its gains are slow.
   Now the back-EMF is fed forward: speed x a constant, added to the voltage. Register 29 holds the constant.
5. **The voltages were applied a period late**, by when the rotor has turned on (23° at 11,000 rpm). Now the
   angle used on the way back to the PWM is one period ahead.
6. **Zero current read 2 to 3 converter codes off (0.2 A).** Now, each time the bridge starts, the three legs are
   driven alike for 2 ms and the readings averaged as zero. Measuring with the bridge off was tried first and did
   not help: the reading shifts when the bridge switches.

For the board, three things are written down but nothing is changed:

- The trip is at 80 A and the largest current that holds is 76 A. The gap is PWM ripple and overshoot.
- The trip watches each winding. Clamped at the angle where two windings share, 15 % more goes through before it
  acts (89.6 A held in a trial). Nothing should count on that.
- 165 A of range on a 12-bit converter is 0.08 A a step. For motors run at a few amps a higher-gain amplifier of
  the same family is a fitting option: see `board/decisions.md`, entry 37.

## Added the same evening: battery limits and field weakening

Run 4 (full battery) checks three features added to the FPGA's code after the findings above:

| Feature | Register | Result | Hand figure |
|---|---|---|---|
| Battery current limit, drawing | 30 | 15.0 and 14.7 A drawn with 15 A set, 60 A asked | 15 A x bus / speed / Kt |
| Battery current limit, charging | 31 | 8.0 A returned with 8 A set, braking at 60 A asked | the limit |
| Field weakening | 6, bits 15:8 | 15,600 rpm, 18 % above the 13,300 rpm without; 28.4 A of the 30 A allowed spent on it | speed where the applied voltage holds that current: within 0.5 % |

- **Words.** Field weakening: current put against the magnets (negative id) so the motor's own voltage is lower and
  it can turn faster than the battery voltage alone allows. It makes no torque and heats the motor.
- **How the battery current is known:** the FPGA works it out from its own voltages and currents,
  √3/2 x (vd id + vq iq). The bus voltage cancels out, so no division is needed. Switching losses are not counted.
- **The danger field weakening brings, measured.** If the bridge stops while the motor is above the speed the
  battery can hold by itself, the motor's voltage is above the bus and current flows through the MOSFETs' diodes
  unasked. Stopped at 15,600 rpm by the stop line: 12.5 A at most (7.7 A at 15,200 rpm before the review's fixes below). The
  rough hand figure is 6.9 A; the check
  allows three times it or 10 A. Each further 1 % of speed adds about 1.8 A. **So the field-weakening register
  is also a safety setting:** with this motor, 30 A is safe; much more is not, and nothing in the FPGA stops it.

- **Changed after an independent review the same evening.** The amps scale for the field-weakening limit
  multiplied by 166 instead of 198.6, so 30 A set gave 25 A; above 197 A set it wrapped negative and would have
  strengthened the field. The voltage estimate read a fully used q voltage as 94 %, so field weakening never began
  at light load. All three are fixed (`channel_core.v`). Since then the 30 A is reached, and the check "holds the
  voltage at its target" also passes when all the current allowed is in use and the voltage stays above it.

## Added on 2026-12-10: the whole winding current, and stopping above base speed

Run 5 checks two protections added after the evening's review said they were missing, and one fault it found.

| Protection | Setting | Result | Hand figure |
|---|---|---|---|
| The winding's whole current (torque and field weakening together) | register 32; 70 A after reset | 70 A asked with up to 60 A of field weakening: never above 73.0 A, no trip. Unlimited it would have been 91 A | the FPGA's rule gives 26.7 A of torque beside 59.8 A along the magnets: 26.7 A |
| A stop asked for above the speed the battery can hold | none: `I_BRAKE`, 10 A, in `channel_core.v` | 'run' taken away at 15,300 rpm: the bridge stays on 71 ms, braking at 10.4 A with field weakening still working, lets go at 12,250 rpm, and then no current flows at all | braking time J / B × ln(...) = 70.0 ms; the motor's 26.2 V is under the 31.4 V the diodes oppose |

- **Why the first.** The two currents are at right angles, so the winding carries the square root of the sum of
  their squares. Nothing limited that: 60 A of torque with 40 A of field weakening is 72 A, and a little more of
  either reached the 80 A hardware trip.
- **Why 70 A and not 76.** Part 1 holds 76 A with the rotor clamped. The first run of this part set the limit at
  76 A, and with the motor turning fast the ripple on top reached the trip. At 70 A the worst peak in a winding was
  76 A. The ladder in part 1 lifts register 32 above the trip, so it still shows where the hardware stops.
- **Why the second.** Part 5 measured what happens when the bridge is simply switched off at that speed: 12 A flows
  back through the MOSFETs' diodes, unasked, and more with every 1 % of speed. Now a stop that the FPGA can see
  coming (the host takes 'run' away, or the heartbeat is lost) brakes first and switches off after.
- **What it cannot help:** a hardware trip, the stop line, or a gate-driver fault switches the bridge off at once, at
  any speed. Part 5's 12 A is still what happens then. And a motor driven from outside is braked while it is
  driven, for up to 2 s (since the audit; before, for as long as it was driven).
- **The fault found: the angle was read too late.** The FPGA turned the currents by the rotor angle of the moment
  its sum started, about 11 µs after the currents were read. At 15,500 rpm the rotor turns 7° in that time, and the
  FPGA's figures for the two currents were 1.5 to 2 A from the true ones at 30 A. It now keeps the angle from the
  moment of the reading. The torque current is right within 0.6 A since; the current along the magnets still reads
  about 2 A high in size at top speed, and why is not found.
- The braking current returns energy to the battery. Register 31 (the charging limit) applies to it.
- **Changed by the audit of 2026-12-10:** the braking stop now needs the rotor to be turning (an angle step of 256
  or more a PWM period), and it is bounded in time. If it is still braking after 2 s, the FPGA switches the bridge
  off and sets status bit 12. A gate-driver fault (nFAULT) now also switches the bridge off at once, latched in
  status bit 11.

## Added on 2026-12-10, after the audit: no motor, and a sensor that counts backwards

Part 7 runs two faults the audit found (`board/reviews/audit-2026-12-10.md`, findings 3 and 5). Both are also
checked clock by clock in `fpga/dual/tests/test_protection_audit.py`. That file shows them failing before the fix.

| Case | Before the fix | Now | Hand figure |
|---|---|---|---|
| Channel 1 with **no motor** (1 kohm windings), 15 A and up to 40 A of field weakening asked, then the host stops | the voltage runs out at once, so field weakening counts as "at work". The braking stop held the bridge on for ever | the bridge switches off PART7A PWM periods after the stop | the field-weakening current, 40 × 198 = 7,920, ramped to zero at 60 a period, plus 2: 134 periods (within 6) |
| Channel 2's **sensor counts backwards** (register 20 = 1). Position mode to 3,072 counts, then speed mode | the position and speed loops took the count the wrong way, pushed the wrong way and ran away | PART7B | 3,072 counts forwards = 2.356 rad (within 1 %); 261 counts an update = 200.2 rad/s (within 2 %) |

- **Why the first matters.** With nothing connected, or a motor whose currents cannot follow, the voltage the loop
  asks for is always at its most. Field weakening read that as "above base speed", and the stop waited for a
  slowing-down that could never come.
- **Why the second matters.** Register 20 is the direction identification measures (lesson 16). The current loop
  used it, but the position and speed loops did not, so any motor whose sensor was fitted the other way round ran
  away as soon as either loop was used.

## What this does not cover

- **The braking stop on any motor but this one,** on a battery that cannot take the 10 A, or with a load driving
  the motor. `I_BRAKE` is a fixed figure in the code, not a register.
- **The 2 A the FPGA still misreads along the magnets at top speed** (above).
- **The 2 s limits** (status bits 12 and 13) are not run here: 2 s of this simulation takes too long. The FPGA's
  own test runs them (`fpga/dual/tests/test_protection_audit.py`, F3c and F27a).

- **Heat.** Lesson 6 has it: 60 A for as long as wanted with the frame at 50 °C. 76 A is a short-term figure and
  how long it may last is not worked out.
- **Field weakening on motors whose two axes differ** (the model's do not), and its limit as a function of speed.
- **Any motor but this one.** Speeds and torques are the D5065's. Lesson 16 runs five others at small currents.
- **A battery that refuses charge**, a battery whose voltage sags with time, cable inductance beyond lesson 9's.
- **Iron losses, saturation, cogging** in the motor. The model has none, so real top speed is a little lower.
- **Noise.** The converter in the simulation has no noise, so averages are cleaner than they will be.
- The trial at 89.6 A is not a check in `run.py`.

## Field weakening at the voltage ceiling

The reserve on its own at 935b499 moved the maximum to 88.125 ms.
The 1 ms average reached 63.84 A, including 61.62 A on the torque axis
despite a 52.44 A request. Compare five settings on the original
accelerating two-motor stops case, shortened to 160 ms with the second
motor asked to stop at 122 ms. Each uses 785c771 as a base. Maximum
below uses a 20-point centered average of each true axis before taking
the vector length. Speed is the first motor at 120 ms, before the stop.

| Torque reserve | Target in Q15 | Error divisor | Peak A | Speed rad/s |
|---|---:|---:|---:|---:|
| 1/16 | 28672 | 32 | 60.78 | 1513 |
| 1/8 | 31130 | 32 | 62.34 | 1494 |
| 1/16 | 29491 | 64 | 61.62 | 1530 |
| 1/8 | 29491 | 32 | 61.58 | 1484 |
| 1/16 | 31130 | 64 | 62.59 | 1542 |

The initial choice was the first trial. It starts weakening at 87.5% of the estimated
voltage range. It gave the lowest observed peak at a 1.9% speed cost
relative to the fastest trial. All five peaks exceed 60 A. The original
5% tracking test still applies. This open speed fixture does not prove
operation at any given current or rpm. Test actual load inertia, voltage,
demagnetization limits and a failed stop before setting any speed limit.

### Joint selection with braking

The same five candidates in table order gave 48.60, 52.92, 58.13,
48.64 and 58.83 A braking magnitude in the half millisecond before
lead opening in brake_open_steps12. Only the third and fifth reached
the required 54–66 A range. The fifth shut off at 121.54 ms in the
heartbeat test, before the 176 ms attempted restart. Use **trial 3**
for the integrated rerun. It had lower peak accelerating current than
trial 5 and retained braking through that restart attempt (off at
182.74 ms). Its 90% target and divisor 64 apply in both directions.
The 70.11 A instantaneous phase peak in the staged reversal needs
hardware review separately from the averaged acceleration criterion.

At 93bbe87 the full limits run passed. The averaged peak was 61.6 A.
The direct source still accepted 6.984 J with zero charge permission
and reached 15.643 A reverse. The ideal blocker and two brakes reduced
return to zero in that fixture, with a bus peak of 57.28 V and 7.140 J
dumped. Physical reverse isolation remains necessary for that guarantee.
