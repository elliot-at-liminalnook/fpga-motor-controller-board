# Boards for motor drives: rules learned from published failures (collector B)

Written 2026-12-23. Search area: open drive boards, their revision notes and their authors' accounts of what broke.

**Conclusion.** The published failures cluster in four places: resistance inside the current-measuring path, gates driven too hard, ceramic capacitors (they shrink, crack and ring), and energy arriving through the connector. Copper width and corner shape hardly appear in them. Rules 1 to 5 matter most.

How the sources were read. Application notes, datasheets and firmware were read directly. Blog and forum pages were read through a text-extraction tool, so reopen a page before quoting it. The moteus blog was read on the mirror address given in the links. Nothing here was measured by this project. Lines marked "by hand" are our arithmetic.

Words used often:
- **Shunt**: a very small resistor. The drive measures the voltage across it to learn the current.
- **Gate driver**: the chip that switches the power transistors (MOSFETs) on and off.
- **MLCC**: a multi-layer ceramic capacitor, the small tan block.
- **Bus**: the battery-side supply inside the drive.

| # | Rule | Strength |
|---|---|---|
| 1 | Sense at the shunt pads, with no vias or plane inside the tap points | strong |
| 2 | Start the gate slow: 100 to 300 ns edges, with a gate resistor pad fitted | strong |
| 3 | Count ceramic capacitance at bus voltage, then measure the ripple | strong |
| 4 | Never hot-plug a ceramic-only board; it can see over twice the supply | strong |
| 5 | Keep power MLCCs at least 5 mm, better 10 mm, from edges, screws and connectors | strong on placement |
| 6 | Tie the gate driver and the logic to the same quiet ground, joined on purpose | medium |
| 7 | Treat gate settings as part of the board; check them after every firmware change | medium |
| 8 | Prove each new chip footprint on one board before copying it to a second design | medium |
| 9 | Give braking energy somewhere to go before the first fast stop | medium |
| 10 | Treat a loose power or phase joint as something that kills drives | medium |

## 1. Sense at the shunt pads, with no vias or plane inside the tap points

**Number.** With a 0.5 mΩ shunt, keep stray copper between the taps under 5 µΩ for a 1% error (by hand: 500 µΩ x 0.01).

**Why it works.** The amplifier cannot tell shunt resistance from copper resistance. A separate pair of thin sense traces carries almost no current, so it adds almost no error. This is called a Kelvin connection.

**What failed.**
- ODrive v3.3 and earlier had 12 parallel vias between the sense taps of a 500 µΩ shunt. True current was about 74% of the reading: a 10 A command gave about 7.5 A. The fix in v3.4 was to tap at the resistor pads. [ODrive developer's post](https://discourse.odriverobotics.com/t/current-sense-scale-error/321). Evidence: measured by the maker.
- ODrive's firmware agrees. It uses 675 µΩ for v3.3 and earlier, and 500 µΩ after (`Firmware/Board/v3/Inc/board.h`, lines 25-28, vendor copy). By hand: 500 / 675 = 0.74. The post calls the extra "100-ish" µΩ, but both numbers imply about 175 µΩ. Evidence: code reading.
- A second, independent board had sense vias that joined the ground plane by accident. Logic supply current then ran through the sense traces. One phase showed spikes of about 15 A while the shunt itself was clean. The layout checker did not flag it. [Integrated motor controllers V2](https://build-its-inprogress.blogspot.com/2018/06/integrated-motor-controllers-v2.html). Evidence: measured by the author; the repaired board was not shown.
- TI's layout note asks for Kelvin connections, a differential pair and a "net tie", which is a drawn joint that keeps the sense trace a separate net. [SLVA959B](https://ti.com/lit/SLVA959), sections 7.6, 7.7 and 7.9.

**When it fails.** Kelvin taps do not remove the shunt's own tolerance, temperature drift or amplifier offset.

**Check in under an hour.** Pass a known DC current from a current-limited supply through one phase path and compare it with the reading. By hand, 10 A should give 5.0 mV across 500 µΩ; the ODrive fault would give 6.75 mV. On the drawing, trace each sense line and confirm it touches copper only at the shunt pad.

**Affects.** Revision E current sensing; torque accuracy of any drive we buy.

## 2. Start the gate slow: 100 to 300 ns edges, with a gate resistor pad fitted

**Number.** Gate current = Qgd / edge time. Qgd is the gate-to-drain charge from the MOSFET datasheet. TI's example: 17 nC over 100 ns gives 170 mA; over 300 ns it gives about 57 mA (TI prints 56). Round down.

**Why it works.** A fast edge makes stray inductance ring. The ringing can pass the gate driver's voltage limits. It can also turn on the opposite transistor and short the bus.

**What failed.**
- moteus r4.8 changed to the DRV8353 gate driver on a rushed schedule. Its firmware says the board can be damaged by higher gate drive, and clamps it to 50 mA on and 100 mA off for the high side. The next layout added a gate resistor and the clamp was removed (`fw/drv8323.cc`, `HandleConfigUpdate`, and the comment in `fw/drv8323.h`, vendor copy). Evidence: code reading of the maker's own comment.
- That later board ran cooler as well: 93% against 88% efficiency at 24 V and 40 kHz. [moteus r4.11](https://blog-575.pages.dev/2022/05/11/moteus-r4-11). Evidence: maker's measurement. The post does not say which change did it.
- TI gives the 100 to 300 ns starting range, and shows why a 0 Ω resistor pad is worth fitting: without one, slowing the gate below the chip's lowest setting means cutting traces. [SLVAF66](https://ti.com/lit/SLVAF66), section 3.1.3, page 10.

**When it fails.** Slow edges cost switching heat, which grows with voltage, current and PWM rate. Dead time must also cover the slower edge.

**Check in under an hour.** Calculate the current from Qgd and compare it with the register setting. On a finished board, scope the phase node with a very short ground spring, starting at low bus voltage. The DRV8353 allows its phase pin down to -10 V, and its low-side gate pin down to -5 V, for 200 ns only (datasheet SLVSDY6A, section 7.1, PDF page 10; read from the project copy, `docs/datasheets/drv8353.pdf`).

**Affects.** Revision E gate drive.

## 3. Count ceramic capacitance at bus voltage, then measure the ripple

**Number.** Assume a ceramic has half its printed value or less at its rated voltage. Pick a rating of 1.5 to 2 times the bus, then read the maker's curve.

**Why it works.** The usual high-value ceramic loses capacitance as DC voltage rises. The printed value is for almost no voltage.

**What failed.** An early moteus board used six 22 µF, 35 V MLCCs. At 12 V they kept only 20% of the printed value. The bus moved by 4.2 V at 30 A phase current, on a nominal 13 V supply, and overvoltage faults followed. Doubling the capacitors and switching at 80 kHz cut the ripple to 0.6 V. [MLCC derating post](https://blog-575.pages.dev/2019/02/01/mlcc-ceramic-capacitor-dc-bias-derating/). Evidence: measured by the maker.

**By hand.** Worst-case ripple for one half-bridge is about I / (4 x f x C).
- Printed value, 132 µF: 30 / (4 x 40,000 x 0.000132) = 1.4 V.
- Real value, 26.4 µF: 30 / (4 x 40,000 x 0.0000264) = 7.1 V.
- The measured 4.2 V is three times the first figure and below the second, which is an upper bound. So the printed value cannot explain it.

**Second source.** TI shows a 10 µF, 10 V part falling to 1 to 3 µF at 10 V, and suggests 100 V parts for a 48 V bus. [SLVAF66](https://ti.com/lit/SLVAF66), section 4.1.1, page 12. The moteus maker also says ripple sets each board's maximum power. [Power limits post](https://blog-575.pages.dev/2025/03/29/moaar-power).

**When it fails.** C0G ceramics, film and electrolytic capacitors do not lose capacitance this way. Electrolytics are limited by ripple current and heat instead.

**Check in under an hour.** Add up the capacitance from the maker's bias curve at 37.8 V, not from the parts list. Then use the formula above.

**Affects.** Revision E bus capacitors; bus model inputs that use printed capacitance; the PWM rate chosen for a bought drive.

## 4. Never hot-plug a ceramic-only board; it can see over twice the supply

**Number.** A 24 V step through 1 µH of lead into a 10 µF ceramic peaked at 57.2 V. Adding a 47 µF aluminum electrolytic beside a 22 µF ceramic cut its peak from 41 V to 25 V.

**Why it works.** Lead inductance and a low-loss capacitor ring like a bell. An electrolytic has enough internal resistance to damp the ring.

**What failed.** A lab supply was hot-plugged into a robot's junction board with too little input capacitance. Two 3.3 V regulators failed short from power to ground, on an 18 V system. [Junction board post](https://blog-575.pages.dev/2019/03/15/quadruped-junction-board). A later post says more capacitance at each converter almost made it worse, so the author built a pre-charge circuit. [Pre-charge post](https://blog-575.pages.dev/2019/05/10/pre-charge-circuit/). Evidence: maker's failure report.

**Other sources.** The voltages are from Linear Technology's application note 88, read in a [reprint](https://www.radiolocman.com/review/article.html?di=665593) because the maker's site did not answer. Evidence: measured. The moteus manual says never to hot-plug its XT30 connector, and warns that the resistor in an anti-spark plug can fail silently (`docs/guides/electrical-setup.md`, "Inrush current management").

**When it fails.** A supply that ramps up slowly avoids the ring. One pre-charge circuit at the battery does not protect a joint plugged in later on a live bus.

**Check in under an hour.** List every connector that could be mated live. For each, write what limits the current and the voltage rating of the weakest part behind it. By hand, doubling a 37.8 V pack gives 75.6 V, above the 54 V absolute maximum listed for the moteus x1 (`docs/reference/hardware.md`).

**Affects.** The supply-cutting stop board: closing its switch is a hot plug. `topics/ROBOTSTOP.md`.

## 5. Keep power MLCCs at least 5 mm, better 10 mm, from edges, screws and connectors

**Number.** Vishay reports that standards usually ask for 5 mm from the board edge. Murata gives 10 mm or more as an example for edges, screw holes and connectors. Lay the part parallel to the edge.

**Why it works.** Bending the board cracks the ceramic. A cracked bus capacitor can short the battery.

**What failed.** About 20% of the first 40 production moteus boards sparked and smoked near a bus capacitor, some at 24 V and more in a 38 V test. A microscope showed a cracked part. The author judged that separating the boards from their panel was the most likely cause. About 100 earlier boards had not done this. He replaced every edge capacitor with a soft-termination type, which has a flexible layer in its end caps, and planned to move them. [More MLCC learning](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/). Evidence: maker's failure count; the cause is a judgment, not a proof.

**Other sources.** [Vishay technical paper 49088](https://www.vishay.com/docs/49088/49088_technicalpaper.pdf), layout paragraph; [Murata on strain cracks](https://article.murata.com/article/strain-crack-mechanism-and-preventive-measures-for-mlcc).

**When it fails.** Small drives often have no room for 10 mm. Then use soft-termination or open-mode parts, routed slots, and no snapping by hand. Soft termination lowers the risk; it does not remove it.

**Check in under an hour.** Measure from every bus MLCC to the nearest edge, screw and connector in the layout. For finished boards, power up first on a current-limited supply, then test at full bus voltage before fitting to a robot. A cracked part can pass at first and fail later.

**Affects.** Revision E layout; both stop boards.

## 6. Tie the gate driver and the logic to the same quiet ground, joined on purpose

**Number.** Two ground pins on one ODrive board differed by spikes of about 1.2 V at only 10 A and a 12 V bus.

**Why it works.** Fast current through even a short piece of copper makes a voltage. If the gate driver's ground moves against the processor's ground, a steady signal looks like a switching command.

**What failed.**
- On ODrive v3.3 and earlier this caused false step pulses and random motor glitches. The repair cut the plane around one gate driver and wired its ground to the logic ground. The developer planned one joining point from v3.4 on. One tester still saw false steps after the repair. [Grounding thread](https://discourse.odriverobotics.com/t/grounding-issue-on-the-left-side-of-the-board/161). Evidence: measured by the maker, partly confirmed by users.
- The opposite mistake is in rule 1's second board: logic and power ground were split, and the joint was forgotten.

**When it fails.** This rule does not say "split the plane". A split adds a joint that can be forgotten and a gap that signals may cross. The cases support a shared reference, not one best plane shape.

**Check in under an hour.** On the layout, mark where the gate driver, amplifier and processor grounds meet, and confirm that no motor current crosses that path. For the DRV8353, the ground pins may differ by only 0.3 V (datasheet section 7.1).

**Affects.** Revision E grounding; the signal lead from a stop board to a drive. ODrive's manual also warns about ground loops between boards (`docs/ground-loops.rst`).

## 7. Treat gate settings as part of the board; check them after every firmware change

**Why it works.** The same milliamp request becomes a different register code in each gate driver chip. A wrong table changes the hardware's stress with no visible sign.

**What failed.** When the moteus c1 was added, firmware used the wrong chip's table for the moteus n1. The n1 was then driven harder than it had been qualified for. The maker reports more risk of gate driver damage above 36 V or with poor phase soldering, and offered refunds or replacements. The benefit had only been slightly less heat. [Gate drive fix](https://blog-575.pages.dev/2026/08/20/moteus-n1-gate-drive-strength-fix/); also `CHANGELOG.md` line 34, vendor copy. A user had found a related table error by reading the code. [Issue 114](https://github.com/mjbots/moteus/issues/114). Evidence: maker's report; no failure rate is given.

**When it fails.** Reading the setting back proves the setting, not the waveform.

**Check in under an hour.** Read the gate driver registers over the debug link and decode them with the chip's datasheet. Record them for each board, and compare after each update. In the vendor copy, the x1 defaults are 300 mA on and 200 mA off (high side), 850 mA and 1200 mA (low side), before rounding to a chip step (`fw/drv8323.h`, family 3).

**Affects.** Our own firmware on moteus drives: do not change these values. `RECOMMENDATION.md`.

## 8. Prove each new chip footprint on one board before copying it to a second design

**Why it works.** The electrical rule check compares the schematic with itself. It cannot know that the symbol came from another package.

**What failed.** The first moteus r4 used a downloaded footprint for one STM32G4 package that carried the pinout of a different package. Power pins were shorted to ground and the board could not be saved. [moteus r4.1](https://blog-575.pages.dev/2019/12/02/moteus-controller-r4-1/). Three designs already in manufacture were lost to the same family of pinout errors, and the next power board still needed many repair wires. [Power distribution board](https://blog-575.pages.dev/2020/02/03/new-quad-power-distribution-board/). Evidence: maker's failure report.

**When it fails.** It does not catch a wrong part value or a wrong use of a correct pin.

**Check in under an hour.** Compare every pin with the datasheet table for the exact order code. Print the footprint at full size and lay the part on it. On the bare board, measure resistance from each supply to ground before fitting parts.

**Affects.** The two stop boards, if they share a processor; the datasheet reference log.

## 9. Give braking energy somewhere to go before the first fast stop

**Number.** The moteus manual advises an overvoltage limit no less than 5 V above the highest expected supply, and at most 8 cells in series where no battery can absorb braking. By hand, raising 1000 µF from 37.8 V to 42.8 V absorbs only 0.5 x 0.001 x (42.8² - 37.8²) = 0.20 J.

**Why it works.** A braking motor is a generator. If the battery is full, disconnected or blocked by its protection circuit, only the capacitors are left.

**What failed.** The manual says a mild rise kills the CAN transceiver, the communication chip, on every device on the bus. A severe rise can explode the transistors (`docs/guides/electrical-setup.md`, "Regenerative braking safety"). Later boards raised that chip's fault rating from ±12 V to ±58 V. [Power board r4.5b](https://blog-575.pages.dev/2023/04/25/power_dist-r4-5b/), [moteus r5](https://blog-575.pages.dev/2026/11/09/moteus-r5/). Evidence: maker's experience, no counts. The makers do not say the rating was raised for this reason.

**When it fails.** Burning the energy in the motor windings needs a working drive and a cool motor. It does nothing after the drive is reset.

**Check in under an hour.** Calculate ½ x J x speed² for the joint plus the energy of the falling load. Compare it with the capacitor figure above, assuming the battery is disconnected.

**Affects.** The supply-cutting stop board. Cutting the supply also removes the battery as a place for this energy. `topics/ROBOTSTOP.md`.

## 10. Treat a loose power or phase joint as something that kills drives

**Number.** Above 3 drives on one supply chain, the moteus manual advises T-splices in place of daisy-chained connectors.

**Why it works.** A joint that opens for a moment while carrying current makes an inductive voltage spike.

**What failed.** The moteus fault guide says most gate driver faults other than low voltage mean the drive is already damaged. It names poor wire joints, missing inrush control and poor strain relief as the usual reasons (`docs/troubleshooting/gate-driver-faults.md`; `docs/guides/electrical-setup.md`, "Long daisy chains"). Rule 7's report also ties damage to poor phase soldering. Evidence: one maker's support experience, no counts.

**When it fails.** A good joint does not protect against overvoltage from braking or hot-plugging.

**Check in under an hour.** With power off, tug each joint and measure its resistance with a four-wire meter while flexing the cable. A reading that jumps is a reject.

**Affects.** Joint wiring; the 24-joint supply layout.

## Rules rejected, and why

| Common advice | Why it is not in the list |
|---|---|
| "A current-limited supply makes first power-up safe" | It helps, but it is not enough. A student board lost all six gate drivers with the supply current limited. The team suspected the motor had pushed the bus above 12 V. [Project report](https://ece4760.github.io/Projects/Fall2025/ej289_mt687/testing_and_results.html). The cause was not proved. Use the limit, and also start with no motor and watch the bus voltage. |
| "Use 2 µF of bus capacitance per watt" | TI quotes it, then says real results vary greatly and calls its own advice nebulous (SLVAF66, section 4.1). Rule 3 replaces it with a sum and a measurement. |
| "Never use 90-degree trace corners" | TI repeats it (SLVA959B, section 4). No drive failure we found was traced to a corner. |
| "Make gate traces 20 mil wide" | A reasonable starting width from TI (SLVA959B, section 4). We found no published failure that tests the number. |
| "Always split power and logic ground" | One board was repaired by separating them; another failed because the split was never joined. See rule 6. |
| "Drive gates harder to run cooler" | The moteus n1 gained only a little heat margin and lost robustness. See rule 7. |
| "Just raise the PWM rate to cut ripple" | True for ripple, but it costs heat. moteus r4.8 fell from 94% at 15 kHz to 84% at 50 kHz, at 24 V (r4.11 post). |
| "Blame the gate driver batch" | Users of one low-cost VESC-type board suspected a bad DRV8301 lot. Others reported that resoldering fixed theirs. We saw this only in search extracts and found no confirmed cause. |

## What we could not find

- No open drive project that we found publishes a failure rate by cause. The 20% capacitor case is the only count.
- Texas Instruments' support forum refused automated reading. It holds several DRV8353 damage threads, so rule 2 may have more evidence there.
- No written account of a full first power-up sequence turned up in two searches of open drive projects. That belongs to a chip maker's guide or to collector A.
- ODrive says its board files after v3.5 are closed, so its later layout fixes cannot be inspected (seen in a search extract only).
- Rules 2, 3, 4, 5, 7, 8, 9 and 10 all use one maker, moteus, as a failure case. Rules 1 to 5 have independent support. Rules 7 to 10 rest mostly on that maker.
