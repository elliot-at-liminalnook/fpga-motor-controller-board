# Review: does a faster motor winding cure 8 to 13 mA of slow noise on a c1?

*2026-12-23. Review of [quiet-drive-option.md](quiet-drive-option.md). Reading and hand sums only. Nothing was run or measured. Project numbers are simulation or estimates.*

## Verdict

**"Consider a faster winding before you buy the motor" survives. "It cures up to about 10 mA" does not: it is an untested guess, and the page left out our closest run.**

1. **With the fast sensor and helper loop, which the page assumes, a 4-times winding gained no passes.** It passed 16 of 24, against 17 without it. The page quotes only the runs without the helper.
2. **The 10 mA limit ignores fast noise.** Our own rule adds fast noise to slow noise. By the page's own numbers, 10 mA then lands in "unclear", not "fine".
3. **Torque per ampere was worked out two different ways** for the motors being compared. Corrected, the faster motor is quieter than the page says. But it needs 15% more current than the page says, and makes about 20% more heat than the GL30.
4. **The "130 times" cogging conflict is not a conflict.** We had already explained both numbers.

**Suggested wording:** "If the finger motor is not bought, simulate a 2 to 2.5 times faster winding under slow and fast noise before choosing. Do not order one for this reason yet."

*Slow noise*: current error below 300 Hz. *Fast noise*: above it. *Winding "4 times"*: four times the current for the same torque. *Cogging*: the motor's own magnetic lumpiness. *KV*: speed per volt. *Kt*: torque per ampere.

## The four main objections

### A. Our closest run shows no gain in passes

| Force job, fast noise at 2.1 codes, gain 20 | Cable passes | Cable wobble | Tendon passes | Tendon wobble |
|---|---:|---:|---:|---:|
| Fast sensor and helper | 11 of 12 | 3.45 mN | 6 of 12 | 6.21 mN |
| The same, 4-times winding | **9 of 12** | 2.52 mN | **7 of 12** | 2.12 mN |

- **Source:** `independent/commercial/studies/quiethw/options.json`, options `button` and `button wind4`. The passes are also in `topics/QUIETHW.md`, "Every option" table.
- **Reading it:** wobble fell 1.4 times on the cable and 2.9 times on the tendon, not 4. Passes did not rise. Two passes of 12 can be luck.
- **What it does not show:** this was fast noise, with one object. It does not refute a cure for slow noise. It means we have **no** run that supports one.
- **A second weak sign:** in the ripple test, the 4-times winding at gain 20 gave 0.64 / 0.98 / 1.56 gf. Gain 40 on the normal winding gave 0.77 / 1.24 / 1.57 (`topics/SMOOTHFINGER.md`, drive table). At the highest noise, a 4-times winding was worth no more than a free setting.
- **Type:** our simulation. **Confidence:** high that the rows exist, low for what they predict under slow noise.

### B. Fast noise was left out of the limit

`topics/FIRSTJOINT.md` step 4 combines them as √(slow² + (fast ÷ 5)²). The 5.4 mA limit applies to that total. The page compares slow noise alone.

The faster motor raises the limit to 5.4 × 6.31 ÷ 3.36 = 10.1 mA with the page's Kt, or 5.4 × 6.31 ÷ 2.91 = 11.7 mA with the corrected one (objection C). I take our whole per-reading estimate at gain 40 as fast noise.

| Slow noise | Total with 14 mA fast | with 26 mA | with 48 mA |
|---:|---:|---:|---:|
| 8 mA | 8.5 | 9.5 | 12.5 |
| 10 mA | 10.4 | 11.3 | 13.9 |
| 13 mA | 13.3 | 14.0 | 16.2 |

- **With the page's Kt, 10 mA is never "fine".** Even our lowest fast noise gives 10.4 against 10.1.
- **With the corrected Kt, 10 mA is "fine" at low and middle fast noise**, and unclear at high.
- **13 mA is unclear in every column.** None reaches "bad", which starts at 8.0 × 6.31 ÷ 2.91 = 17.4 mA.
- **Gain 40 alone may not be enough either.** If 8 to 13 mA is even noise at gain 20, it means 57 to 92 mA per reading. Halved by gain 40, the total is √(4² + 5.7²) = 7.0 to √(6.5² + 9.2²) = 11.3 mA. On a GL30 that is unclear to bad.
- **Type:** estimate from our simulated limits. **Confidence:** medium. The factor of 5 is the stricter of our two; the other is 9.7.

### C. Kt was mixed between two conventions

- **GL30's 0.0329 N·m/A is per peak ampere of a sine wave.** `docs/rev-c/force/SPIN.md` derives it from the maker's motor constant. The page's 0.0147 for KV650 is 9.55 ÷ KV, which is a different convention.
- **moteus uses 8.27 ÷ KV** for the sine peak: 1.5 ÷ √3 × 60 ÷ 2π (`vendor/moteus/fw/bldc_servo.cc:317-324`). Check: GL30 at its listed 255 rpm/V gives 8.27 ÷ 255 = 0.0324, close to 0.0329.

| | Page | Corrected |
|---|---:|---:|
| KV650, Kt | 0.0147 | **0.0127 N·m/A** |
| Fingertip force per mA | 3.36 | **2.91 mN** |
| Gain over GL30 | 2.2 times | **2.6 times** |
| Error at 10 / 13 mA slow | 27 / 36 | **24 / 31 mN** |
| Peak current for 0.70 N·m at 8:1 | 6.0 | **6.9 A** |
| Fingertip force at the c1's uncooled 5 A | 17 | **14.5 N** |
| Heat measure R ÷ Kt² (GL30: 1,410) | 1,270 | **1,700**, so 20% more heat than GL30 |
| KV400, same measure | 1,130 | **1,510** |
| Winding needed for 13 mA, slow noise only | 830 | **about 720 rpm/V** |
| Winding for one-gram steps at 10 mA | 1,300 | **about 1,110 rpm/V** |

- **"About equal motor heat" becomes "about 20% more".** That is still far better than the "about 4 times more" that `topics/QUIETHW.md` gives for real small drone motors.
- **On an ODrive Micro, KV650 would need 6.9 A of its 7 A peak.** Treat that pair as not fitting.
- **Type:** code reading and hand sum. **Confidence:** high for the convention, medium for the values, because printed KV is nominal.

### D. The cogging figures were already reconciled

- **8.98 mN·m is close to peak to peak.** Our extraction of the maker's own curve gives a swing of 9.22 mN·m (`docs/rev-c/force/DETENT.md`). So the push is about ±1.0 N at the fingertip, not 2.1 N each way.
- **0.07 mN·m RMS is what is left after a cogging map is learned**, not the raw motor. `docs/rev-c/force/TOUCH.md` calls it "unlearned periodic torque". It is also the best case in a published study, whose range is 0.07 to 0.60.
- **The 0.038 against 0.0329 gap is a convention too.** 0.038 × √3 ÷ 2 = 0.0329. It is not 15% of extra noise.
- **What this does change:** the MN2806 pages publish no cogging curve, so nobody knows what a map would leave. At 0.60 mN·m left, our simulated holds fell from 24 to 19 of 24 (`TOUCH.md`).
- **Confidence:** high.

## Verdict per finding

| Page finding | Verdict | Why |
|---|---|---|
| **1.** Faster winding is the cheapest cure | **Weakened** | The scaling is sound for slow noise, once Kt is corrected. "Cure" is unproven (A, B). It is "about $0" only for parts: `QUIETHW` counts 4 hours |
| **2.** The motor exists in two windings, one price | **Upheld** | Both maker pages reopened: 645 and 275 mΩ, 46 g, 35 × 26 mm, $46.90. Both are 12N14P. The KV650 is recommended for 4 cells, so a 12 V finger supply suits it. Heat and Kt need correcting (C) |
| **3.** GL30's page disagrees with our model | **Refuted as a conflict** | Page values are right, their meaning was already settled (D) |
| **4.** Try gain 40 first | **Upheld, narrowed** | Arithmetic right. It may still not reach "fine" (B) |
| **5.** Averaging and zero tracking are partial | **Upheld** | Sums repeat. The 8 mA case also passes with fast noise added, but barely: √(4.6² + 2.6²) = 5.3 against 5.4 |
| **6.** ODrive Micro is the cheapest drive swap | **Upheld as a vendor claim** | Thread and ratings reopened. No figure is given for the Micro itself. Staff call the noise partly "pink", which means stronger at low frequency. $89 seen again, only in a search extract |
| **7.** Small open board, quiet on paper | **Upheld for INA240, unclear for DRV8316C** | INA240 sum repeats: 6.3, 7.1 and 1.7 mA. It leaves out pickup from switching. The TI reply's 4 to 5 mV is reported for higher currents, above about 4 A, so it says little about a quiet finger. Search extract only; the page refused access |
| **8.** A brushed servo is no cure | **Upheld** | 81% and 96% are in `topics/FINGERS.md`. The page already warns that it mixes two studies |
| **9.** A soft pad helps hard objects only | **Upheld** | 2.2 N/mm repeats. 7 of 16 passes confirmed in `topics/QUIETFW.md` |
| **10.** Nobody published this comparison | **Upheld, still weak** | Two more searches found none. See the design example below |

**Also checked and right:** the 0.816 torque-axis share, the force loop sum (59%, 72%, 88%), and the c1's 5, 14 and 20 A.

**The force loop sum is kind.** It assumes no delay. Real loops with delay can enlarge noise near their bandwidth.

## A design that went the other way

The Direct Drive Hand from Carnegie Mellon chose **gimbal** motors for its fingers. One stated reason is that a high-voltage, low-current winding makes less heat and allows smaller transistors.

- **Source:** [Bhatia and others, 2019](https://publications.ri.cmu.edu/resolve/2019/06/0166_FI.pdf), the section on the finger module's motors.
- **What it means:** less current per newton is a normal reason to choose the slow winding. A faster one trades that away for quieter force.
- **Limit:** we found no force noise figure in the text. It is a design choice, not a test against us.
- **Type:** published design. **Confidence:** high that it says so.

## Corrected order of cures

1. Measure the c1 at gain 40, on the torque axis, and record **both** slow and fast noise.
2. Decide whether one-gram steps are needed. Holding alone is fine below 8.9 mA.
3. If the motor is not bought, run the card below.
4. Then choose between a faster winding, an ODrive Micro and the revised c1 board. Of these three, only the revised board has been run against our harsher noise, and it passed.

## Changes to the page's cards

**Card 1, faster winding: keep, and change four things.**

- **Question:** does a 2.2 or 2.6 times winding keep a tie at 8, 10 and 13 mA of slow noise?
- **Why it matters:** it decides the motor order, and the existing helper runs show no gain in passes.
- **Method:** as the page says, plus fast noise of 14, 26 and 48 mA per reading. Use Kt = 8.27 ÷ KV. Run cogging left over of 0.07 and 0.60 mN·m. Include the tendon finger on its own.
- **Expected by hand:** with 2.6 times and 26 mA fast, 10 mA slow just passes (11.3 against 11.7). 13 mA stays unclear.
- **Would change our minds:** a loss above 5 points at 10 mA slow and 26 mA fast.
- **Load:** heavy. **Priority:** high, but only before a finger motor is ordered.

**Card 3, cogging:** start with the GL30 curve we already extracted. Only the faster motor still needs a measurement.

**Cards 2 and 4:** sound as written. Card 2 should report fast noise as well.

## What I could not check

- The TI forum page and the ODrive shop refused direct reading.
- The web specification pages were read through a page-reading tool, not by eye.
- MN2806 inductance, cogging and rotor inertia: not published on the pages opened.
