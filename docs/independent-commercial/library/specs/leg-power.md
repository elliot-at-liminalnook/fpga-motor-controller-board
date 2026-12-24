# One leg's power: fuse, contactor, two branches, clamps and the last cut

**Proposal, not an owner decision.** 2026-12-23, corrected the same day after a [review](leg-power-REVIEW.md). Reading and hand sums only. Nothing was drawn, bought, built, simulated or measured for this page. Project numbers are our simulation or estimates.

## Purpose

This page says how battery power reaches the six drives of one leg, and how it is taken away again. It must keep a short from burning wire, keep braking energy under the drives' voltage limit, and leave the neighbours powered when one joint stops. It does not stop a joint: the brake and the reset lead do that.

## The answer

- **Order:** battery, main fuse, hand disconnect, contactor, star point, then two fused branches. One branch feeds the three hip joints. The other feeds knee and ankle.
- **Each branch has its own clamp and its own brake supply,** on the drive side of its fuse.
- **No transistor switch in the first version.** The one we have on paper breaks its driver chip's limit when it opens a short. The contactor is the only cut, so a cut always takes the whole robot.
- **One stopped joint therefore cuts nothing.** The robot stands and keeps balancing. The supply goes only when the whole robot locks.
- **Brakes always close before the contactor is told to open,** also for a stuck clamp.
- **Left blank on purpose:** battery, main fuse size, precharge resistor, plugs. Each needs a number we do not have.
- **Needs the owner's decision:** if a joint's reset fails, should the whole robot lock at once (P29)? That may fell a stepping robot.

```text
battery - MAIN FUSE - HAND DISCONNECT -+- CONTACTOR ------------+- star -+- FUSE A - lead -+- hip roll, hip pitch, hip yaw
                                       |                        |        |                 +- clamp A
                                       +- precharge switch, R --+        |                 +- small fuse, diode - 24 V for these brakes
                                       |                                 +- FUSE B - lead -+- knee, ankle pitch, ankle roll
                                       |                                                   +- clamp B
                                       |                                                   +- small fuse, diode - 24 V for these brakes
                                       +- small fuse - 24 V for the contactor coil, and the logic
```

**Words.** *Contactor*: a large relay for the main supply. *Hand disconnect*: a switch a person can open under load. *Precharge*: filling the drives' capacitors slowly through a resistor before the contactor closes. *Clamp*: a transistor and resistor that burn energy sent back by braking motors. *Star point*: where the branches split. *Tap*: the wire from a branch to one drive. *I²t*: current squared times time, in A²s, the melting dose of a fuse. *RMS current*: the steady current that heats as much. *String*: nine cells in series. *Resting voltage*: battery voltage without load. *LOCK*: all brakes close, then every drive is reset, then the supply opens ([stop button](../followup/stop-button.md)). *Bad day*: weak motor, hot winding, double friction, empty battery.

## What one leg asks for

| Quantity | Value | Sum or source |
|---|---:|---|
| Drives | 4 heavy, 2 arm-size | [ROBOTPACK](../../topics/ROBOTPACK.md) |
| Highest draw, one branch | **88 A** | 82 A for two heavy joints ([switch](../switch/SECOND.md), change 5) + 23 / 4 = 6 A |
| Highest draw, whole leg | **176 A** | 2 × 88. A bound: nobody has simulated it |
| Capacitors, one branch / leg | 2.9 / 5.7 mF | 1.2 mF a heavy drive, 0.47 mF an arm-size one (assumed) |
| Capacitors, whole robot without fingers | 17.1 mF | 8 × 1.2 + 16 × 0.47 |
| Highest returned power, one branch | **1,437 W** | 2 × 704 + 57 / 2, at 15:1 |
| Energy one clamp may get | **165 J** | 154 J at 14:1, plus 6 to 8% ([battery](../battery/SECOND.md)) |
| RMS current of any joint | **unknown** | This blocks the final fuse and plug choice |

## Requirements

"Check" is how a later builder proves the line. Paper checks come first.

### Fuses, leads and the hand disconnect

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| P1 | Main fuse at the battery's plus terminal, before the contactor and any plug | At most 100 mm of unfused lead (our choice) | A short before the branch fuses has nothing else to melt | Mersen guide pp. 12, 13; three votes of three in [battery](../battery/SECOND.md) | Drawing; ruler |
| P2 | Main fuse size | **Blank.** Class T family. At least 1.25 × RMS current. In a short at the star it must *finish* clearing, arc included, in under 6 ms at the lowest pack voltage (our choice: half the contactor's 12 ms) | Depends on pack and cable | [battery](../battery/SECOND.md); [current](../followup/battery-current.md) | Pack resistance, then the maker's **clearing** curve |
| P3 | Two branches per leg: hip roll, hip pitch, hip yaw / knee, ankle pitch, ankle roll | Never the knee with hip roll. Never both legs on one branch | 9 of 39 robots fell, against 23 of 39 for a whole limb. Those runs cut a **frozen** drive's branch *early*, foot in the air. They stand in for a blown fuse; no fuse was simulated | [verdict](../debates/switch-per-VERDICT.md); [ROBOTSTOP](../../topics/ROBOTSTOP.md), our simulation | Drawing |
| P4 | Branch fuse: Eaton JJN-60 | 60 A, 160 V DC, breaks 20 kA DC. **RMS at most 48 A** (60 / 1.25) | At 88 A it lasts about 5 minutes. It protects the wire in a **short**. Slow heating is not proven (P6) | Eaton 1025 pp. 1, 3, curve read by eye, ±15% in current | RMS log of a real motion |
| P5 | Fuse for each joint: **not in the first version** | Later: JJN-30 for a heavy joint (RMS at most 24 A), JJN-15 for an arm-size one, at the split | They save two neighbours only if those survive the dip and the kick, which needs firmware nobody has written. They also add six ways to lose the clamp | [shorted drive](../followup/shorted-drive.md), cards 1 to 3 | Open questions 3 and 7 must both pass first |
| P6 | Branch lead | At least 5.26 mm² copper (10 AWG), at most 1 m each way. Insulation limit not passed at 88 A for 5 minutes, in the real bundle | A thinner wire is not covered by a JJN-60. At 88 A each metre of wire makes 88² × 0.0033 = 25 W | [SHORT](../../topics/SHORT.md), short circuits only: "We did not check steady heating" | Resistance at 20 °C: at most 6.6 mΩ out and back. Heating test on a bench supply |
| P7 | Tap to one joint, about 0.5 m | Without a joint fuse: 10 AWG as well. Behind a JJN-30: at least 2.08 mm² (14 AWG) | The tap must survive the fuse ahead of it. Whether the drive's plug takes 10 AWG is **unverified** | SHORT; shorted drive, sum 1 | 3.3 or 8.3 mΩ out and back |
| P8 | Plugs | **None chosen.** Never opened or closed under power. No bare XT90PW in a branch until RMS is known | 45 A at up to 85 K of heating, contact at most 1.2 mΩ. At 88 A that is 88² × 0.0012 = 9.3 W a contact | Amass XT90PW-M sheet p. 1, precaution a; the drive maker also forbids live plugging | RMS log; then a heating test at that current |
| P31 | Hand disconnect behind the main fuse, reachable without reaching under the robot | Must break the battery current at 37.8 V. Candidate: Albright ED250, 1,000 A at 48 V DC, 250 A steady, 450 g | A welded contactor otherwise leaves no permitted way to switch off. Its maker allows breaking current in an emergency, not as a daily switch | [Albright ED250](https://intellaparts.ca/mm5/graphics/pdf/ED250.pdf) p. 1, copy at a distributor; choice unreviewed | Drawing; open it once under a dummy load |

### Contactor and precharge

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| P9 | Contactor: Sensata GV24 as candidate, A1 to the battery | Breaks 3,000 A once at 400 V. Opens in 12 ms at most | Eight strings can give 2,850 A: margin 1.05. **The main fuse must clear first** | [GV24 sheet](https://assets.rs-online.com/v1678789118/Datasheets/f6335f709bf431fe7393bfa0ceba5ca2.pdf) (28-Apr-2022) pp. 1, 2, 6; [current](../followup/battery-current.md) | Shorted-pack sum with the real pack |
| P10 | Coil on its own 24 V supply, ahead of the contactor, through a small fuse | 24 V nominal (C coil): 16 V to pull in, 32 V at most. 1.6 A for 75 ms, then 0.1 A. Applied at once, not ramped | See "Coil" below. The brake supply only wakes behind the contactor | GV24 sheet p. 2, notes 5 to 7; [stop boards](../stopboards/SECOND.md), change 7 | Coil volts at 24.8 V and 37.8 V battery |
| P11 | No extra diode or clamp across the coil | None | It can slow release and spoil breaking | GV24 sheet, note 8 | Drawing |
| P32 | Two switches in line **between** the coil and its supply, from two outputs | Each one alone must drop the contactor. Release counts from the switch, not from switching the supply off | One switch that fails closed would make every LOCK incomplete. The coil lets go only near 2 V (25 °C), so a supply that fades holds it for a long time | GV24 sheet p. 2, drop-out row. *No reference for two, design decision* | Start test: each switch alone, before precharge |
| P12 | Brake supplies stay **behind** the contactor | – | A dropped contactor then still closes the brakes | stop boards, change 7 | Start test |
| P13 | Contactor closes on measured gap, not on time | Gap across it at most 5 V, ±0.5 V (our choice). Two voltage readings, before and after | A timer set for two drives leaves six drives at 64%. [Start sequence](start-sequence.md), rule 3, says 2 V: that is for a *transistor* switch that trips at 117 A. No such trip exists here | [switch](../switch/SECOND.md), change 3 | Log the gap at closing |
| P14 | Precharge gives up | See sum 2. Then off, report, 60 s pause | A short heats the resistor without end | switch, change 3 | Start with a 10 Ω dummy load: must refuse |
| P15 | Precharge resistor | **Blank.** Ohms × standing watts at most **121 V²**, from the lowest start voltage: 5 × (29.2 − 5). At 5 Ω it must survive 286 W for 0.5 s = 143 J | Waking drives draw power, and the gap may never close (sum 2) | switch, "Undecided" | Measure one waking drive |
| P16 | Precharge off once the contactor is closed, and on every stop | – | Our program kept it on | stop boards, change 6 | Start test |

### Clamp and voltage

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| P17 | One clamp per branch, behind the branch fuse | On at 40.8 V (40.4 to 41.2), off 1 V lower | Works with the battery gone | [PACKAGE](../../topics/PACKAGE.md); [STOPBOARD](../../topics/STOPBOARD.md) | 1 ms test at every start |
| P18 | Clamp resistor | 1.0 Ω ±5%, 165 J in 0.2 s, 1.8 kW peak (1.9 kW if 5% low). TE HSC100 is first candidate | Worst parts take 1,554 W against 1,437 W: margin 1.08 | [battery](../battery/SECOND.md); TE graph reads about 360 J, start temperature not stated | Capacitor pulse test up to 165 J, no motor: [clamp](../battery/clamp.md), card B |
| P19 | Second transistor in series with the clamp, with its own driver. It opens when the resistor carries current **without cause** | Without cause, for 1 ms: (a) over 10 A while the clamp's gate is ordered off, or (b) gate on while the branch is under 39.0 V. Ignored in the 1 ms start test and in DRAIN | Otherwise a stuck clamp ends in a whole-robot stop. **Never judge by "branch current minus the drives' reports":** a healthy clamp looks the same (sum 3) | *No reference, design decision.* The 39.0 V sits between a full pack (37.8) and the lowest clamp turn-off (39.4) | Each transistor alone must stop the current at every start. Plant each fault in the supply model |
| P33 | If the resistor still carries current 1 ms after P19 acted, or P19 is missing | Full LOCK: brakes, reset, cut. **Never the contactor alone** | A stuck clamp empties the capacitors in 4 to 23 ms once the contactor is open. Brakes need 24 to 32 ms, so the joints would be limp | Sum 3 | Supply model |
| P20 | Drive limit and backup diodes unchanged | `servo.max_voltage` 47.8 V; eight SMCJ40A at each drive | Last layer. The x1's limit is 54 V | PACKAGE; maker's `hardware.md` | Read settings back |

### Brake supply

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| P34 | One 24 V brake supply per branch, behind the branch fuse, with its own small fuse | Small fuse size blank. Feeds only that branch's three brakes. At least 3.5 A | A blown branch fuse then also removes the brakes' power. A thin brake wire at the star had only the main fuse. One opening coil plus two held ones take 2.5 + 2 × 0.28 = 3.1 A; the converter in our list promises 3.0 | STOPBOARD, board drawing: 24 V behind the fuse; mayr B.8981.EN p. 15 (6.7 W held); STOPBOARD, "24 V converter" | Drawing; pull the branch fuse on the bench |
| P35 | Rides through a short elsewhere | 3 ms with the star at 13 V: a diode ahead of the converter and at least 1.1 mF on the 24 V side (sum 8) | Else one shorted drive can trip the 21.3 V watcher on every board and close all brakes | [small stop board](small-stop-board.md), R5: 21.3 V for 1 ms. The 3 ms is our choice; arc time unknown | Bench dip with six dummy coils |

### Battery limits

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| P21 | *Deleted.* It gave 19 to 20 mΩ for pack and wire at 26.1 V rest. The example here has 26.6 mΩ and never fitted it | – | That is why P22 and P36 exist: at 26.1 V rest two heavy joints cannot both reach their peak | [battery](../battery/SECOND.md), finding 1 | – |
| P22 | Robot computer limits power by resting voltage | Example, eight P42A strings: one branch at peak above **3.05 V** a cell, whole leg above **3.24 V** | Sum 1. New cells at room temperature, no fuse or plug resistance: best case | Our sum | Pack test, 1 s pulses, cold and nearly empty |
| P36 | Start only when the pack can carry a whole leg at peak | At rest at least **29.2 V** for the example pack. Blank until a pack is chosen | A start at 25 V opens the brakes and asks for "stand" half a second later (under 27.0 V for 0.5 s) | Sum 1; [robot stop](robot-stop-logic.md), rule 25, provisional | Start test at 27, 29 and 30 V |
| P23 | Charge to about 3.95 V a cell; limit braking when full, cold or hot | 35.6 V | The clamp protects drives, not cells | [current](../followup/battery-current.md), finding 8 | Pack data |
| P24 | Before buying, ask for trip current against time, and cell voltage and temperature on a bus | Must pass 88 A a branch and 176 A a leg for 0.2 s (bounds; the time is our choice). The robot's real peak is unknown | A bought pack may switch off on our peak | same, finding 7; battery, finding 5 | Seller's curve |
| P25 | Pack plug keyed by cell count. As a second check, refuse to close above 38.5 V | ±0.5 V | A 10-cell pack holds the clamp on: 42² / 1.0 = 1,764 W. **The voltage check alone misses it** below about 3.85 V a cell. At most 39.0 V stays under the lowest clamp turn-off, 39.4 | [clamp](../battery/clamp.md), finding 6; not voted on | Wrong pack must not fit; start test with a set voltage |

### When the supply goes

| No. | Requirement | Value and tolerance | Reason | Source | Check |
|---|---|---|---|---|---|
| P26 | One stopped joint, reset confirmed: brake and reset it, **leave the supply on without time limit** | No automatic LOCK. A person supports the robot, then presses the red button | 2 of 76 robots fell this way, 45 of 76 when everything braked. After a 10 N·s bump 2 of 24 fell, against 24 of 24 braked | [robot stop](robot-stop-logic.md), rules 4 and 7, our simulation | Whole-robot run, question 4 |
| P27 | Never cut in the same moment as a reset | At least 3 ms after it; 3.2 to 5.3 ms by design | A stuck drive could otherwise push the supply very high | [RESETSTOP](../../topics/RESETSTOP.md), rule 2 | Log both edges |
| P28 | Neither branch current alone nor movement at 9 ms may order a cut | Paper list, one line per fault: shorted drive, frozen drive, pushing drive, falling joint, stuck clamp, stuck reset lead; expected order beside each | Sensor offset is 0.8 A; holding a load draws 0.21 A. A joint falling onto its brake moves too | switch, change 2 | Walk the list through the state table |
| P29 | Reset **not** confirmed: whole-robot LOCK at once. **Owner's decision; must stand the same way in [robot stop](robot-stop-logic.md)** | Reset pin above 0.99 V at readback, or the joint still moves 60 ms after its brake order | A pushing drive beats a nominal brake and reaches the end stop in a fraction of a second (sum 7). Waiting 1 or 3 s helps nothing | Limits: STOPBOARD; `stopboard.c` looks 45 ms after a reset. 60 ms is our choice | Virtual joint, question 11 |
| P30 | A later branch cut: two per leg. It must break 110 A at 42.3 V, conduct backwards to the clamp and battery, and survive what the branch fuse lets through | 110 A = 1.25 × 88. Let-through at least 1,600 A²s | Then a failed reset costs one branch, not the robot | [verdict](../debates/switch-per-VERDICT.md); sum 6 | Paper first |

**On a short the cut may not wait.** Here the branch fuse does that, not a switch.

**Coil.** A full pack is 37.8 V, an empty one 24.8 V under load. The GV24's 12/24 V electronic coil allows 36 V, its 24 V coil 32 V. Its 48 V coils need 32 or 40 V to pull in. So none covers our range directly.

## Hand sums, worst cases

**1. Voltage.** Eight strings: 144 / 8 = 18 mΩ slow, plus 2 mΩ shared (guess), plus 6.6 mΩ in each branch lead, plus 8.3 mΩ in a 14 AWG tap. The drives need 24.55 V. Computer, brakes and fans take 8 A.
- One branch at peak: (88 + 8) × 0.020 + 88 × 0.0066 + 41 × 0.0083 = 1.92 + 0.58 + 0.34 = 2.84 V. Rest at 27.4 V, or 3.05 V a cell.
- Whole leg: 184 × 0.020 + 0.58 + 0.34 = 4.60 V. Rest at 29.2 V, or 3.24 V a cell.
- 10 AWG taps save 0.2 V. Fuses and plugs cost more on top; their resistance is unverified.
- **Lead length is a power limit, not a detail.** Lead and tap take 0.92 V, a third of the first sum.

**2. Precharge.** The gap at which charging stalls depends on what the drives draw. At the lowest start voltage, 29.2 V, a 5 V gap allows 5 × 24.2 / R watts. Heat and time are worst at 37.8 V: 37.8² / R, and 2.02 × R × C.

| Resistor | Allowed draw at a 5 V gap | Per drive, leg of 6 | Per drive, 24 drives | Heat in a short | Time to a 5 V gap, no draw: leg / robot | Give up after (our choice): leg / robot |
|---:|---:|---:|---:|---:|---:|---:|
| 15 Ω | 8.1 W | 1.3 W | 0.34 W | 95 W | 174 / 519 ms | 400 ms / 1 s |
| 5 Ω | 24.2 W | 4.0 W | 1.0 W | 286 W | 58 / 173 ms | 250 / 500 ms |

- Nobody has published a moteus drive's draw while waking or in reset. One project page guesses 5 W for a running board. **At 5 W both resistors fail, even for one leg** (30 W against 24.2).
- Closing on a 5 V gap gives roughly 120 to 230 A for well under 1 ms. That is a few A²s against 1,600 for a JJN-60. The contactor sheet asks for a precharge circuit but gives no limit for closing current.

**3. Clamp.** Weakest case: 40.4² / 1.05 = 1,554 W. Need 1,437 W. Largest resistor at the usual threshold: 40.8² / 1,437 = 1.16 Ω.
- *Why P19 may not compare currents.* At 41 V, drives returning 1,437 W report −35 A. The healthy clamp draws 41 A. The branch sensor reads +6 A. The difference is 6 + 35 = **41 A**: always the clamp's own current. A "20 A for 20 ms" rule therefore opens healthy clamps.
- *When a healthy clamp stays on that long.* Only if more than about 39.8² / 1.0 = 1,580 W comes back, so the voltage never falls to the turn-off level. One branch gives 1,437 W and makes its clamp chop on and off. Two branches together, with a battery that refuses charge, can do it. Stored robot runs return at most 8.5 A, about 350 W. So it is rare, but it strikes in the hardest braking. Our supervisor program and its model use the old rule (last table).
- *Stuck on, full battery:* 37.8² / 1.0 = 1,429 W. P19 ends it after 1 ms: 1.4 J.
- *P19 fails too, full LOCK:* 1 + 1 + 73 = 75 ms, so 107 J. Under the 165 J the resistor must take anyway, if it was cool.
- *Contactor alone instead:* from 37.8 to 10 V takes 1.33 × R × C, or 4 ms for one branch and 23 ms for the robot. Brakes ordered at the same time grip after 24 to 32 ms, and later if their supply only fades. **So P33 forbids it.**
- *Series fuse instead of P19:* at 1 Ω, joules equal A²s. It must pass 165 A²s many times and open before 360. That is 2.2 to 1, too narrow for a curve read to ±30%.

**4. One drive shorts, eight strings.** Fast pack resistance 11.25 + 2 mΩ, branch lead 6.6, tap, short 4 (guess).

| | No joint fuse, 10 AWG tap (first version) | JJN-30, 14 AWG tap |
|---|---:|---:|
| Total resistance | 11.25 + 2 + 6.6 + 3.3 + 4 = 27.2 mΩ | 32.2 mΩ |
| Current, full battery / rest at 26.1 V | 1,392 / 961 A | 1,175 / 811 A |
| Star point, which the other branch sees | 19.4 / 13.4 V | 22 / 15.3 V |
| Same branch | lost | 14.5 / 10.0 V |
| Fuse melts | 1,600 A²s: 0.83 / 1.7 ms | 576 A²s: 0.42 / 0.88 ms |

- moteus needs 10 V. The other branch keeps it in every column. Arc time comes on top and is unknown.
- **Survival is not control.** A fast neighbour may be jolted, and the kick when the fuse opens may pass 47.8 V and latch a fault. Firmware must ride through both.

**5. LOCK.** Brake at 0, reset at 45 ms (34 to 56), coil off 4 ms later (3.2 to 5.3), contactor open within 12 ms. Typical 61 ms, longest 73.3 ms.

**6. Why no transistor switch may wait for the fuse.** A short at the start of a branch lead can draw up to 2,850 A. Four transistors would share 712 A each. Each is rated 400 A for at most 100 µs. A contactor of the GV24's class (4,000 A for 20 ms) survives, but weighs 0.44 kg.

**7. A drive that ignores its reset.** The harm is the end stop, not the brake's heat. Inertia 0.31 kg·m² at the joint, friction and weight ignored.
- Motor peak: 62 A × 0.083 = 5.1 N·m, or 77 N·m at the joint. Before the brake grips that is 249 rad/s². After 32 ms: 8 rad/s and 0.13 rad.
- Then a nominal 4 N·m brake still loses by 1.1 × 15 = 17 N·m: 55 rad/s² more.
- LOCK ordered at once, power gone after 73 ms: 0.13 + 8 × 0.041 + ½ × 55 × 0.041² = **0.5 rad**. Noticed only by movement after 60 ms, power gone at 133 ms: **1.2 rad**.
- So even an instant LOCK is late. Waiting 1 to 3.6 s means the end stop for certain. It takes two faults (deaf drive, broken reset). The maker allows the brake to be up to 75% stronger, and 7 N·m would hold. Confidence: medium for the direction, low for the angles.

**8. Holding the brakes up through a dip.** A held coil takes 6.7 W, or 0.28 A from 24 V. Three take 0.84 A. From 24 to 21.6 V in 3 ms needs 0.84 × 0.003 / 2.4 = **1.1 mF** a branch, 2.1 a leg, 8.4 for the robot. The price: when all power fades, the brakes may close up to about 13 ms later, ½ × 1.1 mF × (24² − 8²) / 20 W, unless the 21.3 V watcher acts first.

## States and timing

| State | Contactor | Precharge | Drives, brakes | Leaves when | Limit |
|---|---|---|---|---|---|
| OFF | Open | Off | Reset, closed | Start asked, battery at rest 29.2 (P36) to 38.5 V | – |
| TEST | Open | Off | Reset, closed | Star point under 5 V; coil supply good; each coil switch proved (P32) | 100 ms, else OFF |
| PRECHARGE | Open | On | Reset, closed. Brake supplies wake, no coil on | Gap under 5 V | P14, else OFF with fault |
| CLOSE | Closing, 20 ms at most | On, then off | Reset, closed | Gap under 0.5 V | 50 ms, else OFF with fault |
| CLAMP TEST | Closed | Off | Reset, closed | Each clamp transistor alone passes no current; both together do for 1 ms | Else OFF |
| ON | Closed | Off | As ordered | See the next table | – |
| JOINT STOPPED | Closed | Off | Bad joint braked and reset; others balance | LOCK cause, or a person | **None** |
| LOCKING | Opens 49 ms after the brakes, up to 12 ms more | Off | Closed, then reset | Contactor open | 74 ms |
| DRAIN | Open | Off | Reset, closed | Clamps on 10 ms: star point under 5 V | If not under 5 V: contactor welded, no restart |

| While ON or JOINT STOPPED | Goes to |
|---|---|
| One joint stops, reset confirmed | JOINT STOPPED |
| Reset not confirmed (P29) | LOCKING |
| A second leg joint stops, or a branch fuse opens (three joints) | LOCKING, because robot-stop rule 14 ends the sign of life. **Not settled there:** the 9 of 39 in P3 were counted with "foot down, then stand" |
| A clamp was switched off by P19 | Stay on, ask for "stand", no restart |
| Clamp current goes on (P33), red button, silence | LOCKING |
| Under 27.0 V for 0.5 s under load | Ask for "stand" (robot stop, rule 25) |

- **DRAIN by hand:** 2.9 mF × 1.0 Ω = 2.9 ms. From 37.8 to 5 V takes 2.02 × 2.9 = 6 ms. A welded contact costs 1,429 W × 10 ms = 14 J in each clamp, which is safe.
- **Nothing restarts by itself.** After any reset the drive has lost its turn count.

## Failure table

| What fails | Who notices, when | What happens | What is left |
|---|---|---|---|
| Short at a drive | Branch fuse, about 0.8 to 1.7 ms plus arc | Three joints lost. Their boards miss the health pulses and close the brakes; the brake supply dies too | 9 of 39 robots fell in the nearest simulation. The other branches dip to 13 to 19 V |
| Short in a branch lead | Branch fuse, about 0.2 to 1 ms plus arc | Same. The star may fall close to 0 V; P35 carries the other brakes | Other drives may switch off in the dip and latch a fault. Not simulated |
| Short in a brake wire | Its small fuse, or the coil current check | That branch's brakes close | Three joints braked: see the state table |
| Short at the star point or contactor | Main fuse, about 2 ms with eight strings, full | All power gone, all brakes close | A stepping robot probably falls |
| The same, weak or empty pack | JJN-200 example: 0.5 to 1 s at 687 A | Cable and cells heat | Why pack and fuse are chosen together |
| Slow overload, 48 to 88 A | Computer, by RMS sum | Asks for less work | The fuse alone waits minutes; wire heating unproven |
| Loose plug arcing | **Nobody** | Local heat, current below normal | No fuse sees this |
| Branch fuse opens while braking | Branch voltage | Clamp still holds: 42.0 V in simulation | Three joints stop |
| Same, and the clamp is dead | Drives, overvoltage | 52.6 V in simulation: drives let go | Diodes, brakes |
| Clamp never switches on | Start test | Other clamps help while the branches are joined | No restart |
| Clamp stuck on, any battery level | P19, 1 ms | Series transistor opens, 1.4 J | Branch has no clamp: ask for "stand" |
| Clamp stuck on, P19 missing or also stuck | Resistor current, 1 to 2 ms | LOCK, 107 J | Whole robot braked, then off |
| Resistor current sensor dead | Start test: the 1 ms pulse shows no current | No start | During work: a stuck clamp is then unseen |
| Contactor welded | DRAIN, at every stop | Supply stays on; brakes and resets still hold | No restart. Hand disconnect (P31), **only with the robot held** |
| One coil switch stuck closed | Start test | The other one still opens | No restart |
| Contactor opens by mistake | Battery and star voltage | All drives lose power in roughly 0.1 s; brakes close when their 24 V passes 21.3 V, or as it fades, perhaps 90 to 120 ms or later | Probably a fall |
| Coil supply dies | same | same | One more single point of failure |
| Contactor opens during braking | – | Current runs the "wrong" way through it; clamps take the energy | The sheet asks to confirm breaking in that direction (p. 6) |
| Precharge resistor open or too hot | Time limit | No start | – |
| Precharge switch stuck on | TEST: star point is not 0 V | No start | It feeds at most 2.5 A (15 Ω) or 7.6 A (5 Ω) |
| Reset of one drive broken, drive healthy | Reset lead readback, at once | LOCK if P29 is accepted | A stepping robot may fall |
| Same, and the drive pushes | Readback or movement | Fights the brake until LOCK: 0.5 to 1.2 rad by hand (sum 7) | Only a stronger brake or a quick branch cut really helps |
| Shorted motor transistor | Watcher | Brake and reset. **No supply cut ends its drag** | Needs the brake to win |
| Battery protection opens | Battery voltage | As "contactor opens by mistake" | Ask for its curve (P24) |

## What it costs

- **Parts for one leg:** 2 branch fuses, 2 clamps (each with two transistors in series, comparator, two drivers, resistor, current check), 2 brake supplies (each with fuse, diode, 1.1 mF). **Shared by the robot:** main fuse, hand disconnect (0.45 kg), contactor (0.44 kg, 2.3 W), its 24 V supply and two coil switches, precharge resistor and switch, two voltage readings. Branch current sensors serve only the RMS log.
- **Money:** not given. No price or stock for fuses, contactor, disconnect or resistor has been read.
- **Hours:** the project estimates 162 hours for a branch board, or 202 with an expected replacement ([STOPBOARD](../../topics/STOPBOARD.md)). That board includes the transistor switch we leave out, and not the coil supply or P19. We have no split, so treat 162 as unproven here.
- **Heat:** 88 A in one branch lead: 88² × 0.0066 = 51 W, for as long as the peak lasts.
- **Failure modes added:** two branch fuses and two brake fuses that can open by mistake, each stopping three joints. One contactor that can weld or drop out, one coil supply that can die, two clamps that can stick or go missing, two brake supplies instead of one.

## Deliberately left out

- **A switch per joint.** Our fall counts do not support one; brake and reset did the work.
- **Joint fuses, for now.** See P5. The gain on paper is 5 instead of 9 of 39 falls, and those ranges overlap.
- **A timer that locks the robot after one stopped joint.** The robot stop page forbids it. The [switch count](../switch/SECOND.md), change 2, wants a late cut after *every* reset; that assumed a cut that takes one branch, which we do not have.
- **The TPS48111 transistor switch.** Its supply pins allow 60 V/µs; we simulate 196 or more.
- **Any electronic trip on the branch.** With one, fuses would never act.
- **Cell voltage or temperature as a stop signal.** The robot computer uses them; the stop logic assumes the battery refuses charge.
- **A thermal cut-out as clamp protection.** Too slow.
- **Arc detection, and strength against a hard landing.** No evidence either way.
- **The single test joint.** Its bench supply limits the current; see the small stop board page.

## Open questions and the cheapest test

| No. | Question | Cheapest test | By hand | Would change this page | Load, priority |
|---|---|---|---|---|---|
| 1 | What does a moteus x1 draw while waking and in reset? | One drive on a current-limited bench supply, no motor | 1 to 5 W | Over 4.0 W: precharge the branches in turn | hardware, 1 |
| 2 | RMS current of each branch in real motions? | Save branch currents in existing robot runs | Robot total under 15 A | Over 48 A a branch or 24 A a joint | heavy, 1 |
| 3 | Do neighbours survive the dip and the kick? | Circuit model of sum 4, both columns, arc 0 to 1 ms | 13.4 V at least on the other branch | Under 10 V or over 47.8 V | light, 1 |
| 4 | After one stopped joint: keep balancing, or lock after 3.2 s? | Whole-robot run, 10 N·s bump at 5 s, with and without the timer | The lock falls far more often | Equal falls | heavy, 1 |
| 5 | Can a small contactor be the branch cut? | Read data sheets for P30 | Exists, weight unknown | None under about 0.2 kg | reading, 2 |
| 6 | Does P19 as now written ever trip on healthy braking, and does the old rule? | Supply model: battery refuses charge, four clamps between 40.4 and 41.2 V, 165 J into one; repeat with one silent drive | Old rule trips at 20 ms. New rule never | New rule trips, or old rule does not | light, 1 |
| 7 | Does a JJN-30 clear before a JJN-60 melts? | Ask the fuse maker for total clearing I²t at 38 V DC | 576 against 1,600 A²s, melting only | Clearing under 1,600 A²s: joint fuses become possible | question, 2 |
| 8 | Does the contactor break returned current, and what may it close on? | Ask its maker | At most about 35 A returned per branch | A limit below that | question, 2 |
| 9 | Is 165 J enough? | Rerun a hard landing with one low clamp threshold | A reviewer cites 196 J over four clamps | Over 300 J in one | light, 2 |
| 10 | Does the brake supply survive a drive short, and how fast do brakes close if only the contactor drops? | Circuit model with 0.1 to 3 mF, packs at 26.1 and 37.8 V. Then bench: real capacitors, no load on the joint | Trips below about 1.1 mF a branch; 90 to 120 ms or more | Rides through with 0.1 mF; or over 150 ms | light 1, then hardware 2 |
| 11 | How far does a pushing drive get against the brake? | Virtual joint: broken reset, brake at 3.6, 4 and 7 N·m, power gone at 0.07, 0.13, 1 and 3.6 s | 0.5, 1.2 rad, end stop, end stop at 4 N·m; it stops at 7 | Under 0.2 rad at 0.13 s | light, 1 |

Questions to makers and any purchase need the owner's decision.

## Pages this would change

| Page | Now | Change |
|---|---|---|
| `topics/STOPBOARD.md`, `clamp_extra`, `clamp_time`, line 108; `studies/stopspec/limits.json` and `walk.py` 114 | Over 20 A for 20 ms beyond the drives' reports means "clamp stuck" | Current in the resistor without cause (P19) |
| `studies/boardfirmware/fw/stopboard.c`, `n_extra` | Same rule; reports older than 10 ms count as zero | Same. Its second test (gate on under 39.3 V) is right and stays |
| `library/specs/robot-stop-logic.md`, rule 5 | Late cut "after about 1 s" | None without a branch switch; P29 word for word |
| `library/specs/start-sequence.md`, rule 3 | 2 V | Say it is for the transistor switch |

## What this rests on

- **Votes and verdicts:** [battery](../battery/SECOND.md), [switch](../switch/SECOND.md), [stop boards](../stopboards/SECOND.md), [switch per joint or leg](../debates/switch-per-VERDICT.md). Follow-ups corrected after one review: [battery current](../followup/battery-current.md), [shorted drive](../followup/shorted-drive.md), [stop button](../followup/stop-button.md).
- **Opened again for this correction:** GV24 sheet (2022) pp. 1, 2, 5, 6; Amass XT90PW-M p. 1; mayr B.8981.EN pp. 15, 16; Albright ED250 p. 1; `stopboard.c`, `walk.py`, `limits.json`. **Opened by the first version only:** Eaton 1025 (2016) pp. 1, 3; TI SLUSEE5E p. 7; moteus `electrical-setup.md` and `hardware.md`.
- **Taken from project pages, not reopened:** Mersen, TE, Molicel and transistor figures.
- **Weakest numbers:** every wire, pack and short resistance; the drives' capacitors; the 176 A bound; the 4 mΩ short; every arc time.

## Changed after review

All seven attacks were checked at their sources. All stand; three were adjusted.

| Review point | Result here |
|---|---|
| 1. The clamp check opens healthy clamps | **Right.** The sum and `stopboard.c` agree. P19 now senses the resistor. Added: it needs more than one branch braking (over about 1,580 W), so it is rarer than the review suggests |
| 2. LOCK 3 s after one stopped joint | **Right.** Timer removed (P26, state table). The review of the robot stop page asks for the same. A failed reset now means LOCK at once, as an owner's decision (P29) |
| 3. Contactor before brakes | **Right.** 32 ms path deleted, P33 added, 107 J |
| 4. One short may close every brake | **Right on paper,** resistances are guesses. P35 and sum 8 added. The price, up to 13 ms slower fading, was missing in the review |
| 5. Unfused brake wire | **Right.** One brake supply per branch behind its fuse (P34), as STOPBOARD draws it. New: three brakes on one supply need 3.1 A |
| 6. No permitted way off with a welded contactor | **Right.** P31, with a candidate read at its sheet |
| 7. Start at 24.8 V | **Right.** P36: 29.2 V for the example pack |
| P21, P22, P15, P25 | Corrected: 3.05 and 3.24 V a cell, 121 V², 38.5 V and a keyed plug. P21 deleted |
| 5 V against 2 V gap | Both kept, with the reason: different switches |
| Brake energy sum | Replaced by angle. Added the time before the brake grips, which makes it **worse** than the review's 0.19 s per radian suggests |
| Joint fuses | Moved to "later". Sum 4 now shows both layouts |
| Rows nobody can check | P2, P3, P18, P24, P28 reworded. P32 (two coil switches) and the exit table added |
| Found while checking | The GV24's 24 V coil lets go only near 2 V, so the switch must sit between supply and coil |
