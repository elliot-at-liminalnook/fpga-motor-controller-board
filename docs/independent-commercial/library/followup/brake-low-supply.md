# When the brake's 24 V sags, the brake closes. Our board may not see it

2026-12-23, corrected after [review](brake-low-supply-REVIEW.md). Reading and hand sums only. Nothing was built, simulated or measured for this page. Every "our" number is an estimate.

**The answer**

- **While the brake is open, a slow sag makes it snap shut, not drag.** By hand, 78 to 98 % of the grip is back at once. That holds the arm, but it stops a moving joint without an order.
- **Dragging comes from a bad opening.** If the 24 V opening push is missing, weak or too short, the brake can keep part of its grip. The motor then turns against it.
- **Our board can miss both cases.** It objects only below 0.4 A of coil current, and never to a low 24 V rail while running. The drive does not watch that rail at all.
- **Fix the pulses first: let their share follow the measured rail, so that the coil always gets 8 V.** This stays inside the maker's figures. Holding by current comes later, after a bench test or an answer from mayr.
- **Push for 200 ms, not 140 ms.** 140 ms is mayr's minimum and leaves a worn brake no margin.
- **Nobody publishes the drop-out current of this brake.** *Drop-out* is the moment the spring wins and the brake closes. Our guess is 0.25 to 0.54 A, against 0.84 A of healthy cold holding current.

This is program work with parts already planned. It is no argument for a custom drive.

*Overexcitation* means the short 24 V push that opens the brake. Afterwards 8 V holds it open.

## What to change

| Check | Limit | What it catches | Part |
|---|---|---|---|
| Hold at 8 V | Pulse share = 8.96 / (rail + 0.63), all in volts | Sag, down to a rail of 14 V | 24 V input, Q5 pulses |
| Opening push | 200 ms, not 140 ms | Worn brake | Program |
| Push arrived | At its end: above 1.1 A **and** rail at least 22.6 V, or close again | Missing or weak push. **Does not prove that the plate moved** | Brake current input, 24 V input |
| Too little holding current | Below 0.54 A for 5 ms: close, tell the robot | A brake about to drop, or already dropped | Brake current input |
| Rail low while running | Below 21.6 V: open no brake, ask for a planned stop | Slow sag | 24 V input, power good pin |
| Rail very low | Below 14 V: close all brakes together | Brakes dropping one by one | 24 V input |
| First movement | Half the difference between motor torque up and down, more than 0.7 N·m | Dragging brake | Torque report of the drive |

The limits are **our choices**, worked out below. A bench test must confirm them.

## Hand sums

**1. Current.** The coil has 8² / 6.7 = 9.55 Ω (mayr p. 15). We assume that is at 20 °C; mayr does not say.
- Open: 24 / 9.55 = 2.51 A. Hold: 8 / 9.55 = 0.84 A.
- Copper at 120 °C: 9.55 × (234.5 + 120) / (234.5 + 20) = 13.3 Ω (textbook copper rule).
- So 8 V gives only 8 / 13.3 = **0.60 A** in a coil at 120 °C.

**2. Highest likely drop-out current: 0.54 A.**
- mayr allows ±10 % on the nominal coil voltage (p. 20). His drawing sets holding voltage equal to nominal voltage (p. 21). So 7.2 V must still hold.
- He designs the brake for 120 °C (p. 19). 7.2 / 13.3 = **0.54 A**. A healthy brake should let go below that.
- Our brake model assumes 30, 50 or 70 % of 0.84 A. The 70 % case (0.59 A) contradicts this and should go. 64 % is 0.54 A.

**3. Grip left.** The coil's *time constant* τ (how slowly its current changes) follows from mayr's 15 and 60 ms.

| Assumed share | Drop-out | τ | Opens at about | Grip left if only 8 V is ever applied | Grip just after a drop-out |
|---:|---:|---:|---:|---:|---:|
| 30 % | 0.25 A | 45 ms | 1.62 A (capped) | 73 % | 98 % |
| 50 % | 0.42 A | 74 ms | 1.53 A | 70 % | 92 % |
| 64 % | 0.54 A | 115 ms | 1.14 A | 46 % | 78 % |
| 70 %, ruled out by sum 2 | 0.59 A | 141 ms | 0.98 A | 27 % | 64 % |

- "Opens at" = 2.51 × (1 − e^(−70 ms / τ)), using mayr's 70 ms opening time.
- The cap: we read ±10 % to cover the 24 V too. Then even a hot brake opens at 21.6 / 13.3 = 1.62 A. The formula alone gives 1.99 A in the first row.
- "Grip left" = 1 − (current / opening current)². Magnetic pull grows with the square of the current at a fixed gap. Iron saturation is ignored.
- **Weak point:** τ comes from switching off, with a small gap. While opening, the gap is larger and the current rises faster. The true values may differ. Card B decides.
- **Why it snaps:** as the plate leaves the magnet, the gap grows and the pull falls further. This brake is "not noise-reduced" (p. 14), so we expect no damping that could hold the plate half-way. Too long screws can (p. 23).

**4. How strong the grip is.** mayr's 4 N·m is a lower limit, with up to +75 %: **7 N·m** (p. 15).
- Drag with 8 V only: 0.46 × 4 = 1.8 N·m up to 0.73 × 7 = 5.1 N·m.
- A hot brake is weaker. Above 100 °C mayr takes off 30 %: 2.8 N·m. Just after a drop-out: 0.78 × 2.8 × 15 = 33 N·m at the joint. That still holds our 17.3 N·m.

**5. A fixed pulse share passes the sag on.** The program uses 33.3 % pulses. An [earlier page](../stopboards/watching.md) finds 7.3 V at the coil, not 8 V.
- Cold: 7.3 / 9.55 = 0.76 A. At 120 °C: about 0.55 A, with a perfect 24 V rail.
- The coil gets less than 7.2 V as soon as the rail is under (7.2 + 0.88 + 0.07) / 0.333 − 0.63 = 23.8 V.

| Current | Rail, coil at 20 °C | Rail, coil at 120 °C |
|---:|---:|---:|
| 0.54 A | 17.5 V | 23.6 V |
| 0.42 A | 14.0 V | 18.7 V |
| 0.40 A, today's alarm | 13.4 V | 17.9 V |
| 0.25 A | 9.0 V | 11.8 V |

- **Reading:** a cold brake that lets go at 0.54 A closes at 17.5 V. Our alarm waits until 13.4 V.
- **With the fixed share, 0.54 A is no usable alarm.** A healthy hot coil already sits at 0.55 A. The pulses must be corrected first.

**6. The corrected pulse share.** Share = (8 V + 0.88 V diode + 0.08 V in Q6) / (rail − 0.25 V in Q5 + 0.88 V).
- 24 V: 8.96 / 24.63 = 36 %. 21.6 V: 40 %. 14 V: 61 %.
- A healthy coil then carries 0.84 A cold and 0.60 A at 120 °C. The 0.54 A alarm sits 10 % below the hot value. That is narrow, and false alarms are possible in a very hot coil.

**7. Why not hold at 0.70 A yet.** An earlier version of this page advised that.
- Cold: 0.70 × 9.55 = 6.7 V, below the 7.2 V that mayr allows. The coil needs 40 °C before 0.70 A means 7.2 V.
- At 120 °C: 0.70² × 13.3 = 6.5 W. mayr's 8 V gives 4.8 W there, so this is 35 % more heat.
- In favour: pull follows current, not voltage. It may work well, but only a test or mayr can say so.

**8. How long a dip may last.** The rail goes to zero, the coil current circles through its diode.
- Cold, from 0.84 A to drop-out: about 45 ms, by mayr's own times (60 − 15 ms), ±20 % on each.
- At 120 °C, from 0.60 to 0.54 A: 3, 5 or 8 ms for the first three τ.
- So the 0.54 A alarm gives **no early warning of a dead rail**. It warns only of a slow sag. The rail limits must do the rest.

**9. The opening push.**
- mayr: 70 ms to open, twice that at the largest air gap, ±20 % (p. 18). A slow, worn brake needs 70 × 1.2 × 2 = **168 ms**.
- He allows 2 to 3 times 70 ms, so 140 to 210 ms (p. 18). On p. 21 he asks for "at least" 2 to 2.5 times. Too long and too short are both prohibited (p. 19). 200 ms fits all three.
- Current in a coil at 120 °C with a perfect 24 V rail, less 0.2 V for wires and 0.52 Ω in the switches. The cap of sum 3 is 1.62 A:

| τ, cold | After 140 ms | After 200 ms |
|---:|---:|---:|
| 45 ms | 1.70 A | 1.72 A |
| 74 ms | 1.61 A | 1.69 A |
| 115 ms | 1.43 A | 1.58 A |

- **Rail limit:** 21.6 V at the coil + 0.8 V in the switches + 0.2 V in the wires = **22.6 V**. This is necessary, not sufficient: at 22.6 V the current only creeps towards 1.62 A.
- **Current limit:** at 22.6 V a hot coil reaches 1.49 to 1.62 A in 200 ms. With 8 V only, a coil never passes 0.84 A. So 1.1 A lies between. A cold coil passes 1.1 A even at 12 V, so the rail must be checked too.

**10. Heat of a dragging brake.** Power = torque × motor speed. The motor turns 15 times faster than the joint.

| Case | Power in the brake | Time to 200 J | Time to 200 kJ |
|---|---:|---:|---:|
| 7 N·m, joint at 1 rad/s | 105 W | 1.9 s | 32 min |
| 4 N·m, joint at 1 rad/s | 60 W | 3.3 s | 56 min |
| 4 N·m, joint at 6 rad/s | 360 W | 0.6 s | 9 min |
| 1.8 N·m, joint at 1 rad/s | 27 W | 7.4 s | 2.1 h |

- 200 J is mayr's limit for one stop. 200 kJ is 1000 such stops, his wear figure (p. 16). Using it for steady rubbing is **our** stretch.
- Whole brake as steel, 0.52 kg × 470 J/(kg·K) = 244 J/K, no cooling: 60 W heats it from 60 to 120 °C in about 4 min, 105 W in 2.3 min. The lining gets hot much sooner.

**11. Can the drive push through a closed brake?** 0.083 N·m per ampere, limit 60 A in our model. The load is 17.3 / 15 = 1.15 N·m at the motor.
- Lifting, 4 N·m brake: (4 + 1.15) / 0.083 = 62 A. Just not.
- Lowering: (4 − 1.15) / 0.083 = 34 A. Yes. Above 60 × 0.083 + 1.15 = 6.1 N·m also not.

**12. Does the board see that?** Only a strong drag.
- Our simulated robot computer adds the torque for the load in advance (`joint/host.py`). The drive must then find the whole drag from its position error, at 400 N·m/rad and without an integral part.
- 4 N·m: 4 × 15 / 400 = 0.15 rad, 60 mm at the hand. The board's limit is 0.10 rad, so it stops.
- The limit is reached at 0.10 × 400 / 15 = **2.7 N·m**. A drag of 1.8 to 2.7 N·m passes, with the hand up to 40 mm off its path.
- A fully closed brake also passes, as long as the plan moves the joint by less than 0.10 rad.

**13. The first movement.** Healthy simulated joints show up to 7.2 N·m of gear friction, 0.48 N·m at the motor (comment in `joint/outside/boards.py`).
- One limit on torque alone gives false alarms: an unknown 1 kg in the hand adds 9.81 × 0.4 / 15 = 0.26 N·m, together 0.74 N·m.
- Move a little up and down at the same slow speed instead. The load cancels: (up − down) / 2 leaves only friction. 0.7 N·m lies between 0.48 and 1.8 N·m.

## Findings

**1. mayr forbids opening without overexcitation, and publishes no drop-out value.**
- *Value:* size 80: 24 V to open, 8 V to hold, ±10 % on the nominal voltage. The list of prohibited uses contains "No overexcitation".
- *Limit:* his general text on p. 20 also describes opening at nominal voltage. So a new brake may open at 8 V, and our "grip left" would then be zero.
- *Source:* mayr B.8981.EN (2023-11) pp. 15, 19, 20, 21; whole text searched for drop-out, holding and release values. Local `docs/datasheets/revc/mayr-8981.pdf`; the maker is at [mayr.com](https://www.mayr.com).
- *Type:* maker's specification. *Confidence:* high. That ±10 % also covers the 24 V push is our reading: medium.
- *Affects:* `topics/STOPBOARD.md`, `joint/outside/brake.py`.

**2. The 70 % case of our drop-out guess should go.**
- *Value:* at most 0.54 A, or 64 % of 0.84 A. *Source:* B.8981.EN pp. 15, 19, 20, 21; sum 2.
- *Type:* estimate from the maker's figures. *Confidence:* medium: mayr never states a drop-out current.
- *Affects:* `studies/stopspec/circuits.py` line 129, `DROP`.

**3. The nearest published test measured opening, not letting go.**
- *Value:* a 0.8 N·m spring brake opened at 0.30 ± 0.02 A across a 0.20 mm gap. At 120 °C it needed 11.8 V, where 9.5 V was predicted. No drop-out current is given.
- *Lesson:* opening at low voltage was 24 % worse than calculated. Our sums may err as much.
- *Source:* [Baek and others 2026](https://www.mdpi.com/2075-1702/14/12/1392), sections 5.2 and 5.3. Read to the end through a web tool.
- *Type:* measured by others, three samples. *Confidence:* medium: another brake, second-hand reading.
- *Affects:* `joint/outside/brake.py`.

**4. Servo makers promise only that the brake closes at 1 V or more.**
- *Value:* "release voltage", 1 V or more, for 24 V holding brakes: Nidec 0.16 to 9.55 N·m, Panasonic from 0.29 N·m. We read this as the voltage at which the brake lets go of its magnet.
- *Use:* a lower limit. It says nothing about how early a brake may drop.
- *Source:* Nidec Digitax SF data sheet p. 11, local `library/digitax_sf.pdf`. [Panasonic MINAS A6 catalogue](https://se.ftcelectronics.com/datasheets-15/MFECA0100ETD.pdf), "Specifications of Built-in Holding Brake", dealer copy.
- *Type:* maker's specification. *Confidence:* high for the numbers, medium for our reading of the term.
- *Affects:* the lower end of `DROP`.

**5. mayr treats creeping drop-out as a real fault and sells a monitor for it.**
- *Value:* the brake checker watches an energised brake for unwanted closing. It warns early of wear, falling supply voltage and a warming coil. An 8 V version exists: article 7066765, 5 A up to 45 °C, input 12 to 32 V.
- *Limit:* it judges movement only, not torque. It needs our 24 V rail, because a full battery has 37.8 V. We did not check that it is approved for size 80.
- *Source:* [B.0286002.EN](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-brake-checker/b.0286002.en.pdf) pp. 2, 5, 8, 14.
- *Type:* maker's specification. *Confidence:* high.
- *Affects:* `topics/STOPBOARD.md`: a bought alternative for the first joint.

**6. Our board overlooks a slow sag.**
- *Value:* it closes the brake below 0.4 A or above 1.45 A. The rail is judged only above 28 V. The low limit of 20 V exists in the start test alone.
- *Also:* "24 V brake rail low: kept, at once" in our table was walked with 0 V, never with 18 V. The virtual joint always reports exactly 24 V.
- *Source:* `studies/stopspec/walk.py`, functions `rules` and the start test; `studies/boardfirmware/fw/stopboard.c` lines 164 and 206; `joint/outside/boards.py` line 140.
- *Type:* code reading. *Confidence:* high.
- *Affects:* those files, and `topics/STOPBOARD.md`, "Each part, broken" and the limits table, where 0.4 A is missing.

**7. A missing opening push looks healthy to our board.**
- *Value:* 8 V alone gives about 0.76 A, inside the allowed 0.4 to 1.45 A. The board also ignores the current for the first 0.6 s.
- *What is left:* the motion check. In our simulation 6 of 16 machines never noticed a brake that stayed shut, with the hand up to 47 mm off its path.
- *Source:* `stopboard.c` lines 17 and 206; [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), row "brake never opened".
- *Type:* code reading, our simulation. *Confidence:* high for the code, medium for the counts.
- *Affects:* `topics/STOPBOARD.md`, power-up step 5.

**8. The opening push is as short as mayr allows.**
- *Value:* `.full = 280` steps of 0.5 ms = 140 ms. A slow, worn brake may need 168 ms (sum 9). 200 ms is 400 steps.
- *Source:* `stopboard.c` line 17; B.8981.EN pp. 18, 19, 21. *Type:* code reading, maker's specification. *Confidence:* high for the times. Whether a real worn brake fails at 140 ms is untested.
- *Affects:* `stopboard.c`, `topics/STOPBOARD.md`.

**9. The drive cannot see the 24 V rail.**
- *Value:* moteus reports undervoltage only when its own motor supply falls below 4 V. Its alarm on position error (`fault_position_error`) is off as delivered. Our joint model turns it on at 0.5.
- *Source:* moteus `fw/bldc_servo_control.h` lines 1365 and 1790, `fw/bldc_servo_structs.h` line 574, local copy; `joint/outside/data.py` line 35.
- *Type:* code reading. *Confidence:* high.
- *Affects:* `topics/WATCHER.md`.

**10. The force sensor would see most dragging, but today it only advises.**
- *Value:* the rule fires when sensor and motor torque differ by 1.5 + 30 % of the motor torque + 9 N·m while moving. When lifting, a drag above 1.5 N·m passes that limit. Our weakest case, 1.8 N·m, gives 27 N·m against a limit of about 24.
- *Use:* it covers the 1.8 to 2.7 N·m that the position limit misses.
- *Source:* `joint/outside/boards.py` line 154; sums 4 and 12. *Type:* code reading, estimate. *Confidence:* medium.
- *Affects:* `topics/VIRTUALJOINT.md`.

**11. An empty battery leaves little room for opening.**
- *Value:* our pack falls to 24.8 V, empty and loaded. The 24 V converter (LM5013) can only step down. By hand: 24.8 − 2.5 A × 0.25 Ω − about 0.4 V for coil and off-time = **23.8 V**, against 22.6 V needed.
- *Limit:* 0.25 Ω is a typical value at 0.1 A. No largest value is given. If a warm switch had twice that, 23.2 V would remain. The choke is not chosen.
- *Source:* [LM5013](https://www.ti.com/lit/ds/symlink/lm5013.pdf) SNVSCB3 pp. 7, 14; [PACKAGE](../../topics/PACKAGE.md) line 21.
- *Type:* maker's specification, estimate. *Confidence:* medium.
- *Affects:* `topics/STOPBOARD.md`, 24 V rail.

**12. Three planned parts can measure the sag, one cannot.**
- *Brake current input:* sees the coil current between pulses too, because Q6 stays on. *24 V input:* scaled to 40 V, so 0.01 V per step before part tolerances.
- *Power good pin of the LM5013:* goes low at 1.05 to 1.12 V of a 1.2 V reference, so at 21.0 to 22.4 V of rail. It needs one resistor and one input. It is not in our pin list.
- *Trap:* that pin goes high again only at 1.1 to 1.2 V, so at 22.0 to 24.0 V of rail. Some chips may never report "good" again after a sag. Use the pin as an alarm, and the 24 V input to clear it.
- *Q5 (TPS1H200A) cannot:* its open-load alarm needs less than 20 mA, and it works down to 4 V.
- *Source:* LM5013 pp. 7, 15; [TPS1H200A-Q1](https://www.ti.com/lit/ds/symlink/tps1h200a-q1.pdf) SLVSEE0E pp. 4, 6; `stopspec/signals.csv`; `stopboard.c` line 164.
- *Type:* maker's specification, code reading. *Confidence:* high.
- *Affects:* `studies/stopspec/signals.csv`.

**13. Holding by current is an established method, but not yet approved for our brake.**
- *Value:* TI's brake design keeps the holding current constant when the input voltage varies, and switches off below 17 V. It is built for brakes up to 2 A. Ours takes 2.5 A while opening.
- *Source:* [TIDUE38](https://www.ti.com/lit/pdf/tidue38) pp. 1, 3, 10. *Type:* maker's reference design. *Confidence:* high for the principle.
- *Affects:* `boardfirmware/fw/board_g474.c` line 114, the fixed 33.3 %.

**14. One maker's brake controller switches off at 21 V.**
- *Value:* Miki Pulley gives its BXR-LE brakes (0.06 to 3.2 N·m) 24 V for 0.2 s, then 7 V by pulses. At an input of 21 V or less the output is cut.
- *Use:* a precedent for one simple, high limit. Our 14 V keeps a walking robot up for longer. Which is safer is a choice for the whole robot.
- *Source:* [Miki Pulley BXR-LE](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxr-le), controller BEM-24ESN7-120N, web tool extract. *Type:* maker's specification. *Confidence:* medium.
- *Affects:* `topics/STOPBOARD.md`.

**15. Another maker uses the drop-out current as a wear test.**
- *Value:* open at 24 V, lower the voltage within 10 s until the brake is heard to close, note the current. Lenze prefers current to voltage, because a warm coil does not falsify it.
- *Limit:* these are permanent magnet brakes. Their 5 V limit does not apply to ours. The method does.
- *Source:* [Lenze 201304494](https://www.lenze.com/en-de/go/akb/201304494/1), web tool extract. *Type:* maker's instruction. *Confidence:* medium.
- *Affects:* card A. It could become a yearly test on the robot.

**16. Too much voltage is the opposite danger.**
- *Value:* mayr monitors for high brake voltage, because it lengthens the closing time. A sag shortens it: less current must decay.
- *So:* a sagging rail does not weaken the stop itself. It costs availability, wear and trust in the brake's state.
- *Source:* [ROBA-SBCplus leaflet](https://hvhindustrial.com/pdfs/Mayr-ROBA-SBCplus.pdf) p. 2, dealer copy. *Type:* maker's specification, our conclusion. *Confidence:* high.
- *Affects:* the 1.45 A rule stays.

**17. Published damage data for a dragging brake of this class: none found.**
- *Searched:* our three and the reviewer's seven web searches on low voltage, drop-out, dragging, overheating and lining wear, plus the manuals of mayr, Kendrion INTORQ and KEB in our folder. mayr names continuous grinding and overheating together (B.8981.EN p. 23). None gives a time to damage.
- *Type:* negative result. *Confidence:* medium: English only.

## After a drop-out

1. **Do not count on the brake to reopen by itself.** mayr does not allow opening with 8 V (finding 1). The program must record "closed" and switch the coil off.
2. **Never repeat the 24 V push while the joint moves or the cause is unknown.** Stop, let the drive hold the load, then ask a person.
3. **Test the brake's grip again** if it may have dragged for longer than 200 J.
4. **Joints drop one by one,** because every brake has its own drop-out current. On a walking robot one locked joint can cause a fall. Hence one common limit.

## What would change our mind

- A bench brake that lets go above 0.54 A, warm or cold: raise the holding voltage, or hold by current.
- A brake that lets go below 0.25 A in every state: the 0.4 A alarm is then early enough, and only the opening checks are needed.
- A worn, hot brake that opens within 100 ms: the 200 ms are then not needed.
- A value from mayr for the drop-out current or the lowest holding current. Nobody has asked him.

## Experiment cards

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A. At what current does it let go?** Sets the 0.54 A limit. Extends card B of [watching](../stopboards/watching.md) | Brake alone, no arm. Open at 24 V, hold, lower the current until it clicks, once slowly and once fast. Three brakes, at 20 and 100 °C, new and worn. Watch for a half-way plate | 0.25 to 0.54 A, with a snap | Above 0.54 A, or a slow closing | Hardware, 1 |
| **B. What does a weak or short push do?** Decides whether dragging is real | Same bench. From closed, apply 8, 12, 16, 20 V, then 24 V for 100, 140 and 200 ms, with the largest air gap and a hot coil. Turn the shaft slowly with a torque wrench | 8 V: 46 to 73 % left. 140 ms: too short for two of three τ | Fully open at 8 V, or open after 100 ms when worn and hot | Hardware, 1 |
| **C. Does the board notice a sag?** Never tried | Virtual joint: let the rail fall from 24 to 8 V in 0.1, 1 and 10 s. Brakes of 4 and 7 N·m, drop-out at 30, 50, 64 %. Compare today's rules, "share follows the rail" and "0.70 A" | Today's rules miss 50 and 64 % when cold. New ones close first | New limits stop healthy hot brakes | Heavy, 1 |
| **D. Same, on the break table** | Add "rail at 18 V" and "8 V only" to the break walk | Both unnoticed today | Another rule already finds them | Light, 1 |
| **E. What does mayr allow?** Decides on holding by current | A person asks: lowest holding current at 20 and 120 °C, and is a 200 ms push allowed? | 0.54 A, yes | A higher current, or no | None, 1 |
| **F. Does the current show the plate moving?** Proof of opening without a new part | Record the coil current at 10 kHz during A and B | A dip on opening. A Kawasaki patent names dips of 0.15 to 0.37 A for its own brakes | No dip above the 0.04 A pulse ripple | Hardware, 2 |
| **G. How fast does a dragging brake heat?** | Brake on a motor behind a shield, 60 W, temperature on the housing, stop at 100 °C | 60 K in about 4 min, slower with cooling | Under 1 min | Hardware, 3 |

## Contradictions with our pages

| Place | It says | Better |
|---|---|---|
| `topics/STOPBOARD.md`, "Each part, broken" | 24 V brake rail low: kept, at once | True for a dead rail. Not shown for a sagging one |
| `topics/STOPBOARD.md`, limits table | Only the high limit, 1.45 A | Add the low one: 0.4 A today, 0.54 A proposed once the pulses follow the rail |
| `topics/STOPBOARD.md`, start test | Rails "in range", 20 V in the code | 22.6 V during the opening push |
| `stopboard.c`, `.full` | 140 ms | 200 ms |
| `topics/VIRTUALJOINT.md` | A shut brake is found by motor current, "not tried" | Check the opening current first, then a small move up and down |

## Sources opened

All on 2026-12-23.

| Source | Opened as |
|---|---|
| mayr B.8981.EN, pp. 10 to 28 | Text |
| mayr B.0286002.EN, pp. 2 to 9, 14 | Text |
| mayr ROBA-SBCplus leaflet; ROBA-switch 24 V (holding 1/4 to 2/3 of the input, so a sag passes through) | Text, dealer copies |
| TI LM5013, TPS1H200A-Q1, TIDUE38 | Text, in part |
| Nidec Digitax SF p. 11; Panasonic A6 catalogue, brake table | Text |
| Kendrion INTORQ BFK458, KEB type 38 manuals | Searched for voltage terms |
| Baek and others 2026; Miki Pulley BXR-LE; Lenze 201304494 | Web tool extract |
| [mayr US 11,869,713](https://patents.google.com/patent/US11869713B2/en): a chosen voltage lets the plate move slowly, mainly in damped brakes | Web tool extract |
| [Kawasaki US 10,994,412](https://patents.google.com/patent/US10994412B2/en) | Web tool extract |
| [KEB note on brake voltages](https://www.kebamerica.com/blog/over-excitation-other-terms-voltage/): 50 % recommended for holding, no drop-out value | Web tool extract |
| [KONE US 11,975,944](https://patents.google.com/patent/US11975944B2/en): no drop-out current | Web tool extract |
| Schneider message 8974, "Brake voltage too low" | **Refused (403).** Not used |
| Our files named above, [brake report](../brakes/REPORT.md), [stop board findings 14, 15, 22](../stopboards/watching.md) | Text |

## Changed after review

| Point | Before | Now | Settled by |
|---|---|---|---|
| Holding | By current, 0.70 A | 8 V at the coil, pulse share follows the rail | mayr pp. 20, 21: 6.7 V in a cold coil is outside his ±10 % |
| Low current alarm | 0.60 A | 0.54 A, and no early warning of a dead rail | 8 V in a coil at 120 °C is itself 0.60 A |
| Highest drop-out guess | 0.59 A | 0.54 A | mayr pp. 19 to 21 |
| Opening push | 140 ms | 200 ms | mayr p. 18: twice 70 ms when worn, ±20 %, at most 210 ms |
| 22.6 V and 1.1 A | Read like proof of opening | Prove only that the push arrived | Sum 9 |
| Grip left with 8 V only | 27 to 82 % | 46 to 73 %, or zero if a new brake opens at 8 V | Sums 2 and 3; mayr p. 20 |
| Strongest brake | 4 N·m, 60 W | 7 N·m, 105 W | mayr p. 15, +75 % |
| Pushing down through a closed brake | "Nothing looks wrong" | Seen above about 2.7 N·m of drag, missed below | `joint/host.py`, `data.py` |
| First movement | One torque limit | Compare up with down | Sum 13 |
| Position alarm of the drive | Line 641, wrong setting | `fault_position_error`, line 574 | moteus source |
| Power good pin | Alarm | Alarm only. The 24 V input clears it | LM5013 p. 7 |

**Where we differ from the review**
- It puts the error of a 4 N·m brake at 43 mm, on the edge of our alarm. It left out that our robot computer adds the load torque in advance. With that, the error is 60 mm, and the blind zone lies at weaker drags.
- It doubts that the plate always snaps, because of a mayr patent on damped brakes. mayr's own manual calls size 80 "not noise-reduced", so we keep "snaps" and let card A check it.
- Its upper value for grip left (73 %) is adopted. Its lower value (27 %) belongs to the 70 % case, which it rules out itself.
- It had not opened the Panasonic catalogue. We opened it again: 1 V or more is confirmed.
