# Second verdict: a single brake goes on the motor side, and only where nobody can be below

Written 2026-12-23, first verdict unread. Nothing was measured. Joint numbers: simulation or hand sums.

## Decision

1. **One brake:** motor side, mayr size 80, hub on the gear's input shaft, strong steel output shaft.
2. **Somebody could be below:** one brake is not enough on either side. Add a holder after the gear and close both together.

**How sure:** point 1 medium, about 70 %. Point 2 high.

## Deciding facts

**1. Side B's best case is one where one brake is not acceptable.** Where people cannot be kept from under the load, German insurers' guidance proposes a redundant device ([FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), p. 6, row A3).

**2. The belt brake has almost no torque to spare.** mayr's [test leaflet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) (p. 1) wants the lowest brake torque above 1.25 times the test torque.

| Brake temperature | Largest test, belt Lean 80 | Largest test, motor side |
|---|---:|---:|
| Up to 60 °C | 27.5 / 1.25 = 22.0 N·m | 60 / 1.25 = 48 N·m |
| 60 to 80 °C | 24.75 / 1.25 = 19.8 N·m | 54 / 1.25 = 43 N·m |

B's own start test needs 22.5 N·m, so it misses even when cool. The leaflet allows test factors from 1 to 1.3: a thin margin, not a ban.

**3. "273 of 300" is fragile.**
- It comes from a small model of the arm alone. The belt brake never ran in the full joint.
- Nine in ten arms stopped within 96 mm. The pass limit is 100.
- That model forgives arms already moving down fast by about 20 to 30 mm ([code review](../code-studies/holdarm-REVIEW.md), N1). Some passes may be failures.
- Lean 90 has the torque but held only 234.
- The belt's tooth strength is unchecked.

**4. The motor brake is better tested, and its hole is real.** In the full joint it dropped 20 of 20 arms with a broken coupling and 18 of 20 with a slipping gear.

## Where side B is right

- **Separate paths.** One broken gear no longer defeats both drive and brake.
- **Its start test loads the gear.**
- **Hard stops spare the gear,** though not down to 4 N·m. That sum omits gear play. With 30 mrad, the arm alone slows at (27.5 − 17.28) / 0.18 = 57 rad/s². The gap closes at √(2 × 57 × 0.03) = 1.85 rad/s. The hit is about 1.85 × √(1614 × 0.128) = **27 N·m**, or 46 with the strongest brake. The simulated motor-brake stop gives 84.

Two limits on that gain:
- If a clamp slips beyond today's joint sensor, [no rule notices](../failures/part-03-REVIEW.md), so no brake is told to close.
- A caught arm still drops 66 mm in the middle case.

**Given no weight:** what other robots do (mostly patents), and failure rates (the library has none for this gear or belt).

## What would reverse it

The first, plus either of the others:

1. The belt-only joint passes the full fault list with N1 repaired: 9 in 10 broken couplings held, no more falls in total, belt teeth checked, at least 28.1 N·m warm.
2. The gear or steel shaft fails below 105 N·m, the strongest motor-brake stop.
3. Endurance data show gears or couplings failing more often than belts.

**Next:** side B's card, after repairing N1.

## Evidence

- **Maker's specification, high:** mayr P.898000 p. 6; B.8981.EN p. 15; leaflet.
- **Simulation, medium for order, low for numbers:** [HOLDARM](../../topics/HOLDARM.md).

Affects: `RECOMMENDATION.md`, `topics/HOLDARM.md`.
