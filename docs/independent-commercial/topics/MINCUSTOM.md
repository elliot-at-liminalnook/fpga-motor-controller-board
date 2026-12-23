# Most of the protection gap closes with a plug-in lead and small watcher boards

**On paper, a bought moteus drive can be stopped without trusting its processor.** That takes a reset lead on each drive, a position-sensor lead from each joint, and a watcher board. With a voltage clamp added, this removes about 62 of 100 points on our own list of protection risks, for about $51,000 of one-off work. Revision E as costed removes about 79 points for about $371,000.

**Corrected on 2026-12-23: the watcher here is too small and too cheap.** We assumed one for eight joints. The [full design](STOPBOARD.md) adds brake, health and stop wires, and then this processor has too few pins even for two joints. It needs one logic board for at most four joints, and about 607 hours for both stop boards. So the hours, costs and points per dollar below are too kind to every option, most of all to A. We have not rerun the scores. Plan with STOPBOARD's figures.

**This is worth it only if the watcher rarely stops a healthy joint.** A *branch* is one supply cable that feeds a few drives. A *false stop* is the watcher cutting torque when nothing is wrong, which can drop a load. With reset leads the plan pays off below about 0.6 false stops per branch in 500 hours. With option B alone, a card that cuts the whole branch, the limit is 0.2 ([fault tree](FAULTTREE.md)). A simple watcher misses that by far on an arm: 24 false drops per 500 hours in a [simulated count](WATCHER.md) ([code](../../../independent/commercial/studies/watcher)), and 4.5 with a calmer rule. A [design with checks inside the drive](GUARD.md) took no torque from 1,400 simulated arms, which is not yet proof. Those arms had older motors. On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](FALSESTOP.md). So it is open. *Corrected on 2026-12-22.* The fault tree ranks options differently because it counts events per robot, while this report scores risks on a list.

**Copying and changing the moteus board is not worth its cost.** It does limit a hard short better than any setting can.

**What favors Revision E:** it removes the most risk in 84% of our trials for a 24-joint robot. On a single joint, once the risk of new firmware is counted, the result splits. At our likely values A + B scores higher, 73 points against 64, but Revision E still scores highest in 62% of trials.

These points cover protection only. They say nothing about control quality, torque, heat or tasks. All costs, hours and points are **estimates**. Circuits are **our simulation**. Ratings are **documented by the part maker**. Nothing has been built or measured. [VETO.md](../VETO.md) found the same reset path separately.

## The three designs

| | A. Watcher and leads | B. Branch card | C. Changed moteus x1 |
|---|---|---|---|
| Motor current on it | None | Yes, up to 100 A | Yes |
| What it does | Holds a drive's processor in reset | Cuts one supply branch, absorbs returned energy, feeds brakes | Adds a stop input, a faster and more exact current trip than the stock one, and finer sensing |
| Boards for 24 joints | 3 watchers, 48 leads | 7, plus 24 sensor leads | 16, plus watchers |
| Cost each at 5 / 50 / 500 | $283 / $146 / $114 for one watcher and its 16 leads | $265 / $155 / $110 | $278 / $157 / $112 |
| First engineering | 260 h (120–600) | 350 h (150–900) | 1,340 h (620–3,100), including watchers and clamp |

The **clamp** is a separate small board that burns returned motor energy in a resistor. It costs $140 / $68 / $46, and A needs it. B already contains one. For comparison, a bought x1 costs $155–175 and the Revision E heavy-joint card is costed at $274 in a set of eight.

## A. Watcher and leads

```
output angle chip ──> sensor lead ──┐
three CAN buses ────────────────────┴─> watcher ──> 1 ms timer ──> latch ──> lamp feed ──> lamp ──┐
                                                                                                  │ light only
drive debug plug:  pin 6 (3.3 V) ──> light sensor ──> buffer ──> 150 Ω ──> pin 2 (reset)  <───────┘
                   pin 4 (ground)
```

**How it stops a drive.** Light means "permission to run". Without it, a buffer pulls the reset pin low and the processor lets go of its pins (ST RM0440 p. 348). The gate driver, the chip that switches the power transistors, has 100 kΩ resistors that pull its inputs low (TI SLVSDY6A p. 12). That turns off all six transistors (p. 30).

**How it sees.** The output angle chip can send its angle as a pulse on its own pin, 1,000 times a second (MPS MA600 p. 7 and 36), while the drive reads it over other pins. The watcher also hears commands on up to three buses. We have not checked that a ready-made sensor board exposes that pin, or that everything fits the watcher's 48-pin processor.

**Check pin 2 with a meter first.** The schematics of all five boards we checked (c1, n1, x1, r5, r4.11) put reset there. The maker's drawings for **n1 and r4 label the same pin ground**. If a delivered board matches the drawing, this lead does nothing. Treat n1 and r4 as unconfirmed.

| Check | By hand | Simulated |
|---|---:|---:|
| Command to transistor inputs off | 44.0 µs | 44.2 µs |
| Same, with slow parts | 90.3 µs | 90.4 µs |
| 60 A motor current empties into the supply, 470 µF | 34 µs | 33 µs |
| Supply peak while that happens | 40.2 V | 39.9 V |

**Noticing the fault takes far longer than stopping it.** Healthy heavy joints in the team's [fault study](../../../independent/commercial/studies/faults/nuisance.json) strayed up to 1.4 rad/s from the commanded speed, so its watcher waits for 1.9. A 60 A runaway on a level joint needs 11 ms to get there. Sensing adds about 4 ms. We therefore use **15 ms, a hand calculation**, for every case. That is the *watcher alone* case. If the drive reports its own fault, noticing takes about 1 to 3 ms. Our simulated watcher alone took 9 to 65 ms ([Protection](../PROTECTION.md)). With gravity helping the fault it is 11 ms, and with gravity opposing it 26 ms. Our first version assumed 2 ms, which would also have stopped healthy joints.

Speed gained from rest by the heavy joint, with gravity helping the fault:

| Way to stop | Speed gained, 15 ms to notice | If 2 ms were possible |
|---|---:|---:|
| Reset lead, or stop input inside a changed drive | 3.9 rad/s | 0.54 |
| Certified torque-off drive, 6.3 ms | 5.5 | 2.2 |
| Branch cut and drain, 8 ms | 6.0 | 2.6 |
| Main contactor (a large relay) alone, 42 ms | 14.8 | 11.4 |

**A supply cut may not stop a joint that is lowering its load.** The falling joint drives the motor, which keeps the drive awake: from about 4.9 rad/s on an x1, even with a drain resistor. The last two rows do not apply then. The reset lead still works, but the joint falls until its brake holds ([ARCHITECTURE.md](../ARCHITECTURE.md)).

**The clamp still matters.** In the project's turning-motor example, 125 mJ returns to the supply after switch-off. By hand calculation that lifts 37.4 V to 63 V with 100 µF, past the 54 V limit, but only to 44 V with 470 µF.

**What goes wrong.** We simulated seven broken parts. Six defeat the joint's own stop:

| Broken part | Stop this joint | Remove the lamp feed shared by eight joints |
|---|---|---|
| Lamp wire cut, or watcher dead | Off | Off |
| Lamp switch shorted, or its return wire touching ground | **Can run** | Off |
| Lead unplugged, its 3.3 V lost, light sensor shorted, or buffer open | **Can run** | **Can run** |

So the watcher must switch off the shared feed if a joint keeps moving. The start-up test must try both routes on every joint. A fault that appears during running stays hidden until the next start.

**If you also cut the supply, do it 3 ms after the reset.** Cut together, a stuck drive can push the supply over 200 V ([RESETSTOP.md](RESETSTOP.md)).

**What it leaves open.** Reset cannot stop a shorted transistor or a failed driver chip. It loses the drive's running state, including which motor turn it is on. A processor option can disable the reset pin (RM0440 p. 271); we found no code that sets it. It is not a certified safety function, and the arm still needs brakes.

## B. Branch card

This builds on the card in [ARCHITECTURE.md](../ARCHITECTURE.md). **Simulation found three parts missing from that card's list.**

| Case | Result | Why it matters |
|---|---|---|
| Short circuit, as now designed, 100 A trip | 216 A peak, off 2.6 µs after the fault (by hand 220 A) | Shared by four transistors rated 400 A pulsed each |
| No input capacitors | Input rises until something breaks down | Passes the switch driver's 100 V pin limit |
| No output diode | Output swings negative until something breaks down | Passes the driver's −30 V pin limit |
| No diode across the clamp resistor | Clamp transistor breaks down 11,000 times a second | 8.5 W of extra heat, and no rating for repeated breakdown |
| Connect directly to 2.4 mF of empty capacitors | 808 A, about 202 A per transistor if shared evenly | Lasts longer than the 100 µs their pulse rating covers. Also strains connectors |
| Same, through 15 Ω | 2.5 A, 95% charged in 108 ms | |
| Clamp absorbs 500 W | Holds 42.1 V (by hand 42.1 V) | Limit 54 V |

The breakdown voltage itself is an input to our model, so we quote no peak. The energy, 15–17 mJ, is inside one transistor's 274 mJ single-pulse rating. The driver's pin limits are what make the parts necessary (TI SLUSEE5E p. 7).

**Stuck parts, by hand calculation:**
- Clamp switch shorted: 25 A flows, **below the 100 A trip**. The clamp needs its own current check.
- Main switch shorted while the clamp is on: 953 W until the contactor opens. The contactor must stay.

**What it leaves open.** One fault stops every drive on the branch. It does not stop motor drag from a shorted transistor.

## C. Changed moteus x1

The change adds a stop input ahead of the gate driver, 1 mΩ sensors and fast comparators. **Settings recover the finer sensing, but only part of the short-circuit protection.**

| Need | Shipped x1 | Changing settings | Changing the board |
|---|---:|---:|---:|
| Smallest current step | 81 mA | 40 mA at gain 40, range ±70 A | 40 mA, or 8 mA with a second ±14 A range |
| Trip level, hot transistor | 284–443 A | 81–126 A at 200 mV | 90 A |
| **Peak in a hard short, 1 µH**, hot | 517–676 A | 315–360 A, or 189–234 A with the 1 µs filter | **168 A** |
| Same, cold | 700–960 A | 367–441 A, or 241–315 A with the 1 µs filter | **168 A** |

The driver's filter lets current climb long after the trip level is passed. The x1 transistor is rated 1,453 A pulsed, so the higher peaks are not shown to destroy it. The low settings may trip falsely in hard work ([current check](CURRENTCHECK.md)), so measure where the board trips first. This trip works without the processor. **So the bought drive already has a fast current trip. The changed board has a tighter one.** [RESETSTOP.md](RESETSTOP.md) covers the setting, and [PROTECTION.md](../PROTECTION.md) shows where it acts too late: on fingers and arms. Current steps are calculated, not measured noise.

**The case against C is cost and time, not performance.** You would own a power board, its respins and its firmware upkeep.

## May we copy the moteus boards?

**Yes, under Apache 2.0, but not with the names.** This is our reading, not legal advice.

- **Licence.** `README.md:62-66` covers every file "unless otherwise noted". The top schematic of each board carries an Apache note. The layout files do not, and on c1 and x1 neither do the lower sheets.
- **Your duties.** Keep the licence and notices, and state what you changed.
- **Third-party symbols.** The n1 and r4.11 files contain symbols marked "all rights reserved". We found none in c1, x1 or r5, but those contain symbols from SnapEDA. Its terms allow a finished board under any licence, with credit. Sharing the symbol files themselves is limited ([OPEN-HARDWARE.md](../OPEN-HARDWARE.md)). Start from x1, c1 or r5.
- **Names.** The [policy](https://mjbots.com/trademark-policy) (read 2026-12-21) requires written permission to sell hardware as "mjbots" or "moteus". The x1 layout prints "moteus-x1", so remove it.

## Score

Points measure risk removed beyond a drive with only a main contactor and fuses. Eight protection hazards share 100 points, using **our judgment**. An engineering month is 160 hours and includes one year of upkeep for every option. Program cost covers ten 24-joint robots.

| Option | Points | One-off | Added per robot | Points per $1,000 | Points per month |
|---|---:|---:|---:|---:|---:|
| A | 48 | $36,000 | $989 | **1.05** | **24** |
| **A + clamp** | **62** | **$51,000** | **$1,468** | **0.95** | **23** |
| B | 63 | $49,000 | $1,742 | 0.95 | 24 |
| A + B | 73 | $71,000 | $1,883 | 0.81 | 19 |
| C + watchers + clamp | 64 | $186,000 | $1,542 | 0.32 | 6.6 |
| Revision E as costed | **79** | $371,000 | $3,838 | 0.19 | 4.0 |

The first four rows gained 2.5 points on 2026-12-22. We had given them nothing for fast overcurrent, although the stock drive's trip can be lowered. We now give them half credit, against 70% for C and 80% for Revision E. That share is our judgment.

With three years of upkeep, A + clamp costs $67,000, A + B $95,000 and Revision E $431,000.

**The table counts risk removed, not risk added.** A new power stage with new firmware can cause runaways, and a watcher can stop a healthy joint and drop its load. The team's [fault tree](FAULTTREE.md) estimates both. Putting its figures into our first hazard gives:

| Count | A + clamp | B | A + B | Revision E | Revision E best in |
|---|---:|---:|---:|---:|---:|
| Risk removed only | 62 | 63 | 73 | 79 | 84% of trials |
| 24 joints, runaways it causes included | 66 | 71 | 76 | 79 | 80% |
| 24 joints, dropped loads also included | 53 | 40 | 64 | 67 | 82% |
| 1 joint, runaways it causes included | 63 | 68 | **73** | 64 | 62% |
| 1 joint, dropped loads also included | 51 | 56 | **62** | 52 | 62% |

- **We recommend A + clamp first.** A alone leaves returned energy uncovered.
- **Then add B** if a hard short or failed transistor is a real concern, **but B is not proven for a hard short.** In a later simulation its driver chip's pins moved faster than the 60 V/µs the data sheet allows ([newest check](LATEST.md)). Rely on the fuse until that is solved. It buys about 10 more points for about $24,000. Used without A, it drops more loads.
- **Going from A + B to Revision E** buys about 6 points for about $320,000. About 4 of those come from two rows we judged ourselves: fast overcurrent and local force limits.
- **Faster detection helps everything.** A + clamp scores 68 at 2 ms, 64 at 10 ms and 55 at 50 ms.
- **How firm is this?** In 4,000 random trials, C and Revision E together had the best value in under 0.1%. The order among A, A + clamp and B is not firm. The same judgment set every range, so this does not prove the scores right.

## Tests needed, starting from nothing

The kit for the first three tests in [MEASURE.md](../MEASURE.md) costs about $1,023, or $1,168 for all five. It covers tests 1–3 here with about $25 of lead parts (estimate). Tests 1 and 2 need no motor. Buy an oscilloscope that takes at least 1 million readings a second.

| Test | Pass |
|---|---|
| 1. Unpowered, meter from pin 2 to pin 4 | Not a short |
| 2. Hold reset with the output switching and no motor | All six transistor gates low within 100 µs |
| 3. Freeze the program, spin the motor at 12 V, remove the light | Current gone within 1 ms, supply below 30 V |
| 4. Break each lead part in turn, and hold the lamp on | The start-up test refuses every time |
| 5. Run near a switching motor for hours | No false resets |
| 6. B only: short circuit and stuck clamp, by someone experienced | Peak current within 20% of the table |

**What would overturn this:** pin 2 being ground, a drive that keeps driving its motor in test 2 or 3, or frequent false resets in test 5.

## What review changed

An independent reviewer raised eleven objections. We checked each against the code and sources.

| Objection | Result |
|---|---|
| Revision E charged three years of upkeep, small boards one | Valid. One year for all: $431,000 became $371,000 |
| Added risk not scored | Valid. Second table added |
| Watcher had no sensor inputs and one bus; 2 ms unsupported | Valid. Parts added and repriced. Detection is now 15 ms |
| Broken-lead count wrong, lamp stuck on missing | Valid. Two cases and the shared-feed route added |
| Trip levels compared instead of peak currents | Valid. Peaks added |
| Shipped trip cleared by the next motor pulse | **Rejected.** TI's register table limits that to retry mode (SLVSDY6A p. 61). moteus ships latched mode (`drv8323.h:305`), which needs a clear command (p. 51) |
| 105 V, −70 V and 106 V were inputs, not results | Valid. Withdrawn |
| 808 A and 180 A compared with the wrong ratings | Valid. The second diode is only margin: one would see a 0.1 ms pulse against a 10 ms rating |
| n1 and r4 drawings label pin 2 ground | Valid. Stated above |
| Headline wider than the evidence | Valid. Limited to protection |
| Robot costs on different baselines | Valid. Fixed |
| SnapEDA symbols not mentioned | Valid. Terms since checked |

We also found an error of our own. The changed board was credited with replacing sixteen $165 drives, but eight of them are $86 arm drives.

**Corrected 2026-12-22 04:36 UTC:** the speed table left out gravity and used 4.8 ms for the certified drive, but the one we priced takes 6.3 ms. The stock trip setting now earns points.

## What this does not show

- **A fault while lowering, step by step.** [PROTECTION.md](../PROTECTION.md) simulates that, and it is the worst case.
- **That any of it works.** No hardware, board layout, heat, electrical noise, connector wear or emissions test.
- **That 15 ms holds on a real joint.** It assumes a full 60 A push from rest on a level joint. Weaker faults, and faults that gravity opposes, take longer. Heavy contact may need a wider window.
- **Independence.** If the drive also uses the output angle chip, one bad chip can fool both. The watcher and drive use the same processor family.
- **True failure rates.** Hazard weights, coverage, hours and the fault tree's inputs are mostly judgment.
- **Firm part limits.** The 100 kΩ resistors and 21 µs light sensor delay are typical values. TI's table and its graph (SLLSFS9G p. 11 and 15) disagree about that delay.
- **Firm prices.** 47 of 68 parts-list lines are estimates. Some listed prices came from search results.
- **How evenly** transistors and diodes share current.
- **Other drives.** Only moteus was studied here. VETO.md covers others.

## Reproduce

From `independent/commercial`:

```
bin/light python3 -B -m studies.mincustom.nets          # nets.json: wiring and licence notes
bin/light python3 -B -m studies.mincustom.make_facts    # facts.json: 42 datasheet facts, page by page
bin/light python3 -B -m studies.mincustom.spice         # spice.json: circuits
bin/light python3 -B -m studies.mincustom.designs       # designs.json: cost and score
bin/light python3 -B -m unittest tests.test_mincustom
```

Parts lists are in [bom.csv](../../../independent/commercial/studies/mincustom/bom.csv). moteus files are from commit `dfd74db`. Project prices and the motor case use pin `b4a9646`. Fault-tree and fault-study figures were copied on 2026-12-21 and may since have changed.
Written 2026-12-21 23:54 UTC.
