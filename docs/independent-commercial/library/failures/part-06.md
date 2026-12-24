# The drive's power stage and its capacitors: our fault list never breaks one transistor, one motor wire or one capacitor

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Joint numbers are our simulation or estimates.*

## Verdict

- **The most likely serious failure, a transistor that shorts, is missing from the 97 simulated faults.** By hand, today's design should survive it. The driver chip switches everything off in microseconds, the health wire stops, and the spring brake closes.
- **The most worrying gap is a cracked capacitor that conducts a little.** Between roughly 2 Ω and 100 Ω it makes 14 to 700 W of heat on the drive board. No trip, fuse or rule we have would see it.
- **The added 1.2 mF capacitor can go missing without anybody noticing.** Nothing happens until a second fault. Then the drive's supply can jump past its 54 V limit.
- **An open motor wire is a gap in the list, not in our knowledge.** An earlier study stopped it in 30 of 30 runs.
- **Two cheap additions cover most of this:** a leakage check of the branch before the brakes open, and a capacitor check while the branch charges. Neither is designed yet. Nothing here argues for a custom drive.
- **Nobody has published a failure rate for the moteus x1 that we could find.** The ranking below is our judgement.

## Words

- **Transistor (MOSFET):** an electronic switch. The x1 has six: an upper and a lower one for each motor wire.
- **Body diode:** a one-way path inside every transistor. It conducts even when the transistor is off or the board has no power.
- **Gate driver:** the chip that switches the transistors. On the x1 it is a DRV8353.
- **Shoot-through:** upper and lower transistor conduct together, so the battery is shorted.
- **Ceramic capacitor (MLCC):** a small brittle block. The x1 has 36 across its supply.
- **Electrolytic capacitor:** a can with liquid inside. We assume this type for the added 1.2 mF. No part is chosen.
- **Health wire:** the drive toggles it while its control loop runs. When it stops, the stop board closes the brake.

## How it fails, who notices, what the arm does

"Covered" means one of the 97 faults in `independent/commercial/joint/cases/faults.py` produces the same effect on the arm.

| # | Failure | How it starts | Who notices today, how fast | What the arm or robot does | Covered? |
|---|---|---|---|---|---|
| 1 | **One transistor shorted** | Overvoltage, overcurrent, heat, arcing at a loose plug [1, 2] | Gate driver when the opposite transistor turns on. Simulated: off after 35 to 42 µs as sold, 4 µs with tighter trips [3]. Health wire then stops: 2.3 to 3.8 ms | Motor lets go, but drags when it turns. Brake grips after 27 to 36 ms | **No.** `output stage ignores off` keeps the stage working. It does not short it |
| 2 | Upper and lower transistor both shorted | Number 1 gets worse | Branch switch, microseconds. Else the fuse | This branch loses power and its brakes close. Other branches dip to about 16 V [4] | Partly. `short circuit on the branch` does it to one joint, not to 24 |
| 3 | **One transistor or motor wire open** | Broken solder joint, loose wire, dead gate output | Drive's own checks: 13 ms usual, 76 ms worst in an older study [5]. A dead gate output may also trip the chip | Torque vanishes at some motor angles. Arm shakes, then stops | **No.** `wrong share of the voltage` weakens all three wires alike |
| 4 | **Ceramic capacitor cracked, conducts a little** | Bent board, soldering shock. Damage can appear months later [6] | **Nobody** above about 2 Ω | Works normally while the board heats. Smoke or fire, or number 5 | **No.** The list's short is 0.02 to 0.5 Ω |
| 5 | Ceramic capacitor shorted hard | As 4 | Branch switch, or the board's 85 A limit | As number 2 | Yes, for one joint |
| 6 | **Added 1.2 mF capacitor lost** | Leads break by shaking. Old cans slowly become open circuits [7] | **Nobody** | Nothing alone. With a cut supply wire the voltage jumps | **No** |
| 7 | Added capacitor shorts or vents | Too much voltage, fitted backwards, defect [7] | Board's 85 A limit below about 0.44 Ω, branch switch below about 0.25 Ω | As number 2. Hot vapour, rarely fire | Electrically yes |
| 8 | **Voltage jump when the branch switch closes** | Restart after a cut, no slow charging | Drive's 47.8 V limit, if it is awake yet | Damage that shows up later. Arm is braked | **No.** The model leaves charging out |
| 9 | **Several drives killed together by overvoltage** | Braking energy with nowhere to go. The maker says bus chips on every device can die, or transistors explode [8] | Each drive's 47.8 V limit, while it still works | Several joints limp and silent. Brakes close only if the stop board survives | Partly. `neighbours brake, battery refuses, clamp dead` makes the voltage, but nothing breaks |
| 10 | Stage too hot, fan stopped | Dust, broken fan | Drive lowers its current from 90 °C, quits at 105 °C [9] | Over minutes the arm lags, then is braked | **No.** Only the winding gets hot in the list |
| 11 | Damaged stage kills the processor | Battery voltage reaches the logic through the gate driver | Health wire, 2.3 to 3.8 ms | As a crashed drive | Yes: `drive crashes in motion`, `drive answers nothing` |

**What the nearest simulated faults gave.** `Short circuit on the branch` was stopped in 16 of 16 runs, `clamp stuck on` in 16 of 16. For the clamp, the board also saw its own switching signal. A cracked capacitor gives no such signal.

**A shorted transistor as a brake is a known sign.** An e-bike repair page says a wheel that is hard to turn backwards with the battery off probably has dead transistors [2]. The current circles through the short and the body diodes, so the drive needs no power for it. The same may show up in our joint as "stiff with the brake open".

## The failures our list misses, ranked by harm times likelihood

| Rank | Failure | Harm | Likelihood (our judgement) |
|---:|---|---|---|
| 1 | Cracked capacitor, small current | Fire beside a battery robot, unseen | Low to medium |
| 2 | One transistor shorted | Dead joint. Repeated shorts if it is switched on again | Medium |
| 3 | Several drives dead after overvoltage | Many joints at once | Low |
| 4 | Added capacitor lost | None alone, damage with a second fault | Medium on a robot that shakes |
| 5 | Voltage jump at switch-on | Weakened or dead drives, arm braked | Medium until slow charging exists |
| 6 | Motor wire or transistor open | Up to a few centimetres | Medium |
| 7 | Stage too hot | Slow and announced | Medium |

## Proposed simulated faults

Common inputs, from `joint/outside/data.py`: 37.8 V, 0.0271 Ω and 9.9 µH per motor wire, 0.083 N·m/A, 20 pole pairs, 15:1, load 17.3 N·m, hand 0.4 m out, moving inertia 0.308 kg·m² at the joint.

### 1. Cracked capacitor: `supply.leak`

- **Size:** 0.5 to 100 Ω across the drive's supply, drawn evenly on a logarithmic scale. A second version starts at 100 Ω and falls to 0.5 Ω in 2 s.
- **By hand,** current = 37.8 V ÷ R, heat = 37.8² ÷ R:

| R | Current | Heat | Who should see it |
|---:|---:|---:|---|
| 0.25 Ω | 151 A | 5.7 kW | Branch switch (140 to 180 A) |
| 0.44 Ω | 86 A | 3.2 kW | Board's 85 A limit |
| 1 Ω | 38 A | 1.4 kW | Board: 20 A more than the drives report, for 20 ms |
| 1.9 Ω | 20 A | 750 W | Edge of that rule |
| 10 Ω | 3.8 A | 143 W | **Nobody** |
| 100 Ω | 0.38 A | 14 W | **Nobody** |

- The 60 A branch fuse never melts above 37.8 ÷ 60 = 0.63 Ω.
- **Expected:** every run below about 1.9 Ω stopped, none above. The arm stays on its path either way. So the score must count *unnoticed heat*, not distance.
- **Not known:** how long a real cracked part stays in this range. It may burn open or short fully within moments.
- **Would change our minds:** the 20 A rule firing in healthy work. Its margin was never studied (`studies/stopspec/limits.py:41`).
- **Fix to test with it:** motors off and brakes closed, measure branch current. A limit of 0.5 A would find anything below 76 Ω, or 19 W. Drives' own idle current must be subtracted.
- **Load:** light for the electrical part. **Priority: high.**

### 2. One transistor shorted: `drive.fet_short`

- **Size:** one of six transistors, 1 to 20 mΩ, at a random moment. Repeat at top speed downwards. The gate driver then holds the other five off. Body diodes: 0.7 to 1.2 V (transistor sheet p. 2).
- **Holding still:** at worst the arm falls freely until the brake grips. ½ × 56 rad/s² × (0.0356 s)² = 0.035 rad, or **14 mm** at the hand.
- **Lowering at 6 rad/s, without drag:** 6 × 0.0356 + 0.035 = 0.25 rad, or **100 mm**. That is the plain "drive let go" case.
- **With drag:** the motor turns at 90 rad/s and makes 0.0553 × 90 = 5.0 V. If all three wires were tied together, the braking current would be 5.0 × 0.0271 ÷ (0.0271² + 0.0178²) = 128 A. That is 10.6 N·m, or 159 N·m at the joint.
- One shorted transistor works only about half the time. We guess a third to a half of that: 50 to 80 N·m. So expect **60 to 80 mm**, less than the plain case.
- **Slow motion hardly drags.** The voltage between two wires must first beat a diode. √3 × 0.0553 × speed = 0.7 V gives 7.3 rad/s at the motor, or 0.5 rad/s at the joint. If no brake grips, our power balance puts the falling arm at about 1.5 rad/s, or 0.6 m/s at the hand.
- **Watch the gear.** A paper on these faults reports strong pulsing torque and a risk of weakening the magnets, for a different motor type [10]. Our crude upper bound at 6 rad/s: 1.73 × 5.0 V ÷ (2 × 0.0324 Ω) = 133 A through two wires, doubled for a one-sided start = 266 A. That is 25 N·m at the motor, 380 at the joint, of which the arm's 58% share of the inertia passes the gear: about **220 N·m**. The maker's gear figures lie at 240 to 290.
- **Switching on again repeats the short.** A plain reset by our board does not lock the drive today ([lock study](../followup/lock-after-reset.md)). The next motion order fires the short again. The test should send orders after the stop.
- **Never answer this fault by tying the motor wires low.** TI warns that this shorts the battery when an upper transistor has failed [11]. It matters for the "tied windings" idea in [LANDCATCH](../../topics/LANDCATCH.md).
- **Would change our minds:** gear torque above 240 N·m, or a hand further than 100 mm.
- **Load:** heavy, since the motor model needs three separate wires with diodes. **Priority: high.**

### 3. Several drives dead at once: `branch.overvolt_kill`

- **Size:** neighbours brake with 300 to 900 W for 0.15 s, battery refuses, clamp dead. Any drive above a drawn limit of 54 to 80 V dies: outputs off, silent, health wire quiet. Second version: the stop board loses power too.
- **By hand:** two drives with 1.29 mF each hold 2.59 mF. From 37.8 to 54 V they take ½ × 2.59 mF × (54² − 37.8²) = 1.9 J. At 900 W that is **2.1 ms**. The surge diodes slow this.
- **Expected for one joint:** same as `drive crashes in motion`, and still a stop with the board dead, because the brake is closed by its spring.
- **Expected for the robot:** a whole branch limp for about 30 ms, then braked. [ROBOTSTOP](../../topics/ROBOTSTOP.md) found 22 of 76 stepping robots fell when a whole limb was cut.
- **Would change our minds:** any run where a dead drive leaves a brake open.
- **Load:** light in one joint, heavy for the robot. **Priority: medium.**

### 4. Added capacitor lost: `drive.bulk_open`

- **Size:** drive capacitance from 1,293 µF to 68 to 93 µF, the range our notes give for the 36 ceramics under voltage. Run it alone, then with `drive supply wire cut` while braking hard.
- **By hand,** 60 A of braking at 12 rad/s returns 750 W. The wire breaks at 37.8 V and the drive quits at 47.8 V:

| | With the capacitor | Without (93 µF) |
|---|---:|---:|
| Time to 47.8 V | 0.55 J ÷ 750 W = 0.74 ms | 0.040 J ÷ 750 W = **53 µs** |
| Winding energy still to come | 0.027 J | 0.027 J |
| Up to one 50 µs control step more | 0.038 J | 0.038 J |
| Peak | √(47.8² + 2 × 0.065 ÷ 1,293 µF) = 49 V | √(47.8² + 2 × 0.065 ÷ 93 µF) = **61 V** |

- 61 V is above the board's 54 V limit and below the transistors' 80 V. The board's own surge diode is ignored here.
- **Expected alone:** no visible effect, nobody notices. That is the finding.
- **Would change our minds:** a visible change alone, or a peak below 54 V with the wire cut.
- **Fix to test:** charge the branch through a resistor and time it. A missing 1.2 mF in 2.6 mF charges almost twice as fast.
- **Load:** light, `c_f` already exists. **Priority: medium.** Also put the capacitor on the parts list; [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) does not name one to buy.

### 5. Voltage jump at switch-on: `supply.hard_close`

- **Size:** empty capacitors, switch closes in under 1 µs. Cable 1 to 4 µH, 20 to 40 mΩ in all.
- **By hand,** at 2 µH and 30 mΩ. The peak follows from damping = R ÷ (2 × √(L ÷ C)):

| | Damping | Peak voltage |
|---|---:|---:|
| With 1.2 mF | 0.38 | 37.8 × 1.28 = 48 V |
| Capacitor lost, 93 µF | 0.10 | 37.8 × 1.72 = **65 V** |

- Without any slow start the current also passes the switch's 140 to 180 A trip, so the switch may refuse to turn on.
- The maker warns that several drives on one supply make this worse (`docs/guides/electrical-setup.md`, inrush section).
- **Expected:** no motion, brake closed throughout. Score the peak voltage.
- **Would change our minds:** a slow-charging circuit in the chosen switch. We did not check that chip for one.
- **Load:** light. **Priority: medium.**

### 6. One motor wire open: `drive.phase_open`

- **Size:** one of three wires, for good or flickering at 10 to 100 Hz.
- **By hand:** two wires give at most √3 × 0.0553 × 60 A = 5.7 N·m, times the sine of the motor's electrical angle. Holding needs 17.3 ÷ 15 = 1.15 N·m. So 2 × 11.5° of every 180° is too weak, or **13% of angles**. Such a gap comes every 0.6° at the joint.
- **Expected:** all runs stopped. Usual 13 ms and 12 mm, worst near 76 ms, as in [GUARDPACK](../../topics/GUARDPACK.md). The flickering version is new and may slip through.
- **Would change our minds:** any unnoticed run while holding.
- **Load:** light. The older study already has this fault (`studies/guardpack/study.py:15`). **Priority: medium, cheapest to add.**

### 7. Stage too hot: `drive.fan_stop`

- **Size:** board cooling falls from 2.1 to 8.1 K/W, air 25 to 40 °C.
- **By hand,** from the [heat study](../heat/drive.md): in 40 °C air a bare x1 settles near 92 °C at 15.6 A. The bad day needs 19.2 A and gets about 17.
- **Expected:** no effect on a normal day. On a bad day the arm sags after a minute or more, and the board brakes it at 0.10 rad off its path, or 40 mm.
- **Load:** heavy if simulated in real time. Start from a hot board instead. **Priority: low.**

## Findings

| Claim | Value and conditions | Source | Type | Confidence | Affects |
|---|---|---|---|---|---|
| The x1's driver switches off all six transistors after a short trip | Trip needs 700 mV for 4 µs, as sold; firmware sets the "all three halves" bit | TI SLVSDY6A, 8.3.6.3; moteus `fw/drv8323.cc:372`, `drv8323.h:305-320` | Maker's specification, code reading | High | WATCHER, SHORT |
| Most driver faults except low voltage mean a damaged board | No rate given | moteus `docs/troubleshooting/gate-driver-faults.md` | Maker's statement | High | RECOVER: do not restart after such a fault |
| An early moteus batch burned at cracked capacitors | About 20% of 40 boards, at 24 to 38 V | [Maker's blog, 2020-05-15](https://blog.mjbots.com/2020/05/15/more-mlcc-learning/), read on a copy | Maker's report | High for that batch, none for the x1 | First power-up of any board |
| Cracks escape normal tests and leak later | Leakage rose over 100 times, starting after about 1 hour, at room temperature and 50% humidity | [NASA, 2013](https://nepp.nasa.gov/files/24723/2013_n241_Teverovsky_IMAPS_Paper.pdf), section on degradation with time, Fig. 7. 25 V parts cracked on purpose | Measured | High for the effect, medium for our 100 V parts | Start test |
| Electrolytic cans mostly wear out by slowly becoming open circuits | General statement, no rate for our case | [Cornell Dubilier guide](https://www.cma4ch.org/chemo/ftp/CDE_Aluminum-Electrolytic-Capacitor-Application-Guide-r2.pdf), p. 11 | Maker's statement | High | PARTS, start test |
| Two-legged cans can rock and break at the leads | Same guide advises glue between close cans | Same, p. 20 | Maker's statement | High | How the 1.2 mF is mounted |

## What we could not check

- **Failure rates.** A survey of industry users ranks power transistors as the most fragile part, but we saw only search extracts, not the paper.
- **How often transistors fail short rather than open.** One search found no figure for motor drives.
- **The x1's ceramic capacitors.** Their soft-ended type and their value at 37.8 V are unverified. The maker's data sheet was not found.
- **The x1's surge diode (SMBJ51D).** A shop lists 81.2 V at 7.4 A, above the transistors' 80 V. We did not open its data sheet, nor find how it fails.
- **Capacitor makers' pages on fire risk** (TDK) refused us. Only search extracts were seen, so no claim here rests on them.
- **Whether the x1 tests itself for a shorted transistor at start.** Not looked up.

## Sources

1. moteus source, pin `dfd74db`: `docs/guides/electrical-setup.md`, `docs/troubleshooting/gate-driver-faults.md`.
2. [E-bike controller repair page](https://electricbike-blog.com/bbs02-controller-mods/), about 2015. User report, one author.
3. [SHORT](../../topics/SHORT.md) and `independent/commercial/studies/short/runs_x1_dead.json`. Our simulation.
4. [One drive shorts the battery](../followup/shorted-drive.md). Hand sums.
5. [GUARDPACK](../../topics/GUARDPACK.md), "One motor wire open". Our simulation, fast moves.
6. NASA paper above, introduction.
7. Cornell Dubilier guide above, pp. 11, 20 and safety pages.
8. moteus `docs/guides/electrical-setup.md`, "Regenerative braking safety", line 82. See also [field reports](../field/reports.md), finding 8.
9. [Heat limits of the drives](../heat/drive.md).
10. Welchko, Jahns, Soong, Nagashima, 2003, [record](https://minds.wisc.edu/items/cd7c26cd-bcb8-4333-bb11-7d270d2863a4). **Abstract seen only as a search extract;** the paper did not open. Its motor has buried magnets, ours probably not.
11. [TI SSZTDA3, 2025](https://www.ti.com/document-viewer/lit/html/SSZTDA3/GUID-4A4EC389-64F0-4F31-9DAF-438F56ECF2C6), "Active short circuit technology".
12. [onsemi FDMT80080DC](https://www.onsemi.com/pdf/datasheet/fdmt80080dc-d.pdf), pp. 1-2: 80 V, diode 0.7 to 1.2 V.
