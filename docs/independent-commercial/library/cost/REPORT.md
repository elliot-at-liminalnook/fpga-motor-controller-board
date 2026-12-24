# What the whole robot costs: about $17,000 to $21,000 in parts we can name, and it is not complete

2026-12-23, corrected the same evening. Reading and hand sums; project figures are estimates or our simulation. Nothing was built. Three reviewers voted on each change ([count](SECOND.md)). Details: [prices](prices.md), [comparison](compare.md), [cheaper choices](cheaper.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, use this page.

## The answer

| 24 joints: 12 heavy (8 leg, 4 shoulder), 12 light | Low | High |
|---|---:|---:|
| Drives, fans, motors, gears, sensors, contactor, fuses, cells ([prices](prices.md#the-sums-by-hand), redone for 12 heavy) | $11,417 | $12,595 |
| Brakes, **a placeholder**: 24 × $38.91, or 12 × $132.87 + 12 × $129.99 | $934 | $3,154 |
| Wiring $1,034, mounts $360, extra capacitors $480 (our guesses) | $1,874 | $1,874 |
| 10% spares, then 10% shipping | ×1.21 | ×1.21 |
| **Sum** | **$17,200** | **$21,300** |

- **Neither end is a limit.** No brake priced here is shown to suit, and mayr's has no public price.
- **Left out:** stop boards, force sensors, frame, battery assembly, computer, tax, tools, your hours.
- **Buying moteus drives survives.** Nothing here favours a custom drive.

## What it changes in our design

These seven stand after the vote:

1. **Replace the 14 N·m shoulder and 7 N·m elbow brakes** with mayr size 80 and size 60 (finding 1).
2. **Fit x1 and M8325s at shoulder pitch and roll, four joints in all.** Recheck fuse and clamp (finding 3).
3. **Plan no long level hold of 1 kg on the light elbow.** Short lifts are fine (finding 3).
4. **Ask mayr for prices of sizes 40 to 90, both types,** one piece and a robot set. Only the owner can send this.
5. **Do not fit the cheap brakes yet** (finding 2).
6. **Log the hours of the first joint** (finding 5).
7. **Mark three order risks:** gear stage, arm motor, contactor (finding 6).

## Findings

**1. The planned arm brakes are too weak with the arm straight out.**
- *Value:* holding 1 kg needs 20 to 23 N·m at the shoulder and 8 to 9 at the elbow. The package gives 14 and 7.
- *Why missed:* the robot study bent the elbow, where the load is 12.5 N·m.
- *Fix:* size 80 (type 8981) gives 4 × 15 = 60 N·m, or 42 above 100 °C. Size 70 holds, but stops a falling arm in 44 to 67°, against 27 to 42° (hand sums).
- *Source:* [cheaper.md](cheaper.md#the-sums); votes [2](SECOND-2.md) and [3](SECOND-3.md); `topics/PACKAGE.md` 23, 28; `topics/ROBOTPACK.md` 139. The bent pose is in `studies/robotpack/runs.py` lines 73 and 278, `arms(-.45, -1.5)`: elbow at 1.5 rad.
- *Type:* estimate. *Confidence:* high that 14 is too low, medium for the load.
- *Affects:* `topics/PACKAGE.md`, `topics/ROBOTPACK.md`.

**2. Brakes have public prices; mayr's does not.**
- *Value:* ATO 1.3 N·m $129.99; ATO 3 N·m $132.87. StepperOnline SWB-05, 4 N·m, $38.91, unconfirmed.
- *Not shown to suit:* ATO prints a 2,000 rpm limit and closing "50 m/s" and "60 m/s", probably milliseconds. We plan on 24 to 32 ms. A heavy joint's motor reaches 1,719 rpm, or 2,578 at 1.5 times job speed.
- *Size, for holding 1.3 times the load.* mayr takes off 10% above 60 °C, 20% above 80 °C and 30% above 100 °C. How warm a brake gets beside a hot motor is unknown.

| Joint | Needed at the motor, 15:1 | With 10% off | With 30% off | mayr size, type 8981 |
|---|---:|---:|---:|---|
| Shoulder: 23.2 × 1.3 | 2.01 N·m | 2.2 | 2.9 | 80 (4 N·m); 70 (2.7) fails when hot |
| Elbow: 9.2 × 1.3 | 0.80 | 0.89 | 1.1 | 60 (1.4) |

- *Legs:* 80 or 90 at hip roll is undecided. Size 80 is 4 N·m in type 8981 and 5.5 in 8982.
- *Source:* [ATO 1.3](https://ato.com/1-nm-electromagnetic-power-off-brake), [ATO 3](https://www.ato.com/3-nm-electromagnetic-power-off-brake), [SWB-05](https://www.omc-stepperonline.com/dc-electromagnetic-brake-24v-4-0nm-566oz-in-for-nema-34-stepper-motor-swb-05) (search index only), mayr B.8981.EN and B.8982.EN p. 15.
- *Type:* vendor claims, maker's specification, estimate. *Confidence:* high for ATO prices and mayr torques, low for the SWB-05.
- *Affects:* `joint/outside/PARTS.md`, `topics/PACKAGE.md`.

**3. Two shoulder joints per arm need the heavy unit, and the light elbow has a limit.**
- *Value:* the arm held out sideways needs 18 A from the light motor even with an empty hand. The elbow needs 10.7 A to hold 1 kg level. With its fan the n1 holds about 8 A still and 9.6 A turning, in 40 °C air.
- *Cost:* −$88 to +$231 against eight heavy joints, before larger brakes. Two more large fuses may add about $73 to $117, not in the sum.
- *Source:* [drive heat](../followup/drive-heat-again.md); [review](REVIEW.md#wrong-robot); [vote 1](SECOND-1.md).
- *Type:* estimate from our simulation. *Confidence:* medium to high.
- *Affects:* `RECOMMENDATION.md` 69, `topics/ROBOTPACK.md` 181, `topics/PACKAGE.md` 23, 24.

**4. A bare moteus c1 does not fit the wrist.** Nothing changes: the plan has an n1 there.
- *Value:* 9:1 needs 7.8 A; the maker's uncooled figure is 5 A. 25:1 needs at least 2.8 A; with our 5 A limit a bare c1 holds 2.5 A in 40 °C air.
- *Source:* `vendor/moteus/README.md` 21, 22; [drive heat](../followup/drive-heat-again.md).
- *Type:* maker's specification, estimate. *Confidence:* high for 9:1, medium for 25:1.
- *Affects:* [cheaper.md](cheaper.md) only.

**5. Our own files disagree 16-fold on hours per joint.**
- *Value:* the cost study allows 26 minutes, the schedule 7 hours. At $45 an hour that is $469 or $7,560 for 24 joints.
- *Outside:* the maker of moteus needed 2 or 3 person-days of manufacturing time for each first-version actuator ([maker's post](https://blog-575.pages.dev/2019/11/15/moteus-servo-mk2/)). In a [comment](https://hackaday.io/project/167845/discussion-139393) he calls that design very labour intensive and mentions the cost of machining. We may buy gear kits instead.
- *Source:* `architecture/prices.csv` row `minutes`; `studies/schedule/params.csv` row `h_joint`.
- *Type:* estimates; builder's report. *Confidence:* high for the mismatch.
- *Affects:* `ARCHITECTURE.md`, `topics/SCHEDULE.md`, `topics/BENCHDAY.md`.

**6. Three parts can stop an order.**
- *5:1 gear stage:* out of stock in the maker's US shop, €32.03 and in stock in Europe.
- *Arm motor be8108:* no live source found. Old asking prices run from $145 to $180; we assumed $100.
- *Contactor GV241CAB:* one distributor says it "is no longer being manufactured", with 25 left. Another lists it as active, 50 in stock. Ask Sensata.
- *Perhaps a fourth:* one search copy of ODrive's US shop marks the M8325s "Sold out"; others do not.
- *Source:* [prices.md](prices.md) findings 4 and 7 to 9; [REV Europe](https://revrobotics.eu/rev-21-2103/); [OnlineComponents](https://www.onlinecomponents.com/en/sensata-gigavac/gv241cab-57064364.html).
- *Type:* shop pages; both motors from a search index. *Confidence:* medium to high, low for the M8325s.
- *Affects:* `topics/PACKAGE.md`, `topics/SHORT.md`.

**Findings 7 to 9 fell as changes in the vote. The facts remain:**

**7. One distributor has none of the drives' chips.** DRV8353S: 0, with 2,000 due 2027-10-28. STM32G474: 0, 52 weeks. `topics/SUPPLY.md` already covers this. *Source:* [DigiKey UK](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV8353SRTAR/10448389), [prices.md](prices.md) finding 3. *Confidence:* high for that shop only.

**8. On three open robots, everything except the actuators cost $800 to $3,061 at US prices,** 15 to 31% of parts. AGILOped's $930 leaves out an optional computer of $200 to $2,000. Berkeley Humanoid Lite falls from $800 to $543 at its China prices. Scaling this to our robot has no basis. *Source:* authors' tables: [AGILOped](https://arxiv.org/html/2509.09364v1), [Lite](https://arxiv.org/html/2504.17249v1), [Berkeley Humanoid](https://arxiv.org/html/2407.21781). *Confidence:* high for them.

**9. Wires and screws are common faults.** Berkeley Humanoid fell 38 times with two failures, from screws and glue. A nine-year [iCub diary](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_logbook) shows roughly five or six faults a year, wires among them, without running hours. *Confidence:* medium; our counts by kind differ between readings.

## Contradictions with our pages

| File, line | It says | Problem |
|---|---|---|
| `topics/PACKAGE.md` 28 | Shoulder brake about 14 N·m | Line 23 says up to 21 is needed |
| `topics/ROBOTPACK.md` 139, 181 | 14 N·m; heavy parts at two shoulder pitch joints | True for the bent arm in front only |
| `OPEN-HARDWARE.md` 108 | A light arm joint must hold 3.2 N·m | The elbow holds about 8 to 9 |
| `RECOMMENDATION.md` 62 | Parts "roughly $19,000" | Older robot with eight finger joints; includes assembly time |
| `topics/SHORT.md` 180 | Fuse and contactor prices missing | Now known, except JJN-15 |

## What remains unknown

- mayr's price and delivery time; closing time and stopping life of the cheap brakes.
- Whether real part masses overload the knees.
- Live stock at mjbots and ODrive's US shop.
- Total spending, spares and running hours of any open robot: 24 searches found none.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| mayr price and delivery? | Largest gap | Owner asks, as change 4 | No basis | Over $330 each or 12 weeks | light, 1 |
| Do arm brakes hold and stop straight out? | Finding 1 | Robot model, 1 kg, front and side, sizes 70 and 80, warm | 14 N·m slips; 80 stops in 27 to 42° | 14 holds | light, 1 |
| Hours for one joint? | Multiplied by 24 | Log each step, build twice | 7 to 24 h | Second build over 16 h | hardware, 1 |

## What changed after review

- **Fell in the vote:** the quote list of 8 size 80, 4 size 70 and 12 size 60; "or forbid lifting 1 kg sideways", because the empty arm is already too much; the bare c1 near 25:1 and its savings; findings 7 to 9 as changes.
- **Withdrawn earlier:** the bare c1 at 9:1; "other brake makers hide prices too"; 24 brakes of size 80; the Teknic brake as yardstick; the Robot of Theseus as "very close to our joint".

## Corrected after the citation audit

Each point was checked again at its source.

- **Brake heat loss:** three steps, not one. The audit's shoulder size 70 was not used; the vote chose size 80.
- **Maker's labour figure:** the post does not say machining is included.
- **Other robots' costs:** US prices and the optional computer are now stated.
- **Bent elbow:** cited to `runs.py`. The audit said line 74; the pose is on line 73.
- **ATO 3 N·m page** cited directly.
- **SOURCES.md:** the mayr product page is type 8982; Berkeley Lite's China prices added; ROBOTPACK row reworded.
- **Confidential sheets:** a word search of this folder found none cited.
