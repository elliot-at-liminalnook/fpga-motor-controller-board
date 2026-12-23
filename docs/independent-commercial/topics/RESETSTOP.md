# The reset-pin stop holds up on paper, but it needs three rules

**On paper, holding pin 2 of a moteus debug connector low turns off all six power transistors in about 15 µs, even with the program frozen.** With every data-sheet limit against us it takes about 60 µs, and no firm upper limit can be given. We traced the wires, simulated the circuit, and reset the maker's real firmware in the maker's emulator.

**So stopping speed is not a reason to build custom hardware.** On a falling heavy joint at full torque, 15 µs adds 0.004 rad/s. Taking 15 ms to notice the fault, a middling case for a watcher working alone, adds 3.8 rad/s, a thousand times more. (Other reports say 3.9. They count gear loss and leave out the rotor.)

**A fast current trip is not a strong reason either. We said it was, and that was wrong.** The bought drive already has one that works without its processor. Its level is a saved setting, and the maker's level is too high to help here.

**Three rules came out of trying to break the stop. Breaking any one can cause harm:**

1. **After a reset, forget the old position.** The drive loses count of whole motor turns.
2. **Cut the supply at least 3 ms after the reset, never at the same moment.**
3. **Filter a stop transistor mounted at the drive, and pick one that switches on at 1 V or more.** Otherwise motor noise can trip it.

Nothing here was measured. Written 2026-12-22 00:19 UTC, corrected 2026-12-22 00:37 UTC after an independent review.

## What we checked

| Question | Answer | Kind of evidence |
|---|---|---|
| Does anything else drive the reset line? | No. Connector pin 2, one 0.1 µF capacitor and the processor, on r4.11, n1, c1, x1 and r5 | Our trace of the maker's board files |
| Does the all-off line reach all three driver inputs? | Yes, on all five. No outside resistor holds it low, only the driver's own | Same |
| Which falls first, all-off or enable? | All-off, in every corner. The driver needs that order (DRV8323 p. 51) | Our simulation |
| Does the drive restart by itself? | It boots, but stays stopped until told to move | Maker's firmware executed, c1, n1, x1 |
| Can the driver wake in the wrong mode with inputs on? | Not seen in any run | Same, with our model of the driver going to sleep |

The driver chip forgets its settings when enable falls. In its power-up mode, all-off low is **not** all-off if a PWM input is high (DRV8323 p. 32, DRV8353 p. 30). Reset is still safe, because it lets go of the PWM lines too. Pulling only the all-off line low is safe only while the driver still has its settings.

## How long the stop takes

| | Typical | Fast parts | Slow parts | Slow parts, most leakage |
|---|---:|---:|---:|---:|
| Processor sees reset | 12.3 µs | 2.6 µs | 16.3 µs | 16.3 µs |
| All-off line low | 13.7 µs | 2.9 µs | 31.6 µs | 58.3 µs |
| Transistor gates empty | **14.9 µs** | 3.2 µs | 34.7 µs | **61.4 µs** |

Hand calculation and simulation agree within 2%. This assumes a 100 Ω switch. A 150 Ω one gives 21 µs in the typical case.

**Why there is no firm upper limit:** only a resistor inside the driver chip pulls the all-off line low. Its maker gives 100 kΩ as typical, with no maximum. We used 71–150 kΩ. Above about 158 kΩ, the worst permitted leakage could hold the line above the guaranteed "low" level. The enable line falling is then the backup.

## Rule 1: the drive forgets which turn it is on

We held the rotor at 3.2 turns, reset the drive, and let the computer keep asking for 3.2 turns.

- The drive answered about 24–27 ms after its program started, and reported about 0.2 turns. Add 1–8 ms for the reset pin to rise again.
- It then **drove the motor three full turns** to a position it believed was 3.2.

One motor turn is 45° at the output of our arm and heavy joints, and 36° at the finger. **Three turns would be 135° at a leg.** Force-only commands do not have this problem.

**What is assumed:** our emulator resets everything on any pulse, frozen program or not. That is how we built it, so it is no evidence about short, slow or weak pulses on a real chip. What the maker's firmware does after a clean reset is the tested part.

The fix is in the robot's software: treat any reset as a loss of position, and require a fresh start. A second encoder at the output, set as `motor_position.output.reference_source`, is documented to restore the position at power-on. We did not test it.

## Rule 2: reset first, supply later

A motor winding stores energy. When the transistors turn off, that energy flows into the supply. If the supply has gone too, only the drive's small capacitors catch it.

| Joint, worst rotor angle | Battery stays | Supply cut at the same moment | Supply cut 3 ms later | Maker's limit |
|---|---:|---:|---:|---:|
| Finger, normal 5 A | 24.4 V | 44.1 V | 24.4 V | 51 V |
| Arm, normal 30 A | 36.9 V | **54.8 V** | 36.9 V | 54 V |
| Heavy, normal 60 A | 42.6 V | **57.2 V** | 42.6 V | 54 V |
| Finger, drive stuck at full voltage for 15 ms | 27.0 V | **over 200 V** | 27.0 V | 51 V |
| Arm, same | 42.6 V | **over 200 V** | 42.6 V | 54 V |
| Heavy, same | 48.8 V | **over 200 V** | 48.8 V | 54 V |

Currents are peak phase. "Stuck at full voltage" means the drive has failed that way. A healthy drive pushing on a blocked joint holds its current limit instead.

**The stuck-drive rows are the reason for the rule.** "Over 200 V" means the transistors break down first. All three stay over the limit even if the capacitors keep their full marked value.

**The normal-current rows are borderline.** They assume the capacitors keep 40% of their marked value at working voltage, which is a guess. The arm passes above about 42% and the heavy joint above about 52%.

**Order the brake first.** [Protection](../PROTECTION.md) gives the full sequence: brake, reset, then supply 3 ms later. If the drive has only gone silent, it waits until the brake grips before the reset, because a frozen motor still holds some of the load. The brake we chose needs 24 to 32 ms.

We assumed no neighbour shares the cut branch. For the stuck finger, 1 ms was too short: 54 V. A relay is usually slow enough to obey this rule by accident. A fast electronic supply switch is not.

## The drive's own current trip can be set lower

**A stuck drive reaches a high current before anyone notices.** In 15 ms the peak phase current is 32 A in the finger, 170 A in the arm and 471 A in the heavy joint.

The driver chip can stop this alone. It watches the voltage across each transistor that is on. If that is too high for 4 µs, it turns all six off and keeps them off. The level is one saved setting, `drv8323_conf.vds_lvl_mv`.

| | Normal peak | Stuck drive, 15 ms | Trip at maker's setting | Trip at a lower setting | Peak with lower setting, latest trip |
|---|---:|---:|---:|---:|---:|
| Finger, c1 | 5.2 A | 32 A | 23–77 A (940 mV) | 6–21 A (260 mV) | about 21 A |
| Arm, n1 | 30 A | 170 A | 169–405 A (700 mV) | 48–116 A (200 mV) | about 116 A |
| Heavy, x1 | 62 A | 471 A | 284–726 A (700 mV) | 81–208 A (200 mV) | about 214 A |

- **At the maker's setting the trip may never act.** At the lower one it acted at all 12 rotor angles, within 0.3 ms on the heavy joint and 3 ms on the finger.
- **The maker's firmware writes the new level to the chip**, and writes it again after a reset. We ran that in the emulator. The trip itself is only in our simulation.
- **The range is wide** because a hot transistor has about twice the resistance of a cold one. A custom board that measured current directly could trip more exactly.
- **False trips are likely in hard work. Measure where your board trips before you lower it.** *Added on 2026-12-22.* In harsh but healthy simulated work, true current passed 81 A on 173 of 200 x1 machines and 48 A on all 200 n1 machines. Those are the earliest trips at 200 mV ([current check](CURRENTCHECK.md)). With a tuned current loop and reversals spread over 4 ms it was 0 on x1 and still 187 on n1. In ordinary robot moves the highest x1 current was 58 A. Real switching noise comes on top. A false trip drops a raised arm, like any other stop.
- **It does not catch a runaway inside the current limit**, such as a wrong angle, a bad command or an output stuck at a fifth of full voltage. The outside watcher is still needed.

The x1 resistances and trip limits come from data sheets. For n1 and c1 we rely on the maker's firmware notes and a distributor listing, because Toshiba's site refused our download. The c1 chip has no published trip limits, so we guessed ±20%.

## Rule 3: noise

| Wiring, 2 m along a motor lead | Lowest reset voltage | Trips? |
|---|---:|---|
| Bare switch at the far end | 3.29 V | No |
| Transistor at the drive, unfiltered | below 0 V | **Yes** |
| Transistor at the drive, 1 kΩ and 10 nF on its input | 3.30 V | No |

**The transistor matters as much as the filter.** Noise still reaches 0.69 V at its input. One that switches on at 0.5 V trips anyway. One at 0.7 V held in simulation with no useful margin. Choose at least 1.0 V when hot.

The filter then adds 4 µs with a 1.0 V transistor and 18 µs with a 2.5 V one, from a 3.3 V signal. A 5 V signal cuts the 18 µs to 8 µs.

A trip becomes possible below 2.31 V. The 0.1 µF capacitor already on the board protects the bare wire: one motor edge moves about 4 nC, and a trip needs at least 99 nC. [VETO.md](../VETO.md) now carries this rule.

The far switch has its own weakness. If its ground sits about 1 V above the drive's, it can no longer guarantee a stop. A local filtered transistor, or the light-coupled lead in [MINCUSTOM.md](MINCUSTOM.md), avoids that. A direct static spark (about 1,200 nC) could trip either, so fit a clamp diode. Twist the pair and keep it away from motor leads.

Cable and coupling values are estimates. A nuisance trip is not harmless: a raised arm falls until its brake grips.

## A new risk to other drives

On n1, c1, x1 and r5, a drive held in reset **might block its shared CAN bus for 1.2–4 ms**. After reset the processor can switch on a 5.1 kΩ pull-down on its transmit pin when another pin is "high" (STM32G474 data sheet p. 72). These boards put their battery-voltage reading on that other pin. The transceiver then sends a continuous "busy" signal until its own time-out.

ST does not say how high is high. **We do not know if it happens.** If it does, up to about 14 frames are lost, and neighbours could hit their own time-outs. r4.11 uses other pins and is not affected. A scope on the bus settles it in minutes.

## What the reset does not cover

| Failure | Does reset stop it? | What does |
|---|---|---|
| Frozen or wrong program, bad sensor | Yes, once something outside notices | |
| Shorted transistor | **No** | Brake and supply cut. The motor still drags |
| Failed driver chip, or processor pin stuck high | **No** | Supply cut |
| Lost ground in the lead, or lead unplugged | **No**, and silently | Test at every start |
| Reset pin turned into an ordinary pin by a chip option | **No** | Supply cut. We found no code that sets it |
| Pin 2 really is ground on r4 or n1, as the maker's drawings say | **No** | Check with a meter first. Both board files say reset |
| Reset during a settings save | Stops, but may corrupt the settings (RM0440 p. 102) | Never reset while saving |
| Gravity | **No** | Brake |

The heavy joint shows why the brake matters. Already moving down at top speed, it travels another 75 to 87° (by hand) with the 24 to 32 ms brake of our [stop board](STOPBOARD.md). Starting from rest, 2.3 to 4.0°. With a 20 ms brake it is 70° and 1.6°. That is with a 37.8 N·m brake. A weaker one takes longer.

**The supply cut is a poor backup while lowering.** A heavy joint moving down faster than about 4.9 rad/s feeds the drive by itself, so a cut may not end torque ([Architecture](../ARCHITECTURE.md)). Reset does not have this problem.

## Is it good enough to drop custom hardware?

| Joint | Verdict | Why |
|---|---|---|
| Finger | **Yes, on paper, if it can take a knock** | No fall. But see the runaway below |
| Arm | **Yes, with brake, delayed supply cut and the position rule** | Falling is the hazard, and custom hardware has it too |
| Heavy leg | **Not alone** | A failed transistor or a falling leg needs a supply cut and brake. So would a custom board |
| Anything needing a certified stop | **No** | Neither this nor an uncertified custom board qualifies |

**A runaway finger does not stop in 3°.** That figure is a healthy finger at 2 rad/s. If a fault pushes at the 5 A limit until it is noticed:

| Time to notice | Finger speed | Fingertip, 50 mm out | Coasts, if nothing is in the way |
|---:|---:|---:|---:|
| 1.5 ms | 2.7 rad/s | 0.14 m/s | 6° |
| 6 ms | 11 rad/s | 0.55 m/s | 94° |
| 15 ms | 27 rad/s | 1.4 m/s | 590° |

These ignore friction while the motor pushes, so they are upper estimates. At 15 ms the shared bench, with fixed friction, also gave 27 rad/s.

So at 15 ms it hits its end stop or an object, with about 0.2 J. We have not judged whether that is acceptable. A custom board with the same time to notice has the same problem.

**What custom hardware still does better:** proof that the gates really are off, a stop input made for the job, position kept through a stop, no doubt about the CAN bus, and a more exact current trip. We found none of these to be decisive alone. Noticing faults quickly matters far more, and that does not depend on who made the drive.

## Settle it on a bench first

With one bought board and a small motor on a current-limited supply:

1. Unpowered, check pin 2 is not joined to pin 4. This matters most on r4 and n1.
2. Pull pin 2 low and record one gate and the phase current. Pass: off within 100 µs, 100 times in a row. At 100 µs a heavy joint gains 0.025 rad/s. Repeat with very short pulses.
3. Watch the CAN bus while reset is held.
4. Release it with the computer still sending the old position, **rotor free and no gearbox**.
5. Lower the current trip, then run at full normal current for hours and count false trips. Then lock the rotor, raise the current slowly and note where it trips.

We did not price these tools here. See [MEASURE.md](../MEASURE.md).

## Run it again

From `independent/commercial`:

```
bin/light python3 -B -m studies.resetstop.trace
bin/light python3 -B -m studies.resetstop.electrical
RTIMEOUT=600 bin/light python3 -B -m studies.resetstop.motor
RTIMEOUT=280 bin/light python3 -B -m studies.resetstop.trip          # after motor
bin/light python3 -B -m studies.resetstop.can
studies/resetstop/emu/cargo build --release --locked
python3 -B -m studies.resetstop.firmware          # about 12 min
bin/light python3 -B -m unittest tests.test_resetstop
```

Results are in `studies/resetstop/*.json`. Changes to the maker's emulator are listed in `studies/resetstop/emu/prepare.py`. The firmware is unchanged.

## What the review changed

Nine objections, eight valid in full. We withdrew the current-trip claim and added the leakage case, the runaway table, the transistor range, the capacitor crossover points and matching loads for 15 µs and 15 ms. The 440 A figure was an average; the peak is 471 A. The short-pulse and frozen-program results are now called assumptions. On 2026-12-23 we replaced the 20 ms brake with the slower one we chose.

Rejected, with reasons:

- **"The trip may only chop the current, because the next switching edge clears it."** The register tables limit that to the retry mode (DRV8353 p. 61, DRV8323 p. 60). The firmware uses the latched mode, and the emulator shows it writing that mode. DRV8353 p. 51 is less clear, so check it on the bench.
- **"A finger at full voltage reaches 75 rad/s in 15 ms."** With the voltage held at a right angle to the magnet, a second current builds with speed and takes up voltage. Including it gives 24 rad/s.

## What this does not show

- **That any real board stops.** Nothing was measured, and sold boards may differ from the design files.
- **How the chip treats a weak or slow reset pulse.** The emulator's reset, driver sleep and slow start clock are ours. RAM is cleared, which a real chip does not promise.
- **That the lower trip setting is free of false trips**, or that the chip trips as fast as its typical figure. No limits are published for the 4 µs. Our model trips on the busiest phase and assumes its transistor is on at that moment.
- **r4 and r5 firmware.** Only c1, n1 and x1 were run.
- **That the second-encoder fix works.** The maker documents it. We did not test it.
- **Whether the 32 kHz clock could hold the enable pins** on c1, n1, x1 and r5.
- **What impact a finger or a person can take.**
- **VESC and ODrive resets.** VETO.md covers those from drawings only.
