# How to get our stop board checked without paying a certifier

*2026-12-23, corrected the same day after a [review](independent-check-REVIEW.md). Reading, logic tracing and hand sums only. Nothing was built, simulated or measured. Circuit S is the paper design in [smallest-stop](smallest-stop.md).*

## The answer

**Circuit S is not ready to draw. Pressing start a second time, while the joint runs, stops the supply cut from working.** The review of this page found that hole, and we traced it again. Details are under "Two open holes".

**To check the board, use four cheap checks that look in different ways.**

1. **A rule sheet, before any drawing.** In 34 accidents studied by the UK safety regulator, 44 % came mainly from a wrong or missing specification.
2. **A logic proof with planted breaks.** Free tools try every input order. CERN found 14 problems in one safety program this way; its own tests could not have found 6 of them.
3. **Three outside readers with different knowledge.** Expect each to miss more than half. In one study of professionals, a single reader found 13 to 51 % of planted faults.
4. **Break the real board on purpose.** Someone who did not design it chooses the order.

**Each check is blind somewhere.** We now know nine faults of circuit S. A logic proof alone would catch three. Two more need a time or a rule from a data sheet first. It would never see the other four.

**We found no published detection rate for circuit board reviews**, by forums, makerspaces, students or anyone else. All the reader figures here come from software texts.

**This is not certification.** Passing all four does not make it safe to be within reach of a powered joint.

**Words.** *Logic proof* (model checking): a program searches all input orders for one that breaks a written rule. *Planted break*: a fault put in on purpose, to see whether the check notices. *Netlist*: the list of which pin is wired to which. *Preset* and *clear*: the two pins that force a memory chip on or off.

## Two open holes in circuit S

**1. A second press while the joint runs.** U9 is the memory that takes the button's power away. It is set only when "keep on" *rises*. It is cleared when the finger lifts.

| Step | What the described logic does |
|---|---|
| Normal start, finger lifts | U9 clears. "Keep on" is already high, so it does not rise again. U9 stays clear while the joint runs |
| Start is pressed again | Button pressed, U9 clear, U8 set: U10 presets U5 to "run" |
| Pulses stop | The brake closes. "Keep on" falls and tries to clear U5, but preset wins. **The supply stays on while the finger is down** |
| Pulses return, finger still down | U5 and U8 are still set, so the timers restart. **The brake opens again with no new press** |

- This breaks R1, R3 and R4 below, and R7 if the pulses return within 100 ms.
- It matters most for an output stage that ignores "off" at 60 A. Push and gravity give 92 N·m, the brake 60 N·m (our estimate, from smallest-stop). The brake loses until the finger lifts.
- **One way out remains:** if the computer drops the enable wire, U8 clears, U10 lets go, and the supply opens after the usual delay.
- **Possible cure, untested:** hold U9 set by the *level* of "keep on", not by its rise. Then U9 blocks every press while the joint runs. The preset pin works when low, so this needs an inverter: a thirteenth chip.
- A press at the very instant of the stop is then a race between preset and clear. The proof must include it.
- Source: circuit list in [smallest-stop](smallest-stop.md); [SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf), SCES794G p. 10, table 8-1: preset and clear both low give a high output.
- Type: logic reasoning and maker's specification. Confidence: high for the logic as described, medium for a real board, because no netlist exists.
- File: smallest-stop. Its row "Start button stuck pressed: stops still work" holds only if the button stuck during the start.

**2. A bouncing contact after a stop.** The finger is on start and U9 is set. Pulses drop out for 1 ms, so the supply opens and the brake closes. The drive lives on its capacitors for 4 to 80 ms and sends pulses again.
- The finger lifts and the contact bounces. U9 is now clear, U8 is still set, and the bounce looks like a press. U10 sets U5 and the joint runs again. **That breaks R3 and R7.**
- **There is a second way in.** Enable dips and returns while the finger is down, so U8 is clear. The bounce is an edge, so it sets U8 as well. Clearing U8 at every stop would therefore not cure it.
- It needs a bounce longer than the filter at U11. Smallest-stop gives no value for that filter.
- Likely cure: a filter longer than any bounce, and a pause of at least 100 ms after every stop.
- Type: logic reasoning, traced by two readers. Confidence: high for the logic. The bounce length is unknown.

## The review plan for circuit S

| Gate | What happens | Who | Passed when |
|---|---|---|---|
| **1. Rule sheet** | One page: the 13 entries for a safety function ([which](../standards/which.md), finding 8), plus rules R1 to R8 below | Designer writes, owner agrees | No entry is empty |
| **2. Logic proof** | Circuit S as a small logic model, button and wires free to change at any time. Prove R1 to R7. Break each chip in the model | Designer; a second person writes the rules from the sheet only | All rules hold in the tool's *prove* mode, every planted break that matters is caught, and each start and stop is shown to be reachable |
| **3. Sheet check** | Two people fill the same table separately: part, pin number, function, limit, page. Then compare it with the netlist | Two who do not see each other's table | No difference left |
| **4. Outside readers** | Three readers, one question each (below) | People outside the project | Every comment has a written answer |
| **5. Broken on purpose** | Bench supply, resistor load, then the brake alone. No motor | Someone other than the designer picks the breaks | About 470 trials (sum 3), all as the fault table says |
| **6. After any change** | Go back to gate 2. Rerun everything the change touches | Designer | Same as before |

**Do not draw a board before gate 2. Do not order one before gate 4.** Sending the design to anyone outside is the owner's decision. So is ordering.

**The rules to prove**

- **R1.** Pulses stop: brake command and supply go off within the timer's limit, whatever the button does.
- **R2.** Enable falls, however briefly: the brake command goes off now, the supply within the delay.
- **R3.** After any stop, both stay off until a new, deliberate press.
- **R4.** Once pulses have been seen, the start button cannot hold the supply on, however often it is pressed.
- **R5.** Any power-up state of the memory chips ends in "off" while enable is low.
- **R6.** No single stuck chip output defeats both the brake and the cut when pulses stop.
- **R7.** The brake is not switched on again within 100 ms (mayr's rule). **Nothing in circuit S enforces this today.**
- **R8.** The supply does not open before the brake has closed, in a stop by the enable wire. This needs brake times, not only logic.

**The three outside questions**

| Reader | Where to look | Question |
|---|---|---|
| Circuit reader | An open board-review forum or a makerspace | Is any pin, level, edge speed or pull resistor wrong against its data sheet? |
| Power reader | A university power-electronics lab | Can the supply switch stay on, or can the joint keep the drive alive? |
| Machine-safety reader | A student racing team's inspector, or a machine builder | Which single fault or shared cause did we leave off the list? |

- **Why three questions:** the readers know different things. Do not claim a measured gain, because the studies disagree (finding 4).
- **Give them the rule sheet first and the drawing second.** Do not give our conclusions until they have answered.
- **Say that the copy contains five planted faults.** Keep the list sealed. Judge the three together, never one person (sum 4).
- **Ask for one to two hours.** Student racing inspectors in Germany spend about one hour per form.

## Nine known faults of circuit S, and what finds them

| Fault | Logic proof | Data sheet | How it was found |
|---|---|---|---|
| Short enable dip was forgotten | **Yes** | – | A reader |
| Held start button blocked the cut | **Yes** | – | A reader |
| Second press blocks the cut again (hole 1) | **Yes**, if the button is left free | – | A second reader. The repair's own trace and this page's trace missed it |
| Delay too short just after the brake opens | Only with brake times added | – | Our own simulated times |
| No 100 ms pause before switching on again | Only with a timer and the maker's rule added | **Yes** | A reader, in the maker's sheet |
| Maker says the module must not be the only cut | No | **Yes** | A reader |
| 1 kΩ and 100 pF made an edge too slow for the next chip | No | **Yes** | The reviewer passed it; the author found it later |
| Capacitor drift with temperature | No | **Yes** | A reader |
| Wrong pin taken for the gate driver's limit | No | – | Following the wires in the drawing |

- The bounce (hole 2) is left out, because it depends on a filter value that nobody has chosen.
- **This count flatters the proof.** Rules R2 to R4 were written after the first holes were known. Its real worth is what it finds next.
- Source: "Changed after review" in [smallest-stop](smallest-stop.md), its [review](smallest-stop-REVIEW.md), and the section above.

## Hand sums

**1. Why more of the same reader stops helping.** One team of three students found 35.1 % of the planted faults, nine teams 77.8 % (finding 3).
- If teams missed faults independently, nine would find 1 − 0.649⁹ = 1 − 0.020 = **98 %**.
- They missed 22 %, not 2 %. Some faults are hard for everybody.
- The paper's model for final-year students, worked by us: share found = 0.8 × [1 − (1 − 0.1^(N+1)) / (0.9 × (N+1))], where N counts *teams of three*.
- One team: 0.8 × 0.45 = 36 %. Two: 0.8 × 0.63 = 50 %. Three: 0.8 × 0.72 = **58 %**. No number of teams passes 80 %.

**2. How big the logic proof is.** Time step 0.05 ms.
- Timers U1 and U2: 0.55 / 0.05 = 11 steps, 4 bits each. Timer U3: 57 / 0.05 = 1,140 steps, 11 bits.
- Three memory chips: 3 bits. Remembered last levels of health, start, U7, U8 and "keep on": 5 bits.
- Sum: 4 + 4 + 11 + 3 + 5 = 27 bits, or 2²⁷ = 134 million states. With three input wires, 8 × 134 = 1,070 million steps to consider.
- With timers shortened to 2, 2 and 8 steps: 2 + 2 + 4 + 3 + 5 = 16 bits, **65,536 states**. That keeps the order of events, not the times. Do this one first.
- Models of the button filter, the 100 ms pause and the brake add a few bits more.
- **A trap in one mode only.** In the tool's *bounded* mode (`bmc`) a pass covers 20 steps unless told otherwise. That is 1 ms here, so the end of the 45 ms delay is never seen.
- In *prove* mode a pass covers any number of steps. If the depth is too small, the proof stays unfinished; it does not report "safe". Use `prove` for the verdict (finding 11).

**3. Trials on the real board.**
- Twelve chip outputs, each stuck high or low: 24. Three input wires, each high, low or open: 9. Module, Q5 and supply switch, each stuck on or off: 6. Sum: 39 breaks.
- Resistors and capacitors, each open and shorted: three timers with two parts each, three filters with two parts each, two pull-downs. That is 14 parts, 28 breaks.
- Seven events each: pulses stop; enable falls; normal start; fault while start is held; **start pressed again while running, then pulses stop; finger released after a stop; enable dips for 5 ms and returns**.
- (39 + 28) × 7 = 67 × 7 = **469 trials**. At 3 minutes each, which is a guess: 1,407 minutes, about 23 hours.
- The 39 chip and wire breaks alone: 39 × 7 = 273 trials, about 14 hours. Do those first.
- Before shorting a part, check that the chip beside it stays within its data sheet. Shorts between neighbouring pins come on top. They can be counted only once a layout exists.

**4. What five planted faults can tell.** Take a good reader who finds 35 % and faults that are equally hard.
- Finds none: 0.65⁵ = 0.116. Finds exactly one: 5 × 0.35 × 0.65⁴ = 0.312. Sum: **43 %**.
- So a good reader finds none or one almost half the time. That says nothing about the person.
- Three such readers together expect 3 × 5 × 0.35 = 5 finds out of 15 chances.

**5. How many faults are left?** Two readers who hunt for the *same* things give a rough count: (found by A × found by B) / found by both.
- Example: A finds 6, B finds 5, both find 3. Total about 6 × 5 / 3 = 10. Seen so far: 6 + 5 − 3 = 8. So about 2 are left.
- **Use it only at gate 3**, where two people fill the same table. There the number tends to be too low, because readers share blind spots.
- **Do not use it at gate 4.** Three different questions give little overlap, and the sum comes out too high. With one shared find the example gives 30.

## Findings

**1. The largest group of control failures starts in the specification.**
- Value: primary cause in 34 incidents: specification 44 %, changes after commissioning 20 %, design 15 %, operation and maintenance 15 %, installation 6 %.
- The report itself warns of low statistical significance. These were industrial plants, not robots.
- Source: [HSE, HSG238](https://www.hse.gov.uk/pubns/priced/hsg238.pdf), table 2 and figure 10, p. 30, paragraph 74.
- Type: accident analysis. Confidence: medium, small sample. File: STOPBOARD, NEEDS.

**2. Logic proofs found real faults that tests did not.**
- Value: magnet test plant at CERN: 14 problems before use. 4 were misunderstood requirements. 6 could not be found with the team's testing.
- A second CERN safety program: the proof found a real fault in the release of an access key, in 147 seconds. The program was corrected before use.
- The authors call the method a complement to testing, with a "(big) cost".
- Source: [CERN slides, 2016](https://indico.cern.ch/event/461080/contributions/1976351/attachments/1220440/1785356/ddarvas_formalmethods_interlocks2016.pdf), "Problems found"; [paper on the SPS system](https://arxiv.org/pdf/2203.16148), example 3 and "Analysis"; [CERN slides, 2019](https://indico.cern.ch/event/811867/contributions/3587938/attachments/1920138/3176000/bfernand_ModelChecking.pdf), conclusions.
- Type: user report by the tool's own developers. Confidence: medium to high. These were programs, not chips. File: smallest-stop card B.

**3. Readers find a minority of planted faults, and the spread is wide.**
- **One professional reader:** group averages of 13 to 51 %. The generic texts gave 21 to 32 %. The readers' own kind of text gave 13 % when it was long and there was no training for it, and 47 to 51 % after both were changed. Up to two or three hours per text.
- **One team of three final-year students:** 35.1 % on a railway text, 36 to 39 % on two others. Seven to nine teams: 76 to 83 %. First-year students: 20 to 23 % for one team, 59 to 62 % for seven or eight.
- In the student experiment shown fault by fault, no fault was found by every team, and most by fewer than half.
- **Across published inspection studies:** lowest 8.5 %, median 30 %, mean 34 %, highest 92.7 %.
- Source: [Basili and others, 1996](https://www.cs.umd.edu/~mvz/handouts/emp_pbr.pdf), figures 5 to 8 and the notes on the first run; [Kantorowitz and others](https://csaws.cs.technion.ac.il/~kantor/publications/nfold.pdf), table 1, figures 3 to 5; [Wagner's survey](https://arxiv.org/pdf/1612.04590), table 7. Kantorowitz includes data from Schneider and others, 1992.
- Type: measured. Confidence: high for the experiments, low for our case. All are software documents or code, not circuits. File: this plan.

**4. Giving readers different viewpoints: two studies, two answers.**
- **For:** 12 and 14 NASA professionals. Teams of three with three viewpoints found 62 % against 48 % on generic texts, and 85 % against 79 % on their own kind of text (second run). In the first run the gain was unclear. The teams were put together on paper from single readers' results.
- **Against:** 30 students, ten per viewpoint. The viewpoints did not differ significantly in detection rate or in which faults they covered. The authors doubt that several viewpoints beat one, and ask for more studies.
- The two ask different things. The first compares a guided reading method with the readers' usual one. The second compares the viewpoints with each other.
- Source: Basili and others, figure 3 and table 1; [Regnell and others, 2000](https://lup.lub.lu.se/record/777841), abstract only.
- Type: measured. Confidence: high that the evidence is mixed. File: gate 4.

**5. Independent people make the same mistakes.**
- Value: 27 programs were written separately from one specification and given a million tests. Common failures were far more frequent than independence allows. Twice, eight programs failed on the same test.
- Source: [three-page written review of Knight and Leveson](https://www.kth.se/social/files/564df871f2765419e306178d/KnightLeveson.pdf), "Experimental Results". We did not open the 1986 paper.
- Type: measured, read second hand. Confidence: high for the direction. File: STATUS, "independent reviewers".
- **For us:** the reviews in this library were made by automated readers of one kind. They find much, but they count as one kind of look. No outside person has checked the stop board.

**6. Our own reviews do find real faults, but we cannot say what share.**
- The [firmware review](../../topics/PATCHREVIEW.md) found four dangerous faults in our own patches. All four were then shown on the emulator.
- One reading review found the enable and button holes of the first circuit S. The next one found the second press.
- The limit shows in the same case. Two hand traces, the repair's and this page's first version, missed that second press.
- Eleven citation audits in [audit](../audit/) checked 612 citations: 527 right, 76 wrong or incomplete, 9 not opened. That is 12 % *citation slips*. It says nothing about design faults, and some were only out of date: 6 of 13 in the [bench audit](../audit/bench.md).
- Source: tables at the top of angle, bench, brakes, fall, field, guesses, heat, landing, open, standards, stopboards.
- Type: count of our own records. Confidence: high for the count. File: STATUS.

**7. A wrong pin table can leave a switch permanently on, and the drawing still looks right.**
- Value: an open battery board used a transistor symbol with the pins in the wrong order. One output stayed switched on for good. The same board had its current sensor reversed, so the overcurrent cut worked in one direction only.
- Source: Libre Solar bms-5s50-sc, issues [6](https://github.com/LibreSolar/bms-5s50-sc/issues/6) and [4](https://github.com/LibreSolar/bms-5s50-sc/issues/4), 2017. The pages do not say how the faults were noticed.
- Type: user report. Confidence: high for the faults. File: smallest-stop finding 5, where the transistor direction is still unsure.
- **Close to home:** a user reported swapped ground and B pins in a downloaded KiCad model of the SN74LVC1G08-Q1. Circuit S uses the 1G08 as U7. We saw this [forum page](https://e2e.ti.com/support/logic-group/logic/f/logic-forum/1560774/sn74lvc1g08-q1-gnd-and-b-pins-reversed-in-kicad-ultralibrarian-model) only through a search result, so confidence is low.

**8. Open checklists cover wiring, not faults.**
- Value: a widely shared list asks for pin numbers against the data sheet, pull resistors on signals that matter at boot, and enable polarity. It also covers power ratings and heat. It has no item on single faults or shared causes.
- Source: [pcb-checklist, schematic page](https://github.com/azonenberg/pcb-checklist/blob/master/schematic-checklist.md).
- Type: document reading, through a page reader. Confidence: high. File: gate 3 can use it as it is; gate 5 cannot.

**9. Student racing shows how volunteers check safety circuits.**
- Value: teams send a form about their electrical safety before the event. In Germany a reviewer spends about 1 hour per form and attempt. In the US hybrid series at least two reviewers read each form.
- At the event, inspectors of the emergency brake unplug sensors and actuators to see the reaction, and restart the car several times.
- Source: [FSG Academy slides 2020](https://www.formulastudent.de/fileadmin/user_upload/02_Inspection_M_E_D__FSG_Academy_20201024.pdf), slides 11 and 33; [Formula Hybrid form 2017](https://sites.lafayette.edu/ece492-sp17/files/2017/03/LafayetteCollege_2017_ESF2.pdf), "Review process".
- Type: organiser's description. Confidence: high for the practice. We found no published count of faults found. File: gates 4 and 5.

**10. Expert readers tire. Let a script do the dull part.**
- Value: a university course had students design a flying robot's board with about 190 connections. Staff reviews led to "uncaught errors and exhaustion". A script that checks the netlist against the known design then took over most of the work on the drawing. People still reviewed every design, and layouts stayed harder.
- Source: [Swanson, 2019](https://arxiv.org/pdf/1810.07646), sections on staff challenges and 5.
- Type: user report. Confidence: high for the experience; no detection rate is given. File: gate 3.

**11. The free tool fits this circuit, with settings to choose.**
- Value: SymbiYosys has a setting for circuits without one common clock ("multiclock"). It is off by default.
- `bmc` mode is bounded: it looks only at the given number of steps, 20 by default. `prove` mode is unbounded. There the depth only sets the length of the induction step for one engine; the others ignore it.
- That engine reports a pass only if both the first steps and the induction pass.
- `cover` mode shows that a state can be reached. It is bounded too, so give it enough steps.
- Source: [SymbiYosys reference](https://yosyshq.readthedocs.io/projects/sby/en/latest/reference.html); [engine source](https://raw.githubusercontent.com/YosysHQ/sby/main/sbysrc/sby_engine_smtbmc.py).
- Type: maker's documentation and code reading, both through a page reader. Confidence: high. File: smallest-stop card B. It is not on this computer's normal program path; Revision E's proof scripts already call it.

**12. A proof covers only what it was asked.**
- Value: Revision E's permission logic was proved, with 15 broken copies that had to fail. A stopped monitor clock still leaves permission on. That was no surprise: the project's own pages already hand it to an outside circuit, which is not designed yet.
- Reading did find a gap that the proof had not shown: a veto can lose its stored reason.
- Another proof has no planted breaks at all, so nobody knows whether it can fail.
- Source: [monitor](../evlogic/monitor.md) finding 1, [interfaces](../evlogic/interfaces.md) finding 3, [evidence](../evlogic/evidence.md) findings 4 and 5; `docs/rev-e/MONITOR.md`.
- Type: code reading. Confidence: high. File: gate 2, which therefore asks for planted breaks and reachable states.

**13. The usual free safety calculator does not fit our rules.**
- Value: SISTEMA, from the German accident insurers, costs nothing and works out a performance level. It runs on Windows only and may not be modified, so it is not open source.
- Source: [IFA page](https://www.dguv.de/ifa/praxishilfen/practical-solutions-machine-safety/software-sistema/). Type: maker's statement. Confidence: high.
- File: standards/which. A calculated level would also need failure rates that we do not have.

## What would change our mind

- **The proof passes the circuit as drawn, with a free button.** Then our trace of the second press is wrong, or the model is.
- **It finds three or more new holes.** Then twelve chips are too clever. Go back to a relay, or to one timer and a very small processor. The second press already counts as one.
- **The three outside readers together find fewer than 3 of 15.** Then their silence means little. Find other readers.
- **A published detection rate for circuit reviews turns up.** Replace the borrowed software figures.
- **Anyone wants to stand within reach, or use the robot around others.** Then none of this is enough, and a paid safety assessor is the right cost.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A.** Does circuit S keep R1 to R7, and does a level-set U9 cure the second press? This decides whether circuit S is repaired | Model of the logic in Verilog, both versions of U9, timers of 2, 2 and 8 steps, any power-up state. **Button, enable and pulses free at all times.** Use `prove`, then show that start, stop and restart can be reached | 65,536 states. Drawn version: R1, R3, R4 fail with no bounce, and R7 fails. Level version: the bounce case and R7 are left, until a filter and a pause are added | The drawn version passes, or any other rule fails | light, 1 |
| **B.** Can that proof fail? A proof that cannot fail is worth nothing | Repeat A with each chip output stuck high and low: 24 copies. Also restore the two old holes | Both old holes are caught. U3, U4, U5 or U12 stuck on, or U10 stuck "set", is caught as "supply never cut" | An old hole passes | light, 1 |
| **C.** Does the real delay hold? A leaves the times out | Same model at 0.05 ms steps, brake time free between 24 and 64 ms. If `bmc` is used, depth at least 1,500: 64 / 0.05 = 1,280, plus 12 for the pulse timer, plus the start | R8 fails for stops in the first 0.6 s after opening, and holds after that | It fails for a settled brake | may be heavy, 2 |
| **D.** Do two blind pin tables agree? | Two people fill in pins of all parts from the data sheets. A script compares them with the netlist | One or two differences in roughly 100 pins, a guess | None at all: check that the work was really separate | light, 2 |
| **E.** How good are our outside readers? | Five planted faults in the review copy: one pin swap, one missing pull-down, one slow edge, one stuck-on path, one shared supply. Readers know that faults are there | One reader: 0.13 to 0.51 × 5 = 1 to 3, borrowed from software. Three readers: about 5 finds in 15 chances | Fewer than 3 finds in 15, all three together | people's time, 2 |
| **F.** Does the built board do what the table says? | Gate 5: 469 trials with a switch box, resistor load, then the brake alone. No motor, no arm | All as in the fault table | One surprise: stop, and go back to gate 2 | hardware, 3 |

## Not known

- How many faults forums, makerspaces, students or professionals find in circuit boards. We ran searches for board review studies, capstone reviews, open battery and motor boards, and open ventilators. The reviewer searched again. We found descriptions and single cases, no rates.
- Whether any small open robot project had its stop circuit checked from outside. Two searches found none.
- What a one-day paid review of the rule sheet would cost. Not looked up.
- How long the start button bounces, and the value of the filter at U11.

## Sources opened

- **Read in the original:** HSE HSG238; both CERN slide sets; CERN paper on the SPS system; Kantorowitz and others; Basili and others (author's copy); Wagner's survey, table 7; SN74LVC1G74 table 8-1; written review of Knight and Leveson; FSG Academy slides; Formula Hybrid form 2017; Swanson 2019; [JPL inspection study](https://ntrs.nasa.gov/citations/19920010193). The JPL study covers 203 software inspections: 1.1 hours to find a fault and 0.5 to fix it, against 5 to 17 hours to fix one in formal testing. It is software only, so it carries no finding here.
- **Read through a page reader:** SymbiYosys reference and engine source; abstract of Regnell and others; pcb-checklist; Libre Solar issues 4 and 6; IFA SISTEMA page; [RISC-V proof examples](https://yosyshq.readthedocs.io/projects/riscv-formal/en/latest/examplebugs.html), which list a divider that kept an old result after reset; [CERN's board review steps](https://ospo.docs.cern.ch/howtos/pcb-flow); [Hackaday's review offer](https://hackaday.com/2023/12/08/check-your-board-call-for-submissions), which takes open designs only.
- **Seen only as search results:** TI forum page on the 1G08 model; rules of a board-review forum; CERN open hardware review records from 2010 to 2018, whose pages have moved.
- **Refused or failed:** TI forum (403), ohwr.org review pages (404), MIT course pages (502).
- **Project pages:** smallest-stop and its review, STOPBOARD, PATCHREVIEW, STATUS, standards/which, evlogic (monitor, interfaces, evidence), `docs/rev-e/MONITOR.md`, audit tables.

## Changed after review

**Accepted, after checking at the source:**

| Point | What changed | Checked in |
|---|---|---|
| A second press defeats the cut | New section, now the headline. R1, R4, gate 2, cards A and B, and gate 5 follow it | Circuit list traced again; SCES794G table 8-1 |
| The bounce has a second way in | Added; confidence raised to high for the logic | Traced again |
| "Would still report a pass" was wrong for `prove` | The trap is now limited to `bmc` | SymbiYosys reference and engine source |
| Two state bits were missing | 27 bits and 134 million states; 65,536 for the short version | Redone by hand; TI's timer table shows that a rising clear pin can start a pulse |
| Card C's depth was tight | At least 1,500 steps | 1,280 + 12, plus the start |
| 35 % is a team of three | Said wherever it appears | Kantorowitz, table 1 |
| One reader and five faults prove little | Sum 4 added; the three readers are judged together | Redone by hand |
| Viewpoints may not help | Finding 4 added; no gain is claimed | Regnell abstract; Basili in full |
| Wide spread of inspection results | 8.5 to 92.7 % added | Wagner, table 7 |
| The leftover count does not fit gate 4 | Limited to gate 3 | Redone by hand |
| Trials missed both button holes and all passive parts | Seven events; resistors and capacitors added; 469 trials, not 156 | Redone by hand |
| The 12 % are citation slips | Said so in finding 6 | Bench audit, line 11 |
| The stopped clock was already known | Finding 12 reworded | `docs/rev-e/MONITOR.md` |
| Seven faults was a short list | Nine, with the second press and the 100 ms rule | smallest-stop |

**Where this page differs from the review:**
- **"About 2 of 5 for one reader has no support" goes too far.** The figure had no support in the source we cited. The 1996 study, which the reviewer could not open, gives group averages for single readers: 13 to 51 %, so 1 to 3 of 5. It is still software, not circuits.
- **The evidence on viewpoints is mixed, not mainly negative.** The study in favour used professionals and reached significance for both kinds of text in its second run. Its teams existed only on paper.
- **The second press does not defeat every stop.** Dropping the enable wire still opens the supply, because U10 also needs U8.
- **The reviewer's 273 trials leave out the passive parts that the review itself asks for.** With them it is 469.

**Still open:** nobody has run the proof. The second press, its cure and the bounce are hand traces, like the traces that missed the hole before. Smallest-stop still shows the old circuit and needs the same correction.
