# @HOLD@

**Keep this controller on hold.** This package describes the dual high-power design at board SHA-256 `@BOARD@`. The design has no verified continuous current, boost duration, switching limit or unpowered load-holding capability. No fabrication, purchases, external distribution, assembly, programming or powered work.

## Check the stack and exposed copper before any release

The board measures 294 × 242 mm. Coordinates start at its upper left when viewed from the component side. The profile is rectangular. Six 35 µm copper layers alternate with 0.10 / 0.40 / 0.39 / 0.40 / 0.10 mm of FR-4 laminate. This adds to 1.60 mm before coatings. The project models electroless nickel and immersion gold finish. Thickness, plating, etch tolerance, dielectric properties, surface finish, panelization and flatness need process confirmation.

| Item | Drawing input or assumption | Still open |
|---|---|---|
| Lines and spacing | Minimum 0.15 mm each, copper to board edge 0.50 mm | Check final copper after etch |
| Plated vias | 0.45 mm minimum diameter, 0.20 mm minimum hole, 0.125 mm minimum annular width | Confirm drill tolerance, registration and finished wall thickness. The current model uses 25 µm walls |
| Hole clearance | 0.25 mm to copper and 0.35 mm between holes in the rule set | Check the finished process and exceptions against the job |
| Solder mask | 0.025 mm global expansion, 0.075 mm minimum web, local exceptions and tented vias on both sides | Retain actual apertures. Confirm registration and solder loss near vias |
| Ethernet pairs | 100 Ω differential design target | Check actual dielectric and conductor cross section, launches and reference gaps |
| Single-ended clock | 50 Ω design target | Compare transitions, source termination and coupling to sensor lines |

The layer order runs from F.Cu through In1.Cu, In2.Cu, In3.Cu and In4.Cu to B.Cu. Check `verification/stack-mm.csv`, the job file and all six copper images together. Mask, paste and legends are separate. Some back layers may contain no features. Keep empty layers identifiable. Drill maps and the mechanical drawing supplement the plated and unplated machine files. Do not mirror the submitted data or apply a second origin shift.

## Match parts to the front assembly

- The component bill lists 145 full order codes across 1,131 locations. **Fit 1,130 and omit R2304.** R2304 is an optional 120 Ω CAN termination. It has pads but no paste. The 14 wire connections, 12 test lands and 20 mechanical holes require no component order. External items including the field-programmable gate array module, external resistors, safety system, cables, mounting hardware and cooling hardware are separate.
- The earlier 1,149 electrical references all remain. The 3.3 V regulator change added eight positions (C910, C911, R906–R910 and U903) and changed the order codes at C907–C909, L902, R903, R904 and U902. Use the present component list. The earlier 148 identifiers included two codes for board features. The current drawing has 145 order codes and those same two feature codes.
- The two KiCad placement files include 1,131 and 1,130 component positions. Use `RevB-H-fitted.csv` for the intended population and `RevB-H-all.csv` for review. These include the Ethernet jack, which has through-hole contacts. Its assembly process differs from the surface parts. The placement origin can differ from the body centre.
- Find the smallest labels in the larger key beside each assembly cell. Red dots show pad 1 on 230 parts. A pale neighboring part can repeat on a second sheet. Use the assigned sheet in `drawings/index.csv` to count parts. Confirm the device marking against its top view before accepting orientation.
- In the drawing index and `placement.csv`, X increases right and Y down. KiCad position exports use negative Y below the origin. Rotations are KiCad angles viewed from the top. Confirm the translation from each tape pocket and nozzle rotation to actual pin 1. Do not treat the assembly drawing as a stencil.
- Confirm placement and stencil accuracy against the narrowest leads. With 50 µm movement, 0.5° rotation and 30 µm stencil shift, the lead projection on U2401 pin 5 can miss the reset print by 17 µm. Verify U2402 signal contacts separately. The improved alignment trial assumes 20 µm body movement and 15 µm stencil shift.
- Check lead overhang onto adjacent signals as well as contact on the intended pad. Compare U2401 pins 6 and 5, the U2402 ground contacts and pins 6 and 5 on U103 through U603. Check the center contacts on U1910 and U2010 against their supply pins. The 20 µm placement trial is a design comparison. No process has been approved.
- Check U2401 corner placement, U2402 ground construction and both J2501/J2502 socket orientations against the exact packages. A 100 µm uniform stencil has almost no modeled margin at the four U2401 corner openings. The large thermal contacts also need a solder volume and voiding study. No stencil process has been approved.
- The PG-HSOF-8-1 switch has recessed tips. Align its full span to the placement reference. The plastic center differs by 0.05 mm in the reference solid. Resolve the actual machine datum before loading. Confirm the supplied socket drawing for J2501 and J2502. Use 1.65 mm for the unmated envelope. Check pin 52 of J2501 for wetting even if it touches copper.
- Use `gate-inspection.csv` for the 36 turn-on, turn-off and gate-capacitor sites. An incorrect 3.3 nF gate capacitor or open turn-off path can damage a transistor. Check feeder identity, solder and value separately. Check all 16 transistor drain contacts, shunt sense connections, bulk capacitor polarity, diode markings, exposed pads and intentionally unused pins.
- Maintain an insulated thermal path under both motor stages. The rear copper can carry battery voltage. Use the two contact envelopes in the mechanical drawing for clearance review only. Solder mask is insufficient as the sole insulator. Keep the chassis contact within 6 mm diameter at each of 16 mounting locations. Reserve H1 through H4 for nonconductive module registration. Check jack projection, mating cables, lead cutback and wire strain relief with the actual enclosure.

## Check the assembly lot before choosing the stencil or inspection program

- Identify the underside on U2402 before accepting TPD4E05U06DQAR. The two 0.565 × 0.360 mm ground openings follow TI 4220328/A. Drawing 4230307/A shows a 0.400 mm high central area and a 0.200 mm hole. The filled design has a masked ground connection with no hole at the center. Review an alternate lead frame separately.
- At U801, TI notice 20240409000.1 links assembly code ASH to a 1.65–2.40 × 2.65–3.10 mm thermal pad and MEX to a 2.11–2.71 × 2.80–3.40 mm pad. The opening matches the MEX example. At 127 µm foil the board gives 23.8% more center paste than the ASH example. Verify the underside on the lot. Keep the stencil on hold.
- At U701, TI notice 20231213001.1 lists several assembly sites. Obtain the applicable underside drawing. The U801 site mapping applies only to LM5164DDAR.
- Inspect top views for both stripe and dot pin 1 markings. TI notice 20240203000.0 covers ESD2CAN24DBZRQ1, REF3425IDBVR, TLV76050DBZR, TPD2E007DCKR, TPD4E1U06DBVR, TPS2553DBVR, TPS3700DDCR, TPS3808G33DBVR and TPS62933DRLR. TI also changed the UCC21750DWR pin 1 stripe to a dot in notice 20230518001.0. Verify orientation against the numbered contacts.

## Confirm the supply format before feeder setup

- Confirm the reel count for CC1210KKX7R8BB226. The individual sheet gives 1,000 while the family footnote gives 500. Fit 38 per board.
- Confirm L801 tape length and U2103 packaging. The SRR1208-680YL drawing gives 400 components on 20 mm pitch and 11,200 mm of components. Those dimensions disagree. The 25LC256-I/SN code lacks the tape suffix.
- Verify the actual seated pocket fit for the six TI codes in the companion carrier review and for 2EDN8534FXTMA1, B40910A0107M100, BAT54H,115, BLM21PG221SN1D, D1WEL1206MR330F-T5, SRP4020TA-R47M and DF40C-60DS-0.4V(51). Confirm pin 1 against actual reel orientation. The rotation from the packing drawing to the board still needs the assembler's machine reference.

## Resolve the cleaning process under C2412

Keep the current copper and solder mask together. The Ethernet shield copper runs beneath the 2 kV capacitor on both faces. A fabrication change to cut a cleaning slot or to expose this area would affect the copper or expose the shield near ground. [KEMET C1010 p23](https://yageogroup.com/content/datasheet/asset/file/KEM_C1010_X7R_HV_SMD#page=23) recommends cleaning access and a compatible protective coating. Confirm flux removal, solder ball inspection, coating and connector masking. Review a local copper change if the process needs more space. The capacitor's voltage marking provides no insulation rating for this assembly.

## Protection still requires independent evidence

- The U1501 reset supervisor has only 1.56 mV of modeled release margin in the limiting idle case. Check supply ripple, load during reset, clock startup and the controller pin configuration. The running voltage check alone cannot verify startup.
- A fault through the 3.3 V regulator can overvoltage the controller module. A logic stop cannot protect an overstressed supply. Verify independent isolation and real fault energy.
- Gate switching, fault detection, power changes, braking and cooling use models. Verify the alarm path with the real supply, wiring, actual motors and component tolerances before specifying operating limits. The bulk capacitor ripple and damping resistor pulse limits are open.
- A hanging joint needs support independent of electrical drive. The two channels share power, stop and control hardware. Loss of supply or permission can remove both torques. Preserve the startup test, deliberate restart, fuse, precharge, energy absorption, supervision and fault isolation requirements.
- Keep both FPGA sockets J2501 and J2502 on hold. Hirose DF40 guide ETAD-H1015-00 rev 1 pp5–9 advises splitting one side when two connector pairs mate. Check seating, restraint, 20 µm bow, 1.5 mm stack, solder transfer and 0.3 A per contact. Each pad has a 0.20 × 0.44 mm restricted area toward the center. Keep other signals outside it on the top layer.
- A short in a local sensor regulator can overvoltage its isolated current sensor from stored charge. The separate detector needs its own supply and fault-response evidence.
- The FPGA contact table describes proposed wiring. It is not a boot image or an authorization to load the module. The companion report distinguishes tested logic from the outstanding integrated board, circuit and motor simulation.
- Keep the separate archive readback and component reports with this file. They include known differences, assumptions and missing checks. A clean geometry comparison alone cannot close the engineering hold.

## Source and attribution

KiCad 10 opens the local project and custom libraries in `source/`. Standard footprints are embedded on the board. Library editing also requires KiCad's standard footprint libraries. KiCad library contributors provide [the official library data under CC BY-SA 4.0 with an exception for electronic designs](https://www.kicad.org/libraries/license/). Preserve the project license. The companion evidence identifies the external tools, authors, versions, licenses and changes. This local archive contains no solver binaries or manufacturer data sheets.
