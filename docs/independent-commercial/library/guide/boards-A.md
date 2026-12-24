# Boards for motor drives: ten strong rules (collector A)

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

Written 2026-12-23 from chip makers' notes, one university paper and one drive maker's manual. No board of ours was built or measured. Arithmetic marked "ours" is a hand estimate.

**Take away:** most dead motor boards die from voltage, not current. Rules 1 to 4 deal with the four usual sources of extra voltage. For our plan of bought drives plus small stop boards, rules 1, 2, 5, 8 and 9 matter most. Rules 3, 4 and 6 matter mainly for a custom drive.

**What the project already has:** the stop board pre-charges its branch, and the regeneration page already sizes a clamp. Rules 1 and 2 confirm those choices. They are not new gaps.

Words used below:
- **Bus:** the main battery supply wires and copper on the board.
- **Half-bridge:** two transistors in series across the bus. Their midpoint drives one motor wire.
- **Shunt:** a very small resistor used to measure current by its voltage drop.
- **Ceramic / electrolytic:** two capacitor types. Ceramics are fast and small. Electrolytics hold more and have more internal resistance.

| # | Rule | Strength |
|---|---|---|
| 1 | Give braking energy a place to go. Never assume the supply takes it | strong |
| 2 | Never plug a live battery into bare ceramic capacitors: 24 V became 57 V | strong |
| 3 | Put ceramic, both transistors and shunt in one tight loop, with its return on the next layer | strong |
| 4 | Start with 100 to 300 ns switching edges, then speed up only by measurement | strong direction, medium number |
| 5 | Take shunt sense wires from inside its own pads: bad wiring cost 18 to 23% | strong |
| 6 | Choose bus capacitors by ripple current: about 0.7 times the motor's rms phase current | strong |
| 7 | Use one unbroken ground plane and separate the circuits by position | medium |
| 8 | Allow 15 cm² of board per watt for a 40 °C rise in still air | medium |
| 9 | Do not use a connector's headline current: multiply by about 0.7 until you have its table | medium |
| 10 | First power: no motor, low voltage, current limit, short probe ground | medium |

## 1. Give braking energy a place to go

**Rule.** Before a motor may brake, name the part that absorbs the energy. Check that it still works with the battery full or disconnected.

- **Why it works.** A braking motor is a generator. If the supply refuses the current, only the capacitors are left, and they fill quickly.
- **Evidence, measured.** TI dropped the duty on a 5 A brushed drive from 99% to 70%. The 24 V supply rose to 32 V. A 27 V clamp diode held it to 29.6 V. [TI SSZTCH8](https://www.ti.com/document-viewer/lit/html/SSZTCH8/GUID-DE5BCF99-20E7-4AEE-9B5E-6868089AF0F8), figure 1 and clamp test. The capacitor value is not given.
- **Evidence, maker's manual.** mjbots calls an inexpensive lab supply the most dangerous choice, because it typically cannot take current back. It counts a battery as help only below about 75 to 80% charge. [moteus electrical setup](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Hardware design considerations", read in our vendor copy.
- **Size of the problem (ours).** Raising 1000 µF from 37.8 V to 45 V stores ½ × 0.001 F × (45² − 37.8²) V² = 0.30 J. Lowering a 17.3 N.m load by one radian releases 17.3 J. The capacitor can take under 2% of that; losses and a clamp must take the rest.
- **When it fails.** A slow, high-friction joint may burn all its braking energy in the motor and gears. Clamp diodes only suit short bursts, because they turn the energy into heat.
- **Strength:** strong. One measurement, one independent drive maker, and simple energy arithmetic agree.
- **Check in an hour:** on paper, compare ½CV² with the load's falling energy for each supply state: healthy, full, disconnected.
- **Affects:** `topics/REGEN.md`, `topics/STOPBOARD.md`, `topics/ROBOTSTOP.md`.

## 2. Never plug a live battery into bare ceramic capacitors

**Rule.** Charge the bus through a resistor or a slow switch. If live plugging is possible, also add a damping capacitor with roughly 0.5 Ω of internal or series resistance.

- **Why it works.** The cable's inductance and the capacitor form a spring. A ceramic has almost no resistance, so the voltage overshoots. Resistance absorbs the bounce.
- **Evidence, measured, 24 V input.** Linear Technology AN88, read in a [reprint](https://www.radiolocman.com/review/article.html?di=665593), tables 1 to 3. The maker's own PDF did not load.

| Input parts | Peak |
|---|---|
| 10 µF ceramic, 1 µH of cable | 57.2 V |
| 22 µF ceramic, 1 µH | about 41 V |
| 22 µF ceramic plus 30 V clamp diode | 32 V |
| 22 µF ceramic plus second 22 µF with 0.5 Ω | 30 V |
| 22 µF ceramic plus 47 µF electrolytic (0.44 Ω) | 25 V |

- **Second source.** mjbots says never to hot-plug an XT30, and warns that the current surge can damage a drive. It adds that anti-spark plugs work only if connected last. Same manual, "Inrush current management".
- **For our bus (ours).** 57.2 / 24 = 2.4 times. The same ratio at 37.8 V would be 90 V. This is a warning, not a prediction: cable and capacitors differ.
- **When it fails.** The 0.5 Ω value fits microhenries and tens of microfarads. A drive with hundreds of microfarads has less overshoot but a much larger current surge, so it needs pre-charge. Loose plugs repeat the event while running.
- **Strength:** strong.
- **Check in an hour:** connect a low-voltage, current-limited source to the board through its real cable, with no motor. Record the peak. Do not test first at full voltage.
- **Affects:** `topics/STOPBOARD.md` (its 15 Ω, 110 ms pre-charge fits this rule), `topics/SUPPLY.md`.

## 3. Keep the switching loop tight, with its return on the next layer

**Rule.** For each half-bridge, place a 2.2 to 4.7 µF ceramic, both transistors and the shunt as one tight ring. Run the return current directly underneath, on the first inner layer. Do this before routing anything else.

- **Why it works.** Every switching edge moves current in this ring. Its inductance turns fast current change into a voltage spike. A return directly below cancels much of the magnetic field.
- **Evidence, measured.** On a 12 V, 1 MHz test converter, cutting loop inductance from about 1.6 nH to 0.4 nH cut overshoot from 100% of the supply to 30%. [EPC WP010](https://epc-co.com/epc/documents/papers/Optimizing%20PCB%20Layout%20with%20eGaN%20FETs.pdf), figure 3.
- **Evidence, simulated by EPC.** Returning on the first inner layer cut inductance by about 65% against the best ordinary layout. Same paper, figure 7.
- **Second source, motor drives.** Allegro asks for the same ring and gives the 2.2 to 4.7 µF range. It says the large electrolytic is too slow for this job. [Allegro AN296215](https://www.allegromicro.com/-/media/files/application-notes/an296215-motor-drive-discrete-mosfet-bridge-design.pdf?sc_lang=en), pages 1 and 2.
- **When it fails.** EPC used very fast gallium nitride transistors. A 100 ns silicon edge gains much less, and the package's own inductance may dominate. Layout alone does not fix an edge that is too fast (rule 4).
- **Ceramic trap.** TI shows a 10 µF, 10 V ceramic keeping only 1 to 3 µF at 10 V. It suggests ceramics rated 1.5 to 2 times the bus. [TI SLVAF66](https://www.ti.com/lit/pdf/slvaf66), section 4.1.1. Read the part's own curve.
- **Strength:** strong.
- **Check in an hour:** highlight the ring in the layout tool. No other part should sit inside it, and the plane below should have no slot.
- **Affects:** Revision E pages in `docs/rev-e/`. The branch switch on the stop board has a similar loop, but switches rarely.

## 4. Start with slow edges, then speed up by measurement

**Rule.** Pick gate current = Qgd / edge time, with 100 to 300 ns to start. Qgd is the gate charge needed while the transistor's voltage swings. Leave a resistor position in every gate line.

- **Why it works.** A fast edge yanks the opposite transistor's internal diode out of conduction. That current spike charges the stray inductance and rings. A fast edge can also push the opposite gate on by itself.
- **Evidence, measured.** Allegro shows a 25 V supply producing nearly 70 V at the output with an over-strong driver. Adding 22 Ω gate resistors slowed turn-on from 10 to 30 ns and controlled the overshoot. [AN296215](https://www.allegromicro.com/-/media/files/application-notes/an296215-motor-drive-discrete-mosfet-bridge-design.pdf?sc_lang=en), figures 4 and 7.
- **Evidence, maker's guidance.** TI gives the 100 to 300 ns starting range. Its example: 17 nC / 100 ns = 170 mA. [SLVAF66](https://www.ti.com/lit/pdf/slvaf66), section 3.1.3.
- **When it fails.** Slow edges cost heat at every switch. Rough loss per edge (ours) is ½ × 37.8 V × 20 A × 100 ns = 38 µJ. Two edges at 30 kHz give 2.3 W in one half-bridge. Very slow edges also need longer dead time, the pause that keeps both transistors from conducting together.
- **Conflict to note.** Allegro's good result was 30 ns, faster than TI's starting range. So 100 ns is a safe start, not a target.
- **Strength:** strong that slower edges reduce spikes. Medium for the exact range.
- **Check in an hour:** calculate gate current from the transistor's datasheet. Compare it with the driver's setting. A result several times higher is a warning.
- **Affects:** `docs/rev-e/`. On bought drives, leave the maker's gate settings alone.

## 5. Take shunt sense wires from inside its own pads

**Rule.** Run two dedicated sense traces, side by side, from the inner edges of the shunt's own pads to the amplifier. Carry no other current in them. Never join them to the pads of an unfitted spare shunt.

- **Why it works.** At 0.5 to 2 mΩ, solder and copper have a resistance similar to the shunt's. Separate sense wires leave them out.
- **Evidence, measured by two makers.**

| Test | Poor connection | Good connection |
|---|---|---|
| ROHM, 2 mΩ, 5 to 20 A | 18% high | 2% high |
| Analog Devices, 0.5 mΩ, 20 A | 22.8% high | 1 to 2% low, best practical pad |

- **Sources.** [ROHM 68AN100E](https://fscdn.rohm.com/en/products/databook/applinote/common/pcb_layout_guide_for_sensing_circuits_using_shunt_resistors_an-e.pdf), pages 3 and 4. Analog Dialogue 46-2, read in a [reprint](https://www.radiolocman.com/review/article.html?di=655891), because the maker's page did not load.
- **When it fails.** Even special sense pads differed: Analog Devices saw 0.6 to 5% depending on shape. Its best practical pad sensed at the outer edge, while ROHM says inside the pads. So follow the shunt maker's drawing, then calibrate.
- **Why it matters to torque.** The same percentage error appears directly in torque estimated from current.
- **Strength:** strong.
- **Check in an hour:** pass a known 5 A from a bench supply through the shunt, with no motor. Compare the reported current with a trusted meter.
- **Affects:** `topics/STOPBOARD.md` (branch current trip), `topics/CURRENTCHECK.md`, `docs/rev-e/`.

## 6. Choose bus capacitors by ripple current, not microfarads

**Rule.** The capacitor bank must carry about 0.7 times the motor's rms phase current, continuously, at its real temperature. Check microfarads second.

- **Why it works.** The transistors chop the bus current. The battery cable is too slow to follow, so the capacitors supply the pulses. That current heats them.
- **Evidence, measured.** A 5 kVA inverter peaked at about 0.48 times the *peak* phase current with ordinary modulation, near 0.8 modulation. We read this from a graph. [Aalborg University paper](https://vbn.aau.dk/ws/files/213686483/Analytical_Method_to_Calculate_the_DC_Link_Current_Stress_in_Voltage_Source_Converters.pdf), figure 10.
- **Conversion (ours).** Peak = 1.414 × rms, so 0.48 × 1.414 = 0.68 times rms. A 20 A rms motor current needs about 14 A of capacitor ripple rating.
- **Discontinuous modulation is worse.** It leaves one phase unswitched at a time. The same graph shows about 0.54 of peak, or 0.76 of rms.
- **When it fails.** At standstill or very low speed the modulation is low and so is the ripple. A robot joint that mostly holds still may never reach 0.7. The test used 600 V and 2.55 kHz, so its motor-current ripple differs from ours.
- **Strength:** strong. The measurement matched the paper's calculation.
- **Check in an hour:** add up the ripple ratings on the capacitor datasheets at your frequency and temperature. Compare with 0.7 × rms phase current. Capacitors of different types do not share equally.
- **Affects:** `docs/rev-e/`. For bought drives it is a question for the maker, not a design task.

## 7. One unbroken ground plane; separate circuits by position

**Rule.** Keep one full ground layer. Put power, analogue and logic in separate areas so that motor current never flows under the sensitive parts. Let no signal cross a gap in the plane.

- **Why it works.** Fast return current flows directly below its trace. A gap forces it into a wide loop, which radiates and picks up noise.
- **Evidence, maker's guidance.** TI prefers one partitioned plane over a split one. [TI SLYT512](https://ti.com/lit/pdf/SLYT512), pages 5 and 6. Its motor-layout guide also recommends a continuous plane on four-layer boards. [TI SLVA959B](https://www.ti.com/lit/pdf/slva959), section 1.2.
- **When it fails.** Slow, heavy motor current spreads through the whole plane instead of following a trace. Place the battery connector and power stage together at one side, so that current has no reason to cross the logic.
- **Real disagreement.** TI's motor-drive note [SBOA536](https://ti.com/document-viewer/lit/html/SBOA536/GUID-850E8622-ECBA-4DC9-9840-316996DA61E2) recommends divided planes and a small ground island for each phase. SLVA959B draws both forms. We found no side-by-side measurement on a motor board.
- **Strength:** medium. Good physics and wide agreement for signals, but makers differ for the power stage.
- **Check in an hour:** view the ground layer alone. Trace battery-to-transistor current with a finger, then each sensor line. The paths should not overlap or cross a slot.
- **Affects:** `topics/STOPBOARD.md`, `docs/rev-e/`.

## 8. Allow 15 cm² of board per watt

**Rule.** In still air, with no heat sink and solid copper on both sides, one watt needs at least 15.3 cm² of board for a 40 °C rise. Do this sum before choosing the board's size.

- **Why it works.** Copper spreads heat, but only surface area gives it to the air. More copper cannot replace missing area.
- **Evidence, maker's estimate.** [TI AN-2020, SNVA419C](https://ti.com/lit/snva419), rule 1, page 5. Airflow can reduce the area by up to half.
- **Holes that carry heat.** One 12 mil (0.3 mm) plated hole is about 261 °C/W. Sixteen under a chip give 261 / 16 = 16 °C/W. Same note, rule 2. ROHM simulated 35% higher thermal resistance with none. [ROHM 65AN044E](https://fscdn.rohm.com/en/products/databook/applinote/ic/common/heat_dissipation_effect_of_thermal_via_in_exposed_pad_type_package_an-e.pdf), page 2.
- **Example (ours).** A 1 mΩ shunt and a 2 mΩ transistor at 20 A lose 400 × 0.003 = 1.2 W. That needs about 18 cm², or roughly 4 × 4.5 cm with nothing else warm on it.
- **When it fails.** It assumes free air on both sides. Inside a closed robot joint it is far too hopeful. Bolted to a metal frame, it is too cautious. It also ignores short bursts.
- **Strength:** medium. It is a first-order calculation, from one maker, with stated assumptions.
- **Check in an hour:** list each part's watts at holding current, add them, multiply by 15 cm². Compare with the outline.
- **Affects:** `topics/STOPBOARD.md`, `topics/THERMAL.md`, `docs/rev-e/`.

## 9. Do not use a connector's headline current

**Rule.** Until you have the maker's table for your wire and number of loaded pins, plan on 0.7 times the single-contact rating. Then subtract for a hot enclosure.

- **Why it works.** Ratings often come from one contact in open air, at a 30 °C rise. Neighbouring pins heat each other. Thin wire removes less heat. Contacts also gain resistance with age.
- **Evidence, maker's example.** Tyco derates a 14 A contact to 9.5 A with half the pins loaded and 20 AWG wire, a factor of 0.68. At 80 °C ambient it falls to 8.7 A. [Tyco, Specifying Current for the Real World](https://smtnet.com/library/files/upload/Specifying-Current-for-The-Real-World.pdf), page 3.
- **Current through plated holes.** TI's table gives only 0.81 A for a 10 mil hole at a 10 °C rise on a 1 oz board. [SLVA959B](https://www.ti.com/lit/pdf/slva959), table 3-1. So 20 A would need 20 / 0.81 = 25 holes. That is cautious where wide copper cools the holes.
- **When it fails.** The 0.68 belongs to one connector family. A two-pin power plug on heavy wire may do better; a full small-pitch header may do worse.
- **Mechanical limit.** mjbots says an XT30 is not rated for significant force. Support the cable so the plug carries none. Same manual as rule 1.
- **Strength:** medium. The effect is well established; the single number is not universal.
- **Check in an hour:** find the test condition beside the current rating. If it says one contact, or says nothing, apply the factor.
- **Affects:** `topics/STOPBOARD.md`, `topics/SUPPLY.md`.

## 10. First power: no motor, low voltage, current limit, short probe ground

**Rule.** Change one thing at a time: unpowered resistance check, logic supply only, gate signals, lowest working voltage with no motor, then a small free motor. Raise voltage last.

- **Why it works.** A current limit reduces the energy a fault can release. Small steps show which change caused it. The limit does not stop energy already in the board's capacitors.
- **Evidence, maker's procedures.** TI's procedure removes the motor and checks the 3.3 V supply from at least 6 V. It then starts the motor at 8 V from a current-limited supply. [TIDUCL0](https://ti.com/document-viewer/lit/html/TIDUCL0/procedure-for-board-bring-up-and-testing-t4673238-86). Another TI design says to begin with a lower current limit. [TIDUF60](https://www.ti.com/document-viewer/lit/html/TIDUF60/GUID-6E4F69FD-8D24-44F6-945B-926BB65AF4B7), test conditions. The gate-signal step is our addition.
- **Unpowered check.** TI suggests measuring resistance across each transistor and from each gate to its supplies. A few ohms means damage. [SLVAF66](https://www.ti.com/lit/pdf/slvaf66), section 2.2.
- **Probe trap.** A 160 mm probe ground lead adds about 160 nH and rings near 200 MHz by itself. A ground contact a few millimetres long almost removes it. [ROHM 62AN152E](https://fscdn.rohm.com/en/products/databook/applinote/common/method_for_monitoring_switching_waveform_an-e.pdf), pages 1 to 3. Fix the probe before "fixing" the board.
- **When it fails.** The current-limited lab supply is right for the no-motor steps. It becomes the wrong supply once a motor can brake, because it cannot take energy back (rule 1).
- **Strength:** medium. It is common maker practice, but we found no failure-rate data behind it.
- **Check in an hour:** write the steps, the limit and the expected current for each step before switching on.
- **Affects:** `topics/BENCHDAY.md`, `topics/STOPBOARD.md`. This is a board-only sequence. It is not permission to run a loaded joint.

## Rules rejected, and why

| Popular rule | Why it is not in the list |
|---|---|
| "Use 2 µF per watt of motor power" | TI prints it and then says real results vary significantly. It calls its own advice nebulous ([SLVAF66](https://www.ti.com/lit/pdf/slvaf66), 4.1). Rule 6 uses a measured cause |
| "Never use 90° trace corners" | SLVA959B, section 4 says so, but gives no measurement. We found none showing harm at motor-drive speeds. Harmless to follow, not worth review time |
| "Always split power and logic ground" | Makers disagree (rule 7). A split crossed by one signal can be worse than none |
| "Inner traces carry half the current of outer ones" | It comes from the older IPC-2221 chart. An [interview with an IPC-2152 contributor](https://resources.altium.com/p/ipc-2221-vs-2152-truth-about-pcb-trace-current-ratings) says no inner traces were tested in a board before IPC-2152. We could not open the paid standards |
| "Use transistors rated twice the bus" | Useful habit, but peak voltage is what matters. Allegro reached 2.8 times on a bad edge, so doubling would not have saved it. Measure the peak, then choose margin |
| "A clamp diode will protect it" | TI says not to rely on diodes alone ([SLVAF66](https://www.ti.com/lit/pdf/slvaf66), section 4.4). In rule 2's test, a 30 V diode still let 32 V through |
| "More heat holes are always better" | Gains shrink with each hole, and board area soon becomes the limit (rule 8). TI simulated under 10% change from hole size on large pads ([SNVA183B](https://edgeworker.ti.com/lit/pdf/snva183), figure 12) |
| "Add a snubber to every half-bridge" | A snubber is a resistor and capacitor that damp ringing. Its values depend on the finished board. Leave empty positions beside the transistors and fit them after measuring |
| "Place the bulk capacitor at the power entry" | Sources differ. SLVA959B 5.1 says power entry; the DRV8353 datasheet, 11.1 says to shorten the transistors' high-current path. On a small board, do both by putting the entry beside the power stage |

## What we could not establish

- **No measured comparison of split and solid ground on a motor drive.** One web search and the makers' notes above gave advice only.
- **No measured overshoot against capacitor distance for a 48 V class silicon motor drive.** One web search found none. Rule 3 rests on a faster 12 V converter.
- **Two original documents did not load:** Linear Technology AN88 and the Analog Devices shunt article. We read reprints, so check the originals before quoting a table.
- **IPC standards are paid documents.** Nothing here is quoted from them directly.

## Experiment card: does our shunt wiring read true?

- **Question:** how far is a stop board's reported branch current from the real current?
- **Why it matters:** an 18% error moves the trip point by 18%.
- **Method:** no motor. Pass 1, 2, 5 and 10 A from a limited supply through the board, with a trusted meter in series. Repeat warm.
- **Expected by hand:** 10 A in 1 mΩ gives 10 mV. An amplifier offset of 0.1 mV would give a 1% error there and 10% at 1 A.
- **Would change our minds:** more than 3% error at 10 A after subtracting the zero reading. Then look at the pads before the software.
- **Load:** hardware. **Priority:** high once a stop board exists.
