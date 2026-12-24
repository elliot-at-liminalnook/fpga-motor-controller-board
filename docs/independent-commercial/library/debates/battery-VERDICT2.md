# Second verdict: 8 or 9 lithium cells

**Plan for eight cells at 15:1. Buy no pack yet.** The ninth cell buys speed above about 10.5 rad/s on a bad day. Our own stop board trips at 10.

**How sure:** about 65%. The arithmetic is firm; the speed we need is not.

Independent judge, 2026-12-23. Project numbers are simulation or estimates.

**Bad day:** motor 10% weak, 30% more winding resistance, double gear friction. **Clamp:** a switch and resistor that burn returned braking energy.

## Deciding facts

**1. The case for nine rests on 12 rad/s, a speed we chose.**
- There, B is right: eight cells at 15:1 fall 3% short, 10% on a bad day.
- But our simulated robot's knee plan peaks at 3.75 rad/s (`studies/robotpack/results/gear.json`). The virtual joint's moves peak at 6.3 ([guesses](../guesses/SECOND-2.md)).
- The stop board trips at 10 (`joint/outside/boards.py`, `over=10.`). Job and board disagree; neither side said so.

**2. At 10 rad/s, eight cells have enough voltage at 15:1, even on a bad day.** Hand sum, 56.7 A, 20 kHz:
- Available: 22.04 V × 0.88 ÷ √3 = 11.20 V per phase.
- Needed: resistance 2.35 V, magnets 8.30 V, inductance 1.68 V. Together √(10.65² + 1.68²) = 10.78 V.
- **Room: 4%,** or 1 to 2% with the heaviest guessed rotor.
- At 12 rad/s: 12.47 V; the study has 12.48.

**3. Nine has no reliable bad-day pass to defend.**
- The [gear review](../code-studies/legratio-REVIEW.md) found motor drag missing while standing. The 15:1 margin moves from +1% to between 0 and -7%.
- That is winding heat. No battery fixes it.

**4. Eight follows the drive maker's advice:** at most eight cells for sharp braking, unless a battery able to charge is always attached (moteus `electrical-setup.md`, line 108).

**5. Eight leaves more room after a double failure.** With battery lost, clamp dead and diodes hot, the peak is 47.5 V on eight, 52.9 V on nine. The limit is 54 V (`studies/package/supply.json`).

## Where side A claims too much

- **The 52.9 V leaves out the drives' own voltage stop,** set at 47.8 V. Stored single-joint rows that pass it peak at 48.2 to 49.3 V ([supply review](../code-joint/supply-REVIEW.md)).
- **Eight does not cure a dead clamp.** From 85 °C, eight diodes per drive reach 165 °C at either count. Their limit is 150 °C ([Regen](../../topics/REGEN.md)).

## What eight costs

- 12.5% more current, 27% more wire heat.
- One ninth less energy.
- Little spare speed. A published walking simulation shows 47 N·m at 8 to 12 rad/s ([walking](../legloads/walking.md), read by eye).

## Conditions

1. Write one top speed, 10 rad/s, into the job, drive and board. Plan moves well below it.
2. Call the pack empty at about 3.1 V a cell at rest, not 2.9 ([battery review](../battery/SECOND-3.md)).
3. Run 20 kHz with the fan. Bench-test clamp and diodes.

## What would reverse it

- **A planned move needs over 10 rad/s near peak torque:** nine, with the board's limit raised.
- **Measured motor voltage at 10 rad/s exceeds 11.2 V per phase:** nine, or a lower speed.
- **B's idea works** (nine held to 35.8 V, lower-voltage diodes, under 50 V with the clamp dead): choose by speed.

## Experiment card

- **Question:** does 15:1 on eight cells pass every check at 10 rad/s? It decides this verdict.
- **Method:** rerun the gear sweep at 8, 10 and 12 rad/s, with motor drag and both rotor extremes.
- **By hand:** voltage passes at 10, fails at 12.
- **Changes our minds:** a voltage failure at 10.
- **Load:** light. **Priority:** high.
