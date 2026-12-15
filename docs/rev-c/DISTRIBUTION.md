# Include the cost of disconnecting a drive and releasing its brake

**Keep one protected power path per motor.** The earlier 2 mΩ allowance for that entire path looks optimistic. A component-based example reaches 5 mΩ on the heavy branch and needs eight switches per heavy motor. The cable and switch estimates below count that choice. Fast interruption, sensor coverage, fuse coordination and handling returning energy remain open.

## More parallel switches can reduce installed wire weight

The study allows current to flow in both directions. Two opposed banks of metal-oxide semiconductor field-effect transistors (MOSFETs) represent the isolation switch. The two banks add resistance in series. Within each bank, devices share current equally. This estimates conduction only. It gives no independent stop credit.

The table uses 24 motors, a 23.2 V source, the regional processor example and the original heavy gear. One switch per bank serves the light joint and two per bank serve the arm. The heavy count changes. All cost columns are US dollars. The peak column is a short simultaneous load stress with all motors at peak. It exceeds the illustrative pack allowance.

| Heavy switches per bank | Heavy path | Switches on robot | Switches and wire | Wire mass | All protected branches moving / at peak | Highest device heat at peak |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 15.5 mΩ | 64 | $244 | 2.85 kg | 22.5 / 141 W | 7.48 W |
| 2 | 8.5 mΩ | 80 | $243 | 2.22 kg | 12.5 / 82 W | 1.87 W |
| 3 | 6.17 mΩ | 96 | $265 | 2.04 kg | 9.1 / 62 W | 0.83 W |
| 4 | 5.0 mΩ | 112 | $270 | 1.96 kg | 7.5 / 52 W | 0.47 W |
| 6 | 3.83 mΩ | 144 | $317 | 1.94 kg | 5.8 / 42 W | 0.21 W |

Four per heavy bank and two per arm bank are the cost reference. Compare three and one when mass, solder area and price matter more. The latter brings switches and wire to $238 and wire alone to 2.04 kg. The counts use exact required quantities and public price breaks. Assembly losses, inspection and spare stock can change those breaks. The transistor package and its conductors add mass beyond the wire.

- The [part comparison](../../revc/reference/stage-switches.csv) uses 4 mΩ typical for [TI CSD19532Q5B at 10 V and 17 A](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf#page=3). A graph-derived factor of 1.75 at 125 °C gives 7 mΩ. Starting at the 4.9 mΩ room-temperature maximum instead produces a 5.79 mΩ heavy path and 60 W aggregate at peak. This multiplier is an estimate.
- Per branch, allow 3, 1 and 0.5 mΩ for the light, arm and heavy current measuring resistors. Add 3, 2 and 1 mΩ respectively for the fuse path. This brings total resistances to 20, 10 and 5 mΩ with four devices in each heavy bank. The hub meter and isolation path retain their separate assumed 0.15 mΩ.
- The [384 combinations](../../revc/evidence/distribution-switches.csv) include [CSD19536KTT](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf) and different per-bank counts. The [assembly price input](../../revc/reference/assembly-prices.csv) is a US index. The [large package listing](https://www.digikey.com/en/products/detail/texas-instruments/CSD19536KTT/7688264) showed a backorder when indexed. Recheck stock, suffix and terms. The [source hashes](../../revc/reference/stage-sources.csv) identify the device documents.
- Repeating the [installed cable search](INSTALLED-POWER.md) for the [96 reference systems](../../revc/evidence/distribution-reference.csv) raises regional wire mass from 1.92 to 1.96 kg and purchased local wire from 1.67 to 1.89 kg in this example. The purchase and regional running powers move to 2,929 and 2,927 W. The price comparison uses the revised wires.

A real cutoff also needs a protected gate supply and an interruption strategy. Check actual current sharing and unbalanced heating, ratings during turn-off, cable inductance, a shorted switch, precharge of the local bank and [lost support on disconnection](ISLAND.md). The calculations have no fuse time-current curve, fault energy rating or tested mechanical isolation. Never open a branch on the assumption that a shared resistor can absorb the disconnected energy.

## Releasing the brakes is a separate load

The [catalog brake inputs](datasheet-log.md#brake-torque-alone-does-not-establish-useful-support) give a nominal 24 V release pulse and an 8 V open state for the Cobot examples. At the original gear the [104 stationary supply checks](../../revc/evidence/distribution-pull.csv) impose full holding torque on the motors throughout. All coils outside the release group draw their lower open-state current. The examples use 90% conversion efficiency. The largest increases come first.

| Brake coils at release power | Coil load including conversion | Whole pack at 23.2 V | Lowest releasing branch |
|---|---:|---:|---:|
| None of 16 | 101 W | 37.4 A | — |
| Four of 16 | 341 W | 47.9 A | 23.01 V |
| All 16 | 917 W | 73.1 A | 22.93 V |
| All 32 on the 48-axis robot | 1,835 W | 145.8 A | 22.94 V |

The 48-axis case already exceeds a 142.5 A allowance before a moving demand. An eight-cell pack cannot guarantee the nominal 24 V pulse with a step-down converter alone at the low supply. Confirm permitted voltage, converter dropout, open time and cold current. A ten-cell source leaves 4.72 V above 24 V at the lowest releasing branch in the 24-axis model. Account for the higher bus stress separately.

Stagger releases only if the robot can transfer load safely throughout. The arm and heavy Cobot examples use nominal pulse times of 70 and 140 ms respectively. A power reservation must cover the pulse before the drive requests release. A timer alone cannot verify the transfer. Preserve the [mechanical handoff test](TRANSFER.md) and its failure cases. The supply calculation does not simulate magnetic current rise, coil flyback, load motion or a successful release.
