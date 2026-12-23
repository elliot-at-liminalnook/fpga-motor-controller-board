# On cost, open moteus drives and custom cards tie. Closed actuators are cheaper, but we do not recommend them

**With the same protection and the same cooling, a 24-joint robot costs about $19,200 with moteus drives and $19,400 with custom cards.** That is a tie. Custom gets slightly cheaper with volume, and would need roughly 900 robots to repay its extra engineering. Reasonable changes to two small assumptions move that to 340 robots, or to never.

**Where this stands now:** [Package](topics/PACKAGE.md) chose the working parts after this cost study: x1 on heavy joints, n1 on arms, 14:1 gears on paper. *Added on 2026-12-22:* an arm that holds about 1 kg out in front needs x1 and the heavy motor at its shoulder. **No 14:1 gear was found for sale, so the leg starts at 15:1** ([leg ratio](topics/LEGRATIO.md)). The totals here use r4.11 arms and lower gear ratios and were not rerun. *Corrected on 2026-12-22: the clamp resistor is now 1.0 Ω, not 1.5 Ω.* Fingers are open ([showdown](topics/SHOWDOWN.md)).

**Closed actuators are listed for cost only. The owner wants open designs.** They do give the clear saving. With low-priced units such as RobStride, sold with motor, gears and drive in one housing, the robot costs about $15,300–16,200. Their motors are cheap. Their electronics are not better, and we know of no way to stop one joint from outside. At CubeMars list prices the saving disappears.

**If every motor needs its own protection, custom wins by $560 to $1,000 per robot.** The project's custom cards do this and come to about $22,500, or $22,800 with the same fan. moteus with the same protection comes to about $23,300.

Nothing here has been built. The stop card and the reset leads are paper designs, and the recommendation depends on them.

## How to read the numbers

- Prices are USD, collected 2026-12-21. Every cost result is an **estimate**. Each price line has a low, likely and high value, a source and a date in [prices.csv](../../independent/commercial/architecture/prices.csv).
- Project numbers come from commit `b4a9646`, unless `e77d0b5` is named. "As costed" uses the Revision C card costs, because Revision E has no robot cost of its own.
- Currents are peak phase amperes. **Finger** joints need 0.28 N·m, 0.7 peak. **Arm** joints need 3.2, 9.6 peak. **Heavy** joints need 17.3, 34.6 peak, at 12 rad/s.
- The 24-joint robot has 8 of each. There are two 48-joint robots: 16 of each, and a "hands" mix of 24, 16 and 8.
- Totals include motors, gears, position and force sensors, brakes, wiring, main power switch, assembly time, 10% spares and 10% for shipping and handling. Every separate heavy drive, custom or bought, is charged the same $32 fan. Totals leave out battery, computer, structure and the safety assessment of the finished robot. That is why they are higher than the project's $9,913–11,591.

## 1. What the project's comparison really says

**The $158.41 adapter is not padding, and removing it only from the bought side is unfair.** We ran the project's own cost code at the pin and reproduced $9,912.85, $10,878.94 and $11,590.91.

| Block in the adapter | $ per motor | Also inside the custom card? |
|---|---:|---|
| Power entry: fuse, disconnect, transistors | 29.07 | Yes |
| Independent watcher: processor and small logic chip | 28.41 | Yes |
| Small supplies, current metering, bus | 27.63 | Yes |
| Trip comparators and three extra current sensors | 26.49 | Yes |
| Bulk capacitors | 15.56 | Yes |
| Position sensor circuits | 15.01 | Yes. moteus already has its own |
| Connectors and carrier | 9.28 | No |
| Brake driver, averaged over all joints | 6.95 | Yes |

The first version of our [claims audit](CLAIMS.md), since corrected, said that without the adapters "the bought drives cost $2,124 less per robot". That compares a trimmed bought robot with an untrimmed custom one.

**The $1,678 gap is really the price of the drives.** Strip the shared protection from both sides, and compare what remains per motor:

| Joint | Extra parts in the custom card | Bought drive |
|---|---:|---:|
| Finger | $60 | $69, moteus c1 |
| Arm | $61 | $165, moteus x1 |
| Heavy | $99 | $197, x1 with fan |

Three things tilt the project's table:

- **Arms are over-specified, but the cheaper drive is tight on voltage.** The current limits of a $94 moteus-r4.11, 12 A bare and 100 A peak, cover this arm. Its 44 V is an absolute maximum. That is only 1.8 V above our simulated clamp peak, and it fails the project's 50 V screen. If accepted, it saves about $490 on one robot and $620 each at 100, before spares and shipping. Our moteus totals use it.
- **The watcher was given the wrong pin.** It is meant to block the drive's gate signals, and the project's [interface note](../rev-c/BUYER-INTERFACE.md) is right that x1, c1 and n1 expose no such input. Their reset line is reachable and should do the same job (section 3).
- **Custom boards are charged for some costs but not others.** Charged: 95% yield, assembly and test time. Not charged: active cooling for the heavy custom card, although the bought x1 is charged a fan ([robot bill](../rev-c/ROBOT-BILL.md), line 54 at `e77d0b5`), engineering inside the robot price, respins, spares, emissions testing, firmware upkeep, support, shipping and tariffs. The boards have never been laid out, and $1,646 of the total is an allowance for small parts not yet listed.

## 2. Candidate robots

Cost of one robot at likely prices. **Joint stop** means each drive can be switched off on its own, without trusting its processor. Where a path exists, its lead is in the total. "Chance cheaper" is the share of 2,000 random price draws in which the option beat custom cards. It measures price uncertainty only, not whether the robot works.

| System | Joint stop? | 24 joints | 48 joints | 48, hands | Chance cheaper, 24 |
|---|---|---:|---:|---:|---:|
| Bus servos on fingers, RobStride elsewhere | **None known** | **$15,295** | $30,208 | $23,429 | over 99% |
| RobStride everywhere | **None known** | $16,238 | $32,136 | $26,343 | 98% |
| Bus servos on fingers, moteus elsewhere | 16 of 24 | $17,726 | $34,662 | $27,382 | over 99% |
| Bare ST B-G431B boards on fingers, moteus elsewhere | All, 8 soldered | $18,862 | $36,935 | $30,812 | 79% |
| **moteus everywhere** | All | **$19,153** | $37,453 | $31,589 | 68% |
| **Custom cards, same stop card and joint stops ("lean")** | All | **$19,380** | $37,026 | $31,802 | – |
| moteus, with x1 on the arms | All | $19,743 | $38,982 | $33,022 | 35% |
| Novanta Everest with certified torque-off on heavy joints, moteus elsewhere | All | $25,182 | $49,706 | $37,619 | 0% |
| Custom, protection on every motor | Yes | $22,758 | $43,508 | $38,434 | 0% |
| moteus, protection on every motor | Supply cut only | $23,320 | $44,981 | $39,781 | 0% |

Compare rows with the same protection. The first two rows have only the branch card, and custom at that level costs $19,191. Expect to pay more than the table shows, because most prices have more room to rise than fall. For the cheapest system, 90% of draws fall between $16,000 and $21,700.

**Joint stops change little.** They add about $330 to a moteus robot and $190 to a custom one, plus about $18,000 of one-off work on either.

**moteus against lean custom is a tie that turns with volume.** By the tenth robot, moteus wins 20% of draws with joint stops, or 42% if it needs no extra capacitors beside its drives. We charge $20 of them per loaded drive because the project does. Nobody has measured whether they are needed.

**RobStride 04 replaces the 03 on heavy joints.** The maker rates the 03 for only 13 N·m standing still, and the joint must hold 17.3. The 04 is rated 28.5 N·m and adds $290 per robot.

**Bare ST boards are not worth it.** They save about $290 per robot, add about $50,000 of firmware work, and need a soldered wire for the stop.

**Certified drives cost most.** Each Everest was priced at $798 in samples. No volume price was found.

## 3. The least hardware that closes the gap

**The gap:** as delivered, no moteus or RobStride drive has an outside stop that is independent of its processor. On moteus the wire is already there. **Holding the processor's reset pin low should turn off all six power transistors**, even if the program has frozen ([cut-off study](VETO.md)). It has not been tested on a board.

**The proposal is one card per supply branch, plus a reset lead to each moteus drive.** Seven cards serve 24 joints: one for eight fingers, two for four arms each, and four for two heavy joints each. The busiest branch drew 54 A with our first motors. **With the motors [Package](topics/PACKAGE.md) chose, two heavy joints can peak at 77 A on an empty battery, above this card's 60 A target** ([short circuits](topics/SHORT.md)). Raise the target, or do not let both joints peak together.

| Job | Parts | Reaction, from the datasheet | Source |
|---|---|---|---|
| Stop one drive | Isolated lead on its reset pin, about $10 | 0.04 ms, our simulation | [Smallest hardware](topics/MINCUSTOM.md) |
| Cut the branch | TPS48111-Q1 driver, four CSD19532Q5B transistors. **Unproven**, see below | 1 µs on command, 1.6 µs on a short | SLUSEE5E p. 10 |
| Hold the voltage down | TLV3202 comparator, UCC27517 driver, **1.0 Ω** resistor (was 1.5 Ω, see below) | 55 ns plus 13 ns. We allow 5 µs with filtering | TLV3202 p. 5, UCC27517 p. 1 |
| Notice a dead supervisor | SN74LVC1G123 timer that must be kept alive | 1 ms | p. 15 |
| Drop the brakes | Own brake switches, opened by the trip latch | 24 to 32 ms with the coil clamp we chose, 90 ms or more with a plain diode. The maker's 20 ms needs up to 1,200 V on the coil | [stop board](topics/STOPBOARD.md) |
| Decide | MSPM0G3507 processor reading the output sensors and bus | set by our firmware | not tested |

**The reset lead is the main stop, because a branch cut is slow and does not always work.** This is what a stuck full-torque fault does to the heavy example joint, with gravity helping it. **Ending torque does not stop the joint.** Once the motor lets go, the load falls freely until the brake grips. The last two columns show how far it turns in all.

| Stop | Torque ends after | Speed added | Travel from rest until the brake holds | Travel if already lowering at 6.25 rad/s |
|---|---:|---:|---:|---:|
| Reset lead, or the same input on a custom card | 1.04 ms | 0.3 rad/s | 3.3° | 43° |
| Everest certified input | 6.3 ms, plus detection | 1.6 rad/s | 8.8° | 59° |
| Branch cut with drain resistor | 8 ms | 2.1 rad/s | 11° | **Torque does not end** |
| Branch cut as the backup, 3 ms after a reset | 11 ms | 2.9 rad/s | 16° | **Torque does not end** |

**These distances assume a 20 ms brake and are too short.** With the 24 to 32 ms we now expect, the same calculation gives:

| Stop | From rest | Already lowering |
|---|---:|---:|
| Reset lead | 4.5 to 7.6° | 48 to 58° |
| Everest certified input | 11 to 15° | 64 to 76° |
| Branch cut with drain resistor | 13 to 18° | Torque does not end |
| Branch cut as the backup | 18 to 24° | Torque does not end |
| Torque simply lost | 3.6 to 6.3° | 45 to 54° |

Never fit only a plain diode across the brake coil. The brake then grips after 90 to 108 ms.

These are our calculations. All rows but Everest's include 1 ms to notice a dead supervisor. None includes the time to notice a bad drive. If the drive reports the fault itself, that is about 1 to 3 ms. If the watcher must find it alone, it is 9 to 65 ms ([protection](PROTECTION.md)), longer than any stop here, so faster noticing matters more than the choice of stop. With a 20 ms brake, simply losing torque costs about 2–4° from rest, or 40° if the joint was already lowering.

- **The brake sets the travel while lowering.** We assume the 28.8 N·m that one Mayr size 80 motor brake gives at this joint. [Protection](PROTECTION.md) assumes 37.8 N·m and gets 26° where we get 40°. Choose the brake for a joint that is already moving down. **More gearing helps:** the same 4 N·m motor brake at 14:1 gives 4 × 14 × 0.9 = 50.4 N·m by the same sum. That is above the 37.8 N·m Protection needs. **But do not count on it after a hard landing:** in our [landing test](topics/REVENEW.md) it caught the leg in 9 of 9 cases at 1.28 m/s and in only 1 of 9 at 1.4 m/s. Our totals already charge $60 for that brake, an estimate without a quote. It holds nothing if the gear breaks.
- **The cut must wait 3 ms after the reset.** Cut together, a stuck drive can push the rail over 200 V ([reset stop](topics/RESETSTOP.md)). The parts list has no part for this delay yet.
- **Lowering defeats the branch cut.** A heavy joint lowering its load fast returns enough power to keep the drive's gate driver awake, even with the resistor on. That starts at about 4.9 rad/s with the x1, and 3.6 with the most tolerant driver we read. At 12 rad/s the rail stays near 16 V and torque does not end. Above roughly 7.3 rad/s this can happen even without active braking.
- **The brakes need their own switch-off.** Mayr's brakes stay open on 8 V (B.8981.EN p. 15), so a supply stuck near 16 V may not release them.
- **The arm branch takes 15 ms** (12 with r4.11 drives), which adds up to 3.8 rad/s and 1.7°. That misses the 7–11 ms our [blind check](../../independent/commercial/replication/cutoff/COMPARE.md) chose as a limit. Those limits are ours, not an owner requirement.
- **Keep the cut anyway.** Reset cannot stop a drive with a shorted transistor or a failed gate driver. Without the drain resistor, a stalled finger could keep pushing for 157 ms after a cut.
- **Do not lower the drive's own current trip until you have measured where your board trips.** The driver chip on moteus can turn its transistors off without the processor, and one saved value sets the level. The maker's level is too high to help. At the lowest level, 173 of 200 simulated x1 machines and all 200 n1 machines could trip in harsh but healthy work ([current check](topics/CURRENTCHECK.md)). A tripped drive lets go of its load.

**Which drives have a joint stop:** all moteus boards, by plugging in a lead. The ST board needs a soldered wire and takes about 0.06 ms. Everest has a certified input. We found no RobStride schematic and did not check the bus servos, so those joints rely on the slower branch cut. **Check pin 2 with a meter first:** the maker's drawings for r4 and n1 call it ground, while the design files call it reset.

**The clamp has to be local and fast.** With two heavy joints braking and the battery path open, the rail passes 44 V in 0.24 ms. A contactor needs about 10 ms. In our simulation the clamp holds the peak at 42.2 V.

**That run used 1.5 Ω and an older motor that returns less energy.** With the motors we now choose, 1.5 Ω would let the voltage reach 44.4 V. **1.0 Ω, switching on at 40.8 V, holds 42.3 V** with every drive braking at its limit ([Package](topics/PACKAGE.md)). The stop times in the table above still use 1.5 Ω. By the same sum, a 1.0 Ω resistor drains the branch faster: 4.7 ms instead of 7.0. We did not rerun the rest. If the four heavy joints of a leg share one branch, 1.0 Ω is not enough: use 0.5 Ω or two branches ([newest check](topics/LATEST.md)).

**Cost and loss.** About $117 per card in parts, assembly and test ($64–223), or $34 per motor. The project's own cost code gives $124 for a similar card, and the robot totals use that higher figure plus the resistor. Standby is about 0.3 W per card, mostly our estimate. The four transistors and the current sensor lose 6.2 W at 60 A. Each energised brake takes 6.7 W and dominates standby.

**Choices to get right on paper first:**

- A reset lead can fail silently: unplugged, or with a dead part, it leaves the drive running. Test every lead at every start.
- The first parts list missed the input capacitors, output diodes, clamp diode and slow-start path. [Simulation](topics/MINCUSTOM.md) showed 105 V on a 100 V switch without them. They are now in the [parts list](../../independent/commercial/architecture/supervisor_bom.csv).
- **The branch switch is unproven.** *Added on 2026-12-22.* When it opens a short, its supply-side pins move faster than the 60 V/µs the chip allows (SLUSEE5E p. 7). A ceramic capacitor keeps the voltage at 48 to 54 V instead of 104, but does not cure the speed. A filter protects only the supply pin ([short circuits](topics/SHORT.md#the-branch-switch-may-damage-its-own-driver)). The fuse and the reset lead do not depend on this switch.
- The TPS48111 retries after an overcurrent unless it is set to latch off (p. 23–25). It must latch.
- Cutting a branch stops every drive on it. A reset lead stops one, so use the cut only when reset fails. For RobStride, separate cards for 16 loaded joints would add ten cards, about $1,170.

### A small board or modules?

**Modules can prove the idea, but should not be the final design.** A contactor, an ODrive clamp module, a Teensy and relays cost about $244 per branch. The cut takes about 10 ms instead of 1 µs. The clamp module was sold out, and its maker publishes no reaction time.

The card would be a two-layer board of roughly 32 cm² with wide copper for 60 A. It has no motor power stage or fast current measurement, but it still carries safety duty and needs real testing.

### What if the card itself fails?

A fault tree lists the combinations of failures that lead to harm. The rates are **our order-of-magnitude estimates**, not maker data, so use them to compare designs only.

| Failure | What happens | Answer |
|---|---|---|
| Cut transistor stuck on | Branch cannot be cut. The 1.0 Ω drain resistor would take about 1,430 W from a full battery | Open the main contactor. Fuse and thermal cut-out on the resistor |
| Supervisor stops | Timer lapses in 1 ms, drives reset, brakes drop, branch cuts 3 ms later | Safe, but a load needs its brake |
| Reset lead broken | That drive can still run | Test at every start. The branch cut is the backup |
| Supervisor runs but decides wrongly | Nothing cuts | Biggest remaining weakness. Test every start |
| Output sensor plausibly wrong | Nothing cuts | Compare with the drive's own sensor |
| Clamp fails open | Voltage can pass the drive limit | Fire it at every start and watch the voltage |
| False trip | Robot stops and brakes drop | Estimated 0.007 per robot-year, range 0.002–0.04. That counts broken parts only. Stops caused by wrong software decisions are not in it. The reset lead pays off only below about 0.6 false stops per branch in 500 hours ([fault tree](topics/FAULTTREE.md)). In a [simulated count](topics/WATCHER.md) ([code](../../independent/commercial/studies/watcher)) a simple watcher on an arm made 24 in 500 hours, and 4.5 with a calmer rule. A [better design](topics/GUARD.md) looks far lower but is not proven |

If a drive fails at some point in 10,000 hours of use, the chance that the card is already broken averages about 1 in 770 if it was never tested. Testing at every start cuts that to about 1 in 7,600, if the test finds 90% of faults. Adding the main contactor as a second cut helps by only about 23%, because wrong decisions dominate. A reset lead does not fix wrong decisions either.

## 4. When does custom win?

One-off cost at likely values is $42,500 for a bought system and $432,500 for custom, including three years of upkeep. Joint stops add $18,000 to each. The custom range is $391,000–906,000. The hours are our judgment, with no source, and are the softest numbers here.

Robots needed before custom cards repay their **extra** one-off cost against moteus, for 24 joints:

| Same on both sides | Custom saves per robot, at 100 | $25,000 extra, much of the time unpaid | $100,000 | $390,000, our likely value |
|---|---:|---:|---:|---:|
| Branch card | $369 | 69 | 270 | 1,100 |
| Branch card, no extra capacitors on moteus | –$18 | never | never | never |
| **Branch card and joint stops** | **$427** | **59** | **240** | **910** |
| The same, no extra capacitors on moteus | $40 | 560 | 2,300 | never |
| Branch card and joint stops, x1 on the arms | $1,172 | 22 | 86 | **340** |
| Protection on every motor | $856 | 30 | 120 | 460 |

"Never" means not within 5,000 robots at likely prices. The last row falls to 300 robots if the buyer must also pay to develop the per-motor adapter.

- **Against RobStride, custom never repays.** At CubeMars prices it repays in about 70–85 robots.
- **Against Everest on heavy joints, custom repays in about 60 robots**, or 16 at $100,000. Custom has no certified stop, so that comparison is not equal.

**What tips it to custom:** requiring more than 44 V on the arms, or protection on every motor. **What tips it to buying:** finding that moteus needs no extra capacitors.

The project's own table, with only the adapter price changed. It still uses x1 arms and a fan charged only to the bought side:

| Adapter per motor | Robots to repay $100,000 | To repay $300,000 |
|---:|---:|---:|
| $50 or less | never | never |
| $75 | 382 | 1,141 |
| $100 | 141 | 422 |
| $158.41 | 57 | 171 |

With r4.11 arms, 57 becomes 88. With equal cooling as well, it becomes 120.

**The custom case against RobStride returns if you can buy equally cheap bare motors.** If RobStride's motors could be bought for $60 less without the drive, custom would be about $950 cheaper per robot and would repay itself after about 370. A 32% cut across the assumed motor prices gives a tie.

**What custom buys besides money:** a stop input designed in rather than a lead on a debug connector, reactions to a force sensor without a bus delay, matched timing between joints, one connector set, and control over supply and firmware life. Stopping one joint alone is still a gap for RobStride. For moteus it closes if the reset lead passes a bench test. No Revision A–E result shows that the others change a task.

**What moves the answer most:** custom card cost when compared with moteus ($2,292 swing), and heavy motor price ($3,696) and output brake price ($3,080) when compared with RobStride.

## 5. Recommendation by joint

Open choices come first. **Closed parts are listed for cost only.**

| Joint | First choice, open | Closed, for cost only | Weakest assumption behind the first choice |
|---|---|---|---|
| Finger, light grasping | **Undecided.** moteus c1, $69, is the open choice | Bus servo with a force sensor. For the full 0.70 N·m job: HLS3915M first (about $650 for a 16-joint hand), then STS3215 7.4 V ($320) or XM430-W350 ($5,040) ([servo study](topics/MULTIAXIS.md)). XL330 only for [light touch](topics/FINGERS.md) | The c1's current noise is unmeasured |
| Finger, fast contact | **Undecided.** moteus c1 | RobStride 00, but it weighs 310 g | That a sensor over the bus reacts quickly enough |
| Arm | moteus n1 with fan and reset lead, geared 14:1. **Before an n1 runs at this voltage, use `moteus_tool` to update it to firmware 1.1 or newer.** Older firmware switched its transistors too hard, and the maker saw damage mostly at 36 V and up ([evidence](EVIDENCE-DRIVES.md)). x1 also works, and the shoulder needs it with an M8325s if the arm holds about 1 kg out in front ([Package](topics/PACKAGE.md)). r4.11, $94, only with the 1.0 Ω clamp and only if it can never fail: the r4.11's limit is 44 V, and the backup diodes hold 52.9 V | RobStride 02, $145, 7 N·m rated, 17 peak. No known joint stop, and we have not run it | The cost: our totals use the r4.11. With x1 on the arms a robot costs about $590 more |
| Heavy, full project speed | moteus x1 with fan and reset lead. We sized it at 14:1. **Start at 15:1**, because no 14:1 gear was found, and go to 12:1 only after two motor measurements ([leg ratio](topics/LEGRATIO.md)). 8.5:1 is enough for the drive's heat, but not for the motor | RobStride 04 | Motor heat and lost torque, neither measured. For the drive at 8:1, the project's model cuts a 60 A, 200 ms burst to 49 A. [Our later study](topics/THERMAL.md) passes it in the expected case |
| Heavy, slower | The same x1 | RobStride 04, $255, 28.5 N·m standing, 120 peak. No known joint stop | For the RobStride: battery voltage. Unloaded speed scales to about 109 rpm on an empty nine-cell battery, and the project asks for 115 rpm |
| Heavy, over people | No open choice is certified. x1 with reset lead, stop card and a brake is the open attempt | Certified torque-off drive **and** a brake | That a certified drive makes a safe joint. The brake and robot still need assessment |

All six rows assume the stop card, output position sensors, and a brake wherever a load can fall. The cheapest table entries use RobStride 04 at every heavy joint, so they apply only if the slower speed or a battery of 12 or more cells is acceptable.

**Next step, if the owner ever allows bench work:** test the reset lead on one moteus drive with a frozen program, because the moteus rows depend on it. Agree how far a joint may move after a drive freezes, and check this card against that number.

## What this does not cover

- No hardware, circuit simulation of the card, layout, heat test or emissions test. The simulation is a capacitor, a resistor and a delay.
- Capacitors inside bought drives are partly assumed: 1.2 mF beside each loaded drive, following the project's adapter.
- The 5.4 V level at which torque ends is from the DRV832x datasheet, p. 17, fitted on the c1. The DRV8353 on x1 and r4.11 stops at 8.0 V (p. 15), so a heavy branch would take 6.6 ms, not 8. We use the slower figure. RobStride's level is unknown.
- The card needs its own view of each output sensor. That lead, about $8 per joint, is missing from every total.
- Lead and stop-input prices are estimates. The $5 for a custom card's stop input is our judgment.
- Several prices came from search listings, because the shops blocked automated reading. They are marked in the price file. The euro rate of 1.17 is assumed.
- No quote was found for a 30 N·m brake at the joint output. The $350 is the project's guess.
- The [blind cost study](../../independent/commercial/replication/cost/COMPARE.md) agrees on the main result, but reuses the project's card prices. Its similar one-off cost is two guesses that happen to match, not a confirmation.

## Reproduce

From `independent/commercial`:

```
bin/light python3 -B architecture/audit.py
bin/light python3 -B architecture/supervisor.py
bin/light python3 -B architecture/model.py
bin/light python3 -B -m unittest tests.test_architecture
```

Results are in [audit.json](../../independent/commercial/architecture/audit.json), [model.json](../../independent/commercial/architecture/model.json) and [supervisor.json](../../independent/commercial/architecture/supervisor.json). Downloaded datasheets are listed with hashes in [receipts.json](../../independent/commercial/architecture/receipts.json). Corrected 2026-12-22 after two blind re-checks, and again 2026-12-22 04:34 UTC to add faults while lowering and the delayed cut. Corrected 2026-12-23 after a reader's review: slower brake, 77 A branch, 1.0 Ω resistor power, the current-trip advice and the n1 firmware warning. The slower-brake distances come from `supervisor.fall` with `brake_s` at 0.024 and 0.032. They are not in supervisor.json.
