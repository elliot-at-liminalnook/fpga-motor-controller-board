# Comparison: the blind leg landing against our leg model

**The two agree once both are put in body weights. They do not describe the same leg.** The blind page lands 40 kg on one leg. Our model lands 8 kg. Our forces can stay, but only with "8 kg on this leg" written beside them. [LANDCATCH.md](../../topics/LANDCATCH.md) does not say so until line 200, far below its advice.

**The advice does not carry over to our 43.5 kg simulated robot.** By hand, the 46 mm block is overloaded with half that robot on the leg at 1.8 m/s, and with 40 kg on it at either speed.

Everything here is our simulation or a hand estimate. Nothing was measured on a leg of ours. No code was run for this page.

## The two values

*Body weight* here means the weight of everything that lands on the leg.

| | Blind page | Our model, full set |
|---|---|---|
| Mass on the leg | 40 kg | 8.4 kg (body 8, foot 0.35, plate 0.05); the body varies by 10 % |
| Weight | 392 N | 82.4 N |
| What stops it | One spring, 40 kN/m, no damping | Sprung foot, gear with rotor, brake, tied windings, 46 mm block |
| What failed | Motor off from the start | Four kinds of failure at eight moments, worst moment kept |
| Kind of number | Best guess and range | Middle and largest of 200 machines |

"Full set" is the planned brake, tied windings and the catalogue block TR76-46. Peak force of the ground on the foot:

| Speed | Blind | Ours, torque gone: middle / largest | Ours, gear broken: middle / largest |
|---|---|---|---|
| 1.2 m/s | 1,960 N (1,500 to 4,600) | 393 / 460 N | 553 / 641 N |
| 1.8 m/s | 2,700 N (2,000 to 6,600) | 499 / 611 N | 696 / 898 N |

The "about 930 N" on our page is a different quantity. It is the largest force **in the leg**, 927 N, with the gear broken at 1.8 m/s.

**Time to stop:** blind 58 and 55 ms. We have no value to compare. Our page gives none, and the model's result list has no such entry.

Sources: `independent/commercial/studies/landcatch/results/built.json` ("ground" and "leg"), `model.py` lines 13, 36 and 45, `sim.c` lines 99 to 101. The folder `independent/commercial/joint` has no landing input. The landing inputs are in `model.py`.

## Do they agree?

**In newtons, no: about 5 times apart. The mass explains it,** because 40 / 8.4 = 4.8.

**In body weights, yes.**

| Speed | Blind | Ours, torque gone: middle / largest | Ours, gear broken: middle / largest |
|---|---|---|---|
| 1.2 m/s | 5.0 (3.8 to 11.7) | 4.8 / 5.6 | 6.7 / 7.8 |
| 1.8 m/s | 6.9 (5.1 to 16.8) | 6.1 / 7.4 | 8.4 / 10.9 |

All eight of our values lie inside the blind range. We divided by the nominal 82.4 N, so "largest" is good to about 10 %.

**Why body weights are the fair scale.** The blind stiffness was chosen by matching measured body weights at a similar speed. So stiffness divided by mass carries over, and stiffness alone does not. By hand, with the blind formula and v = 1.2 m/s:

- Stiffness for 8.4 kg: 40 kN/m × 8.4 / 40 = 8.4 kN/m.
- Peak: 82.4 + sqrt(82.4² + 8,400 × 8.4 × 1.44) = 82.4 + 329 = 412 N. Ours is 393 N, 5 % lower.
- At 1.8 m/s the same sum gives 568 N. Ours is 499 N, 12 % lower.

**This scale matters.** Keeping 40 kN/m for the light leg would give 783 and 1,129 N, about twice our middle values.

**The close match is partly luck.** The blind best value is good to a factor of two by its own account. It has no damper, no foot plate and no rotor. Ours has all three:

- *Foot damper:* 240 N·s/m × 1.2 m/s = 288 N at first touch, and 432 N at 1.8 m/s. A healthy leg in our model peaks at 232 to 316 N and 347 to 456 N. So much of our force probably comes from this assumed damper.
- *Rotor:* through the gear it acts like about 4.0 kg beside the 8 kg body. It resists the first fold until the gear breaks.

**They also agree about the brake.** The blind page says a brake triggered at touchdown may close too late. Ours, with the brake alone and torque gone, hit the stop on 183 of 200 machines at 1.8 m/s, but on only 4 of 200 at 1.2 m/s.

## Which is better supported?

| Question | Better supported | Why |
|---|---|---|
| Force on **our 8 kg example leg** | Ours, medium to low | It models the actual parts and was checked against ten hand sums. But the foot is unbuilt and the block's curve is scaled from another size |
| Force on **a 40 kg robot** | Blind, low | It is the only one of the two with that mass. Its closest test leg weighed 0.408 kg |
| Rough size in body weights | Both together, medium | Two different routes give 5 to 8. The blind route uses other people's measurements |
| Stop time | Blind, low | We have none |

Neither found or made a measurement of a leg near 40 kg with its motors off.

## What 40 kg would do to our parts

**This is the most useful result of the comparison.** Our page says that a landing leg carries little energy. That holds for 8 kg.

Method, as a rough upper limit:

- Take the gear as broken, so only foot and block catch the body.
- The body may sink 65 + 46 + 22 = 133 mm: normal fold, block and foot plate.
- Energy per kilogram = v² / 2 + 9.81 × 0.133 = 2.02 J at 1.2 m/s and 2.92 J at 1.8 m/s.
- Subtract what the foot spring can store: 28,000 × 0.022² / 2 = 6.8 J.
- The rest is left for the block. Its maker allows 34.5 J per hit and 43 J in an emergency.

| Mass on the leg | Left at 1.2 m/s | Left at 1.8 m/s | Block |
|---|---:|---:|---|
| 8.4 kg, our model | 10 J | 18 J | fine |
| 14.8 kg, [one-leg study](../../topics/WHOLELEG.md) | 23 J | 36 J | fine, then at its limit |
| 21.75 kg, half of 43.5 kg | 37 J | 57 J | at its limit, then too small |
| 40 kg, blind page | 74 J | 110 J | too small at both |

- **This sum is on the high side.** For 8.4 kg at 1.8 m/s it gives 18 J. Our [landing review](../landing/REVIEW.md) bounds the same case at 10.5 J from stored results. The foot damper and a shorter fold explain at least part of the gap.
- So "at its limit" is undecided. At 40 kg the excess is too large for that error to matter.
- **The foot spring runs out too.** At full stroke it pushes 28,000 × 0.022 = 616 N. That is 7.5 body weights for our leg and 1.6 for 40 kg.
- **The brake gets marginal.** At our 12:1 and 0.14 m lever, 4 N·m holds 4 × 12 / 0.14 = 343 N at the foot. A 40 kg robot on one leg weighs 392 N. Friction and a better-than-rated brake may help.

A heavier leg would need a different block, foot spring and probably brake. This page does not size them.

## Should our value change?

**The numbers: no.** Nothing in the blind page contradicts them for 8 kg.

**The wording: yes.** Proposed changes to LANDCATCH.md, for its editor:

1. State in the opening lines: "8 kg on one leg. Not our 43.5 kg robot." [LEGRATIO.md](../../topics/LEGRATIO.md) line 113 already says this about its own landings.
2. Give the 930 N as about 11 body weights, and as a force in the leg with a broken gear.
3. Limit "up to 1.8 m/s" and "a landing leg carries little energy" to that mass.
4. Say that the time to stop is not recorded.

**What this would move:**

- The 46 mm block stays the lead idea, but the part TR76-46 becomes an example for a light leg.
- The 1.8 m/s limit has no support for the full robot.
- Expected foot force for half the robot (213 N of weight), at the same body weights and 1.8 m/s: 6.1 to 8.4 × 213 = 1.3 to 1.8 kN. With the whole robot on one leg, about double. This assumes springs made stiffer in proportion to the mass.
- The order to buy moteus drives does not depend on any of this.

**One caution for the blind page.** Its closest test, at 6.3 body weights, was a leg with a damper. The same page says that this was almost twice the spring-only leg. So 40 kN/m may be high for a leg without a damper. We did not reopen that paper.

## Experiment card

**The same landing with a heavier body**

- **Question:** up to what mass does the full set keep the leg off its hard stop at 1.2 and 1.8 m/s?
- **Why it matters:** every catch result so far is for 8 kg.
- **Method:** repeat the full set with 8, 15, 22 and 40 kg on fresh machines. Change the drive's assumed weight with the body. Run once with today's parts and once with foot, block and brake scaled to the mass. Also store the time from first touch to lowest point.
- **Expected by hand:** today's parts pass at 8 kg, are doubtful at 15 to 22 kg and fail at 40 kg with a broken gear. Scaled parts give 5 to 8 body weights. Stop time near 60 ms.
- **Would change our minds:** no hits at 40 kg with today's parts, or more than 12 body weights with scaled parts.
- **Load:** light, probably. The study has run through the light queue before.
- **Priority:** high if legs are in scope. Do it before asking for quotes on a block.
