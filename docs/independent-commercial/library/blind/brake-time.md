# How fast does a 4 N.m spring brake close? (blind repeat)

Written 2026-12-23 from outside sources and hand arithmetic only. No project page was opened before or during this work.
**Not fully blind:** the task brief itself quoted a 24-32 ms brake figure from the project. It was not used in choosing the values below.
Nothing here was measured by us.

## Answer

| Case | Best value | Likely range | Confidence |
|---|---|---|---|
| Fast suppression, coil circuit opened on the DC side | **20 ms** | 18 to 35 ms, and up to 48 ms for one current model | Medium-high for the mayr figures as catalogue means. Medium for any real unit. |
| Slow suppression, coil current circulates through a diode or rectifier | **200 ms** | 100 to 300 ms, and up to about 480 ms for the slow model | Medium. The size of the penalty is well supported; the exact value is not. |

These are times from switching off the coil to full rated torque.
They exclude fault detection, relay or transistor delay, and the time to stop the load.
They are mean or guide values, not guaranteed maximums.

**The largest trap is the torque setting, not the diode.**
A mayr size 8 is an 8 N.m brake in its standard form.
It can be ordered at 4 N.m by fitting weaker springs, but mayr then publishes no closing time.
mayr says that version closes "significantly" slower and must not be used where switching time matters.
The standard 4 N.m brake in this family is size 4.

## Terms

- **Spring-applied brake**: springs close it, and current in a coil holds it open. Losing power closes it.
- **t11**: the delay from switching off until torque starts to rise. The magnetic field is fading during this time.
- **t1**: the time from switching off until full torque. It includes t11.
- **DC-side switching**: the switch opens the coil's own circuit. A varistor or similar part limits the voltage spike, and the field fades fast.
- **AC-side switching**: the switch is ahead of the rectifier. Coil current keeps circulating through the rectifier diodes, and the field fades slowly.
- **Freewheel diode**: a plain diode across the coil. Electrically it does nearly the same as AC-side switching. This equivalence is our reasoning; the Lenze note below gives a similar penalty for it.
- **Varistor**: a part that conducts only above a set voltage.

## Findings

### 1. mayr ROBA-stop-M: 18 to 20 ms fast, 160 to 220 ms slow

Nominal air gap, nominal torque, warm brake, mean values.

| Brake and spring set | Torque | t11 fast | t1 fast | t11 slow | t1 slow |
|---|---|---|---|---|---|
| Size 4, type 891._1_ (standard) | 4 N.m | 12 ms | **18 ms** | 130 ms | **160 ms** |
| Size 4, type 891._2_ | 3.4 N.m | 19 ms | 29 ms | 208 ms | 256 ms |
| Size 8, type 891._1_ (standard) | 8 N.m | 16 ms | **20 ms** | 175 ms | **220 ms** |
| Size 8, type 891._2_ | 6.8 N.m | 26 ms | 32 ms | 280 ms | 352 ms |
| Size 8, type 891._3_ | 5.5 N.m | 35 ms | 44 ms | 385 ms | 484 ms |
| Size 8, type 891._4_ | 4 N.m | not published | not published | not published | not published |

- Source: instructions B.8.1.EN, Table 8, page 14, and Table 7 for torque settings. Catalogue K.891.V18.EN, Table 6, page 15, prints the same times.
- Links: [B.8.1](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-stop-m/b.8.1.en.pdf), [K.891](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-stop-m/k_891_v18_en_14_04_2021.pdf). These count as one source.
- Evidence type: maker's specification.
- Confidence: high that these are the published values. Medium that a given brake meets them, because they are means with no stated spread.
- Slow divided by fast is 160/18 = 8.9 for size 4 and 220/20 = 11 for size 8. The text says about 6 to 10 times.
- A size 2 *holding* brake (type 891.10) is also rated 4 N.m (Table 1). The time table does not label a row for it, so its closing time is unverified.

### 2. Kendrion INTORQ: 28 or 48 ms fast at the same 4 N.m

| Brake | t11 | rise time | t1 fast | t1 slow, 8 to 10 times |
|---|---|---|---|---|
| BFK458 size 06, 4 N.m | 15 ms | 13 ms | **28 ms** | 224 to 280 ms |
| BFK457 size 06, 4 N.m | 29 ms | 19 ms | **48 ms** | 384 to 480 ms |

- Conditions: rated air gap, warm coil, standard torque, 205 V coil, DC switching with a spark suppressor. The maker calls them average guide values.
- The slow column is our multiplication of the maker's stated ratio, not a table value.
- Sources: [BFK458, BA 14.0168, 06/2021](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), section 4.4, Table 10, page 29. [BFK457, BA 14.0164, 02/2022](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK457-2022.06.pdf), section 4.3, Table 5, page 19.
- Evidence type: maker's specification. Confidence: high for the printed values.
- Page 30 of the BFK458 manual also says that lowering the torque lengthens the closing time. This agrees with mayr.
- Takeaway: torque rating alone does not fix the closing time. Two brakes from one maker differ by 1.7 times.

### 3. KEB COMBISTOP 38: 20 ms fast, 90 to 100 ms slow

- Size 02 is rated 6.5 N.m, with a reduced 3 N.m setting. It is a near neighbour, not a 4 N.m brake.
- Fast: t11 = 10 ms, t1 = 20 ms. Slow: t11 = 40 to 70 ms, t1 = 90 to 100 ms.
- KEB defines t1 as the time from disconnecting the current to rated torque.
- Sources: [type 38 manual](https://www.kebamerica.com/wp-content/uploads/2021/06/COMBISTOP-Type-38-Instruction-Manual.pdf), section 5.4.2, page 33, and [magnet technology catalogue](https://keb-automation.com/fileadmin_keb/user_upload/sales_documentation/ct_bc_00000005mag_en.pdf), COMBISTOP 38 table.
- Evidence type: maker's specification. Confidence: high for the values, medium for their relevance to 4 N.m.
- The slow penalty here is only 4.5 to 5 times, so "10 times" is not universal.

### 4. Miki Pulley BXW-05-10H: 30 ms, but for a different event

- This is a 4 N.m brake. Its armature release time is 0.030 s, for every coil voltage from 12 to 180 V.
- That is when the moving plate lets go. It is not stated to be full torque, so do not compare it directly with t1.
- Source: [BXW-H product page](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxw-h), read through a page summariser.
- The maker's [catalogue](https://www.mikipulley-us.com/uploads/CBcatalogue.pdf), discharge-circuit table, recommends a varistor. It lists no added release delay for the varistor and a slow release for the plain diode.
- Evidence type: maker's specification. Confidence: medium.

### 5. Other evidence on the diode penalty

- Lenze says a freewheel diode makes a spring brake close 6 to 10 times slower than a spark suppressor. It gives no milliseconds. [Lenze note](https://www.lenze.com/en-de/go/akb/20033476/1). Maker's statement, medium confidence. Whether Lenze and INTORQ share the same data was not checked, so this may not be independent of finding 2.
- A trade article gives 28 ms with a diode and 8 ms with an added Zener diode, a ratio of 3.5. It names no torque or voltage. [Machine Design](https://www.machinedesign.com/automation-iiot/article/21826149/choosing-servomotor-brakes). Vendor claim, low confidence.

No published measurement was found that compares the two circuits on a 4 N.m spring brake.
Three web searches were made, covering papers, patents and catalogues.
That is a light search, not proof that none exists.

## Hand check: do the fast and slow figures fit one simple model?

Yes, if the fast circuit lets the coil voltage reverse to about four times its rated value.

Treat the coil as a resistor and a fixed inductor. This ignores iron saturation and eddy currents.

- Let r be the current at which the plate lets go, as a share of rated current.
- Let k be the clamp voltage divided by the rated coil voltage.
- Let T be the coil time constant (inductance divided by resistance).
- Delay: t11 = T x ln[(1 + k) / (r + k)]. A plain diode is close to k = 0.

Lenze says its brakes close at about 3 V on a 24 V coil, so r = 3/24 = 0.125. Using that for mayr is an assumption.

1. Slow, size 4: 130 ms = T x ln(1/0.125) = T x 2.08. So T = 62.5 ms.
2. Fast, size 4: 12 ms = 62.5 ms x ln[(1 + k)/(0.125 + k)]. So (1 + k)/(0.125 + k) = 1.212, and k = 4.0.
3. For a 24 V coil that means a clamp near 4.0 x 24 V = 96 V.

**What a gentler clamp would cost on a 24 V, size 4 brake.** The torque rise after t11 is 18 - 12 = 6 ms.

| Clamp across the coil | k | t11 if r = 0.125 | t1 if r = 0.125 | t1 if r = 0.30 |
|---|---|---|---|---|
| About 96 V (136 V for r = 0.30) | 4.0 (5.7) | 12 ms | 18 ms (matched) | 18 ms (matched) |
| 48 V | 2.0 | 62.5 x 0.345 = 22 ms | about 28 ms | about 35 ms |
| 33 V | 1.4 | 62.5 x 0.454 = 28 ms | about 34 ms | about 43 ms |
| Diode, 0.7 V | 0.03 | 62.5 x 1.89 = 118 ms | near the 160 ms table value | near the 160 ms table value |

For r = 0.30 the fit gives T = 130/1.204 = 108 ms and k = 5.7.
Evidence type: estimate. Confidence: low for each number, medium for the direction.
Takeaway: "fast suppression" is not one thing. A low-voltage clamp may give 28 to 43 ms, not the catalogue 18 ms.

## Estimate for a size 8 ordered at 4 N.m

The published fast times are 20, 32 and 44 ms at 8, 6.8 and 5.5 N.m.
The last step adds 12 ms for 1.3 N.m, or 9.2 ms per N.m.
Going on to 4 N.m adds 1.5 x 9.2 = 14 ms, so about 58 ms.
Slow, the last step is (484 - 352)/1.3 = 102 ms per N.m, so about 484 + 152 = 636 ms.
Treat these as rough lower guesses, because mayr warns the increase is significant and gives no number.
Confidence: low.

## What would change this answer

- The exact type code. Size 4 standard, size 8 standard and size 8 with weak springs differ by about three times.
- The real clamp voltage of the brake driver.
- Air gap, wear and temperature. mayr says these affect switching times (K.891, page 16) but gives no figures for closing.
- A reduced holding voltage. Less starting current should shorten the delay. This is our reasoning, not a sourced value.

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** what are t11 and t1 for the chosen brake with a diode, a 33 V clamp, a 48 V clamp and a clamp near 100 V?
- **Why it matters:** every stop-distance estimate starts with this time, and the catalogue gives only two circuits.
- **Method:** bench fixture with no arm attached. Record coil current, coil voltage and torque on a load cell, 30 closings per circuit, cold and warm.
- **Expected by hand (size 4, 24 V coil):** t1 near 160, 28 to 43, 28 to 35 and 18 ms. The two middle clamps overlap because r is unknown.
- **Would change our minds:** t1 above 35 ms with the 100 V clamp, or a spread above 10 ms between closings.
- **Load:** hardware. **Priority:** high.

## Sources that failed or were set aside

- A third-party copy of a mayr manual refused automated access. The maker's own PDF was used instead.
- A SEW brake document link returned a web page, not a PDF. `docs/datasheets/library/SEW_19290411_brakes.pdf` is that web page and should be deleted.
- US patent 11646632 describes a 24 V brake coil with a 33 V Zener diode. Its timing is only in drawings, and only part of the text was read.
- A Siemens 1FT7 table lists 25 ms closing with a varistor for a 3 N.m motor brake. The brake type was not confirmed as spring-applied, so it is not used.
- The text of the DIN VDE 0580 standard was not read. Definitions come from the makers.
