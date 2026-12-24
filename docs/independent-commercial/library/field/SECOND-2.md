# Second review 2 of 3: physics and engineering

**The report's main advice holds: buy moteus, pin the firmware by hash, check each board.** Four findings need a correction that changes a number or an action (3, 4, 8 and 11). Two are true but too small to change our heavy joint (1 and 13).

Written 2026-12-23. Nothing was run or measured. Sums are by hand. Joint values come from `independent/commercial/joint/outside/data.py`, and many of those are estimates. I did not read the other second reviews.

*Terms.* **q current** makes torque. **d current** makes only heat. **Regen** is energy a braking motor sends back to the supply. **Electrical degrees** are motor degrees times the number of magnet pole pairs, 20 on our motor.

| # | Change proposed | Verdict | My evidence in one line |
|---:|---|---|---|
| 1 | Use the pin, not 1.2.1, on joints with our wires | **Uphold with correction** | Right action. The current step is not the reason on the heavy joint: 5 counts are 0.34 N·m, 1.9% of the load |
| 2 | Load no joint on firmware below 0.1-20260505 | **Uphold** | The driver-enable pin is PA3 on r4 and PC14 on the others. Bridge left on: the arm is held only marginally |
| 3 | No n1 below 1.1.2 | **Uphold with correction** | Turn-off was very likely **800 mA**, not 300 mA. The x1 is not affected |
| 4 | Leave the regen limit off on the battery, for another reason | **Uphold with correction** | 85 A is right but brief. The better reason: in a hard stop the limit burns only a small part of the power |
| 5 | Series diode in the bench plan | **Uphold with correction** | 0.23 J is enough to reach 27.6 V. Our plan expects up to 11 J. The diode needs a voltage rating |
| 6 | Cover every n1 against light | **Uphold** | The maker states it for the whole n1. The cost is a lid |
| 7 | Meter debug pin 2 first | **Uphold with correction** | The meter can rule out ground. It cannot prove reset |
| 8 | Ask for n1 r1.3 | **Uphold with correction** | Worse than reported: on r1.2 the stop **command** fails too, not only a broken wire |
| 9 | 15 values need 1.2.1 or the pin | **Uphold** | 3 + 23 + 8 + 8 = 42 bytes, recounted from our request |
| 10 | Expect soldering on c1, or use AUX2 | **Uphold** | The footprint is marked `POPULATE 0`, 1.27 mm pitch |
| 11 | Start check for four set-up faults | **Uphold with correction** | Our motor is 2.9 times as sensitive to magnet slip. A 6% resistance limit needs a temperature correction |
| 12 | Three lost drives | **No design change** | Cause unknown in each. Not opened again by me |
| 13 | The board's surge part lets 54 V pass | **Not upheld as a reason to change anything** | True, but our own diodes act first |

## Details

### 1. Current step near zero
- One count: 3.3 V ÷ 4096 ÷ 20 ÷ 0.0005 Ω = 0.0806 A. Gain and shunt are the code defaults for x1.
- At the joint: 0.0806 × 2/3 × 0.083 × 15 = 0.067 N·m. The report is right.
- "Multi-count" has no published size. If it were 5 counts: 0.34 N·m, or 1.9% of 17.3 N·m. Our model's fixed gear friction is larger, 0.4057 × 1.5 = 0.61 N·m (estimate).
- About 9 counts would be needed to equal that friction. So the heavy joint would hardly show it.
- It can matter where current is small: the finger, gentle touch and torque estimates.
- **Correction:** the reason to load the pin on the heavy joint is that our wire patches are written for it. The step is a second reason, mainly for light joints.
- The commit page gives no size either ([3881a71](https://github.com/mjbots/moteus/commit/3881a71)).

### 2. Crash handling
- Code: enable is `PA_3` at `fw/moteus_hw.cc:299` (r4) and `PC_14` at `:398` (the others). I did not reopen the old handler.
- What a frozen bridge does: the last voltage stays on the winding. Holding 17.3 N·m needs 17.3 ÷ (15 × 0.083) = 13.9 A, before friction.
- A fixed 13.9 A pulls at most 13.9 × 0.083 × 15 = 17.3 N·m, the same as the load. So the arm is held only marginally, and can slip step by step.
- The brake and reset lead still end it. Uphold as a loading rule.

### 3. n1 gate current: the number is wrong
- The setting was 300 mA, but older firmware looked it up in the table of a different chip, the DRV8323.
- In that table the first entry at or above 300 is 340 mA, code 6 (`fw/drv8323.cc:53-56`, `map_choice` at `:66`).
- The n1 carries a DRV8353. There, code 6 means **800 mA** (TI SLVSDY6A, gate drive registers, p. 60 to 61).
- Turn-on: 150 mA becomes 170 mA, also code 6, which is 400 mA on the DRV8353.

| | Set | Old real value | New real value | Ratio |
|---|---:|---:|---:|---:|
| Turn-off, high side | 300 | 800 mA | 200 mA | 4 |
| Turn-off, low side | 300 | 800 mA | 100 mA | 8 |
| Turn-on, both | 150 | 400 mA | 150 mA | 2.7 |

- The maker's [blog](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) agrees on the mechanism: wrong table, more current than intended. It gives no milliamps.
- Type: code reading and maker's table. Confidence: high on the codes, medium that every old release did this, because I read the tables at the pin and the tool's list of old defaults, not each old release.
- Effect here: the n1 arm joints only, at 37.8 V, which is above the maker's 36 V. The case for 1.1.2 is stronger than the report says.

### 4. Regen limit
- The code reading is right. The limit adds d current and leaves q current alone (`fw/bldc_servo_control.h:1431-1460`). Each is limited separately.
- √(60² + 60²) = 84.9 A. Heat 1.5 × 7,200 × 0.024 = 259 W, or about 315 W with the winding at 80 °C.
- Power limit: 2,000 − 1,000 × 1.8 ÷ 8 = 1,775 W, times 20 ÷ 30 kHz = 1,183 W. Right. The net power in the stop below stays under it.
- **When 85 A occurs:** 60 A of d current needs 1.5 × 3,600 × 0.024 = 130 W of excess. At 60 A of q current that is 130 ÷ 74.7 N·m = 1.7 rad/s at the joint. So any hard stop reaches it.
- **How long:** inertia is 0.18 + 5.69e-4 × 225 = 0.31 kg·m². Braking against gravity gives (74.7 − 17.3) ÷ 0.31 = 185 rad/s². From 12 rad/s the stop takes 65 ms.
- **Heat of one stop:** at most 259 W × 0.065 s = 17 J. With an assumed 100 g of copper (385 J/kg·K) that is about 0.4 K. The motor's 80 A rating is for 3 s. Heat is therefore not the problem in a single stop.
- **The better reason:** at 12 rad/s and 60 A the motor turns 74.7 × 12 = 896 W from motion into electricity. The limit can add only 130 W of heat. It cannot keep its promise in a hard stop, so it cannot replace the clamp.
- Lowering the load slowly is different. At 1 rad/s it needs √(17.3 ÷ 0.036) = 22 A of d current, 26 A in total, under the 40 A still-air rating. There the limit does work.
- **Correction:** keep it off on the battery. On the bench, near zero is a useful second line at low speed, as MEASURE.md already says. Switch it off for runs that work out torque per ampere from drive power, because the added heat spoils that reading.
- The "85 A" simulation card can drop from high to low priority.

### 5. Bench supply and diode
- The supply sheet confirms 27.6 to 32.4 V for the 24 V model, off until power is cycled ([RSP-1500](https://www.meanwell.com/Upload/PDF/RSP-1500/RSP-1500-SPEC.PDF)).
- Our plan says 1.9 J lifts 24 V to 46 V. That means 2 × 1.9 ÷ (46² − 24²) = 2.5 mF.
- From 24 to 27.6 V takes ½ × 0.0025 × (762 − 576) = 0.23 J. To 32.4 V takes 0.59 J.
- One stroke returns up to 11 J by our page. At very low speed the winding keeps it: 13.9 A costs 1.5 × 13.9² × 0.024 = 7 W, so lowering returns energy only above about 0.4 rad/s, before drive and gear losses.
- So a supply like this one would probably trip in the quicker strokes. The clamp at 40.8 V is too late to help it.
- **Add to the change:** with the diode, the drive side can stand at up to 47.8 V while the supply is off. The diode must block that, so choose 60 V or more. The capacitors also stay charged after a stroke, so the discharge resistor is required.
- Flux braking at 27.6 V: 0.6 ÷ 0.025 = 24 A and 1.5 × 24² × 0.024 = 21 W. Right. Lowering `servo.max_voltage` alone is a weak cure for our low-resistance motor.

### 6. Light on the n1
- Checked at `docs/guides/mechanical-setup.md:28-32`. No physics objection: light makes current in bare silicon. The size is unpublished.

### 7. Pin 2
- The n1 r1.3 file joins `NRST` to processor pin 7, capacitor C9 and debug pin 2 only (`moteus_n1.brd:5351-5354`). Agrees.
- An open reading to pin 4 rules out the ground drawing. It would look the same if pin 2 were unconnected or another signal.
- **Add a second step:** board powered, no motor, pull pin 2 to ground through 100 Ω. The drive should leave the bus and restart. By hand the pin falls to 3.3 × 100 ÷ 25,100 = 0.013 V, far below 0.99 V.

### 8. n1 r1.2 stop wire: the stop command itself fails
- Confirmed: R33 and R34, 2 kΩ each, join AUX1 E and D. The filter capacitors C25 and C26 are not fitted. On r1.3, diodes D13 and D14 sit in the path, both with pad 2 on the shared net, so they block each other.
- **Our stop board only pulls this wire low, for "run".** To stop, transistor Q4 lets go and the drive's own pull-up must raise it (STOPBOARD.md, wire table). Letting go is electrically the same as a broken wire.
- Low level then: 3.3 × 4 ÷ (25 + 4) = 0.46 V at worst, under 0.99 V, so it reads "run".
- Speed: 4 kΩ × 100 pF (assumed cable) = 0.4 µs, against a 50 µs control step. The stop pin follows the health pulse fully.
- The patch needs two high readings in a row (`0003-stop-input.patch`). The pulse alternates, so they never come. **A planned stop is ignored while the drive is healthy.**
- The start test should show it every time, and the reset lead still works. So the rule is simple: **do not use n1 r1.2 with AUX1 D and E.** AUX2 A and D are the other choice, which I did not trace on r1.2.
- A better patch would count high readings over four steps, as revisions.md card C says.
- Type: code reading and estimate. Confidence: high on the circuit, medium on behaviour.

### 9 and 10. Reply length, c1 connector
- Recounted from `studies/telemetry/probe/src/main.rs:27`. Mode 3 bytes, five floats 23, three 16-bit values 8, three more 8. Total 42. Lost: two voltages and the counter.
- c1 checked at `hw/c1/r1.2/aux1.kicad_sch:544-556`.

### 11. Set-up faults: scale them to our motor
- The arm's motor has 7 pole pairs. Ours has 20, so the same slip is 20 ÷ 7 = 2.9 times as large electrically.
- Torque falls with the cosine of the electrical error:

| Slip at our motor shaft | Electrical | Torque left |
|---:|---:|---:|
| 1° | 20° | 94% |
| 3° | 60° | 50% |
| 4.5° | 90° | none |
| 9° | 180° | full, backwards |

- Slips near multiples of 18° look healthy to a torque test. The arm's steps were 51.4° (360 ÷ 7). The output sensor is needed for ours.
- The 11.7° is the log's total calibration harmonic, mainly 1.38 rad electrical at twice per turn. It is a ripple over the turn, not a fixed offset.
- **Loose wire:** the log gives 51.27 ± 0.43 mΩ healthy against 54.70 and 54.32 mΩ, 6 to 7% more. Copper changes 0.39% per °C, so 6.5% is also just 17 °C of warming.
- The same 3.3 mΩ on our 27.1 mΩ (winding and path) would be 12%, easier to see.
- **Correction:** compare resistance only after correcting for winding temperature, or always cold. Without that, the check gives false alarms or misses.
- The 32% rise went 47.46, 51.00, 57.40, 62.63 mΩ. By copper alone that is about 80 °C. The log rules temperature out. Still unexplained.

### 13. Surge part
- The saved Vishay sheet covers the "A" part: 56.7 to 62.7 V at 1 mA, 82.4 V at 7.3 A, rising 0.104% per °C. The boards name SMBJ51D-M3/I. I could not find its table. The correction pass did: 57.6 to 61.8 V, and 81.2 V at 7.4 A ([Vishay 87606](https://www.vishay.com/docs/87606/smbj5cdthrusmbj120cd.pdf), p. 2).
- In our package the drives let go at 47.8 V and our eight SMCJ40A diodes hold 52.9 V. If the "D" part is like the "A" part, it never conducts before them.
- It changes no order, wire or test. Keep it as a note.

## What to do first
1. Load the pinned build, recorded by hash, before any loaded test (1, 2, 3, 9).
2. Order n1 r1.3 only, and put the stop-command failure of r1.2 in FAULTWIRE.md (8).
3. Add diode, its 60 V rating and the discharge resistor to BENCHDAY.md (5).
4. Correct winding resistance for temperature in the start check (11).

## Not checked
- The old crash handler, issue 124, and the three reports of lost drives.
- Real board behaviour of any kind.
- Shops, and which revision they ship.
