# A parked switch, a moving hotspot and the same output torque

**A 240 ms current limit also needs a mounting condition and a repetition rate.** In the 42 V H experiment with an assumed 5 K/W local path and shared cooler at 50 °C ambient, repeating every two seconds exceeded the 125 °C comparison on 2 of 8 parked and 8 of 8 moving 8 to 1 drives. None of the corresponding 12 to 1 drives exceeded it. The latter reduction [increases impact](LAND.md) and [reduces speed headroom](OVERRUN.md). Keep the actuator and protection conditions attached to any boost budget.

[Method](BURSTS-TEST.md) · [44 heat histories](../../reve/evidence/hot_cycle-levels.csv) · [0.5 ms means and peaks](../../reve/evidence/hot_cycle-history.csv.gz) · [all 1,080 calculations](../../reve/evidence/bursts-units.csv) · [temperature traces](../../reve/evidence/bursts-traces.csv.gz) · [temperature-based decision](THERMOMETER.md)

## Use the same joint effort to compare gears

The [waveform generator](../../reve/lab/hot_cycle.py) drives a synthetic 39 mΩ, 8.8 µH winding at 60 kHz with [individual EPC2361 edge losses](HOT.md). The target is about 17.28 N m at the joint, rising to 34.56 N m, with 90% mechanical efficiency. It takes 30 and 60 A at 8 to 1, or 20 and 40 A at 12 to 1. Test a parked shaft and 12.118 rad/s at the joint. That speed completes exactly 54 or 81 electrical revolutions in 0.5 s. Half-second steady records and effort plus recovery records repeat in temperature space. This assumes repeatable duty and an exactly controlled speed and position. It preserves within-cycle fluctuations but does not continue motion and sensor noise between repeats.

The original four draws and four more (9750–9753 and 9900–9903) cover both speeds, both ratios and 240 ms efforts. Eight additional cases cover 200 ms and four cover 2 s. Each loss output carries the actual drive, logic, capacitors, isolation and brake conversion **estimate**, with auxiliary allowances reused from the [42 V load study](../../revc/evidence/contact-heat-losses.csv). The commercial implementation and sensor count can change this. Shared cooling includes two heavy drives pushing in phase, one arm, one light axis and a gateway. It excludes the motors, phase cables, contact losses outside the card, brake coils and battery. The sensor and copper paths use 1.2 and 1 mΩ per phase respectively.

## Highest predicted temperature across eight positions

Each row uses 240 ms of effort followed by ordinary load. Values are °C at 50 °C ambient. At the modeled 40 °C ambient subtract 10 °C. The fixed loss assumption ignores changes of heat generation with temperature. Above 125 °C, the result means the model left the supported design range. It is not a prediction of how long a transistor lasts.

| Gear | Motion | Mount | Path through the board | Every 0.5 s | Every 2 s | Every 10 s | Every 58 s |
|---|---|---|---|---:|---:|---:|---:|
| 8 | Parked | Shared | Ideal board boundary | 112.4 | 98.5 | 94.8 | 94.1 |
| 8 | Parked | Shared | Additional 5 K/W | 140.1 | 126.2 | 122.5 | 121.8 |
| 8 | Moving | Shared | Additional 5 K/W | 142.2 | 127.2 | 123.2 | 122.4 |
| 8 | Moving | Private | Additional 5 K/W | 153.2 | 130.8 | 124.8 | 123.6 |
| 12 | Parked | Shared | Additional 5 K/W | 103.4 | 97.3 | 95.6 | 95.3 |
| 12 | Moving | Shared | Additional 5 K/W | 105.6 | 98.6 | 96.8 | 96.4 |
| 12 | Moving | Private | Additional 5 K/W | 107.6 | 97.2 | 94.4 | 93.8 |

For the shared example the reservoir has 40 J/K heat capacity and 1 K/W resistance to ambient. The private example has 10 J/K and 3 K/W. Local spreading adds a hypothetical 5 K/W with zero thermal storage between each heated board contact and the reservoir. That illustrative choice magnifies fast variations. At 8 to 1 and two-second repetition, the maximum additional resistance that still fits 125 °C is 4.78 K/W parked or 4.66 K/W moving on the shared surface. At 0.5 s both need about 2.28 K/W or less. These are requirements on the path, not estimates for a particular board.

Treating only the top surface and a TGP20 insulating pad as the path to the same shared cooler exceeded 125 °C in **all 64** of the 8 to 1 parked and moving histories at 50 °C (two motions, eight positions, four periods). At 12 to 1 this happened twice, both parked and repeating every 0.5 s. The six switches share no direct thermal connection except the reservoir. A real assembly conducts through multiple surfaces and between devices. The two separate fixed-surface fits cannot be connected to predict this.

## Moving the hotspot changes which approximation works

A switch in the 8 to 1 parked example averaged up to 5.50 W during boost. In motion the highest individual mean was only 2.36 W, but some individual **carrier periods** averaged 6.34 W. Using the largest device mean throughout the boost estimated 106.91 °C in the two-second moving example that reached 127.18 °C through the assumed local path. Using the maximum instantaneous loss throughout estimated 132.87 °C. With an ideal board boundary the first error fell below 0.62 K. Investigate the time dependence of local spreading before assigning value to the extra margin.

At 0.5 s repetition the motor itself averaged up to 129 W in copper at 8 to 1 and 57.4 W at 12 to 1. Neither number includes iron or friction. A sound drive cooling path cannot authorize this load on an unknown motor. A 2 s effort every 10 s at 8 to 1 moving reached 131.1 °C in the single shared sample. Retain the actual angle count for each result.

## Tests separate numerical precision from missing hardware

[The periodic solver](../../reve/lab/periodic.c) uses the [manufacturer's two thermal responses](../rev-c/datasheet-log.md#switch-temperature-depends-on-the-mounting-surface) and [the earlier pad model](../rev-c/CONTACT-HEAT.md). Each mode follows an exponential response to its own source. The initial state equals the final state of the repeating workload. During the ordinary interval the first and last half-second response of each mode bound all intervening repetitions. The sum of those bounds did not raise the observed maximum in these cases. The temperature model adds an entire local response to the independent, changing reservoir boundary. It does not prove heat flow in a coupled assembly.

- All [12 rectangular comparisons](../../reve/evidence/bursts-analytic.csv) agreed with separate closed-form calculations within 0.000000001 K. A test also compares arbitrary input histories with an independent sum of the periodic response at each sample.
- The main table uses one heat sample per carrier. Across four selected devices and modes at 2 s, grouping six carriers changed peak temperature by less than 0.050 K. Grouping thirty changed it by up to 0.226 K. Doubling the pad terms from 32 to 64 changed results by less than 0.00022 K.
- Intrinsic semiconductor heating uses constant power within each carrier. For nonnegative device loss with the same bounded energy in every carrier, the [timing allowance](../../reve/lab/bursts.py) compares concentrating each interval at its hottest endpoint to uniform deposition and adds one full interval of stored energy for an earlier peak. This gives under 0.186 K on the board response here. It cannot bound an artificial contact resistance with no heat storage. [External board data](SURFACE.md) show far larger uncertainty in physical transfer.
