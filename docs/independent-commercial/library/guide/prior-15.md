# Prior art 15: are gentle fingers worth pursuing?

**Partly known. Shrink the test, and pick one of three force levels first.** Others already handle delicate things at 0.5 N and up. A raspberry robot was set to hold fruit at 0.2 N, using ordinary load cells. Holding a force to 5–10 mN, which our simulated tasks ask for, is different: we found nobody who has shown it in a finger with our button.

*2026-12-23, corrected after a challenge the same day. Desk research. We measured nothing. Project numbers are simulation or estimates.*

## The question, copied

From the [queue](../QUEUE.md), number 15: "Are gentle fingers worth pursuing?"

- **Method:** "One padded force button: weights of 1 to 100 g, tilt, 10-minute hold. Only then a c1's current noise."
- **By hand:** repeats within 10 mN. c1 about 3 mA, range 1 to 13.
- **Changes our mind:** about 50 mN of wander ends the plan. c1 noise over 8 mA: a faster motor winding, then a quieter board.

**Words.** *mN:* a thousandth of a newton; one gram weighs 9.8 mN. *Button:* the Honeywell FSS005, a 5 N force sensor pressed through a steel ball. *Span:* its full output, here 5 N. *Repeatability:* how far two readings of the same force differ, approached from the same side. *Hysteresis:* the difference between loading and unloading. *Creep:* slow change of a reading under a steady load. *c1:* the smallest moteus drive.

## The answer by force level

| Level | Shown by others? | Sensor error we could accept (our choice: 25% of the grip) | Does c1 noise matter? |
|---|---|---:|---|
| **Delicate:** 0.5 N and up | Yes | 125 mN | Not at our estimate of 3 mA |
| **Very delicate:** about 0.2 to 0.5 N | Yes, one fruit robot | 50 mN at 0.2 N | Only if it is near 8 mA or more |
| **Gram-level:** our "Touch" and "Fragile" tasks | Not found with this button | 5 to 10 mN, from the task limits | Yes |

**A quick rule for any object.** Two fingers must each squeeze with at least mass × 9.81 ÷ (2 × friction coefficient). Example, with assumed values: 10 g and 0.5 gives 98 mN. Real grips need a margin on top.

## The evidence

### 1. Delicate objects need tenths of a newton

**Chips, tofu and tomatoes.**

- **Value:** working ranges were 0.9–1.8 N for a chip, 0.5–7 N for picking a cherry tomato, 2–5 N for tofu and 1–3 N for a milk bag.
- **How:** the motor effort was set without measuring force, from an earlier calibration. The fingertips did carry touch pads, so "no sensor" would be wrong.
- **Its accuracy:** asked for 1 N, it gave 0.95 ± 0.06 N while closing. While opening, the simple calibration gave 0.81 ± 0.19 N. Friction set a floor near 0.45 N.
- **Source:** [arXiv 2602.10013](https://arxiv.org/html/2602.10013), Tables II and IV. Read as extracts.
- **Type:** measured accuracy; authors' working ranges, with no word on how they were found. **Confidence:** medium.

**Raspberries, below 0.5 N.**

- **Value:** after picking, the gripper's holding force was set to 0.196 N (20 gram-force). It was tuned by hand on a silicone copy as the lowest force that did not drop it.
- **Result:** 80% of 25 field raspberries came off with little or no damage.
- **How:** two 500 g load cells, one in each finger, about 4.9 N full range, with silicone fingertips. One read the squeeze, the other the pull. That is nearly our button's range.
- **Source:** Junge and others, 2023, [PMC10955996](https://pmc.ncbi.nlm.nih.gov/articles/PMC10955996/), Methods, "Automatic controller tuning implementation" and "Harvesting robot". Read as extracts.
- **Type:** a setpoint, not a measured force. The field runs used the same controller, but the text does not restate this value for them. **Confidence:** medium.

**Blackberries.** A gripper with force feedback reached 0.5 N with a mean error of 0.046 N ([arXiv 2103.04270](https://arxiv.org/abs/2103.04270), abstract only). **Confidence:** medium.

**So 50 mN of error does not end gentle fingers.** It is 10% of a 0.5 N grip and 26% of the raspberry grip. It does end the gram-level tasks.

**Affects:** `topics/FINGERS.md`, `RECOMMENDATION.md` step 2.

### 2. Our gram-level target is about as fine as a human grip

- **Value:** people holding a 6 g object gripped with 0.18 N on rayon and 0.13 N on sandpaper. Scatter within a trial was 0.013 N and 0.011 N (standard deviation, over 4 s, 17 people).
- **Margin:** they gripped 0.15 N and 0.11 N harder than the slip point. So people use a wide margin instead of a precise force.
- **Source:** Hiramatsu and others, 2015, [PLoS One 10(9): e0138506](https://pmc.ncbi.nlm.nih.gov/articles/PMC4574045), Results. Read as extracts.
- **Type:** measured. **Confidence:** high for the value, medium for the comparison.
- **Beside ours:** "Touch" needs every moment of a 45 ms window within ±4.9 mN of 9.8 mN. "Fragile" needs ±10 mN around 100 mN over 45 ms (`independent/commercial/studies/fingers/model.py`, `score`).
- **Caution:** a 4 s scatter and a 45 ms limit are different measures. This shows only the size of the ambition.

### 3. The maker's own sheets disagree about repeatability

| Sheet | Repeatability, typical | Share of its span | Share of the test force |
|---|---|---:|---:|
| [FSS Series](https://automation.honeywell.com/us/en/products/sensing-solutions/sensors/force-sensors/fss-series), 2013, Table 1 (our FSS005) | ±0.2% of span | 0.2% (10 mN) | not given |
| FSS surface-mount, 2003, page 2 | ±10 g at 300 g | 0.67% | 3.3% |
| FSS surface-mount, later issue, Table 2 | ±1.5 mV at 2.9 N | 0.83% | 4.2% |
| [Older FSG15N1A](https://led.det.polito.it/datasheet/Sensori/ForceSensors.pdf), printed page 62 | 30 g at 1,500 g; 120 g maximum | 2% | 2% |

- **Hysteresis:** the later surface-mount sheet gives ±0.5% of span. The older FSG15N1A gives 45 g typical, 180 g maximum, or 3% and 12% of span. The FSS005 sheet gives no number.
- **Limits of our sheet:** it gives a typical value and no maximum. Note 9 covers only the same force, applied in a row, from the same direction. A finger that squeezes and then relaxes is outside that promise.
- **Local copies:** `docs/datasheets/library/`: `honeywell_fss_current_2025.pdf`, `honeywell_fss_smt_farnell.pdf`, `honeywell_fss_smt_rgb.pdf`, `honeywell_force_polito.pdf`.
- **Type:** maker's specification. **Confidence:** high that they differ. We do not know why.

**Hand sum for a 5 N part:**

- If the error follows the span, sister parts give 0.67% × 5 N = 33 mN and 0.83% × 5 N = 42 mN. The older design gives 2% × 5 N = 100 mN.
- If it follows the force, 2 to 4.2% of 0.1 N is only 2 to 4 mN.
- Hysteresis after a full 5 N press: 0.5% gives 25 mN. The older 3% gives 150 mN.

**So the honest range at light touch is about 2 to 42 mN, or 100 mN if the button behaves like the older design.** This is worth measuring.

### 4. Tilt is arithmetic, but movement is not

- Weight along the button = pad mass × 9.81 × cosine of the tilt.
- For an assumed 2 g pad: 20 mN lost on its side, 39 mN when turned over.
- To stay under 4.9 mN when turned over, the pad must weigh under 0.25 g. Up to on-its-side only, 0.5 g.
- A finger cannot zero itself while holding something. It can subtract the pad's weight, using the joint angles.
- Speeding up adds mass × acceleration: 2 g at 5 m/s² is another 10 mN.

**Moving parts did worse than the sheet.** Two 15 N buttons of this family in a surgical gripper scattered by 50 and 53 mN while moving in free air. Peaks passed 0.5 N ([DOI 10.1109/icra.2016.7487605](https://doi.org/10.1109/icra.2016.7487605), Table I). This comes from [our earlier review](../sensing/REVIEW.md); we did not reopen it. That review adds that the authors call the spikes easy to filter.

### 5. Ten minutes: temperature is known, creep is not

**Temperature**, from the FSS sheet, Table 1, typical values over 25 °C, assuming an even change:

- Zero: 0.5 mV ÷ 360 mV × 5 N = 6.9 mN per 25 °C, or 2.8 mN per 10 °C. The direction differs from unit to unit.
- Sensitivity: 5% per 25 °C, or 2% per 10 °C. That is 2 mN at 0.1 N and 20 mN at 1 N.

**Creep has two parts, and each needs its own test:**

- **Sensor creep shows under a steady weight.** That is the standard test: apply a load, keep it there for 30 or 60 minutes, and watch the reading ([load cell paper, PMC4894594](https://pmc.ncbi.nlm.nih.gov/articles/PMC4894594/), sections 2 and 3). Good metal load cells creep by a few hundredths of a percent. Our button is silicon with rubber parts, so that figure does not carry over.
- **Grip loss shows under a fixed squeeze.** For the older FS family the maker warns of "output drift (decrease) as elastomeric seals relax" when the push is rigid (same PDF as in section 3, printed page 61, "Applying force"). No size is given. A soft pad relaxes too.
- For scale, a robot skin with a fabric layer relaxed with a time constant of 1 h 18 min ([arXiv 1411.6837](https://arxiv.org/pdf/1411.6837), section IV-C; not reopened in the challenge). By hand, 1 − e^(−10/78) = 12% in 10 minutes. It is a different material.

**So the planned dead-weight hold is useful but incomplete.** It finds sensor creep. It misses grip loss, which hurts a finger that holds its *position*. A finger that controls *force* follows the yielding pad, but it still believes its sensor. For that finger, sensor creep is the one that matters.

### 6. Converter noise is negligible, but the supply is out of range

- Signal at 2.8 V: 7.2 mV/V/N × 2.8 V = 20.2 mV/N. So 10 mN is 0.20 mV.
- Converter noise at 4,000 readings a second and gain 32 to 128: 1.20 µV ([TI ADS131M02](https://www.ti.com/lit/ds/symlink/ads131m02.pdf), Table 7-1, inputs shorted). That is 0.06 mN.
- This leaves out slow noise from the button itself, for which we found no figure.
- The FSS005 sheet starts at 3.3 V. Its surface-mount sister starts at 3.0 V. Neither covers 2.8 V.
- The converter compares against its own 1.2 V reference, so a supply change looks like a force change. The second channel can measure the supply (`topics/FORCESENSOR.md`).
- **Confidence:** high for the converter noise, medium for behaviour at 2.8 V.

### 7. The c1's slow noise is still unmeasured in public

- The maker's post on low-torque current sensing shows plots, but its text gives no noise figure, and it concerns another board ([mjbots blog, August 2020](https://blog.mjbots.com/2020/08/24/stm32g4-adc-and-low-torque-operation/); not reopened in the challenge).
- Our estimate stays at 3 mA per phase, range 1 to 13 ([comparison](../blind/c1-noise-COMPARE.md)).

**At the fingertip.** The simulated GL30 finger gives 0.0329 N·m/A × 8 ÷ 0.035 m = 7.5 N/A. Two factors come from [earlier work](../sensing/SECOND-2.md): 0.82 from phase to torque axis, and 0.39 left after a 50 Hz force loop. Noise figures are averages (RMS). Swings reach about three times as far.

| c1 noise | Before the loop, RMS | After the loop, RMS | After the loop, swings (3×) | Swings, share of 0.5 N | Share of 0.2 N |
|---:|---:|---:|---:|---:|---:|
| 1 mA | 6 mN | 2 mN | 7 mN | 1% | 4% |
| 3 mA | 18 mN | 7 mN | 22 mN | 4% | 11% |
| 8 mA | 49 mN | 19 mN | 58 mN | 12% | 29% |
| 13 mA | 80 mN | 31 mN | 94 mN | 19% | 47% |

- By this sum even 3 mA breaks the gram-level limits, yet our simulation passes most such trials below 6 to 8 mA. The likely reason is friction: it hides about ±80 mN in that finger (`topics/FINGERS.md`).
- **So this sum cannot settle gram-level work.** It can say that 3 mA is harmless at 0.2 N and up.
- **Confidence:** low. The 0.39 is a rough cut.

## Recommendation: shrink, and choose the level first

1. **On paper, free:** list the lightest and softest things the hand must hold. Use the quick rule above to find each grip.
2. **0.5 N and up:** skip the c1 noise test. Do the short button check before building a finger.
3. **0.2 to 0.5 N:** do the button check. Measure the c1 only if the button passes and a finger is really planned.
4. **Gram-level:** do both, button first.

**Experiment card**

- **Question:** does one FSS005 return to the same reading at light load, and stay there?
- **Why it matters:** the force loop cannot correct an error in its own sensor.
- **Method:** no motor. Fix a small light platform on the ball and zero it.
  1. Place 1, 10 and 100 g ten times each, from above. Then go up and down through the weights once.
  2. Press with about 400 g, remove it, and read the zero again.
  3. Leave 100 g on for 10 minutes, remove it, and read the zero.
  4. Repeat with the pad glued on. Then squeeze the pad to a fixed gap for 10 minutes.
  5. Record room temperature and supply voltage. Use 3.3 V or more, then the planned 2.8 V.
- **Expected by hand:** 2 to 10 mN of scatter at 10 g. Zero back within 20 mN after 400 g (0.5% of 3.9 N). No basis for a creep forecast.
- **How sure ten repeats are:** the scatter itself is known to about ±24% (1 ÷ √18). A result between 8 and 13 mN does not settle a 10 mN limit.
- **Changes our mind:** see the table.
- **Load:** hardware, about $111–130 of parts (our earlier price list). About two hours, including the holds. **Priority:** low until a level is chosen.

| Worst of scatter, zero shift and 10-minute drift | Decision |
|---|---|
| Under 10 mN | Gram-level work stays open. Then measure the c1 |
| 10 to 50 mN | Drop gram-level touch. Keep 0.2 N and up |
| 50 to 125 mN | Suspect the mounting first. Keep only 0.5 N and up |
| Over 125 mN | Do not use this button at 0.5 N. Try another sensor |

**Drop from the original:** the tilt runs (weigh the pad instead) and any test of converter noise. **Keep:** the dead-weight hold.

## The decision it can change

- **`RECOMMENDATION.md` step 2,** the $298 c1 noise test. It should depend on the force level, not only on "gentle fingers".
- **The queue's stop rule.** "About 50 mN of wander ends the plan" should read "ends gram-level touch, and is the limit at 0.2 N".
- **The case for a quieter finger board.** It rests on gram-level touch, or on a c1 that measures near 8 mA or worse.

## What this page does not show

- We found no published repeatability, creep or hysteresis figure measured on an FSS005. We ran about four web searches first and three more in the challenge.
- A 2014 fingertip paper with three Honeywell buttons did study hysteresis (Xu, Kolev and Todorov, ICRA 2014). Its file no longer opens, so its numbers are missing here.
- Only one source goes below 0.5 N, and its 0.2 N is a setpoint. We found no crush force for a raspberry or an egg yolk.
- The 25% allowance is our choice, not a published rule.
- Slip detection was not studied. It may need finer sensing than holding does.

## Changed after challenge

1. **"Delicate means 0.5 N and up" was too narrow.** A raspberry robot was set to hold at 0.196 N. The page now has three force levels instead of two. The old line "no raspberry figure was found" is gone.
2. **The dead-weight hold is back.** The page said a steady weight hides creep. It hides grip loss, but it is the standard way to find sensor creep.
3. **The button's possible error is wider.** The older FSG15N1A figures sit in a PDF the page already cited: 2% repeatability and 3% hysteresis, typical. "3 to 42 mN" became 2 to 42 mN, with 100 mN as a warning.
4. **Our sheet's 10 mN promises less than it seemed.** It is typical only, and covers one direction only.
5. **"Even 13 mA is 6% of a 0.5 N grip" used average noise.** Swings are about three times larger: 19% at 0.5 N and 47% at 0.2 N.
6. **The first gripper was not sensorless.** It had touch pads; only its force was unmeasured.
7. **Checked and kept:** the unit sums for tilt, temperature, converter noise and newtons per ampere. The converter noise now cites the sheet for our actual part.
8. **Not reopened:** the surgical gripper paper, the fabric-skin paper and the mjbots post.

*Hardware cards on this page are proposals. No hardware step here is approved; each needs the owner's decision first.*
