# Audit: were the stop, brake, watcher and fault simulations needed?

**Of 22 studies, 10 had a main result that a standard, a paper or a hand sum already gives. 9 were worth checking on our design. 3 produced facts we did not find published.**

- **The most expensive habit was finding known rules by simulation.** Examples: a brake's grip time sets the drop, a brake must be tested under load, and a watcher must wait while a joint is braking.
- **The best value came from running the drive maker's real program.** It showed what no book could: how a frozen moteus behaves, and where our own patches were unsafe.
- **Many pages already contain the right hand sum, but after the simulation.** Do the sum first. Simulate only if it is close to a limit, or if several effects act at once.

2026-12-23. Reading and hand sums only; nothing was run or measured. Every project number is **our simulation** or our estimate. I read the summaries of all 22 pages and selected tables, not every line. "New" means "not found in a short search", not "proved new".

## How the studies were sorted

- **ALREADY KNOWN:** the main result follows from an opened source or a short sum.
- **WORTH CHECKING:** the principle is known, but the number or the interaction on our design was not.
- **GENUINELY NEW:** we found no published answer.

A study can contain all three. The label is for its main result. The tables say what else was in it.

## Already known: 10

| Study | Main result | How it could have been known | Decision it changed | Cheaper route |
|---|---|---|---|---|
| [HOLDARM](../../topics/HOLDARM.md) | One dead brake drops 18 of 20 arms; keep the drive on until the brake holds, or add a brake after the gears | Servo drives hold torque during a brake delay [1]. Universal Robots keeps the motors on if a brake did not engage [2]. A patent puts a second brake after the gear and allows closing both at once [3] | Handover added; both brakes close at the order | Copy the published sequence, then simulate only the odd cases. **Still useful:** 3 of the 5 remaining falls came from a push that our board blamed on the drive |
| [WATCHER](../../topics/WATCHER.md) | 24 false drops in 500 h; 44 of 48 began as a harmless pause that the watcher took for a runaway | Siemens starts its braking check only after a set delay [4] (rule 3) | Calmer rule: 24 → 4.5 | Read one safety-drive manual before writing the rules |
| [GUARDPACK](../../topics/GUARDPACK.md) | A slipped motor angle hides below 2.8 rad/s; a frozen drive's drop is set by the brake | Sums A and B | Blind spot recorded; fast brake preferred | Two sums, then about ten runs |
| [GUARD](../../topics/GUARD.md) | Add-on checks spared 1,400 arms, but not every fault stays within 50 mm | The drop follows from brake time (sum B). The limit was tied to one motor (sum C) | Checks moved into the drive | Write limits in volts and amps from the start |
| [FALSESTOP](../../topics/FALSESTOP.md) | The old winding limit stops almost every arm with the new motors | Sum C | Limit is now 1.5 V plus a tenth of the speed | One line of arithmetic when the motor changed. **Still useful:** how well the angle must be calibrated |
| [RESETSTOP](../../topics/RESETSTOP.md) | Reset turns the transistors off in about 15 µs | Sum D | No custom board for stopping speed | RC sum plus the board files. **Still useful:** the drive forgets whole turns after reset |
| [FAULTTREE](../../topics/FAULTTREE.md) | A watcher pays only below 0.632 false stops per 500 h | Sum E. Also, 45 of its 53 inputs are our judgement | Set the false-stop target | A break-even sum and a table of guesses |
| [MINCUSTOM](../../topics/MINCUSTOM.md) | A reset lead and watcher close most of the gap | Its supply peaks are a capacitor sum (F). Its points are estimates, not simulation | Bought drive plus boards | Sum F and one page of reasons |
| [ROBOTPACK](../../topics/ROBOTPACK.md) | The watcher took gear twist for a broken sensor and felled 24 of 24 robots | Sum G | Subtract the expected twist | Divide load by stiffness before choosing the limit |
| [CURRENTCHECK](../../topics/CURRENTCHECK.md) | An overcurrent check stops a strong wrong output, not a weak one | Sum H | Check added at 2 times the limit | Sum H. **Still useful:** 1.5 times stopped 99 of 200 healthy machines |

## Worth checking on our design: 9

| Study | Main result | What was known before | What the simulation added | Decision, and a cheaper route |
|---|---|---|---|---|
| [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) | 771 of 992 sudden-fault runs stopped; a plain relay did almost as well as both boards | Slow wrong orders that everybody obeys cannot be seen by comparing order with motion. A sensor slip of one motor turn is invisible: 360° / 15 = 24°, or 0.419 rad × 0.4 m = **168 mm**; the runs gave 173 middle, 187 worst | The ranking of layers. Without anything to close the brake 106 of 154 runs turned bad; with a relay, 1 | Building the boards is on hold. **Cheaper: test "remove one layer" first,** before designing the boards |
| [STOPBOARD](../../topics/STOPBOARD.md) | Of 128 broken parts, 3 take the stop away | Insurers' guidance already asks for a brake test under load, at the latest after 8 hours or a shift [5] | Which of our own parts fail silently | Good method, and light. Start from the published test |
| [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) | Compiled code matches its source; ten holes closed | The worst hole, a loose stop wire that restarts the robot, breaks a known rule: restart needs a separate, deliberate reset [6] | Nine other holes in our own code | Start button added. Cheaper: begin with the reset rules as a checklist |
| [WATCHMORE](../../topics/WATCHMORE.md) | Four extra rules: unnoticed runs 144 → 126 of 304; bad current readings stay hidden | Car engine control has long compared calculated torque with what is allowed [7]. A sensor that feeds the loop cannot fully check itself | The usable limit here: 60 N·m, because people pushing reach 98 % of it. Also a dangerous fault in one rule | Four rules proposed. Cheaper: list what each sensor can contradict before running anything |
| [WEAKOUT](../../topics/WEAKOUT.md) | A voltage rule caught 960 of 960 weak wrong outputs | Comparing applied with expected voltage is standard model checking | The best hiding place, about 8 % of full voltage; by hand 5.5 to 8.5 % | Same rule possible on moteus. Good use of a sum with a simulation |
| [REVEINJOINT](../../topics/REVEINJOINT.md) | Our own drive is no better than the repaired moteus | The monitor's failure at real noise follows from sum I | 594 of 630 runs tied. No sum could show that | Supports not building the drive. **Cheaper: do sum I before any monitor run** |
| [SHORT](../../topics/SHORT.md) | A 20 mΩ sense resistor needs extra diodes in a short | Sum J shows the danger, not the cure | 17 of 36 cases fail at 5 mΩ; the motor pin fails even when the amplifier pins pass | Fuse and resistor choice. Simulation fits: stray inductance matters |
| [RECOVER](../../topics/RECOVER.md) | A limp knee in a fast crouch leaves 2 of 40 robots up | A 2026 paper reports 0 % success walking with a limp knee or hip roll, even after training for it [8] | Stiffness and lean settings for our robot | Cheaper: accept the limp knee as unsolved and work on prevention |
| [PATCHREVIEW](../../topics/PATCHREVIEW.md) | Four dangerous faults in our own patches | "Test what happens after a settings change" is ordinary practice | The faults themselves | Patches withdrawn. Money well spent; do it before publishing a patch |

## Genuinely new, as far as we found: 3

| Study | New fact | What was not new | Decision |
|---|---|---|---|
| [WATCHDOG](../../topics/WATCHDOG.md) | Listing all settings holds up moteus's main loop for up to 12 ms, so a 5 ms limit stops a healthy motor. The repaired patch turns a frozen drive off within 0.2 ms | Using a chip timer against freezes. A text search of the maker's source for the chip's two watchdog names finds nothing; that takes a minute | Limit raised to 30 ms |
| [FAULTWIRE](../../topics/FAULTWIRE.md) | Two spare pins can carry health and stop; a table of when the wire falls silent for each fault | "The brake sets most of the drop" (sum B) | A bought drive can tell the brakes, so no custom board for that |
| [ROBOTSTOP](../../topics/ROBOTSTOP.md) | While stepping, 2 of 76 robots fell if only the bad joint lost its supply, 22 of 76 if the whole leg did, 45 of 76 if every brake closed | "Do not cut the power of a walking robot" is published [9] | Cut one joint, not a leg |

**How I searched:** one web search on moteus and processor watchdogs, and one on bipeds with a failed joint. The nearest paper [8] trains a robot to walk on. It does not compare how much of a leg to switch off. All three results rest on emulation or our simulation, so confidence is medium at best.

## The hand sums

**A. When can a voltage check see a slipped angle?** *Back-EMF* is the voltage a turning motor makes.
- Our limit of 1.5 V equals 542 electrical rad/s, so the magnets give 1.5 / 542 = 0.00277 V per electrical rad/s. With 20 pole pairs that is 0.0553 V per motor rad/s.
- A slip of 46° changes the back-EMF by 2 × sin(23°) = 0.78 of its size. The limit is 1.5 V + 0.1 of its size.
- So 0.68 × E = 1.5 V, E = 2.2 V, motor speed 40 rad/s, joint speed 40 / 15 = **2.7 rad/s**. The runs: 25 of 25 seen from 2.8 to 4 rad/s, 15 of 131 below 1.
- The page has this sum too (2.8). It should have come before the 384 runs.

**B. How far does a load drop before the brake grips?**
- From rest: 17.3 N·m / 0.308 kg·m² = 56 rad/s². After 32 ms: 1.8 rad/s and 0.029 rad.
- The 60 N·m brake then slows it at (60 − 17.3) / 0.308 = 139 rad/s², over another 0.012 rad. Total 0.041 rad × 0.4 m = **16 mm**.
- Already moving, the extra distance is speed × extra time. The runs add 17 to 18 mm for each 4 ms, a hand speed of about 4.4 m/s. The page's own sum says 13 to 24 mm.
- The maker prints 20 ms for this brake size when the coil is switched on its direct-current side, and 90 ms on the mains side [10]. The *choice of switch* matters more than the choice of drive.

**C. Does a limit survive a change of motor?** Electrical speed = joint speed × gear ratio × pole pairs. Old elbow: 8 × 7 = 56. New: 14 × 21 = 294. The same motion fills the limit 294 / 56 = **5.3 times** faster.

**D. How fast does the reset pin fall?** 100 Ω × 0.1 µF = 10 µs. From 3.3 V to 0.99 V takes ln(3.33) = 1.2 of these: **12.0 µs**. The simulation says 12.3 µs.

**E. How rarely must a watcher stop a healthy joint?** Harm saved per branch / chance that the brake fails = 0.0063 / 0.01 = **0.63** per 500 h. The fault tree says 0.632. [GUARD](../../topics/GUARD.md) gives this sum.

**F. How high does the supply jump?** V = √(V₀² + 2E/C). With 37.4 V, 0.125 J and 100 µF: √(1399 + 2500) = **62 V**. With 470 µF: 44 V. The page says 63 and 44.

**G. Does the load twist the gear past the watcher's limit?** 35 N·m / 1614 N·m/rad = **0.022 rad**, already past the 0.020 limit. With a gear half as stiff: 0.043. The robots showed up to 0.051.

**H. What can an overcurrent check not see?** At standstill it needs 120 A × 0.044 Ω = 5.3 V. Full output is 23.0 V. Below 5.3 / 23.0 = **23 %** it can never act. The page has this sum.

**I. Can a monitor live with the noise?** *Sigma* is the typical flicker.
- Three currents, each the mean of 12 readings, summed: √3 / √12 = 0.5 of one reading's noise.
- At 0.145 A that is 0.073 A. The limit of 0.293 A is 4.0 sigma. Bell-curve noise passes that about 5 times in 100,000.
- At 60,000 checks a second this gives about **3 false alarms a second**. The runs: 96 of 98 stopped.

**J. Is a sense resistor safe in a short?** The driver allows ±1 V at its amplifier pins, or ±3 V for 200 ns [11]. At 20 mΩ, 1 V is only 50 A. With 24 V and a 0.05 µH lead, current rises 480 A each µs, so 50 A comes after **0.1 µs**. The trip delay alone is 2 µs.

## Rules worth keeping

| # | Rule | Why it works | When it fails | Strength and source | Check in under an hour |
|---:|---|---|---|---|---|
| 1 | Work out the drop from brake time before comparing drives. Each extra millisecond costs the hand's speed × 1 ms | Nothing holds the load until the springs grip | Self-locking gears; planned stops where the motor slows the load | Strong: physics and maker's times [10] p. 18; our runs agree | Sum B |
| 2 | Keep the motor on in a planned stop until the brake is proven to hold | Two holders overlap | The drive itself is faulty: then brake and cut at once | Strong: [1], [2] | Read the drive's brake-delay setting |
| 3 | After ordering a stop, delay the "still moving" alarm until the healthy ramp can have begun | A healthy joint cannot stop instantly | A real runaway starts during the delay, so keep the other alarms on | Strong for practice: [4] | Replay one healthy fast stop against the rule |
| 4 | Test each brake at 1.3 times the load, at least every 8 hours or shift | A coil can work while the friction is gone | Passing does not prove a short emergency stop | Strong: [5] p. 9, items 2.2 and 2.3; p. 3 | Work out the test torque; the test itself needs a safe rig and nobody near |
| 5 | Restart only by a separate button that a person presses and lets go. A healed wire must never restart | A loose contact looks like a released stop button | Button out of sight of the machine | Strong, second hand: [6] | Trace on paper: open the stop wire, close it again |
| 6 | Write a check's limit in the unit of its error: volts, amps or N·m | Limits as a share of peak or in electrical speed change with every motor | The error itself grows with speed or load; add a term for that | Medium: sum C and our runs | Recalculate every limit after a motor change |
| 7 | Before running a monitor, divide its limit by the noise. At 60,000 checks a second, 4 sigma means about 3 false alarms a second | Many chances make rare noise common | Noise that is not bell-shaped, or checks that need several hits in a row | Strong: arithmetic, sum I | Sum I |
| 8 | Subtract load / stiffness before comparing sensors on both sides of a gear | A loaded gear twists | Soft or worn gears; play | Medium: sum G and our runs | Load / stiffness against the limit |
| 9 | Do not trust a voltage check on a slow joint. Work out its lowest useful speed | Back-EMF shrinks with speed | Large slips are seen earlier: about 1 rad/s here for half a turn | Medium: sum A; a paper notes one observer type gets worse at low speed [12] | Sum A |
| 10 | Tune thresholds on healthy work first, with people, noise and load | One limit must serve both false alarms and missed faults | Healthy tests that are too gentle | Strong: a survey calls the threshold "a major practical problem" [13] p. 2; noise sources p. 8 | List the noise sources and add them up |
| 11 | On a balancing robot, "power off" is not a safe state. Plan a controlled standstill | It falls | The robot already hangs or is held | Medium: one published design [9] and our runs | Ask for each stop: which joints lose power? |

## Where simulation earned its place

1. **Running the maker's real program** (WATCHDOG, FAULTWIRE, PATCHREVIEW).
2. **Taking one layer away at a time** (VIRTUALJOINT). It questioned two boards we had already designed.
3. **Whole-body effects** (ROBOTSTOP). No hand sum gives 2 against 22 falls.
4. **Finding faults in our own rules** (WATCHMORE's late message, HOLDARM's push).

**Weak spot in all of them:** the same assumptions about friction, noise and pushes feed every study. More machines do not test those assumptions. One bench measurement does.

## Findings that affect project files

| Claim | Value and conditions | Source and type | Confidence | File |
|---|---|---|---|---|
| The watcher's main false stop has a published remedy | Braking check starts after a set delay | [4], maker's specification | High for the text; our link to it is a judgement | `topics/WATCHER.md` |
| Limp knee and hip roll look unsolved elsewhere too | 0 % success over 4,096 simulated robots, walking | [8] Table II, others' simulation | Medium: walking, not crouching; read through a web tool | `topics/RECOVER.md` |
| The reset time needs no circuit simulation in the typical case | 12.0 µs by hand, 12.3 µs simulated | Sum D, estimate | High | `topics/RESETSTOP.md` |
| The relay result should decide the board work | 1 of 154 runs turned bad, 7 machines | Our simulation | Low to medium: few machines, and wrong orders went unnoticed | `RECOMMENDATION.md` step 5 |

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| How fast does the real brake grip with our switch? | Sets most drops (rule 1) | Brake alone on a bench, no arm, 30 stops, coil current and torque recorded | 20 ms in the maker's circuit; 24 to 32 ms in ours | Any stop over 32 ms | hardware | 1 |
| How noisy are the real current readings? | Decides whether any monitor is possible (rule 7) | Record a powered drive with no motor attached, then repeat sum I | 0.145 to 0.36 A | Below about 0.05 A | hardware | 2 |
| Does the relay stay as good as the boards when orders are wrong? | Two boards, 610 to 750 hours | Repeat the layer test with only message and order faults, 16 new machines | The relay misses nearly all wrong orders | Relay and boards within 1 run in 16 | heavy | 1 |

## Sources

All opened on 2026-12-23. **Text** = I read the text. **Tool** = a web tool answered questions about the page, so check wording before quoting.

1. Schneider Electric, [Lexium 32 brake parameters](https://www.se.com/ie/en/faqs/FA297206), whole page. Maker's guidance. Tool.
2. Universal Robots, [safe brake check](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/UR20/serv-man-safe-brake.htm), whole page. Maker's instruction. Tool.
3. Kassow Robots, [US 11,850,736](https://patents.google.com/patent/US11850736B2/en), description. Patent: shows the idea, not that it works. It prefers to avoid closing the output brake when possible. Tool, part of the text.
4. Siemens, [SINAMICS S120 Safety Integrated, 06/2020](https://cache.industry.siemens.com/dl/files/722/109781722/att_1031219/v1/S120_safety_fct_man_0620_en-US.pdf), section 5.2.14.1, PDF p. 159. Maker's specification. Text of our local copy.
5. German accident insurers, [FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), pp. 3 and 9. Guidance for industrial vertical axes. Text.
6. Phoenix Contact, [reset requirements](https://engineer.plcnext.help/latest/safetyrequirements_RESET.htm), quoting EN ISO 13849-1, 5.2.2. Tool. The standard itself was not opened. An insurers' note on the [2023 edition](https://publikationen.dguv.de/widgets/pdf/download/article/4894), p. 4, accepts a rising or a falling signal. Text.
7. [US 8,509,989](https://patents.google.com/patent/US8509989B2/en), background section, on the three-layer engine monitoring concept. Patent describing industry practice. Tool. The concept paper itself was not found.
8. TOLEBI, [arXiv 2602.05596](https://arxiv.org/html/2602.05596v1), Table II. Others' simulation; its real-robot tests give no rates. Tool.
9. Humanoid safety study, [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), pp. 1 and 4. Preprint. Text, by search.
10. mayr, [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf), p. 18: size 80, typical, ±20 %. Maker's specification. Text.
11. TI, [DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf), p. 12. Maker's specification. Text of our local copy.
12. Huang and others 2015, [current sensor faults](https://pmc.ncbi.nlm.nih.gov/articles/PMC4481899), introduction. The remark is about Kalman-filter observers. Tool.
13. Haddadin, De Luca, Albu-Schäffer 2017, [robot collisions survey](https://iris.uniroma1.it/bitstream/11573/1071580/5/Haddadin_Postprint_Robot-Collisions_2017.pdf), pp. 2, 8. Text, by search.

**Could not open:** two Kollmorgen brake-timing pages and Ganssle's watchdog article. Nothing here relies on them.

**Left to other audits:** landing (LANDCATCH) and braking energy (REGEN).
