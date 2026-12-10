# Ship-readiness review, 2026-12-10

Six viewpoints; each gap checked by a second reviewer who searched the repository for it. Confirmed gaps only.

## What is ready

- **buyer:** bom.csv has 99 lines. About 35 of them name a maker's order code, with a datasheet link, a footprint and a dated price. All 429 footprints sit on the front side, so one stencil and one-sided assembly will do. The DF40C-60DS-0.4V(51) socket is named and matched to the module's DF40C-60DP plug (datasheet-log, SPEC 1.2), and its paste follows Hirose's 0.12 mm, 80 % note. The board size (191 x 121 mm), 4 layers and 1.6 mm thickness are stated, and the outline is drawn.
- **assembler:** All 429 parts sit on the front, so feature AA (factory assembly, parts on one side) holds. There is no back-side placement. The smallest passive is 0603. The DF40 footprint's paste is cut to Hirose's 80 % for a 0.12 mm stencil (HRS p21). The board prints the module outline, a marked J2 pin-1 corner, six "BRIDGE FOR DIFFERENTIAL" notes and "+" on all 12 cans and the battery pad. bom.py writes a 99-line CSV with references, footprints and order codes. BRINGUP stage 1 gives an unpowered ohms check for each part.
- **bring-up:** Stage 1 (meter, no power) can be done as written. All 429 parts are on the front, and R43 and R92 are 0603, so the stage-6 test resistors can be soldered on by hand. MOSFET gate leads (D2PAK) can be probed. The hazards, settings and equipment tables give a figure and a source on every row. The FPGA clears both trip latches once after reset (channel_core.v:276). tang25k.fs exists at 6,269,796 bytes. The host CLI has every subcommand BRINGUP uses (status, clear, torque --seconds, identify --current --save, limits --draw/--charge).
- **firmware-host:** build.py writes fpga/dual/build/tang25k.fs and checks timing, pins and the PLL. BRINGUP row 4.0b gives the J14 header pinout. host/motorctl documents the frames, IDs 0x100/0x110, the 1 Mbit/s nominal and 2 Mbit/s data rates, the 80.6 % sample point, units and the status bits. It is tested against the real can_regs2.v under Verilator. identify, save/load JSON, limits, and torque/speed/position work from the CLI on the simulated board, and stage 7 gives the identify command.
- **safety:** BRINGUP.md has a sourced hazards table (charge held, reverse battery, live plug-in, no brake resistor, fuse limits, driver reset settings, scope ground) and seven rules. The silkscreen has a 2.6 mm +/- at the battery pads and a + at each bulk can, and layoutcheck 4b checks both. REQUIRED_OFF_BOARD and FPGA_MUST are printed as OPEN by check.py. The stop line fails safe in hardware: an open wire or an unpowered cable means stop. It is worked through in circuit.py and simulated in sim/18. The README states MIT, no warranty, and that nothing has been built.
- **open-source:** The LICENSE file (MIT) is present. The borrowed VESC material keeps its own licence files, and the README's licence table covers it. Trampa's manual and the CTU core's non-commercial data are kept out of git, and so is docs/datasheets. Each datasheet is logged with a hash prefix and usually a source. When a tool is missing, the FPGA tests and build.py exit 2 and are reported as "NOT RUN", not as a pass. compare_module.py says where to fetch Sipeed's file. Verilator is looked up on PATH as a fallback.

## Gaps

### [buyer / blocks fabrication] No fabrication outputs and no fab spec: copper weight, finish, mask and via treatment are written nowhere a board maker would see them

No script or Makefile target makes Gerbers, drill files, the paste layer or a pick-and-place (position) file. Searching board/, tools/ and the Makefile for gerber, position file or centroid finds nothing. dual.kicad_pcb has no (stackup) section: the 2 oz outer / 1 oz inner choice lives only in layout.py's STACK dict and in LAYOUT.md, so KiCad's exports would carry the default copper. Nothing states the surface finish (no ENIG or HASL anywhere in the repo), the mask colour, the dielectric build, the thickness tolerance, or whether vias are tented, plugged or left open (the board file has tenting yes and plugging/filling no, with no note). The six M3 holes (3.2 mm) and the four module spacer holes (1.7 mm) are circles on Edge.Cuts, not drills. That works, but a fab note should say they are unplated routed holes.

- effort: Half a day: a kicad-cli export script (gerbers, drill, pos, paste) plus a fab-notes file. The finish choice is the owner's: ENIG suits the 0.4 mm DF40 and the QFNs, but that is a decision, not a datasheet figure.

### [buyer / blocks fabrication] Smallest features never compared with a maker's limits on this board; 0.15 mm is the most common track width, and 0.2 mm via-in-pad holes have no fill instruction

LAYOUT.md and layoutcheck.py:207 already leave 2 oz design rules OPEN; that is cited, not repeated. Two further points are not covered. (1) The channel board's check.py part 3 compares the board with docs/reference/fabricators/limits.json, but nothing in board/dual does, even at the 1 oz figures. (2) In the routed snapshot, 1567 of 2249 segments are 0.15 mm wide. LAYOUT.md says 0.15 mm is used only 'at the module's sockets'. Each DRV8353 footprint (U1, U22) also has 12 thermal vias with a 0.2 mm drill in 0.5 mm pads. That leaves a 0.15 mm ring, exactly PCBWay's minimum, and PCBWay and JLCPCB both say holes under or at 0.2 mm cost more (limits.json remarks). These vias are in the paste-printed thermal pad, and no plugging or tenting is specified.

- effort: 1 to 2 hours: point the channel board's part 3 at dual, read one maker's 2 oz page, and decide plugged or open for the thermal vias.

### [buyer / blocks assembly] No stencil specification, and no fiducials on the board

No stencil thickness is chosen; the footprints review, line 329, already says so (cited). What that review leaves out: the paste openings were drawn for different stencils. DF40 follows Hirose's 0.12 mm (footprints.py:55). The TI footprints use TI's 0.125 mm drawings (board/channel/landpatterns.md). The LM5164 opening falls between TI's 0.125 and 0.150 rows. The stencil order also needs a frame size and the export, and neither exists. Separately, the dual board has no fiducial marks (alignment dots an assembler's machine needs), on the current file or the routed snapshot. The channel board had three (board/channel/test_audit.py:113). A 0.4 mm-pitch, 60-pin socket and 0.5 mm QFNs are the parts that need them most.

- effort: An hour: choose 0.12 mm, check the TI openings against it, and add three fiducials in layout.py.

### [buyer / blocks ordering] The BOM column a buyer orders passives by is wrong for the 0.1 % trip resistors and the 1206 CAN end resistor

There are 10 parts per board at 0.1 %: R45/R94 '10k 0.1%', R46/R95 '23.7k 0.1%', R149/R150/R155/R156 '41.2k 0.1%' and R151/R157 '3.3k 0.1%'. They set the over-voltage trip level and its divider (circuit.py:342-343, 1240-1242). For all four lines, bom.csv's 'rating required' column says '1 %; 0.10 W 0603 thick film', and the price is a 1 % thick-film stand-in (LCSC C25804). A buyer ordering from that column gets 1 % parts and a trip level that is off. No temperature coefficient is given, and a 0.1 % part usually comes as thin film. That is a choice to state, not to assume. Line 50 (R104, 120 ohm) is the same kind of error: footprint R_1206, rating '0.25 W 1206', but 'part priced / to order' says '0603 thick-film resistor', priced as an 0603 10k.

- effort: 30 minutes in bom.py's rating and order-text function. Then choose a 0.1 % thin-film 0603 part with a stated temperature coefficient and log its datasheet.

### [buyer / blocks ordering] The mechanical and thermal parts the design depends on are not in the BOM: module spacers, mounting screws, the insulating pad

(1) The module sits on four '1.5 mm spacers' through 1.7 mm holes (layout.py:571, MODULE_HOLE 1.7; Hirose HRS p21 'avoid supporting the PCB only with the connectors'). No spacer, screw or nut is listed, and no size is given beyond the hole. (2) Six M3 mounting holes, with no screws or standoffs listed. (3) Every power-copper and MOSFET temperature figure assumes the board's back is pressed onto a frame through an insulating pad: sim/06_heat_path/run.py:61 PAD_THICK 0.5 mm, PAD_K 3.0 W/m/K, '[assumed, typical]'. LAYOUT.md 'Each rise assumes ... a soft pad'. No pad part is named. Neither its breakdown voltage (it insulates copper at up to 63 V on the bus and phase islands) nor the frame is specified.

- effort: 2 to 3 hours: read Sipeed's dimension drawing for the spacer and screw size, name an insulating pad that has a datasheet (thickness, W/m/K, kV), and add a mechanical section to bom.py.

### [buyer / blocks first-power] Mating connectors and cables are not listed: JST GH housings and crimps, motor and battery wire

The board carries 2 x BM05B-GHS-TBT (CAN) and 2 x BM10B-GHS-TBT (encoder) headers. The plug housings, crimp contacts, crimp tool and cable that mate with them are in no list. jst_gh.pdf is already in docs/datasheets, so the part numbers can be read from it. The eight wire pads take 6 mm² wire through a 4.4 mm hole (footprint SolderWire-6sqmm). The BOM says 'nothing to buy', and no wire type or length is given. Bring-up stage 3 needs a CAN cable carrying 5 V and the stop wire (BRINGUP.md Equipment). The battery plug and switch, pre-charge, and second fuse are off the board and already OPEN (circuit.py OPEN 10 and 14, REQUIRED_OFF_BOARD): cited, not repeated.

- effort: An hour: read jst_gh.pdf for the 5- and 10-position housings and the contact for the chosen wire gauge, and add a 'to make the cables' section.

### [assembler / blocks fabrication] No script writes Gerbers, drill, pick-and-place or an assembly drawing

Nothing produces the files a board maker or assembler needs: Gerbers with a job file, NC drill, a component position file (pick-and-place), an IPC netlist, an assembly drawing from F.Fab, or a fab drawing with notes. Nothing checks the rotation convention of the project's own footprints (the channel: and dual: libraries) against the assembler's. Assemblers usually ask for rotations to be corrected.

- effort: Small, about half a day. Write board/dual/fab.py around kicad-cli pcb export gerbers/drill/pos/pdf. Have it check, in make check, that the position file lists 413 placements and that every copper layer is present.

### [assembler / blocks fabrication] Vias inside solder pads: the board file does not ask for fill or cap

The fabrication setting the via-in-pad layout depends on. layout.py uses thermal_vias_filled, which puts solder paste over open 0.3 mm vias, but the board's own setup says no fill, no cap and no plug. Nothing tells the maker to fill and cap (IPC-4761 type VII). Decision 28, filled or gaps, is written for the channel board and still reads AWAITS THE OWNER.

- effort: Small to write down, a decision for the owner. Set filling/capping in the setup and put it in the fab notes, or switch to --vias=gaps. Decision 28 records extra cost at JLCPCB for 4 layers; the price was not read.

### [assembler / blocks ordering] No fabrication spec: stack-up, finish, board flatness, 2 oz at 0.4 mm pitch

Four things a board order needs are not given:
- The stack-up is not in the board file. 2 oz outer and 1 oz inner exist only as prose in LAYOUT.md.
- No surface finish is chosen (ENIG or HASL). This matters for the 0.4 mm DF40 and the 0.5 mm QFNs.
- No bow and twist limit, though Hirose asks at most 0.02 mm at the connector's centre.
- No check that the DF40 land can be etched in 70 um copper: pads 0.2 mm wide, 0.2 mm apart, on F.Cu.

- effort: Small. Write the stack-up into layout.py, then a fab-notes block or file. Read one maker's 2 oz width and space rule and bow-and-twist figure.

### [assembler / blocks assembly] No reflow profile, though the parts' limits conflict and the board is heavy

A stated reflow profile and how to measure it. The DF40 allows a peak of 250 C, at most 60 s above 220 C, and at most 2 cycles; it should be reflowed in nitrogen and not cleaned. The G16 cans appear to allow 1 cycle only, need at least 230 C for 30 s and at least 217 C for 40 s, measured on the case top. On the same side sit 12 D2PAKs on 2 oz copper with 90 filled vias each, and the fuse. Every one of the 66 copper zones joins pads solid, with no thermal relief, including 9 GND pours on F.Cu and the In1 plane under 0603 ground pads. That means a large temperature spread across the board, and 0603 parts may tombstone (one end lifts off its pad). Nothing says the board must be reflowed once only, or that a can may not go through a second reflow for rework.

- effort: Medium. Write ASSEMBLY.md with the profile window (peak 245 to 250 C), the stencil (0.12 mm), a thermocouple on a can top and one near the DF40, and a one-pass rule. Decide on thermal relief for small-part pads on the GND pours.

### [assembler / blocks assembly] No fiducials, no panel or rails, parts 1.1 mm from the edge

The board has no global fiducials and no local ones by the 0.4 mm DF40 sockets or the 0.5 mm QFNs (fiducials are the copper marks a pick-and-place machine aligns to). There are no break-off rails and no panel. Parts sit closer to the edge than conveyors usually allow, and the assembler's edge rule was never read.

- effort: Small. Have layout.py add three global fiducials and two by J12/J13, or define rails. Read one assembler's edge-clearance rule.

### [assembler / blocks ordering] Feature F (within two assemblers' limits, checked on every run) is not checked on this board

No comparison of the dual board against docs/reference/fabricators/limits.json. features.md marks F as wanted, but its only evidence is the VESC copy.

- effort: Small. Port step 1e of sim/baseline_vesc6/run.py into layoutcheck.py, with a planted failure.

### [assembler / blocks assembly] Module spacers and screws are not chosen and not in the BOM

The four 1.5 mm spacers for the module's 1.7 mm holes, and their screws or fixing: part, thread and material. The module's hole pads are its ground, so metal or nylon matters. Hirose says not to hold the PCB by the connectors alone.

- effort: Small. Choose the parts, add a BOM line, and add the datasheet to the log.

### [assembler / blocks assembly] No hand-solder steps for wire pads, through-hole parts and jumpers

Nothing describes the steps done after reflow: what is fitted by hand, in what order, and with what tools. That covers the 8 wire pads (4.4 mm drill, 7 mm pad, joined solid to 2 oz pours and the inner planes), the iron power and preheat needed, the THT headers J9 (CAN END) and J14 (JTAG), and solder jumpers JP1 to JP6 (bridge or leave open, per encoder). The BOM has no column saying fitted by the assembler, fitted by hand, or not fitted. BRINGUP stage 2 connects the supply to bare pads without saying how.

- effort: Small to medium. Add a section to ASSEMBLY.md and a 'fit' column in bom.py.

### [assembler / blocks first-power] No test points; several probe nets are reachable only at fine-pitch pins

Test pads for the nets BRINGUP probes. BRINGUP lists the lack of test points as a blocker; these are the nets behind it:
- M1_TRIP: only U20.5 (SSOP-8, 0.65 mm pitch) and J13.20 (DF40, 0.4 mm, under the module once fitted).
- M1_ENC_A, B and Z (row 3.12): only J13 pins 7, 9 and 11 (0.4 mm) or U48 (TSSOP-16).
- STOP_ISO and FAR_LOST (rows 3.1 to 3.4): only U55 (SOT-23-5) and U45 (SOIC-16W).
- WDT_OK (row 4.5, on a scope): only U44.1 and U43.5.
Stage 3 rows name nets, not pads.

- effort: Small to medium. Add about 15 test pads (TP footprints) in circuit.py and layout.py, an owner decision. Then name a pad in every BRINGUP row.

### [assembler / blocks first-power] Parts BRINGUP names have no printed designator, and there is no assembly drawing

A way to find on the board the parts BRINGUP tells you to probe:
- 42 reference designators are hidden on the silkscreen, including R35 (row 2.8), R46 and R95 (the over-voltage references), U20 and U41 (the trip latches in the hazards table), R102 (row 1.14), and R149 to R151 and R155 to R156 (the dividers in the hazards table).
- The motor pads print only J1 to J6. 'MOTOR 1 A' and the rest are on F.Fab, which is not printed.
There is no assembly drawing to look these up in.

- effort: Small. Plot F.Fab with values to a PDF (assembly drawing) in fab.py. Print phase names beside the motor pads.

### [bring-up / blocks first-power] Key signals can only be probed on fine-pitch pins, and 40 parts have no printed name

Most BRINGUP rows name a net, not a pad: 1.2-1.5, 1.9 (17 lines), 2.2-2.7, 2.10-2.13, 3.1-3.11, 4.4-4.5, 5.2-5.3, 5.11 and 6.2's TRIP. Several key nets only reach fine-pitch pins. M1_TRIP appears only on U20 (SSOP-8 DCT, 0.65 mm pitch) and on the 0.4 mm DF40 socket J13. WDT_OK appears only on U43 and U44. STOP_ISO and FAR_LOST appear only on U45 and U55 (SOT-23-5). Row 1.9's 17 lines are named at 'the module', which in practice means the 0.4 mm socket. label_parts left 40 references unprinted. Several of them are parts BRINGUP tells the owner to probe: R35, R102, R135, R138, R149-151, R155-156, U17, U20, U41. No table maps net to pad, and the test-point proposal that BRINGUP's blocked table points to ('this work's report') is not in the repo.

- effort: About 2 h: have bringup_check.py write a 'where to probe' table (net -> nearest 0603 pad or larger, with its reference) from dual.kicad_pcb. About 0.5 day plus a layout re-run: add about 20 TestPoint pads in circuit.py (TRIP x2, TRIP_OK x2, RUN, SYS_OK, WDT_OK, STOP_ISO, FAR_LOST, the three rails, OV_SENSE x2, DVDD and VGLS x2, GND loops near each bridge), as the channel board has.

### [bring-up / blocks first-power] No way to isolate a rail or measure its current; first switch-on powers everything at once

circuit.py has no 0-ohm link, solder jumper or ferrite in series with any rail. There is no break between +12V and U52's input, +5V and U53, +5V and the module, or +5V and the encoder switches. So: (a) a low reading in rows 1.2-1.4 cannot be traced to one load without lifting parts; (b) the first OPEN item ('the module's current ... to be measured') cannot be measured. Row 4.2 can only infer it from the bus current with an assumed 72 % efficiency; (c) a regulator fault already present at assembly reaches every part downstream at the first 24 V switch-on, before any row is read. The FMEA lists those faults as H1 and H17 (shorted R133, open R135, and others). BRINGUP has no step that raises one rail at a time, and none that starts at a reduced bus voltage.

- effort: About 0.5 day: add 0-ohm 0805/1206 links (or solder jumpers fitted closed) at the four rail branches, re-run the layout, and add stage-2 rows that close them one at a time with a current reading at each. Or, with no board change: a stage-2a step that lets the owner feed +5V and +3V3 from a bench supply through a lifted link.

### [bring-up / blocks use] bringup_check.py fails today, and nothing in make check runs it

The script that is supposed to keep BRINGUP's numbers in step with the design exits 'SOMETHING FAILED'. The sentence it reads from sim/18_can/README.md is gone, so row 3.7's RUN delay becomes NaN. The 'stage3b' and 'blocked' tables differ from the design. Row 2.12 still says 'circuit.py names no thermistor part', but circuit.py:267 and BOM.md:153 name TDK B57330V2103F260 (10 k, B25/50 3380 K), so a band and a temperature table can now be given. The blocked row still says the host README is not written, but host/README.md exists. Neither the Makefile nor board/dual/check.py calls bringup_check.py, so make check passes while BRINGUP is stale.

- effort: About 1 h: fix the sim/18 pattern, make 2.12 compute the NTC curve from the B57330 datasheet, re-run --write, and add the script to the Makefile.

### [bring-up / blocks first-motor] A two-channel scope cannot take rows 2.7, 5.8 and 6.6/6.8 as written, and there is no low-inductance ground at the bridge

The equipment table asks for 'two channels'. Row 2.7 needs four traces at once (bus, 12 V, 5 V, 3.3 V). Row 5.8 needs three: high-gate minus pad, which is two probes, plus the low gate. Row 6.6 needs the current probe plus a gate or TRIP. Row 6.8 adds the drain. Row 6.8 measures the board's stray inductance, which sets the stage-8 current ceiling. At 12 ns edges it needs a probe ground spring at the low-side MOSFET's source. No ground pad or test point exists near any MOSFET, and the mounting holes are unplated with copper kept back. A clip lead adds ringing of its own, so the volts-per-ampere figure carried to stage 8 would be overstated, or understated where the ringing cancels. BRINGUP does not say whether repeated two-channel captures are acceptable for 2.7. Each repeat needs a discharge of 85 s or more.

- effort: About 1 h of document work: ask for a 4-channel scope or a differential probe, or rewrite 2.7, 5.8 and 6.6 as repeated two-channel captures with the trigger named. About 0.5 day of layout: a GND pad or ground-spring point beside each bridge's low-side source.

### [bring-up / blocks first-power] No step or wiring for the cable side's 5 V, the CAN harness, termination or adapter set-up in stages 4-8

Supply 2 is the cable-side 5 V in stage 3 and the 14 A source in stage 6. Between the twelve static trip tests (6.2/6.3 on six pads), `clear` (6.4) needs the cable side powered and CAN working at the same moment. BRINGUP never says where the cable's 5 V comes from from stage 4 on. The fixture is not specified: the mating JST GH 5-pin plug (housing, contacts, crimp tool or a made-up lead), the stop-wire switch, and which adapter pins carry CANH and CANL. No stage fits the CAN END link or says whether the adapter terminates its end. Only row 1.13 mentions the jumper. The adapter's SocketCAN bit-rate set-up (nominal 1 Mbit/s at 81 %, data 2 Mbit/s at 72 %, from can_fd.v:30-31) is written nowhere. host/README.md:203-205 says the `ip link` command 'is not written here because it was not tried'.

- effort: About 2 h: a 'bench CAN lead' section (pinout table, stop switch, 5 V source, termination at both ends, the ip link line with both bit rates), plus a third small supply or the adapter's 5 V named in the equipment table.

### [bring-up / blocks first-motor] Stage 7 needs an encoder that no step connects and no table lists

Identification reports pole pairs, sensor direction and sensor offset, and the registers count 8192 per turn. So stage 7, and anything faster than holding a fixed angle, needs an encoder on the 10-pin JST GH port. The equipment table has no encoder and no GH 10-pin harness. No stage plugs an encoder in, chooses or checks the end-resistor jumper fit for it (open as delivered, OPEN item), or checks its 5 V and A/B/Z levels powered. 'What this whole document does not cover' then excludes 'the encoder ports with an encoder plugged in'. Row 6.5 ('the rotor swings to one place and holds') does not say whether the encoder is fitted by then.

- effort: About 2 h: a stage 6b covering the encoder part to use, the harness pinout, the jumper choice, and rows for its 5 V, A/B/Z levels and the count direction turned by hand (host `status` position).

### [bring-up / blocks first-motor] Nothing protects bench supply 1 from back-feed up to 63.1 V

The hazards table says a motor slowing or turned by hand can push the bus to 58.2-63.1 V, and that it stays there. Bench supply 1 is connected directly across that bus in stages 2-7. The equipment row asks only for '24 V at 1.5 A'. Nothing is asked about the supply surviving 63.1 V forced onto its output terminals. No series blocking diode, and no bleed resistor across the supply side of one, is in the fixture list. Stage 7 says to watch the supply's display rise, which means the supply is already exposed by the time the owner sees it.

- effort: About 30 min: add a series Schottky (rated over 63.1 V and 1.5 A, chosen and logged from its datasheet) plus a bleed resistor to the equipment table, or require a supply rated for reverse voltage on its output; note the diode drop in the settings table.

### [bring-up / blocks first-motor] The link-loss stop is never tested at the bench

Stages 5-8 run the bridges from a laptop. The protection against a stalled host is the board's 10 ms heartbeat timeout (status bit 4, fault_link). host/README.md:141-148 describes `selftest --powered`, which checks exactly this, as 'a bring-up sequence for a new board'. BRINGUP never runs selftest and has no row that stops the heartbeat while the bridge runs (no motor, then motor) and checks that ENABLE falls and fault_link is set. README:210-216 notes a desktop OS can stall the thread past 10 ms, so a nuisance stop is also possible and has no row.

- effort: About 30 min: add rows 5.12 (`selftest --powered`, expected output) and 6.9 (kill the host during `torque 4`: ENABLE low within 10 ms plus the ramp, status fault_link).

### [bring-up / blocks use] Stage 8's cooling fixture and temperature measurement are not in the equipment list

Stage 8 says to 'watch the MOSFETs' temperature', and row 8.9 depends on 'the frame at 50 °C'. The equipment table lists no frame or heatsink. It lists no insulating thermal pad either: lesson 06 assumes 0.5 mm at 3 W/m/K with no part named, and it must insulate, because the phase copper on the back is at bus voltage. There is no fastening, and no thermocouple or IR thermometer. The board's own TEMP_FET reading has no conversion table, and the FPGA does not read it (OPEN). The frame temperature figure itself is already raised as lessons-dual owner-decision-5. The fixture and the measuring tool are not.

- effort: About 1 h: equipment rows for the frame, a named insulating pad (logged from its datasheet), a K-type thermocouple on a MOSFET tab, and a TEMP_FET-to-°C table generated from the B57330 curve.

### [bring-up / blocks first-power] The bench hardware list is missing figures and parts

(a) Supply current display resolution is not given, but rows 2.1 (46 mA cut-off), 3.5 (19.3 mA) and 4.2 (77 mA rise) need about 1 mA. (b) No fine-pitch probe tips or micro-grabbers are listed, though SSOP-8 and SOT-23 pins are the only access to TRIP, WDT_OK, STOP_ISO and FAR_LOST. (c) The discharge resistor's rating is 'no reference'. The figures are already in the table: 63.1 V into 100 ohm is about 40 W peak and 2.50 J at most, so a 5 W wirewound or larger would do, but no number is given. (d) The supply leads: J15 and J16 and the motor pads are 6 mm² solder-wire holes (3.5 mm drill). Stage 2 needs a lead soldered in, and an iron able to do it. The battery plug is not chosen (OPEN).

- effort: About 30 min of edits to the equipment table in bringup_check.py.

### [firmware-host / blocks open-source-release] The FPGA toolchain cannot be rebuilt by anyone else

build.py and make check need nextpnr-himbaechel and apicula under ~/.local/opt/fpga-tools, and yosys and abc unpacked under ~/.local/opt/arch-*. build.py also sets LD_LIBRARY_PATH to ~/.local/opt/arch-build/usr/lib, which holds Arch packages such as boost, cmake and eigen, unpacked and not installed. No file records how nextpnr was configured and built (the checkout is at tag nextpnr-0.11.1, HEAD 62e659e), which cmake options were used, or how apycula 0.36 got into the venv. Neither nextpnr nor apycula is in Arch's archive. The top-level README's tool table leaves out yosys, nextpnr, apicula, Verilator and python-can. Anyone else gets 'NOT RUN', and make check fails for them.

- effort: 1 to 2 h: a tools/fpga-toolchain.sh or a README section giving each source URL, tag or commit, cmake flags and pip line, plus rows in the stack table

### [firmware-host / blocks first-motor] CAN adapter setup is not written: interface command, ISO CAN FD requirement, python-can

No document gives the SocketCAN bring-up command: an `ip link set can0 ... bitrate 1000000 ... dbitrate 2000000 ... fd on` line with the sample point. host/README admits this was 'not written here because it was not tried'. The BRINGUP equipment row does not say the adapter must do ISO CAN FD: can_fd.v accepts no classic CAN frames and waits for bus idle when it sees one. python-can is not installed; Arch extra has 4.6.1. Stage 4 has no step that powers supply 2, plugs in the adapter and brings up can0 before rows 4.6 and 4.7 need them. BRINGUP line 58 still says the host README 'is not written'; host/README.md now exists, so that row is out of date. Bus-off with no recovery is already in fmea-2026-12-10 (table row near line 2307), so a wrongly set adapter can leave the board deaf until it is reloaded.

- effort: About 1 h of documentation; the first run on a real adapter is the actual test

### [firmware-host / blocks first-motor] The host's self-test cannot pass at the bring-up procedure's bench voltage

Channel.self_test() checks that the bus reads 36 to 60 V. The CLI's `selftest` passes no other range and has no option to change it. BRINGUP runs stages 2 to 7 at 24 V, so `selftest` and `selftest --powered` (described as 'the bring-up sequence' for a new board) fail at the bus-voltage step every time on the bench. BRINGUP never calls selftest, so the powered heartbeat-loss check it contains is used in no stage.

- effort: Small: a --bus-volts option or a range taken from the bench setting, a test case, and a stage 4 or 5 row that runs it

### [firmware-host / blocks use] No values or method for the speed and position loop gains

g1 and g2 reset to 0 (can_regs2.v line 88). identify sets only the current loop's kp, ki and kff. The CLI's speed and position commands keep the board's gains unless --g1/--g2 are given, so after a power-up they run with zero gains. No document says what values to give or how to work them out from a motor and its load. Lesson 14 used about 2470 and 1976 for an assumed rotor inertia, and inertia is not identified. The integral rounding problem is already listed as audit #26.

- effort: Half a day: a rule worked from identify's figures plus an inertia (measured or entered), a hand calculation against lesson 14, then a stage 8 row

### [firmware-host / blocks use] No procedure for each power-up in normal use: nothing is stored on the board

Every register resets at power-up: pole pairs 7, sensor offset 0, kp = ki = 0, regen limit 0 (meaning no limit), winding limit 70 A. The board keeps no motor figures. Each power-up therefore needs clear, `load motor.json`, then limits, before enable. BRINGUP covers only the first board, and no user or operating document says this. enable() does not refuse a channel that holds no loaded or identified figures. The FMEA fixes point to 'the manual', and none exists.

- effort: A one-page operating note, perhaps with a CLI `start FILE` command that runs clear, load, limits and a status check; about 2 h with tests on the simulated board

### [firmware-host / blocks first-motor] The motor's encoder must give 8192 counts per turn, and no equipment row says so

The angle, speed and position sums, and identify's pole-pair count, all assume 8192 counts per turn. That number is fixed in the RTL (motion.v CPR, channel_core.v line 134) and in the host (registers.CPR), and the RTL calls it a placeholder. The BRINGUP equipment row for the motor names no encoder. A motor with any other encoder gives wrong pole pairs and rpm, and no single place lets it be changed: it takes RTL parameters, the host constant and a rebuild. The encoder not being chosen is already audit-2026-12-10.md items on quad_enc.v (around lines 251 and 1117); this item is the missing requirement and the missing way to change it.

- effort: Now: one equipment row (10 min). Later: counts per turn as a register or build parameter, with the host reading it back

### [firmware-host / blocks open-source-release] Host claims are not covered by make check, and host/ is not in git

host/README claims 204 checks across five tests, including 37 against the real Verilog, but `make check` runs none of them. CLAUDE.md requires every claim to be rerunnable with make check. The README leaves adding them to the owner. test_verilog.py needs Verilator, which is only unpacked under ~/.local/opt/arch-verilator. git status shows host/ untracked as a whole.

- effort: One Makefile line (owner's decision) and a commit; about 1.5 min added to make check

### [safety / blocks open-source-release] No user-facing hazard statement: top README ignores the two-channel board, and system-map says it has reverse protection

There is no board/dual/README.md. The top README.md never names the two-channel board. It sends readers to board/channel as 'the first prototype' and says of features.md 'Nothing is designed yet'. docs/system-map.md section 5, linked from the README as 'how the pieces fit together', says the DC bus 'brings power in through a fuse and reverse-polarity protection'. On this board that is false and dangerous. The hazards are written in only two places: the safety table of BRINGUP.md (a one-time bench procedure for the first board) and comments in circuit.py. A builder who opens the repository sees nothing about: a reversed battery destroying the board; the bus staying live with no switch; up to 111 s to discharge; no brake resistor, so a bench supply cannot absorb braking; the required 1206 A battery fuse and pre-charge; the charge limit (register 31) defaulting to no limit; the 54 A wire and about 35 A bulk-capacitor limits.

- effort: About 2 hours. Add a 'Before you power it' box to README.md and a board/dual/README.md, ideally generated from REQUIRED_OFF_BOARD, FPGA_MUST and the hazards table, so check.py fails if they drift. Correct system-map section 5.

### [safety / blocks fabrication] Silkscreen carries no voltage, hazard or connection text beyond +/-

layout.py prints only: '+' and '-' at the battery pads, a '+' per bulk can, 'BRIDGE FOR DIFFERENTIAL', 'J2 PIN 1', 'MODULE' and the socket names. Missing:
- the voltage range or maximum (bus parts are 80 V; the over-voltage trip is 58.2 to 63.1 V; a full pack is 50.4 V);
- 'NO REVERSE POLARITY PROTECTION';
- a warning that the capacitors stay charged (up to 111 s to under 1 V; no bleeder);
- names on the six motor pads. Their 'MOTOR n A/B/C' values sit on F.Fab, which is not printed, so the six pads read only as J-numbers. A motor wired to the other channel's pads while its encoder sits in its own port is not detected (audit 27).
- pin names on the CAN connectors, above all pin 5 = STOP, which must be at the cable's 5 V to run;
- what the 'CAN END' jumper does;
- which encoder port belongs to which motor;
- board name, revision and licence.
layoutcheck part 4b checks only the +/- and 'BRIDGE FOR DIFFERENTIAL'. The JTAG pin names and the 'header ground is battery negative' note are already in footprints-2026-12-10.md (the JTAG header items) and are not repeated here.

- effort: Small: a dozen text() calls in layout.py, and one layoutcheck row for each safety text (CLAUDE.md asks for a planted-violation test for each new rule). Board area near the edge connectors is the cost.

### [safety / blocks use] What a stop does is not stated for the user, and 'coast' is still unconfirmed

A stop (wire low, cable pulled, watchdog) puts both drivers to sleep, and the motors coast with no braking. The owner has never confirmed this. decisions.md 36 b is 'for the owner to confirm', features.md line 139 says so too, and it is not in circuit.py's OPEN list, so check.py never prints it. Nothing a user reads says four things:
- the stop does not remove power: the bus and logic stay live, there is no switch, and the capacitors stay charged;
- a loaded joint or vehicle is not held;
- how long lesson 15's motor takes to coast down from speed (no figure is given);
- which to use as an emergency stop, the stop wire or the battery isolator. FMEA H37 and the battery-entry table cover opening the isolator while motoring; the user-facing choice is not written.

- effort: An owner decision, then one paragraph and one hand figure (coast-down time from the motor's inertia and friction, stated as an assumption). Add an OPEN entry until it is decided.

### [safety / blocks assembly] The insulating pad between the board's back and the metal frame is not specified

The board is meant to bolt to the robot's metal frame (features.md row AE). Phase copper on the back carries 76 A at switching bus potential (LAYOUT.md: 'phase: MOSFETs to shunt (back)'). Every heat figure assumes a 'soft insulating pad' of 0.5 mm at 3 W/m·K, 'assumed, typical, no datasheet'. No part, breakdown voltage, thickness tolerance or screw-burr rule is given. It is not in BOM.md, REQUIRED_OFF_BOARD or features.md. Nothing says whether the frame may be joined to GND, or what happens if it is at another potential. A pad left out or punctured shorts a phase or the bus to the frame. Solder mask is not counted as insulation anywhere.

- effort: About 2 hours. Choose a pad and read its datasheet for breakdown voltage and thermal resistance. Add it to REQUIRED_OFF_BOARD (or LOOSE_PARTS in the BOM), rerun the heat sums with its real figure, and state whether the frame is GND.

### [safety / blocks first-power] No sign the bus is live or charged, and the discharge tool has no rating

With no switch and no bleeder, nothing on the board shows that the bus is live or still charged (no LED or other indicator; `grep LED circuit.py` finds none). The dividers alone take 85 to 111 s to bring it under 1 V. The only answer is BRINGUP rule 1: measure, then use a 100 Ω discharge resistor. That resistor's rating is left as 'no reference, a bench tool'. From the table's own figures it must take 63.1²/100 = 39.8 W at the first instant and 2.50 J in total; that number is not given. A bus-live LED would also act as a bleeder. It is a feature for the owner to decide, with a cost in parts and standing current.

- effort: Minutes for the resistor rating, which bringup_check.py can compute. An LED plus resistor on VBUS is about an hour and two parts, if the owner wants it.

### [safety / blocks first-power] The safety table's generator is not in make check, and it fails today

BRINGUP.md's hazards, equipment and settings tables are written by board/dual/bringup_check.py, but the Makefile never runs it, and dual/check.py does not call it. So the safety numbers can drift from circuit.py while make check passes, against CLAUDE.md's 'every claim has a check that can be rerun with make check'. Run now, it fails: 'sim/18_can/README.md: the sentence this script reads is gone ... The figure is taken as NaN', and 'BRINGUP.md holds the 14 tables as the design gives them' fails. The hazards table already admits one drift: lesson 12 still says 51 s.

- effort: One Makefile line, plus fixing the sim/18 pattern (BRINGUP.md may still be being written).

### [safety / blocks first-motor] Isolator switch and keyed plug: required in decisions but absent from REQUIRED_OFF_BOARD, with no ratings

decisions.md 39 b and d make two parts part of the safety case. A battery isolator on the lead is the only way to switch the board off. A keyed plug is 'the only protection' against a reversed battery. REQUIRED_OFF_BOARD lists only the battery fuse and pre-charge, so check.py part 13 never names these two as requirements. No figure is given anywhere for: the switch's DC voltage rating (63.1 V or more), its continuous current (95 A for two channels, against the 83 A fuse), or its DC breaking current; or the plug's current and keying. OPEN says only 'not chosen'. Pre-charge gaps (H38) and 'an isolator the host can open' (fmea H37 b) are already raised and are not repeated here.

- effort: About an hour: add two REQUIRED_OFF_BOARD entries, each with its figures taken from ENTRY and the fuse, so check.py prints them.

### [open-source / blocks open-source-release] Top-level README describes the project as it was before the two-channel board

A README that says what the project is now and how far it has got. That means the two-channel board (schematic done, layout under way and failing its checks), the FPGA design on the Tang Primer 25K, host/, BOM and BRINGUP. It should list all the lessons and say how long make check takes. Today an outsider is sent to board/channel as 'the first prototype' and told 'Nothing is designed yet'.

- effort: 1-2 hours of writing

### [open-source / blocks open-source-release] KiCad library content inside the new board has no recorded licence or source

A row in the README licence table (and in docs/reference) for KiCad's own symbol and footprint libraries. Their content is copied into the board files and into the project's own symbols. The library version and its licence need recording. The licence could not be read on this machine: there is no licence file under /usr/share/kicad or /usr/share/licenses/kicad-library. So it is unverified, and it must not be stated from memory.

- effort: 1 hour (read the library's licence at its source, then add the row)

### [open-source / blocks open-source-release] The FPGA toolchain exists only on this machine, and make check fails without it

A script or written recipe in the repo that rebuilds the toolchain. For nextpnr: the source tag or commit and the cmake options. For apicula 0.36: where it came from and how it was installed. For yosys, abc and Verilator: the exact Arch package versions, and how they were unpacked into ~/.local/opt/arch-*. The library path setup should be explained too. There is also no check that the versions found are the ones the recorded timing and fit figures came from. Without the hand-built nextpnr, the Makefile turns build.py's exit 2 into a FAIL, so a fresh clone cannot pass make check.

- effort: half a day: write tools/fpga-toolchain/setup.sh (or a README) with pinned versions and hashes, plus a version check in build.py

### [open-source / blocks open-source-release] No complete list of what make check needs

One list (README stack table or a requirements file) of every tool and module make check needs, with versions. The table at README lines 33-42 leaves out yosys and abc, Verilator, nextpnr-himbaechel, apicula, KiCad's separate symbol and footprint library package, and the pcbnew Python module. The scripts also assume KiCad's libraries sit at /usr/share/kicad and do not say so.

- effort: 1 hour

### [open-source / blocks open-source-release] No single list or fetch script for the datasheets, and checks are silently skipped without them

A machine-readable list: for every file in docs/datasheets, its URL, revision and full SHA-256. Ideally also a script that fetches each file and verifies its hash. make check should also say at the end that checks were skipped for missing documents. Today an outsider must piece together 56 files from prose tables in an 1,700-line log. Some entries have no URL or revision, and the hashes are cut to 16 hex digits.

- effort: 2-4 hours (list, plus a fetch-and-verify script)

### [open-source / blocks open-source-release] Three existing checks are not run by make check

Makefile entries, or a stated reason for leaving each out, for: host/tests/run_all.py, fpga/dual/formal/tang25k-gating/run.sh and board/dual/bringup_check.py. CLAUDE.md says every claim has a check that can be rerun with make check. host/README.md and BRINGUP.md present these as the checks behind their claims.

- effort: 30 minutes

### [open-source / blocks open-source-release] 2.1 GB of agent worktrees are not ignored, and the working-tree Makefile depends on untracked files

A .gitignore entry for .claude/ (or at least .claude/worktrees/). The files the Makefile now needs must also be committed: fpga/dual/tests, sim/*/dual.py, board/dual/bom.py, sim/23_thermal_dual and the board/dual layout files. Otherwise a clone of the commit fails make check, or a careless 'git add -A' publishes nine copies of the repo.

- effort: 15 minutes, at commit time

