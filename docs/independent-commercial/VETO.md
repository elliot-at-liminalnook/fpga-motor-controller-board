# Most open drives already have a wire that can stop them

**Every moteus board has its processor's reset line on pin 2 of the debug connector. Holding that pin low should turn off all six power transistors in about 15 µs, even if the drive's program has frozen.** No soldering is needed. The VESC 6 and ODrive v3.5 drawings show the same path. This weakens the strongest argument for custom hardware, but does not remove it: reset cannot stop a drive whose chips have failed, and it is not a certified safety function.

This comes from published design files and data sheets. The times are **estimates** and **our simulation**. We have not tested a board. A later study, [Reset stop](topics/RESETSTOP.md), simulated the circuit and reset the maker's firmware in an emulator. It found **rules you must follow**, listed under "How to wire it".

## Why reset works

The processor drives two lines into the gate driver, the chip that switches the power transistors. One is **enable**. The other is **all-off**, which turns off all six transistors when low.

1. While reset is low, the processor lets go of its pins ([STM32G4 manual](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf), p. 348). This needs no software.
2. The driver has its own 100 kΩ resistor to ground on every input, so both lines fall ([DRV8353](https://www.ti.com/lit/ds/symlink/drv8353.pdf) p. 12, [DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf) p. 14).
3. All-off low means all six transistors off (DRV8353 p. 30, DRV8323 p. 32).

moteus relies on the same fact. A comment in its firmware says the pull-downs hold the driver off while the pins are in reset (`fw/moteus_hw.cc:745-751`).

**Reset is better than pulling enable low.** On the DRV832x family, enable alone lets the outputs follow the inputs for 50 µs. The gates can then float for up to 400 µs, possibly with a transistor still on (DRV8323 p. 51). Reset drops all-off first.

| Way to stop | Time to transistors off | Speed gained by a runaway heavy joint |
|---|---:|---:|
| Hold reset low, moteus | about 15 µs, or 61 µs with worst leakage | 0.004 rad/s |
| Hold reset low, VESC 6 MK5 | about 15 µs, estimate | not calculated |
| Pull only enable low, DRV832x | up to 400 µs, data sheet | 0.1 rad/s |
| Cut the supply and drain it, from [Architecture](ARCHITECTURE.md) | about 8 ms, estimate. **May never happen while lowering a load** | 2.1 rad/s |
| Certified torque-off drive we priced (Everest XCR) | 6.3 ms, maker's figure | 1.6 rad/s |
| Other certified drives, from [Market](MARKET.md) | 4.8–50 ms, makers' figures | not calculated |

The speeds include gravity helping the fault. They leave out the time to notice it, which is far longer: about 1 to 3 ms if the drive reports it, and 9 to 65 ms if a watcher must find it alone ([Protection](PROTECTION.md)).

Most of the 15 µs is the outside switch discharging the 0.1 µF capacitor on the reset line. We assumed 100 Ω for the switch, 30 pF of stray capacitance on moteus (100 pF elsewhere) and 1 µs for the transistors. **There is no guaranteed maximum**, because the 100 kΩ is a typical value with no published limits.

**A quick reset does not limit every current peak.** In the project's own frozen-clock test the peak was 74.38 A, although the transistors were already off after about 19 µs. A 15 µs reset would hardly have lowered it. Only a 1 µs stop held it to 38.01 A ([Claims](CLAIMS.md), section 9).

## What each board offers

| Board | Enable or all-off reachable? | Reset reachable? | Least change |
|---|---|---|---|
| SimpleFOCMini v2.2, Shield v4.1, DriveShield v1.8 | Yes, on a header, 4.7 kΩ pull-down | No processor on board | Put a switch in the enable wire |
| moteus r4.3–r4.11, n1, c1, x1, r5 | No pad, pin, jumper or resistor | Debug connector pin 2 | Plug in one cable |
| VESC 6.4, 6.5, 6 MK5 | No connector. MK5 adds a 10 kΩ pull-down | Debug header P7 pin 1 | One cable, if the header is fitted |
| VESC 4.12 | No | Debug header P2 pin 5 | Same |
| ODrive v3.5 | No. One line serves both motors | Debug header J2 pin 6 | One cable. Stops both motors |
| Mini Cheetah driver V4 | No | Programming connector | One cable |
| Cheap FOCer 2 | **Pulled up** by 2.2 kΩ (R25) | Debug header P5 pin 5 | Reset, but only the input pull-downs hold it off |
| ST B-G431B-ESC1 | Driver has no enable pin | Capacitor C21, or the break-off board | Solder one wire. About 60 µs |
| ODRI micro driver v2 | No | Reset button B1 | Solder one wire. Reset state of its processor not checked |
| Tinymovr R5.2, M5.1 | Unknown. Its repository has mechanical drawings only | Unknown | Supply cut |
| VESC 6 MK6, ODrive S1 and Pro, RobStride | Unknown. We found no schematic | Unknown | Supply cut |

We traced the moteus, VESC 4.12, Cheap FOCer, Mini Cheetah and ODRI nets by script. We read the others from PDF drawings. The three VESC 6 drawings are archived copies because the maker's links are dead. moteus documents its debug connector as a product feature. We have not confirmed that sold VESC boards have the header fitted.

## What happens today if the processor stops

| Firmware | Hardware watchdog | Timer stop input |
|---|---|---|
| moteus | None as shipped. Our firmware patch adds one that acts within 0.2–1.1 ms, [in emulation only](topics/WATCHDOG.md) | None possible. The pins that switch the motor's transistors on and off (PWM, very fast on-off pulses) share only general-purpose timers. Those have no input that can force the pins off without the program |
| VESC | Yes. Resets 8–18 ms after a freeze, or 2–33 ms over the chip's clock range | Off on Trampa VESC 6 builds (`mcpwm_foc.c:245-262`) |
| ODrive v0.5.6 | None found in its own source | Off (`tim.c:141, 349`) |

A watchdog is a timer that resets a frozen processor. The timers that switch the motor run without the program, so a frozen loop can leave the last voltage applied. moteus does switch off when it detects a crash, but a silent freeze is not a crash.

The VESC 6 MK5 has an unused option. COMM connector pin 7 reaches processor pin PA6, which can be a timer stop input ([STM32F405](https://www.st.com/resource/en/datasheet/stm32f405rg.pdf) p. 64). It needs rebuilt firmware, and faulty firmware could undo it.

## Least change, ranked

1. **Use a connector pin.** SimpleFOC enable, or reset on moteus, ODrive v3.5 and VESC.
2. **Solder one wire.** ST and ODRI boards.
3. **Change a resistor.** Remove R25 on the Cheap FOCer 2. No other board gains from a resistor change alone.
4. **Interrupt the supply.** Works on any drive but is slower. None of the boards we read has a separate feed for the gate driver, so this cuts the whole drive.

Do not solder to the moteus enable or all-off lines. The processor would fight the outside switch. On c1, n1, x1 and r5 those pins share a 3 mA limit ([STM32G474](https://www.st.com/resource/en/datasheet/stm32g474ce.pdf) p. 72).

## How to wire it

Use a transistor that pulls to ground, mounted close to the drive. **Give it a filter, 1 kΩ and 10 nF on its input, and pick one that switches on at 1 V or more when hot.** Without both, noise from the motor wires tripped it in our simulation. On moteus connect pin 2 (reset) and pin 4 (ground), and leave the other pins open.

**Check pin 2 on r4 and n1 with a meter first.** The maker's [pinout drawings](https://mjbots.github.io/moteus/reference/pinouts/) label it ground on those two boards, but the schematic and board files connect it to reset. The c1 drawing agrees with the files. With the board unpowered, pin 2 should not read as a short to pin 4.

- **Hold it low until a person restarts the robot.** A released drive boots into its stopped state but will obey the next motion command.
- **Never send a short pulse to a DRV8301 board.** An enable pulse of 10–20 µs can lock up the driver ([DRV8301](https://www.ti.com/lit/ds/symlink/drv8301.pdf) p. 20).
- **Test it at every start.** A broken wire leaves the drive running with no warning. When reset is held, the drive should vanish from the bus. That proves the reset, not that the transistors are off.
- **Cut the supply 3 ms after the reset, never before or together.** Otherwise a stuck drive's motor energy can push the supply over 200 V.
- **Treat every reset as a loss of position.** The drive forgets which motor turn it is on, and an old position command then drives it whole turns away.
- **Do not reset during a settings save.**
- **Keep the voltage clamp and brakes.** With the transistors off, a turning motor can still push energy into the supply, and a raised arm will fall.

## What reset does not cover

| Failure | Reset | Supply cut |
|---|---|---|
| Frozen or wrong program, stopped clock, bad sensor | Stops it | Stops it, unless the joint is lowering its load fast |
| Processor pin damaged and stuck high | No | Yes |
| Gate driver failed | No | Yes |
| Power transistor shorted | No | Yes, though a turning motor will still drag |
| Program has turned the reset pin into an ordinary pin (STM32G4 only) | No | Yes |
| Program has started the 32 kHz clock on the moteus enable pins (c1, n1, x1, r5) | Uncertain | Yes |

We found no code in moteus that does either of the last two. **Use both methods, and order the brake first on any joint that carries a load.** Brake, then reset, then the shared supply cut 3 ms after the reset for failed parts. A reset or a cut lets the load fall until the brake holds. [Protection](PROTECTION.md#the-stop-sequence) says when to wait for the brake before the reset.

**A loaded joint that is lowering needs a brake above all.** If the motor is returning power, the drive stays awake after a supply cut: from about 4.9 rad/s on the heavy joint with an x1. A reset works at any speed, but the joint then falls until the brake holds ([Architecture](ARCHITECTURE.md), [Protection](PROTECTION.md)).

- **Reliability.** False resets are a new risk. The threshold is about 1 V, so noise or a ground shift on a long wire could stop a joint. A reset also discards the drive's running state. We have no failure rates.
- **Warranty.** The [mjbots policy](https://mjbots.com/pages/warranty-policy) excludes mis-wiring and misuse. It does not mention this use of the debug connector. [ODrive's terms](https://odriverobotics.com/terms-of-sale) exclude alterations. We did not find Trampa's terms.
- **Certification.** None. The makers do not offer reset as a safety function. Where a certified stop is required, buy a drive that has one.

## What a maker could add in one revision

Draft request, **not sent**:

> Please add a 4.7 kΩ resistor in series with each of the enable and all-off lines, between the processor and the gate driver. Bring the driver side of both to a two-pin "inhibit" connector. Please also document reset as a supported way to hold the drive off.

With 4.7 kΩ, the all-off line still reads 2.9 V when high, against 1.5 V needed. An outside switch would sink only 0.7 mA per line. That is two resistors and a connector.

## What this changes

- **"No outside stop on moteus" is no longer right.** The other reports now say so. The project's [Revision C interface note](../rev-c/BUYER-INTERFACE.md) is right that no contact reaches the driver lines directly, but it did not consider reset.
- **A bought drive can now be stopped one joint at a time.** The earlier plan cut a whole supply branch.
- **What remains for custom hardware** is a small supervisor with one output per drive, plus the shared supply cut and clamp. Lack of a processor-independent stop no longer justifies a custom motor controller by itself. Nor does lack of a processor-independent current trip: the driver chip on moteus has one, set by a saved value ([Reset stop](topics/RESETSTOP.md)). It is less exact than a purpose-made trip, and may act too late on fingers and arms. At its lowest level it may also stop healthy work, so measure it first ([current check](topics/CURRENTCHECK.md)).

**What would overturn this:** a bench test in which a moteus drive with a frozen program keeps driving its motor while pin 2 is held low.

## Reproduce

From `independent/commercial`:

```
bin/light python3 -I studies/schematics/fetch.py      # downloads, about 100 MB
bin/light python3 -B studies/schematics/trace.py      # boards.json
bin/light python3 -B studies/schematics/timing.py     # timing.json
bin/light python3 -B -m unittest tests.test_schematics
```

Addresses and hashes are in [receipts.json](../../independent/commercial/studies/schematics/receipts.json). Drawings read by eye are listed in [by_eye.json](../../independent/commercial/studies/schematics/by_eye.json). The tests confirm that their labels are on the named page, not that we followed the wires correctly. moteus files are from commit `dfd74db`. Written 2026-12-21 23:15 UTC, corrected 2026-12-22 04:36 UTC and 2026-12-23. The first version left out gravity, the noise filter and the order of reset and supply cut. The second left the brake out of that order.
