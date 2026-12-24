# Coil current shows that a brake moved. Only a motor push shows that it holds

> **Corrected on 2026-12-23.** Where this page and the [report](REPORT.md) differ, use the report. The hoist patent no longer supports our 3.4° limit, and the 3.2 N·m limit for the one-time bench push has fallen.

**A brake can fail in two ways, and they need two different checks.**

| Question | What answers it | What it misses |
|---|---|---|
| Did the metal plate inside the brake move? | Coil current and voltage, or a small switch on the plate | Oil, glazed or worn lining, a weak spring. The plate moves normally and nothing holds |
| Does the brake hold? | The motor pushes against the closed brake while an angle sensor watches | A break after the gears. How well it stops a moving arm |

The maker of our brake says so about its own monitoring module: it checks only the mechanical switching, and tells nothing about braking torque (F1). Drive makers, robot makers, hoist builders and the German accident insurers all use the push.

**Our boards already have what the push test needs:** a drive that can push, the motor angle and the joint angle. The coil current pin can show the brake **opening**. It cannot show it **closing**, because the pin goes blind when the switch opens (F9).

Nothing here was measured by us. Numbers marked "by hand" are our arithmetic on makers' values.

## Words

- **Armature plate:** the steel plate in the brake. The coil pulls it to open the brake. Springs push it back to close it.
- **Signature:** the dent in the coil current while the plate moves.
- **Release voltage:** the lowest coil voltage that opens the brake. It rises as the lining wears.
- **Handover:** our planned stop. The drive lowers its torque while the board watches whether the brake takes the load ([HOLDARM](../../topics/HOLDARM.md)).
- **Static test torque:** a slow, steady push against a closed brake.

## What it would change in our design

1. **Make the start test 1.3 times the load, held 1 to 5 s.** STOPBOARD asks for 1.0 times. At the motor that is 1.50 N·m, about 18 A by hand (below).
2. **Repeat it at least every 8 hours or once per shift** if anybody can be under the arm. "At every start" is not enough for a robot that stays on.
3. **Do it with the arm hanging.** The brake sits on the motor shaft, so the motor can load it without the arm's weight. HOLDARM's "a hanging arm tests nothing" is true of the handover, not of a motor push.
4. **Allow more motor movement before calling slip.** The handover allows 3.4 degrees at the motor. The brake maker asks for at least 5 degrees plus twist and play. A healthy brake could be reported as bad.
5. **Keep the handover, but do not call it a brake test.** It shows that the brake carries the load at this arm position now. It shows no margin.
6. **Watch the coil current while the brake opens** (software only). No dent, or a late one, means: do not move.
7. **Add one voltage divider on the brake minus wire** if we want to see the brake close. This is a new part and one more pin per joint.
8. **Do not add a microswitch for grip.** It reports the plate, like the coil does.
9. **Test two brakes one at a time.** This closes a gap HOLDARM already admits.

None of this finds a brake that turns bad **between** tests. For that, only a second brake helps.

## The push test for our heavy joint, by hand

Inputs: load 17.3 N·m at the joint, gear 15:1, brake at least 4 N·m at the motor, 0.083 N·m per ampere peak (`joint/outside/data.py`). Gear friction is left out.

| Step | Sum | Result |
|---|---|---:|
| Load seen by the brake | 17.3 / 15 | 1.15 N·m |
| Test torque, 1.3 times | 1.3 × 1.153 | **1.50 N·m** |
| Motor current, arm hanging | 1.50 / 0.083 | **18 A peak** |
| Heat in the windings | 1.5 × 18.1² × 0.027 Ω | 13 W |
| Brake torque needed: 1.25 times the test | 1.25 × 1.50 | 1.87 N·m |
| Weakest healthy brake, over 100 °C | 4 × 0.7 | 2.8 N·m, enough |
| Highest test a cool brake should get | 4 / 1.25 | 3.2 N·m, 39 A |
| Same, over 100 °C | 2.8 / 1.25 | 2.24 N·m, 27 A |
| Allowed motor turn: 5 degrees, seen at the joint | 5 / 15 | 0.33 degrees |
| Same, at the hand 0.4 m out | 0.0873 / 15 × 0.4 m | 2.3 mm |

The motor is listed for 40 A in still air, so 18 A for a few seconds is modest.

**If the brake slips, the motor drives the arm** with up to 1.5 × 15 = 22.5 N·m. The program must stop the push at a small angle. Nobody may be near the joint.

**Proposed order** (design decision, not tested):

1. Arm hanging or parked. Brake closed. Wait 0.4 s, as BENCHDAY learned to do.
2. Raise the motor torque slowly, for example over 0.5 s, to 1.5 N·m. Hold for at least 1 s.
3. Watch the motor angle. Settling that stops is healthy. Movement that goes on is slip. Our limits: warn over 6 degrees, stop at 10. These two numbers are guesses.
4. Repeat the other way.
5. On failure: no release, no work, and a report that a power cycle does not clear.

Time by hand: about 2 s a direction, so 4 s a joint. Sixteen loaded joints one after another take about 64 s. Joints on different branches could run together.

## Findings

**F1. The maker's own electronic monitor cannot judge braking torque.**
- Value: "Conclusions on the braking torque are not possible", with oiled lining as the example. The manual also says that passing the wear limit is not reliably detected, and that a complete loss of torque is then possible.
- Source: mayr B.0286002.EN, ROBA-brake-checker plus DC, p. 2. [PDF](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-brake-checker/b.0286002.en.pdf)
- Type: maker's specification. Confidence: high. It limits the maker's own product.
- Affects: any plan to replace the push test by coil sensing. STOPBOARD start test.

**F2. The same module does see the plate open, close and drop out, without a sensor in the brake.**
- Value: up to 5 A, signal delay up to 20 ms. It works with fast switch-off limited to about 60 V, close to our 68 V clamp. Detection is unreliable during fast on-off switching. The maker allows only its listed brakes, and the manual names ROBA-stop, not our ROBA-servostop.
- Source: same manual, pp. 4, 5, 8, 9.
- Type: maker's specification. Confidence: high for the module, medium that it carries over to our brake.
- Affects: STOPBOARD brake drive.

**F3. The dent is large enough to see on small robot brakes.**
- Value: the current drops by 0.15 to 0.37 A when the plate is pulled in, and the drop lasts about 4 to 8 ms. Wear moves it later and to a higher current. On release, the returning plate makes the current rise again.
- Source: Kawasaki patent [US10994412B2](https://patents.google.com/patent/US10994412B2/en), description.
- Type: vendor claim. The brake type is not ours. Confidence: medium.
- Affects: BOARDFIRMWARE, which reads the pins every 0.5 ms. That gives 8 to 16 readings inside the dent.

**F4. The maker of our brake has patented a wear warning from the same signal.**
- Value: it finds the start of plate movement from current, voltage and coil resistance. It then works out how much of the available pull was used. The claims name warning levels between 50 and 99 %, chosen for each brake.
- Source: mayr patent [US11869713B2](https://patents.google.com/patent/US11869713B2/en), claims 1, 7 to 9 and 10 to 13.
- Type: vendor claim. Confidence: high that the method exists, low for any number on our brake.
- Note: this patent is recent. Check it before building the same method into anything sold.

**F5. Our brake's wear is specified by its release voltage.**
- Value: at most 90 % of the 24 V opening voltage, so 21.6 V, on a brake at its hottest working temperature.
- Source: mayr B.8981.EN, section 12, p. 26 (project copy).
- Type: maker's specification. Confidence: high.
- Affects: STOPBOARD. Q5 already switches the 24 V on and off, so a slow rise of its on-time could find the opening point. The drive must hold the load meanwhile. This is an idea, not a tested function.

**F6. The maker of our brake prescribes a slow push, and says how far a good brake may turn.**
- Value: test torque above load times 1.0 to 1.3. Brake torque at least 1.25 times the test torque. Allowed turn at least the twist, plus play, plus **5 degrees of rotor turn** to build up friction. Hold 1 to 5 s. No sudden push. If it fails: inspect, perhaps rub the lining in, test again.
- Source: mayr, "Remarks and recommendations for the static brake test", 04/26/2022, pp. 1 and 2. B.8981.EN, section 10.4, p. 25, says the test must be repeated regularly.
- Type: maker's specification. Confidence: high.
- Affects: HOLDARM limits, STOPBOARD start test, BENCHDAY step 4.

**F7. The German accident insurers ask for 1.3 times the load, every shift, by itself.**
- Value: 1.3 times the load torque, at the latest after about 8 hours or one shift, in a safe position. Two brakes are tested one after the other, each against 1.0 times the load. At commissioning a bad brake must be simulated to prove that the test notices it. They name wear and oil as causes of lost torque.
- Source: DGUV FBHM-005, table 2, items 2.1 to 2.6. [English edition](https://publikationen.dguv.de/widgets/pdf/download/article/4334), pp. 9 and 10.
- Type: safety guidance for vertical axes with people below. Confidence: high. It is not written for hobby robots, but the danger is the same.
- Affects: STOPBOARD, HOLDARM, BENCHDAY.

**F8. A static test does not prove a good emergency stop.**
- Value: after a passed static test the stopping distance can still be slightly longer, because friction differs between standing and sliding.
- Source: DGUV FBHM-005, section 4 (English edition p. 3).
- Type: safety guidance. Confidence: high.
- Affects: BENCHDAY step 6, which times the brake on a turning motor and should stay.

**F9. Our current pin sees the brake open but not close.**
- Value: the sense resistor sits under the minus switch Q6. When Q6 opens, the coil current goes through D6 to ground and misses the resistor.
- Source: STOPBOARD brake rows, `studies/stopspec/signals.csv` line 8, and `PowerOffBrake.pins()` in `joint/outside/brake.py`.
- Type: code reading. Confidence: high for the paper design.
- By hand, from our estimated coil (0.43 to 1.35 H, 9.55 Ω): the current reaches zero 5 to 16 ms after switch-off, as time constant × ln(76/68). The maker's torque starts at 15 ms. So the current may be gone before the plate lands, and the coil **voltage** is the better place to look.
- Affects: STOPBOARD brake drive.

**F10. The industry's standard push test is built into servo drives.**
- Value: the drive pushes a set torque against the closed brake. If the axis moves beyond a set tolerance, the brake must be serviced. It needs an encoder, tests up to two brakes, and offers a longer ramp where a gearbox has play.
- Source: Siemens SINAMICS S120 Safety Integrated, 06/2020, printed pp. 68 and 144 to 147. [PDF](https://cache.industry.siemens.com/dl/files/722/109781722/att_1031219/v1/S120_safety_fct_man_0620_en-US.pdf)
- Second source: [Lenze i950 note](https://www.lenze.com/sk-sk/go/akb/202100187/1). It first measures the holding torque with the brake open, then adds the test torque. Movement should stay within play and twist, "in the range of angular degrees".
- Type: maker's specification. Confidence: high.
- Affects: supports STOPBOARD's start test.

**F11. Hoists have used our careful handover since the 1990s.**
- Value: set the brake, keep about 100 % of the load current for 300 to 400 ms, then step it down by 25 % at a time while counting encoder pulses. More than about 5 to 10 pulses at 1024 a turn means a bad brake. The motor then keeps the load, hoisting is blocked and lowering stays possible. The operator cannot clear the fault.
- By hand: 5 to 10 pulses are 1.8 to 3.5 degrees at the motor. This is the *preferred* limit. The patent allows up to 50 pulses, 17.6 degrees.
- Source: Harnischfeger patent [US5343134A](https://patents.google.com/patent/US5343134A/en), filed 1993. Rockwell's [US7268514B2](https://patents.google.com/patent/US7268514B2/en) describes the same with a ramp, and gives the torque back if the shaft turns.
- Type: vendor claim. Confidence: high that the method is old and known, medium for the numbers.
- Affects: HOLDARM. It supports the handover, and "lowering stays possible" is a useful addition.

**F12. A switch on the plate misses a broken spring.**
- Value: if a spring breaks and the lever still moves, a conventional microswitch does not notice the lost force.
- Source: Inventio elevator patent [US5255760A](https://patents.google.com/patent/US5255760A/en), background section.
- Type: vendor claim. Confidence: high, since it follows from what the switch touches.
- Affects: the idea of buying a brake with a switch.

**F13. Elevators watch the switches, but they also have two brakes.**
- Value: each brake circuit has its own switch. The controller expects a change after every open and close order. One controller allows a window of up to 2000 ms, another is preset to 500 ms. On a fault the lift stays blocked, even after switching off and on.
- Source: [KW DAVID manual](https://www.kw-aufzugstechnik.com/wp-content/uploads/2023/01/Bremselementeueberwachung-DAVID-606-613-623-2005-V105-E.pdf) V105, pp. 6 to 8. [Yaskawa test report](https://www.yaskawa.de/_downloads/download_d19497) on EN 81-20:2020 clauses 5.6.6.2 and 5.6.7.3 (German).
- Type: maker's specification. Confidence: high.
- Affects: the fault must stay locked on our board too. A switch alone is not a model for a joint with one brake.

**F14. Robot makers test by moving or pushing, not by coil current alone.**
- KUKA, as Beckhoff documents it: the robot speeds up to a set limit, brakes, and reports failed, passed but worn, or passed. If a brake fails, it drives to a safe parking position. [Page](https://infosys.beckhoff.com/content/1033/tf5120/20778016395.html).
- A KUKA patent uses a joint torque sensor while the motor torque rises against the closed brake. [US8069714B2](https://patents.google.com/patent/US8069714B2/en).
- Universal Robots UR20: the joint has a pin brake. If engaged, the joint moves only 1 to 2 degrees by hand. [Page](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-serv-man/UR20/serv-man-validate-joint.htm).
- Type: maker's specification, and vendor claim for the patent. Confidence: medium. KUKA's own manual was not read.
- Affects: a parking position for a failed brake is missing in our pages.

**F15. "Does not open" is found by a small move.**
- Value: a Nachi patent orders a tiny move and compares the encoder with a reference. Too little movement means that the brake is still closed.
- Source: [US12337486B2](https://patents.google.com/patent/US12337486B2/en).
- Type: vendor claim. Confidence: medium.
- By hand for our joint: a fully closed brake resists with at least 4 N·m, which is 48 A at the motor. A plate that only drags is harder to see: 0.25 N·m is 3 A.
- Affects: STOPBOARD power-up step 5.

**F16. New brakes, and brakes after storage, may hold less until rubbed in.**
- Value: Kendrion always requires a further break-in after mounting, then a static torque check. mayr says a run-in may be needed after long storage.
- Source: Kendrion High Torque operating instructions 86 611..P00, p. 47. mayr B.8981.EN, section 10.2, p. 25.
- Type: maker's specification. Confidence: high.
- Affects: BENCHDAY. A low first reading may not mean a bad brake.

## What our board could do

| Check | New parts | Finds | Does not find |
|---|---|---|---|
| Push test at start and every shift | none | Oil, wear, weak spring, stuck plate, open gate | A later failure. A break after the gears |
| Handover at each planned stop | none | A dead brake, before the drive lets go | A weak brake that still carries this load |
| Dent in the current while opening | none | Plate did not open, slow opening | Loss of friction |
| Small move after opening | none | Brake still closed | Light rubbing |
| Coil resistance from voltage and current | none, if the 24 V rail is read | A hot coil, so 10 to 30 % less torque by the maker's table | The lining's own temperature |
| Slow rise to the release voltage | none | Wear | Oil |
| Voltage on the brake minus wire | divider, 1 pin a joint | Plate did not close, slow closing | Loss of friction |
| Microswitch | switch, wire, 1 pin | Plate position | Loss of friction |

**The plus switch's own fault pin is no substitute.** The TPS1H200A reports an open load only below 10 to 20 mA (TI SLVSEE0E, diagnostics table). It finds a broken wire. It does not see the plate.

**Pins:** STOPBOARD counts 68 for four joints against 86 on the 100-pin part. Four more fit.

## Contradictions with our pages

| Page | It says | The source says |
|---|---|---|
| `studies/holdarm/hold.py` line 25 (`motor=.004`), and HOLDARM line 35 | Slip is 0.004 rad at the joint. That is 0.060 rad, 3.4 degrees, at the motor. It applies to the joint with one brake | mayr: allow at least 5 degrees of rotor turn, plus twist and play. **A healthy brake may be reported as slipping.** This needs a measurement |
| STOPBOARD line 255 | The brake must carry at least the largest load, 17.3 N·m | DGUV: 1.3 times, so 22.5 N·m at the joint. mayr: 1.0 to 1.3 |
| STOPBOARD line 255 | Test "with the arm supported or close to a stop, and count gravity in" | Not wrong. Hanging is simpler, because the brake is on the motor shaft |
| STOPBOARD, start test | At every start, at least once per working day | DGUV: at the latest about every 8 hours or each shift |
| STOPBOARD line 254 | "Brake current flows. Each switch alone stops it" sits among the brake checks | This tests wires and switches. It says nothing about the plate or the lining |
| HOLDARM line 12 | The handover "finds a brake that is already dead" | True, but only dead. With the arm 60 degrees from level the load is halved. A brake that still gives 0.6 N·m, instead of 4, could pass. By hand 17.3 × 0.5 / 15 |
| HOLDARM line 38 | "A hanging arm tests nothing" | True of the handover only |
| BENCHDAY step 4 | Pushes up to about 4 N·m | The leaflet's margin gives 3.2 N·m. B.8981.EN p. 25 allows a push up to the lower torque limit. **The maker's two papers differ.** Whether to reach 4 N·m even once is the owner's decision; this page approves no bench test. Do not repeat it daily |

## Evidence against our own advice

- **More testing is not free.** A failed push slides the lining. mayr wants the torque built up slowly to avoid wear.
- **A test program is one more way to push the wrong way.** It drives the motor against a closed brake, which BOARDFIRMWARE treats as a fault after 10 s or on movement. The test needs its own narrow exception.
- **Coil sensing may give false alarms.** mayr offers a switch to turn detection off, for example for damped brakes.
- **The handover could be too strict,** as shown above. A false "bad brake" leaves a robot holding its arm with a warm motor and calling for help.

## What remains unknown

- **How big the dent is on the size 80 brake.** mayr publishes neither coil inductance nor a current curve in the manual we read.
- **Whether 5 degrees really occur** on a rubbed-in size 80 brake at 1.15 N·m.
- **How often such brakes fail, and in which way.** We found no published rate for small robot brakes. The searches covered brake health monitoring, coil current, life tests and robot arm accidents. They returned mostly patents.
- **How the friction falls with a trace of gear grease.** Not found for this brake.
- **Required intervals for brake force checks in elevators.** Unverified. The standard itself was not read, and no opened source gave the interval.
- **KUKA's and Franka's own test intervals.** Unverified, see below.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**E1. How far does a healthy brake turn before it holds?**
- Why: it decides whether the handover raises false alarms.
- Method: bench, motor and brake only, no arm. Raise the torque to 1.15, 1.5 and 2.2 N·m over 0.5 s and hold 3 s. Record the motor angle. Twenty times each way, before and after rubbing in.
- Expected by hand: up to 5 degrees, then still.
- Would change our minds: under 2 degrees every time. Then 3.4 degrees is a good limit.
- Load: hardware. Priority: high.

**E2. Does the handover simulation survive a brake that settles by 5 degrees?**
- Why: our brake model grips without turning first.
- Method: let the brake torque rise with rotor angle over 5 degrees. Repeat healthy planned stops with limits of 0.004, 0.006 and 0.008 rad at the joint.
- Expected by hand: 5 degrees are 0.0058 rad at the joint, over the 0.004 limit. Healthy stops would then be called bad.
- Would change our minds: no healthy stop is called bad at 0.004.
- Load: light for one machine, heavy for a full set. Priority: high.

**E3. Can the existing current pin see the brake open?**
- Method: apply 24 V to the coil. Record the current at 2 kHz, first free, then with the plate held mechanically. Repeat at 20 °C and warm.
- Expected: a dent of 0.1 to 0.4 A near 70 ms if our brake resembles Kawasaki's. None with the plate held.
- Would change our minds: a dent under 20 mA, or one that also appears with the plate held.
- Load: hardware, current-limited supply. Priority: medium.

**E4. Can the voltage on the minus wire show the brake closing?**
- Method: as E3, but switch off from 8 V into the 68 V clamp. Record the coil voltage for 50 ms.
- Expected by hand: the clamp ends after 5 to 16 ms, then a small bump as the plate lands.
- Would change our minds: no bump above the noise. Then leave the divider out.
- Load: hardware. Priority: medium.

**E5. Does the push test catch a weak brake in simulation?**
- Method: add the 1.3 times push to the virtual joint. Give the brake 0, 30, 45 and 100 % of 4 N·m.
- Expected by hand: 0 % and 30 % (1.2 N·m) fail against 1.5 N·m. 45 % (1.8 N·m) passes. 30 % would pass today's handover, which needs 1.15.
- Would change our minds: the handover already catches 30 %.
- Load: light. Priority: high.

## Sources opened

**Read directly as text from the PDF:**
- mayr B.8981.EN, 15/11/2022 (project copy): pp. 15, 18, 21, 24 to 27.
- mayr static brake test leaflet, 04/26/2022 (project copy): both pages.
- mayr B.0286002.EN: pp. 2, 4, 5, 8, 9, 14.
- Siemens S120 Safety Integrated 06/2020: the brake test sections, printed pp. 68 and 144 to 149.
- DGUV FBHM-005, German edition: sections 2 to 4, table 2. English edition: pp. 1 to 3, 9, 10, partly.
- Kendrion High Torque instructions: pp. 45 to 47.
- KW DAVID brake monitoring manual V105: function description. Yaskawa test report: main points only.
- TI TPS1H200A-Q1 data sheet: diagnostics table.

**Read through a web tool that answers questions about a page, not word for word:** all patents linked above, the Lenze, Beckhoff and Universal Robots pages, and mayr's [product page](https://www.mayr.com/en/products/safety-brakes/supply-and-monitoring-components/roba-brake-checker~2134) and [article](https://www.mayr.com/de/blog/intelligent-monitoring-of-safety-brakes~1487) on the brake-checker. Check the patent numbers against the original text before building on them. Two more patents were read this way and only support the picture: [EP1462673B1](https://patents.google.com/patent/EP1462673B1/en) and [US9803712B2](https://patents.google.com/patent/US9803712B2/en), wear from coil current.

**Could not be opened:**
- SEW-Eurodrive brake test pages: connection timed out.
- The original PDF of US11869713 has no text layer, so only the web version was read. A copy lies in the untracked data sheet folder, although it is not a data sheet.
- Franka Research 3 product manual, Rockwell PowerFlex 750 programming manual, NewLift brake manual: not read. The web tool refused them because of its own rate limit.
- KUKA's own brake test manual: only third-party pages were found, and they contradict each other. Not used.
- EN 81-20: not freely available, not read.
