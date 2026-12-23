# A bought x1 with a fan probably carries the heavy joint's heat, with little to spare at 8:1

**With its $32 fan, a moteus x1 holds 30 A at standstill in 40 °C air at 24 to 37.8 V. It then gives 60 A for 200 ms in our expected case. In our pessimistic case it still does so up to 33.6 V, but at 37.8 V the drive cuts to 55 A.** All of this is simulation. Nothing was measured.

**The cheapest fix is a little more gearing, not a new board.** For the drive's heat alone, 8.5:1 is enough. **The motor needs more:** 15:1 on a bad day with a real two-stage gear, and then with only about 1% left. A 14:1 gear passes only with one-stage friction. With one stage, and a motor that carries only the load at rest, 11.5:1 to 16:1 passes ([Package](PACKAGE.md)). On expected values 10:1 is enough. For the leg, [start at 15:1](LEGRATIO.md). At 8.5:1 the 200 ms pulse passes in both cases at 37.8 V. If the joint must push for 2 seconds while stalled, plan on 11:1.

An outside reviewer found that our first version was too favourable. This version replaces it. 2026-12-22 00:49 UTC.

## Terms

- **Junction**: the hot spot inside a power switch. The x1 has six switches in a row. The part's limit is 150 °C (FDMT80080DC data sheet, page 1).
- **Thermistor**: the board's one temperature sensor, beside the switch at one end of the row.
- **Cut**: the drive lowering its own current to stay cool. The x1 guesses the junction temperature and starts cutting 60 A at a guess of about 126 °C.
- **Stalled**: holding still. One switch can take about 40% of the heat. When the motor turns, all six share it.
- **Expected** uses the maker's 2026 loss formula.
- **Pessimistic** uses 1.42 times that heat and a hotter junction. That is just enough to match or exceed the maker's older 2025 heat table in all 12 conditions we compared.
- Currents are the **peak of one motor phase**, at the worst of 36 rotor positions.

## The answer at 8:1, 40 °C air, 15 kHz switching, 12 V fan

| Battery | Junction, 30 A stalled for ever | Amps left after 200 ms at 60 A | Amps left after 2 s |
|---:|---:|---|---|
| 24 V | 83 / 108 °C | full | full / 56 |
| 33.6 V | 91 / 121 °C | full | 56 / 49 |
| 37.8 V | 95 / 126 °C | full / 55 | 53 / 46 |
| 42 V | 98 / 132 °C | full / 50 | 50 / 38 |
| 48 V | 104 / 140 °C | 60 / 44 | 47 / 22 |

*Our simulation. Expected / pessimistic. One value means both agree. At 48 V the expected case is 59.5 A, just cut.*

- **Longest stalled hold at 37.8 V: 42 A expected, 34 A pessimistic.** A comment in the maker's code mentions 36 A with a fan, but gives no voltage, switching rate or air temperature. It is mild evidence that our expected case is optimistic.
- **Turning is easier.** Starting from a 30 A hold that was already turning, heat alone allows 60 A for 2 s at every voltage here. At 48 V and 15 kHz the drive's separate power limit still forbids 60 A at the joint's 12 rad/s (`docs/rev-c/JUNCTION.md`).
- **In the pessimistic case the drive does not fully protect itself.** At 37.8 V the junction reaches 154 °C in the 200 ms pulse and 172 °C in the 2 s one, even with the cut. The maker says the true junction stays below 140 °C, so this case is probably too harsh.

## How close is the edge?

| Warmest air for the full 200 ms pulse | Expected | Pessimistic |
|---|---:|---:|
| 24 V | 61 °C | 53 °C |
| 33.6 V | 52 °C | 43 °C |
| 37.8 V | 49 °C | **38 °C** |
| 42 V | 45 °C | 34 °C |

At 37.8 V these also matter:

- **Heat.** The pulse starts to be cut at 1.38 times the expected heat. The maker's 2025 table implies 1.40.
- **Switching at 20 kHz.** Expected falls to 51 A. Pessimistic cannot even hold 30 A. **At 8:1, stay at 15 kHz.** At 14:1 the currents are lower, and [Package](PACKAGE.md) runs 20 kHz.
- **One assumption in the fan fit.** We assumed 70% of idle heat comes from the switches. The maker's idle data give 40 to 97% depending on condition, 71% on average. At 50% the pessimistic pulse falls to 48 A. At 90% it is not cut. The expected case passes at all three.

## More gearing buys the margin back

Same joint torque, 37.8 V, fan.

| Gear | Hold / pulse | 200 ms | 2 s | Pessimistic junction after 2 s |
|---:|---:|---|---|---:|
| 8:1 | 30 / 60 A | full / cut | cut / cut | 172 °C |
| 8.5:1 | 28 / 56 A | full / full | cut / cut | 174 °C |
| 9:1 | 27 / 53 A | full / full | full / cut | 174 °C |
| 10:1 | 24 / 48 A | full / full | full / full | 155 °C |
| 11:1 | 22 / 44 A | full / full | full / full | 139 °C |
| 12:1 | 20 / 40 A | full / full | full / full | 127 °C |

This agrees with the project's own move from 8:1 to 8.5:1. Our first version said that move had no heat reason. That was wrong. Gearing also changes speed and rotor inertia, which we did not study here.

## Why the project's model cuts harder

Its model differs from our expected case in two ways, not one. It gives the thermistor one average temperature at every rotor angle. It also takes its heat from the maker's 2025 table, not the 2026 formula.

| Amps left after 200 ms | 33.6 V | 37.8 V | 42 V |
|---|---:|---:|---:|
| Project's result (`b4a9646`) | 53.5 | 49.0 | 45.6 |
| Average thermistor, 2025 heat | 53.0 | 48.5 | 45.1 |
| Average thermistor, 2026 heat | 60 | 60 | 52.3 |
| Thermistor in its real place, 2025 heat | 60 | 57.2 | 51.4 |
| Thermistor in its real place, 2026 heat | 60 | 60 | 60 |

*Vendor code executed for the junction guess. The cut-back rule is our copy and the board is our simulation.*

The average thermistor is a real error: in a 30 A stall at 37.8 V it reads 51 to 74 °C depending on the angle. Fixing it recovers most of the cut at 37.8 V. The rest depends on which maker's heat figure is right, and we could not settle that.

## Cooling choices at 37.8 V

| Cooling | Stalled for ever | 200 ms | 2 s |
|---|---:|---|---|
| Bare board, still air | 21 / 16 A | no | no |
| Maker's flat plate, still air | 24 / 18 A | no | no |
| Plate and 40 mm finned sink, still air | 30 / 24 A | no | no |
| Four mounting screws to a 60 °C housing | 25 / 19 A | no | no |
| **12 V fan** | 42 / 34 A | full / 55 A | 53 / 46 A |
| **Finned sink and fan** | 41 / 38 A | full / full | 53 / 49 A |
| Tape from switch tops to a 40 °C housing | 46 / 45 A | full / full | 59 / 57 A |
| The same, housing at 60 °C | 40 / 39 A | full / 54 A | 47 / 46 A |
| The same, housing at 80 °C | 33 / 32 A | 38 / 35 A | 35 / 34 A |
| Fan, and a soft pad under the board to a 40 °C housing | 47 / 46 A | full / full | full / 59 A |
| The same, housing at 60 °C | 42 / 41 A | full / full | 50 / 49 A |

*Our simulation. Expected / pessimistic, at 18 rotor positions. "No" means the 30 A hold itself is cut.*

- **A finned sink under the fan passes 200 ms in both cases**, but only up to 41 °C air in the pessimistic one. It keeps the pessimistic junction at 113 °C in that pulse.
- **A plate alone does almost nothing.** It covers the face that was cooling the board. The maker measured this too: 8.6 K/W (degrees per watt) with the plate, 8.1 without.
- **Bolting to the joint helps only while the joint is cool.** At 30 A the example motor makes about 53 W, against 8 to 12 W in the drive.
- **Bare in still air you have about a minute.** From cold, a 30 A stall starts to be cut after 60 s at 37.8 V.
- **The drive cannot see cooling on the switch tops.** With tape to a 60 °C housing the real junction peaks at 95 °C (expected) while the drive believes 128 °C and cuts.
- **Do not raise the drive's 140 °C setting with only a fan.** At 160 °C the pessimistic junction reaches 200 °C.

The metal top of each switch is live, so anything touching it must insulate. The pad would press on capacitors and must clear the position sensor. Nobody has tried that fit.

## Against the project's own power stages

**Revision C/E paper stage: a small heat advantage, in simulation.** We put its published heat on the x1's copper with the same fan, at 33.6 V. *Added on 2026-12-22:* this is the project's older stage. A newer one is simulated at 25.5 W for 60 A ([LATEST](LATEST.md)). Run this comparison again before quoting the gap.

| | Custom stage | x1 |
|---|---:|---:|
| 30 A stalled for ever | 84 / 101 °C | 91 / 121 °C |
| Then 60 A for 200 ms | 101 / 125 °C | 102 / 148 °C |
| Then 60 A for 2 s, both forced | 131 / 169 °C | 134 / 201 °C |
| What the x1's own protection leaves after 2 s | no protection modelled | 56 / 49 A |

*Expected / 1.42 times the heat. The x1 figure also carries the hotter-junction penalty.*

In the expected case the custom stage gets through 2 s at the full 60 A and the x1 does not. Our first version left that out. The junctions are only 3 °C apart, so most of the gap is the x1's cautious guess, not hotter hardware. A custom board needs cautious protection too. With 1.42 times the heat, both pass 150 °C. That stage has no board, and it switches four times as often.

**Revision B: no conclusion.** On its heatsink (45 °C air, 50.4 V, 20 kHz) the x1 would not hold 30 A. Its protection trims to about 29 A expected or 25 A pessimistic. Forced to 30 A, its junction would be 123 or 168 °C. The project reports 138 to 142 °C for Revision B, but that is a board temperature, not a junction, so the two cannot be ranked.

## Can you trust the model?

We read copper, holes and part positions from the maker's board file and solved heat flow on 0.5 mm cells. One number per cooler is fitted to the maker's idle test.

| Check | Result |
|---|---|
| Five hand calculations | within 5% or tighter |
| Our loss formula against the maker's compiled code | within 0.02% |
| Each junction above the thermistor, against the maker's network | five of six within 11%, one 30% high. The hottest is within 1% |
| Flat plate, 8.6 K/W measured | 8.6 K/W |
| Halving the cells to 0.25 mm, steady heat | hottest junction under 0.5 °C higher |

Three things do not agree:

1. **When turning, the maker's 2025 table shows a warmer thermistor than our expected case**, by 11 to 50%. The maker's own 2026 formula also gives less heat than that table.
2. **Our junction warms less in 200 ms** than the maker's guess: 1.7 against about 3 K/W. The pessimistic case adds 1.2 K/W for this.
3. **On two other moteus boards we read up to 1.7 times too hot** with the copper thickness in their files, or 30% low to 25% high with twice the copper. The real thickness is unknown.

## What the review changed

All nine objections were valid in substance. We re-ran each one. Every number now comes from 0.5 mm cells, because 1 mm cells hid the cut at 37.8 V. Two details came out differently:

- The reviewer found that placing the thermistor correctly removes the project's 37.8 V cut. That holds on 1 mm cells. On 0.5 mm cells 57 A is left.
- The 2 s advantage of the custom stage is real in simulation, but it comes mostly from the x1's protection, as shown above.

Eight new tests hold these mistakes as known answers. One checks the main table here against the results file.

## The one test worth buying

One x1 ($175) and its fan ($32), list prices in the project's records, plus a thermocouple (about $20, estimate). It also needs a supply, a motor and a way to lock the shaft, which you do not have yet. Hold 30 A, step to 60 A for 200 ms and 2 s, and log the drive's temperatures. A cut within 200 ms at 33.6 V, 15 kHz and 40 °C air would prove both our cases wrong. At 37.8 V it would show the pessimistic case is nearer the truth.

## What this does not show

- Anything measured. We found no outside heat test of the x1.
- That the pessimistic case is a worst case. It covers the maker's table, not unit variation, dust, altitude, ageing, a dead fan or a closed box.
- Motor heating. At 30 A stalled the motor will usually overheat before a fan-cooled drive.
- The drive's power limit, beyond the 48 V note above.
- Pulses on any bought drive other than the x1, or a drive powered up already hot.
- Which firmware a new x1 ships with, or whether it has this junction guess.
- How a custom board would protect itself, or whether it would solve sealed or hot joints.

## Run it again

From `independent/commercial`:

```
bin/light python3 studies/thermal/extract.py x1
for i in 1 2 3 4 5 6 7 8; do bin/light python3 -m studies.thermal.run models; done
for part in base margin edge gear cause cool1 cool2 cool3 cool4 settings compare; do bin/light python3 -m studies.thermal.run $part; done
for m in mesh blind coolers; do RTIMEOUT=300 bin/light python3 -m studies.thermal.$m; done
bin/check
```

Numbers: [results.json](../../../independent/commercial/studies/thermal/results.json), [mesh.json](../../../independent/commercial/studies/thermal/mesh.json), [blind.json](../../../independent/commercial/studies/thermal/blind.json), [coolers.json](../../../independent/commercial/studies/thermal/coolers.json). Tests: [test_thermal.py](../../../independent/commercial/tests/test_thermal.py). Maker's constants: `vendor/moteus/fw/moteus_hw.cc:580-661`. Heat table and idle tests: `vendor/moteus/docs/mpat.html:3105-3136`, both at `dfd74db6`. Project numbers at `b4a9646`: `docs/rev-c/JUNCTION.md`, `docs/rev-e/REDUCTION.md`, `board/rev-b/fields/COOLING.md`, `revc/evidence/contact-heat-losses.csv`.
