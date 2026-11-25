# Baseline: a working VESC 6 style motor driver

This is not a lesson. It is a complete, existing motor driver design set
up to run on this machine, to build from and borrow from: a KiCad project
you can open, and a circuit file that simulates its power stage driving
our motor.

The KiCad project is the community
[vesc6_open_hardware](../../docs/reference/vesc6_open_hardware/SOURCE.md)
design by craigg96 (MIT licence), which follows Benjamin Vedder's
published VESC 6 schematics. Its author reports that it has been built
and run. `kicad/` is our working copy; the untouched original is in
`docs/reference/`.

## What is here

| File | What it is |
|---|---|
| `kicad/` | The KiCad 9 project: schematic (6 sheets) and 4-layer board |
| [kicad_values.py](kicad_values.py) | Reads part values and wiring out of the KiCad schematic |
| `kicad_values.inc` | Generated: those values, in the form the simulator reads |
| [power_stage.cir](power_stage.cir) | The circuit file: inverter, motor and sensing |
| [run.py](run.py) | Runs every check below |
| `out/` | Generated: KiCad reports, netlist, a PDF of the schematic, simulation data |

To open the design:

```bash
kicad sim/baseline_vesc6/kicad/VESC6_OPEN_HARDWARE.kicad_pro
```

To run the checks:

```bash
python3 sim/baseline_vesc6/run.py
```

## How the KiCad file and the circuit file are tied together

The circuit file does not have part values typed into it. They flow from
the schematic:

    KiCad schematic
        │  kicad-cli exports the netlist: every part, every connection
        ▼
    kicad_values.py ── checks 37 wiring facts the simulation assumes
        │  writes the values
        ▼
    kicad_values.inc ──► power_stage.cir ──► ngspice ──► compared with hand calculations

Resistors and capacitors in the circuit file use the schematic's own
reference numbers (R32, C29 and so on). Change a value in KiCad, run
`run.py`, and the simulation uses the new value.

To confirm the checks have teeth, two changes were planted in a scratch
copy: one divider resistor changed from 39 kΩ to 47 kΩ, and one net label
renamed. Both were caught.

## The four checks

### 1. KiCad's own rule checks

KiCad has two automatic checks. **ERC** (electrical rules check) looks at
the schematic for things like unconnected pins. **DRC** (design rules
check) looks at the board for spacing problems and for differences from
the schematic.

The upstream design does not pass them cleanly. `run.py` records what
they report today and fails if that changes, so anything we alter in
`kicad/` shows up.

| Finding | Count | What it means |
|---|---|---|
| ERC: labels with no matching pin on the parent sheet | 9 | Signals named on the microcontroller sheet that are never brought out. Unused pins. |
| ERC: labels not connected to anything | 7 | The other end of the same unused signals. |
| ERC: power pin not driven | 4 | KiCad cannot see what supplies a power pin. Usually a missing marker in the drawing, not a missing wire. Not confirmed for each. |
| DRC: copper zones intersect | 2 | Two filled copper areas on the supply net overlap with equal priority. Same net, so not a short. |
| DRC: unrouted connections | 0 | Every connection in the board file is routed. |
| Schematic and board disagree | 13 | Six connectors have different reference names on the board than in the schematic, and one name is used twice. |
| Library warnings | 211 ERC, 115 DRC | The symbols and footprints refer to the author's part libraries, which are not on this machine. Not counted in the check. |

None of these has been fixed. They are the starting state.

### 2. Wiring the simulation assumes

37 facts read from the netlist, for example "shunt R32 sits between the
phase A switch node and motor connector P10" and "amplifier U7's positive
input is on the switch-node side of the shunt". All hold.

### 3. KiCad values against the firmware

The project ships with the configuration file its firmware was built
with. That file states what the software believes about the hardware,
which makes it an independent source to compare against.

| Quantity | KiCad or model | Firmware |
|---|---|---|
| Shunt resistance | 0.5 mΩ | 0.5 mΩ |
| Divider resistors | 39 kΩ over 2.2 kΩ | 39 kΩ over 2.2 kΩ |
| Amplifier gain | 20 | 20 |
| Logic supply | 3.3 V | 3.3 V |
| PWM frequency | 30 kHz | 30 kHz |

### 4. Simulation against hand calculations

**The test.** The rotor is held still. Phase A is given a slightly higher
duty cycle (52 %) than B and C (49 % each), on a 24 V bus at 30 kHz. A
steady current flows out through A and returns, split equally, through B
and C.

**Hand calculation, first attempt.** The average voltage of a switch node
is duty × bus voltage, so A sits 0.03 × 24 = 0.72 V above B and C. The
current sees one winding in series with two in parallel, which is 1.5
times the resistance of one path. One path is the winding, the shunt and
a MOSFET: 39 + 0.5 + 3 = 42.5 mΩ.

    I = 0.72 V / (1.5 × 42.5 mΩ) = 11.29 A

**Hand calculation, with dead time.** During dead time both switches in a
leg are off, and the motor current flows through a diode instead. Which
diode depends on the direction of the current. Phase A is pushing current
out, so its node drops to just below ground: A loses voltage. B and C are
taking current in, so their nodes rise to just above the bus: they gain
voltage. With 100 ns of dead time in a 33.3 µs period, each leg shifts by
0.3 % of the bus voltage, in opposite directions:

    Difference: (0.03 − 2 × 0.003) × 24 V − 0.008 V of diode drop = 0.568 V
    I = 0.568 V / (1.5 × 42.5 mΩ) = 8.91 A

**Result.**

| Quantity | Simulation | Hand | Difference |
|---|---|---|---|
| Phase A current | 8.915 A | 8.913 A | 0.02 % |
| Phase B current | −4.457 A | −4.456 A | 0.02 % |
| Current signal A, above midpoint | 89.1 mV | 89.1 mV | 0.02 % |
| Current signal B, above midpoint | −44.6 mV | −44.6 mV | 0.02 % |
| Phase A voltage reading | 0.6609 V | 0.6609 V | under 0.01 % |
| Phase B voltage reading | 0.6327 V | 0.6327 V | 0.01 % |
| Bus voltage reading | 1.2814 V | 1.2816 V | 0.01 % |

The script fails if a current differs by more than 2 % or a voltage
reading by more than 1 %.

![Simulation result](power_stage.png)

## What the baseline shows about our motor

- **Dead time removes a fifth of the current.** 100 ns sounds negligible,
  but it turned 11.29 A into 8.91 A. The D5065's resistance is so low
  that the whole drive voltage is only 0.7 V, so small voltage errors are
  large current errors. A controller cannot simply command a duty cycle
  and expect a current; it has to measure the current and correct.
- **The current signal is small.** 10 mV per amp, on a 3.3 V range
  centred at 1.65 V. That gives room for about ±165 A, far more than our
  board needs. A larger shunt or more gain would use the range better at
  10 A.
- **The phase voltage reading is a raw square wave.** This design has no
  filter capacitor on its phase dividers, so the reading is either near
  0 V or near 1.28 V. Only its average, or a sample at a known instant,
  means anything.
- **Ripple here is small: 0.40 A peak to peak.** That is despite 16 µH.
  With the rotor still, all three legs switch almost together, so there
  is very little time each period when the winding sees a net voltage.
  Ripple grows as the motor speeds up and the duty cycles spread apart.
  This figure is read from the simulation and has no hand calculation
  yet.

## How this design differs from the official VESC 6 MK5

Compared with the [MK5 schematic review](../../docs/reference/vesc6/README.md),
from this project's netlist:

| | Official MK5 | This community design |
|---|---|---|
| MOSFETs | IRF7749 | STL130N6F7 |
| Bulk bus capacitors | 2 × 680 µF | 4 × 220 µF |
| Current signal filter | 1 kΩ with 1 nF, plus a switchable 15 nF | 100 Ω with 4.7 nF, fixed (339 kHz) |
| Phase voltage filter | Switchable 100 nF | None |
| Bus divider | With a series MOSFET | Plain divider |
| Logic supply | TC2117 linear regulator | LM3671 switching regulator |
| Motion sensor | BMI160 | LSM6DS3 |
| Bluetooth module | NRF51822 | None |

The two switchable filters were the detail most worth copying from the
MK5. This design does not have them.

## What the circuit file models, and what it does not

Modelled, with values from KiCad: the three shunts, the three current
filters, the three phase dividers, the bus divider, the bus capacitors.

Stand-ins, each marked in the circuit file:

| Real part | Stand-in | Status |
|---|---|---|
| MOSFETs Q1 to Q6 | Ideal switch with 3 mΩ on-resistance, plus a diode | Placeholder. Needs the STL130N6F7 datasheet. |
| Gate driver U3 | Ideal on/off commands with 100 ns dead time | Placeholder. Dead time is set by R13; needs the DRV8301 datasheet. |
| Amplifiers U5 to U7 | Ideal gain of 20, output centred on half the supply | Gain is from Analog Devices' product page and matches the firmware. The centring is inferred from how the reference pins are wired and has not been checked in the datasheet. |
| Bench supply | 24 V with 10 mΩ of lead resistance | Assumed. |

Not modelled at all: the gate resistors and switching edges (lesson 02
covers one edge), capacitor losses, wiring inductance, the regulators,
the microcontroller, and any control loop. The motor is a resistor and
inductor per phase with the rotor still, so there is no back-EMF.

So the agreement in the table above shows that the circuit file is wired
as intended and that the arithmetic is understood. It does not show that
the real board behaves this way.

## Building from here

- **Borrow blocks.** The schematic sheets in `kicad/` are a worked
  example of every block in our [system map](../../docs/system-map.md).
- **Replace stand-ins with real behaviour** one at a time, each with its
  datasheet read and cited, and watch which numbers move.
- **Spin the motor.** Adding back-EMF and sinusoidal duty cycles turns
  this into lesson 05's three-phase model.
- **Try our own changes** in `kicad/`, such as adding the MK5's
  switchable filters. The recorded check counts will flag what changed.
