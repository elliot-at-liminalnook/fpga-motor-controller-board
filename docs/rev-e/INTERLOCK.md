# Voltage feedback can arrive after a brake is needed

**Retain an independent fast voltage path, a local way to contain energy and separate load support.** The numerical example reaches its voltage limit before the modeled brake request can start. A software overvoltage setting is neither the hardware rating nor a substitute for an energy sink. The same loss of charge acceptance belongs in the tests for a custom drive and for a purchased one.

[Voltage calculation](../../reve/lab/brake_room.py) · [128 conditions](../../reve/evidence/brake-time.csv) · [Inputs and calculation checks](../../reve/evidence/brake-room.json) · [Connector audit](../../reve/evidence/n1.json)

## The motor can return energy faster than a filtered sensor responds

**There is time for at most six readings in this example. Even a full voltage step would require 19.** Suppose an external load keeps the synthetic H motor turning at 96 rad/s as it brakes at 60 A of phase amplitude. The [power balance](COMMERCIAL.md#sharing-a-brake-creates-a-second-limit) gives 250.2 W after winding heat. Use that as a constant injection into an ideal, isolated 470 µF bank. The design challenge is to keep the local supply below 54 V. None of these assumptions specify the capacitor, motor or fault rate of a shipped controller.

The energy to rise from 50.4 V to 54 V is half of 470 µF times (54² − 50.4²) V², or 88.32 mJ. At 250.2 W that takes **353.01 µs**. At 15 kHz the sample period is 66.67 µs. Start the filter at the initial voltage. Each new reading moves it one fifteenth of the way to the new voltage. Even replacing all six readings by 54 V gives only 54 − 3.6 × (14/15)⁶ ≈ 51.62 V. The actual ramp yields a smaller value.

| Initial supply | Time to 54 V | Maximum samples | Highest filtered voltage by 54 V | Earliest possible activation below limit? |
|---|---:|---:|---:|---|
| 33.6 V | 1,678 µs | 26 | 45.23 V | No |
| 37.8 V | 1,397 µs | 21 | 46.06 V | No |
| 42.0 V | 1,082 µs | 17 | 47.19 V | No |
| 50.4 V | 353 µs | 6 | 51.10 V | No |

These readings are for the 53 V feedback setting below. The simulation aligns the last sample exactly with the voltage limit. With increasing input this also makes every preceding sample as high as possible. A separate iteration over 32 sample phases per condition checks the bound and direct convolution to 10⁻⁹ V. Across two sample rates, four voltages, four powers and four capacitances, 88 of 128 conditions allow no warning. These deliberately varied examples do not describe the incidence of real failures.

At 50.4 V, over 4.23 mF would be needed **just to start** the modeled feedback at this power with the most favorable phase. That figure gives no room for growing current or absorbing the rest of the stop. The filter begins with a valid reading, the drive remains engaged, the bus sensor is ideal and the source stops accepting energy instantaneously. Switching, magnetic energy release, cable inductance, resistance, supply response, other loads and physical sensor dynamics require separate tests. Reproduce the current tail in the [prior circuit comparison](../rev-c/ISLAND.md) before comparing a new energy path.

## The controller has more than one braking path

**A configured early response can matter more than the peak rating.** I inspected the public mjbots firmware at `dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5` without executing it. These [initializers](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_structs.h#L517-L526) precede stored or user configuration. A unit may use other values. The [family definitions](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/moteus_hw.cc#L431) and [source digests](../../reve/evidence/brake-config.json) fix the scope.

| Controller | [Published absolute maximum](https://mjbots.github.io/moteus/reference/hardware/#electrical-limits) | Initial fault setting in source | Initial feedback onset |
|---|---:|---:|---:|
| c1 | 51 V | 54 V | 51 V |
| n1 | 54 V | 56 V | 53 V |
| x1 | 54 V | 56 V | 53 V |

The [overvoltage comparison](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L1781-L1791) uses the unfiltered reading in active modes. The table's earlier response uses the [position-control path](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L1432-L1493) and the [faster bus filter](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L1896-L1903). The [filter definition](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_control.h#L39-L53) gives a weight of 1,000 divided by the switching rate in hertz. The [source also provides anticipatory braking](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo_structs.h#L655-L671) with an explicit return power setting. That feature starts disabled in this source. The screen isolates the voltage-based response. An external sink or an earlier configured action changes the experiment.

**Extra motor heating also costs current capacity.** In an ideal sinusoidal motor, current along the magnetic field is called d-axis current. The perpendicular q-axis current makes torque. Neglect magnetic saturation and saliency. With 39 mΩ per winding, absorbing 460.8 W mechanically through copper alone requires √(460.8 / (1.5 × 0.039)) = 88.75 A of total current amplitude. Keeping 60 A for braking then requires another 65.40 A on the d axis. At a hypothetical 72 A vector ceiling the same task still returns 157.54 W. This is a thermal and electrical demand calculation. No permission to demagnetize a rotor, exceed current limits or depend on winding heat follows from it.

## Check the connector even when the file format changes

**The n1 drawings show the same direct-stop limitation as the earlier c1 and x1 audit.** The [C checker](../../revc/buyer_interface.py) inspected KiCad files. The same upstream tree supplies the n1 in EAGLE format. The [new reader](../../reve/lab/n1.py) reconciles 617 declared connections on 104 networks in each schematic and board pair. It checks 12 driver pins across ten networks against independent manufacturer tables. The [current copy](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/hw/n1/moteus_n1.sch) and [r1.3](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/hw/n1/r1.3/moteus_n1.sch) agree on these ten networks. The files differ elsewhere. Do not treat them as interchangeable releases.

| Function | ST controller pin | Texas Instruments driver pins | Additional direct connection |
|---|---|---|---|
| Enable | PC14, pad 3 | 31 | None |
| Three low-side inputs tied together | PC15, pad 4 | 33, 35, 37 | None |
| Three high-side inputs | PA0 through PA2, pads 8–10 | 32, 34, 36 | None |
| Fault output | PB13, pad 26 | 26 | R26 |
| Four configuration lines | PC13, PC11, PB0, PC10 | 28, 27, 30, 29 | R25 on data out |

[Exact pin list](../../reve/evidence/n1-control.csv) · [ST DS12288 Rev 6, p. 49, Fig. 5, UFQFPN48](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=49) · [TI SLVSDY6A, pp. 6–7, DRV8353S 40-pin](https://www.ti.com/lit/ds/symlink/drv8353.pdf#page=6). The driver is U7, DRV8353S despite older names on the four configuration signals. The printed chip connections give no direct independent enable input at a connector. This check does not trace continuous copper, indirect paths through other circuitry or actual units. The [n1 design notes](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/hw/n1/DESIGN.md) also mention 51 V and peripheral budgets that differ from the [storefront](https://mjbots.com/products/moteus-n1) and manual. Verify revision and auxiliary current before relying on external sensor power.

Reproduce using [these instructions](../../reve/README.md). The team inspected public files from mjbots Robotic Systems LLC and contributors, under the [Apache 2.0 license](../../revc/reference/mjbots/LICENSE). The pinned Git tree and local SHA-256 receipts verify the captured inputs. There is no upstream signature claim or redistribution of the vendor board files.
