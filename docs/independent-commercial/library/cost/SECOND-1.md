# Second look 1 at the cost report: are the sources right?

**The prices and quotes are mostly right. Two design numbers are out of date: the brake sizes to ask mayr for, and the small drive for the wrist.** Newer pages in our own library already replaced both, and the report does not cite them.

2026-12-23. Reading and hand sums only. Nothing was built or measured. "Opened" means a page-reading tool opened the page today; it can miss things. Loads, masses and drive currents are our estimates or simulation.

## Verdicts

| No. | Change | Verdict | My evidence in one line |
|---|---|---|---|
| Sum | $17,200 to $21,300 in named parts | **Uphold with correction** | Every row adds up. The low end rests on a $38.91 brake whose price page nobody could open |
| 1 | Size the arm brakes again; 14 N·m at the shoulder is too weak | **Uphold with correction** | 19.8 N·m repeats. Not new: [true-arm](../followup/true-arm.md) found it. The heavier masses do not match the brake chosen |
| 2 | Ask mayr for 8 size 80, 4 size 70, 12 size 60 | **Not upheld as written** | Asking is right. The list is replaced by [brake-sizes](../followup/brake-sizes.md), and the series is not named |
| 2 | Public brake prices exist | **Uphold with correction** | ATO opened: prices right. The 3 N·m unit in the sum closes in "60 m/s" as printed. SWB-05 could not be checked |
| 3 | Heavy parts at shoulder roll too, or no sideways lift | **Uphold; stronger than stated** | The n1's lasting current is lower than the report used |
| 3 | (missed) Elbow and shoulder yaw stay light | **Correction needed** | They need 10.7 A to hold 1 kg level. The newer limit is about 8 to 9.6 A |
| 4 | No bare c1 at 9:1 | **Uphold** | 7.8 A needed, 5 A in the maker's table |
| 4 | Study a bare c1 near 25:1 | **Not upheld** | 2.8 A needed, 2.5 A allowed when bare in 40 °C air with our 5 A limit |
| 5 | Time the first joint before buying 24 sets | **Uphold** | 26 minutes and 7 hours are both in our files, for nearly the same job |
| 6 | 5:1 gear: buy in Europe if the US is out | **Uphold** | Both shop pages opened |
| 6 | Ask Sensata about the GV241CAB | **Uphold** | Two distributors disagree, opened today |
| 6 | Find a source for the be8108 | **Uphold, medium** | Two more searches found no listing. The mjbots shop refused me |
| 7 | Drive chips cannot be had; boards can | **Uphold with correction** | True of DigiKey UK only. The board counts could not be checked |
| 8 | Allow $1,000 to $8,500 for the rest | **Uphold as a guess** | All three tables opened; $800 to $3,061 is right |
| 9 | Expect loose wires and screws | **Uphold, weak** | Both sources opened. The split by kind changes with each reading |

## Details

### Sum
- I added all rows for 12 heavy joints: $11,417 and $12,595. With brakes, guesses and × 1.21: $17,212 and $21,324. Correct.
- **One row was not redone.** Twelve heavy joints at two per branch need six JJN-60 fuses, not four: 2 × $65.32 = $131 more, less one JJN-30. It does not change the answer.
- If the elbow and shoulder yaw also become heavy (finding 3), four more joints change. That is not priced.

### 1. Shoulder brake
- Lengths and masses match `make.py` lines 57 to 64 and `pack.py` line 25. 2.015 kg·m × 9.81 = 19.8 N·m.
- **Inconsistent masses.** The "about 22 and 9" uses a 0.17 kg brake (mayr size 50). The report then asks for size 60, which is 0.26 kg (B.8981.EN p. 15).
- With 0.26 kg, each arm unit is 0.23 + 0.58 + 0.05 + 0.26 = 1.12 kg, or 0.29 kg over the first guess.
  - Shoulder: 19.8 + 0.29 × 1.21 × 9.81 = **23.2 N·m**.
  - Elbow: 8.0 + 0.29 × 0.42 × 9.81 = **9.2 N·m**.
- `topics/PACKAGE.md` line 28 already says one 4 N·m motor brake gives 50.4 N·m through 14:1. So a fitting brake is known; the 14 N·m requirement is what is wrong.

### 2. Brakes
- **The mayr figures are copied correctly** from B.8981.EN p. 15: 0.5, 1.4, 2.7 and 4 N·m, and 10% less from 60 to 80 °C.
- **The sheet goes on.** It takes off 20% above 80 °C and 30% above 100 °C. The report stops at 10%.
- **A maker's rule is missing.** mayr's static brake test sheet (04/26/2022, p. 1) wants the brake 1.25 times stronger than the test. The test is 1 to 1.3 times the load. The strict end is 1.625 times.
  - Shoulder with 23.2 N·m: 23.2 × 1.625 ÷ 15 = 2.51 N·m. Size 70 gives 2.7 cold but 2.43 above 60 °C. **It fails the strict end when warm.**
  - Size 80 gives 3.6 warm and passes.
- **The series matters.** Type 8982 is stronger at the same size: 1.9, 3.7 and 5.5 N·m for sizes 60, 70 and 80 (B.8982.EN, torque table). A quote for "size 70" without a type is ambiguous.
- **A joint-by-joint list exists.** [brake-sizes](../followup/brake-sizes.md) has 10 size 80, 2 size 90, 2 size 70, 6 size 60 and 4 size 40, from mayr's Lean series. It puts size 90 at hip roll, where one leg carries the body. I checked its shoulder and elbow loads, not its leg loads.
- **ATO, opened:**

| Part | Price | Static torque | Closing, as printed | Top speed |
|---|---:|---:|---:|---:|
| 1 N·m | $129.99 | 1.3 N·m | 50 "m/s" | 2,000 rpm |
| 3 N·m | $132.87 | 3.2 N·m | 60 "m/s" | 2,000 rpm |
| 8 N·m | $148.76 | 8 N·m | 80 "m/s" | 2,000 rpm |

- The sum buys the [3 N·m unit](https://www.ato.com/3-nm-electromagnetic-power-off-brake) for the heavy joints, so 60 is the figure to quote, not 80.
- **The speed limit belongs in the report.** A heavy joint at 12 rad/s and 15:1 turns the motor at 180 rad/s = 1,719 rpm. At 1.5 times that it is 2,578 rpm, over the limit.
- **SWB-05:** the shop and its data sheet both refused me (403). A search showed a similar 4 N·m unit from the same seller at €52.38 on a marketplace. $38.91 is unconfirmed. Closing time and speed limit: unverified.

### 3. Which arm joints need the heavy unit
- The report uses 13.8 A for an n1 with a fan. `heat.json` does say 13.82 A at 37.8 V, but that run used the delivered 100 A limit (`studies/package/heat.py`, `LIMITS`).
- [drive-heat-again](../followup/drive-heat-again.md) worked it again with our own 20 A limit: 9.6 A turning and about 8 A held still, in 40 °C air. By hand.
- At 14:1 that is (9.6 × 0.0615 × 14 − 0.41) ÷ 1.0965 = 7.2 N·m, or 5.9 N·m at 8 A. The report says 10.5.
- **Shoulder roll therefore fails by more than the report says.**
- **The elbow and shoulder yaw fail too** for a long level hold: 8.0 N·m needs 10.7 A. The report calls them light without saying so.
- Ways out: shorter holds, a lighter wrist, cooler air, or a larger unit. This needs a decision before arm parts are priced.

### 4. The c1 at the wrist
- The maker's table is right: c1 5 A uncooled, 14 A cooled (`vendor/moteus/README.md`).
- The 3.4 A the report compares with comes from a run with the delivered 20 A limit.
- With our 5 A limit, bare, 24 V, 40 °C air, motor turning: heat = 0.986 + 0.107 × 2.51 + 0.051 × 2.51² = 1.58 W. Times 11.3 K/W gives 57.8 °C. The limit there is 5 − 0.32 × 7.8 = **2.5 A**. This repeats the library's sum.
- 25:1 needs 1.92 ÷ (25 × 0.0273) = **2.8 A**, so it does not fit. Holding still is harder than turning.
- **What could save it:** a fan (5 A, but the fan saving is lost), or changed current limits. Keeping the board at 60 °C gives about 3.0 A, which leaves 7% while turning.
- The maker's gear page gives its allowed stage pairs only as pictures. I could not read whether 5:1 with 5:1 is allowed.
- **Keep the n1 at the wrist for now.** It needs only 1.5 to 2.2 A there.

### 5. Hours per joint
- `architecture/prices.csv`, row `minutes`: 26. `studies/schedule/params.csv`, row `h_joint`: 7 h. Ratio 16. Correct.
- The maker's [post](https://blog-575.pages.dev/2019/11/15/moteus-servo-mk2/) does say 2 or 3 days for each first-version servo. **It also says he aimed for one to two hours with the next version.** The report leaves that out. It makes 26 minutes look low and 7 hours look careful.

### 6. Parts that can stop an order
- **Gear:** [Europe](https://revrobotics.eu/rev-21-2103/) €32.03 before VAT, in stock. The [US page](https://www.revrobotics.com/rev-21-2103/) says out of stock in its hidden data but still shows a cart button.
- **Contactor:** [OnlineComponents](https://www.onlinecomponents.com/en/sensata-gigavac/gv241cab-57064364.html) says discontinued, 25 in stock, page dated 8 December. [DigiKey UK](https://www.digikey.co.uk/en/products/detail/sensata-gigavac-clean-energy/GV241CAB/17868004) says active, 50 in stock, 8 weeks. I found no notice from Sensata.
- **be8108:** a similar motor from another maker is listed at about $269. Nobody has checked its fit.

### 7. Chips and boards
- DigiKey UK, opened: DRV8353SRTAR 0 in stock, 2,000 due 28 October 2027. STM32G474CEU6 0 in stock, 52 weeks, no date.
- **"Unavailable" is too broad.** Undated search copies show stock elsewhere, for example thousands of DRV8353S at Mouser. Those copies disagree with each other, and I could not open a second distributor.
- The counts of 220 x1 and 137 n1 did not appear in my searches, and mjbots refused me (429). Treat them as unconfirmed.
- This still supports buying finished boards, but does not prove they are in stock.

### 8 and 9. Other robots
- Everything but actuators: AGILOped 6,380 − 5,450 = $930. Berkeley Humanoid Lite 4,312 − 3,512 = $800. Berkeley Humanoid 9,955 − 6,894 = $3,061. Shares 15, 19 and 31%. Correct.
- AGILOped's figure leaves out an optional computer of $200 to $2,000.
- Berkeley Humanoid: 38 falls and two failures, from loose screws and glue. Correct.
- iCub log: my reading lists about 57 faults from 2009 to 2018, near 6 a year. About 13 were tendons and about 11 were wires or contacts. The report says 8 or 9 wires. Use "wires are a common fault", not a count.

## What I could not check
- SWB-05 price, closing time and speed limit.
- Live stock and prices at mjbots, and the M8325s in the US shop. The €149 European price is confirmed; that page does not say whether tax is included.
- Any distributor other than DigiKey UK for the two chips.
- The leg loads behind the newer brake list.
