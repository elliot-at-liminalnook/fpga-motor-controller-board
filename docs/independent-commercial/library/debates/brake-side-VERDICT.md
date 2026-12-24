# Verdict: one brake goes on the motor side, but above a person one is never enough

2026-12-23. Judges [side A](brake-side-A.md) (motor side) and [side B](brake-side-B.md) (arm side). Nothing was built or measured. Project numbers are simulation or hand estimates.

## Decision

- **Only one brake:** motor side, hub on the gear's input shaft. Confidence: medium, about 3 in 4 (our judgement).
- **Somebody could be under the arm:** two holders, one on each side of the gear, closing together. Confidence: high. Both sides agree.
- **Brake straight on the joint, no belt:** no. It held 12 of 300 simulated arms after a coupling broke.

## What decided it

**1. Side B's special case should not exist.** B wants the single brake on the arm side when the load could fall on somebody. Where standing below cannot be prevented in normal production, the German accident insurers propose *redundant* holding (FBHM-005, table 1, p. 6). Moving one brake is not redundancy. Elsewhere B itself takes A's brake.

**2. The belt brake misses its margin.** The start test pushes with 1.3 × 17.28 = 22.5 N·m. mayr wants a brake 1.25 times stronger, after heat losses: 28.1 N·m.

| | Cool | Above 80 °C (−20 %) |
|---|---:|---:|
| Motor brake, 4 N·m × 15 | 60 N·m | 48 N·m |
| Belt brake, mayr Lean 80, 5.5 N·m × 5 | 27.5 N·m | 22.0 N·m |

Hot, the belt brake is weaker than its own test. The larger Lean 90 passes (39.5 and 31.6 N·m), but is slower and held 234 arms, not 273.

**3. The belt brake's good result comes from a small model.** It has an arm, gravity and a holder, but no drive. The belt brake never met the joint's full fault list. Its teeth are unchecked: 47 N·m at a 71.6 mm radius is 656 N.

## Where side B is right

- A broken gear or coupling makes the motor brake useless. In the full joint, 20 of 20 arms fell when the coupling broke.
- Testing a motor brake does not load the gear.
- The motor brake's hard stop loads the gear: 84 N·m simulated, 105 by hand with the strongest brake. The kit's aluminium shaft may twist for good from about 100.

**Unknown:** how often gears break compared with belts or brakes. No published rate found. If gear breaks dominate, B is right.

## What did not decide it

- **Drop on a sound gear:** 9 to 16 mm against 17 to 31 mm.
- **A motor pushing with 27 A:** that needs three faults at once.

## Cheapest evidence that would reverse it

1. **Paper, light, first:** the belt maker's tooth rating. Below 656 N, this belt is out.
2. **Simulation, heavy, if the teeth pass:** the full fault list on the same machines, once with only the motor brake and once with only a Lean 90 belt brake. *Reverses it:* fewer falls in total with the belt, no new false stops, gear load under 60 N·m.
3. **Hardware, later:** twist three gears with steel shafts to failure, shielded, nobody in reach. *Reverses it:* one fails below 105 N·m. The motor brake could then cause that fault itself.

## What to do now

1. Keep the mayr size 80 on the motor side, hub on the gear's input shaft.
2. Replace the aluminium output shaft with steel.
3. In ordered stops, let the drive slow the arm first.
4. Compare motor and joint angle whenever the arm carries load. The brake test misses the gear.
5. Say in `RECOMMENDATION.md`, beside "every loaded joint: a brake", that a heavy arm needs a second holder after the gear. Nobody stands below before real tests.
6. Keep the second gear as that holder: with a broken coupling, 0 of 20 arms fell in the full joint.

## Sources opened

- [HOLDARM](../../topics/HOLDARM.md), `studies/holdarm/parts.py`, `compare.py`: our simulation. Confidence: order medium, numbers low.
- mayr brochure P.898000.V06.EN, pp. 6, 8, 10, and brake test leaflet, p. 1: maker's specification. Torque is "very likely", not guaranteed.
- [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), German edition, 17.08.2021.
- [Gears](../gears/REPORT.md), [brakes](../brakes/REPORT.md), [PARTS](../../../../independent/commercial/joint/outside/PARTS.md): stop loads and shaft strength, estimates.
