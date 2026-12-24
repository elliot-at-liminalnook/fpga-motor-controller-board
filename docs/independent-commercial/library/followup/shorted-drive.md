# One drive shorts the battery: what its neighbours see

*2026-12-23, corrected the same day after a [review](shorted-drive-REVIEW.md). Reading and hand sums. Nothing was built, simulated or measured here. Wire and short resistances are guesses.*

**Put a fuse at each heavy joint to protect the wire, and write firmware to survive the dip. Do not buy 24 fast switches yet.** The fuse cuts off the dead drive. With few drives on the supply it is too slow to hide the dip.

**What the neighbours see:** in our base case the supply falls from 37.8 V to about 16 V. It stays there until the fuse melts, about 0.3 to 0.6 ms for a 30 A class T fuse. An unknown arc time comes on top.

- **Still or slow joints** should stay on and hardly notice.
- **Fast joints** should stay on but can lose control of their current. They may be jolted during the dip and again when the supply returns.

**In worse wiring all neighbours stop.** With a small battery and a short, thick lead to the bad drive, the supply falls to about 4 V. Every moteus x1 on it then switches off, and stays off until told to stop and start again.

**The deciding number is a ratio of resistances.** Neighbours stay above moteus's 10 V minimum if the bad drive's own path has at least 0.36 times the resistance that all drives share (full battery).

**The end of the dip can also stop a neighbour.** The kick when the fuse opens may pass the drive's 47.8 V limit. One reading above it latches a fault. With few neighbours it might pass the board's 54 V.

**A joint fuse does nothing behind our fast branch switch.** The switch opens within microseconds and takes the whole branch down first.

**What to do, in order:**

1. Work out the resistances and inductance of the real battery and cable (card 1).
2. Plan firmware that rides through a short dip and a short kick (card 2). This looks cheaper than any switch.
3. Pick one layout per branch:
   - *Fast branch switch:* other branches barely notice, and the bad drive's branch is lost. The switch is still unproven.
   - *Joint fuses and no fast branch trip:* only the bad joint is lost, if the dip and the kick are survivable.

**Words.** *I²t*: current squared times time, in A²s; the melting dose of a fuse. *Undervoltage lockout*: a chip switches itself off when its supply is low. *Gate driver*: the chip that switches the power transistors. *Class T*: a family of fast fuses. *Generated voltage*: what a turning motor produces by itself. *Series resistance*: the resistance inside a real capacitor. *Selectivity*: only the fuse nearest the fault opens.

## Hand sums

### 1. How far does the supply fall?

Shared point = battery voltage × (own path + short) ÷ (shared + own path + short).

| Case | Battery | Shared | Own path + short | Current | Shared point |
|---|---:|---:|---:|---:|---:|
| A. Project's guess | 37.8 V | 20 mΩ | 10 + 4 mΩ | 1,112 A | **15.6 V** |
| B. Two P45B cells in parallel, 5 mΩ shared wire | 37.8 V | 36.5 mΩ | 10 + 4 mΩ | 749 A | **10.5 V** |
| C. As B, thick short lead | 37.8 V | 36.5 mΩ | 3 + 1 mΩ | 933 A | **3.7 V** |
| D. Four in parallel, 3 mΩ shared wire | 37.8 V | 18.75 mΩ | 10 + 4 mΩ | 1,154 A | **16.2 V** |
| E. As B, empty battery | 24.8 V | 36.5 mΩ | 10 + 4 mΩ | 491 A | **6.9 V** |

- These are the settled values, once the neighbours' capacitors have emptied (sum 2).
- Battery part: 9 cells × 7 mΩ = 63 mΩ. Two in parallel give 31.5 mΩ, four give 15.75 mΩ.
- The 7 mΩ is a typical alternating-current value, which suits a dip under 1 ms. A longer dip needs the higher direct-current value, and falls further.
- To stay at 10 V from 37.8 V: own ÷ shared ≥ 10 ÷ 27.8 = **0.36**. From 24.8 V: 10 ÷ 14.8 = **0.68**.
- To stay at 6.8 V from 37.8 V: 6.8 ÷ 31 = 0.22.
- So a stiffer battery and thicker shared cable help the neighbours. A thicker lead to one drive hurts them.
- Copper scale: 2.08 mm² wire has 17.24 ÷ 2.08 = 8.3 mΩ per metre. Half a metre out and back is 8.3 mΩ.

### 2. How fast does it fall, and do capacitors help?

- Cable: 2 µH ÷ 34 mΩ = 59 µs. The battery current is nearly full after about 0.2 ms.
- Neighbours' capacitors empty into the short through their own leads. One neighbour: 1.2 mF × (10 + 8.2) mΩ = **22 µs**. Five: 6 mF × (2 + 8.2) mΩ = **61 µs**. Twenty-three: 27.6 mF × (0.4 + 8.2) mΩ = **0.24 ms**. (8.2 mΩ is 20 in parallel with 14.)
- So capacitors give almost no hold-up with one or a few neighbours.
- With 23 on one shared point they matter. They slow the fall, and they help to melt the fuse (sum 3).
- With a one-way diode at each drive, the capacitor would keep ½ × 1.2 mF × (37.8² − 10²) = 0.80 J. That is about 60 ms for a joint holding still at 13 W (8 W winding heat, 5 W board, estimate). It is under 1 ms at 1 kW.
- That diode would also block braking energy from returning. We do not advise it.

### 3. When does the fuse melt?

Time = I²t ÷ current². The project read 240 A and 400 A at 10 ms off Eaton's curve: 240² × 0.01 = 576 A²s and 400² × 0.01 = 1,600 A²s.

**Battery current only.** Add about 0.1 ms for the current to rise (1.5 × 59 µs).

| Case | Current | JJN-30 melts | JJN-60 melts |
|---|---:|---:|---:|
| A | 1,112 A | 0.47 ms | 1.3 ms |
| B | 749 A | 1.0 ms | 2.9 ms |
| C | 933 A | 0.66 ms | 1.8 ms |
| D | 1,154 A | 0.43 ms | 1.2 ms |
| E | 491 A | 2.4 ms | 6.6 ms |

**With the neighbours' capacitors, case A, JJN-30.** Their current goes through the same fuse, so it melts sooner.

| Neighbours at the shared point | First current from capacitors | Melts after about |
|---:|---:|---:|
| 1 | 37.8 V ÷ 24 mΩ = 1,575 A | 0.5 ms |
| 5 | 37.8 V ÷ 16 mΩ = 2,360 A | 0.3 ms |
| 23 | 37.8 V ÷ 14.4 mΩ = 2,620 A | 0.1 to 0.2 ms |

- Five: the current falls from 2,360 to 1,112 A with a 61 µs time constant. Extra dose: 2 × 1,112 × 1,250 × 61 µs + 1,250² × 30.5 µs = 170 + 48 = 218 A²s. The rest takes (576 − 218) ÷ 1,112² = 0.29 ms.
- Twenty-three, capacitors alone: time constant 27.6 mF × 14.4 mΩ = 0.40 ms. The dose reaches 576 A²s at 0.11 ms. The shared point is then still near 28 V.
- The same with 50 mΩ series resistance in each capacitor: 0.15 ms, and near 23 V.
- So a whole robot on one point may see a shallow dip, *if* the arc is also short. These times ignore the inductance of the bad drive's lead, so they are optimistic.
- **Add an unknown arc time.** After melting, current goes on through an arc. The sheet does not print it for direct current. Finding 5 says why it is probably short.
- The curve was read by eye, ±15% in current, so about ±30% in time.

### 4. Does the joint drop during the dip?

- Worst case, no torque at all: 17.3 N·m ÷ (0.18 + 0.000569 × 15²) kg·m² = 17.3 ÷ 0.308 = 56 rad/s².
- After 3 ms: ½ × 56 × 0.003² = 0.00025 rad. After 20 ms: 0.011 rad, or 4.5 mm at the hand.
- **For a still joint the dip is harmless. The latched fault after it is not.** Finding 3 covers a fast joint.

### 5. The kick when the fuse opens

Current still flowing in the shared cable must go into the neighbours' capacitors. All rows are case A with instant opening.

| Shared inductance | Neighbours | Peak |
|---|---:|---:|
| 1 µH | 1 | 37.8 + 9.5 = **47 V** |
| 2 µH | 1 | 37.8 + 21.7 = **about 60 V** |
| 2 µH | 5 | about 42 V (the review's sum, not redone) |

- Working for 1 µH: √(1 µH ÷ 1.2 mF) = 28.9 mΩ; damping 30 ÷ (2 × 28.9) = 0.52; start 22.2 V low with 1,112 A flowing; peak at 72 µs.
- Working for 2 µH: 40.8 mΩ; damping 0.37; peak at 90 µs.
- The project's model has 2 µH of cable, as two lengths of 1 µH. Where the shared point sits decides which row applies.
- The limits: 47.8 V sets a drive fault, and the project uses 54 V as the board's limit. So one neighbour alone is the bad case.
- Three things lower the peak and were not counted: a real fuse opens gradually, the x1 has a 51 V suppressor diode, and the branch clamp takes some current.
- One thing raises it: without the added 1.2 mF, an x1 has only 36 × 4.7 µF = 0.17 mF by label.

## Findings

**1. An x1 neighbour has three low-voltage limits, not one.**

| At the x1's power input | What happens |
|---|---|
| Below 6.1 to 6.8 V for about 10 µs | Gate driver switches all transistors off |
| Below about 9 to 10 V for longer than about 1 ms | The board's 12 V rail sags, then the same chip trips |
| Below 4.0 V, one reading | Firmware sets its own undervoltage fault |

- Value: the driver chip has two supply pins. One sees the battery (6.1 to 6.8 V, falling). The other sees the 12 V rail (8.0 to 8.8 V, falling). Typical filter time 10 µs.
- The 12 V regulator promises at most 88% of its input. 8.8 ÷ 0.88 = 10.0 V worst case; typical 8.3 ÷ 0.93 = 8.9 V. This fits the maker's stated 10 V minimum.
- The rail holds 22 µF. At a guessed 75 mA: 22 µF × 3.2 V ÷ 0.075 A = 0.9 ms.
- Source: [TI SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf) p. 15 and section 8.3.6.1; [MAX17760, rev 0](https://www.farnell.com/datasheets/3049586.pdf) pp. 4, 13; moteus `hw/x1/gate_driver.kicad_sch`, `power_input.kicad_sch` (C7); `docs/reference/hardware.md`; `fw/bldc_servo_control.h` 1790. moteus commit `dfd74db6`.
- Type: maker's specification, code and schematic reading; the 0.9 ms is an estimate.
- Confidence: high for the limits, low for the 0.9 ms.
- Affects: switch/REPORT finding 4; switch/failures finding 5, which names only the 4 V limit.

**2. The chip recovers by itself. moteus does not.**
- Value: the chip releases its fault line when voltage returns. The firmware checks that line every control cycle. One low reading sets fault 33. In fault it ignores every new command except stop.
- After a stop, the next command runs the drive's start-up calibration again.
- So a dip of tens of microseconds below 6.8 V can end as a limp joint. Our stop board would then close the brake.
- **There is a second latch at the top.** The firmware compares one unfiltered supply reading with its maximum, 47.8 V in our settings. One reading above it sets the overvoltage fault.
- Source: TI SLVSDY6A section 8.3.6.1 and table 6; `fw/drv8323.cc` 483–500; `fw/bldc_servo_control.h`, `ISR_MaybeChangeMode` and lines 1781–1793; `fw/bldc_servo.cc` 1025; `docs/troubleshooting/gate-driver-faults.md`; 47.8 V from `joint/outside/data.py`.
- Type: maker's specification, code reading. Confidence: high.
- Affects: ROBOTSTOP, WHOLELEG, any patch list for our firmware.

**3. In the base case the neighbours stay on, but a fast one loses control of its current.**
- Value: 15.6 V is above all three limits, so they should stay switched on.
- The drive scales its output by a supply reading filtered at 2 Hz. For the whole dip it still assumes 37.8 V. Real output drops to 15.6 ÷ 37.8 = 41% until the current loop corrects it.
- **Still joint:** holding needs 14 A × 27 mΩ = 0.4 V. It has room, and the error is a few amperes.
- **Speed limit:** at 12 rad/s the motor turns at 180 rad/s and generates 0.083 ÷ 1.5 × 180 = 10.0 V peak per phase. A 15.6 V supply can make at most 15.6 ÷ √3 = 9.0 V. Above about 10.9 rad/s at the joint, the motor pushes current back.
- **Jolt, short dip:** at 12 rad/s and 14 A, a 0.5 ms dip takes the current about 107 A *below* the request. When the supply returns it swings to about 60 A *above*.
- Working: the output starts 0.59 × 10.4 = 6.1 V short. With the loop slowed to 41%, the peak error is 17.6 A per volt, at 0.48 ms. The command has by then risen to about 19 V, so 11 V too much appears when the supply returns.
- **Jolt, long dip:** the command climbs towards the firmware's cap of about 21.8 V. The step back is then up to 12.8 V × 11.5 A per volt = about 150 A.
- The motor's own speed changes little: 60 A × 0.083 × 0.5 ms ÷ 0.00057 kg·m² = 4 rad/s of 180, or 2%. The worry is current and gear load, not position.
- Limit: an ideal, linear current loop at 600 Hz, with instant supply steps. Real steps are slower, which lowers these numbers.
- Source: `fw/bldc_servo_control.h` 589, 871–875, 1133–1149, 1901; motor and loop values in `joint/outside/data.py`.
- Type: code reading, estimate. Confidence: high for the 2 Hz scaling, medium for the speed limit, low for the currents and for "stay on", because the resistances are guesses.
- Affects: SHORT, switch/REPORT finding 4 and card A.

**4. Published work finds the same pattern, and prefers fast electronic switching for voltage.**
- **Car network study.** In a 14 V network, healthy loads fell below 5 V for more than 150 ms with melting fuses. With electronic fuses their capacitors kept them in range.
- In a smaller network the fuse melted after about 5.5 ms, and a healthy load then peaked near 34 V. The electronic fuse also kicked, to slightly over 29 V.
- The authors conclude that electronic fuses are preferable overall for voltage stability.
- Electronic fuses had their own faults. One network still dipped to about 5 V for up to 100 µs. One electronic fuse tripped another, in simulation and in the laboratory. Melting fuses did not do that.
- Limit: mostly simulation at 14 V. The fuse model and the false trip were checked on a bench.
- Source: Gerten and others, IEEE Trans. Transportation Electrification, 2023, [DOI](https://doi.org/10.1109/TTE.2023.3308290), [authors' copy](https://bs.etit.tu-dortmund.de/storages/bs-etit/r/Dokumente/Veroeffentlichungen/2023/FINAL_VERSION_Website.pdf) pp. 1, 4–7. Type: simulation, partly measured. Confidence: medium for our use.
- **Industrial drives.** Danfoss warns that on a shared supply the fuses take time to clear. Healthy inverters fall below their undervoltage trip, and everything stops. Fuses of other equipment often burn too.
- Its remedy is to split the supply with an electronic cutter, listed at under 5 µs. It still requires supply fuses with that cutter.
- Source: [Danfoss DKDD.PB.102.B2.22](https://assets.danfoss.com/documents/241100/BE445847900037en-US0101.pdf), cover and sections 3.1 to 3.3. Type: vendor claim, from the seller of the cutter, for much larger machines (465 to 1,100 V). Confidence: medium.
- What we take from both: fuses alone are not enough for the neighbours. Something must handle the dip, either firmware or a fast switch.
- Affects: SHORT, STOPBOARD.

**5. A 30 A class T fuse looks right for one heavy joint, on paper.**
- Value: it carries 45 A for about 300 s and 100 A for about 1 s on the average curve. The joint's peak is 41 to 43 A. It is rated 160 V and breaks 20 kA of direct current.
- **The arc is probably short.** Mersen says UL 248 tests fuses with a circuit time constant of 10 ms or more at high current. For low-current tests the formula 0.5 × (current)^0.3 gives about 4 ms at 1,112 A. Ours is 0.06 ms, far gentler. If the arc holds 75 V (a guess), 2 µH × 1,112 A ÷ (75 − 37.8) V = 60 µs.
- **Selectivity against a 60 A branch fuse is unverified.** The melting doses are 576 and 1,600 A²s, a ratio of 2.8. The arc could use up that gap. Eaton's ratio table for this pair could not be read.
- In its favour, the branch fuse does not carry the capacitor current from drives on its own branch.
- Limit: the joint's heating-average current is unknown. It must stay below 30 A with room to spare.
- Source: [Eaton 1025](https://cdn.eicom.ru/media/PDF/593846.pdf), Dec 2016, p. 1 (read from the stored copy; the link is the one in the project source list, `studies/short/sources.tsv`, not reopened); curve values from `studies/short/branch.py` 16; peak from switch/REPORT finding 6; [Mersen CPN1](https://www.mersen.com/sites/mersen_ca/files/2018-11/TT-CPN1-Fuse-Operation-Under-DC-Conditions-EN.pdf), section 4.
- Type: maker's specification, maker's guidance, estimate. Confidence: high for ratings, medium for fit and for a short arc. Eaton's sheet gives no time constant for this fuse.
- Affects: SHORT fuse table, STOPBOARD 226.

**6. Common 80 V blade fuses look too weak here.**
- Value: Littelfuse's 30 A, 80 V blade fuse breaks 1,000 A. Case A is 1,112 A, before any capacitor current. Its melting dose is listed as 1,500 A²s, 2.6 times the JJN-30.
- Source: distributor listings and a 2012 catalogue copy, seen only as search text (part 166.7000.5302). The maker's sheet refused us. The file `littelfuse_fks_ato_80v.pdf` in the datasheet library is a saved web page, not a data sheet. Do not cite it.
- Type: vendor claim. Confidence: low until the sheet is read. Affects: any later parts list.

**7. A switch is far faster, but ours is not proven.**
- Value: our branch switch opens at most 1.6 µs after its trip level. If about 700 A flows for 3 µs, that is 2.1 mC. One neighbour's 1.2 mF drops 1.7 V, and five drop 0.35 V each.
- Limit: opening breaks the driver chip's 60 V/µs limit in every simulated case.
- Source: SHORT, "The branch switch may damage its own driver"; TI SLUSEE5E pp. 7, 10, as cited there. Type: our simulation, estimate. Confidence: medium.
- Affects: SHORT, STOPBOARD 322.

**8. Slowing the branch switch so a joint fuse goes first is not shown to be safe.**
- Value: its four transistors would carry about 1,112 ÷ 4 = 278 A each for about 0.5 ms. The headline 400 A pulse rating holds for at most 100 µs.
- That does not rule it out. The maker's safe-area chart has a 1 ms line that passes near 300 A at 3 to 4 V.
- By hand: about 2 V at 278 A (a guess beyond the chart's 200 A) is 556 W. The heating chart gives about 0.1 × 0.8 °C/W at 0.5 ms, so the rise is about 45 °C from a 25 °C case.
- Against it: unequal sharing, a hot start, the added capacitor current, and switching off over 1,000 A into cable inductance.
- The 0.25 mΩ sense resistor would also see 0.278 V, against a 0.3 V limit on the driver chip. Capacitors on *other* branches would add current and could pass that.
- Source: [TI SLPS414B](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf) p. 1, figures 1, 2 and 10, read by eye; 0.3 V from SHORT, citing TI SLUSEE5E p. 7; `studies/short/branch.py`. Type: maker's specification, estimate. Confidence: medium that it is not ruled out, low that it works.
- Affects: WHOLELEG 217, which suggests a fuse or trip per drive.

**9. A fuse passes braking current both ways until it blows. Then it hides the clamp.**
- Value: a fuse needs no driver, no precharge and no direction choice.
- If it blows by mistake on a healthy braking joint, that joint loses the branch clamp.
- One published fix is a power diode across the fuse, pointing from drive to supply. In a short it stays off, so it does not feed the fault.
- Source: D. Kohanbash, [Robohub](https://robohub.org/where-to-place-fuses-and-how-to-protect-your-robot-and-motors), 2 August 2015. The remark about the short is ours. Type: expert opinion, estimate. Confidence: medium.
- Affects: LATEST (blown-fuse rows), REGEN.

**10. We found no published test of this on a robot.**
- We looked for neighbour voltage when one motor drive shorts a shared battery.
- Four searches: car networks, robot buses, DC grids, blade fuses. Two promising papers on DC grids could not be opened.
- Guidance does exist for cars and for industrial drives (finding 4).
- Confidence: medium. Absence from four searches is weak proof. Affects: STATUS.

## Fuse or switch at each joint?

| Question | Fuse per joint | Switch per joint |
|---|---|---|
| Hides the dip from neighbours | No with few drives: 0.3 to 3 ms plus arc. Perhaps partly with 24 on one point | Mostly, microseconds |
| Neighbours keep running | Still joints if the dip stays above about 10 V; fast joints and deeper dips need new firmware | Expected |
| Kick when it opens | 42 to 60 V in our sums | Also kicks; not worked out here |
| Cuts off the dead drive | Yes | Yes, unless the switch itself failed shorted |
| Can cut by mistake | Rarely; ageing not checked | Yes, one switch can trip another; rate unknown |
| Lets braking energy out | Yes, until blown | Only if built one-way |
| Needs power, code or tests at start | No | Yes |
| Proven here | Ratings only | No |

**Verdict: fuse for the wire, firmware for the dip and the kick, switch only if card 1 or 2 fails.** The published guidance leans more towards switches than we do. Our reason to wait is that firmware is cheaper and our switch is unproven.

## Corrections to other pages

| Page | It says | We find |
|---|---|---|
| switch/failures 5 | moteus latches under 4 V | On an x1 the gate driver trips first, at 6.1 to 6.8 V, or near 9 to 10 V if it lasts (1) |
| switch/failures 5 | Fuses alone may starve the whole robot | True for cases C and E. Not for A or D |
| switch/REPORT 4 | moteus needs 10 V | Right as a steady limit. A dip under about 1 ms may go to about 7 V without a trip, but a fast joint loses control sooner (3) |
| WHOLELEG 217 | A fuse or trip per drive might protect the others | A fuse cannot, behind the 1.6 µs switch. A slower switch is not shown to be safe (8) |

## What would change our mind

- Real resistances give a ratio under 0.36: the fuse alone is not enough.
- The arc lasts over 1 ms: neighbours must ride through much longer.
- The kick passes 54 V in a likely build: the fuse needs a clamp or a different layout.
- Firmware cannot restart cleanly after a dip: a fast switch gains its best reason.
- A drive's usual failure is not a dead short but a few tens of amperes. Then no fuse acts, and only the stop board helps.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. Dip map | 2. Ride-through firmware | 3. Fuse on the bench |
|---|---|---|---|
| Question | How deep and long is the dip, and how high the kick, across real batteries and cables? | Can a moteus drive resume after a dip and a kick without a stop command? | How long does a JJN-30 take to clear, arc included, and how high is the kick? |
| Why it matters | Decides fuse or switch | Removes the main harm (findings 2 and 3) | The sheet does not say |
| Method | Circuit model: battery 5 to 45 mΩ; 1, 5 and 23 neighbours; 1 and 2 µH shared; capacitor series resistance 0, 20 and 50 mΩ; one drive shorted; fuse with arc, against a fast switch | In the emulator: (a) pull the fault line low for 0.05, 0.5, 3 and 20 ms; (b) step the supply 37.8 to 15.6 V and back, joint still and at 12 rad/s; (c) add one reading above 47.8 V. Patch: transistors off, wait, resume the old command, give up after a set time. Also try scaling by the existing 1 ms supply reading (`filt_1ms_bus_V`) | Outside laboratory with rated equipment, no motor or joint. Record current and the voltage on 1.2 mF beside it. Record arc time apart from melting time |
| By hand | Case A: 15.6 V; melts at 0.5, 0.3 and 0.1 to 0.2 ms; kick 47 to 60 V with one neighbour | Stock: fault 33 every time in (a), overvoltage fault in (c). Fast joint in (b): about −107 A, then +60 A after 0.5 ms. Still joint: a few amperes. Patched: under 0.001 rad for 3 ms | 0.5 ms melting at 1,100 A; arc about 0.06 ms if it holds 75 V |
| Would change our minds | Under 10 V in likely builds, or over 54 V | Loss of angle, over 100 A when the supply returns, or a hidden real fault | Arc over 1 ms, or over 54 V |
| Load, priority | light, 1 | heavy, 1 | hardware, 3 |

## What remains unknown

- The resistance of a shorted moteus. 4 mΩ is a guess, and so is every lead.
- How often drives fail as a dead short.
- The arc time and the selectivity of JJN-30 under JJN-60.
- The current on the x1's 12 V rail, so how long 22 µF lasts. A ceramic part also holds less than its label at 12 V.
- Whether the gate driver keeps its settings through a dip.
- How much current fast neighbours feed into the short. Above about 10.9 rad/s they do push current back in case A.

## Sources opened

- TI SLVSDY6A (DRV8353); TI SLPS414B (CSD19532Q5B); Analog Devices MAX17760 rev 0 (saved to the datasheet library); Eaton 1025, p. 1.
- Molicel P45B cell resistance (public product sheet, version 1.2), through [battery/fuses](../battery/fuses.md), finding 1.
- moteus source and x1 schematics, commit `dfd74db6`.
- Gerten and others 2023, authors' copy; Danfoss DKDD.PB.102.B2.22; Mersen CPN1; Kohanbash 2015, through a page-to-text tool.
- Project: [switch/REPORT](../switch/REPORT.md), switch/failures, battery/fuses, [SHORT](../../topics/SHORT.md), WHOLELEG, `joint/outside/data.py`, `studies/short/branch.py`, `studies/regen/bus.py`.
- **Not opened:** Littelfuse 80 V sheet; Eaton's fuse ratio table; "Fuse-based short-circuit protection of converter controlled" grids (Ravyts and others); a Nottingham 2021 paper on fuse tripping in DC grids.

## Changed after review

| Review point | Settled how | Change |
|---|---|---|
| A. Fast neighbours lose control | Accepted. The 2 Hz scaling and voltage cap were re-read in the code | Opening, sum 4 and finding 3 now separate still and fast joints |
| A. Jolt of about 150 A | Partly accepted. That needs a dip long enough for the command to climb to its cap. For 0.5 ms our hand solution gives about −107 A, then +60 A | Both numbers given, low confidence |
| B. Capacitors help melt the fuse | Accepted, sums redone. Added the effect of series resistance | Second table in sum 3; opening now says 0.3 to 0.6 ms |
| C. Kick may pass 54 V | Accepted. 60 V recomputed; 2 µH confirmed in the project's model. The x1's 51 V diode was not counted | Sum 5 is a table; opening warns of it |
| C. Overvoltage latch | Accepted, seen in the code | Finding 2, card 2 |
| D. Published guidance leans to switches | Accepted. Both documents re-read. Danfoss also still requires fuses with its cutter | Findings 4 and 10, verdict |
| E. Arc probably short, selectivity open | Accepted. Mersen section 4 read; Eaton's ratio table still unread | Finding 5 |
| F. Blade fuse evidence weak | Accepted. The saved file is a web page | Finding 6 says "look" and warns about the file |
| G. "Cannot slow the switch" not proven | Accepted. TI's charts read by eye | Finding 8 now says "not shown to be safe" |

Kept as they were, since the review agreed: the five dip cases, the 0.36 ratio, the battery-only melting times, the three low-voltage limits and the joint drop.
