# If the joint gets one brake, put it on the motor shaft

Written 2026-12-23. This page argues one side. Nothing was built or measured by us. Project numbers are simulation or hand estimates.

**The case:** before the gear, a 0.52 kg brake gives 60 N·m at the joint and grips in about 24 to 32 ms. Directly on the joint, a 2.66 kg brake gives 30 N·m and needs about 97 to 127 ms.

**Its limit:** if the gear or coupling breaks, the motor brake holds nothing. A heavy arm above people needs a second holder after the gear **as well**, not instead.

"Grip" means 90 % of braking torque. Springs close both brakes; current holds them open.

## Four reasons

**1. The gear multiplies the brake.** 4 N·m × 15 = 60 N·m, 3.5 times the 17.3 N·m load.

| | Motor shaft: mayr 8981 size 80 | On the joint: mayr 8980 size 120 |
|---|---:|---:|
| Torque at the joint | 60 N·m | 30 N·m |
| Above 80 °C (−20 %) | 48 N·m | 24 N·m |
| Mass | 0.52 kg | 2.66 kg |
| Grip, maker's mean | 20 ms | 80 ms |
| Grip with our coil clamp, estimate | 24 to 32 ms | 97 to 127 ms |

mayr's margins ask for 1.25 × 1.3 × 17.28 = 28.1 N·m. The joint brake passes cool and fails above 80 °C.

**2. It catches the arm sooner.** Take a sound gear, an arm at rest and a drive that lets go. Ignore friction and play.

- Falling: 17.28 N·m / 0.308 kg·m² = 56.1 rad/s².
- Slowing: (60 − 17.28) / 0.308 = 139 rad/s², or 41 with 30 N·m.
- Hand drop = 0.4 m × ½ × 56.1 × t² × (1 + 56.1 / slowing).
- **Motor brake: 9 to 16 mm. Joint brake: 250 to 430 mm.**

**3. The joint brake is poor even at the fault it is meant for.** When a coupling broke in our small arm model, size 120 kept the hand within 100 mm on 12 of 300 machines.

**4. It resists a drive that keeps pushing better.** One simulated triple fault left the motor pushing with about 27 A.

- 27 A × 0.083 N·m/A × 15 = 33.6 N·m. With the load: 50.9 N·m.
- 60 N·m holds that. 30 N·m does not.
- At the drive's 60 A limit neither holds (92 N·m), so the supply cut stays necessary.

**Practice agrees, which is not proof.** Patents from Universal Robots and Agile Robots brake the motor shaft. ABB's CRB 1100 manual says "normally one in each motor". Kassow's patent adds an output brake, but keeps the rotor brake and prefers to avoid using the output one.

## The two worst facts for this side

**1. A broken gear or coupling drops the arm.** With one motor brake it fell on 18 of 20 machines when the gear slipped, and on 20 of 20 when the coupling broke. A second gear with its own brake brought both to 0 of 20. No better motor brake repairs this.

**2. Every hard stop goes through the gear.** Our simulation puts 84 N·m on it. The strongest allowed brake gives 4 × 1.75 × 15 = 105 N·m. The kit's aluminium output shaft may twist for good from about 100 N·m, and its maker gives no shock or fatigue rating. So this brake may help cause the failure it cannot catch.

## The other side's best answer

It is a **small brake on a 5:1 belt** after the gear: 28 N·m, about 1.0 kg of parts, 24 to 32 ms. It held 273 of 300 broken couplings within 100 mm. That defeats my speed argument.

As the *only* brake it is weaker: 28 N·m is just under the 28.1 wanted, at twice the mass. As a *second* brake I do not argue against it.

## What to do

1. Keep the size 80 brake on the motor side.
2. Mount its hub on the **gear's input shaft**. It then still holds if the motor's screws slip.
3. Let a healthy drive slow the arm first, to spare the gear.
4. Use a steel output shaft.
5. Add a holder after the gear where people can be underneath. German insurers' sheet FBHM-005 proposes redundant measures there.

## Experiment card

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

- **Question:** does the gear still hold after it fails? This decides how much worst fact 1 matters.
- **Method:** three gears, input locked, output twisted to failure by a shielded machine, nobody in reach.
- **Expected:** failure near 240 to 250 N·m, then mostly free turning.
- **Would change our minds:** all three still hold 34.6 N·m, twice the load; or one fails below 105 N·m.
- **Load:** hardware. **Priority:** high.

## Evidence

- **Maker's specification, high confidence:** mayr B.8981.EN and B.8980.EN, pp. 15 and 18. The torque is "very likely", not guaranteed.
- **Our simulation, medium for order, low for numbers:** [HOLDARM](../../topics/HOLDARM.md) (falls, 300 machines, clamp times), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) (27 A, one case), [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) (84 N·m).
- **Hand estimate, medium:** [shaft](../gears/REPORT.md), [hub place](../gears/failure.md).
- **Patents, high for the text, low for sold robots:** [Universal Robots](https://patents.google.com/patent/US8410732B2/en), [Agile](https://patents.google.com/patent/US12246445B2/en), [Kassow](https://patents.google.com/patent/US11850736B2/en) (summary).
- **Manual and guidance, high:** [ABB p. 687](https://www.manualslib.com/manual/3127656/Abb-Crb-1100.html?page=687), [FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) pp. 2 and 6.

Affects: `topics/HOLDARM.md`, `RECOMMENDATION.md`, `PARTS.md`.
