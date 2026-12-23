# You can buy a fast certified torque cut-off for $645, and some cheap open drives may already have an uncertified one

**The strongest reason for custom hardware was removing motor torque without trusting the drive's own software. Bought drives offer that in two ways.**

1. **A certified input, called Safe Torque Off (STO).** Twelve of the 64 entries have a hardware torque cut-off. Five of those are certified, have a public price and need no quote: Nanotec at €316, maxon at €453.78, and Novanta at $479.33, $577.10 and $645.22.
2. **The processor's reset line, on cheap open drives.** On every published moteus design (boards from $69), pin 2 of the debug connector reaches it. Holding that pin low should turn all six power transistors off in about 15 µs, or 61 µs with the worst leakage the data sheets allow. There is no guaranteed maximum. The VESC 6 and ODrive v3.5 drawings show the same path. This is our simulation from design files. It is untested and not certified. [Reset stop](topics/RESETSTOP.md)

What limits them:

- **Speed and current decide which certified drive suits which joint.** Published reaction times run from under 4.8 ms to 50 ms. In our simulation a stuck full-torque fault must end within about 7 ms on the example arm and 11 ms on the example leg, including the time to detect it. The €316 Nanotec takes up to 50 ms, too slow for both. The $645.22 Novanta Everest is the only one of the five shown to have both the speed and the peak current.
- **The certified drives are closed.** You cannot read or change their firmware, and we cannot simulate it faithfully. The owner prefers open designs, so choose one only where a certificate matters more.
- **Something else must notice the fault.** Neither input detects anything by itself. Our simulated outside watcher takes 9 to 65 ms, usually too slow for both limits ([Protection](PROTECTION.md)).
- **Neither absorbs returned energy.** In Revision E's older braking example (50.4 V, 470 µF, one joint) the supply passes 54 V after 0.35 ms. In its newer one (42 V, three joints braking) it passes 47 V after 0.91 ms. Both are long before a certified cut-off acts.
- **Neither holds a load.** A joint that can fall still needs a brake.

[Full table (CSV)](../../independent/commercial/market/market.csv) · [Same table with quotes (JSON)](../../independent/commercial/market/market.json) · [Download receipts and hashes](../../independent/commercial/market/receipts.json) · [Checker](../../independent/commercial/market/check.py)

## How far to trust this

This is a reading of public pages on 2026-12-21. We bought, ran and measured nothing, and every rating is the vendor's own.

- The table has 64 products and 13 fields each. **591 of 832 cells are "unknown"**: we did not find the value or could not open the page. Unknown does not mean the product lacks it.
- 166 cells carry a quote that a script finds in our stored copy of the page or manual. That shows the words are there, not that we read them correctly.
- Three cells, on the reset lines, come from tracing the makers' design files.
- 26 cells came from live pages we could read but not store. 46 came from a search index and may be out of date. Prices marked † are from the index. Check them before relying on them.
- **Current ratings are not comparable as printed.** A 60 A crest sine wave is 42.4 A rms (root mean square, the heating equivalent). Novanta states crest. Synapticon and Nanotec state rms. maxon, TI, Damiao and Holybro do not say on the pages we read, so do not convert them.

## Drives with a hardware torque cut-off

STO removes gate power, so the motor cannot be driven whatever the software does. SIL 3 and PL e are safety ratings given after independent assessment. "Acts within" starts when the input drops, so it leaves out fault detection.

| Drive | Price for one | Current, as the maker states it | Volts | STO input | Acts within |
|---|---:|---|---:|---|---:|
| Nanotec N6-2-2-1-S | €316.00 | 6 A rms, 18 A rms peak | 12–57.6 | X3 pins 1 and 5, certified by its manual | 50 ms |
| maxon EPOS4 60/20 STO | €453.78† | 20 A, 40 A under 15 s, convention not stated | 9–72 | Yes, certified. Pin not read | unknown |
| maxon EPOS4 50/15 | €476.41 | 15 A, 30 A under 60 s, convention not stated | 8–56 | Two inputs, **not certified** | unknown |
| Novanta Denali NET | $479.33 | 5 A crest, 10 A for 1 s | 5–60 | STOA, STOB, certified (TÜV 01/205/5976.00/24) | 9.5 ms |
| Synapticon Circulo 7 | about €485†, quote | 8 A rms, 24 A rms peak | to 60 | Yes, also drives a brake | 10 ms |
| Novanta Capitan NET | $577.10 | 10 A crest, 20 A for 1 s | 5–60 | Pins 33 and 34, certified by its manual | 5.1 ms |
| Novanta Everest NET | $645.22 | 45 A crest, 60 A for 1 s | 8–80 | Pins 33 and 34, certified (TÜV 01/205/5974.00/24) | 4.8 ms |
| AMC FE060-25-EM | quote | 25 A, 50 A (35.3 A rms) for 2 s | 10–55 | T1, T2, T3 | unknown |
| Copley NES-090-70 | quote | 24.8 A rms, 49.5 A rms for 1 s | 9–90 | J2 | unknown |
| Technosoft iPOS4808 STO | quote | 8 A crest, 20 A for 2.5 s | unknown | STO1±, STO2± | 30 ms fault time |
| Technosoft iPOS4850 STO | quote | 45 A rms, 64 A rms for 13 s | unknown | STO1±, STO2± | unknown |

**A certificate covers only the hardware versions it lists.** We read two from the testing body TÜV Rheinland: Everest NET version B and Denali NET version E, both valid until 2029-09-26. Novanta's product pages still call these two pending, which is out of date. For Capitan, Nanotec and maxon we rely on the maker's manual or chart. Check the version before buying.

Elmo's Platinum Twitter also has a hardware-only STO option, by quote. The [Everest](https://drives.novantamotion.com/evs-net/product-description) 45 A needs a case below 60 °C, and its 60 A needs a case below 35 °C. The [Nanotec manual](https://www.nanotec.com/fileadmin/files/Handbuecher/Motorsteuerungen/n6/safe-torque-off/N6_Functional_Description_STO_V1.0.7.pdf) gives the 50 ms as a maximum.

**The Everest meets the 60 A that Revision E asks of its heavy joint, for one second.** Revision E also tests 60 A for two seconds, which this rating does not cover. The Everest and Capitan NET versions plug into a carrier board. We read the safety manual for the NET versions only. The maker points buyers who want a ready-to-use unit to the [XCR version](https://drives.novantamotion.com/evs-net/product-description), $797.90 for Everest. That version is slower, [under 6.3 ms](https://drives.novantamotion.com/evs-xcr/safe-torque-off-sto). Versions with only an SPI chip-to-chip link, called CORE, list at $616.56 for Everest and $427.53 for Capitan. We did not read their safety manuals. The separate Everest Safe costs $764.77 and takes up to 25 ms.

**None of these is shown to have open firmware.** You could set their parameters, not inspect or change their control code. We did not check their licences one by one.

## What the reaction time means

A fault does not hold speed steady. It accelerates the joint, so travel grows with the square of time. These results are **our simulation**, on synthetic example joints, with a drive stuck at full torque in the direction gravity pulls.

**These distances count only until torque ends.** The joint then coasts until a brake holds it. With the slower Everest version (6.3 ms) and a 20 ms brake, the heavy example joint travels about 9° in all if it starts at rest. **If it was already lowering its load at 6.25 rad/s, it travels about 59°.** With the 24 to 32 ms brake we now expect, that becomes 11 to 15° and 64 to 76°. None of these counts the time to notice the fault ([Architecture](ARCHITECTURE.md)). *Corrected on 2026-12-23: we gave only the first figure.*

| Torque ends after | Example arm turns an extra | Example leg turns an extra |
|---:|---:|---:|
| 4.8 ms (Everest) | 0.2° | 0.2° |
| 10 ms (Circulo) | 0.7–0.9° | 0.7–0.8° |
| 50 ms (Nanotec) | 18–22° | 19–20° |

| Joint | Limit, including detection | What sets it | Left for detection with Everest NET |
|---|---:|---|---:|
| Finger | 0.6 ms | Motion energy doubles | None. No drive in the table is fast enough |
| Arm | 6.9 ms | Motion energy doubles | About 2 ms. The XCR version leaves about 0.5 ms |
| Leg | 11.2 ms | 1° of extra travel | About 6 ms |

The limits are the study's choices, not owner requirements. They ignore gear loss, which would lengthen them slightly. **Our outside watcher alone does not meet these times:** it takes 9 to 65 ms in simulation. A fault that the drive itself reports is noticed in about 1 to 3 ms ([Protection](PROTECTION.md)). [Blind re-check](../../independent/commercial/replication/cutoff/COMPARE.md)

- At a steady 4 rad/s and 0.4 m reach, the tip moves 7.7 mm in 4.8 ms and 80 mm in 50 ms. A stuck full-torque fault on the example leg **adds** about 1 mm and 130–140 mm.
- Revision E's braking example returns 250.2 W into 470 µF. The supply rises from 50.4 V to 54 V in 353 µs. In 4.8 ms it would receive 1.2 J and reach about 87 V if nothing absorbed the energy.
- A drive with STO therefore still needs a resistor or clamp that acts within a few hundred microseconds.

The [checker](../../independent/commercial/market/check.py) repeats the leg travel, both joint limits and the supply figures by hand calculation.

STO also has a documented residual fault. Novanta warns that a power-stage failure can still turn the motor by [up to 180 electrical degrees](https://drives.novantamotion.com/evs-net/safe-torque-off-sto).

## Cheap open drives: reset can stop some of them

| Drive | Price for one | Volume price | What we found about stopping |
|---|---:|---|---|
| moteus-r5 (new) | $89† | $69 at 100† | **Reset on debug connector pin 2**, about 15 µs, simulated. Also a command timeout |
| moteus-r4.11 | $94† | $78 at 100† | Same |
| ST B-G431B-ESC1 | €16.27† | unknown | Reset after soldering one wire, about 60 µs, estimate |
| SOLO Pico 16A | €89 | unknown | No stop input mentioned |
| Tinymovr M5.2, R5.4 | $101†, sold out | unknown | Command timeout. No schematic found |
| Holybro Mini FOC ESC | $140.99† | unknown | Not traced |
| VESC 6/75 | £210–215† before tax | unknown | Not traced |
| maxon ESCON2 Micro 60/5 | €234.84 | €177.68 at 20 | None mentioned |

**Three more open designs have the same path**, though we did not price them here: VESC 6 (6.4, 6.5 and MK5, debug header P7 pin 1), VESC 4.12 (P2 pin 5) and ODrive v3.5 (J2 pin 6, stops both motors). Whether sold VESC boards have the header fitted is unconfirmed.

**What reset does not do.** It does not hold a load: a raised joint falls until its brake grips. **It also makes the drive forget which motor turn it is on.** If the computer then sends an old position, the drive can swing the joint by whole motor turns. In our emulator test it drove three turns, which would be 135° at a leg. Treat every reset as a lost position and require a fresh start. Reset cannot stop a drive with a shorted transistor, a failed gate driver or a damaged processor pin. A supply cut is still needed for those. The makers do not offer reset as a safety function. The moteus pinout drawings for r4 and n1 label pin 2 as ground, while the design files connect it to reset, so check it with a meter first. If the supply is also cut, cut it at least 3 ms after the reset ([why](topics/RESETSTOP.md)). [Wiring and limits](VETO.md)

**ODrive's ENABLE pin, on S1 and Pro, is not a substitute.** Its maker says it "[is not intended as an E-Stop](https://docs.odriverobotics.com/v/latest/manual/error-enable.html)" and that it cannot abort calibration moves. We found no schematic for S1 or Pro, so their reset path is unknown.

Two bench boards do bring the gate-driver enable out to a header, so a separate circuit could hold it off: TI's [DRV8353RS-EVM](https://www.ti.com/lit/pdf/slvub79) ($140†, 15 A, 9–95 V, pin 10) and the SimpleFOCMini v1.1 (2.5 A, about €5 to make). Neither is certified. Both need a separate controller.

## Motors with a built-in drive

| Unit | Price for one | Encoders | Stops if commands cease? |
|---|---:|---|---|
| Waveshare ST3215 | $16.99–21.99† | One, 4,096 steps | unknown |
| Damiao DM-J4310-2EC | $120 | Two, one on the output | Yes |
| RobStride 01 | $130 | One | unknown |
| Damiao DM-J4340P | $175 | Two | Yes |
| Unitree GO-M8010-6 | $369† | Rotor only | unknown |
| MyActuator RMD-X V4 | $513–742† | Two | unknown |
| Encos EC-A4310 | $699† | Two | unknown |
| CubeMars AK series | $99.9–989.9 | Check each model | unknown |

**The Damiao units are the cheapest documented way to get an encoder on the output side.** Be careful with CubeMars: the series page says "dual encoders", while the [AK60-6 V1.1 page](https://www.cubemars.com/goods-1142-AK60-6+V11.html) lists one. We found no hardware stop documented for any of these, and no schematic to trace. RobStride's manual warns that its emergency-stop command risks a voltage surge.

## Which purchase closes which gap

| What Revision E wants | Best purchase found | Verdict |
|---|---|---|
| Torque removal that does not trust the drive's software | Everest NET, $645.22, or XCR, $797.90 | **Not closed yet.** Fast enough on paper for the leg (either) and the arm (NET), but only if something notices the fault within about 5 to 6 ms (leg) or 2 ms (arm). Our outside watcher takes 9 to 65 ms. Circulo at 10 ms leaves the leg only about 1 ms. **Not closed** for the finger's strict limit or with the 50 ms Nanotec |
| The same, on a cheap drive | moteus, with an outside transistor holding reset low | **Likely, untested and not certified.** About 15 µs in simulation, 61 µs with worst data-sheet leakage. Both are inside all three limits, but noticing the fault in time is just as open. The finger leaves well under 1 ms for it |
| Cut a drive whose parts have failed | [TI TPS48111Q1EVM](https://www.ti.com/tool/TPS48111Q1EVM) supply switch, $183.75 | **Partly.** Turns off within about 1 µs, but charge in the drive and energy from a turning motor remain. It costs more than a moteus. **Unproven on a hard short:** in our simulated branch switch, this chip's pins move faster than its data sheet allows ([check](topics/LATEST.md)). Keep a fuse |
| Absorb returned energy | maxon DSR 50/5, €145.15. Pololu 33 V, $15.98. ODrive Regen Clamp, already in COMMERCIAL.md | **Partly.** No reaction time read. The Pololu suits 8 cells or fewer |
| Measure past the gears | Damiao or MyActuator dual encoders. Everest accepts two absolute encoders and a load cell | **Closed for position** |
| React locally to measured force | Everest load-cell input | **Not shown.** The maker says the bus master closes the torque loop |
| Force sensor electronics | [ADS131M04](https://www.ti.com/lit/ds/symlink/ads131m04.pdf) or ADS1220 with a Teensy 4.1 ($31.50) | **Parts exist.** HX711 boards manage 80 samples/s, too slow for a 2 kHz loop |
| 20 kHz control, 1 kHz bandwidth | Novanta 50 kHz current loop. Copley publishes 2.5 kHz bandwidth | **Closed on paper** |
| Current accurate to 2 or 20 mA near zero | None | **Not closed.** Best published is ±2 % of full scale |
| 48 joints at 1 kHz | Four PEAK 4-port CAN FD cards, €392 each. Or EtherCAT drives | **Open.** One USB adapter port carries 4 moteus drives at 500 Hz and none at 1 kHz ([Fleet](FLEET.md)). The 5 µs timing spread is not published |
| Synchronized fault recording across joints | None found | **Not closed** |
| Hold a load with power off | Drive brake outputs, such as Circulo's | **Needs a brake**, whichever controller you use |

Three of these need explanation.

**Current accuracy.** Two percent of Everest's lowest range (18.7 A) is 374 mA. On Revision E's heavy joint that is about 0.24 N·m before gear losses. The step size is far finer, 0.57 mA. If the error is steady, your own calibration could remove much of it, but no maker publishes enough to say. The team's [evidence ledger](CLAIMS.md) also questions whether milliampere accuracy changes any task.

**Bus count.** Our early estimate was three or four moteus drives per CAN FD bus at 1 kHz. That counted wire time only, and [Fleet](FLEET.md) replaces it. With the drives' own delay and a fifth of each period spare, a PCIe port carries 1 drive at 1 kHz, 8 at 500 Hz or 16 at 250 Hz. A USB adapter carries 0, 4 or 11. So 48 moteus joints at 1 kHz is not practical. Plan on 250 Hz with six drives per USB bus, or 500 Hz with up to four. On EtherCAT, 48 joints at 96 bytes each need 369 µs of a 1 ms cycle before framing. Drives such as Synapticon's state up to 4 kHz.

**Sensor cost.** Finished torque sensors are expensive: the OMEGA TQM202 (28 N·m) is $1,262.77†. A load cell with its own amplifier is the affordable route.

## What nothing we found closes

1. **Open firmware and a *certified* torque cut-off in one drive.** moteus has open firmware and an uncertified way to stop it.
2. **A certified cut-off fast enough to protect the supply, or a finger pressing on something hard.** A clamp does the first job. Limiting current or gearing does the second.
3. **Published near-zero current error and noise** in milliamperes.
4. **A documented guarantee that several drives act and record within 5 µs of each other.**
5. **A drive that checks the motor and refuses a bad setup.** We found automatic tuning, not documented refusal.

"Nothing we found" is limited by the 591 unknown cells. None of these is proven absent.

## The least extra hardware this supports

- **A joint that can hurt someone or drop a load:** if you need a certificate, buy an STO drive that acts within about 5 ms (arm) or 6 ms (leg). Add an independent fault detector, a clamp and a brake. **The faster cut-off meets our limits only with a faster detector than ours.** On published ratings Everest covers 45 A crest continuous without a custom power stage, if the case stays below 60 °C. Nobody has tested that on your motors.
- **A small, low-energy joint:** a moteus with its reset line held low by an outside transistor, plus its command timeout. Keep one switched supply and clamp shared by several joints, for failed parts. A dual-encoder actuator with no traced reset line has only the timeout and the shared supply cut.
- **The narrow case left for custom work** is a small board that watches the output sensor and can veto each drive. It would connect to an STO input or a reset line, not replace the drive.

The price gap is real. The Everest NET costs about seven times a moteus-r5, so fitting one to every finger joint is hard to justify, and it is too slow for the finger's strict limit anyway. Test the reset line first. If it works, certification is the main reason left to pay for STO on a small joint.

## Effect on COMMERCIAL.md

We found no wrong number among the ratings we rechecked in [`docs/rev-e/COMMERCIAL.md`](../rev-e/COMMERCIAL.md) at `b4a9646` (the moteus voltage and peak-current limits). Two points need adding:

- It says to reopen the comparison "if a documented interface can remove switching permission". **The first half is now met** by the STO drives above. On moteus the design files show a reset path, but the maker does not document it as a stop. Containing the energy is still separate.
- It does not mention ODrive's ENABLE pin or the maker's warning about it.

## Pages we could not use

- The mjbots, ODrive and Tinymovr shops blocked automated reading. We did not work around it.
- Analog Devices and ST product pages did not answer. The TMC4671 and TMC9660 enable pins are therefore **unverified**. The Monolithic Power page returned an error, so its modules are not covered.
- AMC, Copley, Elmo and Technosoft publish no price.
- Not covered in depth: Infineon boards, load cells themselves, delivery times, and features of the ST Nucleo, RP2350 and small FPGA boards.

## Repeat it

```
cd independent/commercial/market
python3 -I fetch.py      # download anything missing, record hashes
python3 build.py         # rebuild the CSV and JSON
python3 check.py         # check quotes, certificates, reset pins, hashes and arithmetic
```

Two maxon PDFs and six Novanta certificate files need a manual download because the sites refuse our script. Their addresses and hashes are in [receipts-manual.json](../../independent/commercial/market/receipts-manual.json).
