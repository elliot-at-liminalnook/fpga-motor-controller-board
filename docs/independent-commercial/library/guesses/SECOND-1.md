# Second check 1 of the guess register: are the sources right?

**One buying instruction is wrong: "order MA600, not MA600A".** A distributor marks the MA600 "Not For New Designs". Its successor cannot be judged here, because the only sheet found is confidential.

**The other changes stand, most with a correction.** The kit's shaft is aluminium: the maker says so directly. The 640 N·m/rad built on it is not a property of this gear.

Written 2026-12-23. I opened the sources myself and did not read the other second checks. Nothing was run or measured. "By reader" means through a page-summarising tool, not by eye. Project numbers are simulation or estimates.

## Verdicts

| No. | Change | Verdict | Main evidence |
|---|---|---|---|
| 1 | Describe the arm by mass, balance point and inertia; make a second prediction | **Uphold** | Inputs are in the code. The 17.28 N·m was derived from a motor current, not from an arm |
| 2 | Model the shaft as aluminium, with more play, or fit a steel shaft | **Uphold with correction** | REV's shaft page: "Aluminum 7075". But 640 N·m/rad borrows 1,614 from a cable drive |
| 3 | Subtract expected gear twist in the path and angle rules; state the largest push | **Uphold with correction** | Sums repeat. Subtracting twist helps the path rule only partly |
| 4 | Test the brake at 1.3 times the load | **Uphold with correction** | Text is there, for machine-tool axes. It is a sensible choice, not a duty we have shown |
| 5 | Order "MA600, not MA600A" | **Not upheld as an order rule** | MA600 rate confirmed; a distributor marks it not for new designs |
| 6 | Give the joint's current sensors errors | **Uphold with correction** | 0.36 A is an option of the maker's simulator, off by default |
| 7 | Do not treat 105 N·m as the ceiling | **Uphold as a warning** | 105 is confirmed. 135 and 180 have no source beyond our hand sums |
| 8 | Permission of 20 ms: open | **Uphold as open, with correction** | 9.4 ms is for ordinary priority under heavy load. Real-time priority stayed under 1.9 ms |
| 9 | 20 mΩ means a large pack | **Uphold** | Cell sheet says 15 mΩ DC, typical, at 50 % charge |
| 10 | Fixed friction 0.6 to about 3 N·m | **Direction only** | The paper gives 0.37 N·m. The upper end comes from another motor |
| 11 | The locked holding current depends on arrival | **Uphold** | Sum repeats: 11.4 to 15.6 A |

## Details

### 1. The arm

- `joint/outside/data.py` line 21 has 17.28 N·m and 0.18 kg·m². Confirmed.
- 0.18 × 9.81 ÷ 17.28 = 0.102 m. 17.28 ÷ (9.81 × 0.102) = 17.2 kg. Confirmed.
- **Stronger evidence than the report gives:** `studies/faults/joints.py` line 9 derives 17.28 as 30 A × 0.08 × 8 × 0.9. It is what a motor could hold, not the weight of a limb.
- I did not check the "31 to 48 % further". It is a hand sum and has no outside source.

### 2. The gear kit

- **Material: confirmed, and better than by weight.** REV's [rounded hex shaft page](https://www.revrobotics.com/.5in-Rounded-Hex-Shafts) covers REV-21-2813, the part in the kit. It states aluminium 7075 (by reader). The report's SOURCES says this page was not found. That should be corrected.
- The [kit page](https://www.revrobotics.com/rev-25-2109/) lists the 3 inch shaft at 27 g and names no material (by reader). Confirmed.
- **Shaft stiffness: a range, not one number.** The report uses the full 76 mm. About 11 mm sits in the socket, so perhaps 65 mm twists. That gives roughly 1,050 to 1,240 N·m/rad.
- **"About 640" needs a label.** It puts the shaft in a row with 1,614 "for the rest". That 1,614 was calculated for a cable drive ([arXiv 1806.10632](https://arxiv.org/pdf/1806.10632), text of the PDF). Nobody has published the rest of this gear.
- What is safe to say: the whole gear is softer than its shaft, so below about 1,240 N·m/rad with the kit's shaft at that length.
- **Play: confirmed as reported.** [Post 154](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=8) gives about 2.0° on "a couple" of new units with two 5:1 stages (by reader). No method is given. Ours is 5:1 plus 3:1.

### 3. The push

- Limits of 0.10 and 0.065 rad: `joint/outside/boards.py` line 26. Confirmed.
- Nominal gear: (100 − 10.7 − 5) mrad ÷ (2.5 + 0.62) mrad per N·m = 27 N·m, or 68 N at 0.4 m. Confirmed.
- With 640 N·m/rad and 35 mrad: (100 − 27 − 17.5) ÷ (2.5 + 1.56) = 13.7 N·m, or 34 N. Confirmed as a sum. It inherits the weak 640.
- **The remedy is weaker than it sounds for the path rule.** Most of the movement is the drive's own spring, 400 N·m/rad.

| Path rule | Nominal gear | 640 N·m/rad, 35 mrad |
|---|---:|---:|
| Today | 68 N | 34 N |
| Subtract the twist from the weight only | 76 N | 51 N |
| Subtract all twist, from a measured torque | 95 N | 82 N |

- So the stated largest push is the part that matters. For the angle rule, subtracting twist does attack the cause.
- The [push study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6774193) is confirmed: 113 and 136 N, men, one hand, 5 s, maximum effort, best technique (by reader). Women averaged 43 to 65 N. It measured pushing along a handle, not pushing an arm sideways.

### 4. The brake

- mayr B.8981.EN, 23/11/2023, p. 15: 4 N·m for size 80, "+ 75 %", very likely but not guaranteed. Reductions of 10, 20 and 30 % above 60, 80 and 100 °C. Confirmed.
- Page 18: t1 is 20 ms, a mean value, with typical tolerances of ±20 %. Confirmed. The 15/11/2022 edition lacks that sentence. Confirmed.
- **New:** page 18 contradicts itself. The text says the times are for a warm brake. The table heading says a cold brake. Ask the maker, and measure both.
- The 2.0 ms gap is 33.88 − 31.85 ms from `limits.json`. Confirmed. The 31.85 already contains the ±20 %, so it is not a further error on top.
- DGUV FBHM-005, German copy, pp. 9 and 10, points 2.2 and 2.3: 1.3 times the load, after about 8 hours or one shift at the latest. Confirmed in the German text.
- **Limits of that source:** it is guidance for vertical axes of machine tools. With two brakes it accepts testing each at 1.0 times the load. mayr's test note says 1 to 1.3, or what a standard asks.
- 1.3 × 17.28 = 22.5 N·m. The hottest brake still gives 4 × 0.7 × 15 = 42 N·m. So the stronger test costs little. That is the better reason to adopt it.

### 5. The angle chip

- MA600 Rev. 1.0: Table 10 gives register 0x08 as 192, so PWMF is 1. Page 7 says PWMF = 1 is 1 kHz. Confirmed.
- MA600A: unverified. The only sheet found is confidential, so nothing from it is used.
- The board calls a sensor dead after 3.5 ms (`boards.py` line 109). A chip set to 250 Hz sends a pulse every 4 ms. So a wrong rate setting matters.
- **But the order rule points the wrong way.** DigiKey marks the MA600 "Not For New Designs" on two order codes: [-P](https://www.digikey.ca/en/products/detail/monolithic-power-systems-inc/MA600GQE-0000-P/24709818) and [-Z](https://www.digikey.de/en/products/detail/monolithic-power-systems-inc/MA600GQE-0000-Z/24709804) (by reader).
- A search excerpt of the maker's own page says the same and names the MA600A. That page did not load for me, so I count it as weak support.
- **Better rule:** choose the chip on purpose. Write the pin setting and the pulse rate during set-up, by that chip's own sheet. Read them back, and measure the pulse rate before the brake test.

### 6. Current sensors

- `data.py` line 32 gives the sensors no error. Confirmed.
- **Correction:** in the maker's `simulation_fixture.h`, lines 232 to 238, all noise terms default to zero. One test, `simulation_test.cc` line 1352, switches 0.36 A on. The comment says it was calibrated on hardware. So write "the maker offers 0.36 A as a hardware-like setting".
- TI DRV8353, SLVSDY6A: gain 19.4 to 20.6 at a setting of 20, so ±3 %. Confirmed.

### 7. Brake stop and the gear

- 4 × 1.75 × 15 = 105 N·m. Confirmed from the brake sheet.
- The flange figures in `sensors.py` line 5 are 100 N·m rated, 120 % safe and 150 % at most. The report leaves out the 120.
- 135 and 180 N·m rest on a bounce factor from one simulated stop. Use them to choose what to measure, not to choose a part.

### 8. Permission

- [arXiv 2604.19275](https://arxiv.org/html/2604.19275), Table 4: the worst value is 9.424 ms. Confirmed (by reader).
- **Missing condition:** that is ordinary priority on a standard kernel, under heavy artificial load. With real-time priority the worst was 1.848 ms. With the real-time kernel as well it was 0.225 ms.
- The paper gives 10,000 cycles at 250 Hz. "40 s" is our sum. The timing leaves out the bus.
- "The worst published lateness" is too broad. It is the worst in this one paper.
- The project's code has `PERMIT_MS = 20` in `joint/image/settings.py`. PACKAGE line 140 says 50 ms. The conflict is real.
- **Change to add:** run the robot computer's sending loop at real-time priority, and use that in card D. It is cheaper than a longer permission.

### 9. The battery

- Molicel P45B sheet 1.2: 15 mΩ DC and 7 mΩ AC, both typical; 70 g at most. Confirmed.
- 9 × 15 = 135 mΩ. 135 ÷ 7 = 19 mΩ. 63 cells × 70 g = 4.4 kg. Confirmed.
- Cold, age and leads add to this, so seven side by side is the kind case.

### 10. Friction

- [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), text of the PDF: 0.37 N·m and 8.8 %, for one AK80-9 with its motor. Confirmed.
- The "about 3" is not in that paper. It scales the drag of a MAD 8318 from the maker's `mpat.html`. The report's own review says there is no evidence that our motor behaves like it.
- **Do not widen the BENCHDAY pass mark to 3 N·m.** That would let a faulty joint pass. Measure the bare motor first.

### 11. Holding current

- At 0.3 rad the load is 17.28 × 0.955 = 16.5 N·m. The motor gives about 0.0817 N·m/A at 50 °C.
- Friction against the motor: (16.5 × 1.119 + 0.61) ÷ 15 ÷ 0.0817 = 15.6 A. Friction helping: (16.5 × 0.881 − 0.61) ÷ 15 ÷ 0.0817 = 11.4 A. Confirmed.
- VIRTUALJOINT line 268 has 10.8 to 12.9 A. So an arm that arrives by lifting can fail a correct prediction. State the direction of arrival.

## Contradiction table

I opened each cited line except the 20 ms let-go in the STOPBOARD 285 row, which I took from VIRTUALJOINT 22. All rows say what the report claims. One caution: the 0.145 A in CONDITIONS line 33 is for the sister board n1, not for the x1.

## What I could not check

- The maker's own MA600 and MA600A product pages. They did not load.
- Whether a public MA600A sheet exists. I found none.
- The stop distances in finding 1 and the bounce in finding 7. They need a simulation run.
