# Lesson 14: the FPGA's own code, driving the board as drawn, turning a motor

**Rev A gate timing, December 12.** At nominal gate delay the modeled
wire-to-ground case gives every gate off 2.89 µs after 80 A; peak 149 A.
Use this for the latency budget. The original timing below is the
historical comparison. The extended motor model assumes propagation
plus three turn-on and twenty-nine turn-off clocks. Only the protected
braking case enables the ideal one-way supply and the nominal pair of
dump loads. The model omits load inductance and switching transients in
those resistors. See [the separate tests](../25_brake_clamp/run.py).
The simulation cannot qualify the voltage peak or fault energy.

**Original experiment.** the two-channel FPGA design in `fpga/dual/rtl`, with
no line changed for the test, takes commands over CAN FD and controls two
simulated motors through a simulation of the board in
`board/dual/circuit.py`: current, speed and position. The board's own
trip stops a wire-to-ground fault in 2.1 µs. Getting there found five
faults, two in the board and three in the code. All five are fixed and
each now has a check that fails if it comes back.

**This is a simulation. No board exists.** What it cannot show is listed
at the end, and that list is long.

Run it with `python3 run.py`. It takes about two and a half minutes and
needs Verilator, ngspice and a C++ compiler.

## What is connected to what

Three things run together, one 36 MHz clock tick (27.8 ns) at a time.
This is called **co-simulation**.

1. **The FPGA design.** Verilator turns the Verilog into C++. Nothing is
   rewritten by hand: the code that runs here is the code that would be
   built for the FPGA.
2. **The board.** `netlist.py` reads `board/dual/circuit.py`, the same
   description the schematic is drawn from, and writes one line for each
   part. A part with no model stops the build, so nothing is left out by
   accident. Resistors, capacitors, inductors, MOSFETs and their diodes
   go into a circuit solver (`sim.cpp`). Each chip is a small model
   built from its datasheet figures, which `netlist.py` cites.
3. **Two motors.** Each winding's resistance and inductance are in the
   circuit. The rotor, the voltage the motor makes when it turns
   (**back-EMF**), the load, and an 8192-count position sensor are in
   `sim.cpp`.

Commands arrive as they will on the robot: CAN FD frames, built by
`fpga/can/canfd_ref.py`, played bit by bit into the FPGA's receive pin.
The FPGA must acknowledge each one on the bus.

## How the solver is checked

The solver is this project's own, so it is checked before it is used.

- Three circuits with answers that can be written down: a resistor and
  inductor, the board's fast filter, and a switch opening on an inductor.
- **Against ngspice, on the board's own circuit.** `spice_check.cpp`
  builds the same generated circuit twice, once for each solver, and
  drives channel 1's gates with a fixed pattern for 1 ms. Phase currents
  and bus voltage agree within 0.03 %.

The chips' models are this folder's own. ngspice cannot referee them.

## What the runs show

| | Result | Hand figure |
|---|---|---|
| CAN FD | 297 frames sent, all acknowledged | |
| Current step, rotor held | 30.00 A for 30 A asked; 63 % in 0.51 ms | loop's 0.16 ms plus up to 9 PWM periods |
| Wire-to-wire short | no trip: the loop holds 30 A | see below |
| Wire to battery negative | every gate off 2.08 µs after 80 A; peak 130 A | 2.20 µs; under 156 A |
| Restart after the fault | back at 30 A | |
| Filter change while running | nothing trips | |
| 10 A of torque, free rotor | 56.8 rad/s after 19.5 ms | 57.1 rad/s |
| Move to 3072 counts | within 99 counts of a simple model all the way; stays within 1 count | allowed 238 |
| 0.15 N·m load on the held position | pushed back 31.5 counts | 31.0 |
| Speed, 200 rad/s | 199.95 rad/s, no overshoot, 5.55 A | 200.18 rad/s, 5.48 A |
| Commands to one channel stop | ramps down 10.1 ms later, the other carries on | 10.0 ms |
| Stop line pulled | driver off with no help from the FPGA | |
| FPGA's clock stops, no voltage on the motor | watchdog turns both bridges off in 0.94 ms | under 1.0 ms |
| FPGA's clock stops, bus across the motor | overcurrent trip acts in 35 µs; peak 84 A | 30.6 µs; under 91 A |
| Both MOSFETs of a half-bridge on | never, in any run | |

A **PWM period** is one cycle of the switching, 50 µs here.

## What it found

Each of these was a failed run first.

1. **Changing the current filter tripped the bridge (board).** The slow
   setting switches a 15 nF capacitor onto a 1 nF one. The 15 nF sat at
   0 V, so closing the switch pulled the signal from 1.65 V to 0.1 V,
   below the trip's lower threshold. Fix: 100 kΩ across each switch
   keeps the capacitor charged. Twelve resistors.
2. **The gate driver takes up to 1 ms to wake (code).** The loop started
   at once, got no answer, and its first real pulses were full voltage.
   Fix: wait 1.2 ms after enabling.
3. **A move stopped itself when it began to brake (code).** Phase C is
   read 5.3 µs after A and B. When the loop asks for a large change, C
   is read while the bridge is switching and the three do not add up to
   zero. The sensor check called that a fault after three periods. Fix:
   sixteen periods. The loop itself only uses A and B.
4. **The readings were early (code).** What the converter sees is 1.6 µs
   behind the bridge. With a 16 µH motor the reading was 0.4 A high at
   2000 rpm. Fix: read 1.6 µs later. What is left is 0.01 A.
5. **The speed loop overshot by 10 % (code).** Its running sum filled up
   during a long acceleration. Fix: stop adding while the output is at
   its limit.

Lessons 15 and 16 use this simulation and found sixteen more, all in
the code; their READMEs list them. Three change what is said above:
finding 3's check now also moves phase C's reading back by 5.3 µs;
the loop's voltage scale is bus / √3, so the gains here are 2335 and
2277; and the current target now rises at 8 A a period, so the 30 A
step reaches 63 % in 0.51 ms.

Two things it showed that are not faults:

- **A short between two motor wires does not trip anything.** The loop
  reads the current in the shorted wires and holds it at the target.
  Whether that is wanted is a question for the owner.
- **The watchdog is not what protects the bridge.** If the clock stops
  while the bus is across the motor, the current climbs at 2 A/µs and
  passes 80 A in 30 µs. The watchdog needs a millisecond. The overcurrent
  trip is what stops it, and the run shows it does.

## What this does not cover

- **Anything a real board adds.** Noise, offsets, tolerances, heat,
  layout, the real edges of the gate driver and MOSFETs. Switches here
  are a resistance that is on or off.
- **The parts of the board not drawn yet:** the module's socket, the
  supplies, the battery entry, CAN's transceiver and isolator, the sensor
  port. The 3.3 V rail is ideal. CAN is fed in at the FPGA's pin.
- **The FPGA's real timing.** The design is run as logic, not placed and
  routed. Whether it fits the Tang Primer 25K and meets 36 MHz has not
  been checked: yosys and nextpnr are not on this machine.
- **The clock.** The module's oscillator and the step to 36 MHz are not
  written.
- **Finding the rotor.** The sensor is assumed lined up with the magnets
  at power-up.
- **The motor's rotor.** Inertia and friction are assumed. The maker
  gives neither.
- **A short at the board's own pads.** The fault here has 2 µH of cable
  in it. With none, the current passes any limit before a 2 µs trip acts.
- **Over-voltage, the temperature inputs, the second converter's
  readings** are modelled but no run exercises them.
- **The outer loop's gains** are worked out for this rotor and nothing
  else.

## Files

| File | What it is |
|---|---|
| `run.py` | the four runs, the hand figures, pass or fail |
| `rig.py` | builds everything; writes the CAN frames and events |
| `netlist.py` | the board's description to models; cites each figure |
| `sim.cpp` | solver, chip models, motors, the loop that runs them together |
| `solver_test.cpp`, `spice_check.cpp` | the solver alone |

## Verilator

Arch's own package. Where it cannot be installed system-wide, `rig.py`
also looks in `~/.local/opt/arch-verilator`, where the same package can
be unpacked.

## Interactive host on the motor rig

`python3 host_demo.py` uses the regular dual_top build with the motors and
switching circuit. The simulator waits for a block of host RX levels, advances
one clock per level and returns the TX levels. The host adapter reuses the
bit stuffing, CRC, ACK and frame checks in host/tests/verilog_bus.py.
No register access, motor state or simulated time passes through that pin
interface. Virtual time advances with traffic and explicit quiet periods.
This excludes scheduling jitter, transport delays and real adapter behavior.

The Python Channel API loads and checks both motor profiles, sets pack and
winding limits, completes manual startup and selects different link responses.
Host commands cease together. The joint gets a load after silence, the wheel
must slow down, and a restart without clearing the fault must be rejected.
The test compares host data against independent mechanical outputs after
closing the connection. An ideal pack reverse blocker and lumped dump
branches are included. Neither substitutes for hardware qualification.

### Thermal shutdown and retest over CAN

The second scenario holds both model rotors fixed. It substitutes
resistances in the actual circuit equations for TH1 and the second motor
input. Both start at 10 kΩ and go to 1.8 kΩ, 1.4 kΩ, then back to
10 kΩ. With the nominal 10 kΩ pull-up, independent divider predictions
are 2048, 625, 503 and 2048 counts. Allow fewer than five counts of
difference after settling. Check the other channel inputs at each point.

In the pilot the host saw 624, then 503, with the two unchanged inputs
at 2047. After the second change the modeled gates were off in 192.4 µs
on M1 and 279.9 µs on M2. These are particular scan phases. They
exclude physical heating and sensor lag. Both gates must be off within
2 ms in this scenario. No command may be restored on cooling.

A RUN request still present at shutdown also drops the startup proof
with code 11. An initial test expecting a single manual clear failed.
Keep the interlock intact. Require the first clear to request a new
diagnostic and report inhibition. The simulated operator checks the new
proof and issues a separate clear while idle. The winding cap returns
to 30 A and both drives must stay off. Never automate that second clear
on actual hardware.
