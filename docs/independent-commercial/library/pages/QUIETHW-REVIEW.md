# Review of the QUIETHW page corrections

**Use the draft, but not as written. Counting each changed line, it has 30 texts: 9 can go in as they are, 20 need the exact words below, and one is dropped because its reason is wrong. None is left to an edit card: no card in [guide/apply](../guide/apply/README.md) touches these five pages.**

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates. Reviewed: [QUIETHW.md](QUIETHW.md).*

**The four mistakes that matter**

1. **RIPPLE best rate: the shift is about twice what the draft says.** It is near 15 kHz instead of 14 for the M8325s, not 14.6 (sum 1).
2. **RIPPLE cooling note: it does not apply.** The torque row comes from the maker's 40 A. Our cooling guess is not used in it (`studies/ripple/ripple.py:237-239`).
3. **DISTURBANCE 109: "whether the limits changed is unknown" was already corrected.** The [standards review](../standards/REVIEW.md), finding 2, says they were kept. I opened [the paper](https://www.arxiv.org/pdf/2602.17822): section 4.7, Table 12 says the values were retained. It is second hand.
4. **QUIETHW 65: the noise range is not the newest one.** The [comparison](../blind/c1-noise-COMPARE.md) settled on 3 to 10 mA, full range 1 to 13. The drafts for SHOWDOWN and BENCHDAY already use it.

**Old text.** All quoted old sentences still stand, at the lines given. Three quotes are shortened and would damage the page if pasted over the whole sentence: DISTURBANCE 137, DISTURBANCE 102 and FASTLOOP 128. Full old sentences are given below.

**Terms.** *Torque axis*: the part of the three phase currents that turns the motor. *Flicker*: noise that grows as frequency falls. *Dead time*: the short pause when both switches of a pair are off.

## Buying order: one decision, four pages

The vote is 3 of 3 for a button test and 2 of 3 for doing it before the c1 ([sensing count](../sensing/SECOND.md), change 1). It is advice, so **the owner decides**. Apply QUIETHW 254, 256, 257 and DISTURBANCE 139 together with the matching rows for RECOMMENDATION 41, SHOWDOWN 142 and BENCHDAY's STARTER row, or not at all.

The draft also sends the reader to a test whose [procedure](../procedures/fingertip.md) says "not yet approved for use". The words below repair that.

| Line | Verdict | Exact words |
|---|---|---|
| QUIETHW 254 | Keep | As drafted. Replace only the last sentence |
| QUIETHW 256 | Reword | `1. Bench-test one padded FSS005 button first, still and moving, with no motor ($111–130 in parts). Wait until its procedure is approved and its supply voltage is settled. If gentle fingers still look worthwhile, buy one c1 and the noise-test kit ($298 in all), nothing else.` |
| QUIETHW 257 | Keep | Replace only the last sentence: `Buy the finger motor after that.` |
| DISTURBANCE 139 | Reword | `7. First bench jobs, if gentle fingers matter: test one padded force button, once its procedure is approved. Then record the c1's current noise at rest, with no motor connected.` |

## QUIETHW

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 19 | Reword: the hands used joint position too | `With friction in the joint and no force sensor, even perfect current passed 0 of 24 at our limits of 5 to 20 mN. No drive can fix that. The best published hands we found without such a sensor judge force to about 0.1 to 0.2 N, from motor current and joint position.` |
| 51 | Reword, and mind the place | Put it **after** the line `<!-- end -->`, with an empty line before it: `The gearless row is a best case. It assumes the least leftover magnet ripple of four motors in one published study.` |
| 63 | Keep | Replace only the last sentence. Sum checked: 2/3 of a code is 13.4 mA at setting 20 and 6.7 mA at setting 40 |
| 65 | Reword (sum 2) | Replace the second and third sentences: `We found no published figure for the c1. Our paper estimate at setting 40 is 3 to 10 mA per phase below 300 Hz, with a full range of 1 to 13. On the torque axis, which this table uses, that is about 2.5 to 8 mA if the phases are independent. Most limits here are 1.25 to 5 mA, so it could go either way. It must be measured.` |
| 214 | Reword: the draft loses the link | Replace the second sentence: `The sensor that fits is the FSS005 button with a helper, about $111 to $130 per fingertip for one button, which senses pressing only ([FORCESENSOR](FORCESENSOR.md)). A two-button tip is $193 to $230, and its sideways sensing is unproven.` |
| 250 | Keep | Add it after "under another name." It matches [open/SECOND](../open/SECOND.md), change 6 |

**Why the place matters at line 51.** `test_quiethw.py:71` rebuilds everything between the table marks and compares. A sentence inside the marks makes that test fail, and the next `report write` deletes it.

## QUIETFW

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 35 | Keep | Change only the end of the source cell |
| 36 | Reword: 0.5 to 9 mA is flicker alone, not all slow noise. As drafted it clashes with line 65 of QUIETHW | Two rows: `\| Pickup from switching \| Not predictable from paper \| \|` and `\| Amplifier flicker, 0.1 to 300 Hz, and drift \| About 0.5 to 9 mA of flicker, judged from other parts. Drift 5 mA per °C and phase, typical \| [noise page](../library/sensing/noise.md); DRV8323 p. 17 \|` |
| 138 | Reword: "The first measurement to make" contradicts the button-first advice | `## The noise measurement to make on a c1` |
| 140 | Keep, in bold | Agrees with FIRSTJOINT 40. Its class should be WEAKER: an older plan, not a false fact |

No page or program links to the heading at 138. The row at 36 lies outside the marked tables, so no test rebuilds it. If the library is not published beside the pages, drop its link.

## RIPPLE

No test reads this page.

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 25–27 | Keep | All nine figures repeated by hand. The formula's factor of 12 matches `ripple.py:156-165` |
| 33–36 | Reword (sum 1) | `On an x1, the maker's fitted dead-time figure would move the best rate up. By hand it is about 15 kHz, not 14, for the M8325s at rated current. The minimum is shallow, so this matters little.` |
| 42–49, drag | Reword: the draft leaves out the be8108 | `"Drag included" counts drag as heat only. The shaft gets less by the drag torque itself: about 0.17 N·m on the MAD 8318, 0.05 on the be8108 and 0.02 on the mj5208.` By hand, be8108 at 25 turns a second: 0.0300 + 0.000691 × 25 = 0.047 N·m |
| 51 | Keep | (0.68 − 0.17) ÷ (0.43 − 0.17) = 2.0 |
| 46, "no drag data" | Reword: say whose reading it is | `no drag data at this speed; one unit in a student thesis showed about 0.10 N·m below 10 rad/s, worked out from current` |
| 46, cooling | **Drop, replace** | `The M8325s row rests on the maker's 40 A in still air. He gives no temperatures with it.` The [comparison](../blind/m8325s-COMPARE.md), edit 3, asks for this. Its 34% miss belongs on PACKAGE and LEGRATIO, and the same table also has a miss of 183% |
| 82 | Reword, grammar only | `Even at gain 5 and 54 V, the absolute maximum of the n1 and x1 (the c1 stops at 51 V), ripple heat is 20 W against 5 W.` |
| 141 | Reword the whole sentence | `"Noisy sensor" is 4.5 converter steps. That is close to a per-phase figure for the x1, which the maker worked out from the sum of three phases.` |

## DISTURBANCE

`test_documents.py` checks this page's links. It also needs "4.7" and "figure for the c1" to stay. All texts below keep both.

| Line | Verdict | Exact words |
|---|---|---|
| 63 | Reword: keep the link | Replace the last sentence: `For the x1 the maker works out 0.36 A per phase, about 4.5 steps, from the sum of three phases, with no raw data ([drive evidence](../EVIDENCE-DRIVES.md)). Any part that the phases share makes no torque.` |
| 102 | Reword: keep the link | Replace the second sentence: `A raised arm or leg would fall until a brake grips. We estimate 24 to 32 ms for that, with the brakes and clamp we chose ([stop board](STOPBOARD.md)). Nobody has measured it, and it could take longer.` The last sentence, about reach, must stay |
| 109 | Reword; class WEAKER | Replace the first two sentences: `ISO/TS 15066 is a guide for industrial robots working near people. Its content is now in ISO 10218-2:2025, and one review paper says the limits were kept. We read neither standard. We used reprints of the older table [3][4]; a free German insurers' sheet gives the same two forces.` |
| 129 | Keep | [The paper](https://arxiv.org/html/2506.18960v3), Table II: recall 0.84. It calls the delay "typical" |
| 137 | Reword: the draft drops the link and "We did not price a skin" | `5. Where gentle touch matters, put a force sensor in the pad. Our [force sensor study](FORCESENSOR.md) puts one button at $111–130 per small fingertip, or about $45 on a joint with more room. One button feels pressing only. Slip needs a sideways channel: our simulated two-button tip costs $193–230, and its sideways sensing is unproven. We did not price a skin.` |

The prices add up: 82.07 + 29.16 = $111, 100.50 + 29.16 = $130, and with two buttons $193 and $230 (`studies/forcesensor/prices.csv`).

## FASTLOOP

| Line | Verdict | Exact words |
|---|---|---|
| 6 | Reword: the draft puts the limits before the case is described | Leave line 6 alone. After "a rotor 1.5 times heavier removes it." in line 9 add: `So does a rotor a third lighter. We changed the rotor at one shake level only, 3.4 N·m. Our newer estimate of this rotor is 1.7 times the placeholder used here, and the case has not been rerun with it.` |
| 141 | Reword: one digit | `- Results at the true rotor inertia. Our present mass rule gives 1.7 times our M83 value (1.4 to 2.4). We tried 1.5 times, at 3.4 N·m only, and the failure went away. Other shake levels are untested.` The program holds 3.125e-4, so the top is 7.64 ÷ 3.125 = 2.4 |
| 128 | Reword: a paste over the quote leaves ", not 0.6." behind | Replace the first sentence: `n1 now carries 2.06 converter codes, from the maker's plot. x1 carries 4.5, which the maker worked out from the sum of three phases. Both had 0.6 before.` |

`test_documents.py` also needs "4.7" and a sentence on the c1's missing figure here. Lines 129 and 143 keep them. `test_fastloop.py` reads result files, not this page. It confirms that the 20 kHz loop fails only "as is" and with the 1,000 kN/m wall.

## The sums

**1. Best rate for the M8325s on an x1.** At the best rate, motor heat falls as fast as drive heat rises. The slopes come from `studies/ripple/grid.csv` at 10, 15 and 20 kHz.

- The fitted dead-time figure takes 12 × 0.37e-6 × 12.73 A = 0.0565 W per kHz off the drive's slope.
- At 14 kHz the drive rises 0.468 W per kHz and the motor falls 0.461. That matches the page's 14.
- At 15.2 kHz the corrected drive rises 0.414 and the motor falls about 0.415. So the new best is about 15.2 kHz, 9% higher.
- The draft's 4 to 5% fits only if motor heat fell with the square of the rate. Most of it is iron heat, which falls far more slowly: 12.5, 10.7 and 9.3 W.
- *Type:* hand sum on our simulation. *Confidence:* medium. Other motors were not worked out.

**2. Slow noise on one scale.** 3 to 10 mA × 0.82 = 2.5 to 8.2 mA on the torque axis. The full range gives 0.8 to 10.7. The page's wobble is filtered at 100 Hz (`quiethw/sim.cpp:12`), so 0.89 of its size lies below 300 Hz. Its limits of 1.25 to 5 mA are then 1.1 to 4.5 mA in the same band. "Either way" still holds.

## The rest of the draft

- **Headline: reword.** The counts change: DISTURBANCE 109 and QUIETFW 140 are WEAKER. That leaves two rows WRONG NOW: DISTURBANCE 137 and FASTLOOP 128.
- **Experiment A: remove the 1.0e-4 rotor.** The [guesses review](../guesses/REVIEW.md), on rank 10, found that it is one default for all motors in that sheet. It is not a value for this motor. Before a run, answer the three questions of [win 9](../guide/apply/win-09.md), if the owner adopts them.
- **Experiment B: expect about 15 kHz,** not 14.6. The program steps in whole kHz.

## Missed by the draft

- **QUIETHW 212: "Real small drone motors make about 4 times more heat for the same torque".** A later, reviewed page works out about 20% more for one such motor, the MN2806 KV650 against the GL30 ([quiet drive option](../followup/quiet-drive-option.md), sum 4). It has no vote count. Suggested addition: `One we worked out later by hand makes about 20% more.`
- **The same line, "Four times the current … gave 24 passes of 36".** That was with the slow sensor. With the fast sensor it gained nothing: 16 of 24 against 17 (this page's own table). Suggested addition: `With the fast fingertip sensor it gained nothing.`

## Not checked

- The thesis on the M8325s was not reopened. The [heat review](../heat/REVIEW.md) upheld its 0.102 N·m.
- The INA240 sheet, the German insurers' sheet and shop prices were not reopened.
- The draft's list "Checked claims that still stand" was not repeated.
- Tests were read, not run.
