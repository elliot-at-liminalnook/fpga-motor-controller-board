# On paper, returned braking energy does not need a custom motor controller at 24 or 30 V. 36 V is marginal. At 48 V nothing we found for moteus is proven

**Best choice in our simulation: an 8-cell battery (33.6 V full) and suppressor diodes at each heavy or arm drive.** If the battery drops out during hard braking, the diodes hold the supply at 47–48 V, even starting at 85 °C with the older 250 W leg motor, and the joints keep braking. The moteus limit is 54 V. With the stronger motor we now choose, eight diodes a drive overheat from that start ([below](#b-diodes-with-the-trip-as-a-backup-joints-keep-braking)). A small board to carry the diodes still has to be made.

**Where this stands now:** 8 cells is best for braking energy alone. With speed and heat included, [Package](PACKAGE.md) picks 9 cells (37.8 V) with a clamp and SMCJ40A diodes. Hand drives then need their own 24 V converter.

**That goes against the drive maker's advice.** The maker recommends at most 8 cells (33.6 V) for hard braking, unless a battery that can still take charge is always connected. It also says a battery only helps if it is never charged above about 75 to 80% (`vendor/moteus/docs/guides/electrical-setup.md:104-108`, documented by the maker). Nine cells were chosen for speed when the battery is empty. They lean on a clamp and diodes that exist only in our simulation. So:

- **Do not buy a 9-cell pack yet.** First test the clamp and diodes on a bench supply. 8 cells also passed Package's bad day if the motor carries only the load at rest.
- **On 9 cells, stop charging at 75 to 80%** if the battery is to count as protection.
- **A lithium pack can start a fire.** By our estimate a short draws about 840 A, and 7.6 kA from a stiff pack ([Short](SHORT.md#fuse-and-switch-for-each-branch)). Pack, charger, fuse and safe storage are not priced in our studies.
- **The first steps never use one.** They use a current-limited bench supply, at most 24 V.

*Added on 2026-12-22 after a reader's review.*

**Do not size a clamp from this page.** Its leg motor is an older one (0.039 Ω, 8:1) that returns 250 W. The motor Package chose returns **647 W** a leg. That is why its clamp is now 1.0 Ω. The voltage settings below must also fit that clamp and the stop card's check: use [one list](ENGINE.md#one-voltage-list-for-this-page-and-the-guard-study). *Added on 2026-12-22.*

Nothing here was measured. "Maker's code" means we ran the drive's own firmware against a simulated motor. Whole-robot voltages are **our simulation**. Ratings are **documented by the maker**. Motor values come from the project at commit `b4a9646`.

*Corrected after an independent review. The first version recommended 36 V and added two fixes together without running them together. See the end.*

## What goes wrong

A braking motor is a generator. A connected battery that can charge absorbs the current. If a fuse or battery switch opens, or a bench supply refuses the current, only the drives' small capacitors are left. The maker calls a cheap lab supply the most dangerous choice for this reason (same guide, line 110). That is why our first motor test needs a diode, a large capacitor and a discharge resistor.

One heavy joint returns 250 W (60 A peak phase, 96 rad/s at the motor). No setting can return more than 252 W at that speed. The limit is four times higher at twice the speed. Eight heavy and eight arm joints return about 2.3 kW and 42 J.

| Full battery | Time to 54 V, project's example (470 µF, 250 W) | Time to 54 V, whole 24-joint robot |
|---|---:|---:|
| 25.2 V (6 cells) | 2,142 µs | 1,092 µs |
| 33.6 V (8 cells) | 1,679 µs | 733 µs |
| 37.8 V (9 cells) | 1,397 µs | 559 µs |
| 50.4 V (12 cells) | **353 µs** | **103 µs** |

If the joints never stop braking, the supply reaches 63–67 V at every battery voltage. There the **suppressor diodes already on each moteus x1** take over. A suppressor diode conducts above a set voltage and turns the energy into heat. Without them the figure would be 197–263 V. They are overloaded: about 134 W each for 36 ms, against roughly 105 W that we extrapolate from the datasheet at 25 °C.

## A moteus keeps braking after its own fault

| Drive, one joint, 470 µF, battery gone | Highest supply voltage |
|---|---:|
| moteus x1 or n1, as shipped | **66–69 V** |
| Same, ignoring the diode on the board | 89–110 V |
| VESC, 57 V limit | 60–61 V |
| VESC with its regeneration cut-off switched on | 56–61 V |
| ODrive 0.5.6, as shipped | No rise. It faults at about 10 mA returned |
| ODrive 0.5.6, brake resistor (2 Ω) switched on | 62 V, then trips |
| **ODrive 0.5.6, brake resistor and voltage ramp** | **2.2–2.3 V above the battery, at every voltage** |

- **The moteus fault is not a cut-off.** It reports the fault at about 56 V, then keeps pushing current for 192 control periods: 12.8 ms on the x1 (`bldc_servo_control.h:1565-1574`, `:743-748`). The board's 600 W diode absorbs 1.0–2.3 J. That is close to its limit on a cool board, and over it on a warm one.
- **Losing the command link is enough to start this.** The default timeout brakes to a stop.
- This needs a real test, then a report to the maker. We sent nothing.
- VESC's cut-off acts on a slow filter (45 Hz), so it cannot catch a sudden battery loss.
- The ODrive result is for the discontinued v3.6 board. With only its share of a robot's capacitance it stayed within 2.6 V of the battery. The ramp is off by default (`odrive_main.h:102`).

## Two separate fixes for moteus

**Do not add them up.** A trip set below the diodes acts first: the joints let go and the diodes do almost nothing.

### A. Settings only: free, but limbs go limp

Set `servo.cooldown_cycles = 64` and lower `servo.max_voltage`. The maker asks for at least 5 V above the highest supply voltage.

| Full battery | Trip set to | Maker's code, one joint | Our model, whole robot |
|---|---:|---:|---:|
| 25.2 V | 34 V | 34–42 V | 45 V |
| 33.6 V | 40 V | 40–48 V | 51 V |
| 37.8 V | 44 V | 44–52 V | **55 V** |
| 50.4 V | 53 V | 53–**62 V** | **66 V** |

**These settings are for a robot without our clamp and guard.** Package's 9-cell robot uses 47.8 V. Do not set 44 V there. A limit below the guard's check can hide a cut supply wire: one was then noticed after 161 ms instead of 22 ([Package](PACKAGE.md#why-478-v)).

The supply rises past the trip because the windings still hold energy. **A loaded limb falls.** `servo.timeout_mode = 15` shorts the windings instead. The supply does not rise, but current peaks at 108 A in a joint limited to 60 A.

### B. Diodes, with the trip as a backup: joints keep braking

| Full battery | Diode | Peak, 25 °C start | Peak, 85 °C start | Verdict |
|---|---|---:|---:|---|
| 25.2 V | SMCJ26A | 32 V | 34 V | Works. When cold it may conduct in ordinary braking |
| **33.6 V** | **SMCJ36A** | **45 V** | **47 V** | **Best margin overall** |
| 37.8 V | SMCJ40A | 50 V | 53 V | Over the c1's 51 V limit when warm. About 1 V left on x1 and n1 |
| 50.4 V | SMCJ51A | 63 V | 67 V | Fails |

Set the backup trip above the diodes: 40 V on 6 cells, 50 V on 8 cells. With the maker's code, the diodes held 34 V and 47 V and the voltage trip never fired. A hard landing (60 kg from 0.5 m, 86 J) gave the same peaks.

**How many diodes? Use eight per drive.** Diodes share unevenly, so the hottest one decides. SMCJ36A, 150 °C maximum:

| Start | 64 diodes: hottest | 128 diodes: hottest | Extrapolated power rating |
|---|---:|---:|---:|
| 60 °C | 173 W, 136 °C | 113 W, 113 °C | 209 W |
| 85 °C | **194 W, 162 °C** | 130 W, 139 °C | 151 W |
| 60 °C, hard landing | 153 W, **151 °C** | 103 W, 124 °C | 209 W |
| 60 °C, diode voltage rises half as much with heat | 178 W, **159 °C** | 118 W, 129 °C | 209 W |

Eight per drive leave margin at 60 °C. At 85 °C they are borderline: the same two harder cases reach 150 °C and 155 °C.

**That was the old 250 W leg motor. Do not rely on eight with Package's 647 W motor.** The diodes then absorb about 106 J instead of 41. *Added on 2026-12-23,* the hottest diode by the same model, SMCJ36A or SMCJ40A:

| Start | Eight per drive | Sixteen per drive |
|---|---:|---:|
| 60 °C | 139 °C | 116 °C |
| 85 °C | **165 °C, over the limit** | 142 °C |

This is `hot_diodes` in `studies/regen/bus.py` with the motors from `studies/package/supply.py`, 60 trials, not stored in a result file. It leaves out the drives' own voltage limit. With Package's 47.8 V the drives should let go first. That spares the diodes and drops the limb.

**Cost, 24 joints:** 128 diodes at $0.25–0.55 is $32–70. Sixteen small carrier boards are $32–80, which is our estimate with no quote. **Total roughly $65–150.**

## Why 8 cells

The maker advises **no more than 8 cells (33.6 V)** for sharp braking without an always-attached battery that can charge. It also says a battery counts as protection only if never charged above 75–80% (`docs/guides/electrical-setup.md`). Our first version missed this. Compared with 12 cells, 8 cells need 1.5 times the battery current and 2.25 times the wire heat for the same power. The r5 (34 V limit) does not fit on 8 cells.

## Other bought parts

| Add to the supply, 24 joints | Cost | 24 V | 30 V | 36 V | 48 V |
|---|---:|---:|---:|---:|---:|
| 4 Pololu 33 V shunt boards | $64 | 46 V | no | no | no |
| 8 capacitors, 10 mF 63 V | $94 plus precharge | 41 V | 46 V | 49 V | **60 V** |
| ODrive Regen Clamp, bundled 2 Ω | $89 | **61 V** | **62 V** | **62 V** | **62 V** |
| Same clamp, 0.7 Ω | about $106 | 38 V | 39 V | 41 V | 53.6 V |

**Do not count the ODrive clamp as cover for a lost battery yet.** It compares its output with its input. These cells assume the input stays at battery voltage, and an opened fuse leaves it disconnected. It does fit a supply that still feeds the robot but refuses returned current. Its reaction time is not published; we assumed 20 µs. At 48 V that was the slowest that worked, and only with short wires.

## If the drives also have a stop card

- **Reset the drive first and cut the supply 3 ms later.** Cut together, a stuck drive's motor energy can push the supply over 200 V ([reset stop](RESETSTOP.md)). We have not tried the diodes in that case.
- **A supply cut does not stop a joint that is lowering its load fast.** The returned energy keeps the drive awake ([Architecture](../ARCHITECTURE.md)). Reset ends the torque, and a brake must then catch the joint.

## What this means for custom hardware

Bus energy is not a reason for a custom motor controller at 33.6 V or below. It does call for a small passive diode board. At 48 V, moteus needs a fast clamp we could not find documented. A drive with its own brake resistor is the other route, and ODrive's code shows it can work.

## What the review changed

| Objection | Result |
|---|---|
| Settings and diodes were never run together | **Right.** Now separate, plus a tested combination |
| Diodes on the boards were left out | **Right.** 99–110 V became 66–69 V |
| Maker advises 8 cells | **Right.** Now the recommendation |
| Diode voltage rises with heat | **Right.** 36 V downgraded |
| Diode heat had no proven margin | **Right.** Now eight per drive. The reviewer's 190 °C from a 60 °C start is too high: hot diodes hand current to cooler ones, and we get 136 °C, or 159 °C if they share heat half as well |
| ODrive and VESC features not switched on | **Right.** Both run |
| Trip model ignored winding energy | **Right.** Fixed, including current overshoot |
| Clamp reference assumed | **Right.** Stated above |
| Price and carrier board | **Right.** Range given |

We also found why 23 earlier runs stopped with "diode commutation did not settle". The shared bench counted harmless tiny steps as a failure. Our own copy fixes it and every run now finishes. The shared bench still has the fault.

## What this does not show

- **Any real drive, diode or battery.** The moteus behavior after a fault is the first thing to test.
- **Diode survival.** Ratings are extrapolated from 10 ms to 36 ms, and heating is read by eye from a typical curve that assumes 8 × 8 mm copper pads. Repeated braking would overheat them: 6.5 W each, continuous.
- **What happens when a diode fails**, on our board or the maker's.
- **Every maker's code on one shared supply.** The whole-robot model uses behavior read from source. It agrees with ngspice within 0.3%, and with the maker's code within 5% on one joint.
- **Our estimates:** arm inertia and inductance, wiring, and how much capacitance ceramic capacitors keep (70, 60, 55 and 40%).
- **The ODrive resistor's switching.** We used its average current.
- **Prices.** Diode, capacitor and resistor prices come from a search index, not a seller's page. The project's record shows the ODrive clamp sold out.
- **Voltage ratings of the drives' transistors.** We used only the makers' overall limits.

## Reproduce

From `independent/commercial`: `bin/light python3 -B -m studies.regen.bus` (about 60 s), `… studies.regen.vendor_check` (about 25 s), `… studies.regen.spice`, `… unittest tests.test_regen`. Results: `studies/regen/bus.json`, `vendor.json`, `costs.csv`, `sources.csv`. `private_bench.py` lists every change to our copy of the bench. `vesc_cut.c` is GPL-3.0-or-later.
