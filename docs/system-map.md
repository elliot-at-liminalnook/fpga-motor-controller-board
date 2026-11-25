# System map: everything between the FPGA and the motor

The FPGA runs the FOC algorithm and thinks in 3.3 V logic signals and
milliamps. The motor needs tens of volts and amps. This map covers every
block that sits in between, why each exists, and how we will check it.

## The motor: ODrive D5065 270KV

Chosen on 2026-11-25 because ODrive publishes its electrical data and
because "5065" is a common size that cheaper third-party motors share.

| Quantity | Value | Note |
|---|---|---|
| Speed constant | 270 RPM/V | Voltage is line-to-line amplitude |
| Torque constant | 0.031 Nm/A | Current is phase amplitude |
| Pole pairs | 7 | 12 stator slots, 14 magnets |
| Phase resistance | 39 mΩ | Phase to neutral |
| Phase inductance | 16 µH | Phase to neutral |
| Continuous current | 45 A free air, 65 A forced air | |
| Peak current | 85 A | For 3 seconds |
| Thermistor | NTC 10k, beta 3435 | On the windings |
| Shafts | 8 mm front, 8 mm rear | Rear shaft is for an encoder |

Source: ODrive's "ODrive Motors" documentation page and the D5065 shop
page, read 2026-11-25. ODrive states that all figures are approximate.
<https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html>

What this motor does to the design:

- **16 µH is very little inductance.** Current ripple will be large
  unless the PWM frequency is high, so switching loss in the MOSFETs
  matters more than usual. Lesson 02 shows why.
- **39 mΩ is very little resistance.** A fraction of a volt of error
  produces amps of current, so the controller must be in control from
  the first PWM cycle.
- **The motor can take far more current than our first board will give
  it.** The board's own limit, not the motor's, sets the torque.

## Working assumptions (change these first)

These numbers are placeholders so the examples have something to compute
with. Nothing is designed around them yet.

| Quantity | Assumed | Why it matters |
|---|---|---|
| Bus voltage | 24 V DC | Sets MOSFET, capacitor and clearance ratings |
| Peak phase current | 10 A | Sets MOSFET, shunt and trace sizing |
| PWM frequency | 20 kHz, likely to rise | Sets current ripple and switching loss |
| FPGA I/O voltage | 3.3 V | Sets the logic levels at the boundary |

## The map

```mermaid
flowchart LR
    subgraph LOGIC["Low-voltage side (3.3 V)"]
        FPGA["FPGA<br/>FOC algorithm"]
    end

    subgraph BARRIER["Isolation barrier"]
        ISO["Digital isolators"]
    end

    subgraph POWER["Power side (24 V, amps)"]
        GD["Gate drivers<br/>x3"]
        INV["Inverter<br/>6 MOSFETs"]
        BUS["DC bus<br/>fuse, capacitors"]
        CS["Current sense<br/>shunts + amplifiers"]
        VS["Bus voltage sense"]
        PVS["Phase voltage sense<br/>x3"]
        ADC["ADC"]
        PROT["Protection<br/>overcurrent, undervoltage, overtemperature"]
        AUX["Housekeeping supplies<br/>12 V gate, 5 V / 3.3 V"]
    end

    SUPPLY["Bench supply"] --> BUS
    BUS --> INV
    BUS --> AUX
    AUX -.-> GD
    AUX -.-> CS

    FPGA -- "6 PWM + enable" --> ISO --> GD
    GD -- "gate voltages" --> INV
    INV -- "3 phase wires" --> MOTOR(("Motor"))
    INV --> CS --> ADC
    BUS --> VS --> ADC
    INV --> PVS --> ADC
    ADC -- "SPI" --> ISO
    CS --> PROT
    PROT -- "forces gates off" --> GD
    PROT -- "FAULT" --> ISO
    ISO -- "SPI data, FAULT" --> FPGA
    MOTOR -- "rotor angle" --> ENC["Encoder / Hall sensors"] --> FPGA
```

Solid arrows carry signals or power in the direction shown. Dotted arrows
are supply rails.

## The blocks, one at a time

Each block lists what it does, why it cannot be left out, the main way it
goes wrong, and how we will check it.

### 1. FPGA boundary

- **Does:** outputs six PWM signals (one per switch) and an enable; reads
  current and voltage samples over SPI, a fault line, and the rotor angle.
- **Why:** this is the contract between the algorithm and the hardware.
  Writing it down first means both sides can be built separately.
- **Goes wrong:** the FPGA's pins are undefined while it is being
  configured. If that turns on two switches at once, the bus is shorted.
- **Check:** every PWM line gets a pull-down so "FPGA not ready" means
  "all switches off". Confirmed in the schematic and on the bench with the
  FPGA unprogrammed.

### 2. Isolation barrier

- **Does:** passes digital signals across a gap with no electrical
  connection between the two sides.
- **Why:** if a MOSFET fails, the bus voltage can appear on a gate pin.
  Without a barrier that voltage reaches the FPGA. At 24 V isolation is
  optional, but it is cheap insurance for the FPGA and it makes the
  "two worlds" idea physical.
- **Goes wrong:** isolators add delay, and unequal delays between channels
  eat into dead time.
- **Check:** datasheet propagation delay and channel-to-channel skew
  compared against the dead time budget.

### 3. Gate drivers

- **Does:** turns a 3.3 V, milliamp signal into a 10 to 12 V, amp-level
  pulse that charges and discharges a MOSFET gate quickly.
- **Why:** a MOSFET gate behaves like a capacitor. A switch that is half on
  dissipates a lot of power, so the gate must be moved fast. The high-side
  MOSFET is the harder one: its source rides up to the bus voltage, so its
  gate needs a supply that floats with it (a "bootstrap" capacitor).
- **Goes wrong:** both switches in a leg on together ("shoot-through");
  bootstrap capacitor running flat at very high duty; gate ringing.
- **Check:** simulation of gate charge time and bootstrap voltage; dead
  time calculated from datasheet turn-off times; scope on the bench.

### 4. Inverter (power stage)

- **Does:** three half-bridge legs, two MOSFETs each. Each leg connects one
  motor wire to either the bus or ground, thousands of times a second.
- **Why:** the motor needs three smoothly varying currents. Switching fast
  between "full on" and "full off" and letting the motor's inductance
  smooth the result wastes far less power than a variable resistor would.
  Lesson 01 shows this for one leg.
- **Goes wrong:** MOSFET overheating (conduction plus switching loss);
  voltage spikes from wiring inductance exceeding the MOSFET rating.
- **Check:** loss and temperature calculated by hand from datasheet
  values; switching simulated with a real MOSFET model; layout reviewed
  for the size of the high-current loop.

### 5. DC bus

- **Does:** brings power in through a fuse and reverse-polarity
  protection, and holds a bank of capacitors right next to the inverter.
- **Why:** the inverter draws current in sharp pulses. The capacitors
  supply those pulses locally so they do not travel down the supply leads.
  When the motor slows down it pushes energy back, and the bus voltage
  rises unless something absorbs it.
- **Goes wrong:** capacitor ripple current rating exceeded; bus
  overvoltage during braking; a large spark and inrush on plug-in.
- **Check:** ripple current calculated and simulated; braking energy
  calculated against capacitor size.

### 6. Current sensing

- **Does:** measures phase current as a small voltage across a
  low-value resistor (a shunt), amplifies it, and digitises it.
- **Why:** FOC is a current controller. It needs at least two of the
  three phase currents, sampled at a known instant in each PWM period.
- **Goes wrong:** the signal is millivolts sitting beside volts of
  switching noise; sampling at the wrong moment; amplifier too slow to
  settle.
- **Check:** gain and offset chain calculated end to end; amplifier
  settling simulated; a known DC current measured on the bench.

### 7. Bus voltage sensing

- **Does:** a resistor divider scales the bus voltage into the ADC's range.
- **Why:** the algorithm needs the bus voltage to turn "volts wanted" into
  a duty cycle, and to notice braking overvoltage.
- **Check:** divider ratio and worst-case tolerance calculated by hand.

### 8. Protection

- **Does:** a comparator trips on overcurrent and forces every gate off
  through the gate drivers, without waiting for the FPGA. Also covers
  supply undervoltage and overtemperature.
- **Why:** firmware and FPGA logic will have bugs during development.
  Hardware protection must work even when the logic is wrong.
- **Goes wrong:** trip level set above what the MOSFETs survive; response
  slower than the fault.
- **Check:** trip threshold and response time calculated and simulated;
  tested on the bench by deliberately exceeding the limit at low voltage.

### 9. Housekeeping supplies

- **Does:** makes about 12 V for the gate drivers and 5 V or 3.3 V for the
  sensing electronics, from the bus.
- **Why:** each block has its own voltage needs, and the power side must
  be self-powered so that it stays on its own side of the barrier.
- **Check:** load on each rail added up; regulator datasheet limits.

### 10. Position sensor

- **Does:** reports rotor angle to the FPGA (encoder or Hall sensors).
- **Why:** FOC needs the rotor angle to aim the current correctly.
- **Note:** this lives on the motor, not on the board, so here it is only
  a connector and signal conditioning.

### 11. Phase voltage sensing

- **Does:** three resistor dividers with small filter capacitors, one per
  motor wire, scale each phase voltage into the ADC's range.
- **Why:** FOC itself does not need this. It is here so the board can
  measure the motor instead of trusting a datasheet. With every switch
  off and the motor coasting, these dividers read the voltage the motor
  generates (its back-EMF) directly.
- **Also gives:** a power-on self-test (turn on one switch at a time and
  confirm the phase goes where it should), and a way to measure how much
  dead time distorts the output voltage.
- **Goes wrong:** the filter delays the signal, so the delay must be
  known; the divider must survive the full bus voltage plus spikes.
- **Check:** divider ratio and filter delay calculated by hand; bench
  comparison against an oscilloscope on the same wire.

## Self-calibration: measuring an unknown motor

A goal of this board is that any motor inside its voltage and current
limits can be attached and measured by the board itself, with no bench
instruments. Each measurement below is a separate routine the FPGA runs
before FOC starts.

| Quantity | How the board measures it | Hardware it relies on |
|---|---|---|
| Phase resistance | Hold a steady current, at two different levels, and divide the change in voltage by the change in current. Using two levels cancels fixed errors such as dead time. | Current sense, phase voltage sense |
| Phase inductance | Apply a short voltage pulse and measure how fast the current ramps: L = V × dt / dI. | Current sense with a fast, well-timed sample |
| Pole pairs | Rotate the voltage slowly through a known number of electrical turns and read how far the shaft moved on the encoder. | Encoder |
| Encoder offset and direction | Hold the rotor at a known electrical angle and read the encoder. | Encoder |
| Speed constant (back-EMF) | Spin the motor up, turn every switch off, and read the generated voltage and its frequency while it coasts. | Phase voltage sense |
| Current sensor offset | Read the current sensors with every switch off, when the true current is zero. | Current sense |

What this adds to the hardware requirements:

- Three more ADC channels, sampled at the same instant as the currents.
- Current sensing accurate at low current, since resistances are tens of
  milliohms and the voltages involved are well under a volt.
- A motor thermistor input, because winding resistance rises as the
  motor warms and the measurement should record the temperature.

What it does not cover: the load's inertia and friction, which belong to
whatever the motor is attached to, and thermal limits, which still come
from the motor's documentation or from cautious testing.

## How each kind of check works

| Check | Catches | Does not catch |
|---|---|---|
| Hand calculation | Wrong component values, wrong ratings | Effects you did not think to calculate |
| ngspice simulation, compared with the hand calculation | Timing, ripple, dynamic behaviour | Wrong pinouts, layout effects |
| Datasheet reference log (one entry per connection) | Wrong pinouts, missing required parts | Errors in your reading of the datasheet |
| KiCad ERC | Unconnected pins, shorted outputs | A pin wired to the wrong circuit |
| KiCad DRC, with schematic parity | Board differs from schematic, clearances | Poor layout that still obeys the rules |
| Bench test on a current-limited supply | Everything above, in reality | Nothing, but it is the slowest and costliest check |

## Decisions still open

1. The supply voltage, the board's current limit, and the PWM frequency.
   The motor is decided; these follow from its low inductance.
2. Isolation: include the barrier (recommended for learning and for
   protecting the FPGA) or leave it out for simplicity.
3. Discrete gate drivers and MOSFETs (more to learn, every part visible)
   or an integrated motor-driver chip (fewer parts, less to see).
4. Current sensing position: low-side shunts (simpler) or in-line with the
   phases (cleaner signal, harder amplifier).
