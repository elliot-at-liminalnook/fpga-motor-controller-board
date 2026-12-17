# The backing matters more than the brand name on a pad

**A 10 × 10 × 3 mm Ecoflex 00-20 block could approximate the earlier backing stiffness near 20% compression.** This addresses one region of the force curve. At 20% compression it supplies an estimated 3.22–3.32 N, below the 6.9 N recovery request. A real pad needs enough area or a second load path. The first few grams of contact need a very different geometry.

[Source data and license](../../revd/inputs/README.md#silicone-samples) · [extract](../../revd/inputs/rubber.json) · [calculations](../../revd/evidence/rubber.json)

## Compare 22 published tests at equal strain

The [Roels, Costa Cornellà and Brancart measurements](https://doi.org/10.5281/zenodo.14983287) provide compressive stress versus strain. For a first estimate, multiply the slope between 15% and 24% compression by the assumed area and divide by thickness. This gives the force increase per meter of further motion. The values below are scaled estimates. A small pad bonded between rigid layers can behave differently from the test specimens.

| Material | Compression files | Range of estimated stiffness, N/m | Loss from 2 to 3 s | Loss from 2 s to 3 h |
|---|---:|---:|---:|---:|
| Ecoflex 00-20 | 3 | 6,815–7,037 | 1.72% | 6.66% |
| Ecoflex 00-30 | 5 | 8,667–9,333 | 0.50% | 2.56% |
| Ecoflex 00-50 | 3 | 11,222–11,741 | 1.27% | 6.78% |
| Dragon Skin 20 | 6 | 30,778–38,889 | 0.74% | 5.67% |
| Dragon Skin 30 | 5 | 46,111–47,963 | 0.33% | 3.19% |

Each loss calculation uses a separate relaxation record, **one per material**, at 25% fixed compression. The measured strain first overshoots to 27–31%. Even after the strain has nearly settled the force can still increase. We therefore begin at 2 seconds and compare with the recorded forces at 3 and 10,800 seconds. These records cannot establish the loss in the first 100 ms. Do not assume all variation comes from manufacturing or that the five tests used identical conditioning.

At a 4 N preload, the same fractional relaxation would cost roughly 10–28 gf under fixed displacement. Real contact has multiple compliant elements in series. The observed decrease can be smaller there. Correcting it requires additional travel, an accurate measurement after the transmission and a thermal budget over the hold. An actuator can track a drifting instrument perfectly while the object sees the wrong force. The [slip comparison](RECOVERY.md) treats rapid **sideways** motion separately.
