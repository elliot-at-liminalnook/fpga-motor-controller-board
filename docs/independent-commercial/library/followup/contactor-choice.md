# Main switch: choose the pack first, keep GV24 for eight strings, and let the fuse break the big shorts

Written 2026-12-23, corrected the same day after a [review](contactor-choice-REVIEW.md). Reading and hand arithmetic only. We built, ran and measured nothing. Project numbers are estimates or simulation.

## The answer

- **The pack decides the contactor.** Eight strings of P42A cells can push about 2,850 A into a dead short. The 7.6 kA case needs a 5 mΩ loop, which would take about 30 such strings. It is an assumption, not our pack.
- **For eight strings, keep Sensata GV24 as the candidate.** It survives 4,000 A closed and breaks 3,000 A once at 400 V, in its good direction. Mount it so that battery current flows from A1 to A2. The margins are thin: 1.40 closed, 1.05 if it opens in the middle of the short.
- **Step up to GXV611 if the backwards surge can pass 4,000 A.** It prints 5,000 A closed and 3,200 A of break. Our rough surge sum gives 4.5 kA, which is over GV24's limit. That sum rests on a guessed resistance, so settle it first.
- **Do not make SGX250 the first choice.** It survives 8,000 A closed. But its sheet prints only 1,200 A of break, and our stop-order duty is 1,230 to 1,420 A. Study it, or GTM500, only for a pack that can exceed 4,000 A.
- **We found no contactor with a printed rating to break 7.6 kA.** The JJN-200 main fuse has to break it.
- **Backwards current matters less than we feared.** Braking gives at most about 139 A, pushed by a few volts. GV24's sheet still gives no backwards figure, so the maker must confirm it.
- **An electronic switch can stop the current before it reaches 1 kA.** We found no finished, buyable 300 A module with a published short-circuit rating. It can also fail closed, so the fuse stays.

**Buy nothing yet.** The questions to the maker come first (see the end of the findings).

## Terms

- **String:** nine cells in series. Strings sit side by side to share current.
- **Withstand:** current that closed contacts can pass for a stated time.
- **Break:** current the contacts can stop while opening.
- **Levitation:** a very large current pushes closed contacts apart. They then arc and may weld.
- **Polarized:** small magnets blow the arc outwards, but only for one direction of current.
- **Bidirectional:** built to break in both directions.
- **Takeover current:** below it the contactor opens first, above it the fuse melts first.
- **I²t:** current squared times time, a measure of melting energy.
- **L/R:** loop inductance divided by loop resistance. It sets how fast current rises.

## What the switch must do

| Duty | Need | From |
|---|---:|---|
| Carry, hard work | 84 A RMS | [battery-current](battery-current.md), sum E |
| Carry, all joints at once | 370 A for 0.2 s | The same, a bound |
| Survive closed, 8 strings of P42A | **2,850 A for about 2 ms** | battery-current, sum H |
| Survive closed, assumed 5 mΩ loop | about 7.0 kA peak, 0.54 ms to melt the fuse | Sum A |
| Break forward, overcurrent trip | about 900 A, up to 1,040 A | Sum B |
| Break forward, stop order in the middle of a slow fault | **1,230 A, up to 1,420 A** | Sum B |
| Break forward, contacts opening just as the short begins | up to 2,850 A with 8 strings | The full short current |
| Break backwards, while braking | 139 A, driven by about 3 to 17 V | Sum C |
| Survive backwards, short on the battery side | up to about 4.5 kA for 0.3 ms | Sum D, rough |

## Hand sums

**A. How high the current gets before JJN-200 melts, 5 mΩ loop.**
- *Where 5 mΩ comes from:* nowhere yet. Our pack formula is 90 mΩ / strings + 2 mΩ. It gives 5 mΩ at 30 strings, or 270 cells.
- Prospective current: 37.8 V / 5 mΩ = 7,560 A. We assume 1 µH, so L/R = 200 µs.
- The fuse needs about 15,100 A²s ([fuses](../battery/fuses.md), finding 6: 1,230 A for 10 ms).
- For a rising current, I²t = 7,560² × (L/R) × [x − 2(1 − e⁻ˣ) + ½(1 − e⁻²ˣ)], with x = time / (L/R).
- 15,100 / (7,560² × 0.0002) = 1.32. At x = 2.69 the bracket is 2.69 − 1.864 + 0.498 = 1.32.
- Time = 2.69 × 200 µs = **0.54 ms**. Current = 7,560 × (1 − e⁻²·⁶⁹) = **7.0 kA**.
- With 3.5 µH the L/R is 700 µs. The fuse melts at 1.0 ms and 5.7 kA.
- With JJN-100 (3,844 A²s) it melts at 0.27 ms and 5.6 kA.
- *Cross-check:* Eaton 1025 p. 4 prints a peak let-through chart. Read by eye, a 200 A fuse passes about 5 kA at 7,560 A RMS. The chart is for alternating current, which rises more slowly than our short. It agrees roughly and does not prove the DC figure.
- *Limits:* after melting, the fuse still arcs for a time that Eaton does not print for DC. Current could reach 7.56 kA at most, so we compare with that too.
- *45 V:* the pack never exceeds 37.8 V. 40 to 45 V is the drive side during braking, so it does not raise the forward short.

**B. Takeover with JJN-200.** Average melting curve, Eaton 1025 p. 3, read by eye. We add 15% for reading error only. Eaton does not print the spread between fuses.

| Contactor lets go after | Fuse melts by then above | With 15% added |
|---|---:|---:|
| 10 ms: a stop order, no waiting | 1,230 A | 1,420 A |
| 30 ms: 20 ms trip delay + 10 ms release | about 900 A | 1,040 A |
| 100 ms | about 780 A | 900 A |

With JJN-100 the first row is 620 A, or 710 A with 15%. GV24 and GTM release in 12 ms at most, not 10 ms. That gives the fuse longer, so it lowers these figures slightly.

The stored inductive energy is small: ½ × 1 µH × 1,420² = 1.0 J.

**C. Breaking while the joints brake.**
- Braking bound: 139 A (battery-current, sum F).
- The battery still pushes back. Only the *difference* drives the arc.
- Full pack, clamp at 41.2 V: 41.2 − 37.8 = 3.4 V. Nearly empty: 41.2 − 24.5 = 16.7 V.
- A measured 48 V plug arc started at 13 V ([fuses](../battery/fuses.md), finding 9). So a full pack should not hold an arc, and an empty one only barely.
- If the clamp fails, the drive side can reach the 54 V board limit: 54 − 24.5 = 29.5 V. An arc is then possible, though the capacitors keep changing its voltage.

**D. Backwards surge.** A short between fuse and contactor lets the drives' capacitors discharge back through the contactor. The fuse does not see that current.
- 24 drives × 1.27 mF = 30 mF. Energy at 45 V: ½ × 0.030 × 45² = 31 J.
- With a guessed 10 mΩ: 45 / 0.010 = 4.5 kA at first, fading in 0.030 × 0.010 = 0.3 ms.
- I²t = 31 J / 0.010 Ω = 3,100 A²s. Small energy, but a high peak.
- **Against the closed limits:** GV24 4,000 / 4,500 = 0.89. GXV611 5,000 / 4,500 = 1.11. SGX250 1.78.
- GV24 passes if that path has more than 45 / 4,000 = 11.3 mΩ.
- *The capacitance is an upper estimate and the resistance a guess.* Inductance is left out and would lower the peak.

**E. Electronic switch.**
- 37.8 V / 1 µH = 37.8 A each µs.
- Trip at 450 A plus an assumed 5 µs of delay: 450 + 189 = **about 640 A**. The switch must absorb ½ × 1 µH × 640² = 0.2 J, plus what the battery adds while the current falls.
- With only 0.1 µH the current climbs ten times faster: 450 + 1,890 = 2,340 A. Then a faster trip is needed.

## Candidates

A margin below 1 is a fail. "8 strings" compares with 2,850 A. "Stop order" compares with 1,420 A.

| Part | Closed limit | 8 strings | 7,560 A | Break, once unless noted | Stop order | Opening into the 8-string short |
|---|---|---:|---:|---|---:|---:|
| **GV24**, A1 to A2 | 4,000 A, 20 ms | **1.40** | 0.53 | 3,000 A at 400 V | **2.1** | **1.05** |
| **GXV611**, A1 to A2 | 5,000 A, 20 ms | **1.75** | 0.66 | 3,200 A at 400 V | **2.3** | **1.12** |
| GVB35 | 4,000 A, 20 ms | 1.40 | 0.53 | ±2,000 A at 400 V | 1.4 | 0.70 |
| SGX250, 2025 sheet | 8,000 A, up to 5 ms | 2.8 | 1.06 | 1,200 A at 1,000 V | **0.85** | 0.42 |
| GTM500 | 8 kA 5 ms, 10 kA 1 ms | 2.8 | 1.06 to 1.3 | 1,200 A at 1,500 V | 0.85 | 0.42 |
| GTM400 | The same | 2.8 | 1.06 to 1.3 | 900 A at 1,000 V, 10 times | 0.63 | 0.32 |
| Schaltbau C310S/300 | 3,000 A for 1 s, no welding; no higher peak given | 1.05 | 0.40 | 800 A at **60 V**, 60 times | 0.56 | 0.28 |
| Albright SW200 | No peak in the text we read | Unknown | Unknown | 1,500 A at **96 V**, L/R 5 ms | 1.06 | 0.53 |
| GXVB611 | None printed | Unknown | Unknown | 600 A at 800 V | 0.42 | 0.21 |
| Sensata MX15 | 3,000 A for 1 s | 1.05 | 0.40 | 3,000 A at **28 V** only | Not valid at 37.8 V | Not valid |

| Part | Both directions? | Hold power | Weight | Price seen |
|---|---|---|---:|---|
| GV24 | Best one way. Ask about the other | 2.3 W | 440 g | 156 EUR |
| GXV611 | Best one way. Ask about the other | Coil needs pulsed hold (PWM), built in or external | 475 g | 229 EUR for GXV611P, external PWM |
| GVB35 | Yes | 2.3 W | 440 g | 219 SGD |
| SGX250, 2025 sheet | Yes, in the title | 3 W | 370 g | 122 USD for SGX251CAB, none in stock |
| GTM400 / GTM500 | Yes | 2.1 W | under 0.91 / 0.98 kg | On request |
| C310S/300 | Yes | 2.6 W | 630 g | Not found |
| SW200 | No, blowouts polarize it | 13 to 21 W | 1.35 kg | 121 to 127 GBP |
| GXVB611 | Yes | 4.1 W | Not printed | Not found |
| MX15 | Unclear. The sheet says "Not direction sensitive" under installation | 2.3 W | 725 g | 303 USD |

**How to read the break column.** Breaking at 400 to 1,500 V is harder than at 37.8 V, so these margins should be cautious. No Sensata sheet we read prints a one-time break limit between 28 V and 400 V. So this is reasoning, not a rating.

**The last column covers forward current only.** It asks whether the contacts could break the full short if they happened to part during it.

## Fuse and contactor together

Order: battery, JJN-200, contactor, branch fuses. Trip: 450 A for 20 ms, then drop the coil. This is a proposal from battery-current, not simulated.

| Fault | Who ends it | When | GV24 | SGX250 |
|---|---|---|---|---|
| 370 A, 0.2 s | Nobody. Normal bound | | Inside its carry curve by eye, 4/0 or 2/0 cable | Rated 500 A for 2 min |
| 450 to about 900 A | Contactor | about 30 ms | Inside 3,000 A | Inside 1,200 A |
| 900 to 1,230 A | Either one | 10 to 30 ms | Inside | At its limit |
| 1,230 to 1,420 A, stop order | Either one, because of curve reading | about 10 ms | Inside | **Over 1,200 A** |
| 2,850 A, 8 strings | Fuse | about 2 ms | Closed: inside 4,000 A | Closed: inside 8,000 A |
| The same, contacts already opening | Fuse, while the contacts arc | A few ms | Inside 3,000 A, thin | **Over** |
| 7,560 A, assumed 5 mΩ | Fuse | 0.54 ms plus arcing | **Over 4,000 A** | Closed: inside 8,000 A, thin |
| The same, contacts already opening | Fuse, while the contacts arc | Under a few ms | **No rating** | **No rating** |

- **Energy check.** GV24: 4,000² × 0.020 s = 320,000 A²s. SGX250: 8,000² × 0.005 s = the same 320,000 A²s. The fuse melts at 15,100 A²s. Three times that for arcing, our guess, still leaves a factor of 7. So the *peak* is the tight limit, not the heat.
- **Do not trip faster than 20 ms on overcurrent.** A quick trip makes the contactor open into currents that the fuse should take.
- **Do not make the stop button wait.** At eight strings GV24 and GXV611 cover the overlap of button and hard short on paper. With other parts it is an accepted gap.
- **After any main-fuse failure, replace the contactor or prove that it opens.** SGX250's test result is "no smoke, no fire". GV24's sheet states no result at all. Neither promises working contacts.
- **Precharge is still needed.** Closing onto empty capacitors is itself a kiloampere pulse.

## Findings

**1. GV24 and GXV611 cover the eight-string pack on paper. Nothing covers 7.6 kA in every moment.**
- *Value, GV24:* 4,000 A for 20 ms closed. Break 3,000 A at 400 V and 900 A at 800 V, one cycle each. Release 12 ms at most.
- *Value, GXV611:* 5,000 A for 20 ms closed. Break 3,200 A at 400 V and 1,500 A at 800 V. Release 10 ms, arc included.
- *Value, GVB35:* 4,000 A for 20 ms. Break ±2,000 A at 400 V and ±500 A at 1,000 V.
- *Limit for GV24:* 37.8 V / 4,000 A = 9.45 mΩ closed, and 37.8 V / 3,000 A = 12.6 mΩ for the overlap. Eight strings have 13.25 mΩ. Ten have 11 mΩ and pass the second limit.
- *What could widen it:* our pulse is far shorter than 20 ms, but the peak is what lifts contacts. The maker must say.
- *Source:* Sensata GV24 sheet pp. 1 and 2 (project copy); [GXV611](https://www.farnell.com/datasheets/4551908.pdf) p. 2; [GVB35](https://www.farnell.com/datasheets/4551904.pdf) p. 1.
- *Type:* maker's specification. *Confidence:* high for the print, medium for our use at 38 V.
- *Affects:* battery-current's contactor table, `topics/SHORT.md`, `topics/STOPBOARD.md`.

**2. SGX250 exists in at least two descriptions, and the 94 EUR part is probably not the bidirectional one.**
- *The sheet we read (2025, "SGX250 Aux series", bidirectional, 1,000 V):* 8,000 A for up to 5 ms at 500 V, one time, "no smoke, no fire". Break 1,200 A at 1,000 V, one time. Carries 250 A with 60 mm² wire, 500 A for 2 min. Release 10 ms or less. Hold 3 W, pick-up 0.88 A at 24 V (21 W) for 75 ms. 370 g.
- *Part numbers:* a [distributor's series page](https://www.digikey.com/en/product-highlight/s/sensata-gigavac/sgx-series-square-ceramic-sealed-contactors) calls SGX251CAB a 1,000 V bidirectional contactor, 122.15 USD, none in stock. It calls SGX251CXX a 750 V, 250 A contactor, 102.33 USD, and does not say bidirectional.
- *But* the 2025 order code allows "X = None" for the auxiliary contact, so SGX251CXX is also a valid code on that sheet. **Unresolved.**
- *A second sheet, dated 2024, exists.* Search excerpts give it 450 and 750 V switching and a 2,000 A break at 450 V, one cycle. We could not open it, so treat this as unverified.
- *A third figure:* the maker's [portfolio brochure](https://www.tti.com/content/dam/tti-commons/supplier/sensata/doc/sensata-contactor-portfolio-brochure-ap.pdf) gives SGX250 2.5 kA at 400 V and 2 kA at 800 V, with "Fully bi-directional versions". That suggests not every version is.
- *Would it change the choice?* 2,000 A would pass the stop order (1.4). Neither figure covers opening into 2,850 A (0.70 and 0.88).
- *Coil conflict:* the [distributor's part page](https://www.digikey.at/en/products/detail/sensata-gigavac-clean-energy/SGX251CXX/25662233) lists SGX251CXX at 6 W and 250 mA. The 2025 sheet says 3 W and 125 mA. This also hints at two versions.
- *Source:* [Sensata SGX250 sheet, 2025](https://docs.rs-online.com/c8b3/A700000016100224.pdf), pp. 1 to 3, and the pages above.
- *Type:* maker's specification and shop listings. *Confidence:* high for the 2025 print, low that the cheap part carries it.
- *Affects:* `library/cost/prices.md`, `topics/STOPBOARD.md`, `topics/SHORT.md`.

**3. GTM400 and GTM500 have the only printed 10 kA result, but both break too little for us.**
- *Value:* 8 kA for 5 ms, and passed 10 kA for 1 ms without smoke or fire. Break: GTM400 675 A at 1,500 V once, 900 A at 1,000 V ten times. GTM500 1,200 A at 1,500 V once. Release 12 ms.
- *Reading:* GTM400 fails even the 1,040 A trip duty. GTM500 passes that one and fails 1,420 A.
- *Conditions:* life is stated for at most 27 µH. The GTM400 sheet says more break tests are still to come.
- *Source:* [GTM400](https://docs.rs-online.com/d64f/A700000016100074.pdf) pp. 2 and 4, [GTM500](https://docs.rs-online.com/2af2/A700000016100098.pdf) p. 2.
- *Type:* maker's specification. *Confidence:* high for the print.
- *Affects:* `topics/SHORT.md`.

**4. Polarity counts only when contacts open.**
- *Claim:* a polarized contactor carries either way when closed. Opened against its direction, the magnets work against it: the arc grows and contacts wear faster.
- *Marking trap:* GV24 and GXV611 break best from A1 to A2. **GX14 is the opposite, A2 to A1.** Read the sheet of the exact part.
- *Backwards rating:* the GV24 and GXV611 sheets give none and refer the reader to the maker.
- *Another maker:* Littelfuse says polarized relays last twice as many cycles as non-polarized ones at high voltage. Bidirectional parts pay for their freedom.
- *Source:* GV24 and GXV611 sheets, application notes; [GX14 sheet](https://www.farnell.com/datasheets/4551906.pdf), application notes; [distributor's engineering note](https://forum.digikey.com/t/magnetic-blowout-in-dc-applications/30453); [Littelfuse white paper](https://masterelectronics.com/upload/resources/dc%20contactor%20relays%20white%20paper.pdf), "Polarized High-Voltage Contactors".
- *Type:* maker's specification and vendor claim. *Confidence:* high for the rule, low for the size of the effect at 38 V.
- *Affects:* `library/battery/fuses.md` finding 7.

**5. Our backwards break is mild, so a bidirectional part is a comfort, not a need.**
- *Value:* at most 139 A, driven by about 3 to 17 V while the clamp works (sum C).
- *Type:* estimate. *Confidence:* medium. It relies on the clamp and on a 139 A bound that is not simulated for the whole robot.
- *Against it:* a failed clamp raises the driving voltage to about 30 V. If the maker refuses that duty for GV24, GVB35 is the next part to look at. It covers 1,420 A both ways, but not the 2,850 A overlap.
- *Affects:* `topics/REGEN.md`, `library/battery/fuses.md` "What remains unknown".

**6. Levitation is why the fuse must be fast.**
- *Claim:* too much current pushes the contacts apart, with arcing that can destroy the relay. The maker advises upstream protection fast enough to prevent it. It names no current.
- *Source:* Littelfuse white paper, "Levitation". *Type:* vendor claim. *Confidence:* high for the effect, none for a number.
- *Affects:* `topics/SHORT.md`.

**7. At least four contactors print a break rating between 48 and 96 V. None of them suits us better than GV24.**
- *Schaltbau C310S:* 800 A at 60 V, L/R 0.1 ms, 60 times, both directions. Drop-off takes 25 ms. The catalogue also says 3,000 A can flow for one second without welding. That is a stronger promise than "no smoke, no fire".
- *Schaltbau C110B:* at most 1,300 A at 48 V, from a web page. No closed limit printed there.
- *Albright SW200 and SW200N:* 1,500 A at 96 V and at 48 V, both with L/R 5 ms. Only 600 A with a resistive load, at 96 V and 60 V.
- *Our L/R* is 0.075 to 0.2 ms (1 µH over 13.25 or 5 mΩ).
- *C310 at 25 ms release* and a 20 ms trip delay opens at 45 ms. The fuse has then taken everything above about 850 A, so its 800 A falls just short.
- *A coil diode on SW200* slows its opening from 10 to 100 ms.
- *Source:* [Schaltbau C310 catalogue](https://cdn.shopify.com/s/files/1/0062/6088/3544/files/C310_Brochure.pdf) pp. 2 and 4; [Albright SW200](https://intellaparts.com/mm5/graphics/pdf/SW200.pdf) p. 1.
- *Type:* maker's specification. *Confidence:* high, medium for C110B. *Affects:* `topics/STOPBOARD.md`.

**8. A one-shot pyrotechnic switch covers even the 7.6 kA case on paper.** It cuts a copper bar with a small charge.
- *Value, Autoliv PSS-1:* tested at 110 V, 8,500 A, 3.5 µH. Opens in under 3 ms, typically 0.8 ms. 300 A continuous, at most 0.1 mΩ, 60 g. PSS-2 was tested only to 1,400 A at 70 V, so it does not fit.
- *Sensata STPS500:* a similar part. The only sheet we found is marked confidential, so we use nothing from it. Its ratings are **unverified** here.
- *Energy check, PSS-1:* limit 120 J. Ours is ½ × 1 µH × 7,560² = 29 J, or 100 J at 3.5 µH.
- *Weak points:* it works once, needs a firing circuit, and contains an explosive charge. The PSS-1 sheet does not mention direction. We found no price or small-quantity seller. Transport and handling rules are unverified.
- *Use for us:* a backup for a welded contactor between 450 and 1,230 A. Not needed on a first robot.
- *Source:* [Autoliv sheets 2026](https://www.autoliv.com/sites/autoliv/files/2026-02/PSS_Family_tech_sheets_2026.pdf) pp. 1 and 3.
- *Type:* maker's specification. *Confidence:* high for the Autoliv ratings. *Affects:* `topics/SHORT.md`.

**9. An electronic main switch has been shown to stop a short, on an evaluation board.**
- *Infineon reference board:* 24 to 54 V, 70 V at most, both directions, 300 A with forced air, 0.4 mΩ typical at 25 °C. It is for evaluation only.
- *Its short-circuit test:* trip set to 413 A, about 1.5 µs of filter and roughly 4 µs to turn off. The current peaked at 440 A.
- *What that means for us:* the delay of about 5.5 µs supports the 5 µs in sum E. The low peak does not carry over. Their current rose about (440 − 408) / 5.5 = 6 A/µs, against our 38 A/µs. With our 1 µH the same switch would reach about 413 + 5.5 × 37.8 = **620 A**.
- *A second trip* on that board, from a Hall sensor, is set to 389 A. That is barely above our 370 A bound.
- *Heat:* 84² × 0.0004 = 2.8 W. 370² × 0.0004 = 55 W for 0.2 s.
- *Kyocera AVX 48 V module:* 80 V, up to 500 A continuous, both directions, 102 × 60 × 7 mm. The leaflet gives no short-circuit figure and says it does not show availability.
- *Meaning:* it could hold a 7.6 kA event under 1 kA. It gives no air gap when off, and a failed transistor usually stays closed. Fuse and a mechanical break stay.
- *Source:* [Infineon user guide](https://www.farnell.com/datasheets/3739859.pdf) pp. 2, 7, 12, 15, 16, and sections 4.3 and 4.4, pp. 42 and 43; [Kyocera AVX leaflet](https://sc.kyocera-avx.com/wp-content/uploads/Electric_Smart_Switch_Fast-Facts_1.pdf). The failure remark is general knowledge that we did not source here.
- *Type:* measured by the maker on one board, maker's specification, and estimate. *Confidence:* medium. *Affects:* `library/switch/silicon.md`.

**10. Prices seen.**
- Opened: SGX251CXX 94.03 EUR without tax, 8 in stock, 12 weeks from the factory. SGX251CAB 122.15 USD, none in stock. See finding 2 before using either.
- From search excerpts only, not opened: GV241CAX 156.20 EUR; GXV611P 228.88 EUR; GVB351CAX 218.62 SGD; SW200 120.89 and 126.93 GBP; MX15CE 303.01 USD.
- *Type:* shop listings on 2026-12-23. *Confidence:* high for the opened pages, low for the rest. *Affects:* `library/cost/prices.md`.

**Questions for the maker:**
1. GV24 and GXV611: one-time break current at 40 to 60 V with up to 5 µH, from A1 to A2?
2. The same parts from A2 to A1: is 139 A at up to 30 V allowed?
3. GV24: may it see 4.5 kA for 0.3 ms, closed, in either direction?
4. What state are the contacts in after 2,850 A for 2 ms: welded, worn or unchanged? And if they begin to open during it?
5. SGX251CXX: is it bidirectional, and which sheet covers it? Which SGX250 version breaks 2.5 kA at 400 V?

## What would change our mind

- **The backwards surge is shown to pass 4,000 A.** Then GXV611, or more resistance in that path.
- **The maker refuses 139 A backwards for GV24.** Then GVB35, with its 0.70 overlap margin accepted or fixed another way.
- **The pack can be stiffer than 12.6 mΩ** (more than about eight P42A strings, or another cell). Then GV24 loses the overlap. Below 9.45 mΩ it fails closed as well.
- **The pack can be stiffer than 9.45 mΩ and the maker confirms a higher SGX250 break figure.** Then SGX250 becomes the main candidate.
- **JJN-100 becomes possible** through a power limit. The stop-order duty falls to about 710 A, and SGX250 has a margin of 1.7 there.
- **Loop inductance above 27 µH.** Then the life figures on the GXV611 and GTM sheets no longer apply.
- **A module with a published short-circuit test at 60 V and 300 A appears.**

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Which contactor covers every opening moment for 4 to 12 strings? | A stop order can come at any time in a fault | Circuit model with the fuse's I²t, taken at one to three times melting. Open the contacts at every instant from 0 to 30 ms. Compare the current with each printed break limit | GV24 up to about 8 strings (12.6 mΩ), SGX250 at 1,200 A only up to about 3 (31.5 mΩ) | GV24 over 3,000 A at eight strings | Light | 1 |
| How large is the backwards surge from the drives' capacitors? | It bypasses the main fuse, and decides GV24 or GXV611 | Circuit model: 24 × 1.27 mF, 5 to 30 mΩ, with cable inductance, short on the battery side | 4.5 kA, 0.3 ms at 10 mΩ | Under 4 kA clears GV24. Over 5 kA rules out GXV611 | Light | 1 |
| Does the 450 A, 20 ms trip overlap with the fuse? | Leaves no gap between them | Sweep constant faults from 300 to 3,000 A against the curve ±15% and release of 5 to 12 ms | Contactor breaks at most 1,040 A on a trip | Over 1,420 A | Light | 1 |
| What are peak current and time with real pack resistance and wire? | Decides 4 or 8 kA parts | Circuit model: 37.8 V, 5 to 20 mΩ, 0.3 to 5 µH, fuse by I²t with one to three times its melting energy | 7.0 kA at 0.54 ms for 5 mΩ, 1 µH. 2,850 A at about 2 ms for 13.25 mΩ | Over 4 kA with eight strings | Light | 2 |
| Does the coil really release in 10 to 12 ms with our coil switch? | All takeover sums use it | Bench supply on the coil only, contacts carrying a few mA | 12 ms or less | Over 15 ms | Hardware | 2 |
| What does the chosen contactor do at 2,850 A for 2 ms? | No sheet states the state of the contacts | Ask the maker, or an accredited high-power laboratory. **Not a home test** | No fire, contacts may weld | Rupture | Hardware | 3 |

## Sources opened

- Read as maker's sheets: SGX250 (2025), GTM400, GTM500, GVB35, GXV611, GXVB611, GX14, GV24, MX15, MX14, SW200, SW180, C310, Autoliv PSS family 2026, Infineon 48 V switch guide (searched, plus section 4 read), Kyocera AVX leaflet, Sensata selection guide and portfolio brochure (partly), Eaton 1025 pp. 3 and 4. Copies are in `docs/datasheets/library/`, mostly named `cc_*`, `ccr_*` or `ccr2_*`. The Eaton and GV24 copies sit elsewhere in the project.
- Web pages: distributor pages for SGX251CXX and the SGX series, distributor forum note on blowouts, Schaltbau C110B page.
- Project: battery-current and its review, battery `fuses.md`, SHORT, `blind/pack-short-COMPARE.md`, parts of STOPBOARD and `switch/regen.md`.

**Refused or failed:** Sensata's product pages, its note on current direction and its HX360 and MXSA sheets, every link we found to the 2024 SGX250 sheet, Schaltbau's C110B catalogue, a shop's SGX251CAB page, Littelfuse DCNLB.

**Searches that found nothing:** a contactor rated to break 5 kA or more at 48 to 100 V; a published test of a contactor behind a class T fuse on a lithium pack; prices for GTM400, GTM500, STPS500 and PSS-1. About eighteen general web searches, 2026-12-23. That means "not found", not "does not exist".

## Changed after review

**Accepted, and checked at the source where one exists:**
- *First choice.* SGX250 is no longer first. Its printed 1,200 A misses our own 1,230 to 1,420 A duty. GV24 is back as the candidate for eight strings.
- *Lead.* The page now starts with the pack. 7.6 kA is marked as an assumed 5 mΩ, about 30 strings.
- *Table.* It now compares with 1,420 A and with 2,850 A, not only 1,040 A.
- *GTM400* is no longer called "more margin". It fails all three break duties.
- *Fault table* has the missing 1,230 to 1,420 A row.
- *SGX250 versions and price.* We reopened the series page. The 94 EUR part is listed at 750 V, the bidirectional one at 1,000 V under another number. A 2024 sheet with other ratings exists but would not open.
- *Finding 7* said two contactors. It is at least four. The C310 no-weld statement is added.
- *Finding 9* now has the maker's 440 A short-circuit test.
- *MX15* wording is quoted.

**Different from the review:**
- *GV24 has a gap the review did not name.* Our rough backwards surge of 4.5 kA is over its 4,000 A. GXV611 clears it, so it is now the step-up part.
- *The 440 A peak is not a figure for us.* The test current rose about six times more slowly than ours would. The delay carries over, the peak does not.
- *A higher SGX250 break figure would not settle it.* Even 2,500 A does not cover opening into 2,850 A.

**Added:** GXVB611, a 600 A bidirectional part. Its sheet prints no closed short-circuit limit and only 600 A of break at 800 V, so it does not help.

**Still open:** which sheet covers SGX251CXX, GV24's backwards break limit, the real surge resistance, and any break rating near 38 V.
