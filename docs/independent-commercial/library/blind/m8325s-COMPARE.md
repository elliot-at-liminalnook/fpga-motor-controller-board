# Compared: ODrive M8325s motor values, blind against ours

**The electrical values are identical, and the standstill current agrees once both use the same temperatures: 28 A blind, 28 A ours.** Neither agreement is a measurement of this motor.

- **Keep our values.** 0.083 N·m/A, 24 mΩ, 9.9 µH and about 24 A peak at standstill all stay.
- **Mark the 24 A as low confidence.** It rests on a cooling figure scaled from another motor by weight.
- **Do not size anything from ODrive's 40 A.** ODrive does not say whether the motor was turning. Our sizing already avoids it.
- **Our 20% cooling test is too narrow.** Our own rule misses one measured motor by 34%, and misses the blind page's comparison motor by 183%.
- **Our virtual joint gives every simulated machine the same cold motor.** That hides the spread the blind page found.

Nothing here was measured on an M8325s. "Ours" is our calculation. "Blind" is [m8325s](m8325s.md), written without our numbers.

## Words used

- **Peak current** is the top of the sine wave. All amperes here are peak. RMS is peak divided by 1.414.
- **Phase to neutral** is one winding, from its wire to the inner star point.
- **Standstill** means holding torque without turning.
- **K/W** is degrees of warming per watt of heat. Lower is better.
- **Bad day** is our harsh case: motor 10% weaker, 30% more winding resistance, twice the gear friction.

## Side by side

| Quantity | Blind | Ours | Agree? |
|---|---|---|---|
| Torque per ampere | 0.083 N·m/A, range 0.072 to 0.087 | 0.083; bad day 0.0747 | Yes, same source |
| Resistance, phase to neutral, 25 °C | 24 mΩ, range 20 to 28 | 24 mΩ; bad day 31.2 | Yes, same source |
| Resistance at 100 °C | 31 mΩ | 31.1 mΩ by our +0.393%/K | Yes |
| Inductance, phase to neutral | 9.9 µH, range 8 to 13 | 9.9 µH, no range | Yes, same source |
| Heat path, winding to still air | 4.51 K/W on a maxon motor; 1.25 needed for 40 A | **1.27 K/W** | **No, see below** |
| Standstill current, 125 °C winding, 25 °C air | **28 A**, range 20 to 40 | **28.0 A** | Yes |
| Standstill current, 110 °C winding, 40 °C air | 24 A, range 17 to 34 (converted here) | **24.0 A**; bad day 21.0 | Yes |

Ours comes from `joint/outside/data.py` and `PARTS.md` (electrical), and from `studies/gearing/catalog.py`, `studies/package/sweep.py` and `stretch.json` (heat), all under `independent/commercial/`. [PACKAGE](../../topics/PACKAGE.md) uses these results. [THERMAL](../../topics/THERMAL.md) covers the drive's heat and gives no M8325s winding value.

## The standstill sum, by hand

1. Heat path, scaled from a MAD8318: 1.516 × (0.646 kg / 0.840 kg)^(2/3) = 1.273 K/W.
2. One stopped winding can make twice its average heat. So the hot winding warms by 1.5 × 0.024 Ω × 2 × 1.273 = 0.0916 K per A², before copper warms up.
3. Our limits, 40 to 110 °C: 70 / (1 + 0.0039 × 85) = 52.6 K. Then √(52.6 / 0.0916) = **24.0 A**.
4. The blind page's limits, 25 to 125 °C: 100 / (1 + 0.0039 × 100) = 71.9 K. Then √(71.9 / 0.0916) = **28.0 A**.

Step 3 matches the stored result: 16.725 A × 1.4322 = 23.95 A. The conversion factor between the two sets of limits is 23.95 / 28.0 = 0.855.

At 24 A the motor gives 24 × 0.083 = 2.0 N·m, or 30 N·m after a loss-free 15:1 gear.

## How much the agreement is worth

**Electrical values: nothing new.** Both sides read the same ODrive table. The blind page adds that 0.083 is only "100 KV" restated, so it is one claim and not two.

**Standstill current: a little.**

- Both sides assume a stopped winding takes twice its average heat, so that step is shared reasoning.
- The blind 28 A starts from ODrive's 40 A, divided by √2. Ours starts from a cooling test of another motor. Those starting points are independent.
- With heat shared evenly, our path gives √(71.9 / 0.0458) = 39.6 A. That is close to ODrive's 40 A.
- But ODrive states no temperatures. The 125 °C and 25 °C were chosen by the blind page. With a 110 °C limit ours gives 37 A.

## Which is better supported

| Value | Better supported | Why |
|---|---|---|
| Torque, resistance, inductance: middle | Equal | One maker's table |
| The same: range | **Blind** | It gives a range from a similar measured motor. Ours fixes one cold value |
| Heat path | **Ours, weakly** | mjbots measured 1.516 K/W on an 83 mm motor (`vendor/moteus/docs/mpat.html:2810`, comment dated 2025-04-17). It is the closest measured case we have |
| Confidence in the heat path | **Blind** | It says "low". Our 20% test suggests we know it better than we do |

**How far our weight rule misses:**

| Motor | Rule | Published | Real warming against the rule |
|---|---:|---:|---:|
| be8108 | 3.0 K/W | 2.74 K/W | 9% less |
| mj5208 | 3.4 K/W | 4.55 K/W | **34% more** |
| maxon EC 90 flat, 0.600 kg | 1.59 K/W | 4.51 K/W | **183% more** |

The first two are from our own `catalog.py`. The third is new: 1.516 × (0.646 / 0.600)^(2/3) = 1.59. The maxon figure comes from the blind page and was not reopened here. The mjbots file does not say how its motor was mounted or whether it turned.

## What it would move

At 15:1 with a two-stage gear, 9 cells and the 17.28 N·m load. The needed currents are from `studies/legratio/points.csv`.

| Case | Needs | Limit, our cooling | Cooling 34% worse | Cooling 183% worse |
|---|---:|---:|---:|---:|
| Expected, motor also carries friction | 16.1 A | 24.0 A | 20.7 A | **14.2 A, fails** |
| Expected, load only | 13.9 A | 24.0 A | 20.7 A | 14.2 A, passes by 2% |
| Bad day, motor also carries friction | 20.3 A | 21.0 A | **18.2 A, fails** | **12.5 A, fails** |
| Bad day, load only | 15.5 A | 21.0 A | 18.2 A | **12.5 A, fails** |

- **15:1 survives an error like the mj5208's** on expected values. On a bad day it then needs the motor to carry the load alone, which our easing program is meant to do.
- **It does not survive maxon-like cooling.** A metal leg around the motor should help, but nobody has shown how much.
- **The blind low end, 17 A in our conditions, still carries the expected joint.** It fails the bad day with friction.
- **No choice of motor, drive or ratio changes.** The spare room is less certain than the pages suggest.

**The motor's cold spread matters less for heat.** Heat for a given torque goes with resistance over torque constant squared. The blind worst pair gives (28 / 24) / (0.072 / 0.083)² = 1.55. Our bad day gives 1.3 / 0.9² = 1.60, so it already covers it.

**It may matter for speed.** A motor at 0.087 N·m/A also makes 5% more voltage as it turns. LEGRATIO has 9% to spare on expected values and 1% on a bad day. The bad day weakens the motor's torque but keeps its voltage as printed, so a strong motor is not tested.

## Suggested edits

1. **PACKAGE and LEGRATIO:** test cooling at 35% worse as well as 20%, and quote the 34% miss beside the rule.
2. **`joint/outside/data.py`:** draw cold torque constant from 0.072 to 0.087, resistance from 20 to 28 mΩ and inductance from 8 to 13 µH. Today `heavy()` varies winding temperature and the drive's set-up error, but not these three. Torque constant and resistance should be drawn as a pair, since both follow the winding.
3. **`PARTS.md`:** after "40 A in still air", add "maker gives no temperatures and does not say whether the motor turned".
4. **Fault currents:** current rises faster with less inductance. At 8 µH the first rise is 9.9 / 8 = 1.24 times ours. The 162 A and 264 A in PACKAGE were not rerun for this.

The locked prediction uses today's inputs, so edit 2 belongs in a new version and not in the old one.

## Experiment card: hold until warm

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** what is the M8325s heat path at standstill, on its real mount?
- **Why it matters:** it decides whether 15:1 has room, and it is the weakest number on both pages.
- **Method:** remote, guarded fixture with nobody near it. Rotor fixed at the worst electrical angle. Hold 14 A until temperature settles, with a sensor on each winding. Stop at 90 °C.
- **Expected by hand, 25 °C air:** 0.0916 × 14² = 18.0 K before copper warming, then 18.0 / (1 − 0.0039 × 18.0) = **19 °C of warming** in the hottest winding.
- **Would change our minds:** above 21 °C, cooling is more than 7% worse than our figure and the bad day fails unless the motor carries only the load. Above 38 °C it is more than 83% worse, and the bad day fails even then. Maxon-like cooling would show about 63 °C.
- **Accuracy needed:** the first limit is only 2 °C from the expected value, so also log the current and the air temperature.
- **Load:** hardware. **Priority:** high. It replaces no other test: LEGRATIO already asks for a one-hour hold.

## Not checked

- No web page was reopened. The blind page's outside figures are taken as it reports them.
- Nothing was run. All results are by hand or read from stored files.
- Whether the motor's temperature sensor sits in the hottest winding is unknown. PACKAGE's 110 °C cut-off depends on it.
