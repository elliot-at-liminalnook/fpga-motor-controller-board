# Interrupt motor drive when a supply leaves its window

**Review hold.** Stopping the gate commands cannot disconnect a failed
regulator. Fast faults, broken common wiring, startup order and energy
during a regulator short still need verification. This design takes no
credit for powered holding after drive is interrupted.

A fault in any supply should cut both motors, even with the FPGA still
requesting torque. Each supply has two comparisons. The six open-drain
outputs share RAIL_RAW with the 3.3 V regulator's power-good output
through 2.2 kΩ. A Schmitt buffer turns this slow edge into RAIL_OK.
RUN has its own path so a short at power-good cannot directly assert RUN.

- STOP_OK requires RUN and a live watchdog.
- SYS_OK requires both STOP_OK and RAIL_OK. The FPGA sees SYS_OK.
- Each channel requires SYS_OK and its own healthy trip latch for both
  driver enable and all six switching commands. Prove inhibition at
  the driver pins with the module installed and removed.
- These are level gates. A brief interruption can disappear before
  firmware notices it. Verify the minimum pulse captured, the restart
  lockout and any driver reset before authorizing operation.

## What the electrical model establishes

Run `python3 sim/27_rail_interlock/run.py` from the project root.
It reads the gate and divider connections, tries 768 combinations, removes
parts, shorts nets and compares an independent nodal solution with the
divider formula. Each rail uses 2,048 threshold and component combinations.
The table gives **trip** ranges in volts. Recovery uses the other side of
the comparator's hysteresis. Individual bounds include rounding.

| Supply | Low trip | High trip | Highest trip with one middle resistor open |
|---|---:|---:|---:|
| 3.3 V | 2.963–3.104 | 3.498–3.618 | 3.680 |
| 5 V | 4.461–4.676 | 5.250–5.431 | 5.492 |
| 12 V | 10.620–11.139 | 13.150–13.613 | 13.698 |

For example, the 5 V ladder has 61 kΩ above the low-voltage input,
750 Ω between inputs and 5 kΩ to ground. The nominal high trip is
0.400 × 66.75 / 5 = 5.34 V. A single middle open leaves 1.5 kΩ
between inputs. The worst static result sits only 8 mV below the 5.5 V
screen. Treat that fault as unresolved. A common open in both middle
paths can blind both comparators and expose the upper input to 12 V.
Route and inspect each branch including the returns.

Assume 0.1% initial resistor tolerance and 25 ppm/K across a 100 K
excursion. Verify ordered parts, solder shift and ageing separately.
The 5 V supply powers all three monitors. Their specified operation
depends on that supply remaining within 1.8–18 V. The buffer and logic
depend on 3.3 V. Sharing supplies and ground limits independence.
See the [source log](../datasheet-log.md) for electrical limits.
The normal 5 V ladder draws 75 µA. Its 0.1 mA budget includes rounding.
The 12 V and 3.3 V ladders each draw under 0.1 mA in normal operation.

## Before connecting a load

1. Use a current-limited fixture without motors. Isolate the feedback
   supply under test before injecting a sense signal. Check rising and
   falling thresholds, chatter, all power orders and slow ramps.
2. Capture RUN, RAIL_RAW, RAIL_OK, SYS_OK, driver enable, PWM and gates.
   Check a held request through each fault, stop wire loss, watchdog
   timeout, restart, failed self-test and a short power-good pulse.
   Test a local trip with the other channel switching on the fixture.
3. Characterize monitor delays, rail slew and maximum voltage at each
   load. As an illustration, even 18 µs at 1 V/ms adds 18 mV. The
   datasheet delay is typical. No maximum response time is established.
4. Qualify a separate upstream cutoff and energy limits for regulator
   shorts before applying pack energy. Verify shutdown when 5 V or
   ground is lost. Measure mechanical holding independently.
