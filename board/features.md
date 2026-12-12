# The new board: feature list

## Current requirements for the two-channel board (2026-12-12)

The priority is useful performance in a robot. Compare installed price,
weight, robustness, procurement and assembly across the whole robot,
including cooling, braking and battery services shared by several boards.
Keep standalone use economical where practical. Sharing is an option to
evaluate. No specific duty cycle or number of controllers is guaranteed.
See [decision 44](decisions.md#owner-44) for where the targets end and
the current model assumptions begin.

Maximise useful motor speed and capability. Keep the controller robust,
inexpensive to manufacture and easy to source. Board size is flexible.
These owner decisions override conflicting earlier rows, including cut 5.
See [decision 43](decisions.md#owner-43) for the trade-offs and
[current checks](STATUS.md#checks-2026-12-12) for the evidence.

| Feature | Owner's choice | Status and remaining work |
|---|---|---|
| Speed and electrical braking (U) | Enforce a motor-specific speed limit **and** add a switched brake resistor to absorb excess energy. Aim for the highest verified speed. | [Two independent brake outputs](dual/BRAKING.md) and a profile-based speed ceiling are implemented. Qualify both banks, load inertia and maximum speed. |
| Emergency stop (T) | Test the stop at each startup. Releasing it must leave the motors off. Require an explicit reset and a fresh run command. | The guard requires an observed stop test and separate manual clear. Verify the physical stop, startup proof and stale command rejection on the assembled board. |
| Lost communication | Choose the response in software by fault and motor role wherever control is still possible. | Selectable ramp, brake or settled hold. Full braking torque is unproven after charge permission expires. Measure stopping distance. |
| Load-bearing joints (Y) | Hold position even without power. | The [powered joint test](../sim/14_closed_loop/run.py) holds against a modeled 0.15 N·m load. Require independent support on loss of power, torque or feedback. |
| Winding current (O) | 30 A continuous target per motor, 60 A peak for a few seconds. Allow automatic reduction after heavy use. | The request can reach 60 A. The [thermal guard](dual/COOLING.md) caps at 30 A on startup and permits at most 0.24 s of boost from first heavy demand. The multi-second goal is unmet. No rating released. |
| Sustained output | Stagger switching first, then consider more capacitors. | Both channels target 30 A. Verify interleaving and installed cooling including a stalled rotor. Simulated high-stress two-second boost exceeds the thermal limit. |
| Battery protection | Include a fuse at the battery in the system. Simulate and verify the complete path. | Use the [external fuse, independent disconnect and precharge](dual/BATTERY.md). Confirm the pack, BMS, wiring, reverse block, fault current and interrupt rating. |
| Position sensing (P) | Differential encoder per motor. Emulate the signal path. | [Differential harness](dual/HARNESS.md) and [emulation](../sim/28_encoder_path/run.py) included. Frozen legal levels and plausible errors still need independent detection. |
| FPGA (R) | Optimise the current module first. Move to a larger one if needed. | Keep the Tang Primer 25K on this layout. Share CAN logic and arithmetic. Require final routing, timing and hardware validation after every change. |
| Cooling and production (AE) | Prefer components on one face where economical. Compare frame cooling with a dedicated heatsink. | Front assembly and an insulated underside cooling interface on a 300 × 146 mm board. Confirm [fabrication capability](dual/MANUFACTURING.md) and [part availability](dual/AVAILABILITY.md). |

The sections below record how the requirements and drawings evolved.

## What it is for

A robot whose legs balance on wheels. Two legs or three: the shape is
not settled, and is not meant to be humanoid. What matters more than the
shape, in the owner's words: maximum capability, minimum price, and
parts that are easy to get, off the shelf wherever possible.

The owner calls the limbs **appendages**, because they are meant to do
whatever is needed, not only walk. The picture is closer to an octopus
than to a person, but with appendages that are stiff and move quickly.
"Leg" below means an appendage used as a leg.

What that asks of the motor controller:

- **Several motors, not one.** A leg that balances on a wheel usually
  has three: two to move the leg and one to turn the wheel. Two legs is
  six motors, three legs is nine. That count is a rule of thumb, not a
  design.
- **Two kinds of motor, one kind of channel.** A wheel turns
  continuously. A leg joint pushes hard and slowly, usually through a
  gear or belt. Both are three-phase motors with a position sensor, so
  one channel design should drive either.
- **A "channel"** here means everything one motor needs: six MOSFETs, a
  gate driver, current and voltage sensing, and a sensor connector.
- **The robot has to know which way is up.** Balancing needs a motion
  sensor. One per robot, on its body, not one per motor.
- **The controllers have to talk to each other** and to whatever runs
  the balancing.

## Changed on 2026-11-29: every remaining feature

The owner asked on 2026-11-29 for every feature still open to be added, the board allowed to grow, and more FPGA logic
("we'll decide what to remove later"). Every row that had no decision is marked decided by that request; the choices
inside each are Claude's, in decisions.md, 33, for the owner to confirm. **Reached for each: schematic and board (placed;
routing and checks as STATUS.md says), sums from datasheet figures in channel/blocks.py and failsafe.py, no simulation,
not built.** Not done: spin to start (MkVI 5); the board measuring the motor (row A) needs only code, which is not written.
Row J (which wheel motor) is not a board feature and stays open.

## Changed on 2026-12-09: the board is cut down

**What to take away:** the owner decided on 2026-12-09 to make the board simpler. Three things must stay: current
sensing good enough to tell the force a motor exerts, an FPGA running the control, and high current. **Nothing below
has been drawn yet: the schematic and board in `channel/` still carry everything.**

The owner's words: "I feel like somewhere along the way, we made things too complex", then, of the list below,
"Yeah, I like your cut list. Let's go with that. We just need to be sure that the amount of control wires coming
off of the board is relatively small so that the FPGA can handle it."

Why: the board has 520 parts and 318 nets and has never been fully routed. Every net the router leaves off is in the
logic round the FPGA's 256-ball package. The power stage and the current sensing were never the difficulty.

| Cut | What goes | What it costs | Rows it changes |
|---|---|---|---|
| 1. The FPGA on a plug-in module | The ECP5 and its 98 other parts (`fpga`), the USB block (34 parts), the supply rails only they need. The rule area with finer clearances goes with the ball grid | A socket fixes the board to one module's shape. The module's connector is fine-pitch (0.4 mm) but has two rows, not a grid | AF and AG reversed; R comes back |
| 2. Force from the current measurement | The force sensor input and its converter, the motion sensor, the identity chip (`sensors`, 25 parts) | No direct force reading; the motion sensor has to live elsewhere on the robot (it was always one per robot) | W, Z, MkVI 9 |
| 3. One position sensor port | The second encoder port, the differential line chips, the limit switch port (most of `encoder`, 57 parts) | No encoder on the joint itself; no hard stop input | P, V |
| 4. Fuse and a plain switch on the battery lead | The electronic power switch, its two MOSFETs, the power button (most of `entry`, 38 parts) | The robot cannot switch itself off; no protection against a battery connected backwards unless a part is kept for it | MkVI 5, C in part |
| 5. Brake resistor and holding brake off the board | `chopper`, 25 parts | Hard braking pushes energy back into the supply: a battery takes it, a bench supply does not. The over-voltage trip stays | U, Y |

**Kept, by the owner on 2026-12-09** ("Sort of want to leave these, they sound really cool"): the switchable current
and phase filters (MkVI 2, 3) and voltage sensing on all three phases (MkVI 1).

**Not decided, and not cut:** the hardware overcurrent trip (row 7; whether the gate driver can do the job by itself
has not been read from its datasheet), isolation (row B), the Hall port, the sensor supply select (MkVI 4), CAN.

**Read for the overcurrent trip, 2026-12-09 (DRV8353, SLVSDY6A, page 50; limits page 16).** The gate driver watches
the voltage across each switch while it is on. If it stays above a set level (0.06 V to 2 V, register VDS_LVL) for
longer than a set time (1, 2, 4 or 8 microseconds, OCP_DEG), it acts by itself: one of its modes is "latched
shutdown". So an overcurrent trip that needs no FPGA is already in the driver. What it is not: precise. It measures
through the switch's own resistance, which is not a calibrated part; how far that resistance moves with heat has to
be read from the switch's datasheet before a level is chosen. The separate trip circuit (28 parts, groups trip and
tripgate) measures through the current sensors instead. **Decided by the owner, 2026-12-09: "Keep separate trip."**
The driver's own trip is to be switched on as well, as a second net behind it; its level is not chosen yet.

### The wires between this board and the FPGA

Counted from `channel/circuit.py` on 2026-12-09. Today the FPGA has 89 signals. After the cuts:

| For | Signals | Which |
|---|---|---|
| The six switch commands | 6 | INH_A to C, INL_A to C |
| One serial bus to the gate driver and the two converters | 7 | SCLK, MOSI, MISO, MISO2, CS_DRV, CS_ADC, nFAULT |
| The switchable filters | 2 | CURR_FILTER, PHASE_FILTER |
| Trips | 3 | TRIP, TRIP_RESET, OV_HW |
| One encoder | 4 | ENC1_A, B, Z, CLK |
| Enable and watchdog | 2 | FPGA_EN, WDT_KICK |
| CAN and the two status lines beside it | 4 | CAN_TX, CAN_RX_R, RUN_R, LOGIC_LOST_R |
| **Needed** | **28** | |
| Hall port, if kept | 3 | HALL_A_N to C_N |
| Sensor supply select, if kept | 3 | SENS_5V_SEL, SENS_ON, SENS_FAULT_N |
| **With both** | **34** | |

Gone: the 16 spare pins of the expansion header, 10 for the force sensor, motion sensor and identity chip, 6 for the
second encoder and limit switches, 5 for USB, 4 for the power switch, 2 for the brake resistor, and the FPGA's own
flash, clock and configuration pins (on the module now).

Against the module: Sipeed's page for the Tang Primer 25K gives 75 general pins on two 60-pin connectors
(https://wiki.sipeed.com/hardware/en/tang/tang-primer-25k/primer-25k.html, read 2026-12-09 through a web search; the
connector on the base board's side is named there as DF40C-60DS-0.4V(51)). So one channel needs under half of them,
and two channels (56 to 68) fit one module. Four channels (112 to 136) do not, unless the channels share the serial
bus and the trips.

### How far the cut-down board is drawn

It is a new description, `board/dual/circuit.py`, built one block at a time; `board/channel/` is left as the full
single-channel board. `board/dual/check.py` (in `make check`) runs ERC, the round trip against KiCad's netlist, and
checks that the two channels are the same circuit and share no net of their own.

| Block | Drawn | Notes |
|---|---|---|
| 1. Each channel's half-bridges, gate driver, amplifiers, filters, converters, trip gates | **yes, 2026-12-09: schematic and simulation** (`sim/14_closed_loop`). 285 parts and 175 nets with blocks 5 and 6 | The filter settings now come from the converter's own pins. **Changed 2026-12-10:** the 17 pull-downs on lines the module drives are 1.5 kΩ (were 4.7 and 10 kΩ, the old FPGA's values). This FPGA pulls its pins up while it loads, by up to 400 µA (Gowin DS1103, table 3-16); against that the old values did not give a low (`dual/check.py` part 10). Cost: 2.2 mA from the module for each line it holds high |
| 2. The module's socket, its supply, its programming header | **yes, 2026-12-10: schematic only**. 12 parts: the two sockets, five capacitors, the header, four start-up resistors | **The pinout was compared with Sipeed's own schematic on 2026-12-10: all 120 pins agree** (`datasheet-log.md`, "The two-channel board: the last five"). The socket has a footprint of the board's own, from Hirose's drawing (`dual/footprints.py`, `dual/check.py` part 8); pin 1 and the two sockets' positions are from Sipeed's own footprint file and are written in `dual/circuit.py` as the constraint for the layout: same angle, centres 13.97 mm apart, J2 on the side of J1's odd row, module outline 22.86 × 17.78 mm, four 1.7 mm holes on 19.05 × 13.97 mm. Start-up resistors drawn: READY and DONE pulled up, TCK down, TMS up, 4.7 kΩ each (Gowin UG987). **Two signals moved** off pins with a loading job (M1_ENC_A to J2 7, M1_ENC_Z to J2 9). The clock is on the module: 50 MHz on ball E2; the FPGA design expects 36 MHz and has a PLL for it (`fpga/dual/rtl/tang25k_top.v`), checked by the open tools only and never run on a module. **Not known:** the module's running current (no maker gives it). **Not prevented:** plugging the module in half a turn round. **Simulated 2026-12-10** (`sim/20_module_socket`, 18 lines pass): every signal's level at the chip it goes to, the lines while the FPGA loads, the converters' link timing. It found no fault in the circuit and one wrong comment (Gowin does say the pull-up is "Medium", 150 µA; the sum keeps 400 µA) |
| 3. Supplies (12 V, 5 V, 3.3 V) | **yes, 2026-12-09: schematic; simulation 2026-12-10** (`sim/17_supplies`). 30 parts and 12 nets: 374 parts and 228 nets with it | A copy of the channel board's three regulators, each IC pin read again (`datasheet-log.md`, "The two-channel board: the supplies"); its 1.1 V, 2.5 V and USB switch-over are not copied. Loads, added up by hand in `dual/circuit.py` and again by `dual/check.py` part 5, with both encoder cables shorted: 3.3 V 180 mA of 2 A, 5 V 1.56 A of 3 A, 12 V 0.765 A of 1 A (2026-12-10; they were 143 mA, 1.53 A and 0.75 A before the pull-downs were lowered). **The module's current is still an allowance** (200 mA at 5 V, 50 mA at 3.3 V), because neither Sipeed nor Gowin publishes a running current: Gowin gives only the standing current, about 45 mW. The check now also shows the room: the module could draw 680 mA at 5 V, 3.4 times the allowance, before the 12 V regulator is at its rating. 85 % efficiency is an allowance. **Simulated 2026-12-10** (`sim/17_supplies`, 32 lines pass): voltages, coil currents, ripple, start-up order, a load step, the battery's range, heat by hand. **It found one fault, fixed the same day:** the 12 V coil saturated at 1.75 A, the same figure the regulator's own limit can reach. It is now a Bourns SRR1208-680YL, 2.6 A (typical). **Cost:** 12.7 mm square and 8.5 mm tall against 8 mm and 4 mm, about 97 mm² more, and a footprint of the board's own (`decisions.md`, 40 a) |
| 4. Battery entry: fuse, switch | **yes, 2026-12-10: schematic only**. 4 parts: two solder pads for the leads, the fuse, a surge diode | Claude's choices, to be confirmed (`decisions.md`, 39). Fuse: Bel Fuse 0ACH-K100, 100 A, 72 V DC, soldered; the old board's 50 A is under what one channel takes (47 A). **The switch is not on the board**: none that solders to a board breaks 100 A; it and the everyday plug are on the lead and are not chosen. **No connector on the board**: the XT90 looked at is rated 45 A by its maker. **Open:** warm, the fuse is sure of 83 A, under the about 95 A two channels take at their corner (2 × 47 A by hand, not simulated); a battery short (1008 A at 0.05 Ω) is at the 1000 A it can break; a reversed battery destroys the board; plugging in sparks. Cost on the board: Bel asks for 6 oz copper 33 mm wide at this current. **Not simulated** |
| 5. Trip comparators (overcurrent, over-voltage) for each channel | **yes, 2026-12-09: schematic and simulation** | Kept by the owner, 2026-12-09. The overcurrent trip is exercised in simulation; the over-voltage trip is drawn and modelled but no run reaches it |
| 6. Enable chain and watchdog | **yes, 2026-12-09: schematic and simulation** | One enable per channel, one watchdog and one stop line for the board (`decisions.md`, 36) |
| After the audit of 2026-12-10 (blocks 1, 3, 5, 6, 7, 8) | **schematic only; 429 parts.** Not in the layout; `sim/14_closed_loop` builds but was not re-run; `sim/13_overvoltage_ladder/dual.py` not re-run | `decisions.md`, 41. Added: `SYS_OK` to the FPGA (J1 18); a fixed filter for each trip comparator; the over-voltage comparator's own 0.1 % divider (trip 58.2 to 63.1 V, at rest); the 3.3 V regulator's power-good on `RUN`. Changed: phase filter rewired, encoder jumpers open as delivered, capacitor kinds named. **Cost:** 22 parts (R146 to R159, C162 to C169), one module pin, 0.7 mA more from the bus per channel. **Open:** no part limits the bus with a bridge off and the battery's path open; the bulk capacitors allow about 35 A held; the over-voltage trip is still not reached by a run of this work |
| 7. CAN | **yes, 2026-12-10: schematic and block simulation** (`sim/18_can`). 22 parts | A copy of the channel board's circuit, each IC pin read again (`datasheet-log.md`, "The two-channel board: CAN"). Claude's choice, to be confirmed: keep the isolator (`decisions.md`, 36). **Drawn 2026-12-10:** the stop line's 5.1 V Zener (onsemi BZX84C5V1LT1G) and the 5 V surge diode (Vishay SMBJ5.0A), from makers whose datasheets could be read. **Not proven:** that the Zener leaves a 5 V stop signal high enough at the isolator (no figure below 1 mA); the surge diode does not make a steady over-voltage on the 5 V pin survivable. **Not simulated:** the frames still go straight to the FPGA's pin and the rig drives the stop line. **Fixed 2026-12-09:** with the cable unplugged the stop line read "run" (the isolator's outputs go high when their input side has no power). The isolator's spare channel now says "far side lost" and two gates hold RUN low then (`dual/check.py` part 7). **Simulated 2026-12-10** (`sim/18_can`, 21 lines pass): bus levels, timing at 1 and 2 Mbit/s, the stop line. **It found three faults, fixed the same day** (`decisions.md`, 40 b and c), so parts of this row are out of date: the Zener is gone. The stop line now crosses the isolator upside down (a Schmitt inverter on the far side, a NOR gate on the battery side: the same two packages), so that the isolator's "undetermined" band between 1.7 and 2.25 V cannot read "run"; and the stop wire has a diode to the far side's 5 V (onsemi BAS16L), 10 kΩ in series and a 2.7 kΩ bleed resistor in place of the Zener. **Cost:** one resistor more; 1.9 mA from the cable's 5 V. **Not covered:** 24 V on the stop wire with the cable's 5 V absent reads "run"; the stop wire must be driven to 5 V, not 3.3 V. In lesson 14 the frames still go straight to the FPGA's pin |
| 8. Position sensor port | **yes, 2026-12-09: schematic; block simulation 2026-12-10** (`sim/19_encoder_ports`). 27 parts for each channel since 2026-12-10 (22 and 14 nets as first drawn), and the board's 5 V net: 344 parts and 216 nets with it | A copy of one of the channel board's encoder ports for each motor, each IC pin read again (`datasheet-log.md`, "The two-channel board: the encoder ports"). Claude's choices, to be confirmed: one encoder port per channel, no Hall port, fixed 5 V (`decisions.md`, 36); **and, new on 2026-12-09, the motor's thermistor on pins 9 and 10 of the encoder connector**, since there is no Hall port to carry it. The 5 V is always on and its fault output goes nowhere: the FPGA design has no pins for them. **Simulated 2026-12-10** (`sim/19_encoder_ports`, 22 lines pass (counted 14:43, 2026-12-10)): levels, how fast an encoder may be, ground shift, the 5 V limit and a short on it. **It found two faults, fixed the same day** (`decisions.md`, 40 d to f): with nothing plugged in the receiver's inputs were undefined, so each pair's 120 Ω now has 4.7 nF in series; and a dead short at the connector could dip the 5 V rail under the module's 3.6 V, so 0.27 Ω now sits between each supply switch and its connector. Added too: one TPD4E1U06 a port on the thermistor and 5 V pins; none on the six signal wires, a choice to confirm. **Cost, both ports together:** six capacitors, two 1206 resistors, two SOT-23-6 parts; the encoder's supply is 18 mV lower at 50 mA, 223 mV at the limit. **To know:** an open-collector encoder on 2 m of cable is good to 314 kHz, too slow for the fastest motor with 2048 lines. In lesson 14 the encoder still goes straight to the FPGA's pins |

**A layout of the two-channel board has been started** (`dual/kicad/dual.kicad_pcb`, written by `dual/layout.py`; see `dual/LAYOUT.md`). It is placed and partly routed, does not have the 22 parts the audit added, and fails its checks: `dual/check.py` part 12 runs `dual/layoutcheck.py` and `dual/layoutplanted.py` on it. A run of `dual/layoutcheck.py` at 14:48 on 2026-12-10 (the layout is still being edited, so these move): exit 1, 50 PASS, 5 FAIL, 2 OPEN. The fails: each motor's eight gate-driver capacitors are too far from their pins; 130 rule-check errors (126 clearance, 4 board edge); 105 schematic-parity differences; 499 unrouted connections on 93 nets.

What block 7 (CAN) costs the board: 15 parts (the isolator in a wide 16-pin package, the CAN driver, a protection
diode pair, two 5-pin cable connectors, a 2-pin jumper header, four resistors, five capacitors), and a strip of board
with its own ground, kept apart from everything else by the isolator's gap. It needs two module pins, CAN_TX and
CAN_RX_R. Those are two new nets that wait for the module's socket, and RUN no longer waits: 37 nets wait, were 36.
That count going up is expected: the wires to the module exist only once a block that uses them is drawn.

What the stop-line fix of 2026-12-09 costs the board: 4 parts (an inverter, an AND gate, two capacitors) and 3 nets,
and the isolator's last spare channel towards the battery side. 386 parts and 235 nets with it. It also changes what
the board does: pulling the CAN cable out, or losing its 5 V, now turns both motors' drivers off at once, and the
motors coast. There is no ramp down first. That goes against part of `decisions.md` 36 b, which had cut the old
board's hardware for a lost cable. See decision 43 for the new fault policy.

What block 8 (the encoder ports) costs the board: 44 parts, 22 for each motor (a 10-pin cable connector, a 16-pin
receiver, a current-limited supply switch, three solder jumpers, thirteen resistors, three capacitors). It needs
three module pins for each motor (A, B, Z), six in all, and a 5 V supply that block 3 must now provide: up to 610 mA
for each port if an encoder shorts, and whatever the chosen encoders draw, which is not known. A motor whose
thermistor is not in its encoder's cable needs the two joined into one plug. 42 nets wait, were 37: the six encoder
wires to the module and the 5 V are new, and the two thermistor inputs no longer wait.

What block 3 (the supplies) costs the board: 30 parts (three regulator chips, three coils, the largest parts of the block,
eight resistors, sixteen capacitors, six of them in the large 1210 size), and up to 10.6 W taken from the battery
when both encoder cables are shorted (about 3 W with two encoders at a guessed 50 mA each). The 12 V rail is the
tight one: its coil current peaks at 1.00 A against a limit that may be as low as 1.25 A, so there is 0.25 A to
spare and no more. The 3.3 V regulator is fourteen times larger than its load; it is kept because it is the part
already drawn and read. 41 nets wait, were 42: the 5 V no longer waits.

What block 2 (the module's socket) costs the board: 8 parts (two 60-pin sockets with pins 0.4 mm apart, the finest
soldering on the board; a six-pin header; five capacitors), and the room under and around a 22.9 by 17.8 mm module.
It uses 41 of the module's 75 pins for signals and 4 for programming; 4 more have start-up jobs and are left alone,
so 26 are spare. No net waits any more, were 41. That is not "finished": `dual/circuit.py` lists what is still not
drawn (the battery entry, the start-up resistors, the socket's footprint, CAN's two diodes, the FPGA's clock), and
`dual/schematic.py` prints the list on every run.

One check was changed for this block, and it is a loosening: `dual/check.py` part 4 ("no net of one channel reaches
the other") now leaves the module's socket out, because the socket is the one part both channels must reach. Part 6
is new and checks instead that each channel keeps to its own connector of the socket.

What the simulation of 2026-12-09 cost the board: twelve 100 kΩ resistors, one across each filter switch, so that
changing a filter setting does not trip the bridge (`sim/14_closed_loop/README.md`, finding 1). 285 parts, were 273.
What the resistor costs in accuracy: on the fast filter setting it hangs the 15 nF on the 1 kΩ / 1 nF filter all the
time, so the converter's current reading of a turning motor is low, by an amount that grows with speed: 0.01 % at
10 Hz electrical, 0.5 % at 105 Hz (about 900 rpm for lesson 15's motor), 0.99 % from about 1.8 kHz on. It is exact at
standstill. (A phasor sum of the network, by hand; checked by no script.) The trip comparators are not affected:
since `decisions.md` 41 they read their own fixed 1 kΩ / 1 nF filter (`M<n>_TRIP_x`), which has no 100 kΩ. The FPGA
or the host could scale the fast-setting reading by up to 1.01; neither does today.

What the stress tests and the five-motor identification of 2026-12-09 cost the board: nothing. Sixteen faults,
all in the FPGA's code (`sim/15_limits/README.md`, `sim/16_identify/README.md`, `decisions.md` 37). One board change
is proposed there and not drawn: a higher-gain current amplifier as a fitting option for small motors.

| Shown in simulation only, 2026-12-09 | Figure | Where |
|---|---|---|
| Largest phase current held | **The motor wire allows 54 A held**, and the board's own bulk capacitors about 35 A in both motors (the row below): those, not 76 A, are the limits (corrected 2026-12-10, `decisions.md` 42 g). The phase pads take a 6 mm² wire, rated 54 A by its maker (Stäubli FLEXI-2V 6,0, catalogue p11; the rating's conditions were not read); until 42 they took 2.5 mm², rated 32 A (p9). The bridge itself: 76 A (trip at 80 A), **with typical parts and a cool motor**. With the parts' tolerances counted, the trip can fall to 78.16 A and a hot winding reaches it, so the figure to rely on is 70 A, the FPGA's limit after reset. Held still, 76 A keeps the MOSFETs under 125 °C only on a frame under 60 °C with lesson 15's 39 mΩ motor, and only if a winding with its wire is under about 131 mΩ (115 mΩ at 36 V) on a 50 °C frame; otherwise lower register 32. The FPGA reads no temperature yet | `sim/15_limits`; `sim/05_motor_plant/DUAL.md` (tolerances); `sim/06_heat_path/DUAL.md` (heat) |
| Shaft power per channel, D5065, 50.4 V | 2.0 kW at 11,000 rpm | `sim/15_limits` |
| Battery for both channels at 60 A | 12 cells, 100 A, 0.05 ohm or less with the lead | `sim/15_limits` |
| **Required with that battery, off the board** (the audit of 2026-12-10; `decisions.md` 41 b, e; for the owner to confirm) | a fuse at the battery's terminals that breaks the pack's own short current at 60 V DC (1206 A or more: the on-board fuse breaks 1000 A and is a backup); and a pre-charge step (an anti-spark plug or 1 ohm or more) before the main contact closes | `dual/check.py` part 13, [2] and [15] |
| **Limits the FPGA must keep, because no part on the board does** (same audit; `decisions.md` 41 a, d) | back-EMF under 58 V line to line (15,660 rpm for the D5065), since there is no brake resistor; about 35 A held in both motors, for the bulk capacitors; stop on `sys_ok` low | `dual/check.py` part 13, the OPEN lines |
| Regenerative braking at 60 A | 26 A returned to the battery (the average 4 to 10 ms after braking starts, with the other channel still driving; 32 A at the peak), bus +1.8 V. Not the most it can return: by hand, one channel braking at 60 A from top speed returns about 43 A at first, both at 76 A about 100 A | `sim/15_limits`; the hand figures are in `board/reviews/lessons-dual-2026-12-10.md`, docs-or-check-3 |
| Motor identification (R, L, pole pairs, direction, offset, back-EMF constant, own gains) | five made-up motors, 25 to 350 mΩ | `sim/16_identify` |
| Battery current limit, drawing and charging (registers 30, 31), added 2026-12-09 evening | 15.0 A drawn with 15 A set; 8.0 A returned with 8 A set | `sim/15_limits` part 5 |
| Field weakening (register 6, bits 15:8), added 2026-12-09 evening | 18 % more top speed with 30 A allowed; 12.5 A flows back if the bridge is stopped at that speed | `sim/15_limits` part 5 |

The FPGA design for this board is `fpga/dual/rtl`. It has been run as logic against the board and two motors.
**Since 2026-12-10 it is placed, routed and timed by `fpga/dual/build.py`** (in `make check`; its report of 13:48):
18,028 of 23,040 LUT4 (78 %), and the 36 MHz clock could run at 65.7 MHz (+82 %). It fits only because the five
multipliers moved into the part's own multiplier blocks (`rtl/mul_dsp.v`). `fit.py` now counts 17,436 places; the most
nextpnr was seen to place is between 17,436 and 18,759 (76 to 81 % of the part), so the room left is at most some 1,300
places. The figure given here before, "2 % to spare, 22,503 of 23,040" (`decisions.md` 38), was a yosys count that
nextpnr could not place. **Not checked:** nothing has been loaded into a module, and whether the PLL locks is not known
(`fpga/dual/README.md`).

No sums, no simulation and no board for any of it yet.

### The module, read from Sipeed's specification (2026-12-09)

"Tang Primer 25K Specification v1.0" (edited 2023-09-15, for board version 52300), read from a distributor's copy:
https://akizukidenshi.com/goodsaffix/Tang_Primer_25K_Specification_V1.0_en.pdf, kept in `docs/datasheets/`. Sipeed's
own download page was not used. The counts are from its pin table (section 3), counted by script.

| | What the specification says | What it means for our board |
|---|---|---|
| Pins | 75 FPGA pins on the two connectors (the overview says "76 GPIOs", its own table and the hardware list say 75) | |
| Pins with a second job | 8: the four programming pins (JTAG), RECONFIG, READY, DONE, CLKHOLD_N | 67 with no second job. Whether the 8 can be used after start-up has not been read |
| Pin voltage | 17 pins fixed at 3.3 V. The other 58 are in three groups whose voltage OUR board supplies (VCCIO0/1: 16 pins, VCCIO2/3: 16, VCCIO6/7: 26) | We feed all three groups 3.3 V, so every signal on our board stays 3.3 V |
| Supply | Our board gives the module 3.6 to 5.5 V. "Working Current: depends on actual operating conditions" | **The current is not given.** It has to be measured or found elsewhere before the 5 V supply is sized |
| What the module gives back | 1.8 V, 2.5 V and 3.3 V outputs, no current stated | Not to be relied on for our own parts until a figure is found |
| Connectors | Two of 60 pins, 0.4 mm between pins; on our board DF40C-60DS-0.4V(51) | Fine pitch, but two rows a connector, not a grid: no finer rules needed between pads than for the driver chip. To be checked against the connector's own datasheet |
| Start-up | "Reasonably configure READY, DONE, and JTAG_TCK through resistors on the Mainboard" | Drawn 2026-12-10 from Gowin's manual and Sipeed's own base board: READY and DONE pulled up, TCK down, and TMS up (four resistors) |
| Programming | The module has flash memory but no USB of its own (the USB is on Sipeed's separate "Dock") | **Our board needs a small programming header for the four JTAG pins,** since our USB block is cut |
| Size | 22.9 by 17.8 mm | |

**Against our count:** one channel needs 25 signals (28 with the Hall port) of the 67. Two channels, 50 to 56, fit.
Three, 75 to 84, do not.

**Decided by the owner, 2026-12-09: one module serves two channels** ("Two channels"). So the new board carries two
motor channels and one module socket. What the two channels can share, and so what the real count is, is to be
worked out when the circuit is drawn: CAN, the enable and the watchdog are one each for the board (6 fewer than twice
25), and each channel keeps its own switch commands, trips, encoder and current readings.

**Read since, from Sipeed's own files (2026-12-10):** the module's schematic, its outline drawing and its footprint
file for a base board. The pin table above agrees with the schematic in all 120 pins. The connector's land pattern
and mated height (1.5 mm) are read from Hirose's catalogue. The module's oscillator is 50 MHz.

**Still not known:** the module's supply current (no maker publishes it; to be measured); whether it can still be
bought (one shop lists it as retired); whether the open-source tools place and route
this FPGA well enough for our logic (`docs/research/fpga-on-the-channel.md` records that they name this board as
supported; nothing of ours has been built for it).

### Fewer wires, with the fast path left alone (decided 2026-12-09)

**What to take away:** the owner wants the FPGA for the quickest possible response to the motor's signals. So
wires are saved only where nothing fast runs, and the fast path keeps wires of its own. The owner, of the table
below: "Yeah, okay, make those changes." **Recorded here; not drawn yet.**

The fast path: the switch commands, the trip line, each channel's current readings, the encoder.

| Change | Decided | Effect on response | Wires | Waits on |
|---|---|---|---|---|
| The slow settings (the two filter switches, the sensor supply select, enable) through one small chip on the serial bus: an "I/O expander", which turns a serial bus into on/off pins | yes | none | about 5 fewer, 1 more for its select | choosing the part and reading its datasheet |
| One trip wire and one reset; which fault it was is read over the serial bus afterwards | yes | none | 1 fewer (OV_HW) | the expander above, which would carry the over-voltage comparator's state |
| Each channel's current converters keep a data path of their own. Only settings share a bus between channels | yes | this is what protects it: two channels can be read at the same instant | none saved | nothing |
| Three switch commands in place of six (the gate driver works out the second of each pair and the pause between them) | **not yet**: the datasheet first | the driver, not the FPGA, would then set the pause; some fine control is given up | 3 fewer | the driver's datasheet. Our notes record only that register 0x02 has a PWM_MODE field, set to 00b for six commands (firmware-notes.md, citing DRV page 59, table 14). What the other settings do has not been read |
| A serial encoder (position as a number over two wires) | later, with the encoder | a small delay | 1 or 2 fewer | which encoder is bought |
| A chip on the motor board that makes the switching itself | **no** | a delay in the middle of the fast loop | | |

Claude's estimate, not a count from a drawn circuit: about 20 signals for one channel with the first three rows
done, against 28.

### What the datasheets say (read 2026-12-09)

Downloaded with the owner's word into `docs/datasheets/` (out of git). The driver's file is the same one read before
(SLVSDY6A, the same hash as in datasheet-log.md).

**Three switch commands (DRV8353, SLVSDY6A, page 30, tables 1 and 2; page 59; pages 36 to 37).**
- In the mode we use now (six commands) each half-bridge can be high, low, or left floating; both commands low
  means floating (table 1).
- In the three-command mode INHx sets a half-bridge high or low, and INLx low makes it float (table 2). "If the
  high-impedance (Hi-Z) state is not required, tie all INLx pins logic high."
- The pause between the top and bottom switch is put in by the driver in either mode (pages 36 to 37). So the
  FPGA gives up no control over that pause by changing mode: it does not have it today. My earlier warning that it
  would was wrong.
- **What it does give up, and a trap.** With INLx tied high there is no way to float a half-bridge from the pins,
  and a low command means "low switch ON", not "off". Our hardware trip works by taking the commands low. In the
  three-command mode that would switch all three low switches on, which brakes the motor hard instead of letting
  go of it. So the INLx pins must not simply be tied high.
- **A way that keeps the trip safe:** the three INLx pins joined as ONE "drive" line, which the trip takes low
  (all three float, table 2). That is 4 wires where there are 6. The FPGA then cannot float one half-bridge on
  its own, only all three. Whether measuring a motor (row A) needs one phase floating has not been worked out.
- **Decided by the owner, 2026-12-09: "Keep six."** It was Claude's recommendation: The saving is 2 wires, there are pins to spare, and it
  keeps every option for the motor measurements the owner wants.

**The expander is already on the board (ADS7038, SBAS979C, pages 1, 3, 6, 23, 30).** Each of the two converters'
eight channels "can be independently configured as either analog inputs, digital inputs, or digital outputs"
(page 1; pin table page 3; registers PIN_CFG, GPIO_CFG, GPO_VALUE, GPI_VALUE, page 30). So no new part is needed.
- Spare channels today: two on U8 (pins 5, 6) and three on U9 (pins 4, 5, 6), all tied to ground now. The cuts free
  two more (U8 pin 4, the power switch's current reading; U9 pin 3, the force sensor). Seven in all.
- Wanted: four outputs (the two filter switches, the sensor supply's select and on) and two inputs (the sensor
  supply's fault, the over-voltage comparator's state). Six.
- Levels: an output reaches 0.8 x AVDD at 2 mA and can give 5 mA (page 6).
- **To be designed:** every channel is an analog input when the chip starts (page 3), so each of these outputs
  needs a resistor that holds it in its safe state until the FPGA has set it up. A setting is written with one
  24-bit frame on the same bus the current readings come over (page 23), so changing a setting costs that
  converter one reading. That is fine for settings that change rarely; it would not be for anything fast.
- **Not put there: the enable.** It stays a wire of its own, so that it never waits behind a bus.

**Signals for one channel, counted again:** 6 switch commands, the bus 7, trips 2 (TRIP, TRIP_RESET), encoder 4,
enable and watchdog 2, CAN and its two status lines 4: **25**, or 28 with the Hall port. Against 89 today.

## Changed on 2026-12-06: the audit's fixes

An audit on 2026-12-06 ([reviews/full-audit-2026-12-06.md](reviews/full-audit-2026-12-06.md)) found faults in several
of these features as drawn, and the owner asked for all of them to be fixed
([reviews/audit-fixes-2026-12-06.md](reviews/audit-fixes-2026-12-06.md); the choices are Claude's, in decisions.md, 35).
**No feature was added or taken away.** What changed in how far each has got:

- **Power button (MkVI 5):** now also simulated (lesson [12](../sim/12_power_on)). As drawn before, it could not
  switch the board on.
- **Overcurrent trip (row 7), brake resistor:** a hardware over-voltage trip was added to the same latch, and the
  trip now takes the switch commands low directly. Simulated in lesson [13](../sim/13_overvoltage_ladder).
- **Bus and phase voltage sensing (row 5):** reads to 85.7 V, was 59.3 V.
- **Hall sensor input (row 9):** safe with a 5 V sensor. The FPGA's three Hall nets are now inverted.
- **CAN (row R):** keyed connectors.

What the fixes cost: 57 parts (520, were 463); six mounting holes, each a 7.2 mm hole in the copper of all four
layers; no board area. Reached: schematic (passes), sums and tests (pass), board placed. Routing and the board's
checks are as STATUS.md says.

## Where the build stands

A prototype of one channel exists as a schematic and a board: see
[STATUS.md](STATUS.md) for what is in it and
[channel/README.md](channel/README.md) for how it was made. The "Got to"
columns below have not been filled in from it yet; STATUS.md is the
tracker until they are.

## What is fixed already

- **The control algorithm runs on an FPGA.** This board is everything
  between the FPGA's pins and the motor's wires.
- **The first motor is the ODrive D5065 270KV.** See the
  [system map](../docs/system-map.md).
- **Only open-source tools,** and every claim has a check.
- **FPGA control and an open design, even where that costs more.**
  Decided by the owner on 2026-11-25. Buying ready-made actuators with a
  controller built in may be the cheapest way to a working robot. It was
  considered and turned down: the open design and the reusable modules
  are worth more in the long run.
- **The copy of the VESC 6 stays** in [sim/baseline_vesc6](../sim/baseline_vesc6/README.md)
  as a reference and as the place the tools were proven. It is not being
  extended further.

## How to read the tables

- **Proposal** is Claude's suggestion: *yes* (in the first version),
  *later* (leave room for it, do not build it yet) or *no*.
- **Decided** is the owner's column. Empty means not decided.
- **Got to** says how far the feature has got on this board: nothing,
  schematic, simulation, board. Lessons and the VESC copy do not count,
  and are noted under "What we already have".
- **Main cost** is what the feature takes: area, parts, risk.

## Group 1: what a motor controller cannot do without

These are the blocks of the [system map](../docs/system-map.md). None is
optional. The choices inside each one are still open.

| # | Feature | Proposal | Decided | Got to | What we already have | Main cost |
|---|---|---|---|---|---|---|
| 1 | Three half-bridges: six MOSFETs that switch the motor's three wires | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Lesson [01](../sim/01_half_bridge); the VESC copy's power stage, simulated | The largest and hottest part of the board |
| 2 | Gate drivers: turn the FPGA's small signals into the push a MOSFET needs | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Lesson [02](../sim/02_gate_drive) | Part choice sets dead time and protection |
| 3 | Bus capacitors, input connector | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The VESC copy's capacitor values | Tall parts; they set the board's height |
| 4 | Current sensing on all three phases | yes | Method only: in the motor wire, by the owner on 2026-11-27 (decisions.md, 25) | schematic and board of the prototype channel; simulation in lesson [11](../sim/11_inline_current_sensing). Not built | The VESC copy's shunt, amplifier and filter, simulated; lessons [10](../sim/10_current_sensing) and [11](../sim/11_inline_current_sensing) | Three INA240 amplifiers and their capacitors; the current changes layer twice more at each shunt; the amplifiers' 80 V input rating against the 75 V ceiling |
| 5 | Bus voltage sensing | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The VESC copy's divider, checked by hand | Two resistors |
| 6 | Supplies for the gate drivers and the logic | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Nothing yet | One or two regulators; a noise source |
| 7 | Overcurrent trip that works without the FPGA | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Nothing yet | A comparator per phase, or one in the gate driver |
| 8 | Defined state while the FPGA is not ready: every switch off | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Nothing yet | A resistor per signal |
| 9 | Position sensor connector, for both Hall sensors and encoders | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The MkVI's sensor port takes both, read from its manual. Wheel motors and joint motors may bring different sensors. | One connector |

## Group 2: from the VESC 6 MkVI

The numbers are the MkVI feature numbers in
[mkvi-features.md](../sim/baseline_vesc6/mkvi-features.md), where the
evidence for each is recorded.

| MkVI # | Feature | Proposal | Decided | Got to | Why | Main cost |
|---|---|---|---|---|---|---|
| 1 | Voltage sensing on all three phases | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Lets the board measure the motor by itself, and test itself at power-on | Three dividers |
| 2 | Switchable current filter | yes | yes, 2026-11-25 | nothing | Already built and simulated on the VESC copy | A switch and a capacitor per phase |
| 3 | Switchable phase voltage filter | yes | yes, 2026-11-25 | nothing | Same | Same |
| 4 | Sensor supply of 3.3 V or 5 V, chosen in software | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Our encoder's supply voltage has not been checked against its datasheet. This covers either answer. | One switch |
| 5 | Power switch, sleep, spin to start | later | yes, 2026-11-25: the robot can turn itself off, and there is also a plain switch on the battery | nothing | Makes the board pleasant to live with. Reaches into the supply design, so decide the supplies first. | A few parts; the hardest of these to get right |
| 11 | Motor temperature input on the sensor connector | yes | yes, 2026-11-25 | nothing | Overheating a motor is easy and silent | One pin, one resistor |
| 12 | 5 V and 3.3 V outputs for outside devices | later | no, 2026-11-25: other devices are powered separately and join over CAN | nothing | Useful for a receiver or display. Sized once the supplies are chosen. | Regulator headroom |
| 13 | Status lights: power, running, fault | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The cheapest debugging tool there is | Three LEDs |
| 10 | USB | yes, for programming and bench power only | no, 2026-11-25: debugging goes through the FPGA, see row X. Changed 2026-11-28: a USB-C socket for writing the flash and powering the logic, row AG | nothing | Depends on who talks to the computer: see question 3 | |
| 10 | CAN, a two-wire network for linking controllers | yes | yes, 2026-11-25 | nothing | Was "later". A robot with six or nine motors needs its controllers linked from the start. | A transceiver chip and a connector |
| 6, 7, 8 | Serial port for a radio module, general connector, radio-control input | open | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | On the VESC these are spare microcontroller pins. On ours they would be spare FPGA pins brought to a header. See question 3. | Connectors, board edge |
| 9 | Motion sensor (accelerometer and gyroscope) | yes, one per robot | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Was "no". A motor does not need one. A robot that balances cannot work without one. Where it sits (on a controller board or on the body) follows from question 6. | One small chip. It must sit rigidly on the body. |
| 14 | Voltage and current | no | 2026-11-25: 48 V and 60 A per channel | nothing | See question 1. A first board at that level is a serious heat and safety design. | |

## Group 3: our own ideas

| # | Feature | Proposal | Decided | Got to | Where it came from | Main cost |
|---|---|---|---|---|---|---|
| A | The board measures all four motor values itself: resistance, inductance, pole pairs, and the constant linking speed to voltage | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | Asked for early in this project. Needs phase voltage sensing (Group 2, MkVI 1). Whether it needs anything more in hardware has not been worked out. | Not known yet |
| B | Isolation between the FPGA and the power side | open | yes, 2026-11-25 | nothing | Open in the system map. Trampa's manual warns that ground loops damage controllers. | An isolator chip per group of signals; added delay |
| C | Fuse and reverse-polarity protection on the board | yes | yes, 2026-11-25 | nothing | The VESC leaves both to the user. For a board on a bench, on the board is safer. | A fuse holder, one MOSFET or diode |
| D | Room around every part: nothing forced onto the back, no via with a 0.02 mm margin | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | What extending the VESC copy cost | A larger board |
| E | The layout checks from the VESC copy apply from the first track | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | [board_quality.py](../sim/baseline_vesc6/board_quality.py) | None |
| H | One channel is designed once, as a module, and copied | yes | yes, 2026-11-25 | nothing | The owner: modules will help in the long run. Placement is already a table in a script, so copying a channel is cheap. | The channel must be laid out to tile: its own edges, its own supply entry |
| I | One channel design drives both wheel motors and joint motors | yes | yes, 2026-11-25: one channel size | nothing | Follows from the purpose above | Its current range must cover the larger of the two. Neither motor is chosen yet. |
| AF | An FPGA on each channel, on the battery side, taking commands over CAN | yes | Battery side: yes, 2026-11-28 (decisions.md, 30). CAN only for commands: 2026-11-28, so row X stands. (USB-C came back the same day for programming and bench power only: row AG) | schematic and board (placed and routed, 2026-11-28); simulation only for the trial code in `fpga/`; not built | The owner, 2026-11-27: commands handled "almost instantaneously" on the board, higher-level commands from a Pi. Plan: [channel/fpga-plan.md](channel/fpga-plan.md) | As built on the board: 61 more parts; the board 10 mm longer (650 mm² more); seven supply pins further from their capacitor than the 4 mm limit; a programming header at battery potential (replaced by the USB-C socket of row AG). (The study's estimate was about 40 parts and 300 to 500 mm².) Also the FPGA's load on the driver's regulator |
| AG | A USB-C socket that powers the logic and writes the FPGA's flash, with no battery connected | yes | yes, 2026-11-28: "I sorta want the usb c to provide programming and power for the fpga + flash", and the plain (not isolated) way with a motor lock-out: "yes, go ahead with A" (decisions.md, 32). For programming only: commands stay on CAN | schematic and board (placed and routed, 2026-11-28); sums from datasheet figures (`channel/usbpower.py`, `channel/failsafe.py`), **no simulation**; not built | Replaces the programming header, which sat at battery potential and needed an isolated programmer. One cable on a desk is enough to load and try a design | 43 more parts (Claude's estimate before reading the datasheets was 10 to 12). No more board area: it fills the strip along the bottom edge. Four slots through the board for the socket's shell. With a cable and a battery both connected, the battery's negative is joined to the computer's ground; a logic gate holds the motor off meanwhile. The programming header is gone, so there is no second way to write the flash. More in STATUS.md |
| J | Wheel motors that are cheap and easy to get | open | | nothing | Hoverboard wheel motors are the obvious candidate: tyre, bearings and sensors built in. Their prices and electrical figures have not been checked. | Sets the channel's voltage and current |
| F | Stays within the limits of at least two assembly companies, checked on every run | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | [docs/reference/fabricators](../docs/reference/fabricators/README.md); already checked on the VESC copy | Rules out the very smallest features |
| G | Every part carries a supplier part number, so stock can be checked | yes | yes, 2026-11-29: "add all remaining features" (decisions.md, 33) | nothing | The gap the fabricator check cannot cover | A column in the part list |

## Group 4: decided on 2026-11-25

The owner's answers to a list of 27 questions. "Yes" in the Decided
column of the other groups comes from the same answers.

| # | Decision | What it means for the board | Main cost |
|---|---|---|---|
| K | Three appendages for now: two with 3 motors, one with 4. More can be added later. | 10 channels in all. Nothing may assume exactly three appendages. | |
| L | One board per appendage, carrying 3 or 4 channels | One board design with four channel positions, one left empty where only three are needed. To be confirmed once a channel's size is known. | A large board |
| M | Each appendage is its own unit in software. Other units, such as a camera, join as equals. | Every board is complete by itself: its own FPGA, its own link to the network, no board is "the master". | An FPGA board per appendage |
| N | "48 V" supply: a battery of 12 cells in series | 12 × 3.7 V = 44.4 V on the label, 12 × 4.2 V = 50.4 V fully charged. (3.7 and 4.2 V per lithium-ion cell are general figures, not from a battery datasheet.) Every part on the power side must survive 50.4 V plus switching spikes. Claude's proposal, not yet decided: parts rated for 80 V or more, so the full battery is 63% of the rating. | Higher-voltage MOSFETs and capacitors |
| O | 60 A per channel, one channel size | Matches the D5065: ODrive gives 45 A continuous in free air, 65 A with forced air, 85 A for 3 seconds (see the [system map](../docs/system-map.md)). Decided 2026-11-25: **30 A all day, 60 A peak for a few seconds.** | Heat. The largest design problem on the board. |
| P | An encoder on the motor and a second one on the joint | Two position sensor inputs per channel. The D5065's rear shaft is meant for an encoder. | A second connector and more FPGA pins per channel |
| Q | Swappable tips | A standard connector at the end of an appendage. What it carries is not decided. | A connector that survives being a wrist |
| R | Plug-in FPGA board: the owner's Sipeed "Tang 25K" | Our board has a socket for it. Taken to be Sipeed's Tang Primer 25K. That is Claude's guess from the name and has not been checked against the board or Sipeed's documents. Its pin count and connector have not been read, and they decide how four channels share it. | The socket fixes the board to one FPGA board's shape |
| S | A small microcontroller as well. Balancing runs on an ESP32 or a Raspberry Pi for now, perhaps on the FPGA later. | The FPGA runs the motors. Something else decides where they should go, and reaches the board over CAN. | |
| T | A stop signal the motor driver obeys by itself | One input that switches every MOSFET off in hardware, without waiting for the FPGA's logic. Software elsewhere decides when to pull it. This is Claude's reading of "software-only emergency stop, plus a quick signal that shuts the driver off safely". | A few gates per channel |
| U | Brake resistor on the board | When an appendage stops quickly its motor pushes energy back into the supply. A switch dumps the excess into a resistor as heat. | A power resistor, a MOSFET, and more heat |
| V | Limit switch input, per channel | A hard stop for a joint | One pin |
| W | Force or torque sensor input, per channel | Lets an appendage feel what it touches. The kind of sensor is not chosen, and it decides the circuit. | An amplifier and a converter per channel |
| X | Board status and debugging go to the FPGA over the isolated link | No USB on our board. Claude's proposal: one shared serial bus (SPI) across the isolation barrier carries the measurements, the fault flags, temperatures and the appendage's identity. The FPGA board's own USB serves the laptop. | Isolator channels |
| Y | Holding brake output, per channel | A holding brake clamps a joint by a spring and is released by powering a coil. With the power off, the appendage stays where it is. The board provides the switched output. The brake is a mechanical part bought separately. | A transistor and a diode per channel, and a supply for the coil |
| Z | An identity chip on each appendage, readable by the central computer | The robot learns what is plugged in, and where | One small memory chip |
| AE | Heat leaves through the robot's metal frame: the board bolts to it | The hot parts sit where they can press against the frame, and the board needs mounting holes and a flat face there. With parts on one side (row AA), the other side is free to be that face. How the heat crosses from part to frame is the thing to design. | The frame becomes part of the electrical design: it must be there, and be metal |
| AA | Factory assembly, parts on one side | Cheapest to have made, and the larger board is accepted | Board area |
| AB | A plain rectangle that stacks and fits along an appendage | | |
| AC | Cost is not a limit for now: design the board we want first | | |
| AD | A very permissive licence: anyone may use it | Which licence is not chosen | |

## Lessons asked for

- **The switchable filters:** what a filter does to a measurement, and
  why one would want to turn it off.
- **The brake resistor:** where braking energy goes, and how much of it
  there is.

## Questions only the owner can answer

Each one changes several rows above.

Answered on 2026-11-25 and moved to Group 4: voltage and current, the
plug-in FPGA, who talks to the outside world, isolation, assembly,
where the controllers live, and the kind of licence.

Still open:

1. **Answered 2026-11-25: bolted to the robot's metal frame** (row AE).
2. **Answered 2026-11-25: 30 A all day, 60 A peak.** The owner first
   said 45 A, then settled on 30 A. The table is kept as the reasoning.
   From the D5065's recorded figures (0.031 Nm/A, 39 mΩ per phase), with
   motor heat worked out as 1.5 × current² × resistance:

   | Current | Torque | Heat in the motor |
   |---|---|---|
   | 20 A | 0.62 Nm | 23 W |
   | 30 A | 0.93 Nm | 53 W |
   | 45 A | 1.40 Nm | 118 W |
   | 60 A (the peak) | 1.86 Nm | 211 W |

   45 A is the most ODrive allows continuously in free air. The board's
   own heat is not in this table: it depends on MOSFETs not yet chosen.
3. **Answered 2026-11-25: the "Tang 25K"** (row R). The exact product
   is still to be checked against the board itself.
4. **Answered 2026-11-25: 12 cells** (row N).
5. **What does the tip connector carry?** Power only, power and CAN, or
   also a motor's three wires?
6. **Does row T say what you meant** about the stop signal?
7. **Not yet answered from the first list:** the board measuring the
   motor by itself (row A), the sensor supply select (MkVI 4), status
   lights (MkVI 13), where the motion sensor sits (MkVI 9), spare pins
   on a header (MkVI 6 to 8), and rows F and G.
8. **Which permissive licence?** To be chosen after reading the
   candidates.

## What this list does not cover

- **Part choices.** No part is named, because no datasheet has been read
  for this board.
- **Whether the proposals fit together.** Board size, cost and heat have
  not been estimated.
- **The FPGA's side.** What the algorithm needs from the hardware (sample
  timing, resolution) is not written down here yet.
