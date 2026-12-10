# Questions a newcomer would ask, 2026-12-10

Thirty questions about the two-channel board, each answered from the repository (sources cited in each answer) and then checked against those sources by a second reader, who corrected what was wrong. Nothing was run to write them. Where an answer and `HANDOVER.md` or `GUIDE.md` disagree, the cited source file wins.

## What battery can I connect, and what happens if I connect it backwards?

**The battery the design assumes.** A lithium-ion pack of 12 cells in series (often called "12S"): about 44.4 V on the label, 50.4 V fully charged (`board/features.md`, row N; the 3.7 V and 4.2 V per cell are general figures, not from a battery datasheet). For full power from both channels the pack must give 100 A and have 0.05 ohm or less of resistance, lead included (`sim/15_limits/README.md`; `board/features.md`, "Battery for both channels at 60 A"). The simulations use 50.4 V with 0.05 ohm as "full" and 36 V with 0.10 ohm as "low". The 36 V figure is an assumption: no lowest voltage has been chosen (`sim/17_supplies/README.md`).

**Why not a higher voltage.** The **bus** (the battery's voltage as it arrives on the board) has an over-voltage **trip**: a circuit that switches off the MOSFETs (the transistor switches that drive the motor) when the bus rises past 58.2 to 63.1 V, the spread coming from part tolerances. The gate drivers and bulk capacitors are rated 80 V (`board/GUIDE.md`, section 5, "The over-voltage trip", citing DRV8353 p10 and Panasonic ZSU p2). The 12-cell pack already uses most of the room: braking hard lifts the bus from 50.4 V to about 55.4 V, only 2.8 V under the trip's lowest level (`board/GUIDE.md`, section 5). By the same general 4.2 V-per-cell figure, a 13-cell pack is 54.6 V full, and the same 5 V rise from braking (about 59.6 V) could set the trip off; a 14-cell pack is 58.8 V full, inside the trip's own range. That arithmetic is ours, not a simulation.

**What must go on the lead, off the board.** The leads solder to pads J15 (+) and J16 (-); there is no plug or switch on the board (`board/decisions.md`, 39 b and c). Required: a fuse at the battery's own terminals able to break the pack's own short-circuit current at 60 V DC (1206 A or more for a pack of 0.05 ohm or less), because the board's 100 A fuse F1 can break only 1000 A (Bel Fuse 0ACH datasheet p1); and **pre-charge**, charging the board's capacitors through 1 ohm or more (for example an anti-spark plug) before the main contact closes (`board/dual/circuit.py`, `REQUIRED_OFF_BOARD`; `board/dual/BRINGUP.md`, hazards table). A switch (battery isolator) and a keyed plug are also needed, but neither is chosen and no rating is written down for them (`board/decisions.md`, 39 b and c; `board/reviews/ship-readiness-2026-12-10.md`, "Isolator switch and keyed plug").

**Connected backwards: the board is destroyed.** Nothing on the board stops it (`board/decisions.md`, 39 d). Current runs backwards through the twelve MOSFETs' built-in diodes and the surge diode D4 (Vishay SMBJ58A) until F1 opens, and the bulk capacitors see reverse voltage meanwhile (`board/dual/circuit.py`, block 4). The only protection is a **keyed plug**, one that fits only the right way round. Note that `docs/system-map.md` (section 5, "DC bus") still says the bus has reverse-polarity protection. On this board that is wrong.

**Not known.** None of this has been measured: nothing is built. How long F1 takes to open in a reversed connection, and which parts fail first, has not been worked out or simulated.

## How much current can each motor really take, for how long, and what limits it?

**Short answer:** with both motors running, about 23 A each all day on the bare board (16 A with the proposed 0.3 A gate drive), and up to about 70 A for a few seconds. The board has not been built, so every figure below is simulated or worked by hand.

**Short bursts.** In simulation, with both rotors clamped (held still), each channel holds 76 A (`sim/15_limits/README.md`, "Take away"). The FPGA's current limit after reset (register 32) is 70 A (same file, part 2). A sawtooth called **ripple** rides on that current, because the MOSFETs switch the battery on and off 20,000 times a second. With lesson 15's test motor (16 µH a winding), 70 A peaks at 76.6 A on a full battery and 77.9 A when braking lifts the bus to 60.3 V. Both are just under the hardware **trip**, a circuit that switches the bridge off at about 79.7 A without waiting for the FPGA (`board/GUIDE.md`, section 2, "What switching does"). A motor with less than 12.9 µH a winding has more ripple and needs a lower limit; nothing in the FPGA checks this (same place).

The room under the trip is small. With the board's 1 % parts at their worst corner, the trip can fall to 77.5 A. That is below the 77.9 A braking peak, so hard braking at 70 A could trip the board; at 50.4 V there is still about 0.9 A of room (`board/reviews/hand-calcs-2026-12-10.md`, 01_half_bridge, medium confidence). `board/GUIDE.md` section 4 still gives the older 78.8 A, which leaves out the divider resistors' tolerance. Two studies propose a lower power-up limit: 66 A (d05) or 60 A or less (d06). The owner has not chosen (`board/HANDOVER.md`, 1.4).

**How long a burst lasts.** Start from a board already at 60 °C in 40 °C air, and put 70 A on both motors while they turn. A MOSFET's **junction** (the working silicon) reaches the project's 125 °C limit in 5 to 7 s on the bare board, with the gate driver at its reset values. The Infineon IPB027N10N5 datasheet allows 175 °C (page 3, Tj). With the proposed 0.3 A gate drive it is 3 to 4 s bare while turning. With 0.3 A gate drive and the rotor held still, it is 3 to 4 s on any heatsink; the bare board was not worked for that case (`sim/23_thermal_dual/README.md`, section 5).

**All day, three limits, lowest first:**
1. **Heat:** about 23 A each, bare, in still air at 40 °C (14 to 30 A over the assumptions; 16 A, range 8 to 22 A, with 0.3 A gate drive) (`sim/23_thermal_dual/README.md`, section 4). A heatsink raises this, but none is chosen. Study d09 aims for 1.0 °C/W from sink to air; at that figure the simulation gives 50 A each at 40 °C, or 40 A with 0.3 A gate drive (same file, section 3).
2. **Bulk capacitors:** both channels' ripple lands at the same moments, so the capacitors allow about 35 A each. Each can is rated 2.98 A (3,500 mA × 0.85 at the PWM frequency, Panasonic `panasonic_zsu.pdf` p2; `sim/09_bus_capacitors/DUAL.md`). The rating is for 125 °C around the part; how hot the cans really run is not worked out.
3. **Wires:** all eight wire pads (six motor, two battery) were changed to take 6 mm² wire, rated 54 A (Stäubli p11; `board/decisions.md` 42 g, Claude's choice for the owner to confirm). The layout still has the old footprints. The battery lead carries both channels' current, and the board can draw 61.7 to 95 A from it, more than 54 A (`board/HANDOVER.md`, S2-09).

**What is not enforced.** The FPGA does not read the thermistors (temperature sensors) TH1 and TH2 yet, and it has no time limit on bursts (`board/GUIDE.md`, section 2, "Why the bus capacitors are there" and "Where the heat goes"). Study d04 proposes folding back to 66 A summed across both motors (33 A each), with 2 s allowed at 60 A each. d09 says no bare-board test should go above about 14 A per channel until the thermistor fold-back exists. Neither is built (`board/HANDOVER.md`, 1.4).

## What happens if I unplug the motor while it runs?

**Short answer: nothing on the board notices, and in today's FPGA code a stop command does not end it.** The bridge is the six power switches (MOSFETs) that connect each motor wire to the battery's plus or minus. It keeps switching into the open wires. No simulation covers this; the rest is worked from the files, and each step that is only reasoning is marked as such.

**There is no plug to pull.** The motor leads solder to pads J1 to J6 (`board/dual/out/bom.csv`: "MOTOR 1 A" to "MOTOR 2 C", "nothing to buy: copper on the board"; also `board/reviews/bringup-dryrun/stock-power.md` item 6). `board/features.md` row 4 says the same for the battery leads (J15, J16): no connector on the board. Any plug you add on a lead is your own part. Amass forbids plugging or unplugging their XT90 while current flows (`board/dual/circuit.py` near line 1185, which quotes Amass; the Amass document itself was not reread for this answer).

**At the break.** The motor's windings store energy in their inductance, which is a coil's tendency to keep its current flowing. When a wire parts, that energy comes out as a spark at the break. A rough figure of mine, checked by no script: 16 µH at 60 A stores ½LI² ≈ 29 mJ. The 16 µH is ODrive's approximate phase-to-neutral figure for the D5065 motor used in the lessons (`docs/system-map.md`, table; used by `sim/15_limits`). Which windings carry the current at the moment of the break changes the answer, so treat it as an order of magnitude only. Each phase node on the board is still held by its two MOSFETs and their built-in diodes. So a break outside the board is not the same as fault H3 (`board/reviews/fmea-2026-12-10.md`, H3), which is an open joint inside the bridge: there the winding current has no path and drives the node to about −50 or +105 V.

**What the FPGA does.** The current loop sees too little current and raises its voltage to its limit. `board/HANDOVER.md` S1-04 names this case ("no motor connected") as one where the loop's voltage is saturated. No check trips:
- The sensor check in `fpga/dual/rtl/channel_core.v` (header, lines 12-17) only asks whether the three currents add up to zero. With one wire open, the current in the other two still adds to zero (reasoning, not simulated).
- The 80 A hardware trip looks for too *much* current, not too little. The gate driver's own monitors were not checked against its datasheet for this answer.

**Stopping it.** On the code as it is on main, a stop command never switches the bridge off while the loop's voltage is saturated for a reason other than speed (`board/HANDOVER.md` S1-04, status FIXED-BR). An unmerged branch adds a 2 s backstop that sets status bit 12. That fix is unverified and not on main. The board's hardware stop line, the watchdog, or taking the battery off do cut the bridge (`board/HANDOVER.md` S1-01).

If the wires touch again at full voltage, the current may jump high enough to set the 80 A trip. This is not checked.

**Proposed, not built.** `board/reviews/fmea-responses-2026-12-10.md` (item "H1, H3 and H2", a static check, priority before first power) suggests two 100 kΩ resistors from the bus to phase A's motor-side node, read with every gate off before a start. At a 50.4 V bus an unplugged motor would read "A at 15.1 V, B and C at 0", and one open wire would read 0 on that phase, so the start could be refused. It acts only before a start. A phase-voltage watch while running is also proposed (item "H3 in service"). It compares each phase reading with the duty asked for. The phase dividers sit on the motor-side node (M<n>_MOT_x, at the pad, per FMEA H3's net list), which the bridge still drives when a wire is cut beyond the pad. So, by reasoning only, it would probably not see a wire cut outside the board.

**A worse cousin:** an unplugged *encoder* (the sensor that reports the rotor's position) is not detected on main either. The motor is then held at full current while standing still (`board/HANDOVER.md` S1-10). An unmerged branch trips on 20.6 A or more with no encoder count for 2 s; its figures are marked placeholders, and it is unverified.

## What happens if the CAN cable is cut while a motor is running?

**Short answer: the "stop" signal reaches the board's logic in about a third of a microsecond, but the gate drivers may take up to 1 ms more to switch the motors off. Both motors then coast. Nothing brakes them, and the board stays powered. Plugging the cable back in can restart a motor by itself, which is the main open fault.**

Two terms first. **CAN** is the two-wire cable network that carries commands from the robot's main computer, the **host**. The same cable also carries a 5 V supply for the board's cable side and a **stop line**, a wire that must be held high for the motors to run (`board/GUIDE.md` line 79 and section 8; connector pins at line 1406).

**If the whole cable is cut.** The board's cable side loses its 5 V. An **isolator** (U45, a chip that passes signals across a gap with no wire joining the two sides' grounds) drives its outputs HIGH when its input side has no power (TI SLLSER1H p29, table 7-2, as cited in `board/GUIDE.md` line 936). The design uses that: the stop line is sent across inverted, so HIGH means "stop", and a spare isolator channel, `FAR_LOST`, also reads HIGH when the cable side is unpowered. A NOR gate (U55) makes `RUN = NOT(STOP_ISO) AND NOT(FAR_LOST)` (`board/GUIDE.md` lines 951-964; `sim/18_can/README.md`, "The idea").

- RUN falls below 0.8 V 0.32 µs after the cable is pulled (simulated; 0.31 µs by hand; `sim/18_can/README.md`, "What it shows").
- RUN goes into the **may-run gate** U44, an AND gate with the watchdog, whose output is SYS_OK. SYS_OK pulls each gate driver's **ENABLE** pin low (`board/GUIDE.md` lines 846 and 870).
- ENABLE low puts the driver to **sleep**: all its MOSFETs off. The datasheet allows up to 1 ms for this (tSLEEP, DRV8353 datasheet SLVSDY6A p12; `board/GUIDE.md` lines 838 and 849). The stop line reaches only this slow path, not the fast path the over-current trip uses.
- So all twelve MOSFETs (six per motor) are off within about 1 ms, and both motors **coast**: they spin down freely, with no ramp and no braking (`board/decisions.md` lines 1131-1136).

**If only part of the cable breaks:**
- **Only the stop wire breaks or is pulled low:** RUN is below 0.8 V 0.24 µs later, then the same up-to-1 ms path (`sim/18_can/README.md`).
- **Only the 5 V wire breaks, stop wire still high:** the stop wire cannot keep the cable side alive. RUN goes low after about 2 ms if the cable-side chips draw their typical current, and up to about 20 ms if they draw nothing (21 ms by hand, 19 ms simulated). Until then the board runs on the stop wire alone (`sim/18_can/README.md`).
- **Only the two CAN data wires break,** 5 V and stop wire intact: the hardware stop does not act. The FPGA misses the host's **heartbeat** (a regular "still here" message, a write to register 5). After 200 PWM periods, 10 ms, it sets `fault_link` (status bit 4) and ramps the current to zero itself (`host/README.md` lines 106-108 and 159; `fpga/dual/rtl/channel_core.v` lines 305-307 and 324). Above base speed it brakes first (`channel_core.v` lines 211-218). `fault_link` stays until it is cleared.

**What is still open:**
- **Reconnecting can restart a motor by itself.** The FPGA does not read SYS_OK, so it never learns it was stopped. If a run command is still standing when RUN comes back, the bridge starts again on its own with far too much voltage. Lesson 21 found the bridge then trips at 83-84 A within about 75 µs (`board/GUIDE.md` lines 832, 873-882; lesson 21 is on an unmerged branch). Until this is fixed: run `clear` before the stop line is allowed back (`board/reviews/bringup-dryrun/stage5.md` row 5.0h).
- **The owner has not confirmed "coast".** Losing the cable stops both motors at once with no ramp. That goes against part of decision 36 b, and it is marked "for the owner to confirm" (`board/decisions.md` lines 1131-1136; `board/reviews/ship-readiness-2026-12-10.md` lines 247-255).
- **Nothing is held still.** The bus and the capacitors stay live. A loaded joint or a vehicle is not held, and no coast-down time is given (same review, lines 249-252).
- **Coasting above base speed.** The FPGA's brake-first rule exists because switching off at high speed lets current flow back through the MOSFETs' diodes (lesson 15 measured 12.5 A, quoted in the `channel_core.v` comment at line 213). The same comment says a hardware stop switches off at any speed. A cut cable is such a stop, so it skips that rule. No simulation of a cut cable at high speed exists.
- **The drivers wake with reset settings.** Sleep wipes the gate driver's settings, and the FPGA does not see that ENABLE fell (`board/GUIDE.md` lines 476-479). Today the drivers run on reset values anyway, because the settings module is not wired in.
- **SYS_OK may chatter** (switch on and off a few times) on a stop edge, because RUN's edge is slower than U44 asks for (`board/GUIDE.md` line 904). Open for the owner.
- None of this has been tested on real hardware. The 1 ms figure is the datasheet's maximum, not a measurement.

## What happens when I press the stop button, and how do I restart?

**Short answer:** both motors are cut off in hardware and coast. For now, run `clear` *before* you release the stop.

**The button is not on the board.** You add it to the CAN cable, as a switch between pin 5 (the **stop wire**) and the cable's 5 V on pin 1 (`board/dual/circuit.py` block 7; `board/reviews/bringup-dryrun/stage5.md` row 5.0a). The wire must be *held high* for the motors to run. An open switch, a broken wire or a pulled cable all mean stop. Drive the wire from the cable's 5 V. The input chip (SN74LVC1G14, a Schmitt inverter) is only sure to read "run" above 3.33 V, so 3.3 V logic is not enough (SN74LVC1G14 datasheet p7, VT+ at 5.5 V).

**What the hardware does** (`board/GUIDE.md` section 7):
- `RUN` is the board's "may run" signal from the stop wire. It falls below 0.8 V 0.24 µs after the wire is driven low (`sim/18_can/README.md`). `SYS_OK` is `RUN` AND the watchdog's output (a timer the FPGA must keep restarting), so it falls with `RUN`.
- `SYS_OK` takes both gate drivers' ENABLE pins low. The **gate driver** is the chip that switches one motor's six power transistors. Its datasheet allows up to 1 ms to go to sleep (DRV8353 datasheet SLVSDY6A p12, tSLEEP). In sleep every transistor is off and its settings go back to their defaults (p53, "Sleep Mode"). What the gates do during that 1 ms is not modelled.
- The motors **coast**: they spin down freely, with no braking, and a load is not held. Nothing here disconnects the battery. The owner has not yet confirmed that coasting is wanted (`board/HANDOVER.md` question A6; `circuit.py` points to `board/decisions.md` 36 b). How long a motor takes to coast down is not known.

The host library's `stop()` is gentler. It takes the run request away, and the board ramps the current to zero over up to 100 ms, longer if it has to brake a motor running above its **base speed** (the speed where its own voltage reaches the bus voltage) (`host/motorctl/controller.py`, `stop()` and `wait_off()`). The command-line tool has no `stop` command of its own. `clear` calls it first.

**To restart, today:**
1. With the stop still pressed, run `clear` (`python3 -m motorctl --channel N clear`, from `host/`). It stops the channel, waits until it is OFF, then clears the faults (`host/README.md`, "Clear faults"; `board/dual/BRINGUP.md`, Safety, rule 6). Do it for each channel.
2. Release the stop.
3. Start the motor again with `torque`, `speed` or `position` (`host/motorctl/cli.py`; `enable()` in the library).

**Why the order matters:** the FPGA does not yet read `sys_ok` (`board/HANDOVER.md`, "Where this stands", item 3). It never learns that it was stopped. If a run request is still standing when you release the stop, the bridge (the six transistors) starts again by itself with far too much voltage. Lesson 21 (`sim/21_faults/README.md`, not yet merged: branch `worktree-agent-a5f06cdf5fdd45424`, run on older FPGA code) found:
- Stop released, motor at speed: the bridge restarts 1.0 ms later and trips at 83 A 54 µs after that. With the motor still and 30 A asked: trips at 84 A 51 µs after restarting. Watchdog released: trips at 84 A 73 µs after restarting. A **trip** is the board's own overcurrent cut-off.
- "Run" sent to a motor that is still turning trips within about 60 µs.
- After a trip at top speed, `clear` is ignored until the motor has coasted below base speed.

**Not done or not known:**
- The **latch** (a stored "stopped" state that only `clear` can reset) in plan w02 is not built (`board/HANDOVER.md` item 3). Whether a released stop should wait for `clear` or restart by itself is still the owner's choice (`board/HANDOVER.md` A5).
- The FPGA pin for `sys_ok` would get a pull-up, not the pull-down it needs, so a broken contact would read "may run" (failure-mode review `board/reviews/fmea-2026-12-10.md` H23). Not changed.
- There is no stop test at power-up (H26). If the protective diode D2 failed as a short, it would hold the stop wire high: pressing the button would do nothing, though pulling the cable would still stop.
- Lessons 14 and 21 drive `RUN` directly; lesson 18 simulates the stop wire's parts but stops at `RUN`. Nothing is tested on a real board.

## Why is there no brake resistor, and what does that stop me doing?

**Why:** you cut it on 2026-12-09 to simplify the board. The 25-part `chopper` block went, and with it the holding-brake output (feature rows U and Y). The recorded cost: "a battery takes it, a bench supply does not" (`board/features.md`, "Changed on 2026-12-09: the board is cut down", cut 5). A **brake resistor** is a resistor switched across the **bus** (the main DC rail the two bridges share, with its 1.2 mF of bulk capacitors) that turns braking energy into heat.

**What happens instead.** A motor being slowed works as a generator and pushes energy back into the bus.

- **With a battery joined,** the battery takes it. Both channels braking at 76 A from top speed (12,900 rpm) lift the bus to 55.4 V, with no trip (a 50.4 V battery with 0.05 Ω assumed). But about 100 A then flows *into* the battery. Warm, fuse F1 is sure of only about 83 A (Bel Fuse curve, p2, read by eye; `board/dual/circuit.py` block 4). The FPGA's charging-current limit, register 31, resets to 0, which means no limit (`sim/04_brake_resistor/DUAL.md`, findings 1 and 7).
- **With nothing to take it** (bench supply, blown fuse, pulled plug, or a battery whose own protection refuses charge), only the capacitors take it: 0.66 J from 50.4 V up to the trip, against about 91 J in one rotor at top speed (DUAL.md finding 2). The over-voltage **trip** (a comparator, a circuit that says which of two voltages is higher, that switches the bridge off somewhere between 58.2 and 63.1 V once part tolerances are counted) then acts. In lesson 04's worst case (both channels at 76 A, trip at its highest level) the simulated peak is 67.5 V; lesson 13 gets 68.0 V. Both are under the 80 V the gate drivers and bulk capacitors are rated for. After a trip the bus **stays charged**: nothing drains it quickly (DUAL.md findings 4 and 6; `board/GUIDE.md` section 5).
- **A fast motor gets past the trip.** Each MOSFET (the power switches) has a built-in diode. Even with the bridge off, a spinning motor charges the bus through those diodes, up to its **back-EMF** (the voltage a turning motor makes by itself; it grows with speed). So the FPGA must keep back-EMF under 58 V line to line, at the peak: about 15,660 rpm for lesson 15's motor (the D5065) (`board/decisions.md` 41 d; `board/dual/circuit.py` `FPGA_MUST`). **The FPGA does not enforce this yet** (`board/GUIDE.md` section 5).

**What it stops you doing:**
1. Spinning fast or braking hard on a bench supply. From 24 V the capacitors take 1.76 J before the trip's lowest level, 58.2 V; a rotor of lesson 14's assumed inertia holds that much at about 1,700 rpm, while the motor can reach about 6,100 rpm on 24 V. BRINGUP rule 4 says to keep the motor slow on a bench supply, or to use the battery for that stage (`board/dual/BRINGUP.md`, rule 4 and the hazards table).
2. Running hard braking into a battery without first setting register 31 after each reset. There is no speed limit to set yet: keeping under 15,660 rpm is a limit the FPGA code still has to gain.

**Not known:**
- which battery will be used, or whether it accepts 100 A of charge;
- the rotor inertia (1e-4 kg m², lesson 14's assumption);
- the surge diode's load above 64.4 V in the merged work. Lesson 21 (not yet merged) found it would have to carry about 23 W while the rotor stays above about 17,400 rpm, which it cannot (`board/GUIDE.md` section 5);
- false trips from PWM ripple (PWM is the fast on-off switching of the bridge; the lesson averages it out, so the ripple is not simulated);
- the trip level's drift with heat and age (not in the 58.2 to 63.1 V band).

## What motor does this suit, and how do I tell if mine is suitable?

**Short answer:** a three-phase brushless motor (BLDC, or "PMSM": no brushes, three wires), run from a 12-cell battery (36 V when low, 50.4 V when full), with an encoder fitted. An **encoder** is a sensor on the motor shaft that reports the rotor's position. The design was worked out with the figures of an ODrive D5065 outrunner: 39 mΩ and 16 µH per winding, 7 pole pairs, 270 rpm/V (`sim/15_limits/README.md`; `sim/16_identify/README.md`, "The five motors"). Nothing is built: every figure is from a datasheet, a hand sum or a simulation.

**Check your motor against these, using its datasheet:**

1. **Battery voltage.** The board's over-voltage trip sits at about 60 V (60.6 V nominal, 58.2 to 63.1 V once part tolerances are counted; `board/GUIDE.md`, section 5, "The over-voltage trip"). Braking pushes the bus above the battery's own voltage (to 55.4 V from a full 12-cell battery in simulation, same section, "No brake resistor"), so 12 cells is the ceiling. The board has no brake resistor, so the battery must be able to take the braking current back.
2. **An encoder is required.** The board has one A/B/Z encoder port per motor (J10, J11) and no Hall-sensor port (`board/GUIDE.md`, section 8; `board/features.md`, row 8). The project's files describe no way to run without a sensor. The FPGA assumes 8,192 counts a turn, which is a 2,048-line encoder; both figures are placeholders, as no encoder has been chosen (`board/GUIDE.md`, section 8, "The encoder ports", and section 10, "What this section does not cover"; `fpga/dual/rtl/channel_core.v`, the comment near line 133). An open-collector encoder on long cable may be too slow for a fast motor: lesson 19's table, worked with the old 4.7 kΩ pull-up, gives 314 kHz on 2 m against the fastest test motor's 464 kHz; with today's 2.2 kΩ its README gives 648 kHz, but the table has not been redone (GUIDE section 8).
3. **Current.** These are per channel, in simulation:
   - Short term: the current limit after reset is 70 A; the board held 76 A with the rotor still (GUIDE sections 1 and 2).
   - All day, with both motors running: about 23 A on a bare board in still air at 40 °C (GUIDE section 1, from `sim/23_thermal_dual/README.md`). A heatsink raises this, but the bulk capacitors still cap it at about 35 A (GUIDE section 2). No heatsink is specified yet.
   - The 6 mm² wire pads are rated 54 A (`board/HANDOVER.md`, section 6, "Wire, pad and fuse ratings").
   - Nothing in the FPGA enforces any of these all-day limits yet (HANDOVER section 6, item 4).
4. **Winding inductance at least 12.9 µH per winding.** (If the datasheet gives it between two wires, halve it; that holds for the usual star-wound motor.) The switching makes a saw-tooth ripple on the current. With less inductance the ripple is larger, and at the 70 A limit its peaks can reach the 79.7 A hardware trip. The 12.9 µH is for a bus raised to 60.3 V by braking; at 50.4 V it is 10.8 µH (`sim/01_half_bridge/DUAL.md`, finding 4; GUIDE section 2). For a lower-inductance motor, lower the limit (register 32). The review proposes the rule: limit ≤ 79.7 A − bus ÷ (24 × L × 20 kHz) − 2 A (`board/reviews/lessons-dual-2026-12-10.md`, owner-decision-1). It is not yet adopted, and nothing in the FPGA checks this.
5. **Top speed.** The motor's own voltage (**back-EMF**, the voltage a turning motor makes like a generator) must stay under 58 V line to line, at its peak. For the reference motor that is 58 V × 270 rpm/V = 15,660 rpm (GUIDE section 5, "No brake resistor"). For your motor: 58 V × its Kv (rpm per volt), if the Kv is given per peak line-to-line volt as in that sum. If the datasheet gives instead an RMS line-to-line back-EMF constant (volts per rpm), the speed is 58 V ÷ (√2 × that constant). Datasheets differ on which they give; check yours. Speeds this high are reached only with field weakening (GUIDE section 10). Nothing in the FPGA enforces this limit yet.
6. **Small motors.** One step of the current reading is 80.6 mA (GUIDE section 4, "Range, resolution and gain"), so a motor run at a few amps is read coarsely (`sim/16_identify/README.md`; `sim/15_limits/README.md`).
7. **Pole pairs** up to 63 (a 6-bit value: `fpga/dual/rtl/channel_core.v`, line 58).

**Then let the board measure it.** Identification (write 1 to register 16, with a safe test current in register 17) measures resistance, inductance, pole pairs, the encoder's direction and offset, and the back-EMF constant, then sets the current-loop gains. **The motor turns** while it does, so the rotor must be free: a geared or loaded motor may be refused or measured wrongly (GUIDE sections 10 and 11; `sim/16_identify/README.md`). Nothing is stored on the board: each power-up the results must be loaded again from the host (GUIDE section 11, "Tuning"). In simulation it handled five made-up motors, from outrunners to a hub motor and a small servo (`sim/16_identify/README.md`, "The five motors").

**Not known:** real heat, the stray-inductance voltage spike at switching, and the current-amplifier disturbance at each switching edge at high speed are all unmeasured (`board/HANDOVER.md`, section 6; GUIDE section 4, "Errors, and what is open").

## Do I need an encoder, and which kinds work?

**Yes, one per motor.** An **encoder** is a sensor on the motor shaft that reports the rotor's position. The FPGA works out the **electrical angle** (where the rotor's magnets sit relative to the windings, which it needs to aim the current) only from the encoder count: `(count - offset) x pole pairs`, turned round if the encoder counts backwards (`fpga/dual/rtl/channel_core.v`, lines 133 to 142). The one exception is motor identification, when `identify.v` sets the angle itself. Nothing in `fpga/dual/rtl` or `host/motorctl` runs without one (a search of both for "hall" and "sensorless" finds nothing): there is no **sensorless** mode (estimating the angle from the motor's voltages) and no Hall-sensor input. The Hall port was left off this board on purpose (`board/decisions.md`, entry 36 i: "Hall sensors and a 3.3 V option can be added when a motor needs them").

**What kind works:** an **incremental quadrature** encoder, which gives two square waves a quarter step apart (A and B) and a once-a-turn pulse (Z) that resets the count to zero (`fpga/trial/rtl/quad_enc.v`, lines 2 to 3). No source says whether an encoder without Z is fine: with Z unplugged the input reads high (`board/dual/BRINGUP.md`, 3.12), so the count is simply never reset, but that case has not been checked. It plugs into a 10-pin JST GH socket, J10 (motor 1) or J11 (motor 2) (`board/GUIDE.md`, section 8). Two output styles are accepted:
- **Differential** (two wires per signal, one up while the other goes down, so noise cancels). Bridge the solder jumpers JP1 to JP3 (motor 1) or JP4 to JP6 (motor 2) for this kind only. They connect a 120 Ω end resistor (in series with 4.7 nF) that stops fast edges bouncing back along the cable (`board/GUIDE.md`, section 8).
- **Single-ended or open-collector** (one wire against ground; open-collector can only pull down). Leave the jumpers open, as delivered. If they are bridged, it reads fine when turned by hand but loses counts at speed, and nothing detects that (`sim/19_encoder_ports/README.md`, around line 179). Whether the jumpers stay open as delivered is still for the owner to confirm (`board/dual/circuit.py`, `OPEN` item 12).

**Resolution:** the FPGA and host assume **8192 counts a turn**, that is a 2048-line encoder counted on every edge (`fpga/trial/rtl/quad_enc.v`; `host/motorctl/registers.py`, line 18). This is marked a PLACEHOLDER. An encoder with a different count needs the design changed, or the angle will be wrong. Motor identification (`fpga/dual/rtl/identify.v`, header comment, steps 4 and 5) measures the pole pairs, which way the encoder counts, and its offset, so these need not be set by hand.

**Not supported:** absolute encoders that report position over a serial link (SPI, SSI, BiSS), Hall sensors, and running with no sensor.

**What is not known or not proven** (`board/HANDOVER.md`, "Encoder ports"):
- No encoder has been chosen; 2048 lines is a placeholder.
- An open-collector encoder with 2048 lines on 2 m of cable is good to about 415 kHz of A/B signal in the worst case, short of the 464 kHz the fastest of lesson 16's motors needs (`board/reviews/hand-calcs-2026-12-10.md`, 19_encoder_ports). Lesson 19's own README still gives older figures (314 kHz with the old 4.7 kΩ pull-up; 648 kHz with 2.2 kΩ but leaving out the receiver's input), and has not been redone. A differential 2048-line encoder is fast enough for all five motors (`board/GUIDE.md`, section 8).
- A dead or slipping encoder is **not detected**, and a slow position error can reverse the torque unnoticed (`board/dual/circuit.py`, `OPEN` item 11, counting from 0; the torque reversal is lesson 21, findings 5 and 6, as `board/HANDOVER.md` reports them).
- With the encoder drawing the supply switch's full 610 mA limit, when hot, it gets 4.748 V against a 4.75 V allowance. The allowance is a guess, because no encoder is chosen (`board/decisions.md`, 42 s; `board/GUIDE.md`, section 8). The owner decides.
- Nothing has been tested with a real encoder; bring-up checks only the empty port (`board/dual/BRINGUP.md`, 3.12, 3.13).

## How do I load the FPGA, and with which open-source tools?

**Short answer: the file to load can be built with open tools today, but nothing has been loaded yet. No loader program and no programmer cable have been chosen** (`fpga/dual/README.md`, section 4, "Loading. NOT DONE"; `board/dual/BRINGUP.md`, lines 55 and 112).

**Building the file.** An FPGA is a chip whose logic comes from a file loaded into it. `python3 fpga/dual/build.py` makes that file in three steps (`fpga/dual/README.md`, "How it is built"):

1. **yosys 0.66** turns the Verilog source into a list of logic cells (*synthesis*).
2. **nextpnr-himbaechel 0.11.1** decides where each cell sits on the chip and how they are wired (*place and route*).
3. **apicula 0.36's `gowin_pack`** writes the result as `fpga/dual/build/tang25k.fs`, 6,269,796 bytes.

nextpnr and apicula were built under `~/.local/opt/fpga-tools` (`fpga/dual/README.md`, "How it is built"). `build.py` reads the file back with apicula's `gowin_unpack` to check it; that says what the tools wrote, not what a chip will do.

**Getting it into the chip.** *JTAG* is a standard four-wire port for programming chips. The board brings it out on header **J14**: pin 1 MOD_3V3 (the module's own 3.3 V, for the programmer to sense only), 2 GND, 3 TCK, 4 TDO, 5 TDI, 6 TMS. The order is the project's own ("no reference, design decision", `board/dual/circuit.py`), so a bought programmer's leads must be mapped by hand (`board/GUIDE.md`, section 9; `BRINGUP.md` row 4.0b; `board/reviews/bringup-dryrun/stage4.md`, the header row). At power-up the FPGA reads its design from the module's flash memory. A load into working memory (SRAM) only is lost at power-off, so it must go **into the flash** (`board/reviews/bringup-dryrun/stage4.md`, "SRAM load / flash load" and finding 4).

**A likely candidate, not yet checked.** The stage 4 dry run found that `openfpgaloader` 1.2.0 is in Arch's `extra` archive (Apache-2.0 licence). Nobody has checked whether it supports the GW5A-25 or which cable it needs. `BRINGUP.md`'s blocked table says to ask the owner before installing one. CLAUDE.md would allow an install from Arch's archive without asking; the dry run notes the table is the stricter of the two (`stage4.md`, finding 22).

**Cautions before you load:**
- J14's ground is the battery's negative. A programmer on a computer's USB port joins the computer's ground to the board. If a CAN adapter that is not isolated is plugged into the same computer, the CAN isolator is bypassed (`decisions.md` 42 j; `stage4.md`). This is still OPEN. Study d11 recommends programming through an isolator off the board, and adding ESD protection (a TPD4E1U06 with 100 nF) at the header; these are recommendations, not decided or drawn (`board/HANDOVER.md`, study d11). Sipeed's own base board's USB-JTAG shares the same ground, so it does not answer this (`board/dual/circuit.py`, the OPEN note on the header). The dry run's interim rule: unplug the programmer's USB before plugging in a CAN adapter, or use an isolated adapter (`stage4.md`).
- Until our design is in the flash, whatever design a new module's flash holds (not known) may drive pins that the board's own chips also drive with no series resistor: the encoder lines, TRIP, MISO and MISO2. Two outputs then fight, so keep that time short (`stage4.md`, step 2).

**Not known:** whether the PLL (the clock multiplier) locks with apicula's settings, and whether the file works on a real chip (`GUIDE.md`, section 9).

## How do I talk to the board from a computer?

**Short answer:** over a CAN cable, through a USB-to-CAN adapter on the computer, using the Python tool in `host/`. None of this has been tried on a real board or a real adapter yet.

**The wire.** **CAN** is a two-wire cable network (CANH and CANL). The board has two identical 5-pin JST GH sockets, J7 and J8, wired pin to pin so the cable can run on to the next board: pin 1 +5V_F, 2 GND_F, 3 CANH, 4 CANL, 5 the stop wire (`board/dual/circuit.py`, block 7; the pin order is marked there as "no reference, design decision"). The cable must bring its own 5 V and ground on pins 1 and 2: they power the board's side of the link that faces the cable (the "far side"). The stop wire must be held high, from that same cable 5 V, or the motors will not run; a 3.3 V logic output is not sure to read as high (`circuit.py`, "THE STOP WIRE'S OWN PARTS"). A CAN bus needs a 120 ohm end-of-cable resistor at each end. On this board it is connected by fitting jumper J9 ("CAN END"), on the last board of the cable only; the computer's end must be terminated too, by the adapter or a resistor (whether a given adapter does this is not written down). In simulation a bus with one end resistor still works, and a bus with none does not: it takes 12 bit times to let go (`sim/18_can/README.md`, "What it shows"). An **isolator**, U45 (a chip that passes signals across a gap with no wire between its two sides), keeps the cable's ground, and so the computer's, apart from the battery's ground (`board/GUIDE.md`, sections 1 and 8).

**The messages.** The board uses **CAN FD** (CAN's newer form, which can carry longer messages and may switch to a faster rate for the data part). Its frames run at 1 Mbit/s throughout: it never asks for the faster rate (`fpga/dual/rtl/can_regs2.v` sets `tx_brs` to 0). Its CAN block is nevertheless set for a 2 Mbit/s fast rate (`fpga/can/can_fd.v`, lines 30 to 31), so an adapter on Linux would be set up with both rates (`board/reviews/ship-readiness-2026-12-10.md`). The adapter must speak CAN FD: the board's CAN block does not take classic CAN frames (`can_fd.v`, header). Each motor channel has 33 **registers**, numbered 16-bit values held in the FPGA (the board's programmable logic chip). Channel 1 listens on identifier `0x100` and channel 2 on `0x110`. A frame has three bytes: the register number (add `0x80` to write), then the value, high byte first. A read is answered on the identifier one higher (`host/README.md`). The FPGA's own file, `fpga/dual/rtl/can_regs2.v`, calls this protocol a PLACEHOLDER.

**The heartbeat.** The computer must write register 5 at least every 10 ms (200 PWM periods). The tool sends one every 2 ms from its own thread. If the writes stop, the board ramps the motor down and switches off by itself, and reports a lost link (status bit 4, `fault_link`), which must be cleared before the next run (`host/README.md`, "Using the library" and "The status word"). A desktop computer can stall the tool for longer than 10 ms; the stop is then safe, but a nuisance.

**The tool.** From `host/`, run `python3 -m motorctl --sim status` to try it against a simulated board. For hardware, use `--interface socketcan --bus can0` (SocketCAN is Linux's built-in CAN support). Commands cover status, raw register access, faults, motor identification, limits and timed runs (`host/motorctl/cli.py`).

**What is not known:**
- The real-adapter code was written from memory of `python-can`, which is not installed. Never run.
- The Linux command that sets the adapter's bit rates (`ip link ...`) is not written down, because it was never tried (`host/README.md`, "What is not tested").
- The board's CAN block has no recovery from "bus-off" (the state a CAN node enters after too many errors, in which it goes silent). A wrongly set adapter could leave the board deaf until it is reloaded (`fpga/can/can_fd.v` header; ship-readiness review).
- Talking to both channels on one bus at once has not been tested.
- Nothing is stored on the board, so every power-up needs `clear`, `load` and `limits` again, and the speed and position gains start at zero (ship-readiness review).
- `selftest` expects 36 to 60 V (`host/motorctl/controller.py`, `self_test`), so it fails at the 24 V used for bring-up (`board/reviews/ship-readiness-2026-12-10.md`).
- J14, the FPGA programming socket, is for loading the FPGA, not for talking to it. A programmer plugged into USB joins the computer's ground to the battery's negative (`board/GUIDE.md`, `decisions.md` 42 j).

## What does identify do and how long does it take?

**Identify** is the FPGA's own measurement of an unknown motor. You tell it one thing, a test current that is safe for that motor, and it works out the rest. It lives in `fpga/dual/rtl/identify.v`; the host starts it with `Channel.identify(test_current_a)` in `host/motorctl/controller.py` (line 371); it writes the test current to register 17, then 1 to register 16. **The motor turns**, so it must be free to spin.

What it measures, in order (`identify.v` header comment; `sim/16_identify/README.md`):

1. **Resistance.** A steady voltage pulls the rotor into line; the current is settled at the test current and at 3/4 of it. Resistance = voltage difference / current difference. Two points cancel the fixed voltage lost in **dead time** (the short pause when both switches in a leg are off).
2. **Inductance.** A voltage step between those two points; the area between the current's rise and its final value, divided by the size of the rise, gives L/R (the **time constant**, how quickly current builds in a winding). Since 2026-12-10 the step is made eight times, each slightly higher, and the eight are added up, so the converter's coarse steps average out (README finding 12).
3. **Current-loop gains** (kp, ki), set from R and L for a 1 kHz loop.
4. **Pole pairs and sensor direction**, by turning the field six electrical turns and counting encoder steps.
5. **Sensor offset**: the encoder reading when the rotor sits at electrical zero.
6. **Back-EMF constant** (volts made per unit of speed), from two speed points while spinning.

The host reads registers 21 to 29 and turns them into ohms, henries and volt-seconds (`host/motorctl/identify.py`). One copy serves both channels, one motor at a time; a start on the other channel while it is busy is refused with flag 4 (`fpga/dual/rtl/dual_top.v` lines 76 to 77; the older comment at line 33 still says "ignored", which the code no longer does).

**How long:** about **1.1 s** (`sim/16_identify/README.md` line 24; `board/GUIDE.md` "Identify"). The 1.1 s was 0.7 s before finding 12 added about 0.4 s (README finding 12). `run.py` does not time the run itself: it starts identify at 20 ms and asks for torque at 1.24 s (`sim/16_identify/run.py` line 51), and all five made-up motors had reported "done" with no complaint when their results were read at the end of the 1.28 s run (`T_END`, line 51; check at line 92). So each finished within about 1.2 s of starting; the exact time per motor is not printed or checked. The host waits up to 5 s before giving up (`timeout=5.0`).

**What is not known:**
- The time is from simulation only. `identify.v` says "Not run on a motor". Each step waits until readings settle, so the time varies with the motor; a real converter has noise (the simulated one has none), and the README expects longer averages will be needed, which would make it slower.
- The audit fixes for identify (timeouts, voltage limit; `board/HANDOVER.md` S2-03, S2-04, S3-09) sit on an unmerged branch, BR-ID. Their effect on the time is not checked.
- A geared or loaded motor, or an encoder other than 8192 counts, is not covered.

## How hot will it get, and do I need a heatsink?

**Short answer: yes, you need a heatsink. Without one, on the middle estimate, the board cannot hold the 30 A per channel it is meant to give all day. But no heatsink has been chosen yet, and every figure below is calculated, not measured.**

The figures come from lesson 23 (`sim/23_thermal_dual/README.md`) and are summarised in `board/GUIDE.md`, section 2, "Where the heat goes". The **junction** is the working silicon inside a MOSFET. The datasheet allows 175 °C (IPB027N10N5 p3), and the project's own limit is 125 °C.

All currents below are per channel, with both channels running at that current at the same time. "Gate drive as is" means the gate driver's reset settings: 1 A to switch a MOSFET on and 2 A to switch it off (DRV8353 datasheet pp60-61, as cited in the README). Today the FPGA never changes them.

**How much heat.** With both channels at 30 A the board makes about 34 W. At 60 A it makes about 95 W, of which 63 W is in the twelve MOSFETs (README section 1). The two gate drivers add 3.8 W whatever the current (1.92 W each, using the datasheet's maximum figures; 1.44 W each with typical ones). That is because they are fed from the battery and drop that whole voltage inside themselves (DRV8353 datasheet p70, equations 26 to 28; README section 2).

**Bare board** (no heatsink, no fan, still air at 40 °C). Both channels can hold about 23 A each at the same time, for as long as you like. Depending on the assumptions (how well the board's faces lose heat to the air, and how much of each copper layer is unbroken), the range is 14 to 30 A. At 30 A the middle estimate puts the hottest junction at 155 °C, which is over the limit (README section 4).

**With a heatsink** (a metal block pressed on the board's back through an insulating pad). The heatsink's **thermal resistance to the air** decides the result. That is the number of degrees it warms above the air for each watt it carries, so smaller is better. For all-day running in 40 °C air, gate drive as is, you need (README "What this asks of the layout", item e):

- 30 A: 2.2 °C/W or better.
- 60 A: 0.68 °C/W.
- 70 A: 0.48 °C/W.

The lesson gives only two reference points for what such numbers mean in hardware, and gives no source for them: about 2 °C/W for a plain plate in still air, and about 0.1 °C/W for a finned block with a fan (README section 3). So a plain plate may be enough for 30 A; for 60 A and 70 A the lesson does not say what kind of heatsink would do. At around 2 °C/W it is the board under each gate driver (kept under 114 °C so the driver's own over-temperature warning stays quiet, datasheet p16) that sets the limit, not the MOSFETs.

These are the MOSFETs' and gate drivers' limits only. Two other parts stop the board sooner, whatever the heatsink (README section 3 and "What it found" 4 and 5):

- the bus capacitors stay inside their all-day ripple rating only up to about 36 A of phase current (lesson 09's figures);
- the fuse is sure of only 83 A on a warm board, while two channels at 60 A at their corner speed draw about 95 A from the battery.

**If the gate drive is changed to 0.3 A**, as lesson 08 asks (to keep voltage spikes down), the switching edges get slower and the MOSFETs make more heat: 123 W instead of 95 W at 60 A. The heatsink figures then become 1.5, 0.46 and 0.31 °C/W. Worse, a motor held still at 70 A, starting with everything at 60 °C, would bring a MOSFET to 125 °C in 3 to 4 s on any heatsink (README section 5). The FPGA code to set 0.3 A (`fpga/dual/rtl/drv8353_cfg.v`) is written but not joined up. The setting still has to be decided with heat in view.

**What is not known**
- No heatsink, insulating pad, frame or screws are specified or in the BOM (`board/reviews/ship-readiness-2026-12-10.md`). The pad's 0.5 mm thickness at 3 W/m/K is an assumption, and so is the 25 µm plating in the vias (README section 3, "Where the figures come from"). The pad must also insulate the battery voltage, because the copper it presses on is at battery and phase voltage.
- The FPGA does not read the thermistors TH1 and TH2 (temperature sensors) yet. So nothing cuts the current back when the board gets hot (README "What it found" 2).
- Nothing has been measured on real hardware. The air temperature of 40 °C and every heat store are assumed too.

## What fuse do I need between the battery and the board?

**Take-away:** you need a second fuse, fitted at the battery's own terminals, off the board. The fuse on the board is only a backup. No part has been chosen for the battery fuse yet; the repository fixes only what it must be able to break.

**Why the board's own fuse is not enough.** F1 is a Bel Fuse 0ACH-K100: 100 A, 72 V DC, soldered in the battery's + lead (`board/dual/circuit.py` block 4, citing Bel p1 to p3; `board/GUIDE.md` section 5, "The fuse, F1"). Its *breaking capacity* (the largest fault current it can interrupt safely) is 1000 A DC (Bel p1). A battery that meets `board/features.md` (0.05 ohm or less, lead included) can push 60.3 V / 0.05 ohm = 1206 A or more into a short. That is over F1's 1000 A, so F1 might fail to clear it.

**What the battery fuse must do.** `REQUIRED_OFF_BOARD` in `board/dual/circuit.py` (line 1282) and `board/decisions.md` entry 41 b say: a fuse at the battery's terminals that can break the pack's own short-circuit current at 60 V DC, which is 1206 A or more for a pack that meets features.md. In practice: read your battery's short-circuit current from its maker; pick a DC-rated fuse whose breaking capacity is above it, rated for at least 60 V DC (the figure `REQUIRED_OFF_BOARD` gives; 60.3 V is the bus level at which the board's over-voltage trip switches the bridges off at rest, `circuit.py` block 4 and line 1278). The repository names no fuse part, so no datasheet for one has been read.

**Also required with it:** *pre-charge*, meaning the bus capacitors charge through 1 ohm or more before the main contact closes, for example an anti-spark plug (decisions 41 e). And a keyed plug (one that fits only the right way round), because a reversed battery destroys the board (`GUIDE.md` section 5; `circuit.py` block 4). The keyed plug is not in `REQUIRED_OFF_BOARD`.

**What is not known or not checked.**
- No current rating is set for the battery fuse. For reference, two channels at their worst case draw about 95 A, while F1 is sure of only about 83 A when warm (Bel p2 curve at 60 C, read by eye). How the two fuses should be matched (which one opens first) is not worked out.
- `board/reviews/ship-readiness-2026-12-10.md` (the item on the isolator switch and keyed plug) notes that neither is in `REQUIRED_OFF_BOARD`, and that no figures are given for them: for the switch, 63.1 V DC or more, 95 A continuous and a DC breaking current; for the plug, its current and keying.
- Nothing checks that a battery fuse is fitted. `board/dual/check.py` part 13, line [2], passes only because the requirement is written down in `REQUIRED_OFF_BOARD` and `features.md`; the end of part 13 then prints it as OPEN, "not checked by anything here". Part 9 prints the same short-circuit sum as OPEN.
- F1's copper is about 24 % of what Bel asks for (Bel p3; `board/reviews/footprints-2026-12-10.md` item 26), so F1 may run hot and open early.
- Nothing is built or measured.

## How do I bring up the first board without destroying it?

Follow the eight stages in `board/dual/BRINGUP.md` in order, and do not move on until a stage reads right. But the plan is **not yet safe to follow as written**. No board exists, so every expected figure comes from the design, not from a board (`BRINGUP.md`, line 9). A read-only dry run on 2026-12-10 found gaps or errors in every stage: wrong expected readings in some, missing stop rules or missing steps in others. None of its corrections has been put into `BRINGUP.md` yet (`board/reviews/bringup-dryrun/README.md`, one file per stage beside it).

**The stages** each add one thing:

1. Measure resistance with no power, to find shorts on the bus (the battery's voltage as it arrives on the board) and the rails (the supplies the board makes from the bus).
2. Apply 24 V from a bench supply set to a 300 mA current limit (the most current it will give), with no FPGA module fitted. On the bench, that limit is the only thing that limits a fault.
3. Check the stop line (a wire in the CAN cable; high means "run") with a meter. The watchdog (a timer the FPGA must keep restarting) cannot be shown working until the module is fitted; it is tested in stage 4.
4. Fit the module, with both gate drivers asleep (their ENABLE pin low) so every MOSFET stays off.
5. Check the gate drive, with no motor.
6. First current. The hardware trip (comparators that switch a bridge off without the FPGA) is proven at a lowered level, 10.8 A (8.3 to 13.4 A over tolerances), by soldering 1.5 kOhm across R43 and R92. The dry run says rows 6.5 to 6.8 cannot work as written, because the current-loop gains are 0 after reset (`stage6.md`).
7. Identify the motor.
8. Test the limits.

**Safety rules** (`BRINGUP.md`, Safety):
- The bus capacitors stay charged after the supply is off: through the board's own voltage dividers alone, 85 s to fall below 1 V from 24 V. Measure the bus, then discharge it through about 100 Ohm across the battery pads, then measure again.
- Nothing protects against a supply connected the wrong way round; it destroys the board. Check polarity with a meter first.
- Connect the supply with its output switched off. A stiff supply connected live, with half a metre of lead, rings the bus to 86 V, over the 80 V rating of the gate drivers and bulk capacitors (lesson 12, `sim/12_power_on/DUAL.md`).
- There is no brake resistor, and a bench supply cannot take current back, so a slowing or fast-spinning motor pumps up the bus. The over-voltage trip then acts at 58.2 to 63.1 V and the bus stays there.
- The scope's ground clip is mains earth: put it on board ground only, never on a motor pad or the cable side.
- Send `clear` before releasing the stop wire, or the bridge restarts at full effort (`board/reviews/audit-2026-12-10.md`, finding 0).
- The FPGA never writes the gate drivers' settings, so they run at reset values. `BRINGUP.md` puts the ceiling at about 30 A in a winding (not from the battery) on 50.4 V (lessons 02 and 08). The dry run says that figure is too high: it rounds 29.7 A up, ignores the bus rising while braking, and register 32 (the winding current limit) stays at its reset 70 A unless set down (`board/reviews/bringup-dryrun/stage8.md`).

**Blocking today:** no open-source tool or programmer has been chosen to load the FPGA. The host tool has never talked to a real CAN adapter. The board has no test points, so every probe point is a part's pad. Nothing prevents fitting the module turned half a turn; the dry run's reading of `circuit.py` is that this shorts both the 5 V and 3.3 V rails to ground, which an ohms check with the module fitted would find before power (`board/reviews/bringup-dryrun/stage4.md`; a derived reading, not tested).

**Not known:** the board's stray inductance (`BRINGUP.md` calls it the largest unknown; stage 6 first measures it), and whether the FPGA's clock generator (PLL) settings work, since they have never run on a real part.

## What is the most likely thing to go wrong on the first power-up?

**Short answer: a soldering fault, most likely a solder bridge between two neighbouring pins.** A solder bridge is a blob of solder joining two pins that should be separate. Nobody has measured this. No board has been built, and no file in the repository ranks first-power-up risks by how likely they are. This is a judgement from the reviews. (`board/HANDOVER.md` section 6.5 does pick out hazards "most likely to matter on a first board", but those are faults that go unnoticed in service, such as a slowly leaking short on the bus, not first-power-up faults.)

**Why a solder bridge.** The board has parts whose pins are very close together. The module sockets J12 and J13 have contacts 0.4 mm apart (Hirose DF40 datasheet p1). (The "module" is the plug-in Sipeed board that carries the FPGA, the programmable logic chip.) The DRV8353 gate drivers are 48-pin VQFN chips: leadless, with pads under the edge of the chip 0.5 mm apart (DRV8353 datasheet SLVSDY6A p4 for the package, and the RGZ0048L package outline, PDF page 94, for the 0.5 mm). For the assembly and inspection stage, the handover names two risks: solder bridges at fine-pitch pins, which the FMEA singles out (hazards H5, H10 to H12, H19 and H34), and a module plugged in half a turn round (`board/HANDOVER.md` section 5.8). An FMEA (failure modes and effects analysis) is a review that lists, part by part, what could fail and what would follow; this project's is `board/reviews/fmea-2026-12-10.md`.

**The worst single case is FMEA H34** (`board/reviews/fmea-2026-12-10.md`). On J13, pin 50 (MOD_3V3, the module's own 3.3 V) sits next to pin 52 (the board's 5 V). A bridge between them puts 5 V on the FPGA's I/O and auxiliary supplies, whose absolute maximum (the level above which the maker gives no promise the chip survives) is 3.75 V (Gowin DS1103 printed page 45, PDF page 55, table 3-3, GW5A-25). That destroys the module the first time it is fitted and powered (bring-up stage 4). Smoke at the module's regulator is a guess, not shown. The verifier called it "one likely assembly defect", and found that no meter check in today's `board/dual/BRINGUP.md` would catch it first. Stage 1 does already ask for a look under a magnifier for bridges on the module sockets (`board/dual/BRINGUP.md` lines 141 to 144), but a bridge hidden under the socket or a bent contact inside it may not be visible. The fix the verifier proposes is two meter checks: with no power and no module, J14 pin 1 (MOD_3V3) to the 5 V rail and to ground should show no path; and with power on and no module, J14 pin 1 should read about 0 V. `board/reviews/fmea-responses-2026-12-10.md` (H34) writes these up as rows 1.15 and 2.15. Neither has been added to `BRINGUP.md` yet.

**What the current limit does and does not protect.** Stage 2 powers the board from a 24 V bench supply limited to 300 mA, with no module fitted (`board/dual/BRINGUP.md`, settings table). A short from a supply rail to ground would hit that limit rather than burn anything. But the limit caps current, not voltage, so it does not protect a pin from too high a voltage:
- FMEA H5: on the DRV8353, pin 43 (VIN, on the bus) sits next to pin 44 (VCC, rated 14 V; SLVSDY6A p10). A bridge puts 24 V on VCC at stage 2. The verifier notes that 300 mA is the only protection there, and that a pin overstressed but not yet shorted would pass the stage-2 checks.
- A 5 V rail that runs high would damage the 3.3 V regulator (6 V absolute maximum, TLV62569 p3) before the stage-2 method notices it (`board/reviews/bringup-dryrun/stage2.md`, gap G1).
- H34 does nothing visible at stage 2, because the module is not fitted. The damage comes at stage 4, behind a 1250 mA limit.

**Other things likely to stop progress (they block work, but should not damage anything):**
- No open-source program has been chosen to load the FPGA's design, and there is no programmer, so stage 4 cannot be done yet (`fpga/dual/README.md` section 4; `board/dual/BRINGUP.md`, "What stands in the way today").
- The FPGA's clock multiplier (its PLL, phase-locked loop) may not lock with the open tools' settings, and nothing shows that it will (`fpga/dual/README.md`, "The PLL").
- The written bring-up steps have known errors. The dry runs in `board/reviews/bringup-dryrun/` list them, and none of the fixes has been applied (`board/reviews/bringup-dryrun/README.md`). One of them: stage 4 has no check that the module is not fitted half a turn round. By the dry run's own reading of `circuit.py`, which no one has checked, that would short the 5 V and 3.3 V rails to ground (`board/reviews/bringup-dryrun/stage4.md`).

**Not the same question:** the step most likely to *destroy* the first board is the first time current flows (stage 6), not the first power-up (`board/dual/BRINGUP.md`, "Why scaled"; `board/HANDOVER.md` section 5.10, "Risks").

## Which parts are hard to buy, and what are the alternatives?

Short answer: one part, the FPGA module, is a real supply risk with no easy replacement. Three more (the gate driver, the bulk capacitor and the fuse) are short and have alternates that each carry a cost. A few others are thin but can be had. These findings come from a stock check of distributor and maker web pages on 2026-12-10. The summary is `board/reviews/bringup-dryrun/README.md`; the detail is in `stock-tang25k.md`, `stock-drv8353.md`, `stock-bulkcap.md`, `stock-power.md` and `stock-analog.md` in the same folder. DigiKey, Mouser, Farnell/Newark and Arrow often blocked the automated reading, so a missing figure means "not read", and "0" counts only the sellers that could be read. `board/dual/BOM.md` has not been updated with any of this yet.

**Sipeed Tang Primer 25K (the FPGA module): the real risk.** An FPGA is a programmable chip; here it runs the motor control. No seller that could be read had the module in stock. DigiKey marks SparkFun's kit (the module on a base board) "Obsolete"; that is SparkFun's kit, not Sipeed's own module. Several other shops have stopped selling it. Sipeed's own page gives no end-of-life notice, but its AliExpress shop could not be read, so whether Sipeed still sells it is not known. No other Sipeed module with the same socket was found. Putting the Gowin chip straight onto the board (`gowin_ds1103e.pdf` p3) would be a large redesign (`stock-tang25k.md`). The module's socket itself (Hirose DF40C-60DS-0.4V(51)) is easy to get.

**DRV8353RSRGZR (the gate driver, the chip that switches the MOSFETs).** TI lists it as active, but no seller that could be read had any. The closest swap is the DRV8350RSRGZR. It uses the same footprint and the same pin numbers for everything this board connects, but needs three changes: VREF (pin 26) taken off 3.3 V and left open or grounded, the capacitor on VREF (CVREF) removed, and register 6 dropped from `fpga/dual/rtl/drv8353_cfg.v`, because on the DRV8350 it is "Reserved" (DRV8350 datasheet p5 and register map p56, as quoted in `stock-drv8353.md`). Its stock is also thin: 1 at LCSC. The 40-pin DRV8353SRTAT is in stock (199 at LCSC) but would need a new footprint, new pin numbers and fresh layout around both drivers.

**Panasonic EEHZS1K101UP (the bulk capacitor, which smooths the battery supply).** No seller that could be read listed any. The alternative is TDK B40910A0117M000: 1,450 in stock at DigiKey UK, and it fits the same pads (TDK datasheet p4). It tolerates less over-voltage (92 V against 100 V, TDK p3), and its ripple rating at 40 kHz has not been read. (Ripple current is the alternating current the bridge pulls in and out of the capacitors each switching cycle; it heats them.) The lessons that use those figures must be redone before the owner decides: 09 for ripple, and 04 and 12 for the surge rating (`stock-bulkcap.md`, "What would change").

**Bel 0ACH-K100-TE (the fuse).** 988 at DigiKey and none at the other sellers read. Bel lists it as active, but links a change notice (F260006) that was not read. Possible alternatives are Eaton 1245HC100-RTR (same body size, 11,806 at DigiKey, but its datasheet could not be read, so its pads are not checked) and Schurter UHP 3-139-132 (new footprint, about 2.5 times the heat, from 0.74 mΩ against 0.29 mΩ cold) (`stock-power.md`).

**Smaller gaps.** The shunts (CSS2H-2512R-L500F, the low-value resistors that measure current) are stocked only at DigiKey (1,319, enough for 100 boards), and no alternative has been checked against a datasheet. LCSC's own shelf had only 10 ADS7038 converters and no LM5164 regulators, but LCSC's third-party "Other Suppliers" offer both in thousands at 1 to 3 weeks' wait (`stock-analog.md`). Same-pin fallbacks are ADS7038HIRTER (same datasheet and pin table; it converts faster, so the FPGA timing needs a check) and LM5164DDARG4 (stock not read). The BOM's LCSC code for the SMBJ58A surge diode (C5364240) now points to a 78L12 regulator, so order Vishay SMBJ58A-E3/52 instead (9,936 at DigiKey).

**Not known:** most prices at 5 and 100 boards, stock at the blocked sellers, whether Sipeed still makes the module, and the contents of Bel's change notice.

## How much does one board cost, and five?

**Short answer: the parts for one two-channel board cost about $224. Nobody has priced the bare board or its assembly. So there is no full figure yet, for one board or for five.**

Three costs make up a finished board. The **bare board** is the printed circuit board with no parts on it. **Assembly** is a maker soldering the parts on. The **parts** are bought from a seller such as LCSC, the shop that JLCPCB (a board maker) assembles from.

**The parts.** From `board/dual/BOM.md` ("Cost"). The list and its sums are made by `board/dual/bom.py`. (BOM, bill of materials, is the shopping list of parts.)

| Boards | Each board | Whole run |
|---:|---:|---:|
| 1 | $224.26 | $224.26 |
| 10 | $216.02 | $2,160.22 |
| 100 | $193.79 | $19,378.62 |

The FPGA module (Sipeed Tang Primer 25K) is $25.53 of each. There is no row for five boards. Five falls between the 1 and 10 rows, so the parts come to roughly $1,080 to $1,120. That range is my own interpolation (5 x $216.02 and 5 x $224.26). `bom.py` does not compute it.

**What weakens the parts figure** (`BOM.md`, "How far to trust the prices" and "Cost"; `board/HANDOVER.md`, section 1, "Bill of materials"):
- $36.30 of each board is a guess. Nearly all of it ($36.00) is the twelve bulk capacitors, for which no seller was found. The rest is the pin headers and a shorting link.
- $39.51 comes from web-search summaries, not from a seller's own page.
- The LCSC prices were read on 2026-11-29, 11-30 and 12-06. They cannot be read again on this machine, because the price scripts need Selenium and geckodriver, which it no longer has.
- A later reading (`stock-analog.md`, cited in `HANDOVER.md` line 575) found the ADS7038 converter at $11.53 at LCSC, against $6.04 in the parts list: $21.96 more per board for the four. `BOM.md` does not include this yet. The handover names ADS7038HIRTER as a drop-in with the same pins.
- At one board, sellers' minimum order sizes add $52.82 of left-over parts. This is not in the totals.

**The bare board and assembly.** These are not priced for this board: `BOM.md`, "What is not covered" (it also leaves out shipping, duty and spares). The only quote study, `docs/research/price-estimate.md`, is for the older one-channel board (180 x 150 mm, 4 layers), as it stood on 2026-12-06. For five of those boards at JLCPCB it found bare boards $127.13, assembly $303.65 (worked out from JLCPCB's fee table, not a quote), parts $1,159.79 and shipping about $35: about $1,626 in all, $325 a board. PCBWay came to about $1,926, with its assembly figure read on 2026-11-30 and not since. Most fees are the same for 5 boards as for 100, so small runs cost a lot per board.

Why that figure does not carry straight over:
- The two-channel board is 191 x 121 mm, four layers (`board/dual/LAYOUT.md` line 34). That is about 14 % less area than the old board.
- The proposed fabrication spec (study d12, summarised in `HANDOVER.md` line 720) asks for 2 oz outer copper and filled, capped vias. In the old study, 2 oz outer copper would have added $42.10 to the five bare boards at JLCPCB. ("2 oz" is copper 70 um thick, twice the usual 35 um.)
- JLCPCB's assembly charge was mostly $1.53 for each kind of part (133 kinds on the old board). The two-channel BOM has 99 lines, but the number of kinds JLCPCB would load has not been counted.

**Rough guide, not a quote:** my own guess, from no file, is that five assembled two-channel boards would cost $1,600 to $2,000 or more, about $330 to $400 each.

**Not known:** a real quote for this board; whether the bulk capacitors and the FPGA module can be bought at all (the module is listed as retired by two shops); stock of the gate drivers, converters, shunts and fuse, which LCSC showed as zero when read (`BOM.md`, dearest-lines table); duty, stencil and spares.

Nothing can be ordered until the owner has reviewed the board (CLAUDE.md, "always").

## What must I decide before the board can be ordered?

**Take-away:** the decisions that change copper or parts must come before the order, because a board once made cannot take a new part. Choices that live in FPGA code (the logic loaded into the chip after the board arrives) can wait for the order, but several of them must still be settled before a motor turns. `board/HANDOVER.md` section 4 lists about thirty questions; these are the ones that change the board or the order.

**1. Which proposed new parts go on.** `board/reviews/fmea-responses-2026-12-10.md` holds 51 proposals. 18 are marked priority "before-first-power"; 15 of those change the circuit (10 circuit only, 5 circuit and FPGA), one is a layout rule and two are bring-up tests. (FMEA, failure-mode and effects analysis, means listing how each part can fail and what follows.) None is applied; each is a proposal for you to accept or refuse. Whatever you accept has to go into the schematic and the layout before the layout is finished (HANDOVER 1.3, "Added after"). One example from that file: a 47 kΩ gate-to-source resistor at each of the 12 MOSFETs, so a gate whose driver connection breaks turns itself off (hazard H4, marked "OWNER OPTION"; HANDOVER register row S2-16).

The priority label says when a change is needed in testing, not when it must be on the board. Six more proposals that change the circuit are marked "before-first-motor" and three "before-full-power" (counted from the Kind and Priority lines of the same file). Any of those you want must also be on this board, or wait for a second one.

Two scratch studies propose further parts (HANDOVER 1.4): an AND gate per channel taking SYS_OK, the stop line's signal, into the trip gates (study d10), and static-protection chips, an ESD2CAN24 on the stop wire and a TPD4E1U06 at the programming header (study d11).

**2. The small circuit choices in HANDOVER 4.D.** Examples: putting back two 22 µF capacitors on the 5 V rail (D1), test points, of which none are drawn (D9). In 4.B, item B2 asks whether to raise the trip resistor (the over-current comparator's threshold, 18.7 kΩ to 20.5 kΩ) or lower the FPGA's current limit, register 32; only the first changes a part.

**3. Whether to protect against the worst faults.** A MOSFET that fails short while the motor turns (A7) has no answer on the board as drawn: the only board-side option, a phase-disconnect switch, is not sized. A part across the bus that fails to a resistance rather than a dead short (A8) is never seen today, because nothing measures battery current. A8 does have options: a battery-current reading (about six parts), open-mode ceramics that crack open rather than short, a layout rule keeping bus ceramics away from holes and edges, or a cut-off off the board. Accepting either risk is a valid choice, but it must be written down.

**4. Parts you can actually buy (4.E).** The Tang Primer 25K module is listed as retired by two sellers (SparkFun and Core Electronics); DigiKey's pages disagree and Sipeed's own shop has not been read (E1). No seller was found for the bulk capacitors (the large capacitors that smooth the battery supply), Panasonic EEHZS1K101UP, in four searches on 2026-12-10 (E2). Five other parts showed no stock at LCSC on 2026-11-29: three chips (the DRV8353 gate driver, ADS7038 converter, LM5164 regulator), the shunt resistor and the on-board fuse (E3). Other sellers were mostly not read.

**5. The fabrication spec.** Study d12 proposes 2 oz outer and 1 oz inner copper, ENIG finish (a gold surface finish), filled and capped vias in pads, and JLCPCB as the reference maker. Two questions to the maker about vias come first.

**6. Your own review and sign-off.** This is an **always** rule in CLAUDE.md: nothing is sent for fabrication without your own review. The sign-off is written in `board/decisions.md` in your own words (HANDOVER 5.6).

**Off the board, but ordered at the same time (HANDOVER 5.7, 4.A):** a battery fuse able to break at least 1206 A (the current a battery meeting `features.md` can give into a short), pre-charge (filling the capacitors slowly through a resistor before connecting), the isolator switch and plug, the heatsink and the programmer. None of these is chosen; studies d02 and d03 recommend a fuse and a pre-charge method. The wire size is drawn as 6 mm², good for 54 A (`decisions.md` 42 g), but A2 asks whether to keep it or go to 10 or 16 mm², which changes the pads.

**What is not known.** The d-studies are in `/tmp/claude-1000/s/375823816851/scratchpad/studies/`, which a reboot can clear. The handover was written without running any check. The layout is not finished, and `make check` has not been run on today's files. The counts of FMEA proposals above were made by reading the file's labels, not by checking each proposal.

## How do I know the simulations are right?

**What to take away:** you can't be certain. What you have is a set of cross-checks. Each one makes a mistake less likely, and none of them replaces measuring a board. No board has been built yet (`board/dual/BRINGUP.md`, line 9). Agreement between two methods can also be a coincidence: one of today's reviews found exactly that (point 1 below).

**1. Each figure is worked out twice.** Each lesson in `sim/` works a figure out once by hand, from the datasheet, and once by simulation. Lessons 01 to 13 and 17 to 20 simulate in ngspice (an open-source circuit simulator); the others use a model written in Python or run the FPGA's own code (`board/GUIDE.md`, section 12). A script fails if the two differ by more than a stated **tolerance**, meaning the allowed gap as a fraction of the hand figure (`sim/17_supplies/run.py`, lines 100 to 101). For a mistake to pass, it would have to appear in both methods, or the tolerance would have to be wide enough to hide it.

That does happen. Lesson 17 works out how far the 5 V supply dips when both encoder cables are shorted at once. One run gave 61 mV by hand and 62 mV simulated, within its 40 % tolerance. The claims review then showed the agreement is a coincidence: the hand sum keeps the regulator's loop bandwidth fixed at TI's 49.4 kHz, but in the model that bandwidth falls as more capacitance is added (`board/reviews/claims-2026-12-10.md`, finding 6; `sim/17_supplies/run.py`, lines 148, 168 and 537). Worse, two extra capacitors on that rail had been taken out because this wrong hand sum disagreed with the simulation. The hand sum in `run.py` (line 537) still uses the fixed figure, and the capacitors have not been put back; putting them back is listed as the owner's decision (`board/HANDOVER.md`, row S3-08 and decision D1).

**2. Some checks are against ratings, not just against a second method.** Lesson 17 compares each part with what its datasheet allows. That is how it caught a 12 V coil that would **saturate** (stop acting as a coil) at the regulator chip's own current limit, 1.75 A at most, where TI asks for a coil that saturates "well above" the limit (TI LM5164 datasheet, page 18, as cited in `sim/17_supplies/README.md`). It was replaced by one rated 2.6 A. That 2.6 A is the maker's typical figure; no minimum is given.

**3. The checks are tested too.** Some scripts plant a fault on purpose and require the check to catch it: lesson 17 puts the old coil through the same test and passes only if it is refused (`sim/17_supplies/run.py`, line 438), and `board/dual/layoutplanted.py` plants a too-close track for the layout check.

**4. Independent reviews.** Reviewers re-derived 478 hand figures without seeing the lessons' working, and judged 55 of the lessons' figures wrong (`board/reviews/hand-calcs-2026-12-10.md`, line 5). The claims review found 6 checks that cannot fail and 5 tolerances wide enough to hide an error (`board/GUIDE.md`, section 12, counted from that review's headings).

**5. Each lesson says what it leaves out,** under "What this does not cover". Read that section before trusting a result.

**What is not known:**
- `make check`, the command that reruns every check, does not pass. `board/dual/check.py` last gave 85 PASS, 6 FAIL and 11 OPEN, in a run from 14:48 to 14:55 on 2026-12-10 (`board/STATUS.md`, "Checked by" row). Nothing has been rerun since the machine crashed at 15:08, and I did not rerun anything for this answer.
- Of the 104 faults the reviews found, 55 are not fixed and 18 are fixed in the main copy. Another 19 are fixed only on side branches that have never been rerun, and 12 are assigned but unfinished (`board/HANDOVER.md`, section 2).
- Some models rest on assumptions. TI publishes no regulator model that ngspice can read, so lesson 17 builds its own: each piece follows one sentence or table row of the datasheet, but the insides of the 5 V and 3.3 V chips' error amplifiers are in no datasheet and are set to match TI's measured bandwidth or scope picture (`sim/17_supplies/README.md`, "How it is simulated"). The FPGA module's current draw is an **allowance**, an assumed figure, because no maker publishes it (`board/dual/check.py`, line 17).
- No simulation covers the layout's stray effects, real heat, or the FPGA running on the real chip. Only bring-up on a real board (`board/dual/BRINGUP.md`) can settle those.

## What does make check do, and why does it fail today?

**What it does.** `make check` is one target in the `Makefile` (a file of named shell recipes). It runs the project's Python check scripts one after another. Each script prints PASS and FAIL lines and exits with an error if any line fails. Most lines end in `|| exit 1`; the FPGA test loop and `fpga/dual/build.py` instead read the exit code and stop on anything but 0. Either way, **the run stops at the first script that fails** and nothing after it runs (`Makefile`, lines 2 to 25; `board/HANDOVER.md`, 7.1). The order is:

1. every lesson, `sim/*/run.py` (`sim/baseline_vesc6/run.py` comes last in this loop, because digits sort before letters), then the lessons redone for this board, `sim/*/dual.py`;
2. the FPGA tests in `fpga/dual/tests/test_*.py`, run in Verilator (an open-source simulator for the FPGA code). Exit code 2 means "not run" (a tool is missing), and the Makefile counts that as a failure: "Not run is not a pass";
3. `board/dual/bom.py` (each part's rating against the voltage and current on its net); three more FPGA checks, `fpga/dual/test_motion.py`, `test_cst.py` and `test_mul_dsp.py`; then `fpga/dual/build.py`, which places and routes the FPGA design and checks its timing (about five minutes; missing tools count as a failure here too);
4. `sim/16_identify/quantization.py`, `docs/reference/*/verify.py`, the board checks `board/*/check.py` (ERC, the electrical rule check for wiring mistakes; the layout checks; DRC, the design rule check for clearances), `board/*/budget.py`, `docs/research/*.py`, the router tests (`tools/router/test_negotiate.py`, `cases.py`), and last the planted-fault tests that prove the checks can fail (`board/channel/planted_sums.py`, `board/channel/test_audit.py`, `board/*/planted.py`, about twelve minutes) (`Makefile`; `board/GUIDE.md`, "Checks of the circuit, the layout and the FPGA code").

**Why it fails today.** Several scripts fail, and the first one stops the run. In Makefile order:

- `sim/baseline_vesc6/run.py` failed on 2026-12-09: four DRC counts no longer matched the recorded ones. The likely cause is the move to Arch's KiCad that day; nobody looked for it. If it still fails, the run stops here, before any `dual.py`, FPGA test or board check (`board/decisions.md`, "`make check` on 2026-12-09", about line 1012).
- `fpga/dual/tests/test_can_regs2.py` **fails on purpose**: when two reads of one channel are sent back to back, the second reply overwrites the first. It stays failing until the Verilog is changed or the owner decides the host must wait (its docstring, lines 27 to 30). So the run stops here at the latest, and never reaches `bom.py`, `build.py` or the board checks.
- `docs/reference/vesc6_mkvi_manual/verify.py` failed on 2026-12-09 because Trampa's manual PDF is not on this machine, and fetching it needs the owner's word (`board/decisions.md`, same section).
- `board/channel/check.py` (the older single-channel board, left unrouted: 105 connections) failed 10 lines on 2026-12-09 (`board/HANDOVER.md`, 1.2). It sorts before `board/dual/check.py`. Its `test_audit.py` and `planted.py` failed too (`board/decisions.md`, same section).
- `board/dual/check.py` alone, run from 14:48 to 14:55 on 2026-12-10, gave 85 PASS, 6 FAIL, 11 OPEN (an OPEN line is a known shortfall written down for the owner to decide; it is never counted as a pass). Four fails were new checks from decision 42; two are the unfinished layout (`board/STATUS.md`, "Checked by" row).
- Lessons 21 and 22 are still on branches and fail on purpose (8 and 7 deliberate failures). Once merged, the `sim/*/run.py` loop picks them up by folder name and they will stop the run (`board/HANDOVER.md`, 3.2 and 3.3).

**What is not known.** No full `make check` log from 2026-12-10 exists. Nothing was rerun after the machine crashed at 15:08, and `circuit.py` was last written at 15:03, after the 14:48 run (`board/HANDOVER.md`, 1.2), so every count above may be out of date. Whether `fpga/dual/tests/test_can_fd.py` also fails today was not checked (`board/HANDOVER.md`, 7.1).

## What did the reviews on 2026-12-10 find that worries you most?

**The short answer:** the stop line does cut the motor drive when it is pulled. What worries me is what happens when the stop is *released*: the motor can restart by itself. Behind that are faults that nothing on the board would notice. None of the fixes for these is in the files yet.

**1. A released stop can restart the motor by itself.** The stop line is the hardware path that switches off the gate drivers (the chips that turn the power transistors on and off) when the stop button opens or the watchdog trips. The watchdog is a timer that stops the board if the FPGA goes quiet. The FPGA is the chip that runs the motor control. The bridge is the six power transistors (MOSFETs) that drive each motor.

The stop line's signal is called `SYS_OK`. Since 2026-12-10 the schematic takes it to the FPGA module through a 1 kohm resistor, R158, to socket pin J1-18, ball G8 (`board/dual/circuit.py`, `BOARD_PINS` and the R158 line). But the FPGA code does not read it yet: there is no `sys_ok` port in `fpga/dual/rtl` (`circuit.py` `FPGA_MUST`, entry `sys_ok`; `fpga/dual/INTEGRATION-TODO.md`). So while the stop is pulled, the FPGA still thinks it is running, and its control loop winds up to its limit against a current that reads zero. If the host keeps sending "run" and heartbeats and the stop is then released, the gate driver wakes within about 1 ms by itself (DRV8353 datasheet SLVSDY6A, sleep mode, p53) and the bridge restarts at the loop's voltage limit, about 29 V on a 50.4 V battery, with no new command. The 80 A hardware current trip should still cut it, so the reviewers expect a lurch and a trip-level current pulse on each release, not certain MOSFET failure. Source: `board/reviews/audit-2026-12-10.md`, finding 0 (worked out by reading the code, not simulated).

A second problem will appear when the FPGA side is added. The pin-setup script gives every FPGA input a pull-up resistor inside the chip (`fpga/dual/make_cst.py`, docstring lines 29-33 and the code at line 105). Once a `sys_ok` input exists it will get that pull-up too. Then one broken resistor (R158) or one bad socket contact would make the FPGA always read "may run", and the fix for the restart problem would be quietly defeated (`board/reviews/fmea-2026-12-10.md`, H23). The proposed answer is a pull-down on that pin instead.

This worries me most because the stop is the part a newcomer will trust most.

**2. Faults the board can neither clear nor see.** The FMEA (failure modes and effects analysis) is a review that asks what happens when one part fails. It lists 40 hazards (H0 to H39).
- **H1:** one MOSFET shorts while the motor is still turning (for example a vehicle coasting). The motor then drives current round the windings through the short and the other transistors' built-in diodes: about 182 A peak at speed by the reviewer's hand sum. A second reviewer's circuit simulation put it higher, 251 A peak at 10,000 rpm (`board/reviews/fmea-responses-2026-12-10.md`, the H1 entry). The trip and the driver cannot stop it, because the gates are already off. None of this current passes through the fuse, and there is no switch that can open a phase.
- **H0 and H37:** a "soft" short across the supply, meaning a part that fails to a resistance of a few ohms rather than a dead short, can burn hundreds of watts to kilowatts without blowing the 100 A fuse. The fuse only promises to open at 350 % within 10 s (Bel 0ACH datasheet, p1). Nothing on the board measures the battery current. Causes include a cracked ceramic capacitor (MLCC), a worn-out bulk capacitor, the surge diode, or a regulator or gate driver failing inside. The FMEA reviewer could not confirm from any maker's datasheet that a cracked MLCC fails as a lasting resistance. That point is unverified.

**What is not known.** `board/reviews/fmea-responses-2026-12-10.md` proposes 51 changes, and says none has been applied. A second reviewer gave 16 verdicts on them and judged 7 not sound as drafted (`board/HANDOVER.md`, "Where this stands"). Nothing has been re-run since the machine crashed at 15:08, so every check count may be out of date (`board/HANDOVER.md`, header and section 1.2). None of this has met hardware.

## How is this different from a VESC 6?

**Take-away:** the VESC 6 MkVI is the inspiration for the feature set, not the design being copied. This board drives two motors instead of one, runs its control in an FPGA instead of a microcontroller, and leaves out much of the VESC's extra connectivity. It is also unbuilt; the VESC is a product.

**What stayed the same.** The power-stage pattern follows the community VESC 6: a TI DRV83xx gate driver (the VESC 6 Mk5 has a DRV8301, `docs/reference/vesc6/README.md`; this board a DRV8353RS, `board/GUIDE.md` section 1), three 0.5 mΩ shunts in the motor wires (Mk5: same README, section on current sensing; this board: `board/GUIDE.md` section 1), voltage sensing on all three phases, and the MkVI's switchable current and phase filters. The last two were kept by the owner on 2026-12-09 (`board/features.md`, "Changed on 2026-12-09: the board is cut down"; `sim/baseline_vesc6/mkvi-features.md`, rows 1 to 3).

**What is different:**

- **Two channels on one board.** A channel is everything one motor needs. Both share one battery input, one set of supplies, one CAN link and one watchdog (`board/GUIDE.md`, section 1).
- **An FPGA, not a microcontroller.** An FPGA is a chip whose logic is set by a file loaded at power-up, so both motors' control loops run side by side in hardware. It sits on a plug-in Sipeed Tang Primer 25K module (`fpga/dual/README.md`). The VESC runs Vedder's firmware on a microcontroller (`sim/baseline_vesc6/mkvi-features.md`).
- **A separate hardware overcurrent and over-voltage trip** (comparators and a latch that switch the bridge off without the FPGA). The VESC 6 Mk5 has no separate overcurrent circuit; it relies on what is inside its DRV8301 (`docs/reference/vesc6/README.md`, section 8). The owner chose to keep the separate trip on 2026-12-09 (`board/features.md`, "Read for the overcurrent trip"). This board also has an external watchdog and a stop line in the CAN cable (`board/GUIDE.md`, sections 1, 5 and 7).
- **Cut by the owner on 2026-12-09** (`board/features.md`, cut table and the "Gone" paragraph under "The wires between this board and the FPGA"): the on-board USB, the motion sensor, the electronic power switch (and with it sleep and self-switch-off), the brake resistor, and the 16 spare FPGA pins of the expansion header, which is where the second serial port, the general-purpose connector and the radio-control input would have gone (`board/features.md`, MkVI rows 6, 7, 8).
- **Left off, but not yet decided by the owner:** the Hall sensor port and the switchable 3.3/5 V sensor supply. `board/features.md` lists both as "Not decided, and not cut". The two-channel schematic leaves them out as Claude's choice, for the owner to confirm (`board/decisions.md`, 36 i: one encoder port per channel, no Hall port, sensor supply fixed at 5 V).
- **Control comes only over CAN FD** (a faster form of CAN) from a host using the `motorctl` library (`host/README.md`).

**Ratings are not comparable yet.** Trampa quotes 80 A continuous up to 60 V for the MkVI (product page, as logged in `sim/baseline_vesc6/mkvi-features.md` row 14). Here one channel reaches 76 A briefly in simulation with the rotor held still (`sim/15_limits/README.md`). Held current is limited to about 35 A per channel by the bulk capacitors (`sim/09_bus_capacitors/DUAL.md`), and to about 23 A per channel by heat on a bare board in still air at 40 °C (`sim/23_thermal_dual/README.md`); both with the two channels running. A heatsink would raise the heat limit; none is chosen. These figures are worked out, not measured.

**Not known:** how it behaves on a bench. Nothing is built, the layout is unfinished, the FPGA file has never been loaded into a module, and `make check` does not pass today (`board/GUIDE.md`, section 12).

## Can both motors run at full current at once?

**Short answer: no, not for long.** The two bridges (the six power switches, MOSFETs, that drive each motor) can carry it; other parts of the board cannot; and nothing in the FPGA stops it yet.

"Full current" here means the FPGA's limit after reset, 70 A per channel (register 32: `fpga/dual/rtl/can_regs2.v` line 88 sets it, `fpga/dual/rtl/channel_core.v` line 222 applies it), or the 76 A the bridge reaches with typical parts and a cool motor (`board/features.md`, row "Largest phase current held", which says to rely on 70 A once part tolerances are counted). The owner's target is 30 A all day and 60 A for a few seconds (`board/features.md`, answer of 2026-11-25).

What stops both holding it together, lowest limit first:

- **Heat, about 23 A.** Bare, in still air at 40 °C, the board holds only about 23 A in each channel with both running (14 to 30 A over the range of things assumed). For 30 A in both all day a heatsink of 2.2 °C/W or better is needed; for 70 A in both, 0.48 °C/W. None is chosen (`sim/23_thermal_dual/README.md`, opening list and the bare-board table). (*Heatsink*: a metal block pressed on the board's back; *°C/W*: degrees of warming per watt of heat, so lower is better.)
- **Bulk capacitors, about 35 A.** These are the twelve cans (Panasonic EEHZS1K101UP) that hold up the battery voltage on the board. Both channels' PWM counters (the FPGA counters that time each switching pulse) run in step, so their *ripple current* (the pulsing current the cans supply at each switching edge, which heats them) adds in full. Each can is rated 2.98 A: 3.5 A at 100 kHz times 0.85 for the 30 to 50 kHz range (Panasonic `docs/datasheets/panasonic_zsu.pdf` p2, ripple table and frequency correction table). They carry 2.47 A each at 30 A in both, 4.94 A at 60 A, 6.25 A at 76 A. That allows about 35 A in both, all day; above it, seconds, and nothing read says how many (`sim/09_bus_capacitors/DUAL.md`; `board/HANDOVER.md` 6.4 a).
- **Wires, pads and fuse, about 54 A.** Motor and battery pads take 6 mm² wire, rated 54 A (Stäubli catalogue p11; the rating's conditions were not read). The battery pads must carry 61.7 A (one channel at 60 A, one at 30 A) up to about 95 A (both channels at their worst-case operating point). The on-board 100 A fuse is sure of only 83 A when warm (60 °C). The 95 A is worked by hand (2 × 47 A), not simulated (`board/HANDOVER.md` 6.4 b).
- **Frame temperature.** Every heat figure assumes the robot frame the board sits on. 76 A held keeps the MOSFETs under 125 °C only on a frame under 60 °C; 70 A needs it under 69 °C. Both channels at 76 A put about 105 W into the frame, 69 W at 60 A (`board/HANDOVER.md` B3).

**What enforces these today: nothing.** The FPGA allows 70 A in each channel with no time limit and reads no temperature (`board/HANDOVER.md` item 4 of "Where this stands", and B1). Proposed fixes, all waiting on the owner:

- a fold-back (an automatic cut in allowed current) to 66 A summed across both motors (33 A each), with a budget that allows 60 A in both for 2 s (study d04, planned in w04; w04 says it probably does not fit in the FPGA as it stands);
- starting one channel's PWM counter a quarter period late, which cuts can ripple by about four fifths (half a period does nothing; some files still say half, see `board/HANDOVER.md` B1 option 3);
- reading the thermistors (temperature sensors), which reach a converter but are not yet asked for (B3).

Until then, bring-up stage 8 (`board/HANDOVER.md` 5.12) raises current in steps and stops at the first limit reached; about 35 A across both motors (row 8.4) is one of them.

**Not known:** the real frame temperature or heatsink, how long any current above the continuous figure may last, and whether the capacitor part can be bought (no stock seen, `board/HANDOVER.md` E2). Nothing is measured on hardware; every figure above is simulated or worked by hand.

## What happens at very high speed?

**Short answer:** above a certain speed the motor makes more voltage than the battery, and the board has no brake resistor to soak up the excess. The FPGA is meant to stop the motor going that fast, but that limit is not written yet.

**Back-EMF** is the voltage a turning motor makes by itself, like a generator. It grows with speed. **Base speed** is the speed at which back-EMF uses up all the voltage the battery can apply.

**Going past base speed: field weakening.** The FPGA can push current against the motor's magnets (negative d current), which lowers the motor's voltage so it can spin faster. Register 6, bits 15:8, sets how many amps it may use. In simulation, lesson 15's motor reached 15,600 rpm with 30 A allowed (28.4 A actually used), against 13,300 rpm without (`sim/15_limits/README.md`, "Added the same evening"). That is already just under the 15,660 rpm ceiling below. It makes no torque and heats the motor.

**Why it is risky.** If the bridge switches off while the motor is above base speed, current flows back through the MOSFETs' built-in diodes into the bus without being asked for: 12.5 A at most when stopped at 15,600 rpm by the stop line, and about 1.8 A more for each extra 1 % of speed (`sim/15_limits/README.md`). So 30 A of field weakening is judged safe for that motor; much more is not.

- **Planned stops** (host drops 'run', lost heartbeat) now brake first at 10 A (`I_BRAKE` in `fpga/dual/rtl/channel_core.v`), then switch off. In run 5, 'run' taken away at 15,300 rpm braked at 10.4 A for 71 ms down to 12,250 rpm, after which no diode current flowed (`sim/15_limits/README.md`, "Added on 2026-12-10"). `I_BRAKE` is fixed in the code, not a register.
- **Sudden stops** (hardware trip, stop line, gate-driver fault) cut the bridge at once at any speed; the diode current (about 12 A at 15,600 rpm) still flows. A motor driven from outside is not covered either.
- **At about 17,400 to 17,800 rpm** the motor's voltage reaches the surge diode D4 (Vishay SMBJ58A; it starts to conduct between 64.4 and 71.2 V, TVS datasheet p2, as cited in `board/dual/circuit.py`). From 64.4 V it would have to carry about 23 W for as long as the rotor stays that fast, and it cannot (`board/GUIDE.md` section 5; lesson 21, on an unmerged branch). 17,390 rpm is `circuit.py`'s figure; 17,770 rpm is lesson 21's, which subtracts two diode drops.

**The rule the FPGA must keep:** back-EMF under 58 V line to line, about 15,660 rpm for lesson 15's motor (`board/decisions.md` 41 d; `board/dual/circuit.py` `FPGA_MUST`, and the `OPEN` list's line "nothing on the board limits the bus once a bridge is off"). 58 V is the surge diode's stand-off voltage, the most it is meant to see without conducting. Nothing enforces it yet; `board/HANDOVER.md` ("Where this stands", item 4) lists it as open, and study `w03-speed-bound.md` (in the session scratchpad, not in the project) proposes a ceiling set by a new register 33. The FMEA response H36 also claims register 33, so the number is not settled.

**Not known:** all figures are simulation with one model motor (built from ODrive D5065 figures); nothing has run on hardware. The speed ceiling depends on each motor's measured flux. At top speed the FPGA's reading of the current along the magnets (d current) is still about 2 A high in size, cause not found (`sim/15_limits/README.md`). After a trip at top speed, "clear faults" is ignored until the motor coasts below base speed (lesson 21, unmerged; `board/GUIDE.md` section 7). Lesson 21 ran on older FPGA code.

## Is the board safe to touch while running?

**No. Treat a running board, and one recently switched off, as live and possibly hot. Touch it only with the supply off and the bus measured.** No board has been built, so everything below comes from the design files and calculations, not from a measurement.

**Electric shock and sparks.** The **bus** (the battery voltage inside the board, held up by the bulk capacitors) is 50.4 V on a fully charged 12-cell battery (`board/features.md`, row N). It can climb to 58.2 to 63.1 V before the over-voltage trip acts, for example when a slowing motor pushes energy back, because there is no brake resistor (`board/dual/BRINGUP.md`, Safety table, "no brake resistor" row). All 429 parts are on the top side with bare pads, and there are no test points (`board/HANDOVER.md` line 562). The motor and battery pads are on the top edge (`board/dual/LAYOUT.md` line 55). Around 60 V DC is where general safety practice stops calling a voltage "safe to touch" (a general figure, not from a project file). The bigger danger is current. The board's own fuse breaks at most 1000 A, and `BRINGUP.md` (fuse row) asks for a second fuse at the battery able to break 1206 A. So a short across a battery can carry over a thousand amperes. A ring, watch or dropped tool across the pads can burn you.

**Charge stays after switch-off.** No part on the board is there to empty the capacitors. Only the voltage dividers (resistor pairs that scale the bus down for measuring) drain them: about 105 s from 50.4 V to under 1 V, and 111 s from 63.1 V. After an over-voltage trip the bus stays at that higher level (`BRINGUP.md`, first hazard row). Rule 1 there: measure the bus with a meter before touching the board, every time, discharge it with a resistor across the two battery pads, and measure again.

**Heat.** The project's own limit for the MOSFETs (the power switches) is 125 °C inside the part (`sim/23_thermal_dual/README.md`, "Words used"). The calculation for a bare board in still air gives a wide range. With both channels at 30 A in 40 °C air, the board under the hottest MOSFET is somewhere from 118 °C to 216 °C, depending on assumptions not yet measured (same file, section 4). The board under each gate driver must stay under 114 °C (section 2). That figure is a limit, not a prediction. No heatsink has been chosen (`board/HANDOVER.md` line 149). At the low currents of early bring-up the board will be much cooler, but at working currents those surfaces could burn skin.

**Which parts are kept apart from the battery.** Only the CAN cable side sits behind an isolator (an ISO7763, a chip that passes signals across a gap with no wire joining the two sides). Its gap on the board is a 3 mm strip of bare board (`LAYOUT.md` line 49). Everything else shares the battery's negative as its ground: the programming header (`HANDOVER.md` S2-12) and the encoder ports (`board/dual/circuit.py`, the encoder block, parts tied to `GND`). So a laptop running from mains power that is plugged into the programming header joins the mains earth to the battery's negative. An oscilloscope's ground clip is also earth. On a motor pad it shorts up to 63.1 V through the scope, and on the cable side it joins the two sides the isolator keeps apart. Clip it to the board's ground only (`BRINGUP.md`, oscilloscope hazard row and rule 5).

**Not known:** there is no enclosure, no touch-safety rating, and no measured surface temperature. What voltage the 3 mm strip can stand was not read from any standard (`LAYOUT.md` line 49–53). No isolation voltage rating for the ISO7763 is cited here, so read its datasheet (SLLSER1H, logged in `board/datasheet-log.md`) before relying on it.

## How do I change a limit, like the maximum current?

**Short answer:** limits are numbers held in the FPGA's registers. You write them over CAN from the host library in `host/`. (A **register** is one 16-bit number the FPGA keeps and acts on. **CAN** is the two-wire bus the host computer uses to talk to the board.)

**The limits and where they live** (`fpga/dual/rtl/can_regs2.v`, header comment, and line 88 for the values after reset; `board/GUIDE.md`, section "Step 3: the outer loop and the limits on the target"):

| Register | What it limits | After reset |
|---|---|---|
| 32 | Total current in the motor windings (torque plus field weakening) | 70 A |
| 30 | Current drawn from the battery | 0 = no limit |
| 31 | Current pushed back into the battery when braking | 0 = no limit |
| 6, bits 15:8 | Current that field weakening may use, in whole amps. (**Field weakening** means pushing current against the magnets so the motor can spin faster than the battery voltage alone allows.) | 0 = off |
| 1 | In speed or position mode, the current limit for that loop (in torque mode it is the torque target instead) | 0, so no current until it is written |

Currents are stored as amps / 165 x 32768, so one step is about 5 mA (`host/README.md`, "Units"). The 70 A default is the value 13902 (70 / 165 x 32768 = 13901.6, rounded).

**To change one at run time**, use the command line or the library (`host/README.md`, "Using the command line" and "Using the library"). Run the command line from the `host/` folder, and say which board to talk to: `--sim` for the simulated board, or `--interface socketcan --bus can0` for a real CAN adapter (untested):

```
python3 -m motorctl --sim limits --draw 30 --charge 10 --winding 60
```

`limits` also takes `--field-weakening A` (`host/motorctl/cli.py`, line 14).

In Python: `ch.set_winding_limit(60)`, `ch.set_battery_limits(draw_amps=30, charge_amps=10)`, `ch.set_field_weakening(amps)`. The library refuses a winding limit above 70 A unless you pass `above_advised=True` (`host/motorctl/controller.py`, line 315; the 70 A figure is `I_MAX_ADVISED_A` in `host/motorctl/registers.py`, line 27). The command line has no way to pass `above_advised`, so from it you cannot set more than 70 A. A battery limit smaller than one 5 mA step is refused, because it would round to 0 and mean "no limit" (`controller.py`, line 303).

**These settings are lost at every reset.** The registers go back to the values in `can_regs2.v` line 88; nothing on the board saves them. To change the power-up value, edit that line and rebuild the FPGA design. That does not change the host library's own 70 A refusal (`registers.py`, line 27), which would need editing too.

**Why 70 A and not more:** the current ripples (wobbles up and down at the switching rate) on top of the average. At 70 A the peaks reach 76.6 A on a full battery and 77.9 A when braking lifts the bus to 60.3 V, just under the board's hardware trip at 79.7 A (`board/GUIDE.md`, lines 193 and 644, citing `sim/01_half_bridge/DUAL.md`). A motor with less than 12.9 µH per winding (at a 60.3 V bus) ripples more and needs a lower limit; the FPGA does not check this (`board/GUIDE.md`, line 1470; `board/HANDOVER.md`, S3-20). Lesson 22 (not merged) finds that part tolerances can put the trip anywhere from 74.4 to 86.1 A, and proposes either a 66 A default or 20.5 kΩ in place of the 18.7 kΩ resistors R43 and R92 (`board/GUIDE.md`, line 644). The owner has not decided.

**What is not known:**
- No real CAN adapter has been tried. The library was tested against the simulated board and against the real Verilog of the register block in simulation, not on hardware (`host/README.md`, "What is not tested").
- Register 31 at 0 sets no limit on braking current into the battery. With both motors braking at 76 A from top speed, about 100 A goes into the battery, more than the fuse is sure to carry when warm and more than any chosen battery is known to accept (`board/GUIDE.md`, "No brake resistor", citing `sim/04_brake_resistor/DUAL.md`, findings 1 and 7). Set it to suit your battery.
- Nothing limits how long a high current lasts. The bus capacitors allow about 35 A in both motors all day; 60 A is fine for a few seconds only (`sim/09_bus_capacitors/DUAL.md`, item 3; `board/GUIDE.md`, line 225).
- The 79.7 A hardware trip is set by resistors, not software, so no register changes it.

## What is the FPGA doing that a microcontroller could not?

**Short answer: nothing that is strictly impossible for a microcontroller.** A microcontroller runs one program, step by step. An FPGA is a chip whose logic is set by a file loaded at power-up, so separate jobs run as separate circuits at the same time (`board/GUIDE.md`, section 1, "The FPGA module"). The VESC 6 runs its motor control on a microcontroller: the MK5 schematic in the repository has an STM32F40x (`docs/reference/vesc6/README.md`, "Beyond our map", sheet 3). The repository has no study showing that a microcontroller could *not* do this board's job. What the FPGA gives is a different kind of guarantee, and room to grow.

What it buys here:

- **Two motors mostly in parallel.** `fpga/dual/rtl/dual_top.v` holds two copies of `channel_core.v`, each with its own current loop and its own CAN register block (`can_regs2.v`). Neither channel's current loop waits for the other's, or for CAN traffic. In a microcontroller they would share one processor's time and its interrupts (an **interrupt** is a signal that makes the processor drop what it is doing and run another piece of code). One exception: there is only one `identify.v` (the part that measures a motor), shared by both channels because two did not fit. While it works on one motor, a request to identify the other is refused with a flag (`dual_top.v`, lines 32 and 76 to 77).
- **Timing counted in clock ticks.** At 36 MHz one tick is 27.8 ns. The FPGA's dead time is 15 ticks (about 0.42 µs). The current sample is taken 58 ticks (1.6 µs) after the top of the count. The current-loop sum takes 66 ticks (1.8 µs) every time (`board/GUIDE.md`, section 10; `fpga/dual/rtl/foc_core2.v`, line 23). These counts do not change with load, because no other job shares the logic. The open tools' timing check says the design can run at 65.7 MHz, where 36 MHz is needed (`fpga/dual/README.md`). What the tick count does *not* fix: the parts outside the FPGA (gate driver, current amplifier, filter) add their own delays, which vary from part to part. The 58-tick lag is built from their datasheet figures (`board/GUIDE.md`, section 10, "Step 1"), and none of it has been measured on a real board.
- **The CAN FD controller is inside the FPGA.** **CAN FD** is a faster form of the CAN bus. Its controller, the logic that builds and reads the frames, is Verilog in the same chip (`fpga/can/can_fd.v`, used by `can_regs2.v`), so no separate CAN controller chip is needed. A **transceiver** chip is still needed to drive the bus wires: U46, a TCAN1044AV, behind an isolator, U45 (`board/GUIDE.md`, section 8).
- **Room for the owner's own features.** In the owner's words when asking for a larger FPGA: "more luts so that we can program more interesting features" (`board/decisions.md`, entry 33). Entry 30 gave the earlier reasons for putting an FPGA on the channel: fast control loops, and letting the channel stop its motor safely by itself if the logic side is cut off. (Both entries were written for an earlier board with Lattice FPGAs; the two-channel board uses a Gowin chip on Sipeed's Tang Primer 25K module.)

What it does *not* buy:

- **The fastest protection is not the FPGA.** The overcurrent trip is analog comparators and a latch that need no code. With a motor wire shorted to battery negative, the current peaks at about 132 A before the gates go off (`board/GUIDE.md`, section 4, "The filters"; `sim/03_switchable_filter/DUAL.md`, take-away). The FPGA's own overcurrent check (80 A for 3 PWM periods, the 80 A still a placeholder) is only a backup and takes 100 to 150 µs (`board/GUIDE.md`, section 5, "The over-current trip").
- **The cost.** The design fills 78 % of the chip's logic cells (18,028 of 23,040), and a trial with 1,300 more did not place, so there is little room left. It only fits because its five multipliers use Gowin's multiplier blocks. Those have no open simulation model, so each multiplier checks itself with eight known products at every start, and a channel whose check fails never runs. Eight products are not all products, so this does not prove the block correct (`fpga/dual/README.md`, "What to take away" and "The multipliers").

**Not known:** none of it has run on a real FPGA. The control design has only been simulated (lessons 14 to 16), and the whole design has been built for the chip with the open tools, not loaded into a module (`fpga/dual/README.md`). Whether a microcontroller would be just as good for this board was never compared. The repository does not say which control method the VESC's firmware uses, so no comparison with it is made here.

## What happens if the FPGA module is not fitted or not loaded?

**Short answer: on paper, both motors stay switched off.** The board is designed so that every line the FPGA would drive falls to its harmless state when nothing drives it. This is checked by sums (`board/dual/check.py`, part 10) and simulation (lesson 20, `sim/20_module_socket/README.md`) only, not on hardware.

To the board, three cases look the same: the module is **unplugged**, it is **blank** (no design in its flash), or it is still **loading** its design (for some hundreds of milliseconds after power-on). While it loads, the FPGA drives none of its pins. Instead, each pin has a weak pull-up inside the chip. Gowin states this in the older data sheet DS1103-1.0E (Sipeed's copy, p10 of 50). That sentence is not in the newer DS1103-1.1.1E kept in `docs/datasheets/` (`board/datasheet-log.md`, line 1382; `board/GUIDE.md`, "While the FPGA is loading").

What keeps things safe (`board/dual/circuit.py`, the comment from line 199; `board/dual/BRINGUP.md`, rows 1.9, 1.10 and 3.8 to 3.10):

- **Switch commands, enable requests, trip resets and the watchdog kick (17 lines):** each has a 1.5 kΩ *pull-down*, a resistor to ground that holds a wire low when nothing drives it. The chip's strongest pull-up setting is 400 µA at most (DS1103-1.1.1E table 3-16, p53 of 87). Against that, a line sits at 1.5 kΩ × 400 µA = 0.60 V. That is under 0.8 V, the highest voltage the logic gates still read as low (SN74LVC2G08 p5, SN74LVC1G74 p6, SN74LVC1G123 p4). Gowin's manual says this chip actually uses its "Medium" setting while it loads: 150 µA at most, which gives 0.23 V (UG987-1.3.3E, section 3.3.1, note). The sum keeps the 400 µA as a safety margin.
- **Gate driver ENABLE:** the AND gates U21 and U42 let ENABLE go high only if three things are true: the FPGA asks for it, the channel has not tripped, and `SYS_OK` is high. `SYS_OK` = `WDT_OK` AND `RUN` (U44). Each of its two inputs is low without a working module:
  - `WDT_OK`: the *watchdog* U43 is a timer that the FPGA must restart about every millisecond (1.0 to 1.1 ms). It is restarted by a rising edge on `WDT_KICK`. With the kick line pulled down, no edge comes, so `WDT_OK` should stay low. (See "What is not known" for power-up.)
  - `RUN` is high only while the CAN cable's stop wire is held high and the 3.3 V rail is good (`circuit.py`, "THE STOP LINE" and the power-good comment near line 1250). With no cable, `RUN` is low.
  The 10 kΩ resistors R6 and R55 also pull each ENABLE down (`GUIDE.md` line 846).
- **Chip selects (four: CS_ADC and CS_DRV for each motor):** 2.2 kΩ pull-ups to +3V3, so no converter or driver is selected.
- **CAN:** the isolator U45 is the ISO7763, the type without the "F" suffix. Its output goes high when its input is open or its input side has no power (ISO7763 p29, table 7-2). On the CAN line, high means "leave the bus alone", so an unloaded module does not jam the bus, and no pull resistor is needed (`circuit.py`, around line 402).

The power supplies start without the FPGA. The 12 V regulator's enable pin (EN/UVLO) is tied to its input, the battery bus VBUS (`circuit.py`, the comment around line 777 and the part at line 790). So the board can be measured with no module fitted. Bring-up stages 2 and 3 do this, with rows 3.8 to 3.10 checking the watchdog, ENABLE and the pulled lines (`BRINGUP.md`).

The single-channel board had faults in this area. On that board the button could not turn the board on while the FPGA was unloaded (`board/reviews/full-audit-2026-12-06.md`, 1.1). Its "F" isolators also selected every chip-select at once when the FPGA side had no power (`board/reviews/footprint-and-pin-review.md`, row 3). The two-channel board, as drawn, has neither problem. It has no power-hold gate, no isolator between the FPGA and the drivers, and its chip selects are pulled up.

**What is not known:**
- The watchdog's output level at power-up, before any kick. The datasheet says only "Glitch-Free Power-Up Reset on Outputs" (SN74LVC1G123 p1). It does not say whether the output then sits high or low. `GUIDE.md` (line 905) lists this as unverified, but `BRINGUP.md` row 3.8 says the outputs "reset at power-up" on the strength of that same page. The two documents disagree. Even if `WDT_OK` did start high, `RUN` would still keep `SYS_OK` low unless the stop wire is held high.
- Each trip latch (U20, U41) starts up in an undefined state (`BRINGUP.md` row 3.11 and its hazards table). This is harmless while ENABLE is low.
- Open point P33: motor 1's encoder receiver U48 runs from the board's +3V3. It may drive three pins in the FPGA's bank 5 before the module's own 3.3 V supply is up, or after it has gone. The datasheet does not say whether that harms the FPGA (`board/reviews/pins-2026-12-10.md`, P33).
- The 400 µA and 150 µA are datasheet figures. They have not been measured on this module.
- None of this has been measured on hardware.

## Where is the work unfinished, and in what order should it be finished?

**In short:** the two-channel board is fully drawn and checked on paper, but none of it has been built. `board/HANDOVER.md` section 5 (summary table 5.13) gives the order for what is left. An **exit check** is the script that must pass before the next stage starts.

1. **Make the work safe.** This is now mostly done. Commit `f89fa19` saved the day's work and its message calls it "NOT a verified state". Commit `4a33dfe` then added `board/GUIDE.md`, the FMEA responses (`board/reviews/fmea-responses-2026-12-10.md`; FMEA, failure-mode and effects analysis, is a list of what can break and what follows), the drafted lesson corrections and the bring-up dry run. HANDOVER's own "Where this stands" still calls GUIDE.md and the FMEA responses "outside git": that line is out of date. What is still outside git: HANDOVER's own uncommitted edits, `.claude/` (HANDOVER 3.8 step 0 proposes ignoring it, an owner's call), and the scratch-folder studies d01-d12 and w01-w08 and Gowin's UG714 PDF (HANDOVER 1.4). A reboot can wipe the scratch folder.
2. **Merge the FPGA work.** (The FPGA is the programmable chip that runs the motor control.) Five branches (separate lines of work in git) wait to be merged. Three stopped half-done in the 15:08 crash. Merge them one at a time, in the order of HANDOVER 3.8, rerunning the tests in 3.9 after each. Then work through `fpga/dual/INTEGRATION-TODO.md` (the same list as HANDOVER Appendix A): wiring in the gate-driver configuration (`fpga/dual/DRV8353.md` section 6; the module exists but is not wired in), treating `sys_ok` as a stop, a speed limit, a current fold-back, and reading the thermistors. HANDOVER 6.1h lists the safety duties the board relies on the FPGA for and says none is in the committed design. The FPGA is already 78 % full, and the added logic may not fit (HANDOVER 5.1, risks).
3. **Owner's decisions**, alongside step 2. Examples: `board/decisions.md` entries 35-42, the fuse, pre-charge, dead time, gate current, and which FMEA hazards (H0 to H39) get a fix (HANDOVER section 4, 5.2).
4. **Close the circuit.** Apply the chosen fixes in `board/dual/circuit.py`. The FMEA responses propose 18 changes marked "before first power"; none is applied (HANDOVER "Where this stands" and 1.3), and seven of the second reviewer's 16 verdicts say a proposal was not sound as drafted. Add test points. Find parts that showed no stock (5.3). Exit check: `board/dual/check.py`. At 14:48 it gave 85 PASS, 6 FAIL and 11 OPEN; four of the six fails have since been answered in the circuit and two are the layout (5.3).
5. **Finish the layout.** It is about half done (HANDOVER "Where this stands"). It lacks the audit's 22 new parts and fails its rule and parity checks (HANDOVER 5.4; `board/dual/LAYOUT.md`). The parity check compares the board with the schematic.
6. **Fabrication files.** No script writes Gerbers (the board maker's files) yet (5.5). Then the owner's review (always required), ordering and bring-up (powering the new board a step at a time). `board/dual/BRINGUP.md` needs rewriting before anyone uses it: the dry run (`board/reviews/bringup-dryrun/README.md`) finds every stage short of a safe procedure (HANDOVER 1.3, "Added after"). Ship-readiness (`board/reviews/ship-readiness-2026-12-10.md`) adds missing test pads, an assembly drawing and the fabrication spec.

**Why this order:** the layout waits for a frozen circuit, because every later circuit change means routing it again (5.4).

**Not known:** whether the merged FPGA code still fits and meets 36 MHz. Whether the parts can be bought; the FPGA module is listed as retired by two shops (HANDOVER 4.E1). Where exactly `make check` stops today: it is known to fail, because it stops at its first failing script, and `fpga/dual/tests/test_can_regs2.py` fails on purpose. So it stops there at the latest, or earlier at `sim/baseline_vesc6/run.py` if that still fails (HANDOVER 7.1, from the files, not re-run). Nothing was run to write this answer, and the handover's effort figures are guesses.

## What licences apply, and can I sell boards?

**Short answer:** the project's own work is under the MIT licence, which allows selling. But the licence choice is still marked open in places, a few outside pieces are not yet cleared, and selling working motor controllers raises questions the repository does not answer.

**What the repository says.** `LICENSE` is the MIT licence, copyright 2026 Elliot Pahel-Short. The MIT licence is a "permissive" licence: anyone may use, change and sell the work, provided the copyright notice stays with it, and it comes with no warranty. `README.md` ("Licence") applies it to the board design, scripts, simulations and writing, and adds that nothing has been built or tested as hardware.

Other people's work keeps its own licence (`README.md` table):
- the community VESC 6 KiCad project (craigg96): MIT, its own `LICENSE` in `docs/reference/vesc6_open_hardware` and `sim/baseline_vesc6/kicad`;
- the VESC 6 MK5 schematic PDF (Benjamin Vedder): Creative Commons Attribution-ShareAlike 4.0;
- Trampa's MkVI manual: not stored, only our notes on it.

**What is not settled.**
- `board/features.md` row AD and question 8, and `board/HANDOVER.md` section F2, still list "which permissive licence" as the owner's choice. So MIT is in the file, but the owner has not recorded it as the final choice.
- KiCad's own symbol and footprint library content, copied into the board files, has no recorded licence; it could not be read on this machine (`board/reviews/ship-readiness-2026-12-10.md`, "KiCad library content...").
- The CTU CAN core used as a test reference allows non-commercial use only. None of it is copied in; its recordings are read from outside the repository (`fpga/can/README.md`, "Licences"). Its licence text says CAN is covered by Bosch patents and that putting a CAN core on silicon needs a Bosch licence. Whether that applies to CAN FD in this FPGA, and which patents are still in force, has not been looked into (`fpga/can/README.md`; `board/decisions.md` line 606).
- A schematic PDF of unconfirmed licence (`VESC_6_mk4.pdf`) was removed on 2026-12-09 but is still in older git history (`board/HANDOVER.md` F1).

**Selling boards.** The MIT licence lets you. Nothing in the repository covers the rest: safety or electromagnetic compliance (such as CE or FCC marking), product liability, or warranty. The board has not been built, and its bring-up plan (`board/dual/BRINGUP.md`) lists real hazards. Treat those as questions to check before selling, not as answered here. Not legal advice.

