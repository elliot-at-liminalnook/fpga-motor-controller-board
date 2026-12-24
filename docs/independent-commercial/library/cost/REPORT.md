# What the whole robot costs: about $17,000 to $21,000 in parts we can name, and it is not complete

2026-12-23. Reading and hand sums; project figures are estimates or our simulation. Nothing was built. Details: [prices](prices.md), [comparison](compare.md), [cheaper choices](cheaper.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, use this page.

## The answer

| 24 joints: 12 heavy (8 leg, 4 shoulder), 12 light | Low | High |
|---|---:|---:|
| Drives, fans, motors, gears, sensors, contactor, fuses, cells ([prices](prices.md#the-sums-by-hand), redone for 12 heavy) | $11,417 | $12,595 |
| Brakes, **none shown to suit**: 24 × $38.91, or 12 × $132.87 + 12 × $129.99 | $934 | $3,154 |
| Wiring $1,034, mounts $360, extra capacitors $480 (our guesses) | $1,874 | $1,874 |
| 10% spares, then 10% shipping | ×1.21 | ×1.21 |
| **Sum** | **$17,200** | **$21,300** |

- **Left out:** stop boards, force sensors, frame, pack assembly, computer, tax, tools, your hours.
- **Frame, battery and computer:** guess $1,000 to $8,500 more, part of it cells already counted.
- **Buying moteus drives survives.** Nothing here favours a custom drive.

## What it changes in our design

1. **Size the arm brakes again.** The package's 14 N·m shoulder brake cannot hold 1 kg straight out (finding 1).
2. **Ask mayr for sizes 80, 70 and 60, not 24 of size 80** (finding 2). Only the owner can send this.
3. **Give shoulder roll the heavy parts too, or forbid lifting 1 kg sideways** (finding 3).
4. **No bare moteus c1 at 9:1 on the wrist.** Study about 25:1 (finding 4).
5. **Time the first real joint before buying 24 sets** (finding 5).
6. **Find a source for the arm motor, or choose another** (finding 6).

## Findings

**1. The planned arm brakes are too weak with the arm straight out.**
- *Value:* 1 kg straight out needs 19.8 N·m at the shoulder and 8.0 at the elbow. Better gear and brake masses make it about 22 and 9. The package gives 14 and 7. Even with gear friction helping, the shoulder needs (19.8 − 0.41) / 1.0965 = 17.7.
- *Why missed:* the robot study bent the elbow, 12.5 N·m.
- *Source:* sums in [cheaper.md](cheaper.md#the-sums); `topics/PACKAGE.md` lines 23 and 28; `topics/ROBOTPACK.md` line 139.
- *Type:* estimate. *Confidence:* medium; masses are partly guesses.
- *Affects:* `topics/PACKAGE.md`, `topics/ROBOTPACK.md`.

**2. Brakes have public prices; mayr's does not.**
- *Value:* StepperOnline SWB-05, 4 N·m, $38.91. ATO 1.3 N·m $129.99, 3 N·m $132.87.
- *Not shown to suit:* ATO prints closing "50 m/s" (1.3 N·m) and 80 (8 N·m), probably milliseconds; we plan on 24 to 32 ms. The SWB-05's time is unknown.
- *Size to ask for,* with 1.3 times the load and mayr's 10% loss above 60 °C:

| Joint | Needed at the motor, 15:1 | mayr size |
|---|---:|---|
| Leg, heavy: 37.8 N·m asked | 2.52 / 0.9 = 2.8 N·m | 80 (4) |
| Shoulder: 22 × 1.3 | 1.9 / 0.9 = 2.1 N·m | 70 (2.7) |
| Elbow: 9 × 1.3 | 0.78 / 0.9 = 0.87 N·m | 60 (1.4) |

- *Source:* [ATO 1.3](https://ato.com/1-nm-electromagnetic-power-off-brake), [ATO 8, listing 3](https://www.ato.com/8-nm-electromagnetic-power-off-brake), [SWB-05](https://www.omc-stepperonline.com/dc-electromagnetic-brake-24v-4-0nm-566oz-in-for-nema-34-stepper-motor-swb-05) (search index only), mayr B.8981.EN p. 15.
- *Type:* vendor claims, maker's specification, estimate. *Confidence:* high for ATO prices, medium for SWB-05, low for suitability.
- *Affects:* `joint/outside/PARTS.md`, `topics/PACKAGE.md`.

**3. Two shoulder joints per arm need the heavy unit.**
- *Value:* with the arm out sideways, shoulder roll carries the same 19.8 N·m. The arm motor at 14:1 holds 10.5 N·m for long and gives 17 at our own 20 A setting.
- *Cost:* −$88 to +$231 against eight heavy joints, before larger brakes.
- *Source:* [cheaper.md](cheaper.md#the-sums); `studies/package/spec.py` line 16.
- *Type:* estimate. *Confidence:* medium to high.
- *Affects:* `RECOMMENDATION.md`, `topics/ROBOTPACK.md`.

**4. A bare c1 fails at 9:1 on the wrist, but may fit near 25:1.**
- *Value:* 9:1 needs 7.8 A. The maker's uncooled figure is 5 A. Our simulation gives 3.4 A at 25.2 V in 40 °C air. By hand 20:1 needs 3.5 A and 25:1 needs 2.8 A.
- *Saving on four wrists:* $500 to $820 if it runs bare, $384 to $704 if it needs fans, less $20 to $80 for a 24 V converter.
- *Limit:* it saves money, little weight: the gear kit still has two stages. Stacking two 5:1 stages is unchecked.
- *Source:* `vendor/moteus/README.md` lines 21 and 22; `studies/package/heat.json`; [review](REVIEW.md#the-c1-at-the-wrist).
- *Type:* maker's specification, our simulation, estimate. *Confidence:* high that bare 9:1 fails, low for 25:1.
- *Affects:* `topics/PACKAGE.md`.

**5. Our own files disagree 16-fold on hours per joint.**
- *Value:* the cost study allows 26 minutes, the schedule 7 hours. At $45 an hour that is $469 or $7,560 for 24 joints. The maker of moteus needed 2 or 3 person-days for each early actuator, machining included.
- *Limit:* the schedule adds 120 hours for the first two geared joints. His figure is only a warning if we buy gear kits.
- *Source:* `architecture/prices.csv` row `minutes`; `studies/schedule/params.csv` rows `h_joint`, `h_arm`; [maker's post](https://blog-575.pages.dev/2019/11/15/moteus-servo-mk2/).
- *Type:* estimates; builder's report. *Confidence:* high for the mismatch.
- *Affects:* `ARCHITECTURE.md`, `topics/SCHEDULE.md`.

**6. Three parts can stop an order.**
- *Arm motor be8108:* no live source found. Old asking prices run from $145 to $180; we assumed $100.
- *5:1 gear stage:* out of stock in the maker's US shop, €32.03 and in stock in Europe.
- *Contactor GV241CAB:* one distributor calls it discontinued; another lists it as active, 50 in stock. Ask Sensata.
- *Source:* [prices.md](prices.md) findings 7 to 9; [REV Europe](https://revrobotics.eu/rev-21-2103/); [OnlineComponents](https://www.onlinecomponents.com/en/sensata-gigavac/gv241cab-57064364.html).
- *Type:* shop pages; be8108 from a search index. *Confidence:* medium to high.
- *Affects:* `topics/PACKAGE.md`, `topics/LEGRATIO.md`, `topics/SHORT.md`.

**7. The chips in the drives are unavailable, though finished boards seem to be on sale.**
- *Value:* DRV8353S: 0 in stock, 2,000 due 2027-10-28. STM32G474: 0, 52 weeks. Undated copies of the mjbots shop show 220 x1 and 137 n1.
- *Source:* [DigiKey UK](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV8353SRTAR/10448389); [prices.md](prices.md) findings 2 and 3. mjbots refused us again.
- *Type:* distributor's page; search index. *Confidence:* high for that distributor, low for board counts.
- *Affects:* `topics/SUPPLY.md`, `WHERE-CUSTOM.md`.

**8. On three open robots, everything except the actuators cost $800 to $3,061.**
- *Value:* 15 to 31% of parts. Scaled to our dearer joints: up to about $8,500, a guess.
- *Source:* parts tables of [AGILOped](https://arxiv.org/html/2509.09364v1), [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249v1), [Berkeley Humanoid](https://arxiv.org/html/2407.21781).
- *Type:* authors' tables. *Confidence:* high for them, low for us.
- *Affects:* `RECOMMENDATION.md` line 62.

**9. Expect loose wires and screws as well as broken gears.**
- *Value:* Berkeley Humanoid fell 38 times with two failures, from screws and glue. A nine-year iCub diary shows about five faults a year; 8 or 9 were electrical wires. No running hours.
- *Source:* Berkeley paper above; [iCub logbook](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_logbook).
- *Type:* authors' report, user log. *Confidence:* medium; low for the split by kind.
- *Affects:* `library/open/robots.md`.

## Contradictions with our pages (read again at 17:48)

| File, line | It says | Problem |
|---|---|---|
| `topics/PACKAGE.md` 28 | Shoulder brake about 14 N·m | Line 23 of the same page says the arm needs up to 21 |
| `topics/ROBOTPACK.md` 139, 181 | Choose 14 N·m; heavy parts at two shoulder pitch joints | True for the bent arm in front, not straight out or sideways |
| `OPEN-HARDWARE.md` 108 | A light arm joint must hold 3.2 N·m | The elbow holds about 8 to 9 |
| `RECOMMENDATION.md` 62 | Parts "roughly $19,000" | Older robot with eight finger joints; includes assembly time |
| `topics/SHORT.md` 180 | Fuse and contactor prices missing | Now known, except JJN-15 |

## What remains unknown

- mayr's price and delivery time.
- Live stock at mjbots, a source for the be8108, and the Theseus robot's linked [parts list](https://www.embirlab.com/trot), which we could not read.
- Closing time and stopping life of the cheap brakes.
- Total spending, spares and running hours of any open robot. The researcher's 24 searches found none.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| mayr price and delivery? | Largest gap | Owner asks for 8 size 80, 4 size 70, 12 size 60 | No basis | Over $330 each or 12 weeks | light, 1 |
| Do arm brakes hold straight out? | Finding 1 | Robot model, 1 kg, front and side | 14 N·m slips, 36 holds | 14 holds | light, 1 |
| Hours for one joint? | Multiplied by 24 | Log each step, build twice | 7 to 24 h | Second build over 16 h | hardware, 1 |
| Bare c1 at 25:1? | Finding 4 | Drive heat model, then bench | 2.8 A against 3.4 A | Current cut within 10 minutes | light, then hardware, 2 |

## What changed after review

**Fixed:** 12 heavy joints, not 8; frame allowance from $1,000, not $3,000; stronger contactor warning; "17 N·m peak" is our setting; heavier arm masses.

**Withdrawn (5):**
1. The bare c1 at 9:1.
2. "Other brake makers hide prices too."
3. The quote for 24 brakes of size 80.
4. The Teknic brake as yardstick, with its $6,408 gap.
5. The Robot of Theseus as "very close to our joint": older drives, 10 kg, no brakes mentioned.

**Objections rejected:**
- *mayr size 50 for arms, 60 for shoulders, 70 for legs:* the review used the package's arm figures, which are too low. Warm, size 70 also misses on a leg: 2.7 × 0.9 × 15 = 36.5, below 37.8 N·m.
- *Always deduct the fans from the wrist saving:* only if the c1 needs cooling.
- *iCub log uncheckable:* it opened this time. Our split by kind changed between readings.
