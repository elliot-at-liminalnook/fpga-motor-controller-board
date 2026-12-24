# Guess register: supply, battery, leads, clamp, neighbours, drive settings, dead time, current sensing, temperatures

**The weakest electrical guess is the battery: 20 mΩ behind the branch is a big pack, and the one legged robot we found with published sag points to about 90 to 110 mΩ at nine cells.** The second gap is not a wrong number but a missing one: the virtual joint's current sensors are perfect. They have no noise, no zero drift and no gain error, and the three pages about the joint do not say so. Third, the x1's dead time of 875 ns comes from a loss figure its maker raised on purpose.

Written 2026-12-23. Reading and hand sums only: no code was run and nothing was measured by us. Project numbers are simulation or estimates.

## Words

- **Internal resistance:** the part of the battery that lowers its voltage under load, and raises it while charging.
- **Sag:** that drop under load.
- **Regeneration:** a braking motor sending energy back to the supply.
- **Clamp:** a resistor switched across the supply to burn that energy.
- **Battery management system (BMS):** the board in a pack that disconnects it when a cell is too full, too empty or overloaded.
- **Dead time:** the short pause when both switches of a motor lead are off.
- **Shunt:** the small resistor whose voltage tells the drive the current.
- **Zero drift:** the reading at zero current moving as the board warms.

## The register

"Grade" says how well the number is supported today: **A** maker's data for this part, **B** sourced but indirect, **C** a guess.

| Input | In the virtual joint | Where | What a source says | Range to use | Grade |
|---|---|---|---|---|---|
| Battery resistance | 20 mΩ, same for every machine | `supply.py` Branch, `data.py` SRC battery | Findings 1, 2 | 20 to 120 mΩ | C |
| Battery takes charge | Always, except in planted faults | `supply.py` | Findings 3, 4 | Must depend on charge, cold and BMS | C |
| Cell voltage | 3.5 to 4.2 V, "low" state 3.2 V | `data.py`, `work.py` LOW | P45B: 4.2 V full, 2.5 V end | Add 3.0 V for a sagging pack | B |
| Lead to each drive | 10 mΩ, fixed | `drives.py` lead_ohm | Hand sum, finding 9 | 5 to 25 mΩ | C |
| Cable inductance | 2 µH | `supply.py` cable_h | Hand sum, finding 9 | 1 to 5 µH | C |
| Added capacitor | 1.2 mF at each heavy drive | `data.py` c_f | The x1 itself has 36 x 4.7 µF ceramic | Only true if we fit it: finding 5 | C |
| Clamp threshold | 40.4 to 41.2 V, 1.0 Ω exactly | `data.py` clamp | Our design. No resistor tolerance or heating | Add ± 5 % (our choice) | C |
| Backup diodes | Start at 44.4 to 49.1 V | `data.py` diode_v | Vishay: that range is at 25 °C, +0.101 %/°C | Up to 52.1 V at 85 °C | A, but cold only |
| Open branch switch conducts backwards | 0.8 V, marked estimate | `supply.py` DIODE_V | CSD19532Q5B: 0.8 V typical, 1.0 V most, at 17 A | Keep | **A now** |
| Neighbour at rest | 12 W | `supply.py` neighbour | Finding 8 | 2 to 12 W | B |
| Neighbour at work | up to 300 W out, 200 W back | same | No source | Unknown | C |
| Neighbour braking | 650 W (bound) | same | Hand sum from motor data | Keep as a bound | B |
| Neighbour's current at the board | Exact, at once | `boards.py` | Already admitted in SPEC | Needs error and delay | C |
| Dead time, x1 | 875 ns, fixed | `twin/__init__.py` BOARDS | Finding 6 | 200 to 450 ns, 875 as a stress case | C |
| Switch and path resistance | 3.1 mΩ | `data.py` PATH | Maker's fit: 1.06 + 0.605 = 1.7 mΩ a switch, cold. About 2.2 mΩ if the shunt is not already inside that | Keep | B |
| Current noise | **0** | `data.py` sense={} | Finding 7 | 0.36 A RMS a phase | missing |
| Current zero drift | **0** | same | Finding 7 | 20 mA per °C typical | missing |
| Current gain error | 0.6 % spread, all phases alike | `data.py` kt_cal | Finding 7 | ± 3 % from the amplifier alone | missing |
| Permission time | 20 ms | `image/settings.py` PERMIT_MS | Contradicts our own PACKAGE, below | Decide | choice |
| Air temperature | 25 °C, fixed | `data.py` ambient_c | THERMAL uses 40 °C | 0 to 40 °C | C |
| Winding temperature | Drawn 20 to 110 °C, then constant | `data.py` hot() | No limit on ODrive's page. A Go2 stops at about 86 °C | Keep, name the limit a choice | C |
| Copper coefficient | 0.393 % per °C | `data.py` hot() | Fitted on a real Go2: 0.35 ± 0.11 | Keep | A |
| Cable coupling | 20 to 150 pF/m, middle 50 | `data.py` | Finding 10 | 50 to 150 pF/m | B |

## What it would change in our design

1. **Give the battery a resistance range before choosing nine cells.** At about 95 mΩ the clamp starts to work in ordinary hard braking with a healthy battery, not only after a fault.
2. **Write the BMS into the stop plan.** A BMS that opens while a leg brakes is the "battery lost" fault. It would then be normal behaviour of a full pack, not a rare fault.
3. **Put real current sensors into the virtual joint** before quoting a false-stop rate again. GUARDPACK already has the code for it.
4. **Measure dead time on the first x1.** The answer decides how tight the winding check can be.
5. **List the capacitor, clamp and backup diodes as parts to buy** for the first joint. The locked voltage prediction needs them.
6. **Not affected:** the first bench joint runs from a current-limited bench supply (RECOMMENDATION, step list), so findings 1 to 4 matter for the robot, not for that bench.

## Findings

**1. Twenty milliohms means a large pack.**
- Value: one Molicel P45B cell is 7 mΩ typical for alternating current at 30 % charge. Nine in series: 63 mΩ. To reach 20 mΩ takes 63 / 20 = 3.15, so at least 4 in parallel.
- That is the kind figure. Resistance under steady load is higher. The maker gives 15 mΩ typical at 50 % charge. Then 135 / 20 = 6.8, so 7 in parallel: 63 cells at up to 70 g, about 4.4 kg.
- Source: [Molicel P45B public product sheet 1.2](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.2_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf), p. 1.
- Type: maker's specification, plus hand sum. Confidence: high for the cell, low for the pack, because no pack is chosen.
- Affects: `joint/outside/supply.py`, `data.py`, topics/PACKAGE.md.

**2. A real jumping robot sags far more than our model.**
- Value: up to 20 V of sag at about 4.5 kW, from a pack of 58.8 V at most.
- Hand sum if the pack was full: 58.8 − 20 = 38.8 V, 4500 / 38.8 = 116 A, 20 / 116 = 0.17 Ω. If it started at 52 V: 0.14 Ω. 58.8 V suggests 14 cells in series (our inference). Scaled to nine: 0.09 to 0.11 Ω.
- Source: [Ultra Mobility Vehicle paper](https://arxiv.org/html/2602.22118), Electronics and Table Jumps sections, figure 4.
- Type: measured by its authors, resistance is our estimate. Confidence: medium. The charge state is not given, the sag may include cables and the BMS, and the pack's size is not stated.
- Effect by hand, two joints returning 647 W each into a full 37.8 V pack: at 20 mΩ the branch reaches 38.5 V. At 120 mΩ it wants 41.5 V, above the clamp's 40.8 V. The crossing is at 3.0 V / 31.7 A = 95 mΩ.
- Effect at 28.8 V with 1,200 W drawn: 27.9 V at 20 mΩ, 22.4 V at 120 mΩ. That is below the 24.8 V that `studies/package/spec.py` calls empty.
- Affects: `supply.py`, topics/PACKAGE.md, topics/ROBOTPACK.md.

**3. The clamp does not protect a full battery.**
- Value: the clamp starts at 40.8 V, or 40.8 / 9 = 4.53 V a cell. The P45B's end of charge is 4.2 V.
- Its largest allowed charge current is 13.5 A a cell, with a 70 °C cut-off. Two heavy joints return about 33.6 A, and 33.6 / 13.5 = 2.5, so at least 3 cells in parallel.
- Source: P45B public product sheet 1.2, p. 1. The drive maker says the same in words: `vendor/moteus/docs/guides/electrical-setup.md`, "Regenerative braking safety", advises never charging above about 75 to 80 %.
- Type: maker's specification and hand sum. Confidence: high that the limits are exceeded, low on harm, because each pulse lasts about 0.1 s and part of the voltage is only resistance.
- Affects: topics/STOPBOARD.md (clamp_on), topics/PACKAGE.md.

**4. No page plans for a BMS, and charging below 0 °C is not allowed.**
- Value: a common BMS chip, BQ76952, trips on a cell voltage set between 1.012 and 5.566 V, after a delay set between 10 ms and 6.75 s. It also has its own limit on charging current.
- So whether a hard brake disconnects the pack is a setting somebody must choose. A trip at, say, 4.25 V a cell (our example) is 38.3 V at the pack, below our clamp.
- The P45B may be charged from 0 °C up. Our healthy state "cold, battery full" uses a winding at −10 °C and still lets the battery take charge.
- Source: [TI BQ76952](https://www.ti.com/lit/ds/symlink/bq76952.pdf), tables V(OVP) and V(OVP_DLY). P45B public product sheet 1.2, p. 1. `joint/cases/work.py` STATES. We searched our topic and main pages for "BMS", "battery management" and "overcharge" and found nothing.
- Type: maker's specification and code reading. Confidence: high.
- Affects: topics/STOPBOARD.md, `joint/cases/work.py`.

**5. The bought drive has a seventh of the capacitance we simulate.**
- Value: the x1 carries 36 ceramic capacitors of 4.7 µF, 169 µF on paper. Ceramics lose capacitance at voltage. With our own 55 % estimate, about 93 µF. The model has 1,200 µF at each heavy drive.
- Hand sum after a cut supply wire, 12 W drawn, from 37.8 to 10 V: 1,200 µF lasts 0.80 J / 12 W = 66 ms. 93 µF lasts 0.062 J / 12 W = 5 ms.
- [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) does not list the capacitor, clamp or diodes under "What to buy". topics/FIRSTJOINT.md step 8 and RECOMMENDATION do mention them.
- A limit from the other side: the maker says total capacitance behind its own precharge boards must stay under 4,000 µF. Eight heavy joints at 1.2 mF are 9,600 µF.
- Source: `vendor/moteus/hw/x1/bulk_capacitance.kicad_sch` (C45 to C80), [fault 34 guide](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/).
- Type: maker's schematic, maker's specification, hand sum. Confidence: high on parts, medium on the 93 µF.
- Affects: PARTS.md, `data.py` c_f, topics/STOPBOARD.md.

**6. Dead time is more likely 200 to 450 ns than 875.**
- Value: the maker fitted 0.33 µV·s and raised it to 0.7 "so the low side pulses' high side partners read at or above the camera". It is a safety margin for heat, not a time.
- Divided by the diode's 0.8 V: 412 ns fitted, 875 ns raised. GUARDPACK already found this pair. New here: the 0.8 V is no longer a guess. onsemi gives 0.8 V typical at 36 A, 1.2 V at most.
- **A second estimate from the gate side.** The driver chip waits until one gate is off, adds its 50 ns, then charges the other. With 14.8 nF at the gate, a 3.1 V threshold and the maker's gate currents:
  - upper switch off: 14.8 nF x 1.4 V / 0.2 A = 104 ns, plus 50, plus lower switch on 14.8 x 3.1 / 0.85 = 54 ns: **208 ns**.
  - lower switch off: 14.8 x 1.1 / 1.2 = 14 ns, plus 50, plus upper switch on 14.8 x 3.4 / 0.3 = 168 ns: **232 ns**.
  - TI adds 100 to 200 ns in one direction of current. Total: up to about 400 ns.
- That sum assumes the chip calls a gate "off" at 2 V, which comes from a forum post seen only in a search summary. It also uses the capacitance at 40 V. The data sheet's gate charge, 69 nC to about 3.4 V, is 1.4 times more and gives 270 to 300 ns.
- Lost voltage a phase at 37.8 V and 20 kHz: 0.66 V at 875 ns, 0.31 V at 412, 0.17 V at 220.
- Source: `vendor/moteus/fw/moteus_hw.cc:600-602, 653`; `fw/drv8323.h:246-304`; [FDMT80080DC](https://www.onsemi.com/pdf/datasheet/fdmt80080dc-d.pdf) p. 2; TI DRV8353 SLVSDY6A pp. 13, 36–37.
- Type: code reading, maker's specification, estimate. Confidence: medium. Two routes agree within a factor of two, neither is a measurement.
- It matters: with 412 ns and limits fitted to it, GUARDPACK's x1 stopped 187 of 432 faulted runs instead of 147 (our simulation).
- Affects: `openstack/twin/__init__.py` BOARDS, topics/GUARDPACK.md, topics/NEEDS.md.

**7. The virtual joint's current sensors are ideal.**
- `heavy()` passes `sense={}`. The bench then sets noise, zero error, drift and gain error to zero (`studies/capstone/joint.hpp:50`). Only rounding is left.
- What real parts do:
  - Noise: the maker's simulator can add 0.36 A RMS a phase, worked out from its own captures, and rare much larger spikes near full voltage. Both are off by default and switched on in one test (`fw/test/simulation_fixture.h` 188 to 238, `simulation_test.cc` 1352).
  - Zero drift: 10 µV/°C typical, no maximum given. Over 0.5 mΩ that is 20 mA/°C. A board 40 °C warmer than when it was enabled reads 0.8 A wrong. By hand, one phase that far off swings the joint's torque by 2/3 x 0.8 x 0.083 x 15 = 0.66 N·m, once per electrical turn.
  - Gain: 19.4 to 20.6 V/V, ± 3 %. The shunt adds its own tolerance (its datasheet did not download, unverified). At a 17.3 N·m load 3 % is 0.5 N·m.
- moteus measures its zero again at every enable, so drift starts from zero each time. A joint that holds for an hour never re-enables.
- Source: TI DRV8353 SLVSDY6A, current shunt amplifier table (GCSA, VDRIFT); maker's code above.
- Type: code reading, maker's specification, hand sum. Confidence: high.
- Affects: `data.py`, topics/VIRTUALJOINT.md (healthy work and layer tables), and the locked prediction. It predicts true current. The drive reports a reading that may be 3 % off: 11.7 A may read 11.3 to 12.1 A.
- **Fair to us:** GUARDPACK and the current check did draw noise, drift and gain errors. Only the joined joint left them out.

**8. Twelve watts at rest is about right for a loaded neighbour and high for an idle one.**
- Value: a Unitree Go2 actuator has a quiescent power of 1.90 W, fitted by the authors to measured temperatures. The whole robot idles at 43.9 W.
- By hand for our holding joint: 1.5 x (0.0264 + 0.0031) Ω x 11.7² = 6.1 W in winding and switches, plus 3 x 0.451 µJ/V x 37.8 V x 20 kHz = 1.0 W of switching. Its processor's own draw is unverified.
- Source: [From Temperature-Limited to Battery-Limited Legged Locomotion](https://arxiv.org/pdf/2611.22231), table II. `fw/moteus_hw.cc:650`.
- Type: fitted and measured on another robot, plus estimate. Confidence: medium. The result hardly depends on it.
- The working neighbour's 300 and 200 W have no source at all.
- Affects: `supply.py` neighbour().

**9. Lead values are plausible for a short, thick lead only.**
- By hand, copper of 2.08 mm² (14 AWG) is 8.3 mΩ/m, so out and back 16.6 mΩ/m. Ten milliohms is 0.6 m of lead. An ankle drive is further from the pack.
- A pair of such wires lying together is about 0.7 µH/m, and about 1.4 µH/m when 20 mm apart. So 2 µH is 1.5 to 3 m.
- 25 mΩ at 30 A is only 0.75 V. This guess is not worth a study.
- Type: estimate. Confidence: medium. Affects: `drives.py` lead_ohm, `supply.py` cable_h.

**10. The cable coupling guess is on the low side.**
- Value: at most 150 pF/m from core to core in a 1.5 to 6 mm² servo cable sold as low capacitance. The same sheet allows 300 pF/m for 10 to 50 mm².
- Our middle guess is 50. With three leads our health wire starts to see false pulses at 183 pF/m (STOPBOARD).
- A health wire in its own cable beside the motor cable couples less than a core inside it. So this is the worst layout, not the planned one.
- Source: [LAPP ÖLFLEX SERVO FD 796 CP](https://asset.conrad.com/media10/add/160267/c1/-/en/000608082DS02/podatkovna-tablica-608082-lapp-oelflex-servo-fd-796-cp-vod-za-servo-4-g-150-mm-narancasta-27950-1-roba-na-metre.pdf), "Mutual capacity at 800 Hz".
- Type: maker's specification. Confidence: medium. Affects: topics/STOPBOARD.md:218.

## Evidence against our current advice

- **Nine cells.** Findings 2 to 4 all push towards fewer cells or a pack never charged full. The maker's 8-cell advice (33.6 V) leaves 7.2 V between a full pack and our clamp, against 3.0 V now. RECOMMENDATION already says "do not buy it yet". This register gives two more reasons.
- **For moteus:** the likely shorter dead time makes the x1 look better than our tables show.
- **Against moteus:** its 0.5 mΩ shunts turn a small amplifier drift into 20 mA/°C. A custom drive with a finer sensor would drift less. This matters for gentle force, not for holding an arm.

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| topics/VIRTUALJOINT.md:22 | The drive lets go 20 ms after the last order | topics/PACKAGE.md:140 and PROTECTION.md:150 use 50 ms, because 20 ms stopped healthy arms when the computer paused (CAPSTONE.md:103, three of three). The joint's healthy list has no such pause, so its false-stop count cannot show this |
| topics/VIRTUALJOINT.md:291-293 | Lists friction, play, stiffness, inertia, battery and cable as estimates | Missing: noise, drift and gain error of the current sensors are zero. Dead time is a margin, not a measurement |
| `joint/outside/data.py:17`, SRC battery | "30 mohm in all to the drive" | Finding 2: about three to four times that on a published robot |
| `joint/outside/data.py`, SRC 'dead time, loss' | Points to the adapter README as source | That README calls the figure "a pessimistic guess" (line 203 onwards) |
| `joint/cases/work.py` STATES | "cold, battery full" still accepts charge | P45B: no charging below 0 °C |
| `joint/outside/PARTS.md:6-13` | Motor, gear, brake, flange | The simulated joint also has 1.2 mF, a 1 Ω clamp and eight diodes a drive |
| topics/STOPBOARD.md, diode_conducts 44.4–49.1 V | Correct at 25 °C | At 85 °C the top is 49.1 x 1.061 = 52.1 V, above the drive's 47.8 V setting and under its 54 V limit. The supply study used warm diodes, the joint does not |

## What remains unknown

- The resistance, size and BMS of our own pack, because none is chosen.
- Whether a real BMS opens during a 0.1 s braking pulse at full charge. We found no measured case. Two planned searches on this were not run because the shared search budget ran out.
- The x1's dead time on a scope. The one TI page we found with traces gives no number in its text.
- The x1's drift after enabling, and whether its three channels drift together.
- What a real leg joint draws and returns, moment by moment. The Go2 data are logged every 2 s, too slow for braking.
- ODrive's page gives no highest winding temperature.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**E1. Battery resistance in the healthy list.** Question: does a real pack make healthy joints stop or keep the clamp burning? Why: finding 2. Method: run the virtual joint's healthy list with 20, 60 and 120 mΩ, states "neighbours brake" and "cold, battery full". By hand: clamp silent at 20 and 60, on at 120. Changes our mind: any extra stop, or more than 50 J a minute in the clamp. Load: heavy. Priority: high.

**E2. Real current sensors in the virtual joint.** Question: do the drive's added checks still stay quiet? Why: finding 7. Method: give `sense` 4.5 codes of noise, ± 3 % gain a channel and 0.8 A of zero drift, as `studies/guardpack/sim.py:38` does. By hand: phase currents then add up to 0.62 A RMS instead of 0, with a limit of 6 A, so few new stops. Changes our mind: one more stopped machine of 28. Load: heavy. Priority: high.

**E3. Host pause in the healthy list.** Question: does the 20 ms permission stop healthy arms? Method: add pauses of 10, 20 and 45 ms. By hand: 10 passes, 45 stops every time. Changes our mind: nothing needed if it stops, the setting must then become 50 ms and the silent-computer distances grow by about 30 ms of travel. Load: light. Priority: high.

**E4. Dead time of the x1.** Question: 220, 412 or 875 ns? Method: motor disconnected from any load, low current, scope on one motor lead and both gates, both current directions. By hand: 200 to 450 ns. Changes our mind: above 600 ns, then keep today's loose winding limit. Load: hardware. Priority: high, on the first board.

**E5. Zero drift of the x1.** Question: how far does the zero move while a joint holds? Method: note the reported phase currents at zero torque cold, and again after warming without re-enabling. By hand: about 20 mA/°C. Changes our mind: over 50 mA/°C, then re-zero during holds with the brake closed. Load: hardware. Priority: medium.

**E6. Pack resistance from published data.** Question: what is a commercial legged robot's pack resistance? Method: fit voltage against current in the open Go2 set (46 MB, CC BY 4.0, voltage and battery current every 2 s). By hand: an 8-cell pack should give 50 to 150 mΩ. Changes our mind: under 30 mΩ, then our 20 mΩ is fair. Load: light, needs a download. Priority: medium.

**E7. The first joint without the added capacitor.** Question: what happens with 93 µF at the drive? Method: set c_f to 93e-6 and repeat the supply faults. By hand: a cut wire is noticed about 13 times sooner, 5 ms against 66. Changes our mind: overshoot above 47.8 V. Load: heavy. Priority: low, because fitting the capacitor is cheap.

## Sources opened

- moteus source and docs at `dfd74db`: `fw/moteus_hw.cc`, `fw/fet_thermal_model.h`, `fw/drv8323.h`, `fw/bldc_servo.cc`, `fw/bldc_servo_structs.h`, `fw/test/simulation_fixture.h`, `hw/x1/*.kicad_sch`, `docs/reference/hardware.md`, `docs/guides/electrical-setup.md`. Losses, settings, noise, parts, limits, braking advice.
- [moteus fault 34 guide](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/): braking settings and the 4,000 µF limit.
- TI DRV8353 (SLVSDY6A): dead time, gate currents, amplifier errors.
- [TI BQ76952](https://www.ti.com/lit/ds/symlink/bq76952.pdf): overvoltage range and delay.
- [onsemi FDMT80080DC](https://www.onsemi.com/pdf/datasheet/fdmt80080dc-d.pdf), pp. 1–3: gate charge, capacitance, diode voltage.
- [Vishay SMCJ](https://www.vishay.com/docs/88394/smcj.pdf), p. 2: SMCJ40A voltages and temperature coefficient.
- TI CSD19532Q5B: diode voltage.
- [Molicel P45B public product sheet](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.2_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf), version 1.2, p. 1.
- [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html): M8325s, through a page reader.
- [Ultra Mobility Vehicle paper](https://arxiv.org/html/2602.22118): battery and sag, through a page reader. Its last sixth was not read.
- [Go2 thermal paper](https://arxiv.org/pdf/2611.22231): table II and appendix. [Its data set page](https://zenodo.org/doi/10.5281/zenodo.24274994): columns and licence, data not downloaded.
- LAPP SERVO FD 796 CP data sheet: capacitance row.
- [TI TIDUCL0, dead time page](https://www.ti.com/document-viewer/lit/html/TIDUCL0/dead-time-from-drv8323-t4673238-126): programmed 100 ns, measured value only in a picture.
- Our own `joint/`, `studies/package`, `studies/regen`, `studies/faults`, `openstack/twin` and the pages named above.

**Not opened:** the MIT thesis "Battery Pack Design and Transient Performance Modeling for High-Power Legged Robots" ([record](https://dspace.mit.edu/handle/1721.1/159094)); only its abstract loaded, and it is the best lead for finding 1. The Vishay WSLF shunt and Murata capacitor data sheets. The forum post on the 2 V gate threshold and the resellers' cell figures were seen only as search summaries.
