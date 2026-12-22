# A short can reach 220 A while the cable carries 30 A

**Keep passive damping in the input study and put both current paths in the fault budget.** A 100 nF capacitor stores only 88 µJ at 42 V. Starting from a charged drive, a simulated short discharges it through very little inductance. It supplies 189 A before the cable current changes much. The detector on that cable cannot prevent this peak. The [original study](ISLAND.md) started too late to see it.

## Separate an early local discharge from a later battery-fed surge

The first comparison starts at about 30 A and forces a 10 ns collapse just beyond the pair of switches. This is a prescribed fault voltage. It brackets an abrupt failure near the branch. The main capacitor bank can also discharge into the fault. Its actual fault path, melt energy, mechanical containment and resistance are unknown. A fault in a motor winding or a distant cable has different behavior.

| Fast bypass and total branch resistance in that bypass | First peak through switch | Lead contribution | First peak after onset | Independent estimate | Switch voltage peak |
|---|---:|---:|---:|---:|---:|
| 100 nF, 40 mΩ | 219.81 A | 30.46 A | 30.5 ns | 211.11 A | 79.71 V |
| 220 nF, 250 mΩ | 149.85 A | 30.55 A | 31.1 ns | 148.08 A | 72.02 V |
| 220 nF, 470 mΩ | 105.89 A | 30.45 A | 24.3 ns | 104.76 A | 71.57 V |
| 22 nF, 40 mΩ | 125.70 A | 30.28 A | 17.5 ns | 124.04 A | 91.25 V |

These [Xyce results](../../reve/evidence/onset-events.csv) use 125 °C, 1.812 µH in the cable, 1 nH in the fast capacitor connection, 1 nH on the failed side, 0.25 nH additional per switch source and 5 nH to the suppressor. The separate [series circuit calculation](../../reve/lab/onset.py) adds a damped voltage step to the original current, without simulating either semiconductor. The balance includes the small additional displacement currents. A longer 100 ns collapse at 100 nF reduced the first peak to 98 A. Removing load before the fast fault still gave 191 A.

[49 of 54 attempts](../../reve/evidence/onset-pairs.csv) completed, with eight matched pairs. Both full ngspice traces for the first row stopped with step-size errors. Repeating only [the first 200 ns](../../reve/evidence/shock-early.csv) with two integration methods and two step sizes recovered 219.75–219.83 A in six of eight attempts including both solvers using Gear integration. Two trapezoidal Xyce cases gave no accepted result. This recovers confidence in the pulse, without extending that agreement through cutoff. The [first study](ONSET-TEST.md) grades common-mode slew around opening. The next one also checks the complete onset.

## Purchasable parts change both peaks

Test four parallel [Vishay CRCW25122R00JNEGHP](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5) 2 Ω resistors in series with a pair of parallel [TDK CGA8R2C0G2A104J320KA](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA8R2C0G2A104J320KA) 100 nF, 100 V C0G capacitors. This is a replacement for a low-impedance bypass at the **input switch**, separate from the inverter decoupling and energy storage. At indexed single-unit [resistor](https://www.digikey.com/en/products/detail/vishay-dale/CRCW25122R00JNEGHP/2230068) and [capacitor](https://www.digikey.com/en/products/detail/tdk/CGA8R2C0G2A104J320KA/2781321) prices the six pieces cost $7.66. The manufacturer stock snapshot and the indexed distributor count differ. Require a current quote.

[26 core calculations](../../reve/evidence/shock-cases.csv) combine 18 physical cases and eight solver repeats. They include ±35 A initial load for faults at opposite ends, a late 54.4 A cable comparison, a 550 ns candidate delay, 189–211 nF, 469–571 mΩ, two wiring models and both suppressor slopes on local faults. Worst results across these calculations were 110.67 A in a switch, 71.28 A in the choke, 93.57 V across a switch, 93.35 V on the capacitor, 14.15 V gate voltage and 267 ns to clear after the drive starts falling. Peak hot current reached 85% of the [100 µs comparison](SPILLWAY.md). The actual stress is much shorter. These results are comparisons with sparse parts data.

The power estimate assigns all series loss to the resistors and adds 15% per-part excess. It reaches **791 W on one resistor** in the core group. The full envelope in this comparison lasts less than 3 µs. At room temperature the manufacturer's single-pulse plot for the 2512 part is above 2 kW at 3 µs. It applies to isolated pulses, near-zero mean, fewer than 1,000 and a bounded voltage. No credit for that curve at 125 °C without confirmation. Up to 1.46 A remained in the bypass at the end of this window. Check the later tail, ESR variation, surge current in each ceramic, resistor inductance, unequal sharing and loss of the forward rectifier separately. The TDK plot and a DC voltage rating do not establish fault pulse durability.

## Four challenges failed the comparisons and one did not solve

| Challenge | Result | Consequence |
|---|---|---|
| Add 1 µs to the independent path | 93.17 A in the choke but 101.56 V on the switch | Set a voltage-derived timing limit as well as a current limit |
| Lose the capacitor path, leave 1 nF | Local switch 101.60 V, capacitor 100.34 V | Check path integrity |
| Lose the capacitor path, external short | 67.11 V at the switch, 1.69 times the simultaneous current guide | Inspect the transition even at modest voltage |
| Short the resistor group to 5 mΩ | 345 A, 2.66 times the guide | Preserve resistance and test for assembly bridges |
| Alternative charge on external short | ngspice failed execution | Repeat against a validated transistor model |

A single missing capacitor reached 97.05 V. A 1 ns local collapse at a high gate supply drove the gate to 18.53 V against ±20 V. In total, 52/57 attempts cleared the [stated numerical screens](SHOCK-TEST.md), four failed and one was incomplete. [Twelve solver pairs](../../reve/evidence/shock-pairs.csv) matched. This is neither a field failure rate nor evidence of safe shutdown. The large bank, latch, driver, protection supply, local shorts, phase protection, enclosure and support after power loss need independent validation. Keep [the hold](../../VERIFICATION.md).

[Unmodified results](../../reve/evidence/onset-waves.csv.gz) · [Component traces](../../reve/evidence/shock-waves.csv.gz) · [Model and evidence](../../reve/lab/shock.py) · [Source record](../../reve/reference/shock.tsv)
