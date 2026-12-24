# Second review 2 of 3: physics and engineering

**The main advice survives: a timer break is not a stop, and knee and hip-roll brakes come first. Five of the six design changes need a correction before use, though none falls.** The most important one: 2.1 m covers only the person's walk. The robot's own movement and its fall must be added.

Written 2026-12-23. Reading and hand sums only. Nothing was run, built or measured. I did not read the other second reviews.

**Terms.** *Limp:* no torque. *Shorted:* the motor wires are joined, so a turning motor brakes itself. *Back-driving:* the load turns the gear and motor.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 2 (change 1) | Do not use a timer break as the stop in a moteus fork | **Uphold with correction** | The DRV8353 has the same truth table, so the open gap closes. A short also cannot hold a load: about 0.45 rad/s at our joint |
| 3 (change 2) | Firmware 1.2.1 or newer, with the git hash | **Uphold with correction** | Right as a lowest version. 1.2.1 still has the current step, so use it for unloaded tests only |
| 5 (change 3) | Knee and hip-roll brakes first | **Uphold with correction** | Our own walk loads the same two joints most. It sets an order. It does not remove other brakes |
| 6 (change 4) | Plan 2.1 m, not 1.76 m | **Uphold with correction** | 1.6 × 1.3 = 2.08 m is right, but it is only one of three parts of the distance |
| 9 (change 5) | Archive source, board files and binaries | **Uphold** | Cheap. Source and board files are already on disk, but outside Git. I saw no binary in the firmware folder |
| 10 (change 6) | Fix the ODrive and VESC licence records | **Uphold on the count** | I count 9 ODrive files, and 40 VESC matches, which is 20 stored twice. Legal effect is outside my lens |
| 11 (change 6) | Ask SnapEDA before a public fork | **Uphold with correction** | "8 files" depends on what is copied. See below |
| 8 (card C) | Test open against closed brakes in a fall | **Uphold as a test only** | The 105 N·m figure leaves out gear friction and rotor inertia. It is not a ceiling |
| Card A | Test our clocks across overflow, high priority | **Not upheld as high priority for the stop board** | Our board program already handles this, and a run across the wrap exists. Still worth doing for the drive and the robot computer |
| Card B | Can the reset lead fail safe? | **Uphold with correction** | "Silent today" is only partly true on paper |
| Card D | Open each wire, unloaded | **Uphold with correction** | 44 to 52 ms is right. An unloaded test does not show that the brake holds |
| 1, 4, 7, 12 | No build change asked | Not judged as changes | Sums in 4 and 7 checked below |

## Details

### Finding 2: a break shorts the motor, and a short is not a hold

- **The truth table holds for our boards.** In 3x mode with the all-off input high and the signal low, the low transistor is on. Source: DRV8353 data sheet, section 8.3.1.1.2, Table 2 (saved copy). The report had checked only the DRV8323. *Confidence: high.*
- **Motor numbers used:** 0.083 N·m/A, 20 pole pairs, 9.9 µH, 24 + 3.1 mΩ, 15:1 (`joint/outside/data.py`). Magnet flux = 0.083 / (1.5 × 20) = 0.00277 Wb.
- **Under our 17.28 N·m load, without friction:** motor torque 17.28 / 15 = 1.15 N·m, so 13.9 A. Voltage needed: 13.9 × 0.0271 = 0.376 V. Motor speed 0.376 / (20 × 0.00277) = 6.8 rad/s. That is **0.45 rad/s at the joint, or 0.18 m/s at the hand**.
- So a shorted joint sinks slowly. It is gentler than limp, but it does not hold. Our own runs agree for a knee: 4 of 4 fell shorted, 4 of 4 limp, 0 of 4 braked (BALANCE.md, simulation).
- **At 5 rad/s:** electrical speed 1,500 rad/s, voltage 4.15 V, impedance √(27.1² + 14.9²) = 30.9 mΩ. Current is about 134 A. Torque on the rotor is about 118 A × 0.083 × 15 = 147 N·m, seen at the joint. Magnetic saturation would lower this. REGEN.md simulates 108 A for a similar stop.
- **Correction to add:** neither path holds a load. FORK.md's circuit lets the joint go limp, so it must close the brake too.

### Finding 3: the version is right, but it is a lowest version

- The change log lists 1.1.2 (gate drive, n1 only), 1.2.1 (lost replies, 2026-12-04) and the current-step fix as unreleased. I read it again today.
- Our arm bus is 37.8 V, above the 36 V where the maker saw more damage. So the gate-drive fix matters for an n1 here.
- **Size of the current step:** one count is at most 0.067 N·m at the heavy joint (field report, finding 1). That is 0.4% of 17.3 N·m, or 0.17 N at the hand. A few counts do not endanger a held load. They do matter for gentle force control.
- **Correction:** write n1: never below 1.1.2; 1.2.1 for unloaded tests; the pinned commit for joints with our patches. The field report already says this. "1.2.1 or newer" alone loses it.

### Finding 5: the order is right for our robot too

Our simulated walk at 12:1 (STEPPING.md, "Landing on the gears"), beside the outside study's survival:

| Joint | Our RMS torque, N·m | Our peak, N·m | Outside: locked | Outside: limp |
|---|---:|---:|---:|---:|
| Knee | 29.9 | 73.0 | 81% | 0% |
| Hip roll | 24.4 | 51.3 | 80% | 0% |
| Ankle pitch | 14.4 | 41.5 | 64% | 62% |
| Hip pitch | 5.3 | 24.3 | 71% | 58% |
| Ankle roll | 4.2 | 11.3 | 99.5% | 98.7% |
| Hip yaw | 1.1 | 7.4 | 92% | 98% |

- Two independent simulations put the same two joints on top. That is why I uphold it.
- **Correction 1:** hip pitch has a reason in the same table. Limp lost 13 points more than locked. The report's summary leaves this joint out.
- **Correction 2:** the outside robot had to walk on for 20 s. Ours puts the foot down and stands. The percentages do not carry over, only the order.
- **Correction 3:** RECOMMENDATION.md asks for a brake on every loaded joint. This finding should set the order of work, not shorten that list. Arms need brakes for a different reason: they hold loads above people.
- A brake can slip. The knee's 73 N·m peak is above the 60 N·m heavy brake in ROBOTPACK.md.

### Finding 6: 2.1 m is a part, not the distance

- **Time:** 11 + 10 + 40 + 192 + 20 + 1,000 = 1,273 ms. The paper's 1.1 s fits the sum without the 192 ms, 1,081 ms. The measured trials reached 1.3 s. I agree with 1.3 s.
- **Person:** 1.6 m/s × 1.3 s = 2.08 m.
- **Left out 1, the robot's own movement.** The paper says the closing speed is person plus robot. At an example 0.3 m/s this adds 0.3 × 1.3 = 0.39 m.
- **Left out 2, the reach of a fall.** ROBOTSTOP.md asks for a body height plus an arm's length. Its first falls under our rule came 1.3 s after the stop. So a person who starts at 2.1 m arrives just as the robot falls.
- **Left out 3, the sensor term.** The paper's formula adds 8 × (d − 14) mm for a light curtain, where d is the smallest object it sees.
- **Correction:** distance = (1.6 + robot speed) × stop time + body height + arm's length + sensor term. Our own stop time is unmeasured, so 1.3 s is a placeholder from another robot.

### Finding 8: 105 N·m is where the brake slips, not the most the gear can feel

- 4 × 1.75 × 15 = 105 N·m is correct for the brake alone.
- **Gear friction adds when the load drives the gear.** With our estimate (0.61 N·m + 11.9% of the load): 105 × 1.119 + 0.61 = 118 N·m.
- **The rotor adds inertia.** 5.69e-4 × 15² = 0.128 kg·m² at the joint. The 150 N·m flange limit is reached when (150 − 118) / 0.128 = 250 rad/s². Stopping from 5 rad/s in 20 ms is already that fast. A hard landing may be faster.
- So "below the flange limit" gives no safe margin in an impact. The flange belongs to the bench joint, which does not fall, so nothing changes on the bench today.
- The outside averages do differ. With about 5,000 falls the standard error is 384 / √5,000 = 5.4 N·m, against a gap of 98 N·m. The wide spread is between falls, not doubt about the mean. It is still another robot, and its "holding a pose" is a motor pushing, not a slipping brake.
- **Verdict:** run card C before any rule about opening brakes in a fall. Do not change hardware for it.

### Finding 11: the file count depends on the folder

- I searched the board folders for the word "SnapEDA". It appears in 20 files under c1, 10 under x1 and 5 under r5, because older board versions are kept beside the new one.
- This counts files with the word, not parts. The report's 8 may be right for one version.
- **Correction:** by the report's own cautious reading, copying the whole c1 folder passes the limit of 10. Publish one board version only, and ask first.

### Findings 4, 7 and 9: sums checked

- **4:** 4 × 141 / 32 kHz = 17.6 ms; at 47 kHz 12.0 ms; at 17 kHz 33.2 ms. All correct. "No over-current fault code" does not mean no protection: the gate driver trips by itself.
- **7:** the PICO's 0.2 ms fits inside our 6.9 ms arm limit. The MEGA's "over 7 ms" already misses it. Neither is on the buying list, so nothing changes.
- **9:** archive the binaries with their hash. A later toolchain may not give the same file.

### Cards

- **A:** a microsecond counter wraps after 2³² / 10⁶ = 4,295 s = 71.6 minutes. Correct. **For the stop board this is mostly done:** `studies/boardfirmware/fw/stopboard.c:175-182` keeps the age right across the wrap and remembers edges that are too old. Its other counters stop at the top. `emulate.py:88` starts one case so that the clock wraps 3.7 ms before a stop. I read this code and did not run it. For the drive and robot computer, copy the lesson of [the cited fault](https://github.com/open-dynamic-robot-initiative/udriver_firmware/issues/13): `1000 * count` overflowed at 2³² / 1,000 / 4,000 Hz = 1,074 s = 17.9 minutes. **Start tests before each multiplied value overflows too,** not only before the counter does.
- **B:** 100 Ω × 0.1 µF = 10 µs is correct. STOPBOARD.md says a broken lead can be read while running. RESETSTOP.md calls it silent. An open ground in the lead is still unseen. Settle that contradiction first.
- **D:** 20 + 24 to 32 = 44 to 52 ms is correct. **Loaded, by hand:** net torque 17.28 − 2.67 = 14.6 N·m on 0.308 kg·m² gives 47 rad/s². After 52 ms the joint has moved 3.7° and the hand 26 mm, at about 1 m/s. An unloaded test shows timing only. Add the loaded travel as a simulated figure, and test holding with a weight later, with nobody in reach.

## What I could not check

- The legal meaning of the licence terms.
- The PICO and MEGA manuals: I used the report's figures.
- Our motor's torque and inductance at high current. Nobody has measured them, so the shorted-winding figures at speed are upper estimates.
