# When one joint is cut from the shared supply, where does its returned energy go?

**Later corrections.** No joint switch is planned now, so its changes 1 and 6 apply only to a later one. The branch is cut late, about one second after a reset, not 3 ms after it. See [REPORT](REPORT.md) and [SECOND](SECOND.md).

**Reset the drive first and almost nothing goes into the capacitors.** With its transistors off, our motor makes less than 37.8 V below about 26 rad/s at the joint. No current can then flow back. The brake takes the motion energy: about 40 J in our worst hand case, against 200 J the brake maker allows.

**If the supply opens while the drive is still braking, the capacitors cannot hold it.** From 12 rad/s the joint can return about 20 J at up to 704 W. A 1.2 mF capacitor has 0.94 J of room below the drive's 54 V limit. It is full after 1.3 ms.

**Use one transistor per joint, not two back to back.** One transistor still conducts backwards, so a cut joint can push its energy into the shared supply. The existing clamp there then works for it. Two back to back block that path, and every joint would need its own clamp.

**A lost plug, wire or fuse blocks the path anyway.** For that case each drive needs its own capacitor, its own voltage trip and its own diodes. The surge diode already on the x1 is not enough for our heavy joint.

Written 2026-12-23. **Everything here is a hand sum or a source reading.** No code was run, and nothing was built or measured.

## Terms

- **Clamp:** a resistor and switch that burn returned energy above a set voltage.
- **Body diode:** every power transistor of this kind conducts backwards by itself, like a diode.
- **Suppressor diode (TVS):** a diode that starts conducting at a set voltage and turns the energy into heat.
- **Boost:** a switching drive can push current from a low motor voltage into a higher supply. Without switching it cannot.
- **Peak phase ampere:** the unit of motor current used by moteus.

## What it would change in our design

1. **Per-joint switch: a single N-channel transistor, body diode pointing from the drive to the shared supply.** Do not add a second one to block return current.
2. **Keep the 1.0 Ω clamp on the shared branch.** It sits on the battery side of the joint switches and on the drive side of the branch switch, fuse and contactor. A 1.0 Ω clamp per joint is not needed.
3. **Keep the order: brake, reset, then cut at least 3 ms later.** It applies to a joint switch exactly as to a branch switch.
4. **At every heavy drive, on the drive side of its plug:** at least 1 mF, `servo.max_voltage` 47.8 V, `servo.cooldown_cycles` 64, and SMCJ40A diodes as backup.
5. **Use 704 W per heavy joint, not 647 W,** when sizing clamps for the 15:1 gear.
6. **A joint switch that opens by mistake is dangerous on a loaded joint.** The drive then lives on one capacitor for about 30 ms. The brake must be told at once.

## The options compared

One heavy joint, cut while its drive still brakes at 60 A from 12 rad/s. Hand sums. "Battery there" also means that the battery still accepts charge.

| Option | Joint switch opens, battery there | Joint switch opens, battery refuses | Joint's own plug or fuse opens | Verdict |
|---|---|---|---|---|
| Nothing but 1.2 mF | past 54 V after 1.3 ms | same | same | No |
| **A. Single transistor, clamp on the branch** | about 1 V above the battery | about 43 V | **no path** | **Best for the switch itself** |
| B. Two transistors back to back, clamp on the branch | past 54 V after 1.3 ms | same | no path | No |
| C. Back to back, plus a clamp of 2.2 Ω or less at each drive | about 41 V | about 41 V | about 41 V | Works. 24 more clamps to build and test |
| **D. Drive's own trip at 47.8 V, with 1.2 mF** | about 49 to 51 V | same | about 49 to 51 V | **Good backup. Limb goes limp. Useless if the program is frozen** |
| E. Eight SMCJ40A at the drive | 50 V cold, 53 V at 85 °C | same | same | Backup for a short time. Too hot for a full stop from 85 °C |
| F. Drive setting `max_regen_power_W` = 0 | burns at most about 130 of 704 W | same | same | Helps slow lowering only |
| G. Capacitors alone | needs 27 mF per joint | same | same | No. Maker's power board allows 4 mF in all |
| H. Bought clamp at each drive (ODrive) | blocks return, then burns it | same | same if it sits after the plug | Possible. No published reaction time |

**Our pick is A for the switch, with D and E for a lost plug.** It adds no clamp to the design.

## The hand calculation

**Inputs.** Project's own values: 0.083 N·m per peak ampere, 24 mΩ and 9.9 µH per phase, ratio 15, 37.8 V full, 1.2 mF at the drive. Resistance with drive losses is 27.1 mΩ. Torque falls a little at high current, 4.72 N·m at 60 A. Load inertia is 0.18 kg·m² and the rotor adds 5.69e-4 × 15² = 0.128, together 0.308. Rotor inertia is an estimate. Gear friction is left out, which makes the numbers too high.

**Peak power returned at 12 rad/s.** The motor turns at 180 rad/s.
4.72 × 180 = 850 W from the shaft. 1.5 × 60² × 0.0271 = 146 W heats the windings. **704 W reach the supply,** or 18.6 A at 37.8 V.

**Energy returned in one stop, load falling.**
- Joint torque: 4.72 × 15 = 70.8 N·m, less 17.3 for gravity, leaves 53.5. That slows it at 174 rad/s².
- Below 2.06 rad/s the windings burn more than the shaft gives. Nothing is returned there.
- Motion: ½ × 0.308 × (12² − 2.06²) = 21.5 J. Gravity over 0.40 rad adds 6.9 J.
- Winding heat over 57 ms takes 8.3 J.
- **Returned: about 20 J.**

**Capacitor voltage.** V = √(37.8² + 2E/C). The board's own ceramics count as 68 µF, 40% of 36 × 4.7 µF. The 40% is a guess. Total 1.27 mF.

| Level | Room from 37.8 V | Full at 704 W after |
|---|---:|---:|
| 40.8 V, clamp switches on | 0.15 J | 0.21 ms |
| 47.8 V, drive's trip | 0.54 J | 0.77 ms |
| 54 V, drive's limit | 0.94 J | 1.34 ms |
| 54 V, board ceramics alone | 0.05 J | 0.07 ms |

| Joint speed when the supply opens | Energy returned | Voltage if nothing limits it |
|---:|---:|---:|
| 2 rad/s | 0 J | 37.8 V |
| 4.2 rad/s | 0.9 J | 54 V |
| 5.2 rad/s | 2.0 J | 68 V |
| 12 rad/s | 20 J | 182 V, so something breaks first |

**So up to about 4 rad/s, 1.2 mF alone keeps this joint under 54 V.** That is for one hard stop. A joint that keeps lowering its load at 5.2 rad/s returns about 82 W for as long as it moves, and passes 54 V after about 12 ms.

**Transistors off.** The motor makes 1 V per 100 rpm between two leads. 37.8 V needs 3,780 rpm, or 396 rad/s. Divided by 15 that is **26 rad/s at the joint.** Falling freely for 28 ms from 12 rad/s adds only 1.6.

**The windings still empty themselves.** Their energy at 60 A is ¾ × 9.9 µH × 60² = 0.027 J. On 1.27 mF that is 38.4 V. At 471 A, [RESETSTOP](../../topics/RESETSTOP.md)'s stuck drive, it is 1.65 J and **63 V**. The rule "reset first, cut 3 ms later" is still needed for that case.

**What the brake gets instead.** 28 ms of free fall, then 60 − 17.3 N·m of stopping torque. Speed peaks at 13.6 rad/s. The brake burns 28.5 J of motion and 11.5 J of gravity: about 40 J at 1,950 rpm.

## Findings

### 1. A drive with its transistors off cannot return energy at our speeds
- **Claim:** below 26 rad/s at the joint, no current flows to a 37.8 V supply after a reset.
- **Value:** 396 rad/s at the motor, 100 rpm/V, 15:1.
- **Source:** our sum, with motor values in [data.py](../../../../independent/commercial/joint/outside/data.py). The rule itself: Roboteq, [Regenerative voltage and current](https://roboteq.freshdesk.com/support/solutions/articles/70000632383-regenerative-voltage-and-current). Roboteq also says that keeping the transistors off prevents a [boost effect](https://roboteq.freshdesk.com/support/solutions/articles/70000635411-how-to-safely-turn-off-the-controller-and-move-an-agv).
- **Evidence:** estimate, plus maker's statement for its own drives.
- **Confidence:** high. It is basic motor physics with a factor of 2 in hand.
- **Affects:** STOPBOARD, ROBOTSTOP.

### 2. A drive that keeps braking after the cut overfills 1.2 mF in about a millisecond
- **Claim and value:** 54 V after 1.34 ms at 704 W. 20 J against 0.94 J of room.
- **Source:** sums above. Limit of 54 V: moteus `docs/reference/hardware.md`, Electrical Limits. The same capacitor formula is in [Aerotech's manual](https://help.aerotech.com/automation1/hardware-manuals/Automation1-iXC6e-and-XC6-web/Chapter-2-Installation-and-Configuration/External-Shunt-Option-XC4-XC4e-XC6e.htm), equations 1 and 2.
- **Evidence:** estimate.
- **Confidence:** medium. Rotor inertia and friction are guesses. The factor of 20 is not in doubt.
- **Affects:** PACKAGE, STOPBOARD.

### 3. A single transistor leaves the way back open
- **Claim:** its body diode carries the returned current while the switch is off.
- **Value:** CSD19532Q5B: 0.8 V typical, 1 V at most, at 17 A and 25 °C. Our peak is 18.6 A, so about 15 to 19 W for tens of milliseconds.
- **Source:** [TI SLPS414B](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf), Diode Characteristics.
- **Evidence:** maker's specification for the diode. Voltage and heat are our estimates.
- **Confidence:** high for the path, medium for the heat. Short pulses were not worked out. A continuous 5 A would be 4 W, or 160 °C of rise at the 40 °C/W on page 1, so the path is **not** for endless lowering.
- **Affects:** STOPBOARD, ROBOTSTOP.

### 4. Drive makers ask for exactly this path
- **Claim:** Roboteq tells users to fit a high-current diode so that energy still reaches the battery when the fuse has blown.
- **Source:** [HDC24xx datasheet](https://www.bipom.com/documents/roboteq/hdc24xx_datasheet.pdf), version 1.5, wiring notes, Note 3. Basicmicro shows the same diode across [switch or fuse](https://resources.basicmicro.com/motor-controller-hardware-precautions/), for batteries only.
- **Evidence:** maker's specification for other drives.
- **Confidence:** high that it is accepted practice. It proves nothing about our parts.
- **Warning:** Basicmicro calls a 1 to 3 A diode enough for most cases. Ours must carry 18.6 A.
- **Affects:** STOPBOARD line 232.

### 5. Back-to-back transistors move the clamp to every joint
- **Claim:** TI's driver can drive a second transistor that blocks return current. Its own 50 A example does so. For us that removes the path of finding 3.
- **Source:** [TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), p. 1 and the design example around p. 36.
- **Evidence:** maker's specification. The conclusion is ours.
- **Confidence:** high. We looked for a fault that needs the blocking and found none: a single transistor already stops current from the supply into a shorted drive.
- **Affects:** the new per-joint switch.

### 6. The x1's own surge diode does not protect it from this joint
- **Claim:** at 704 W it would let about 80 to 84 V through. The x1's transistors are rated 80 V.
- **Value:** SMBJ51D conducts from 57.6 to 61.8 V and is specified for 81.2 V at 7.4 A, 600 W for a 10/1000 µs pulse. By hand with a straight line, 2.62 Ω: V(V − 61.8)/2.62 = 704 gives 83.8 V, or 80.5 V for the lowest part.
- **Source:** part: moteus `hw/x1/power_input.kicad_sch`. Diode: Vishay document 87606, p. 2. Transistor FDMT80080DC: [onsemi datasheet](https://www.onsemi.com/download/data-sheet/pdf/fdmt80080dc-d.pdf), 80 V, 1,734 mJ single avalanche pulse at 25 °C.
- **Evidence:** maker's specification plus our estimate.
- **Confidence:** medium. The straight line overstates a typical diode. A 20 J stop is also far beyond a millisecond pulse rating.
- **Affects:** REGEN. Its 66 to 69 V came from a motor that returned 250 W.

### 7. A healthy moteus can save itself, if two settings are right
- **Claim:** the trip reads unfiltered supply voltage at every control step. With `cooldown_cycles` 64 it then lets go at once.
- **Value:** trip at 47.8 V, one step of 50 µs at 704 W is 0.035 J, windings 0.027 J: **48.8 V** by hand. We say 49 to 51 V, because current decay also returns some shaft energy.
- **Source:** moteus `fw/bldc_servo_control.h` lines 1786 and 1565 to 1574; `fw/bldc_servo_structs.h` lines 694 and 695. The factory values are 256 and 64. That leaves 192 steps of active current control after the fault.
- **Evidence:** code reading plus estimate.
- **Confidence:** medium. It fits two of our simulations: 48 V without a clamp in [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), and 47.3 V with a separate 2 µs trip at 47 V in [Revision E's branch study](../../../rev-e/BRANCH.md).
- **Affects:** PACKAGE settings. Without those settings this backup does not exist.

### 8. The drive's motor heating is too slow and too weak here
- **Claim:** "flux braking", which burns energy in the windings, cannot catch a sudden loss of the supply.
- **Value:** it acts on supply voltage smoothed over 1 ms. From 44.8 V to the 47.8 V trip takes 0.25 ms at 704 W. The other setting, `max_regen_power_W`, burns at most 1.5 × 60² × 0.024 = 130 W at 60 A.
- **Source:** `fw/bldc_servo_control.h` lines 590, 1434 to 1480 and 1902. The maker says the same in words: the [fault 34 page](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/) tells users to limit how fast braking rises.
- **Evidence:** code reading plus estimate.
- **Confidence:** high.
- **Affects:** any idea of dropping the clamp because the firmware can do it.

### 9. Bought clamps sit on the drive side too
- **Claim:** ODrive's clamp blocks return current with an ideal diode and burns it when its output is 2.35 V above its input. MAB's resistor module connects to the *output* of the power stage that feeds the motors.
- **Value:** ODrive: 10 to 58 V, 800 µF, 80 A for 3 s. MAB: 12 to 54 V, 420 W.
- **Source:** [ODrive](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html), [MAB](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/brake_resistor.html).
- **Evidence:** maker's specification.
- **Confidence:** high for the placement. Neither page gives a reaction time.
- **Useful idea:** a clamp that compares output with input does not take its neighbours' energy. Ours, with fixed thresholds, can ([LATEST](../../topics/LATEST.md)).

### 10. Industry fuses each drive but does not solve this for us
- **Claim:** Control Techniques wants a fast fuse for every drive on a shared supply, and allows a switch per drive. The warnings are about reconnecting a discharged drive.
- **Source:** [AN0127](https://controltechniquesfaqhelp.zendesk.com/hc/en-us/article_attachments/360071045713), rev. 1.2, pp. 2 and 3.
- **Evidence:** maker's advice for 480 V drives.
- **Confidence:** high for what it says. It does not discuss a drive that is braking when its fuse opens.
- **Affects:** a joint switch needs a slow start, like the branch switch.

### 11. The brake can take the energy that the capacitors no longer see
- **Claim and value:** about 40 J per stop, against 200 J for up to 10 stops in a row. Full torque holds up to 2,500 rpm, and we reach 1,950.
- **Source:** mayr B.8981.EN, section 5.2.3, p. 16, size 80.
- **Evidence:** maker's specification against our estimate.
- **Confidence:** medium. A heavier load or a warm brake changes the 40 J.
- **Affects:** STOPBOARD. The same table allows 1,000 stops at 200 J.

## Contradictions with our pages

Paths are under `docs/independent-commercial/`.

| Place | What it says | What we found |
|---|---|---|
| `topics/PACKAGE.md:48-49` | Each heavy joint returns 647 W. Resistor below 1.23 Ω, or 0.63 Ω for a leg | That is the 14:1 gear. At 15:1 and the same joint speed it is 704 W. By the same sum the limits become about **1.13 Ω and 0.58 Ω**. The chosen 1.0 and 0.5 Ω still pass, with less room |
| `topics/ROBOTSTOP.md:201` | A cut leg's healthy drives live for about 0.2 s | That is six capacitors shared by a leg. **Behind its own switch a drive has one.** A bent knee burning 27 W lasts ½ × 1.2 mF × (37.8² − 8²) / 27 = **30 ms**, less than the 45 ms it should hold. The project's own script uses 60 W for a leg, which gives 0.08 s by the same formula |
| `topics/RESETSTOP.md`, table of rule 2 | Reset and cut together: 57 V on a heavy joint at 60 A | That run had only the board's ceramics. With 1.2 mF at the drive we get about 38 V by hand. The stuck-drive case stays bad: 63 V instead of over 200 |
| `topics/REGEN.md`, first table and text | The x1's own diodes hold 66 to 69 V | True for 250 W. At 704 W we estimate 80 V or more |
| `ARCHITECTURE.md:129` | The clamp has to be local and fast | "Local" means on the drive side of whatever opened. With a single-transistor joint switch the branch clamp is still local enough |

**No contradiction, but easy to misread:** `topics/STOPBOARD.md:232` already says that the branch switch conducts backwards. The new joint switch must be chosen so that this stays true.

## Evidence against our own answer

- **Option A fails when the plug or the joint's fuse opens.** WATCHER already saw 70 V at a lowering joint that lost its supply wire. Only D and E help there.
- **D fails with a frozen program, and E overheats.** REGEN's model puts eight diodes a drive at 165 °C from an 85 °C start with 647 W. The limit is 150 °C. A frozen drive *and* a lost plug together have no proven answer.
- **The path back also wakes others.** With the contactor open, a spinning joint can feed the whole branch through the body diodes. 24 drives with 1.27 mF each then have about 23 J of room to 54 V, enough for one such stop but not for several.
- **The cut still does not end torque while a load falls.** The motor itself passes 10 V, the x1's lowest supply, from about 7 rad/s at the joint. A drive that still switches can stay awake below that speed. Only the reset and the brake end it.
- **A joint switch may be a poor reason to add 24 parts.** Reset already ends nearly every case. Whether the switch is worth it is the question of [failures](failures.md).

## What remains unknown

- **Any measurement of a legged robot's joint losing its supply while braking.** Two general web searches on 2026-12-23 found none. A third search, on moteus users, was not run because the search limit was reached. So this is "not found", not "does not exist".
- Which part sets the x1's 54 V limit. The maker does not say in the pages we read.
- Real rotor inertia of the M8325s, gear losses, and how much the x1's ceramics keep at 38 V.
- How evenly several SMCJ40A share a 20 J stop, and how one fails.
- Heat in a small transistor's body diode at 18 A for 50 ms.
- Reaction time of the ODrive and MAB clamps.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

### Card 1. One joint cut with the clamp on the branch
- **Question:** does the branch clamp hold a braking joint through the body diode of an open joint switch?
- **Why:** it decides between options A and C, that is 0 or 24 extra clamps.
- **Method:** ngspice or the shared-supply model. One x1 at 704 W, 1.27 mF, single transistor off, 0.5 to 2 µH of cable, 1.0 Ω clamp. Battery present, then refusing current.
- **Expected by hand:** 42.3 V at the branch, 43.3 V at the drive.
- **Would change our minds:** over 47.8 V at the drive.
- **Load:** light. **Priority:** high.

### Card 2. Lost plug at one joint, program healthy and frozen
- **Question:** what does the drive see with its trip, 1.2 mF and 0, 2, 4 or 8 SMCJ40A?
- **Why:** no switch layout covers this case.
- **Method:** maker's firmware against the simulated motor at 15:1, supply opened at 2, 5 and 12 rad/s. Repeat with a frozen program.
- **Expected by hand:** healthy 49 to 51 V. Frozen: unknown, bounded by the diodes at 50 to 53 V.
- **Would change our minds:** over 54 V with a healthy program.
- **Load:** light. **Priority:** high.

### Card 3. A joint switch opens by mistake under a loaded knee
- **Question:** does the brake grip before the capacitor is empty?
- **Why:** 30 ms of supply against a 24 to 32 ms brake is a coin toss.
- **Method:** virtual joint holding 34 N·m, switch opened with no other fault, brake ordered 0, 1 and 5 ms later.
- **Expected by hand:** supply gone after 30 ms. A gap of up to 7 ms at 5 ms delay with the slowest brake.
- **Would change our minds:** a drop of more than 10 mm at the hand or foot.
- **Load:** light. **Priority:** medium.

### Card 4. Body diode heat
- **Question:** can the chosen joint transistor carry 18.6 A backwards for 60 ms?
- **Method:** read the maker's transient heat curve, or measure on a bench with a pulsed current source and no motor.
- **Expected by hand:** 19 W × 60 ms = 1.1 J at most.
- **Would change our minds:** a junction above 150 °C from an 85 °C start.
- **Load:** hardware, or light by curve. **Priority:** medium.

## Sources opened

| Source | What was read |
|---|---|
| moteus source, commit dfd74db: `electrical-setup.md`, `overvoltage-fault-34.md`, `hardware.md`, `bldc_servo_control.h`, `bldc_servo_structs.h`, x1 schematics | Limits, regeneration advice, trip and flux-braking code, capacitors, surge diode, transistors |
| TI SLPS414B (CSD19532Q5B) | Body diode voltage, heat resistance |
| TI SLUSEE5E (TPS4811-Q1) | Back-to-back drive, pin limits, 50 A example |
| Vishay 88394 (SMCJ) and 87606 (SMBJ-D) | Conduction and clamping voltages, pulse ratings |
| onsemi FDMT80080DC | 80 V rating, avalanche energy |
| mayr B.8981.EN | Section 5.2.3, friction work and speed |
| ODrive Regen Clamp datasheet | Trigger, ratings, wiring |
| MAB PDS brake resistor page | Placement, voltage, power |
| Roboteq HDC24xx datasheet, AN70614, two support articles | Diode around the fuse, transistors off, boost effect |
| Basicmicro hardware precautions | Bypass diode, clamp |
| Control Techniques AN0127 | Fuse and switch per drive on a shared supply |
| Aerotech XC6e external shunt page | Energy and capacitor formulas |
| mjbots power_dist reference | Says nothing about regeneration or a switch-off under load |
| Project pages: REGEN, ROBOTSTOP, STOPBOARD, RESETSTOP, WATCHER, PACKAGE, LATEST, ARCHITECTURE, WHOLELEG, and the model inputs | Read in full or in the parts used |

**Could not be opened:** Kollmorgen's DC bus sharing page and the MOONS' article (both refused access), MAB's PDF guide (connection timed out), Analog Devices' MAX17760 datasheet (download failed), and ODrive's motor page (blocked by a rate limit, so motor values come from our own record of it). Murata's voltage curve for the x1's ceramic capacitors was not found.
