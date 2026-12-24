# Battery debate, final: 8 or 9 lithium cells

**Plan on eight cells with 15:1 gears, by two votes to one. Buy no pack yet.** Confidence: about 60%. The voltage sums are firm. The speed our legs need is not.

Project numbers are simulation or estimates. Nothing was measured.

**Bad day:** weaker motor, more winding resistance, double gear friction. **Clamp:** a switch and resistor that burn returned braking energy.

## The vote

| Judge | Vote | Sure |
|---|---|---:|
| [First](battery-VERDICT.md) | Nine for planning; eight if real legs stay below about 9 rad/s | 60% |
| [Second](battery-VERDICT2.md) | Eight, held to 10 rad/s | 65% |
| Third (this page) | Eight | 60% |

**I changed my vote.** From the debate papers alone I wrote down nine, because eight fails at 15:1 and 12 rad/s. Both judges then pointed out that we invented the 12 rad/s.

## What decided it

**1. Everyday motions fit eight cells at the knee.** [Leg loads](../legloads/choice.md), which neither verdict cites, scales human data to our robot at 15:1 on a bad day.
- Walking and stairs leave at least 53% spare speed.
- A catching step leaves 23%, or about 9% if speed is also scaled for shorter legs.
- Hand estimate from graphs read by eye. Confidence: medium.

**2. At 10 rad/s, eight cells have 4% voltage room on a bad day.** Available: 11.20 V per phase; needed: 10.78 V. I rechecked this sum. It is thin.

**3. Eight leaves more room after a double failure.** With battery lost, clamp dead and diodes hot, the supply peaks at 47.5 V on eight, 52.9 V on nine. The drive limit is 54 V (`studies/package/supply.json`).

**4. Eight follows the drive maker's advice** for sharp braking when no battery able to charge is always attached.

## Where the judges differ

- **Speed.** The first keeps 12 rad/s until disproved. The second drops it until something needs it.
- **Cheaper mistake.** The first designs for nine because its voltage is harder. The second and I prefer not to rely on 1.1 V of simulated room.
- **The stop board's 10 rad/s trip.** The second counts it as evidence. I do not: it is our own setting.

**All agree:** buy nothing, and prove the clamp and diodes.

## The best case against

- One simulated Unitree G1 walk reaches 47 N·m at 12 rad/s. On a bad day nine just reach it; eight miss by 14%.
- Human knees pass 12 rad/s recovering from a big fall, seldom with high driving torque ([Recovery](../legloads/recovery.md), a draft).

## What to do now

1. Make eight the provisional number on the main pages. Say why nine was chosen.
2. Give each joint a list of torque and speed pairs. Set the stop board's trip above them.
3. Call the pack empty at 3.1 V a cell at rest, not 2.9. Eight then have 11% room at 10 rad/s, but still miss 12 rad/s by 4%.
4. Plan sixteen diodes per drive. From 85 °C, eight diodes reach about 165 °C, over their 150 °C limit, at either cell count ([Regen](../../topics/REGEN.md)).
5. Treat "the battery refuses charge" as normal.

## Cheapest evidence that would reverse it

**Experiment card**
- **Question:** speed is the main reason for a ninth cell, so which joint torques and speeds occur together in our walking, recovery and landing runs?
- **Method:** log both, then compare each pair with the eight-cell curve, motor drag included.
- **By hand:** crouches stay near 4 rad/s. The rest is unknown.
- **Would change our minds:** a move we need passes 10 rad/s near 35 N·m. Then choose nine.
- **Load:** light if stored, heavy if rerun. **Priority:** high.
