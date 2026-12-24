# Reality: what stands after three second opinions

**Seven changes stand, all to the bench plan or the next simulation. None changes what to buy or argues for a custom drive.**

Counted 2026-12-23; a change needs two of three votes. Nothing was measured: figures are hand sums or simulation. Details: [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md).

## Changes that stand

| # | Final wording | Votes | Evidence | Affects |
|---:|---|---:|---|---|
| 1 | **Read the holding current both ways:** lift to 0.3 rad, read; lift to 0.4, lower to 0.3, read. The average gives the load, half the difference the friction. | 3 | Limits 11.4 A lowered, 15.6 A lifted; locked range 10.8 to 12.9 A | `BENCHDAY.md` step 9 |
| 2 | **Spin the bare motor first,** note its drag and subtract it. Do not just widen the friction mark. | 3 | 0.61 + 0.8 = 1.4 N·m; the limit is 1.05. A wider mark passes bad gears | BENCHDAY, new step |
| 3 | **Ten brake closings cool, ten warm, on the brake alone (card A).** Warm it on purpose. Record temperature and slipping torque. | 3 (place: 2) | Ten stops add under 1 °C. The maker's reductions start above 60 °C (mayr B.8981.EN p. 15) | Card A |
| 4 | **Second virtual joint: load at the hand first,** then torque per ampere ±10% and added motor drag 0 to 2.5 N·m. Our 0.61 N·m already contains some drag. | Load 2, others 3 | Hand moves 137 mm, or 195 with a hot brake | `data.py`, card D |
| 5 | **Plan a gentler stop for it:** about 60 rad/s², not 100. *New, from the reviewers.* | 2 | 100 needs 73 A; the limit is 60 A | `host.py` line 6 |
| 6 | **Two readings outside do not prove the model wrong.** Reword the kit and the next prediction; keep the locked file. | 2 | Ten independent 90% ranges accuse a right model 26% of the time | `judge.py`, `predict.py` |
| 7 | **No simulated stop distance is clear space.** Say so under the prediction table. | 2 | Without a brake the arm falls | `VIRTUALJOINT.md` |

Card E (hand sum against simulator) also stands: two votes, low priority.

## Clashes settled in our own files

- **73 or 80 A?** 73 A. Our friction grows with load (`data.py`, `FRIC`); the 80 A sum held it fixed.
- **Would the published 12% gap show at the flange?** Not by reviewer 1's route. The kit's reading is a power balance (`fits.py`, `magnets`), not a voltage test.
- **Is change 6 already done?** Only on the page. `judge.py` still prints WRONG at two.
- **Is the bare motor already spun?** No. [MEASURE](../../MEASURE.md) step 6 is for a finger-size motor.
- **"Not twice":** the kit already closes the turning brake four times, twice at each of two speeds.

## Changes that fell

- **Widen the torque-per-ampere mark:** one vote. It would hide weak magnets. The mark is lopsided, though: about 7% below the label passes, but only 2% above.
- **0.3 to 10 ms of delay in every machine:** one vote. The source's third robot fitted 0.0 ms. A late order does not lengthen a frozen-drive stop, and the board compares the joint with the order it heard. Keep one stress case (two votes).
- **"Expect 7 to 10% drift":** no support for the size. A railcar's shoes do not predict our brake.
- **Cobot stop as a yardstick:** one vote. Its printed angle is too small for steady braking from the printed speed.
- **"Empty the whole reach" as a new change:** right, but BENCHDAY line 12 already orders it.

## Undecided

| Question | What would settle it |
|---|---|
| Correct `EVIDENCE-MECHANICS.md` line 34 (one vote) | A second reader opens [2110.01562](https://arxiv.org/abs/2110.01562), section III-D |
| Kit wording when torque per ampere alone fails (one vote) | Bare-motor spin, weighed lever, outside current probe |
| Is ANYmal's damping near 5 real? | That team's drive settings, with units |
| Does the 100 N·m flange survive a strong brake with the load at the hand (about 102 N·m)? | Its overload limit, before ordering |
| Can the coil alone bring the brake to 60 °C? | Coil on, thermometer, no motion |

**Order of work:** bare motor, brake alone, second prediction. Holding both ways comes last, with nobody within reach.
