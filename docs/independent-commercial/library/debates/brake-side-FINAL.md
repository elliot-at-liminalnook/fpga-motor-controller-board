# Final: one brake goes on the motor side. Above people, one brake is never enough

2026-12-23, third judge, who voted before reading the others. Nothing was measured. Joint numbers are simulation or hand estimates.

## Vote: 3 to 0 for the motor side

How sure, by own judgement: [first judge](brake-side-VERDICT.md) 75 %, [second](brake-side-VERDICT2.md) 70 %, third 65 %. All read the same pages, so these are not independent proofs.

## Decision and conditions

**One brake:** mayr size 80 on the motor side, if:
- nobody can be under the arm;
- its hub sits on the gear's input shaft;
- the output shaft is steel, strong enough for the hardest brake stop, 105 N·m.

**Somebody could be below:** a holder on each side of the gear, closing together. German insurers' sheet [FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) (table 1, A3) proposes a redundant device there.

## Why

1. **Side B's special case cancels itself.** It wants the arm side where a load could fall on somebody, yet keeps everybody away. Then its own rule picks the motor side.
2. **Margin.** The motor brake holds 60 / 17.28 = 3.5 times the load, the belt brake 27.5 / 17.28 = 1.6 times.
3. **Evidence.** Only the motor brake ran in the full simulated joint. The belt brake's 273 of 300 comes from a small model that is [too kind](../code-studies/holdarm-REVIEW.md) to fast-falling arms (N1).

**What we accept:** with the motor brake alone, a broken coupling dropped 20 of 20 arms.

## Where the judges differ

- **Is the belt brake too weak?** mayr wants 1.25 times the test torque, and allows tests at 1 to 1.3 times the load. At 1.3, the first judge stresses failure when hot, the second even when cool. My sum: cool, it allows 27.5 / 1.25 / 17.28 = 1.27 times the load; above 80 °C, 1.02. Thin, not forbidden.
- **How much does it spare the gear?** Side B says 4 N·m. The second judge adds gear play and gets 27 to 46. I trust the second. The motor brake gives a simulated 84.
- **What comes first?** The first judge wants the belt's tooth rating, the second a repaired model. I start with the rating.

## Do now

1. Add to `RECOMMENDATION.md`: a heavy arm needs a second holder after the gear.
2. Specify a steel output shaft. The kit's aluminium one may twist for good from about 100 N·m.
3. In ordered stops, let a healthy drive slow the arm first.
4. Compare motor and joint angle under load. The motor brake's test does not check the gear.
5. Keep the second gear with its own brake as second holder. With a broken coupling, 0 of 20 arms fell. A slipping gear plus a frozen joint sensor still dropped 9 of 20.

## Cheapest evidence that would reverse it

1. **Light:** read the belt maker's tooth rating. Below 47 N·m / 0.0716 m = 656 N, this belt is out.
2. **Heavy, after a pass:** repair N1, then run the full fault list with only a belt brake, sizes 80 and 90. *Reverses it:* fewer falls in total than with the motor brake, no new false stops, gear load under 60 N·m.
3. **Hardware:** twist three gears with steel shafts to failure, shielded, nobody in reach. *Points to the arm side:* one fails below 105 N·m.

**Missing number:** how often gears and couplings fail compared with belts. We found none. If gears fail far more often, side B is right.

## Evidence

- **Simulation, medium for order, low for numbers:** [HOLDARM](../../topics/HOLDARM.md).
- **Maker's specification, high:** [mayr test leaflet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), p. 1.
- **Hand estimate, medium:** [gears](../gears/REPORT.md).
