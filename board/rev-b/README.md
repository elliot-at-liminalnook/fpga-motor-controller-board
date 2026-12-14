# Revision B · dual H physical design

**Use the [held checkpoint](HANDOVER.md) for PCB `e631886711e3`.** The [assembly review](manufacturing/README.md) covers 1,177 positions. The [component report](qualification/REPORT.md) checks 145 ordering codes. No part has full qualification. Keep the package local and the board unpowered.

The [six-phase study](qualification/SWITCHING.md) compares fitted and missing gate capacitors. The [thermal review](fields/COOLING.md) shows why a sensor can miss local overheating. The [voltage reference and resistor](qualification/MOLD.md) now have more space. Older hashes below identify the designs used for those studies.

**Keep the [regulator fault hold](qualification/CUTOFF.md).** The [385 steady supply comparisons](qualification/SUPPLIES.md) pass at normal load. A short across U902 can exceed the FPGA bank rating even after motor commands stop.

**PCB `bffa57f7` fixes 72 [single breaks that could leave an input floating](qualification/PERMISSION.md).** The two command masks now pass through their receivers before the default resistors. The grant output can still stay high after loss of drive. Keep the independent mechanical support hold.

**Engineering hold.** The December 13 owner request prioritizes a complete dual-motor PCB and a local manufacturing review package. The high-power variant is first because it exercises all six switching legs, high-current conductors, independent trips, support interfaces and cooling. Reference input is [c7ab9fd](../../revb/RESULT.md). The earlier single-leg drawing in the ignored coupon directory is a different design study.

Use the [plan](../../REV-B-PLAN.md#physical-board-run), [requirements](../../REQUIREMENTS.md), [audit](../../docs/rev-b/AUDIT.md) and [release gates](../../VERIFICATION.md). Measured current, temperature, stopping and isolation claims require real evidence. Do not submit files to any supplier, order, fabricate, program or energize.

**PCB `7cf915dd` fits the proposed panel.** See [the clearance results and STEP model](independent/CLEARANCE.md) for post, socket, connector and rear strip clearances. Recheck the [printing process](qualification/PRINT.md) before assembly.

**Use the corrected solder check.** On the December 14 board it caught 19 vias that the original distance test missed. [See the before and after clearances](qualification/SOLDER.md). Earlier reports that used the original check cannot establish compliance.

[The footprint comparison](independent/ORIENTATION.md) corrected the Ethernet jack shield spacing, two regulators, Ethernet chip and 16 power transistor stencils. Review the mixed solder-volume demands before assembly.

The [initial switching study](fields/SWITCH-TRIAL.md) found 243 V in one stress case on a 200 V part. The [revised gate network](#all-12-phase-switches-now-have-local-gate-capacitors) adds 12 small capacitors. Keep switching and fault survival on hold until the new design is qualified.

[The switching-loop study](fields/LOOPS.md) accounts for current returning through the filled copper. At 10 MHz the latest [A-U comparison](independent/LOOP.md) gives 6.488 nH with current circulating in nearby metal. Fixing the current distribution gives 13.204 nH. The frame, package paths and wiring remain uncertain.

[Brake startup and logic power](fields/POWER.md) changed after simulation exposed a false brake command and a possible shutdown on a healthy supply. The board uses an 8 V turn-on threshold for the brake drivers and a [sequenced 3.3 V supply](qualification/LOGIC.md). A supply fault can still take the module outside its recommended voltage range.

The [reinforced positive feed](fields/FEED.md) cut modeled loss by 15% in the 60 A far-switch case. Use the revised 16-hole chassis pattern. Keep the fastener or standoff contact diameter within 6 mm, and insulate the back surface from the frame.

The [current trip](fields/TRIPS.md) now responds to a lost amplifier output. The revised comparators give both logic paths more margin when a monitor pulls a shutdown line low.

The [2.5 V measurement standard](fields/METER.md) on input B6 reduces the error in the voltage and current reported to the robot. Use the matching channel assignment and decoder.

[Both cooling models](independent/THERMAL.md) flag overheating at a stationary 30 A per motor. A local switch can exceed the screen before its board sensor trips.

The [independent checks](independent/README.md) and [remaining work](HANDOVER.md) apply to the routed hardware. See the [gate circuit hold](fields/SWITCH-HOLD.md) before reviewing switching results.

## Scope and boundaries

- Two sensored three-phase permanent-magnet motors on one 12-series battery branch. Use the 24 to 50.4 V input study, 30 A continuous objective and 60 A burst objective per motor as design inputs. No current, duty, voltage or cooling rating is granted.
- The system needs battery-level protection, coordinated precharge, charge control and isolation. Independent mechanical support must carry any load that cannot coast on loss of motor power. Neither the copper nor the control logic can guarantee an unpowered hold.
- Keep B sources, KiCad files and results separate from A. Use read-only component references and tools with independent checks. The new [datasheet register](datasheet-log.md) is an extension of the frozen [A register](../datasheet-log.md).
- Use reproducible offline generation and independent readback. Keep documented limitations in every review archive. A fabrication export describes geometry only.

## Circuit generation

Run these commands in `board/rev-b` with the system KiCad 10 CLI and Python module. Rebuilding does not fetch any software.

```sh
python3 -B tests_circuit.py
python3 -B schematic.py --leg
python3 -B schematic.py --partial
```

The two partial targets write only to `out/partial`. Each exports the KiCad netlist and compares every connected signal, value and footprint to [the source model](design.py). Both print **all** electrical rule check findings, including pins waiting for the rest of the system. They cannot qualify the final design. The final generator uses a separate path and fails on any ERC finding. The master schematic is the index and its sub-sheets are part of the design.

- [Switching sections](bridge.py) share geometry and have separate analog returns. A nominal 200 V device exchanges higher channel losses for greater voltage margin than the earlier 150 V study. Device models, gate bias and wiring have changed. No earlier voltage result transfers directly.
- [Power](supply.py) supplies the control chain and the automatic brake on two converters. [Link protection](link.py) includes a signed branch sensor, voltage and temperature windows, a resistor bleed and two external resistor switches. A shared return, supply and battery remain common failures.
- [Wired permissions](safety.py) test the stop contacts and sample a manual button before permitting a new host-independent arm edge. Chain A masks commands, chain B inhibits both inputs. [Component pins](gates.py) and [mounting lands](lands.py) are traceable to the [source register](datasheet-log.md). A dry contact is an isolated switch with no external drive voltage. Actuator support and its proof are external.

- [Feedback](feedback.py) includes two differential motor and two joint sensor inputs, six simultaneous phase data streams and two auxiliary converters. The external load sensors and calibration matter. Motor current alone cannot measure joint torque.
- [Network](network.py) adds one 100BASE-TX interface and isolated CAN with an external regulated cable supply. [FPGA connections](module.py) use all 64 unrestricted contacts and a five-device scan chain for status. The baseboard has two connectors. The separately installed Tang Primer 25K module must be counted once in addition to the two sockets.

### Full schematic

Run `python3 -B board/dual/compare_module.py` at repository root for the original pin source and socket dimensions. Then in this directory run

```sh
python3 -B schematic.py
python3 -B permission.py
```

`schematic.py --read-only` checks the retained files. Full output goes to `out/electrical/`. The 73-page circuit includes the index and power declarations. The checks compare every net, value and footprint with an independently parsed KiCad export. `module-locations.cst` constrains locations only. It does not finish the FPGA design or prove board timing.

The first implementation left one restart latch active when its peer lost its watchdog or supervisor and the peer's mask was stuck permissive. Reapplying the lost signal could restart the bridge. Both paths now monitor both inputs through separate packages. The [pin-level logic test](permission.py) reintroduces four cases of that failure on a test copy, and compares 108 sequences with the intended response. This tests digital states and edge order. It does not qualify real delays, partial supply, actuator motion or the response of the external monitor.

## Board

Open [RevB-H](kicad/RevB-H.kicad_pro) in KiCad 10. The [PCB](kicad/RevB-H.kicad_pcb) and [schematic](kicad/RevB-H.kicad_sch) share the same hierarchy. The [layout generator](layout.py) uses the actual checked netlist. Rebuild the electrical files first. The retained version is a design checkpoint.

```sh
python3 -B tests_pcb.py
python3 -B layout.py --leg
python3 -B layout.py
```

The trial runs use `out/leg` or `out/board`. The initial placement stage deliberately has open electrical connections. It tests footprints, collisions, drill availability and shape. KiCad limits the number of reported open items on an unfinished board. Use the final connectivity and parity reports for the completed routing. Do not infer completion from an empty list of clearance violations.

### Placement checkpoint · December 13

- Both axes use [one power section](place_leg.py) six times. Opposing drain tabs and source rows bring the four local link ceramics against the current loop. The inline shunt faces the motor lead. The driver sides face their respective power switch. This arrangement puts long logic runs on the outside of the switching circuits. The twelve 33 Ω command resistors are provisional line damping.
- The [left bay](place_supply.py) holds paired branch inputs and return, signed current sense, separate control and clamp supplies and two automatic switches for **external** resistor banks. [Two logic paths](place_control.py) share feedback, support contacts and an FPGA. [Sensor interfaces and communication](place_ports.py) use the right end of the center strip. The service lead shares traction ground. Cable exit and access still require system review.
- The outline is 294 × 242 mm, approximately 711 cm². All mounted electrical parts are on the front, leaving the rear for insulated thermal contact. Six copper layers, 35 µm nominal each. The 1.6 mm study stack uses 0.10, 0.40, 0.39, 0.40 and 0.10 mm FR-4 intervals between layers. These are design inputs. Confirm a production stack, tolerances and impedance before release. The extra layers cost more and allow ground under surface signals while carrying DC power separately. There are 16 chassis clearance holes and four module registration holes.
- At placement the 73 schematic pages describe 1,091 parts, 3,901 symbol pins and 642 named nets. All pin assignments agree with the exported KiCad model. Electrical and schematic parity checks are clean. There are no placement violations. The [defect fixtures](tests_pcb.py) exercise the initial gate-driver bypass short, voltage reference short, timing-part collisions, Ethernet shield and edge conflict and missing mechanical library.


### Switching copper · December 13

```sh
python3 -B tests_routing.py
python3 -B leg_routes.py
PYTHONHASHSEED=0 python3 -B leg_routes.py --search
python3 -B layout.py --stage legs --fill
```

[Power copper](copper.py) is explicit. Each half bridge has direct front copper from the local link to both switches, multiple copper layers at the power terminals and thermal via arrays beside the drain pads. The gate return leaves the opposite end of source land 2. The current sense traces go to the shunt's inner fingers. The switching and thermal results from older revisions do not apply.

The [leg test](leg_routes.py) uses twelve disposable terminals beyond the edge of the 76 mm cell. The isolated fixture is in `out/leg`. KiCad checks connectivity after filling all zones. The real board has no terminal pads there. Use [the selected paths](routes/leg.json) for replay. Optional search writes `out/leg-candidate.json`, leaves the twelve signal ends for the next stage and never replaces the chosen wires. It uses the repository's CPU router with its [layer inventory and via constraints](paths.py) set for this board. The first-party compiled engine was byte-compared against a fresh build of `tools/router/astar.c` with GCC.

| Phase signal trial | New paths in mm | New vias | Upper command in mm | Upper inhibit in mm |
|---|---:|---:|---:|---:|
| Shortest of three | 879.3 | 31 | 91.5 | 81.6 |
| Wider barrier reservation | 947.7 | 40 | 90.5 | 124.3 |
| Selected | 886.3 | 34 | 91.2 | 85.6 |

These are centerline sums for the searched connections only. The shortest trial took an inhibit close to the floating supply. The longest crossed the sensor area. The selected one takes both paths around the eastern side of the converter, above a ground reference. This costs three vias and 7 mm per leg compared with the shortest trial. Propagation and coupling still need verification. UCC14141-Q1 layout guidance on pages 40–44 favors heavier outer copper, small bypass packages, extensive thermal stitching and a full isolation gap. Here the 0603 bypass capacitors connect directly to their pins, feedback senses the driver capacitor separately, and the 35 µm stack and via counts are provisional. The floating domains provide functional separation only.

The [spacing rules](spacing.py) use 0.60 mm between traction and low-voltage circuits and 3.0 mm from the CAN cable side to other connected nets. Check the rule expressions against the [KiCad 10 PCB manual](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html). The two DDA regulator exposed pads have 0.45 mm to adjacent high-potential pads inside the package. The PW current sensor has a 0.65 mm pin pitch, with its negative input beside ground. Only these specified pad relationships use the local footprint limits. Both retain the global 0.15 mm manufacturing minimum. [Tests](tests_pcb.py) move a regulator land and insert unrelated traces to prove the checks are active. These are engineering selections, with no claim of certified isolation.

KiCad can merge touching loose tracks when saving. A trial sampling clock crossing a supply via was able to change the apparent net of the via before the ordinary check. The generator now compares every saved trace and via by identifier against the assigned net, including after the final fill. The [regression set](tests_routing.py) includes both this fault and a pair of loose traces.


## Low battery operation changed two resistor values

Both converters now use a 316 kΩ resistor to feed a small signal back to the regulator. The signal tells the chip when to start the next pulse. Too little can cause irregular switching. [TI’s sizing equations](datasheet-log.md#primary-power-feedback) call for at least 12 mV at the lowest input. For the main converter at 24 V, multiplying the 8.61 V step by 2.167 µs and dividing by 536 kΩ × 3.3 nF gives only 10.55 mV.

| Regulator | First value | Lowest modeled feedback before | Lowest after | Highest modeled output after |
| --- | ---: | ---: | ---: | ---: |
| Drive and logic | 536 kΩ | 8.01 mV | 13.59 mV | 15.94 V |
| Automatic braking | 453 kΩ | 10.21 mV | 14.64 mV | 12.49 V |

Run `python3 -B buck.py` here. [The filter calculation](buck.py) solves for the repeatable voltage across both capacitors. It tests 24, 36, 48 and 50.4 V plus a separate 60.3 V stress point. The table excludes stress. The model varies pulse time and 3.3 nF capacitance by ±10%, 56 pF by ±5%, resistance by ±1% and output bias by ±2%. These are study assumptions. The script rejects discrepancies above 5.5% from the hand estimate. The largest was 4.91%.

The extra signal raises the predicted average output slightly. The model assumes a continuous inductor current, a fixed output during each cycle and ideal switching. Check startup, light loads, capacitance under bias, noise on the board and full load before claiming stable operation.

## The two drives and the power bay share the same board

The [power bay](power_copper.py) routes 211 parts. Four soldered leads feed one current sensor. The gate-drive supply and the independent braking supply draw directly from the local link. Two brake switches still need their external loads. Hardware comparators check supply voltage, signed branch current and six temperature sensors. A correct connection alone cannot establish their limits or response time.

```sh
python3 -B tests_bay.py
python3 -B supply_trial.py 5
python3 -B layout.py --stage power --fill
python3 -B solder.py board
```

The [standalone check](supply_trial.py) terminates the three status lines that go to the shared controls. KiCad reports no open connection or design-rule violation in that fixture. The integrated power stage leaves these three and 72 motor signals for the controller. The [hole check](solder.py) also checks vias on the same net as the pad. It requires a nominal 0.15 mm from each via hole to an exposed surface-mount land, including a 0.025 mm opening allowance. Confirm actual registration with the board process.


## Ethernet data and clock stay on one layer

Moving the sensor chips and [changing the FPGA pin order](module.py) let the fast Ethernet signals cross the board without a via. The 50 MHz clock remains on pin 51 of J1, ball C11. Use the new `module-pins.csv`. The location file describes connections only. Firmware, external timing and power-up straps still require verification.

The [socket wiring](sockets.py) leaves the area under the module clear. It uses a 22.86 × 17.78 mm outline, 13.97 mm between connectors and four 1.7 mm holes. The [port regressions](tests_ports.py) include a resistor planted under the module. Confirm connector heights, mounting tolerances and access mechanically.

| Trace group | Paths | Length between pad centers | Vias |
| --- | ---: | ---: | ---: |
| Network chip to jack, transmit | 2 | 23.916 mm | 0 |
| Network chip to jack, receive | 2 | 25.773 mm | 0 |
| FPGA transmit to network chip | 3 | 63.450 mm | 0 |
| Receive and 50 MHz clock to FPGA | 5 | 65.680 mm | 0 |

On PCB `2b3b2ac82c0eac128a84165e3b2f706b2111746111d6acc449b69e7609072247` the [tuning calculation](ethernet.py) uses the actual terminal coordinates. The manufacturer's contact update had left a 0.06278 mm mismatch when the tuning used the old lengths. The [test](tests_ports.py) moves individual terminals to catch a return to fixed values. The saved board passed with zero missing references at 41,745 sample points. Distinguish the small artwork limit from a receiver timing specification.

The [trace check](signal_audit.py) reads the saved board. It adds the terminal spacing once for each series resistor. It requires less than 0.01 mm difference within each group for this artwork. It also checks the center and both edges against the nearest ground plane at 0.05 mm intervals, except within 1.4 mm of the jack's signal holes. This caught a gap under the management clock. Moving the adjacent data via cleared it. This geometric check does not model component delay or crosstalk.

### Verify the layer stack before ordering

The [network chip guidelines](datasheet-log.md#network-layout) call for 50 Ω signal lines and 100 Ω differential pairs. A 0.16 mm trace gives 49.82 Ω in the nominal cross section. Two 0.15 mm traces with a 0.45 mm edge gap give 99.97 Ω together. The gap changes locally at pins, protection devices and length adjustments. Verify those transitions and confirm impedance against the actual process.

[The electrostatic model](microstrip.py) puts 35 µm copper on a 100 µm dielectric with relative permittivity 4.3. It assumes a conformal 10 µm mask with relative permittivity 3.6. It solves the field with and without dielectrics. The pair uses a zero-voltage plane midway between oppositely driven lines. The hand test uses two 50 µm dielectric layers between 1 mm wide parallel plates. For relative permittivities 4.3 and 1, the series capacitance is 143.67 pF per metre. The script requires agreement within one part per billion in this uniform field.

| Smallest cell | Single line | Differential pair |
| ---: | ---: | ---: |
| 5 µm | 49.63 Ω | 99.57 Ω |
| 2.5 µm | 49.76 Ω | 99.86 Ω |
| 1.25 µm | 49.82 Ω | 99.97 Ω |

Halving the final cell size must change the estimate by less than 0.5%. Doubling the boundary distance must change it by less than 0.3%. Varying trace width and insulation thickness by ±10 µm, copper by ±5 µm and dielectric constant by ±0.2 together gave 44.20 to 55.66 Ω and 88.83 to 111.54 Ω. These are sensitivity cases, not production tolerances.

### The external CAN bus has its own return

The [CAN connections](cable.py) keep cable power separate from the rest of the board. Only the upper data line changes layers on the short link between the two ports. The 120 Ω end resistor is normally omitted. The cable-side copper and the [Ethernet shield island](ethernet.py) are distinct. No safety isolation rating is claimed.

```sh
python3 -B tests_ports.py
python3 -B microstrip.py
python3 -B port_trial.py 6
python3 -B layout.py --stage network --fill
python3 -B signal_audit.py board --step .05
```


## Both motors have separate sensor wiring

The four differential clock pairs run from the [shared driver](encoders.py) to separate motor and joint connectors. Each pair uses two conductors carrying opposite versions of one signal. The motor and joint on a given axis receive the same clock. The [pin test](tests_circuit.py) follows each polarity from the driver through its resistor to the intended header. Reassigning the output pairs removed crossings without changing the harness.

The largest difference within a clock pair is 1.46 mm. That comparison adds the length of each trace and 1.6 mm for each through via. Both wires pass through identical resistor footprints. Receiver traces include branches to termination resistors, so the same sum would overstate the delay to the chip. Cable length, termination and edge quality still need verification.

The two monitoring converters have local input filters. The longer buffered paths to the second converter cross the Ethernet wiring behind two ground planes. The memory stores calibration. A [separate six-output buffer](logic_copper.py) distributes the phase sampling clock. Its outputs face their series resistors.

At this stage 17 interface tests pass. The full board has no detected spacing or schematic parity errors. **Control wiring remains incomplete.** KiCad reports 75 unfinished track ends, 45 unfinished vias and an open-connection list capped at 499. Read the most recent stage before using the board.

~~~sh
python3 -B tests_ports.py
python3 -B port_trial.py 13
python3 -B layout.py --stage sensors --fill
python3 -B solder.py board
python3 -B signal_audit.py board --step .05
~~~


## Both permission chains have local power and contact wiring

The [two independent chains](logic_copper.py) use separate connector clamps, contact filters and memory packages. The first drives the positive permission line. The other drives the inhibit line through an inverter. Its damping resistor is beside that inverter. Separate heartbeat timers monitor the two activity inputs. The 12 V supervisor receives a dedicated measurement feed from the brake supply. Neither path can provide mechanical support after power loss.

Each top-entry connector uses a [local footprint](lands.py) with separate floating mounting tabs. The standard footprint gives both tabs one number. KiCad then requested ten extra electrical connections. The [regression](tests_pcb.py) reproduces that result and compares the size, shape and position of every new contact with the stock land pattern. The larger rectangular assembly envelope required moving one CAN connector and a nearby capacitor.

The [control fixture](control_trial.py) checks local traces at their actual board locations. The initial control-stage assembly had 402 open pairs. The reference measurement and the six temperature filters bring the current pre-route inventory to **409 pairs on 208 nets**. The control stage leaves 77 track ends and 45 module vias for the next step. The three measurement lines get separate manual routing. The fully routed board below closes every pair.

~~~sh
python3 -B tests_controls.py
python3 -B control_trial.py 6
python3 -B layout.py --stage controls --fill
~~~


## Two ordering changes keep the nominal circuit values

The six link damping resistors need 330 mΩ. The original series ends at 50 mΩ. Each bridge now uses two larger lands for the [WEL1206](datasheet-log.md#passive-selections-for-the-routed-board). The updated ordering code for 14 local 2.2 µF capacitors has a matching maker sheet. Neither update changes the switching model's nominal values.

[Passive checks](passive_check.py) read the printed values, case and tolerance from each Yageo and KEMET sheet. They check capacitor voltage and dielectric and compare resistor power, working voltage and precision temperature coefficient against selection floors. A planted test swaps 2.2 nF for 2.2 µF, changes case, voltage, dielectric or tolerance and checks that all five substitutions fail. Dynamic and installed limits require separate evidence.

~~~sh
python3 -B tests_parts.py
python3 -B part_sources.py
python3 -B passive_check.py
~~~

Use the PDFs in the [register](passives.md) when reproducing the readback. The retrieval command uses local copies first. It contacts the manufacturer only for missing documents. A change of document needs fresh review before accepting an updated hash.


## Both motors now connect to the control section

**The first routed board passes the electrical and layout checks.** KiCad 10.0.9 reported no missing connections, design rule violations or schematic differences for 1,091 electrical parts and 20 mechanical holes. The [additional solder check](solder.py) found no via hole within 0.15 mm of a surface pad opening. These results apply to the six-layer board with 35 µm copper. They do not establish current capacity, protection response, off-board support or assembly yield.

Rebuild the [full schematic](#full-schematic) first. Then run the following commands in this directory. Use the retained board for all subsequent field checks and manufacturing exports.

~~~sh
python3 -B tests_grid.py
python3 -B layout.py --stage routed --fill --retain
python3 -B solder.py physical
python3 -B signal_audit.py physical --step .05
python3 -B clock_audit.py physical --step .05
python3 -B route_review.py routes/centre.json
~~~

The generator lays the six power sections, power bay, communications and control circuits. The [battery voltage and current pair](backbone.py) crosses the board inside, away from the phase switches. The original route connected 199 more signals. [Separating the six temperature readings from shutdown](fields/TEMPERATURE.md) raised that total to [205 signals](routes/centre.json). All track assignments survive KiCad reload and refill. Editing the board by hand will not update those source files.

### The route with the fewest vias hurt a critical clock

In the original search I reserved the twelve 18 MHz sensor lines before routing the other 187 signals. A via is a plated hole that connects copper layers. Too many layer changes complicate the electrical return and add drill cost. The comparison counts only new signal vias in the central section.

| Search | New vias | Copper length | Decision |
|---|---:|---:|---|
| First complete search | 1,182 | 15.68 m | Reject. Five duplicate drills, eight narrow plane connections and nine solder conflicts. |
| Increased penalty for vias | 915 | 16.25 m | Reject before full board checks. Fourteen layer changes on one sensor clock alone. |
| Twelve sensor lines first, then local edits | 1,066 | 16.06 m | First retained version. Ten additional signal vias in the central section. The twelve complete paths use 28 signal vias. Add 31 separate ground connections in the middle and two per phase. |
| Revised temperature inputs | 1,082 | 16.10 m | Retain all twelve sensor lines. Add six low-speed measurements. Move one of the 31 central ground connections clear of the new filters. |

The [search](centre.py) used the existing CPU router, a 0.1 mm grid and the [central clearance map](route_grid.py). The map now uses the complete board for drills and solder openings even when the endpoint finder inspects one signal at a time. [Regression cases](tests_grid.py) reproduce a crowded corner, duplicate holes, a narrow plane connection, a loose branch and a collision with a connector tab. I increased the minimum fill width of the large ground and logic pours from 0.20 to 0.28 mm. The fabrication floor remains 0.15 mm. The [final edits](finish_routes.py) move the two switching commands away from the long data trace and leave room for an unbroken ground strip at the module.

The [return inspection](clock_audit.py) samples each centreline and both edges against the *filled* ground planes. It excludes a radius of 0.65 mm around each signal's own transition and checks the distance to the nearest ground connection separately. At a 0.05 mm sampling interval all 119,679 checked points on the twelve sensor lines had ground beneath them. The Ethernet lines also passed at all 41,700 checked points. The greatest distance from a sensor via to ground dropped from 13.27 to 3.36 mm. The slower diagnostic and encoder clock routes still cross short openings. Use the exported tables to inspect these paths. Sampling cannot rule out every narrower gap or prove timing through the module.


## Six sensor clock resistors reduce the estimated peak by 0.34 V

The clock sets the instant when each phase sensor takes a sample. An extra edge can corrupt the stream. A series resistor at the source reduces a reflected voltage spike. I selected **40.2 Ω** for each sensor clock. The six data lines retain 33 Ω. Their receiver samples after the output has settled.

| Clock resistance | Highest rising peak | Latest stable high | Cases crossing 70% of 3.3 V more than once |
|---|---:|---:|---:|
| 33 Ω | 4.061 V | 3.51 ns | 0 of 576 |
| 39 Ω | 3.772 V | 3.70 ns | 0 of 576 |
| 40.2 Ω | 3.719 V | 3.75 ns | 0 of 576 |
| 41.2 Ω | 3.676 V | 3.80 ns | 0 of 576 |
| 42.2 Ω | 3.634 V | 3.87 ns | 2 of 576 |
| 47 Ω | 3.444 V | 4.81 ns | 22 of 576 |

The [clock input limit](datasheet-log.md#clock-and-data-traces-need-different-source-resistances) is 3.8 V at a 3.3 V supply. The 40.2 Ω choice gives some separation from both the high peak at 39 Ω and the first repeated crossings at 42.2 Ω. This model assumes a common 3.3 V rail. Actual thresholds, supply mismatch, connector discontinuities, coupling and output impedance over temperature still need verification.

[Path extraction](adc_lines.py) includes the short driver leads, resistor length, vias and loaded layer stack. [Edge simulation](adc_edges.py) uses a lossless line with delays from the routed paths at 44.2, 49.8 and 55.7 Ω. The sweep uses ±1% resistor corners, 0.4 and 2 ns transitions, assumed 5 to 34 Ω clock drivers and 4 or 8 pF loads. A falling edge mirrors the rising edge in this linear model. Each step accounts for the wave arriving at the receiver, charging its capacitor and reflecting back from the source.

The 33 Ω data case peaks at 3.333 V for [estimated driver resistances](driver_data.py) of 22, 35 and 61 Ω and loads of 5 or 12 pF. Five of 432 cases cross the high screen multiple times. All settle by 6.31 ns. An assumed 8 Ω driver outside that estimate raises the peak to 3.892 V. A 100 Ω case increases the maximum settling time to 7.49 ns. Use the next 18 MHz clock cycle for capture, 55.56 ns later. Establish actual setup and hold at the field-programmable gate array (FPGA). Nominal data traces add 16.54 to 27.46 pF before either endpoint. This exceeds the 15 pF fixture used for the manufacturer's timing guarantee.

The matched line reproduces a delayed resistor-capacitor ramp to within 10⁻¹⁰ V. The first open-end plateau equals twice the launched wave. Four independent ngspice cases agreed within 0.000070 V, against a 0.005 V tolerance. Doubling the time resolution changed the peaks by at most 0.00036 V and crossing times by at most 0.020 ns. The limits are 0.003 V and 0.030 ns.

~~~sh
python3 -B microstrip.py
python3 -B driver_data.py
python3 -B adc_lines.py physical
python3 -B adc_edges.py physical
~~~

The driver estimate uses the [registered TI file](datasheet-log.md#clock-and-data-traces-need-different-source-resistances). It checks the hash before parsing. Without a cached copy the estimate fetches that file from TI. The other three commands work offline and write tables under `out/physical`.


## Shorter motor connections reduce loss at all six shunts

The [filled copper study](fields/README.md) compares the first complete route with the revised motor post and two reshaped entries to each current-sensing resistor. It includes hole and pin currents, KiCad trials, a simple width estimate, the numerical checks and the limits of each result. The generator uses [the 19-hole fan](outlet.py) on the motor side and [the offset rows](shunt_entry.py) on the switch side. The first full-board check of the revision at 0.14 mm local spacing gave 0.952 W on the motor lead of either first phase in the 60 A snapshot, down from 1.616 W in the isolated comparison at the same spacing. This removes heat at a sensitive component without adding drills.


## The board now measures its own branch current reference

**Use [the four readings together](fields/METER.md).** A5 carries the zero-current voltage. A6 carries signed branch current. B5 carries link voltage. B6 now measures an independent 2.5 V standard. The [first change](fields/README.md#a-spare-input-can-distinguish-braking-current-from-battery-current) compensated for ground differences. The second also corrects the measurement scale when the supply varies. The independent current trip remains wired to the amplifier.

Run `python3 -B tests_meter.py` here to check the mapping. The [decoder](meter.py) runs offline. The field-programmable gate array (FPGA) needs verified acquisition and calibration against this board.

## Keep the converter out of the temperature shutdown path

[The six temperature inputs](fields/TEMPERATURE.md) preserve the wired shutdown with a monitoring pin stuck at either supply rail in the tested model. The earlier connection could report a 110 °C sensor as a normal 25 °C sensor. Each converter input also has a resistor to limit the discharge current from its local capacitor.

The sensor revision at `a9c3e2b` had 1,125 electrical parts, 3,983 symbol pins and 666 named nets. KiCad and the independent pin check agree. It has 4,249 vias and 12,107 track segments. All three branch measurement paths and the 205 signals in the central route list have continuous connections.

The optional route search uses an intermediate board. To verify its input inventory, run these commands before starting a new search. The deterministic build above uses the saved routes.

~~~sh
python3 -B centre_trial.py --prepare
python3 -B centre.py --inventory
~~~

## All 12 phase switches now have local gate capacitors

**Keep the gate network on engineering hold.** [The earlier design](fields/SWITCH-HOLD.md) exceeded the fault input limit. [The routed correction](fields/DETECTOR.md) at all twelve switches changes the drain diode, puts both clamps across the 1 kΩ isolating resistor from the input and uses a 3.9 kΩ resistor from the switch driver with 330 pF filtering. Recheck before any part substitution. Loss of power, short-circuit energy and the effect of an open charging resistor remain unresolved.

The [resistor comparison](fields/SWITCH-TRIAL.md) led to a 51 Ω charge resistor, 3.3 Ω discharge resistor and a 3.3 nF capacitor for each gate. A 10 kΩ discharge resistor remains beside each capacitor. The choice adds 12 small components, one capacitor order code, and 60 track segments without extra vias or another placement side. It raises the [estimated 48 V input power](fields/POWER.md#auxiliary-power-affects-cooling-and-startup) by 0.46 W at 20 kHz.

The [phase placement](place_leg.py) puts each capacitor by the transistor gate. The [copper](copper.py) connects it back to the transistor source. The new loop inductances in the fixed-current model are 7.459–7.460 nH for the upper devices and 7.634–7.636 nH for the lower devices across the six phases. This comparison uses the 0.10 mm mesh and 0.125 mm field grid with the nominal package model. It excludes induced currents.

Git revision `75b745b` has PCB SHA-256 `35bb12746aac8374a7c92bdd2e32d601b769cddbd9ddfd4fb957500484b05e58`. KiCad and the independent check agree on 1,137 parts, 4,007 symbol pins and 666 named nets. The filled layout has 12,167 track segments and 4,249 vias. KiCad reported zero electrical violations, board violations, unconnected pairs and schematic differences. The solder and clock-route checks found no new issues. Physical operation remains on hold.
