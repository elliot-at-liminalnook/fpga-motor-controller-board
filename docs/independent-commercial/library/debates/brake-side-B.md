# If the joint gets one brake, put it on the arm side of the gear

Written 2026-12-23, against [side A](brake-side-A.md). Nothing was built or measured by us. Project numbers are simulation or hand estimates.

**The case:** one broken gear or coupling makes a motor brake useless. A small brake on a 5:1 toothed belt after the gear still holds.

| Held within 100 mm, of 300 simulated arms | Coupling breaks | Gear slips |
|---|---:|---:|
| Nothing after the gear (motor brake alone) | 0 | 20 |
| Belt brake, mayr Lean 80 | **273** | **281** |

**Its limit:** it is weaker and heavier, and the belt's teeth are unchecked.

**What I defend:** the large pulley fixed to the arm itself, not to the gear's output shaft. Side A is right to reject the 2.66 kg brake directly on the joint: it held 12 of 300.

## Three reasons

**1. The two ways of holding stop sharing a part.** The brake can hold the arm, or the drive can, through the gear.

| What breaks | Brake on the motor | Brake on the arm |
|---|---|---|
| Gear or coupling | Both ways lost | Brake holds |
| Brake | Drive can hold | Drive can hold |
| Drive | Brake holds | Brake holds |

"Can" means a healthy drive that is still on. In simulation it kept 15 of 20 arms up when a motor brake was dead. That is not simulated with a belt brake.

**2. The start test then checks the gear too.** The drive pushes 22.5 N·m, 1.3 times the load, against the closed brake. Only with the brake on the arm does that push pass through gear and coupling.

**3. Hard stops spare the gear.** It only has to slow the rotor, not the arm.

- Slowing: (27.5 − 17.28) / 0.308 = 33 rad/s².
- Rotor seen at the joint: 0.128 kg·m². Gear load: 0.128 × 33 = **4 N·m**.
- Motor brake, same rigid sum: 60 − 0.128 × 139 = **42 N·m**. The full simulation gave 84.
- Play and vibration add to both. My figure is not simulated.

## Side A, point by point

**"The gear multiplies the brake."** So does the belt: 5.5 × 5 = 27.5 N·m. The motor brake gains 15 against 5 here.

**"It catches the arm sooner."** Against the belt brake the gap is small. Side A's formula, sound gear, 24 to 32 ms:

- 0.2 × 56.1 × t² × (1 + 56.1 / 33.2) = **17 to 31 mm**, against 9 to 16 mm.

Side A pays the whole fall when the gear breaks.

**"It resists a pushing drive better."** Yes, but that case needed three faults at once. A broken coupling is one. Both sides need the supply cut.

**"It is under the 28.1 N·m wanted."** Yes. Lean 90 gives 39.5 N·m, or 31.6 above 80 °C, for 0.2 kg more. It is slower, 36 to 48 ms, and held 234 and 272.

**"Practice agrees."** Mostly. But Kassow's patent claims an output brake that works "even if the flexspline is broken" (the gear's thin flexing cup). An Ederer crane patent puts an emergency pin on the rope drum, outside the drive train. Both **add** it to a normal brake.

## The two worst facts for this side

**1. It is weaker and heavier.** It gives 1.6 times the load, and 1.3 times above 80 °C. The motor brake gives 3.5 times. The parts weigh about 1.0 kg against 0.52. It cannot hold a motor pushing with 27 A (50.9 N·m with the load).

**2. It moves the single weak point; it does not remove it.** If belt, pulley or brake fails while the drive is off, the arm falls. We found no sold robot joint built this way. We have no failure rate for gear or belt, so nobody can show that the trade pays.

## What to do

1. **One brake, and the load could fall on somebody:** arm side. Nobody stands under it even so.
2. **One brake, and nobody can be below:** take side A's.
3. **Two brakes allowed:** fit both and close them together. Here we agree.

## Experiment card

- **Question:** does a single belt brake do as well in the full joint? Reasons 1 and 3 depend on it.
- **Method:** the full fault list with only the belt brake, sizes 80 and 90, with and without the drive holding on.
- **Expected:** 17 to 31 mm drop on a sound gear, gear load under 30 N·m, 9 in 10 broken couplings held.
- **Would change our minds:** more falls in total than with the motor brake, or gear load above 60 N·m.
- **Load:** heavy. **Priority:** high.

## Evidence

- **Our simulation, medium for order, low for numbers:** [HOLDARM](../../topics/HOLDARM.md), [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) (27 A), [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) (84 N·m).
- **Maker's specification, high:** mayr ROBA-servostop catalogue pp. 6 and 10. The torque is "very likely", not guaranteed. Grip times with our coil clamp are estimates.
- **Hand estimates, medium:** inertias from [places](../brakes/places.md), test push from [brakes](../brakes/REPORT.md). Belt and pulleys, 0.45 kg: low.
- **Patents, high for the text, unverified for products:** [Kassow, claim 21](https://patents.google.com/patent/US11850736B2/en), [Ederer, claim 1](https://patents.google.com/patent/US4175727A/en), read through a summarising tool.
- **Not found:** what lift and nuclear-crane rules say about where a brake must act.

Affects: `topics/HOLDARM.md`, `RECOMMENDATION.md`, `topics/STOPBOARD.md`.
