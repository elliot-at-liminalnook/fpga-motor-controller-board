# Verdict: 8 or 9 lithium cells?

**Keep nine as the planning number, and buy no pack. We are about 60% sure.** Nine wins only because our example leg must turn at 12 rad/s. That speed is invented, and neither side questioned it. If the real legs stay below about 9 rad/s, eight is the better choice.

Judged from [side A](battery-A.md) (eight) and [side B](battery-B.md) (nine). Nothing was measured.

**Clamp:** a switch and resistor that burn returned braking energy. **Bad day:** weaker motor, more winding resistance, double gear friction.

## What decided it

**1. At 15:1 and 12 rad/s, eight cells are too slow.**
- Nine have 8.7% to spare, and 1.0% on a bad day. Eight fall 3% and 10% short.
- Our check, bad day: the motor needs 12.5 V per phase. Nearly empty, nine give 24.8 × 0.88 / √3 = 12.6 V. Eight give 11.2 V.
- Source: `studies/legratio/points.csv`, `studies/package/sweep.py`. Type: our calculation. Confidence: high for the order, low for 1%.
- Side A's case needs 12:1 gears, which wait for two measurements.

**2. Our simulated robot does not ask for that speed in a crouch.**
- Its knee peaks at 3.75 rad/s and 53.6 N·m in a half-second crouch (`studies/robotpack/results/gear.json`).
- By hand, at 15:1 on a bad day, eight cells reach about **10.5 rad/s** at 34.56 N·m. At the motor model's 80 A limit they reach about 9 rad/s.
- B's "15:1 misses the knee case by 3%, on voltage" joins the knee's torque to the example leg's speed.
- Type: estimate. Confidence: medium. We found no stored peak speed for walking, recovery or landing.

**3. Eight cells' safety lead is real, but smaller than A says.**
- With a dead clamp and hot diodes, the supply peaks at 47.5 V on eight and 52.9 V on nine. The limit is 54 V (`studies/package/supply.json`; moteus `hardware.md`).
- In that case, eight diodes per drive reach about 165 °C, **at either cell count**. Their limit is 150 °C. Sixteen reach 142 °C ([Regen](../../topics/REGEN.md)).
- With the clamp working, nine keeps 11.7 V of room.
- Type: our simulation. Confidence: medium for the gap, low for each peak.

## Other points

| Point | Ruling |
|---|---|
| The maker advises at most 8 cells | Upheld, for sharp braking without an always-attached battery that can charge. The guide gives no test |
| "Eight at 12:1 beats today's choice" | The gear earns that. At 12:1 and 20 kHz, nine leads 19% to 14% |
| Nine passes no bad day at the delivered 15 kHz | Upheld for two-stage gears. Nine needs 20 kHz |
| B's idea: charge nine to about 35.8 V, with SMCJ36A diodes and a 38.5 V clamp | Promising, unproven. The diode conducts from 40.0 V at 25 °C, so about 39.0 V at 0 °C ([Vishay 88394](https://www.vishay.com/docs/88394/smcj.pdf), p. 2). That is close to the clamp |

## Cheapest evidence that would reverse this

**Experiment card**
- **Question:** what joint speeds and torques occur together in our walking, recovery and landing runs?
- **Why:** speed is the main reason for the ninth cell.
- **Method:** read them from stored runs, or log one rerun. Repeat the 15:1 check on eight cells with those pairs.
- **Expected by hand:** crouches stay near 4 rad/s. The rest is unknown.
- **Would change our minds:** every pair stays below 9 rad/s. Then choose eight at 15:1.
- **Load:** light if stored, heavy if rerun. **Priority:** high.

A bench clamp or diode that misses its predicted voltage would also favour eight.

## What to do now

1. **Buy no pack.** First bench steps use a current-limited supply.
2. **Design for nine, the harder case for voltage.** Going down to eight later means resetting the clamp, diodes and drive limits.
3. **Run the speed card first.**
4. **Then run B's card**, with eight and sixteen diodes per drive.
5. **Treat "the battery refuses charge" as normal** at either count.
6. **Say on the main pages** that nine rests on an example speed of 12 rad/s.
