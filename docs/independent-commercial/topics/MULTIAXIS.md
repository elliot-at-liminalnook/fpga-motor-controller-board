# Computing does not justify custom hardware for a hand. Force control is untested.

Corrected 2026-12-21 23:54 UTC after an independent review. No motor, drive or board was used. **We have no measurements of our own.**

**One ordinary processor has enough computing for a finger's four motors.** The easier bought route is a servo per joint: motor, gears, sensor and drive in one case. Three candidates remain for a 16-joint hand:

- **Feetech HLS3915M, about $650.** It accepts a torque target, weighs 36 g and measures 20 × 34 × 23 mm. Its peak torque is borderline on paper. Test this one first.
- **Feetech STS3215 (7.4 V), about $320.** Its peak torque is likely enough, but it is larger and its sheet lists no torque mode.
- **Dynamixel XM430-W350, about $5,040.** The only one whose maker's graph clearly covers the job. It weighs 82 g.

**This ranks servos by peak torque. For light touch the order reverses:** in our [finger study](FINGERS.md) the weaker XL330 scored 81% and a different STS3215, the 12 V one, 48%. Decide which job matters before buying. All these servos are closed designs, so they fit the owner's open-source direction poorly.

**The XC330 we first suggested is withdrawn.** It fails on its maker's own graph. Add about $100 to any route for a supply, cut-off switch, fuses and cable (estimate).

## Which servo can do the finger job

The project's synthetic job is 0.28 N·m continuous, and 0.70 N·m peak while turning at 2 rad/s. It is an example, not a measured hand.

| Servo | Torque at 2 rad/s | Peak | Continuous | Torque command |
|---|---|---|---|---|
| XM430-W350 | 2.22 N·m, graph | **meets** | no rating found | yes |
| STS3215, 7.4 V | 0.73–1.12, estimate | likely | 0.49 rated, meets | none listed |
| HLS3915M, 12 V | 0.68–1.04, estimate | borderline | 0.44 rated, meets | yes |
| XM335-T323 | 0.60, graph | **fails** | no rating found | yes |
| XC330-M288 / T288 / T181 | 0.55 / 0.53 / 0.38, graph | **fail** | no rating found | yes |
| ST3215-C046 at 6 V | 0.43–0.66, estimate | unlikely | 0.30 rated, meets | none listed |
| XL330-M288 | stalls at 0.52 | **fails** | no rating found | yes |

*Label: documented by vendor, read from pictures to about 0.01 N·m, plus estimates. Inputs: [servos.csv](../../../independent/commercial/studies/multiaxis/servos.csv), [graphs.csv](../../../independent/commercial/studies/multiaxis/graphs.csv).*

- **Do not draw a straight line from stall torque to top speed.** On five Dynamixel graphs, real torque at 2 rad/s was 61–93% of that line. We applied the same range to the Feetech servos. HLS3915M needs 62%, STS3215 needs 58%.
- **The XC330-M288 at a published hand's 550 mA limit** gives about 0.19 N·m while turning, not 0.28. That needs 0.75 A. A still hold could differ, because it measures supply current.
- **Feetech servos switch off** after 2 s above 80% of stall by default. The ST3215 types also trip at 2 A. Both candidates stay below these at 0.70 N·m. The C046 at 6 V does not leave room: 78% of stall, 86% for a weak unit, and 2.1 A.

**A torque command is not force accuracy.** Our [torque sensor study](TORQUECELL.md) simulated a geared finger servo and found 0.075 N·m of error when torque is judged from current. On a 35 mm finger that is about 2 N. The project proposes a 0.1 N change. A finer current sensor does not remove gear friction; a load cell may.

## Computing is not the limit

FOC (field-oriented control) turns phase currents into torque and corrects it thousands of times a second. We ran compiled code in emulators of a 170 MHz STM32G474.

| Code, per motor | Cycles | Time | Motors at 20 kHz | At 10 kHz |
|---|---:|---:|---:|---:|
| Our lean joint step | 453 | 2.7 µs | 9 | 19 |
| Revision E current control (`e77d0b5`), plain | 1,263 | 7.4 µs | 3 | 7 |
| Revision E with every extra | 2,277 | 13.4 µs | 2 | 4 |
| Complete moteus step (first round) | 3,343 | 19.7 µs | 1 | 2 |
| SimpleFOC, unmodified source, maths only | 1,873 | 11.0 µs | see below | see below |

*Label: vendor and project code executed in emulation; the lean step is ours around moteus maths. Motor counts are estimates: control gets 60% of the time, plus 60 cycles per motor for converters, timers and sensors.* Code must run from fast memory. From flash, eight joints took 6,156 cycles instead of 3,719.

**SimpleFOC waits for each angle sensor, and that wait dominates.**

| Angle sensor link | Wait per motor | Fastest loop, four motors |
|---|---:|---:|
| I2C, 400 kHz (AS5600) | 120 µs | 1.9 kHz |
| I2C, 1 MHz | 48 µs | 4.2 kHz |
| SPI, library default 1 MHz | 33 µs | 5.6 kHz |
| SPI, 10 MHz | 4.2 µs | 15.9 kHz |

*Label: estimate from bit counts and the library source, with nothing else running.* The AS5600 preset has one fixed address, so four sensors need four buses or a multiplexer. **No firmware here runs four motors at 20 kHz on this chip.** It would have to be written, with sensor reads that do not wait.

**TI has done six motors on real hardware**, on another chip. Its F28P65 board runs 12 mm motors with a 16 kHz loop, at 7.41 µs per motor ([TIDUFG6B](https://www.ti.com/lit/pdf/tidufg6), p. 28). [TI does not sell the board](https://www.ti.com/tool/TIDA-010992); it publishes the files.

## Small motors need fast switching, which squeezes current readings

TI says to switch these low-inductance motors above 50 kHz (p. 25). At 16 kHz the unloaded motor saw about 1 A of peak ripple, against a 0.4 A rating. TI switches at 64 kHz, controls every fourth cycle and reads the motors in turn.

Cheap drivers show current only while their low-side switches are on. This is how many motors fit in one such window:

| Switching, duty | STM32G474 | STM32H743 | F28P65 | RP2350B |
|---|---:|---:|---:|---:|
| 20 kHz, 90% | 11 | 6 | 6 | 0 |
| 50 kHz, 90% | 1 | 0 | 0 | 0 |
| 64 kHz, 90% | 0 | 0 | 0 | 0 |
| 64 kHz, 80% | 5 | 2 | 3 | 0 |
| 64 kHz, 60% | 15 | 8 | 9 | 0 |

*Label: estimate, with 1.5 µs assumed for settling and three readings per motor.* At 64 kHz, duty must stay below about 87%, or 52% on RP2350B. Reading motors in turn helps the count, not that limit. Timer outputs allow 11, 9, 12 and 8 motors, before pin conflicts. A 64-pin Nucleo realistically has pins for about four.

## What 16 joints cost

| Route | Likely | Range | Motor included? | Main catch |
|---|---:|---:|---|---|
| STS3215 servos | $322 | 277–372 | yes | large; no torque mode listed |
| HLS3915M servos | $650 | 645–1,060 | yes | peak borderline |
| Brushed gearmotors, 20 mm | $902 | 785–1,010 | yes | peak borderline; no ready torque loop |
| XM430-W350 servos | $5,038 | 5,026–5,396 | yes | heavy; maker's US shop sold out |
| 4 Nucleo + 16 SimpleFOCMini | $330 | 246–648 | no | no current reading; slow I2C sensors |
| 4 Nucleo + 16 DRV8317 boards | $650 | 524–904 | no | current outputs unconfirmed; firmware to write |
| 16 moteus c1 | $1,040 | 976–1,104 | no | best supported; 38 × 38 mm each |
| Own four-motor board | $369 | 235–657 | no | must be designed; outside current scope |
| Project Revision C card, lean to protected | $2,066 | 1,456–3,147 | no | unbuilt |
| Same, protected, with gateways | $3,369 | – | no | unbuilt |
| Project paired FPGA, protected, with gateways | $3,901 | – | no | unbuilt |

*Label: shop pages and search listings seen 2026-12-21, plus estimates. Other routes and every line are in [prices.csv](../../../independent/commercial/studies/multiaxis/prices.csv). Shipping, tax, spares and labour are left out.* "No" rows still need motors and gears, and we found no price for a finger-size brushless gearmotor. The project cards include protection and logging that cheap boards lack. The FPGA row compares cost only, not performance.

**Smaller brushed gearmotors do not work here.** Pololu advises at most 0.20–0.25 N·m, even briefly, for its micro gearboxes. The 20 mm size allows 0.49 N·m continuous.

## Put one processor in each finger

If one processor fails, a finger-sized group loses four joints and leaves three of four fingers. One processor for the hand, or one per joint position, can stop all four. Separate drives lose one joint. A shared supply or bus still stops everything. *(Estimate, by counting.)*

## A watchdog that only switches off lets the finger run on

If the processor hangs, its last switch settings may stay on. We simulated TI's motor without friction for 0.2 s. We used 100:1 gears, because TI's 16:1 gives only 0.045 N·m. Each row is the worst of 24 starting angles.

| Response, 10 ms after the hang | Brushless, from rest | Brushless, from 2 rad/s | Brushed, from rest | Brushed, from 2 rad/s |
|---|---:|---:|---:|---:|
| Nothing | 2.2° | 2.4° | 54° | 76° |
| All switches off | 37° | 38° | 48° | 71° |
| Windings joined through low-side switches | 2.4° | 2.8° | 2.7° | 4.4° |

*Label: our simulation, one pole pair. Real friction will shorten the coasting rows.*

- **Doing nothing** holds a brushless finger, but one winding stays energised and may overheat.
- **Switching off** stops heating and pushing, not travel. The DRV8316C and DRV8376 off pins do this (datasheets p. 53 and p. 45).
- **Joining the windings** limits travel best on a brushed motor: 3 to 4° instead of 54 to 76°. On a brushless one it moves about as far as doing nothing, but ends the current that the stuck switches drive. *Corrected on 2026-12-23.* It does not hold a load. On DRV8316C it needs all three high inputs low and all three low inputs high (p. 20), so a separate watchdog needs a few logic gates. High current can flow while braking.

Choose the response by what the finger must not do. For travel, brake first and then switch off.

## What to do

1. Buy **one** HLS3915M-C001 (12 V) and **one** STS3215 in its **7.4 V version**, about $70 with an adapter. The shop lists the 7.4 V and 12 V versions together, so check which one you order. **They need different supplies:** use an adjustable bench supply, connect one servo at a time, and set the voltage before you plug it in. Measure torque at 2 rad/s, heat after ten minutes, backlash and fingertip force error.
2. If only torque fails, try one XM430-W350. If only force error fails, add a load cell before changing the drive.
3. Go brushless only if servos are too big or too slow. Start with one finger at 10 kHz or below, and expect to write firmware.
4. If wiring then blocks you, an ordinary four-to-six motor board is the missing part. Nothing here shows that it needs an FPGA.

## What the review changed

All ten objections held, at least in part. The straight-line torque error, the mismatched price and torque sheet, and the watchdog result now have tests. One suggestion did not hold: $32 micro gearmotors on three-channel boards. Their gearboxes are too weak, and [that board](https://www.pololu.com/product/5084) senses current on only two channels.

## What this does not show

- **Force control, heat, noise or wear of any servo.** Feetech's HLS3915M graph is a perfect straight line, so it may be calculated, not measured.
- That Feetech servos lose torque as Dynamixel ones do. That range is borrowed. The Dynamixel graphs do not state their voltage; we matched it by speed.
- That paired or FPGA control performs better or worse. We compared cost only.
- A proven worst-case time. Cycles are the longest of 20 calls. Only the STM32G474 has a cycle model here; TI's code was not run.
- Real pin assignments, bus traffic, or noise between motors.
- TMC4671, TMC6300 and TMC9660. Their datasheets would not download.
- That no four-to-eight motor board is on sale. We and the reviewer found none in short searches.

## Repeat it

From the repository root, run `measure.py`, then `study.py`, in `independent/commercial/studies/multiaxis/` through `independent/commercial/bin/light python3 -B`. `graphs.py` re-reads the pictures if you download them. Results are in [cycles.json](../../../independent/commercial/studies/multiaxis/cycles.json) and [study.json](../../../independent/commercial/studies/multiaxis/study.json). Checks: `bin/light python3 -B -m unittest independent.commercial.tests.test_multiaxis`.
