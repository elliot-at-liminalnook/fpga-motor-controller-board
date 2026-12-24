# Second review 1, sensing: the cited numbers are real, but three need their conditions added

*Reading only, 2026-12-23. Lens: is the value in the source, for this part and these conditions? Nothing was measured. I did not read the other two second reviews.*

**All four proposed changes survive, two with corrections. The report missed one problem: our planned circuit runs the button below its maker's minimum supply voltage.**

## Verdicts

| Finding | Change to the project | Verdict | My evidence |
|---|---|---|---|
| 1 | Bench-test one padded FSS005 before choosing a finger drive | **Uphold with correction** | Figures are in Honeywell's own current sheet. They hold at 10 V. Our circuit gives about 2.8 V, and the sheet starts at 3.3 V |
| 2 | Test the button moving as well as still | **Uphold with correction** | Table I matches. The authors describe spikes that filter out easily, so 50 mN is not shown to be steady sensor noise |
| 3 | Measure a c1; ask whether one-gram steps are needed | **Uphold** | Limits match our page. The c1's driver sheet gives no amplifier noise figure. The range stays an estimate |
| 4 | Do not expect better than 0.1–0.2 N from motor current | **Uphold with correction** | Values match. The Dex3 and LEAP authors say not to treat the signal as a force estimate |
| 5 | Keep force at the button below 15 N | **Uphold** | Table 1 and note 10, FSS005 column |
| 6 | Price the simulated fingertip at $193–230 | **Uphold with correction** | The sum is right. One button price is now confirmed, the cheaper one is not. Two buttons sensing sideways force is itself unproven |
| 7 | Fingertip feedback is worth having | **Uphold with correction** | Table III matches. The error is averaged over three axes, so it is not the total force error |
| 8 | Do not trust motor effort near a straight finger | **Uphold** | Section B.2 gives 12.3 N for 3.1 N at 15°, and ±0.2 N for the sensor |
| 9 | Do not count the firmer-grip result as proof | **Uphold** | Code gives 1.3 × 1.4 = 1.82 against a need of 1.43–1.69 |
| 10 | Do not use the digital FMA in the 0.25 ms loop | **Uphold with correction** | Newer Issue D has the same figures. It rules out 0.25 ms only |

## New: the planned circuit is outside the button's supply range

- **Claim:** the wiring in `topics/FORCESENSOR.md:33` feeds the FSS005 less than its sheet allows.
- **Value:** 910 Ω in series with a 5,000 Ω bridge on 3.3 V gives 3.3 × 5,000 ÷ 5,910 = **2.79 V**. With the sheet's 4,000 to 6,000 Ω spread it is 2.69 to 2.87 V. The sheet's range is **3.3 to 12.5 V**, 10 V typical.
- **Why it matters:** the maker's ±0.2% and ±0.5% are stated at 10 V. Note 2 warns that at other voltages the output may leave the specified limits. Below 3.3 V the sheet promises nothing.
- **Signal left:** 7.2 mV per volt per newton × 2.79 V = 20 mV per newton, so 10 mN is 0.2 mV.
- **Source:** [Honeywell's sheet](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf), Table 1 and note 2; `studies/forcesensor/model.py`, the "910 ohm" comment.
- **Type:** maker's specification plus our sum. **Confidence:** high for the mismatch, low for its effect. A resistor bridge may work well at 2.8 V, but nobody promises it.
- **Do first:** run card A at the planned 2.8 V, and again at a supply inside the range. Or choose a converter that accepts the bridge at 3.3 V or more.

## Details

**1. The button's figures.** I opened the distributor copy and the sheet Honeywell serves today. The page dates the file August 2025, but the sheet inside is still February 2013. Both give ±0.2% repeatability, ±0.5% straight-line error and ±5% sensitivity shift, in the typical column. Note 9 limits repeatability to one direction. No hysteresis figure appears; the text only says it is kept low. `model.py` lines 97 and 107 match the report: ±2 mN zero, ±0.5% gain, 2 mN noise.

**2. The moving gripper.** According to PubMed, Li and others ([DOI](https://doi.org/10.1109/icra.2016.7487605)), Table I, give 0.0501 and 0.0527 N scatter, with peaks of 0.5058 and 0.6012 N. The sensor is FSS015WNSB. Still calibration was repeatable. The follow-up paper ([DOI](https://doi.org/10.1109/LRA.2017.2666420)) calls the error high spikes that are easily filtered. Neither says how much came from the levers, wiring or converter. Card A should therefore record the shape of the noise, not only its size.

**3. The c1.** `topics/FIRSTJOINT.md:51-53` gives 5.4, 8.9 and 2.7 mA as "fine". The c1 schematic shows a DRV8323S and 2 mΩ, and the firmware offers gain 40. The driver sheet lists 10 µV/°C typical drift and no noise. I did not reopen the processor-amplifier figure behind the 11 and 16 mA ends. The advice does not depend on it.

**4. Motor current.** The Dex3 and LEAP figures are 10.09 and 17.75 grams, so 0.099 and 0.174 N. No force range, finger or sample count is given. The cable gripper's best method has 0.07 N mean and 0.10–0.11 N spread, so √(0.07² + 0.10²) = 0.12 N. The 4.20 N figure is a mean error on three recordings kept out of the fit. That paper promotes a rival camera method.

**5. The 15 N limit.** Note 10 says higher force may cause permanent damage. The limit is for force at the ball. A pad or housing that carries part of the load raises what the fingertip can take. 0.70 ÷ 0.035 = 20 N is right.

**6. The price.** 2 × 82.07 + 3.35 + 17.81 + 8 = $193.30. With $100.50 buttons it is $230.16. A search summary today shows DigiKey at $100.50 with 21 in stock, and Arrow at $86.70. I could not open the $82.07 listing. `topics/FINGERS.md:114` already says nobody has shown two buttons sensing sideways force. So this is the price of an assumption, not of a working part.

**7. The Allegro hand.** Open loop gives 0.46 ± 0.15 N; feedback gives 0.12 and 0.06 N on the same round plate. The paper defines this error as the mean of three axis errors. Say "0.46 N per axis on average". The ratio of 4 to 8 still holds. On everyday objects the error was 0.13 to 0.25 N, with no open-loop run to compare.

**8. The straight finger.** The text matches. The authors blame geometry, not the drive.

**9. The firmer grip.** `model.py:149-151` sets the grip at 1.3 times need, caps it at 5 N, raises friction to fit, then multiplies by 1.4. The later need is 1.1 to 1.3 times higher. The stored result I found is 32, 32, 31 and 32 of 32, so 127 of 128. This finding is about our own code, so it removes a claim and adds no hardware.

**10. The digital button.** The report cites Issue B. Honeywell now serves [Issue D](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/microforce-fma-series/documents/hon-ia-hss-force-fma-series-datasheet-32347833-ciid-181799.pdf), 2024. Response, accuracy and total error are unchanged. Its ±2% includes hysteresis, which the FSS sheet does not give, so 100 mN and 10 mN are not like for like. At 0.84 ms worst case it could still suit a 1 ms loop. The ±8% band is stated only from 20% to 80% of range, at 5 V.

## Contradictions table in the report

- **x1 noise, `EVIDENCE-DRIVES.md:30`: upheld.** `simulation_fixture.h:195-201` divides a 0.62 A three-phase sum by √3.
- **`FORCESENSOR.md:84`, hysteresis: upheld.** The figure used is repeatability only.
- **Magnetic pad, `FORCESENSOR.md:90`: upheld in part.** The paper derives 1.42 mN from 0.1 gauss of stray field. I saw the 20 mN figure but not its full context.
- **Not checked:** the motor ripple behind `QUIETHW.md:51`, and the 7.1 noise factor against Showdown's raw results.

## What I could not check

- The $82.07 price: the page refused access.
- Three arXiv papers (findings 4 and 7) were read through a page-reading tool, not line by line.
- Any FSS005 behaviour below 3.3 V. I did not search for published tests of it.
