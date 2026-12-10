# Footprint check of the two-channel board, 2026-12-10

Each footprint compared with the maker's package drawing, land pattern and pinout by one reviewer; each defect checked by a second reviewer told to refute it. Confirmed defects only; full per-footprint notes in the workflow output.

## 1. [board-will-not-work, verifier high] Connector_Wire:SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm: Pad is sized for 2.5 mm² wire, rated 32 A; the phase carries 60 A continuous and 76 A short-term

- problem: The footprint is drawn for a 2.5 mm² wire (Stäubli FLEXI-E 2.5, per its own descr). Its maker rates that wire at 32 A. The board's phase current is 60 A held indefinitely and 76 A short-term, 1.9 to 2.4 times the wire's rating. A lead that fits this 3.0 mm hole cannot carry the board's design current within its rating. The PVC insulation is rated to +70 °C permanent, so at full current the leads will overheat. The drive works at low current but not at the currents the feature list claims (features.md line 175). This was already raised for the old board at 60 A peak / 30 A continuous: board/bom.md problem 7 and section 6, 'Unverified', which suggested 4 mm² or 10 AWG. It was carried into the dual board unchanged, and the current has risen since.
- evidence: Stäubli CAB-Main-11014119-en p9, FlexiVolt-E table, 60.7012 FLEXI-E 2,5: 2.5 mm², conductor 2.3 mm, outer 3.6 mm, rated current 32 A. Same catalogue p7: PVC permanent temperature range -10 to +70 °C. Larger wires in the same catalogue: FLEXI-2V 4,0 at 42 A and FLEXI-2V 6,0 at 54 A (p11); FLEXI-S 10 at 73 A (p12); SILI-S 10 at 75 A (p20). sim/15_limits/README.md line 3 and line 33: 76 A held. Line 154: '60 A for as long as wanted', 76 A short-term. circuit.py line 65 FP['wire'] and line 155 (the six MOTOR pads use it).
- fix: Choose the phase wire first, from a maker's datasheet with a stated rating at or above 60 A continuous. By this catalogue that is about 10 mm² (73 to 75 A, p12 and p20); 6 mm² is 54 A (p11). Then size the pad to that wire's conductor diameter. The library's SolderWire-6sqmm_1x01_D3.5mm_OD7mm (pad 7 mm, drill 4.4 mm) is already used for the battery. Its 8.5 mm courtyard fits the present 12 mm pitch. A 10 mm² wire needs a custom pad from the chosen wire's conductor diameter, or a lug or bolt terminal. Log the wire in datasheet-log.md. If the owner accepts a lighter wire on the strength of short leads in free air, write that down as a design decision with the conditions, not as a rating.
- verifier: I tried to refute this and could not. The defect holds, but its severity is overstated.

What checks out:
- **The pad limits the wire to 2.5 mm².** The footprint file is /usr/share/kicad/footprints/Connector_Wire.pretty/SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm.kicad_mod. Its descr cites Multi-Contact FLEXI-E 2.5, and the pad is 4 x 4 mm with a 3.0 mm drill. board/dual/circuit.py line 65 sets FP["wire"] to it. Line 155 places one per phase per motor, six pads in all.
- **No larger wire fits the hole.** The next size up in the catalogue, 4.0 mm² (FLEXI-2V 4,0 and FLEXI-S 4,0), has a 3.0 mm conductor (pdftotext lines 416 and 458). That equals the drill and leaves no clearance.
- **The wire's rating is 32 A.** docs/datasheets/staubli_flexi_cab-main-11014119.pdf gives FLEXI-E 2,5 as 2.5 mm², conductor 2.3 mm, outer 3.6 mm, rated current 32 A. Every other 2.5 mm² wire in the catalogue is also 32 A, silicone ones included (SILI-E 2,5, SILI-1V 2,5). Choosing a different insulation does not help. The PVC permanent range is -10 to +70 °C (text line 220).
- **The larger wires are as cited:** FLEXI-2V 4,0 at 42 A, FLEXI-2V 6,0 at 54 A, FLEXI-S 10 at 73 A, SILI-S 10 at 75 A.

What does not hold, or is overstated:
- **"60 A continuous" is not the board's actual held limit.** features.md line 179 and decisions.md 41 k require the FPGA to hold "about 35 A held in both motors", for the bulk capacitors' ripple rating. The 60 A "for as long as wanted" (sim/15_limits README line 154; sim/06_heat_path/DUAL.md) is a MOSFET heat claim only, now capped by the capacitor limit. 76 A is short-term, and a wire's heating lags, so short bursts matter little.
- **So the real shortfall is about 35 A held against 32 A rated, 1.1 times, not 1.9 to 2.4.** It is still over the rating, and the 60 A feature claim would need about 6 to 10 mm².
- **"Board-will-not-work" is too strong.** The drive works. The leads run hot at sustained high current. Heat in the wire grows with the square of the current, so 60 A in 2.5 mm² (7.98 ohm/km, catalogue resistance table) is about 29 W per metre.
- **It is not a new finding.** board/bom.md problem 7 and its section 6 raised it for the old board, as the reviewer says. board/dual/BOM.md does not mention the motor wire, so it was carried over unaddressed.

Nothing was downloaded. I edited no project file.
- corrected fix: Choose the phase wire first, from a maker's datasheet, rated at or above the current the owner wants to hold.
- **At the present FPGA limit of about 35 A held** (decisions.md 41 k): 4 mm² is enough. Stäubli FLEXI-2V 4,0 or SILI-S 4,0, 42 A, conductor 3.0 mm.
- **For the 60 A in features.md:** use 10 mm² (FLEXI-S 10 at 73 A, SILI-S 10 at 75 A, conductor 4.8 mm). 6 mm² (54 A) falls short of 60 A.

Then size the pad and drill from that wire's conductor diameter. The present 3.0 mm drill cannot take even 4 mm² (also 3.0 mm). The library's SolderWire-4sqmm or SolderWire-6sqmm footprints are options, checked against the 12 mm pitch; 10 mm² needs a custom pad or a lug.

Log the wire in board/datasheet-log.md. Note in features.md that the wire limits the held current. If the owner accepts 2.5 mm² for short leads in free air, record it as a design decision with those conditions, not as a rating. Lower the severity from "board-will-not-work" to "leads overheat above about 32 A held".

## 2. [minor, verifier high] channel:Panasonic_G16_CP_Elec_10x16.5: Polarity marking is weak: one 1 mm silk dash, and the fab outline has no chamfer

- problem: The only polarity cue is a 1 mm silk dash outside the + corner. The fab outline is a plain square, without the chamfered corners that mark the + side of the real part. There is no '+' sign. An assembler or a reviewer of the assembly drawing could fit the can backwards. A reversed hybrid capacitor on a 72 V bus fails violently.
- evidence: Footprint file: fab square at +/-5.15 with no chamfer; silk is only (fp_line -6.65,-5.55 to -5.65,-5.55). Panasonic catalogue 2026.5 printed p17 (docs/datasheets/panasonic_hybrid_catalog_2026.5.pdf, pdf p19) draws the + terminal at the chamfered corners of the base plate. ZSU data sheet p1 shows the '-' marking on the can.
- fix: In footprints.py can(): chamfer the two fab and silk corners on the pad-1 side, as on the real base plate, and add a '+' silk mark beside pad 1.
- verifier: I tried to refute this and could not. The claim holds.

1. **Footprint file.** board/channel/channel.pretty/Panasonic_G16_CP_Elec_10x16.5.kicad_mod has:
   - a plain square F.Fab outline at +/-5.15, with no chamfer;
   - one F.SilkS line, (-6.65,-5.55) to (-5.65,-5.55), as the only silk apart from the reference text;
   - no '+' text or shape on any layer.

   board/channel/footprints.py can() passes no custom shapes. It uses the generic footprint() wrapper (lines 287-298), which draws a square fab box and "a printed dash at the pin 1 corner". The capacitor gets the same generic pin-1 dash as every IC. Nothing about it is specific to polarity.

2. **Which pad is +.** board/dual/circuit.py line 164 maps pin 1 to VBUS and pin 2 to GND (Device:C_Polarized), and the footprints.py comment says "# 1 is +". So the dash is on the correct side. It is just the only cue there is.

3. **Datasheets.** I rendered both pages at 150 dpi:
   - Catalogue 2026.5, printed p17 (pdf p19), standard-products drawing: the base plate has chamfered corners on the side marked with a circled +. The other side has square corners and a circled minus.
   - ZSU data sheet p1, Dimensions [Standard]: the same chamfered + side. Base plate A,B = 10.3, which matches the 10.3 mm fab square. The Marking box shows the "Negative polarity marking (-)" bar on the can top.

   So the real part identifies + by the chamfer, and the footprint's fab and silk do not reproduce it.

4. **For comparison.** KiCad's stock Capacitor_SMD CP_Elec_10x10.5 has chamfered silk lines (the diagonal segments at +/-4.2956, -5.36 etc.) and a separate + mark near pad 1. The project footprint falls short of that convention.

**Where the claim falls short.** "Minor" is the right severity, not more. The dash is on the correct (pad 1 = VBUS) side and does give a cue, so the footprint is not wrong, only weak. Whether an assembler would actually reverse the part is a judgment, not a certainty.

No files were changed. The rendered pages are in /tmp/claude-1000/s/375823816851/scratchpad/fpcheck/g16pol/.
- corrected fix: In footprints.py can(), pass custom shapes to footprint() in place of the generic dash. Keep the courtyard.

- **F.Fab:** draw the 10.3 x 10.3 base-plate outline with the two pad-1 (-x) corners chamfered. This matches the circled-+ side on catalogue p17 and ZSU p1. The chamfer size is not dimensioned on either page, so log it as "no reference, design decision", for example 1.5 mm.
- **F.SilkS:** draw the outline just outside the body, about 0.11 mm clear, with the same chamfers on the -x side. Leave gaps around the pads, as the stock CP_Elec_* footprints do.
- **Polarity mark:** add a '+' made of two short silk lines outside the body beside pad 1, for example near (-6.2, -2.5).
- **Check:** add a test in the layout/footprint checks that the G16 footprint has a + mark and chamfered corners on the pad-1 side, and that pad 1 maps to VBUS.

## 3. [minor, verifier high] channel:Panasonic_G16_CP_Elec_10x16.5: datasheet-log.md 'Not read' entry for the bulk capacitors is out of date

- problem: board/datasheet-log.md (around line 134) still says the land pattern is UNVERIFIED, names the UV part, and says the board uses KiCad's CP_Elec_10x12.5. The board now uses the custom G16 footprint, built from the maker's land pattern for the UP. Until now the Panasonic files were not in docs/datasheets, so nobody could re-check those figures.
- evidence: datasheet-log.md lines 134-142 versus footprints.py lines 246-253 and circuit.py lines 62 and 164. The two Panasonic PDFs are now in docs/datasheets: panasonic_zsu.pdf (ast-ind-156941, 11-May-26) and panasonic_hybrid_catalog_2026.5.pdf (DMD0000COL92).
- fix: Replace the 'Not read' entry with a log entry for EEHZS1K101UP. Cite ZSU p1 (dimensions, G16 row) and p2 (characteristics row), and catalogue printed p17 (G16 land: a 4.6, b 4.1, c 2.0). Name both files now in docs/datasheets.
- verifier: I could not refute this. The footprint itself is correct. The fault is only in the documentation, and it is a real one.

1. **The log entry is out of date.** `board/datasheet-log.md` lines 134-142, under "## Not read", say three things that are no longer true:
   - It names the wrong part: EEHZS1K101UV.
   - It says the board uses KiCad's `Capacitor_SMD:CP_Elec_10x12.5`.
   - It says the land pattern is UNVERIFIED, and that the only Panasonic file at hand is a four-page brochure.
   The file has no other entry for EEHZS1K101UP. A grep finds only line 134 and line 1709.

2. **The board has already moved on.** Both `board/dual/circuit.py` line 62 (FP["bulk"]) and `board/channel/circuit.py` line 74 use `channel:Panasonic_G16_CP_Elec_10x16.5`. Line 164 of the dual circuit gives the value "100u 80V EEHZS1K101UP". `board/channel/footprints.py` lines 246-253 cite the ZSU data sheet p1 and catalogue printed p17.

3. **I checked the footprint against the two PDFs now in `docs/datasheets`.**
   - The land pattern is in `panasonic_hybrid_catalog_2026.5.pdf` on PDF page 18. That is printed p17, since PDF page 17 is printed 16. It reads "G16 : ø10×L16.5   4.6   4.1   2.0", which is a 4.6, b 4.1, c 2.0.
   - The footprint file has pads of 4.1 × 2.0 at ±4.35. That leaves a gap of 8.7 − 4.1 = 4.6. It matches.
   - In `panasonic_zsu.pdf`, p1 has the G16 row (10.0, 16.5, plate 10.3). p2 lists "NEW 80 100 10.0 16.5 16.8 G16 ... EEHZS1K101UP / EEHZS1K101UV".
   So the reviewer's figures and page citations hold. The only fault is that the log was never updated.

4. **The same staleness appears in two more places the reviewer did not mention.**
   - `board/datasheet-log.md` line 1709 still says "the 2.98 A ripple figure is lesson 09's record".
   - `board/dual/check.py` line 511 says "Panasonic's catalogue is not in docs/datasheets (the download was refused)".
   Both may need updating now that the PDFs are present. I did not check whether p2 of the ZSU sheet gives the ripple figure.

Severity is minor. It is a documentation gap against the project's datasheet-log rule, not a copper or geometry error.
- corrected fix: Replace the "Not read" entry at `board/datasheet-log.md` lines 134-142 with a logged entry for EEHZS1K101UP. The entry should say:
- **Footprint:** `channel:Panasonic_G16_CP_Elec_10x16.5`, written by `board/channel/footprints.py`.
- **Dimensions:** cite `panasonic_zsu.pdf` (ast-ind-156941, 11-May-26). Use p1 for the G16 row (plate 10.3, L 16.5 for the UP) and p2 for the ratings row of EEHZS1K101UP.
- **Land pattern:** cite `panasonic_hybrid_catalog_2026.5.pdf`, PDF page 18 (printed p17), "Land / Pad pattern", G16 standard: a 4.6, b 4.1, c 2.0. The footprint's pads are 4.1 × 2.0 at ±4.35, which is a 4.6 gap and matches.
- **Files:** name both files as now present in `docs/datasheets`.

Also update the other two stale remarks:
- `board/datasheet-log.md` line 1709.
- `board/dual/check.py` line 511, which says the catalogue is not in `docs/datasheets`.

For both, re-read the ripple rating from the ZSU sheet or the catalogue and cite the page.

## 4. [minor, verifier high] channel:QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L: Fab layer has no pin-1 mark

- problem: The F.Fab body outline is a plain 7 x 7 square with no chamfer or dot. Pin 1 is shown only by the silk bar at the top-left corner. On assembly drawings made from Fab, pin 1 is not marked on the body itself.
- evidence: The footprint's F.Fab lines are 4 lines forming a square from (-3.5,-3.5) to (3.5,3.5). Pin 1 is at (-3.4,-2.75). The F.SilkS line runs from (-3.95,-4.1) to (-2.95,-4.1).
- fix: Optional: in board/channel/footprints.py, add a 1 mm chamfer at the Fab outline's top-left corner, or a small circle near pin 1. This changes no copper.
- verifier: I tried to refute the claim and could not. Every fact in it checks out.

**The footprint file** (board/channel/channel.pretty/QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L.kicad_mod) has these graphic items and nothing else:
- four F.Fab lines making a plain square from (-3.5,-3.5) to (3.5,3.5), lines 27-61;
- four F.CrtYd lines (the courtyard);
- one F.SilkS line from (-3.95,-4.1) to (-2.95,-4.1), lines 99-107.

There is no fp_circle, fp_poly or chamfered corner on F.Fab. Pad 1 sits at (-3.4,-2.75), line 109.

**The generator causes it.** In board/channel/footprints.py, footprint() at lines 288-298 draws the body with box() on F.Fab. Its only pin-1 mark is the silk dash at line 297. So the Fab layer never gets a pin-1 mark.

**The parts are the ones named.** circuit.py line 179 places the DRV8353RS with FP["drv"]. Line 64 maps FP["drv"] to this footprint. It is used once per motor channel, so twice.

**Why it matters.** This is a convention and documentation issue, not a copper or datasheet issue, so no datasheet page settles it either way. KiCad's own footprint conventions ask for a pin-1 mark on the Fab layer. The silk dash shows pin 1 on the board, but an assembly drawing made from Fab shows no pin 1 on the body.

**Severity is minor, as the reviewer says.** The silk dash does mark pin 1 next to the part, and no copper is affected.

**Also seen, outside the claim:** other footprints built with the same default path in footprints.py also have no Fab pin-1 mark, so the fix belongs in the shared function.
- corrected fix: In board/channel/footprints.py, footprint() at about line 295, replace the plain Fab box() with an outline that has a 1 mm chamfer at the top-left corner, (-body_x/2, -body_y/2). That is where pin 1 is: pad 1 is at (-3.4,-2.75). Doing it there fixes every footprint built by the default path, not only the RGZ0048L. Then rebuild the .kicad_mod files. No copper changes, so DRC and schematic parity are unaffected.

## 5. [minor, verifier high] Resistor_SMD:R_0603_1608Metric: Pads larger than Murata's recommended reflow land for the NCP18 (0603) NTC

- problem: The KiCad IPC-7351 nominal 0603 pads are 0.8 mm long by 0.95 mm wide. Murata's reflow land pattern for the NCP18 series is 0.6 to 0.7 mm long by 0.6 to 0.8 mm wide. Murata warns that too large a land puts too much solder on the part, and it lists tombstoning and the chip cracking when the board bends. Its rating for resistance to climate also assumes its own land size. The pads are only 0.1 to 0.15 mm too large and the gap between them (0.85 mm) is within Murata's range, so this is a small risk, not a fault.
- evidence: Murata JEWB01BR-2600G (NCP18 series spec) p20, 6(2) Recommended Land Pattern, Reflow: a 0.6–1.0, b 0.6–0.7, c 0.6–0.8 mm. p2 note *6: the dissipation constant is measured on the 'Recommendable Land Size'. Footprint /usr/share/kicad/footprints/Resistor_SMD.pretty/R_0603_1608Metric.kicad_mod: pads 1 and 2 are 0.8 x 0.95 at x = ±0.825.
- fix: Optional: give the two thermistors a project footprint (for example dual:NTC_0603_Murata) with pads 0.7 x 0.8 at x = ±0.8, giving a 0.9 mm gap and 2.3 mm outside length, inside all three of Murata's ranges. Or keep the standard 0603 and record the departure as a design decision. Either way, name the maker's part in circuit.py first.
- verifier: I could not refute it. Every number checks out against the files, and the finding is honestly labelled as minor. The one condition is that it applies to the Murata NCP18 part, which the project has not yet chosen.

1. **The footprint.** In /usr/share/kicad/footprints/Resistor_SMD.pretty/R_0603_1608Metric.kicad_mod, pads "1" and "2" are both roundrect, size 0.8 x 0.95, at x = -0.825 and +0.825. That gives a gap of 1.65 - 0.8 = 0.85 mm and an outside length of 2.45 mm.

2. **What circuit.py uses.** board/dual/circuit.py line 65 sets FP["ntc"] = "Resistor_SMD:R_0603_1608Metric". Line 256 places the thermistor part "TH", value "10k NTC", once per channel (two in all). No maker's part is named.

3. **Where Murata comes from.** board/dual/bom.py line 347 lists "10k NTC" as "no maker's part named", with stand-in NCP18XH103F03RB. That is Murata's NCP18 series, so the reviewer's choice of datasheet follows the project's own BOM stand-in. BOM.md line 157 also says the part should be named.

4. **Murata's recommended land.** I read Murata spec JEWB01BR-2600G (NCP18 series) on page 20, item 6(2), "Recommended Land Pattern". I rendered the page and looked at the drawing:
   - a is the gap between the pads.
   - b is the pad length along the part.
   - c is the pad width.
   - For reflow soldering: a = 0.6–1.0, b = 0.6–0.7, c = 0.6–0.8 mm.

   So the KiCad pads are too large on two counts: the length is 0.8 against a maximum of 0.7, and the width is 0.95 against a maximum of 0.8. The gap of 0.85 mm is inside Murata's range. The same page says, in Murata's words, that "Too large of a land pattern will allow too much solder paste" and warns of damage from mechanical stress when the board bends. The Japanese text also names tombstoning.

5. **The other two citations.** Page 8, item 5, "Climatic performance", says the climatic rating is guaranteed only on the stated land dimensions, which repeat the same a/b/c table. Page 2, note *6, says the dissipation constant is measured on the "Recommendable Land Size".

6. **The proposed fix.** Pads 0.7 x 0.8 at x = ±0.8 give a gap of 1.6 - 0.7 = 0.9 mm and an outside length of 2.3 mm, which is inside a, b and c.

**What limits the finding.** The defect holds only if the NCP18 (the BOM stand-in) is the part that gets bought. Another maker's 0603 NTC may recommend a different land, so naming the part first, as the reviewer's own fix says, is the right order. "Minor" is a fair severity: an oversize land is a soldering and reliability risk, not an electrical fault.

I used the Murata spec at /tmp/claude-1000/s/375823816851/scratchpad/fpcheck/ntc0603/dl/SPEC_NCP18.pdf, already downloaded into the scratchpad by an earlier step. It is not in docs/datasheets or board/datasheet-log.md. I downloaded nothing and changed no project files.
- corrected fix: Name the thermistor's maker's part in circuit.py first (the BOM stand-in is Murata NCP18XH103F03RB). If it is the NCP18, either add a project footprint such as dual:NTC_0603_Murata or record the departure in decisions.md. The new footprint would have pads 0.7 x 0.8 mm at x = ±0.8, giving a 0.9 mm gap and 2.3 mm outside length, inside Murata JEWB01BR-2600G p20 reflow a 0.6–1.0, b 0.6–0.7, c 0.6–0.8 mm. Log the Murata spec in docs/datasheets and board/datasheet-log.md with the p20 and p8 citations.

## 6. [minor, verifier medium] Resistor_SMD:R_0603_1608Metric: No maker part named, so the footprint was checked against a stand-in

- problem: circuit.py gives only '10k NTC'. The footprint check above is valid for Murata NCP18XH103F03RB, the stand-in in bom.py. Another maker's 0603 NTC may have a different body tolerance and land pattern, and a different B value, which the FPGA's temperature table depends on.
- evidence: board/dual/circuit.py line 256: value '10k NTC', no datasheet. board/dual/bom.py line 347: stand-in NCP18XH103F03RB. board/dual/BOM.md line 157: 'no maker's part and no stated curve'. Nothing for it in board/datasheet-log.md. Murata spec p3: NCP18XH103F03RB, B(25/50) 3380 K ±1 %.
- fix: Name the part in circuit.py, for example 'NCP18XH103F03RB', with its datasheet. Put Murata's NCP18 spec (JEWB01BR-2600G) in docs/datasheets and log it in board/datasheet-log.md. Check that the FPGA's table uses B(25/50) = 3380 K.
- verifier: I could not refute the main claim, and the project files back it up.
- board/dual/circuit.py:256 places TH as Device:Thermistor_NTC, value "10k NTC", footprint FP["ntc"] = Resistor_SMD:R_0603_1608Metric (line 65). It names no maker part and gives no datasheet.
- board/dual/bom.py:347 calls NCP18XH103F03RB a "stand-in" and says "no maker's part named". bom.py:447 says the B curve is not stated.
- board/dual/BOM.md:157 says the same thing.
- board/datasheet-log.md has no entry for the thermistor part. Its entries at lines 890 and 1127 cover only the 10k divider resistor and the connector pin choice.
- docs/datasheets has no Murata or NTC datasheet.

So the 0603 land pattern has never been checked against any named part. That is a real gap in the specification, though a minor one.

Two parts of the claim do not hold up:
1. The FPGA does not have a temperature table yet. circuit.py:1258 says of the thermistors "Nothing does yet", circuit.py:1279 says nothing reads them, and nothing in fpga/dual/rtl mentions an NTC. A B value cannot be wrong in the FPGA today. It only has to be fixed before that code is written. BOM.md:157's line "The FPGA's temperature table assumes one" is itself inaccurate.
2. I could not check the reviewer's Murata figures ("spec p3", B(25/50) 3380 K ±1 %). My attempt to download the Murata PDF returned an HTML page instead of the PDF. Those numbers are unverified here.

The footprint risk is small. A standard 0603 chip NTC fits the IPC-style R_0603_1608Metric pads in practice. But the project rule says a fit must be cited from the datasheet, not assumed. The real defect is that the part is not named.
- corrected fix: 1. Name a real part in circuit.py:256, for example "NCP18XH103F03RB" or another maker's 0603 10k NTC, and give its datasheet.
2. Download that maker's datasheet into docs/datasheets and log it in board/datasheet-log.md, citing the page for the body and land pattern and the page for the B value.
3. Check R_0603_1608Metric against that land pattern.
4. Write the B value into circuit.py's note or BOM.md, so the FPGA temperature reader uses it when it is written. No FPGA table exists yet; circuit.py:1258 says "Nothing does yet".
5. Correct BOM.md:157, which says the FPGA's table already assumes a B value.

## 7. [minor, verifier high] channel:TI_DCT0008A_SSOP-8_3x3mm_P0.65mm: Footprint description leaves out SN74LVC1G74

- problem: The footprint's descr names only the SN74LVC1G123 and SN74LVC2G08, but the SN74LVC1G74DCTR (U20, U41) also uses this footprint. The geometry is correct for it: the same DCT0008A drawing, 4220784/D, is in its datasheet. Only the description text is incomplete.
- evidence: The descr reads "TI DCT0008A, SSOP-8 (SM8), for the SN74LVC1G123 and SN74LVC2G08". The same drawing is on SN74LVC1G74 SCES794G pp19-21.
- fix: Add SN74LVC1G74 (SCES794G p20) to the descr in board/channel/footprints.py and regenerate the footprint. This is optional.
- verifier: I could not refute the claim. It holds, and it is cosmetic only.

1. **The descr leaves the part out.** In board/channel/channel.pretty/TI_DCT0008A_SSOP-8_3x3mm_P0.65mm.kicad_mod, line 5, the descr reads "TI DCT0008A, SSOP-8 (SM8), for the SN74LVC1G123 and SN74LVC2G08. Land pattern: TI SCES586E page 24." The generator says the same: board/channel/footprints.py line 30 (the comment) and line 388 (the descr string). Line 132 also names only the 1G123 and 2G08.

2. **The SN74LVC1G74DCTR does use this footprint.** In board/dual/circuit.py, line 343 places SN74LVC1G74DCTR with FP["gate8"]. Line 66 maps gate8 to channel:TI_DCT0008A_SSOP-8_3x3mm_P0.65mm. That part is the trip latch, one per motor. The 2G08 (lines 294 and 350) and the 1G123 (line 368) use the same footprint.

3. **The drawing is the same, so the land pattern fits the 1G74.** docs/datasheets/sn74lvc1g74.pdf is SCES794G. It contains the DCT0008A package drawing 4220784/D 10/2025 on PDF pages 19 to 21, which is the page range the reviewer gave. The 1G123 datasheet carries the same revision, 4220784/D. So the geometry is correct for the 1G74, and only the descr text is incomplete. It changes no copper and does not affect DRC or fabrication.
- corrected fix: This is optional and only touches documentation. In board/channel/footprints.py, add SN74LVC1G74 to the descr string at line 388 and to the comments at lines 30 and 132. Cite SCES794G pp19-21, drawing 4220784/D, the same drawing as in SCES586E. Then rerun the generator to rewrite the .kicad_mod.

## 8. [minor, verifier high] channel:TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm: No pin-1 chamfer on the fab-layer outline, and no silk body outline

- problem: The F.Fab body is a plain rectangle with no pin-1 chamfer or mark, and the silk layer has only a short pin-1 bar (y = -2.9, x from -3.9 to -2.9) that lies just outside the courtyard (+/-2.75). The pin-1 bar is enough to show orientation, so this is cosmetic only.
- evidence: In the footprint file: four F.Fab lines making a rectangle from (-2.2,-2.5) to (2.2,2.5), one F.SilkS line from (-3.9,-2.9) to (-2.9,-2.9), and the F.CrtYd rectangle at +/-3.9 x +/-2.75.
- fix: Optional: in board/channel/footprints.py, add a 1 mm chamfer at the pin-1 corner of the F.Fab outline, and perhaps short silk body edges between the pad rows, so the fab drawing and assembly views also show orientation.
- verifier: I could not refute it. Every fact in the claim matches the footprint file, so the claim is real. It is cosmetic only, as the reviewer says.

What the footprint file shows (board/channel/channel.pretty/TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm.kicad_mod):
- **F.Fab:** four lines make a plain rectangle from (-2.2,-2.5) to (2.2,2.5). There is no chamfer and no pin-1 mark.
- **F.CrtYd (courtyard):** a rectangle at ±3.9 x ±2.75.
- **F.SilkS (silkscreen):** the only line runs from (-3.9,-2.9) to (-2.9,-2.9), 0.12 mm wide. It covers y = -2.84 to -2.96, so it sits just outside the courtyard edge at -2.75, as claimed. There is no silk body outline.
- **Pads:** all 14 have the same roundrect shape, so the copper does not mark pin 1 either.

Where this comes from: the generic wrapper `footprint()` in board/channel/footprints.py (lines 285-296) makes all of this. It draws the F.Fab outline with `box()`, the courtyard 0.25 mm outside the copper, and one silk dash at the pin-1 corner. `two_rows()` (line 374) and the PW14 function (line 642) use that wrapper.

Why it does not matter much:
- The silk dash is placed correctly over the pin-1 corner. Pad 1 is at (-2.9,-1.95) with its top edge at -2.175, and the dash is 0.665 mm clear of it. The orientation is therefore printed on the board.
- No project check requires a chamfer on F.Fab, and no rule requires silk to stay inside the courtyard.
- The missing chamfer only affects fab and assembly drawings made from F.Fab. It does not affect the copper, the paste or the assembly itself.

The circuit.py entries (lines 332 and 335) use FP["pw14"] for both LM339LVPWR parts on each motor channel, so 4 parts in all, as the claim says.

No datasheet dimension is involved in this claim, so I did not need one.
- corrected fix: This is optional and cosmetic. The fix belongs in the shared wrapper `footprint()` in board/channel/footprints.py (around lines 293-295), not in the PW14 code alone. That wrapper also builds the DCT0008A, SOT-23-6, SOIC-8, Winbond SOIC-8, and both QFN48 footprints, so they all share the same plain F.Fab rectangle.

The change:
1. Replace the F.Fab `box()` with an outline that has a 1 mm chamfer at the (-body_x/2, -body_y/2) corner. That is the pin-1 corner for `two_rows` and for `qfn48`.
2. Optionally, add short silk body edges between the pad rows.
3. Regenerate the footprints and rerun `make check` and DRC.

Changing the wrapper changes every footprint generated through it, so the regenerated files should be reviewed together.

## 9. [assembly-risk, verifier high] Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical: The shorting jumper that closes CAN END is not in the BOM

- problem: The 120 ohm end-of-bus resistor (R CANH to CAN_TERM) is only in circuit when a 2.54 mm shunt connects header pins 1 and 2. The BOM lists the header J9 but no shunt. So the last board on a cable can be built with no way to terminate the bus. CAN then runs with one end resistor or none, and may fail to communicate.
- evidence: circuit.py line 512 note: "jumper: fit on the last board only". BOM.md line 99: the resistor "is in circuit only when the CAN END jumper is fitted". board/dual/out/bom.csv has J9 (header) only, and no row for a jumper or shunt.
- fix: Add a 2.54 mm shorting jumper (shunt) line to the BOM, at least one per cable set, with a maker part number and datasheet. Or, if the owner prefers, replace the header with a solder jumper like the board's JP1 to JP6.
- verifier: I tried to refute it and could not. The claim holds; it is a missing BOM line, not a fault in the footprint itself.

- **The resistor needs the header.** circuit.py line 511 places R("can", "120", "CANH", "CAN_TERM"). Line 512 places J "CAN END" (hdr2 = Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical) with pin 1 on CAN_TERM and pin 2 on CANL. Its note says "jumper: fit on the last board only". So the 120 ohm crosses CANH-CANL only when something shorts pins 1 and 2.
- **Nothing in the BOM shorts them.** board/dual/out/bom.csv line 50 has J9 "CAN END" only, priced as "2.54 mm pin header (no maker's part named)". There is no shunt or jumper row.
- **The generator would not add one either.** bom.py order_for() (around line 368) maps any PinHeader to a bare pin header, so regenerating the CSV does not help. That CSV is a little stale (its JP1 to JP6 still show the old _Bridged_ footprint), but the J9 line comes out the same.
- **No other document covers it.** BOM.md section 3 (line 99) says the resistor "is in circuit only when the CAN END jumper is fitted". Its "What is not covered" list (lines 202-215) does not mention a shunt or jumper. A grep of LAYOUT.md, features.md, decisions.md and STATUS.md for a jumper cap or shunt found nothing.

Severity is modest. A shunt is a cheap, common part, and the owner could add one at build time, but as written the BOM cannot terminate the bus.
- corrected fix: Make bom.py add a 2.54 mm 2-pin shorting jumper (shunt) line to the BOM. Name a maker's part with its datasheet, quantity one per board (or per cable set) and a note "fit across J9 (CAN END) on the last board of the cable only". Mention it in BOM.md section 3. The other option, if the owner prefers, is to swap J9 for a solder jumper like JP1 to JP6. That would put CAN END under NOTHING_TO_BUY, but setting it in the field would then need a soldering iron.

## 10. [minor, verifier high] channel:TI_DBV0006A_SOT-23-6: Footprint description names a different part and datasheet

- problem: The footprint's descr says it is for the TPS22918 and cites TI SLVSD76C page 28. It is actually used only by the TPS2553DBVR and the TPD4E1U06DBVR on this board. The geometry is correct, because every TI DBV0006A part shares drawing 4214840/G. But someone reading the footprint to check it is sent to a datasheet that is not in the BOM.
- evidence: board/channel/channel.pretty/TI_DBV0006A_SOT-23-6.kicad_mod line 5: (descr "TI DBV0006A, SOT-23-6, for the TPS22918. Land pattern: TI SLVSD76C page 28. ..."). The same land pattern, drawing 4214840/G, is on SLVSBQ9E page 19 and SLVS841G page 37.
- fix: In board/channel/footprints.py (which writes this file), change descr to name drawing DBV0006A 4214840/G and cite SLVS841G p37 / SLVSBQ9E p19, or name it generically 'TI DBV0006A'. This is documentation only; no geometry change.
- verifier: I could not refute the claim. Every part of it checks out.

1. The footprint's description names the wrong part. Line 5 of board/channel/channel.pretty/TI_DBV0006A_SOT-23-6.kicad_mod says the footprint is for the TPS22918 and cites SLVSD76C page 28. That text is written by board/channel/footprints.py at line 393. A comment there (lines 31 and 141) also ties the footprint to the TPS22918.

2. On the dual board, only two parts use this footprint, FP["sot6"]. They are the TPS2553DBVR at board/dual/circuit.py line 633 and the TPD4E1U06DBVR at line 1188. The TPS22918 does not appear in the dual board's circuit.py or BOM.md at all. On the channel board it is not placed as a part either. It shows up only in a datasheet URL table (line 42) and a pin-type map (line 132). The sot6 footprint there is also used only by the TPD4E1U06 and the TPS2553 (lines 640, 970, 1134 and 1145).

3. SLVSD76C, the TPS22918 datasheet, is not in docs/datasheets. So the cited source cannot even be opened locally. board/datasheet-log.md line 224 records it as the footprint's source.

4. The datasheets the parts do use carry the same land pattern, as the reviewer says. docs/datasheets/tps2553.pdf is SLVS841G, and page 37 shows the DBV0006A land pattern example, drawing 4214840/G 08/2024. docs/datasheets/tpd4e1u06.pdf is SLVSBQ9E, and page 19 shows the same land pattern and drawing number.

5. The geometry is not in question. board/channel/check.py already checks the pads against TPS2553 page 37 (line 887) and against SLVSBQ9E page 19 (line 949).

This is a documentation-only defect, minor as the reviewer rated it. The footprint text points a checker at a datasheet for a part that is not in the BOM and not in the project's datasheet folder.
- corrected fix: In board/channel/footprints.py, change the descr string at line 393 (and the comments at lines 31 and 141) to name the shared drawing, for example: "TI DBV0006A (drawing 4214840/G), SOT-23-6, for the TPS2553 and TPD4E1U06. Land pattern: TI SLVS841G page 37 and SLVSBQ9E page 19." Then regenerate the .kicad_mod. Also update the row at board/datasheet-log.md line 224, which cites SLVSD76C page 28 for this footprint. No geometry changes.

## 11. [assembly-risk, verifier high] Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm: Layout still uses the Bridged jumper footprint for JP1 to JP6

- problem: The schematic and circuit.py now place SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm. All six jumpers in dual.kicad_pcb are still Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm, which joins the two pads with a copper strip (a net tie). If this board were made as it stands, the 120 ohm and 4.7 nF termination would be permanently across every encoder pair. That is the failure decision 40 row c was made to remove: with a single-ended encoder, edges arrive 4.8 and 13.8 us late and counts are lost at speed. A builder could recover only by cutting six strips.
- evidence: In board/dual/kicad/dual.kicad_pcb, the footprint "Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm" appears 6 times: lines 10064, 32153, 53580, 53933, 59078 and 71345. These are JP1 to JP6 on nets M1/M2_ENC_{A,B,Z}P and _T, each with a net tie. The PCB file is dated 14:09 and dual.kicad_sch and circuit.py are dated 14:19, so the PCB was built before the change to Open. The schematic has 6 Open footprints and 0 Bridged. circuit.py line 72 notes the switch: "open as delivered since 2026-12-10 (it was _Bridged_)".
- fix: Re-run board/dual/layout.py so the PCB picks up the Open footprint, then run `kicad-cli pcb drc --schematic-parity`. A footprint mismatch should show up there. Consider adding a layoutcheck.py rule that fails if any JP footprint name contains "Bridged".
- verifier: I tried to refute this and could not. All the evidence holds:
- In board/dual/kicad/dual.kicad_pcb (modified 14:09:57), "Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm" appears exactly 6 times, at lines 10064, 32153, 53580, 53933, 59078 and 71345. These are JP1 to JP6. Their pad 1 to pad 2 nets are M1_ENC_AP to M1_ENC_AT, M1_ENC_BP to M1_ENC_BT, M1_ENC_ZP to M1_ENC_ZT, and the same three for M2. Each one carries (net_tie_pad_groups "1, 2") and an fp_poly on F.Cu.
- The stock KiCad Bridged footprint (/usr/share/kicad/footprints/Jumper.pretty/SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm.kicad_mod) has net_tie_pad_groups "1, 2" at line 58 and an F.Cu polygon at line 69. That polygon is the copper strip that joins the two pads, so the termination would be permanently connected.
- board/dual/circuit.py line 72 sets FP["jumper"] = "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", with the comment "open as delivered since 2026-12-10 (it was _Bridged_)". Line 645 uses it for the JP parts, valued "open: bridge for differential".
- dual.kicad_sch (14:19:25) has 6 Open and 0 Bridged. The exported netlist board/dual/out/dual.xml (14:19:41) also has 0 Bridged.
- layout.py reads footprints from out/dual.xml (lines 4 and 224 to 243). So the PCB was built from the netlist as it was before the switch, and it is stale. layout.py has no rule about Bridged versus Open, and neither does layoutcheck.py (grep finds nothing).

What limits how serious this is: the PCB is untracked work in progress, and CLAUDE.md requires the owner to review it before anything goes to fabrication. So it is a stale-artifact defect, not a board already sent out. Still, as the file stands, the claim is accurate in every detail.
- corrected fix: Re-run board/dual/layout.py so the PCB picks up the Open footprint. out/dual.xml is already newer than the change and has 0 Bridged; if it is regenerated first, run schematic.py before layout.py. Then run `kicad-cli pcb drc --schematic-parity` and confirm JP1 to JP6 are SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm with no net_tie_pad_groups. Add a layoutcheck.py rule that fails if any JP footprint in the PCB contains "Bridged" or has net_tie_pad_groups. Per the project rules, also add a planted-violation test for that rule (layoutplanted.py).

## 12. [minor, verifier high] Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm: No silk marking saying the jumpers must be bridged for differential encoders

- problem: Decision 40 row c lists a cost: "the board should print 'BRIDGE FOR DIFFERENTIAL' (layout)". layout.py has no such text. The only jumper label it writes is the CAN one at line 562. Without the marking, a builder with a differential encoder may leave the jumpers open and get no line termination.
- evidence: Searching board/dual/layout.py and layoutcheck.py for "jumper" and "BRIDGE FOR" finds only line 562, "jumper: fit on the last board only" (CAN). The decision is at board/decisions.md line 1316.
- fix: Have layout.py put a silk note beside each group of three jumpers, for example "BRIDGE FOR DIFFERENTIAL", and have layoutcheck.py confirm it is there.
- verifier: I tried to refute the claim and could not. The core claim holds.

1. **The board is supposed to print the note.** board/decisions.md line 1316 is decision 41 row c, not decision 40 as the reviewer says, but the line number is right. Its cost column says the board should print "BRIDGE FOR DIFFERENTIAL" (layout). board/dual/circuit.py line 582 says the same thing: "THE BOARD SHOULD PRINT ... beside each: layout's." The audit (board/reviews/audit-2026-12-10.md lines 50 and 90) asks for this silkscreen text too.

2. **layout.py does not print it.** It writes silkscreen text in only one place, the text() helper at line 289. That helper is called only at lines 498 to 501: "J2 PIN 1", "MODULE", and the module names. Nothing mentions the encoder jumpers or the word differential. The encoder port code (lines 434 to 437) just packs the encoder group's parts, JP1 to JP6 among them, with no label. A small correction to the reviewer: line 562 does not print a label at all. It places the CAN jumper part, using its note as a lookup key. Searching board/ for "BRIDGE FOR" finds only the decision, circuit.py and the audit, never layout.py or layoutcheck.py.

3. **The part's value text does not reach the silkscreen.** The value string "open: bridge for differential" (circuit.py line 645) cannot stand in for the note. In KiCad's standard footprint (/usr/share/kicad/footprints/Jumper.pretty/SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm.kicad_mod) the Value property sits on the fabrication layer, not the silkscreen. layout.py does not move it. The current board/dual/kicad/dual.kicad_pcb does not contain that string at all.

4. **layoutcheck.py does not test for it.** Its only silkscreen check (lines 311 to 315) looks for the pin-1 marks.

The defect is real and minor, as the reviewer rates it. This is a missing silkscreen note, not a fault in the footprint itself: the pads and the open-by-default fit are as decided.
- corrected fix: In board/dual/layout.py, add a silkscreen note in the encoder-port block (around line 437, after the jumpers are packed). Put a short F.SilkS text such as "BRIDGE FOR DIFFERENTIAL" next to each channel's three jumpers, JP1-3 and JP4-6, positioned from the jumpers' placed coordinates. Use self.text(..., size around 0.8). In board/dual/layoutcheck.py, add a check that finds an F.SilkS PCB_TEXT containing "BRIDGE FOR DIFFERENTIAL" within a few mm of each channel's jumpers. Plant a board without it and confirm the check fails. When citing the source, the decision is 41 row c (decisions.md line 1316), not decision 40.

## 13. [minor, verifier high] Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm: EP mask/paste opening is slightly smaller than TI's DDA0008B recommendation

- problem: The footprint opens 2.6 x 3.1 mm of the mask-defined thermal pad, with paste of the same size. TI's current land pattern for DDA0008B (FMX A&T site, added in rev. D) asks for a 2.71 x 3.4 mm mask opening and a 2.71 x 3.40 mm stencil opening at 0.125 mm. A part from that site can have an exposed pad up to 2.71 x 3.4 mm, slightly larger than the opening.
- evidence: SNVSAU4D p.29: solder mask opening (2.71) x (3.4), copper (2.95) x (4.9). p.30: stencil table, 0.125 mm gives 2.71 x 3.40 and 0.150 mm gives 2.47 x 3.10. p.28: exposed pad 2.11 to 2.71 x 2.8 to 3.4. p.32: older-site pad 1.65 to 2.40 x 2.65 to 3.10. KiCad footprint: unnumbered F.Mask and F.Paste rects of 2.6 x 3.1, and pad 9 copper of 2.95 x 4.9.
- fix: Optional. The footprint works as it is: the paste is 87.5 % of TI's area, and pads from both sites are mostly covered. To follow the current drawing exactly, make a board-local copy (dual:) with a 2.71 x 3.4 mask opening and paste sized to the chosen stencil thickness from the p.30 table. Log the choice.
- verifier: I tried to refute this and could not. Every number the reviewer cites checks out against the files. The finding is real but minor, and it is a mismatch with TI's current drawing, not a failure to build.

Footprint: /usr/share/kicad/footprints/Package_SO.pretty/Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm.kicad_mod
- Pad 9 copper is 2.95 x 4.9, on F.Cu only.
- Two unnumbered pads at 0,0 of 2.6 x 3.1: one on F.Mask, one on F.Paste. So the thermal pad is defined by the solder-mask opening.
- Pins 1 to 8 are 1.55 x 0.6, with rows at x = +/-2.7 (5.4 mm span). This matches TI.
- Its description names TI drawing DDA0008J (TPS5430), not DDA0008B, the drawing in the LM5164 datasheet.
- board/dual/circuit.py line 764 confirms the LM5164DDAR uses FP["dda"], which is this footprint (line 74).

Datasheet: docs/datasheets/lm5164.pdf, SNVSAU4D (rev. D, February 2026).
- Revision history (p.27): rev. D added the thermal-pad size, land pattern and stencil for devices from the FMX A&T site, on pp.28 to 30.
- p.28 (DDA0008B outline, 4214849/B): the exposed pad is 2.11 to 2.71 across the rows by 2.8 to 3.4 along them.
- p.29 (example board layout): copper (2.95) x (4.9); solder-mask-defined opening (2.71) x (3.4).
- p.30 (stencil table): 0.1 mm stencil gives 3.03 x 3.80; 0.125 gives 2.71 x 3.40; 0.150 gives 2.47 x 3.10; 0.175 gives 2.29 x 2.87.
- p.32 (older drawing 4206322-6/L 05/12, page rendered and read): the exposed pad is 1.65 to 2.40 across the rows by 2.65 to 3.10 along them.

Both drawings put the short side across the pin rows, the same way round as the footprint. The footprint's mask opening is therefore 0.11 mm narrower and 0.30 mm shorter than TI's current recommendation. A maximum-size pad from the FMX site (2.71 x 3.4) would overhang the opening by up to about 0.055 mm per side across the rows and 0.15 mm per side along them. That ring would sit on solder mask and not be soldered. Pads from the older site (at most 2.40 x 3.10) fit inside the opening completely.

Area: 2.6 x 3.1 = 8.06 mm² against 2.71 x 3.4 = 9.21 mm², so the opening is 87.5 % of TI's. The reviewer's arithmetic is right.

What limits the impact:
- Paste: 2.6 x 3.1 falls between TI's 0.125 mm and 0.150 mm stencil rows, so it is a reasonable amount for either.
- Heat: the part is a 1 A buck regulator, so losing up to about 12 % of the soldered area at the largest pad tolerance matters little.
- The rest of the land pattern matches TI.
- No project file chooses a stencil thickness (I searched board/*.md and board/dual for "stencil"), so the right paste size cannot be fixed yet.

Severity "minor" and the reviewer's own "Optional" fix are appropriate. The finding is correct as a deviation from TI's current recommendation.

Not checked: assembly behaviour (voiding, whether the part tilts where its pad overlaps the mask edge). I found no TI statement on overlap tolerance, so the harm is reasoned, not cited.
- corrected fix: Optional, as the reviewer says. If the board should follow SNVSAU4D rev. D exactly, make a board-local copy (for example dual:TI_DDA0008B_HSOP-8-1EP). Keep the copper at 2.95 x 4.9 and the pins at 1.55 x 0.6 at +/-2.7 mm and 1.27 mm pitch (p.29). Set the mask opening to 2.71 x 3.4 (p.29). Size the paste from the p.30 table once the stencil thickness is chosen: 2.71 x 3.40 for 0.125 mm, or 2.47 x 3.10 for 0.150 mm. Log the source in board/datasheet-log.md, and note that the KiCad library footprint was drawn for DDA0008J, not DDA0008B. Keeping the library footprint is also defensible: a 2.6 x 3.1 opening is 87.5 % of TI's area and fully covers pads from the older site. Record that as a design decision if kept.

## 14. [minor, verifier high] Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm: No thermal vias under the EP in the footprint or the present layout

- problem: The footprint has no thermal vias, which is normal for KiCad library parts. No vias were found under U51's EP in board/dual/kicad/dual.kicad_pcb either. TI asks for an array of heat-sinking vias from the EP to the ground planes.
- evidence: SNVSAU4D p.24, layout guideline 10: 'Use an array of heat-sinking vias to connect the exposed pad to the PCB ground plane.' p.29 note 10: vias are optional and should be filled, plugged or tented if under paste. The pcb has 0 vias within the EP area around (15, 38.6).
- fix: When U51 is laid out, add a small grid of tented or plugged 0.2 mm vias to GND inside the EP copper, at the 1.3 mm pitch TI shows on p.29. This is a layout task, not a footprint defect.
- verifier: I could not refute any of the facts. I checked each one.

(1) Footprint: /usr/share/kicad/footprints/Package_SO.pretty/Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm.kicad_mod has no vias at all (grep finds 0). Pad 9 is a single F.Cu rect, 2.95 x 4.9 mm, at (0,0).

(2) Layout: in board/dual/kicad/dual.kicad_pcb, U51 sits at (15, 38.6) with no rotation. So its EP covers x 13.525 to 16.475 and y 36.15 to 41.05. The board has 2303 vias. The nearest ones to U51 are GND at (12.05, 36.05), BK12_RON at (11.35, 40.05) and BK12_BST at (18.65, 37.55). All three are outside the EP, so the EP has 0 vias.

(3) Wiring: board/dual/circuit.py line 764-765 ties EP to GND, so vias from the EP to GND are correct.

(4) Datasheet: docs/datasheets/lm5164.pdf, SNVSAU4D. Page 24, guideline 10, says to "Use an array of heat-sinking vias to connect the exposed pad to the PCB ground plane". It adds that on a multi-layer board these vias must also reach the inner ground planes. Page 25, the layout example, labels "Thermal vias under LM5164 PAD". Page 29, the land pattern, shows vias of 0.2 mm TYP at 1.3 mm TYP pitch in the 2.95 x 4.9 mm pad. Its note 10 says vias are optional depending on the application, and that vias under paste should be filled, plugged or tented. The fix's 0.2 mm vias at 1.3 mm pitch match page 29.

(5) Nothing planned covers it: layout.py, layoutcheck.py and LAYOUT.md never mention U51, LM5164 or EP thermal vias. LAYOUT.md line 103 lists ground stitching vias as "Not done".

Two caveats. First, this is not a footprint defect, and the reviewer says so; KiCad's library footprint is normal without vias. It is a layout omission in a layout that is still in progress. Second, page 29 calls the vias "optional depending on application", which is why "minor" fits. Page 24 still asks for them at full rated load. No temperature calculation shows whether this board needs them.
- corrected fix: Keep the footprint as it is. In board/dual/layout.py (the layout script), add a grid of GND vias inside U51's EP copper: 0.2 mm drill at 1.3 mm pitch, per SNVSAU4D p.29 (for example 2 x 3 or 2 x 4 within the 2.95 x 4.9 mm pad). Fill, plug or tent them, since they sit under paste (p.29 note 10). Join them to the inner GND planes as well (p.24 guideline 10). Add a layoutcheck.py rule that U51's EP holds at least N GND vias, and a planted test showing the rule catches a missing via.

## 15. [minor, verifier high] Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm: Footprint description and datasheet log cite other documents

- problem: The KiCad footprint's description names DDA0008J and the TPS5430 datasheet, not LM5164's DDA0008B. The pad geometry is still the same as DDA0008B's land pattern. Separately, board/datasheet-log.md line 383 lists BK12 as 'SNVSB11-series', while line 1165 lists the same file hash as SNVSAU4D.
- evidence: Footprint descr: 'DDA0008J (http://www.ti.com/lit/ds/symlink/tps5430.pdf)'. The LM5164 datasheet is SNVSAU4D, drawing DDA0008B (pp.28 to 30). datasheet-log.md lines 383 and 1165.
- fix: In the datasheet log, record that this footprint was checked against SNVSAU4D pp.28 to 30 (DDA0008B), and correct the document number on line 383.
- verifier: I tried to refute each part of the claim and could not. Each part checks out.

1. **The footprint description.** The footprint file is /usr/share/kicad/footprints/Package_SO.pretty/Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm.kicad_mod. Line 6 of it reads: descr "Texas Instruments HSOP 9, 1.27mm pitch, 3.9x4.9mm body, exposed pad, DDA0008J (http://www.ti.com/lit/ds/symlink/tps5430.pdf)". So it names DDA0008J and the TPS5430 datasheet, as the reviewer says.

2. **The package drawing in the LM5164 datasheet.** board/dual/circuit.py line 74 maps "dda" to this footprint, and circuit.py line 663 names the datasheet as SNVSAU4D. The file docs/datasheets/lm5164.pdf hashes to cce03619fbe13951. Its text carries only the number SNVSAU4D, and drawing DDA0008B appears on PDF pages 28, 29 and 30 only.

3. **The datasheet log.** board/datasheet-log.md line 383 says "its datasheet (SNVSB11-series)" for hash cce03619fbe13951. Line 1165 gives the same hash as SNVSAU4D, revision D, February 2026. The string SNVSB11 appears nowhere in the PDF, so line 383 has the wrong document number.

4. **No record of a footprint check.** Searching the datasheet log for "footprint", "land pattern", "HSOP" or "DDA" next to LM5164 or BK12 finds nothing. The log never cites BK12 pages 28 to 30. So nothing records that this footprint was checked against DDA0008B.

The reviewer does not claim the pad geometry is wrong. The defect is only in the records, so "minor" is the right severity. The footprint file is KiCad's standard library and should not be edited. The fix belongs in the project's datasheet log, as the reviewer proposes. I did not measure the pads myself, so the reviewer's statement that they match DDA0008B is not verified here.
- corrected fix: In board/datasheet-log.md, change line 383's "its datasheet (SNVSB11-series)" to "SNVSAU4D". Add a footprint row for LM5164DDAR. It should say that Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm, whose KiCad description cites DDA0008J and the TPS5430 datasheet, was checked against SNVSAU4D drawing DDA0008B on PDF pages 28 to 30. List the pad and exposed-pad dimensions compared, with their page numbers. Leave KiCad's library file unchanged.

## 16. [minor, verifier high] dual:L_Bourns_SRR1208_12.7x12.7mm: No silkscreen body outline and no 3D model

- problem: The footprint carries only the reference designator on F.SilkS. It has no silkscreen outline of the 12.7 mm body and no 3D model reference. This does not affect electrical function or soldering, and the part has no polarity to mark. It does make it harder to check placement visually on the assembled board, and the KiCad 3D view and STEP export will show nothing for this 8.5 mm tall part.
- evidence: board/dual/dual.pretty/L_Bourns_SRR1208_12.7x12.7mm.kicad_mod: the fp_line items are on F.Fab and F.CrtYd only, and there is no (model ...) entry. The body is 12.7 x 12.7 x 8.5 mm max (bourns_srr1208.pdf p1, Product Dimensions).
- fix: Optional. Have board/dual/footprints.py add a silkscreen outline just outside the body (about ±6.5 mm, clipped clear of the pads, which reach ±7.0 mm in x). Optionally add a simple 12.7 x 12.7 x 8.5 mm box model so height clearance can be checked against the enclosure and nearby parts.
- verifier: I could not refute the claim. Every factual part of it checks out, and it is correctly rated minor and optional.

- **Footprint file** (board/dual/dual.pretty/L_Bourns_SRR1208_12.7x12.7mm.kicad_mod): the only thing on F.SilkS is the Reference property. The four fp_lines at ±6.35 mm are on F.Fab, and the four at ±7.25 x ±6.6 mm are on F.CrtYd. There is no (model ...) entry. The pads are 4 x 7 mm at x = ±5, so they span |x| from 3 to 7 and |y| up to 3.5. That matches "pads reach ±7.0 mm in x".
- **Generator** (board/dual/footprints.py line 128): the coil gets only the Reference text on silk. The DF40 footprint in the same script does get printed silk marks (lines 97-98), so leaving the coil without an outline is the generator's choice, not a project-wide rule.
- **Sibling footprint**: channel.pretty/L_Bourns_SRP4020TA has a silk item besides its reference, so the SRR1208 is the odd one out.
- **Datasheet** (bourns_srr1208.pdf p1, Product Dimensions): body 12.7 ± 0.3 mm, height 8.5 MAX. The Features list says "Unit height of 8.5 mm". The figures the reviewer cited are correct.
- **Part** (circuit.py line 770): L uses FP["srr1208"], and it is the only part with this footprint. It has two terminals and no polarity, as the claim says.

One point needs context. No footprint in either project library (dual.pretty, channel.pretty) has a 3D model. So "no 3D model" is true, but it applies to every custom footprint, not just this one.

Impact: nothing electrical and nothing about soldering. It only affects visual placement checks and 3D/STEP height checks, where an 8.5 mm part matters.

The proposed silk outline at about ±6.5 mm works. Lines along y = ±6.5 stay clear of the pads (|y| ≤ 3.5). The vertical sides at x = ±6.5 must be cut short near the pads (|y| < about 3.5 plus clearance), because the pads span x 3 to 7. One caution: ±6.5 equals the largest body half-size (6.35 + 0.3/2... more precisely 12.7 + 0.3 = 13.0 mm across, so 6.5 mm half). It also sits just inside the courtyard's y edge of ±6.6, so the outline would be on the edge of the body rather than outside it. Separately, that courtyard leaves only about 0.1 mm margin in y over the largest body.
- corrected fix: Optional, cosmetic. In board/dual/footprints.py (the coil section near line 128), add an F.SilkS outline of 0.12 mm width at about ±6.6 mm. That is just outside the largest body half-size of 6.5 mm (12.7 + 0.3 = 13.0 mm across, bourns_srr1208.pdf p1). Draw the top and bottom lines in full. Cut the left and right sides short at about |y| ≥ 3.5 + 0.2 mm, so the silk stays clear of the pads (x from 3 to 7, |y| ≤ 3.5). If needed, grow the courtyard in y a little so it still encloses the silk. Adding a 3D model is a separate, project-wide question, because no custom footprint in dual.pretty or channel.pretty has one. If the owner wants height checks, a simple 12.7 x 12.7 x 8.5 mm box would do.

## 17. [minor, verifier high] channel:TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm: Footprint description names the wrong part and datasheet

- problem: The footprint's descr reads "for the TPS2116. Land pattern: TI SLVSFG1A page 23". It is now also used for the TPS62933DRLR, whose own datasheet (SLUSEA4D, PDF p49, drawing 4224486/G) is where the land pattern was checked here. The geometry is identical, so the board is not affected. But someone tracing the footprint's source is pointed at another part's datasheet.
- evidence: channel.pretty/TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm.kicad_mod line 5 (descr). The same text has been copied into board/dual/kicad/dual.kicad_pcb for U52. The TPS62933 datasheet's DRL0008A land pattern (PDF p49) gives 8X 0.67 x 0.3, 0.5 pitch, 1.48 between rows, which equals the footprint.
- fix: In board/channel/footprints.py, make the descr generic ("TI DRL0008A SOT-5X3-8") and cite both sources: TPS2116 SLVSFG1A p23, and TPS62933 SLUSEA4D drawing 4224486/G p49. Then regenerate.
- verifier: I could not refute the claim. It is a minor documentation defect, and it does not change the board.

1. The descr cites only the other part. Line 5 of board/channel/channel.pretty/TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm.kicad_mod reads: "TI DRL0008A, SOT-5X3 8 pins, for the TPS2116. Land pattern: TI SLVSFG1A page 23." That text comes from mux() in board/channel/footprints.py (line 439). The constants are MUX_NAME (line 37) and MUX_PAD/PITCH/ROW_TO_ROW (lines 193-197), and their comments cite only TPS2116 SLVSFG1A pages 22-23. The same descr appears in board/dual/kicad/dual.kicad_pcb (line 17679).

2. On the two-channel board the footprint serves only the TPS62933. FP["drl"] in board/dual/circuit.py (line 74) is used only by U "TPS62933DRLR" (line 782). board/dual/circuit.py has no TPS2116 at all (grep count 0). The TPS2116 remains only on the prototype channel board (board/channel/circuit.py line 921). So on the dual board the descr points to a datasheet for a part that board does not carry. That datasheet (tps2116.pdf) is also not in docs/datasheets.

3. The geometry matches the TPS62933's own datasheet. In docs/datasheets/tps62933.pdf (SLUSEA4D), PDF page 49 is the DRL0008A "EXAMPLE BOARD LAYOUT", drawing 4224486/G 11/2024. It gives 8X (0.67) by 8X (0.3), 6X (0.5) pitch and (1.48) between rows. The footprint pads are 0.67 x 0.3 at x = ±0.74 (1.48 centre to centre) and y = -0.75, -0.25, 0.25, 0.75 (0.5 pitch). They match exactly, and the 1-4 / 5-8 numbering matches the drawing.

4. Nothing else records this source either. board/datasheet-log.md has a footprint row only for the TPS2116 (line 316, MUX page 23). The supplies section for the two-channel board says the footprints were "not compared again" (lines 1158 and 1265). So the TPS62933's land pattern has no logged source tied to its own datasheet. That is the provenance gap the reviewer describes.

The reviewer's severity of minor and "board not affected" are both accurate.
- corrected fix: In board/channel/footprints.py, make mux()'s descr generic: "TI DRL0008A, SOT-5X3 8 pins (drawing 4224486/G). Land pattern: TPS2116 SLVSFG1A p23; TPS62933 SLUSEA4D p49." Update the constant comments at lines 37 and 193 in the same way, then regenerate the footprint and the dual board's copy. Also add a row to board/datasheet-log.md's two-channel supplies section: TPS62933DRLR uses TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm, checked against BK5 (SLUSEA4D) p49 (lands 0.67 x 0.3, pitch 0.5, rows 1.48). That replaces the "footprints not compared again" note for this part.

## 18. [minor, verifier high] channel:TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm: Fab layer has no pin-1 mark

- problem: The F.Fab body outline is a plain rectangle with no pin-1 chamfer or dot. Pin 1 is marked only on silk. The silk bar is correct, so this affects only assembly drawings made from the fab layer.
- evidence: Footprint has four fp_line segments on F.Fab forming +/-0.6 x +/-1.05, and a pin-1 line only on F.SilkS at y = -1.45.
- fix: Optional: chamfer the top-left corner of the fab outline in footprints.py.
- verifier: I could not refute this claim. In board/channel/channel.pretty/TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm.kicad_mod, F.Fab has exactly four fp_line segments. Together they make a plain rectangle at x = -0.6 to 0.6 and y = -1.05 to 1.05. There is no chamfer, dot or other pin-1 shape on F.Fab. The only pin-1 mark is one F.SilkS line from (-1.325, -1.45) to (-0.325, -1.45), above pad 1, which sits at (-0.74, -0.75).

The generator causes this. The shared footprint() function in board/channel/footprints.py (around lines 288-298) draws the body as box(...) on F.Fab, and adds the pin-1 dash only on F.SilkS. So any footprint built through that path has the same gap, not just this one.

The footprint is in use. board/dual/circuit.py line 782 places the TPS62933DRLR 5 V regulator with FP["drl"], which resolves to this footprint at line 74.

No datasheet is needed for this point. It is about the drawing layers, not a dimension or a pinout. Copper, paste and silk are unaffected. The silk mark is in the right place, so the board itself carries a correct pin-1 indication. The impact is limited to assembly drawings made from F.Fab, and the reviewer's "minor, optional" rating is accurate.
- corrected fix: Optional. In footprints.py footprint(), replace the plain F.Fab box with an outline that has a chamfered pin-1 corner. For example, cut the top-left corner by min(0.25, body_x/4) using five lines instead of four. This fixes every footprint generated through that path, not just DRL0008A.

## 19. [minor, verifier medium] Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical: No maker part or mating programmer named for the JTAG header

- problem: The header has no maker part number. Its pin order (3V3, GND, TCK, TDO, TDI, TMS) is the project's own, not any programmer's standard pinout. So the footprint can only be compared with a generic 2.54 mm header, and every programmer will need flying leads wired by hand to match.
- evidence: bom.py lines 368-369: '2.54 mm pin header (no maker's part named)'. circuit.py line 1065: 'The order of the header's pins is ours: no reference, design decision.' datasheet-log.md, block 2. The footprint's 1.0 mm drill and 2.54 mm pitch do fit a typical part (Samtec TSW p1 pitch, p2 hole 1.02 +-0.03 mm).
- fix: Pick a part (for example a Samtec TSW-106 or similar .025" square-post header), add it to the BOM and the datasheet log, and name the programmer it is meant for. Print the pin names on the silkscreen next to the header.
- verifier: I could not refute the facts. As a footprint defect, though, the claim fails. What is actually missing is a part number, a choice of programmer, and a silkscreen label.

Checked:
- **The facts are true.** board/dual/circuit.py lines 1063-1067 set the header to pin 1 MOD_3V3, then GND, JTAG_TCK, JTAG_TDO, JTAG_TDI, JTAG_TMS. The same lines say the pin order is "ours: no reference, design decision". bom.py line 369 returns "2.54 mm pin header (no maker's part named)", priced from a $0.10 placeholder (line 322). datasheet-log.md line 1317 repeats "in our own order". fpga/dual/README.md section 4 says loading is "NOT DONE, and no tool has been chosen", so no programmer is named anywhere.
- **No pin labels on the board.** dual.kicad_pcb has only four gr_text items ("J2 PIN 1", "J2 (J13)", "J1 (J12)", "MODULE"). Nothing labels the JTAG pins, so the fix's silkscreen point holds.
- **The footprint itself is fine.** The KiCad library footprint has 6 pads at 2.54 mm pitch, pad 1 square, pads 1.7 mm across, drill 1.0 mm. That is a correct generic single-row header, and nothing on the board's side is wrong.

Weak points in the reviewer's case:
- **Samtec figures not checkable.** The quoted TSW numbers (hole 1.02 +-0.03 mm) cannot be checked here: there is no Samtec datasheet in docs/datasheets. They only support the point that the footprint fits.
- **"Flying leads" is not supported.** The claim that every programmer will need hand-wired leads cites no programmer pinout. No programmer documentation is in docs/datasheets, so there is no shown standard 1x6 JTAG order to compare with.
- **Already logged by the project.** The custom order is recorded as a design decision, which CLAUDE.md allows. What is still missing is the part number, the programmer choice and the silkscreen labels, so this is real but minor.
- corrected fix: Treat this as a BOM and documentation gap, not a footprint fault; leave the footprint as it is.
1. Name a maker's part for a 1x6 header with 2.54 mm pitch and 0.64 mm (.025 in) square posts. Download its datasheet and check that the hole it asks for suits the footprint's 1.0 mm drill. Log the datasheet in board/datasheet-log.md and replace the "pin header" placeholder in bom.py.
2. When a loader and cable are chosen (fpga/dual/README.md section 4), write down which programmer the header is for and how its pins map to the header's pins. If that cable has a standard pinout, consider reordering the header to match it, and update the "design decision" note at circuit.py line 1064.
3. Print the pin names (3V3, GND, TCK, TDO, TDI, TMS) on the silkscreen next to the JTAG header.

## 20. [minor, verifier high] Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical: Header ground is the battery-side ground; programmer will join the PC's ground to battery negative

- problem: The module, and so this header, is on the battery side of the board. Only the CAN cable side is isolated (net names ending in _F). If a USB programmer is plugged in while the battery is connected, the computer's ground is joined to the battery negative and power ground. On the earlier channel board the same header was called out as needing an isolated programmer (decisions.md 632; STATUS.md 356-357). The dual board's notes do not say so.
- evidence: circuit.py lines 21 and 378-383: only the far (CAN cable) side of the ISO7763 is isolated. Header pin 2 is GND, and pin 1 is MOD_3V3 from the module itself. decisions.md line 632: 'The header was at battery potential and needed an isolated programmer'.
- fix: Write the rule down next to the header and in LAYOUT.md or STATUS.md: program only with the battery disconnected, or through a USB isolator. Consider a silkscreen note.
- verifier: I tried to refute this and could not. The footprint's geometry is not what is in question: this is a gap in the notes, and the evidence for it holds.

- **The header's ground is battery negative.** In board/dual/circuit.py, lines 1066-1067 draw the JTAG header with pin 1 = MOD_3V3 and pin 2 = GND. Line 1167 connects "BATTERY -" to net GND. Lines 20-21 of the docstring say only nets ending in _F (+5V_F, GND_F), plus CANH and CANL, are on the far side of the isolator. So the header sits on the battery side.
- **There is no other way to program the module.** Lines 1063-1065 say the module has no USB of its own and that is why the header exists. Line 666 says this board has no USB socket. features.md line 208 says the same. So a USB-JTAG programmer on this header is the only way to load the FPGA, and its ground (the PC's) is joined to battery negative and power ground.
- **The earlier board treated this as a requirement.** decisions.md row k (line 632) says "The header was at battery potential and needed an isolated programmer". STATUS.md lines 356-357 repeat it. Those notes are about the old channel board, whose header the USB-C socket later replaced.
- **The dual board's notes do not say it.** I searched board/dual/LAYOUT.md, board/STATUS.md, board/features.md, fpga/dual/README.md (section 4, line 189, mentions only the header), the OPEN list in circuit.py (line 1274 onward), and the comment by the header (lines 1063-1065). None of them requires an isolated programmer or a disconnected battery.

Severity "minor" fits. It is a missing note and a bring-up hazard (ground currents through the programmer's USB ground and the PC, especially with an earthed scope or charger also attached), not a fault in the circuit or the footprint. The suggested fix is reasonable.
- corrected fix: Next to the header in board/dual/circuit.py (lines 1063-1067), and in board/dual/LAYOUT.md or STATUS.md, write: "Programming header J (JTAG) is at battery potential (pin 2 = GND = BATTERY -). Program with the battery disconnected, or through a USB isolator." Optionally add a silkscreen note by the header, and add an OPEN entry until it is on the board.

## 21. [minor, verifier high] Diode_SMD:D_SMB: The symbol is a two-directional TVS, but the parts fitted are one-directional

- problem: Both parts use Device:D_TVS. KiCad describes this symbol as a 'Bidirectional transient-voltage-suppression diode', with pins named A1 and A2. SMBJ5.0A and SMBJ58A are one-directional parts. So the schematic does not show which end is the cathode, and an ERC or a reviewer cannot check the polarity from it. Only two things set the polarity: circuit.py's comment that pin 1 is the cathode, and KiCad's footprint convention. The polarity matters: fitted backwards, D4 conducts forward across VBUS (the datasheet allows 100 A forward for only 8.3 ms, p1). The symbol could also lead someone to fit a two-directional SMBJ58CA in its place without noticing.
- evidence: /usr/share/kicad/symbols/Device.kicad_sym, symbol D_TVS (line ~39048): Description 'Bidirectional transient-voltage-suppression diode', pins 1 'A1' and 2 'A2'. Vishay 88392 p1: 'For bidirectional devices use CA suffix'; 'Polarity: for unidirectional types the band denotes cathode'. board/dual/circuit.py lines 1099 and 1169 put lib_id Device:D_TVS on SMBJ5.0A and SMBJ58A.
- fix: Use a one-directional TVS symbol with pins named K (1) and A (2), for example a copy of KiCad's Device:D_Zener-style TVS kept in the project library, so that the schematic shows the cathode on +5V_F and VBUS. The net mapping is right as it stands; this changes only what the schematic shows.
- verifier: I could not refute any of the reviewer's facts. This is a minor problem in how the schematic shows the parts. The footprint is fine, and so are the pad-to-net connections.

- **The symbol is the two-directional one.** In /usr/share/kicad/symbols/Device.kicad_sym, symbol "D_TVS" (line 39048) has the Description "Bidirectional transient-voltage-suppression diode". Its pins are named "A1" (number 1) and "A2" (number 2), so neither end is marked as the cathode. The variants D_TVS_Filled, D_TVS_Small and D_TVS_Small_Filled are the same symbol drawn differently, not one-directional versions.
- **Both parts use it.** board/dual/circuit.py line 1099 gives SMBJ5.0A {1: +5V_F, 2: GND_F} and line 1169 gives SMBJ58A {1: VBUS, 2: GND}, both with lib_id Device:D_TVS and footprint Diode_SMD:D_SMB. The schematic board/dual/kicad/dual.kicad_sch places Device:D_TVS twice (lines 13043 and 13089).
- **The parts are one-directional.** docs/datasheets/vishay_smbj.pdf (Vishay 88392, rev. 09-Jan-2024), p1, says "For bidirectional devices use CA suffix (e.g. SMBJ10CA)" and "Polarity: for unidirectional types the band denotes cathode end". It also gives a peak forward surge current IFSM of 100 A for 8.3 ms, "unidirectional only". Without the C, SMBJ5.0A and SMBJ58A are one-directional.
- **Only the pad numbers set the polarity.** circuit.py line ~535 says so itself: "Pad 1 is the cathode: KiCad's convention for its diode footprints, not read from a document."

Two things make it less serious, and the reviewer did not mention either:
- The connections are correct: pad 1, the cathode, is on +5V_F and on VBUS.
- board/dual/check.py lines 311-312 already state that the surge diode's cathode, pad 1, is on the far side's 5 V. Some kind of polarity check exists, at least for the CAN diode, though it cannot use the symbol's pin names.

So the defect is what the reviewer says. The schematic draws a two-directional symbol for one-directional parts. Polarity cannot be read from the symbol, and someone could swap in an SMBJ58CA without anything in the drawing looking wrong.

Severity is minor. It changes how the schematic reads and how hard it is to get wrong at assembly, not the netlist. The task called this a footprint defect, but it is about the symbol; the footprint itself is fine.
- corrected fix: Keep the net mapping as it is. Change only the symbol. KiCad's Device library has no one-directional TVS symbol. Either use Device:D_Zener (its pins are named K and A; check that pin 1 is K before relying on it), or put a one-directional TVS symbol in the project library with pin 1 named K and pin 2 named A. Record the choice and its source in board/datasheet-log.md: the cathode is the banded end (Vishay 88392 p1), and pad 1 of Diode_SMD:D_SMB is the cathode (a KiCad convention, logged as "no reference, design decision"). Add a check in board/dual/check.py that pin K of each SMBJ is on +5V_F or VBUS, and that the value has no "CA" suffix, so swapping in a two-directional part would be caught.

## 22. [minor, verifier high] Diode_SMD:D_SMB: The pads reach 0.6 mm further out than Vishay's reference span

- problem: Vishay's mounting-pad layout gives 5.59 mm (0.220 in) overall, marked REF. KiCad's pads run 6.8 mm end to end, about 0.6 mm further out at each end. Every dimension Vishay sets as a limit is met (pad length at least 1.52 mm, pad width at least 2.18 mm, gap at most 2.159 mm). The extra length makes a larger toe fillet and costs about 1.2 mm of board length per part. It is not a fault, but it is a departure from the maker's picture.
- evidence: Vishay 88392 p5, 'Mounting Pad Layout': 0.060 (1.52) MIN, 0.086 (2.18) MIN, 0.085 (2.159) MAX, 0.220 (5.59) REF. D_SMB.kicad_mod: pads at (+/-2.15, 0), size 2.5 x 2.3, so the outer edges are at +/-3.40 mm.
- fix: None needed. If board space is short, a pad length of about 1.7-1.9 mm with the same 1.8 mm gap would meet Vishay's REF span.
- verifier: I could not refute the facts. I checked each one against its source.

Datasheet: docs/datasheets/vishay_smbj.pdf, document 88392, rev 09-Jan-2024. I rendered page 5 at 150 dpi to read the drawing. "Mounting Pad Layout" gives:
- pad height (across the part) 0.086 in (2.18 mm) MIN
- pad length (along the part) 0.060 in (1.52 mm) MIN
- inner gap 0.085 in (2.159 mm) MAX
- outer edge to outer edge 0.220 in (5.59 mm) REF

The drawing places these as the reviewer says.

Footprint: /usr/share/kicad/footprints/Diode_SMD.pretty/D_SMB.kicad_mod has pads "1" and "2" at x = -2.15 and +2.15, each 2.5 x 2.3 mm. So:
- gap = 2 x (2.15 - 1.25) = 1.8 mm, which is under the 2.159 mm maximum
- pad length 2.5 mm, over the 1.52 mm minimum
- pad width 2.3 mm, over the 2.18 mm minimum
- span = 6.8 mm, which is 1.21 mm longer than 5.59 mm, about 0.6 mm at each end

Circuit: board/dual/circuit.py line 80 maps "smb" to Diode_SMD:D_SMB. The note near line 533 already records pads 2.5 x 2.3 with a 1.8 mm gap and says "it fits" against the MIN/MAX limits. It does not mention the REF span.

So the claim is accurate as stated. It is a departure from Vishay's picture, not a fault. The reviewer says this too: minor, fix "none needed". REF is a reference dimension, not a limit. On the same page the package drawing gives the lead tip-to-tip length as 0.220 (5.59) MAX, 0.205 (5.21) MIN. Vishay's REF span therefore equals the longest part's lead span, which leaves no toe fillet on a maximum-size part. KiCad's extra 0.6 mm per end is a deliberate toe allowance, so leaving the footprint unchanged is reasonable.

One flaw in the proposed fix: a pad length of 1.7 mm with a 1.8 mm gap gives a span of only 5.2 mm. That is shorter than the leads of most parts (5.21 to 5.59 mm, p5), so their toes would hang past the pads. Only about 1.9 mm (span about 5.6 mm) meets the REF span and still covers a maximum-length part. The corrected fix below reflects this.

Not covered: pad 1 as cathode, paste and mask, the courtyard, and whether 1.2 mm of board length actually matters anywhere in the dual layout.

I wrote only a page render, in /tmp/claude-1000/s/375823816851/scratchpad/fpcheck/smb/. No project files were changed.
- corrected fix: None needed. KiCad's longer pads add a toe fillet and meet every MIN/MAX limit on Vishay 88392 p5. If board length is short, shorten the pads to about 1.9 mm (not 1.7 mm) and keep the 1.8 mm gap. That gives a span of about 5.6 mm, which meets the 5.59 mm REF span and still covers the longest lead span the package drawing on p5 allows (0.220 in, 5.59 mm MAX). A 1.7 mm pad gives only 5.2 mm, shorter than the leads of most parts (5.21 to 5.59 mm).

## 23. [minor, verifier medium] Diode_SMD:D_SMB: The surge ratings assume 5 x 5 mm of copper at each terminal

- problem: The 600 W peak pulse rating and the 100 A forward surge rating are both footnoted 'Mounted on 0.2" x 0.2" (5.0 mm x 5.0 mm) copper pads to each terminal'. The footprint's pads are 2.5 x 2.3 mm. To earn the ratings that circuit.py relies on, the layout must join each pad to at least that much copper.
- evidence: Vishay 88392 p1, Maximum Ratings: PPPM 600 W carries notes (1)(2); IFSM 100 A carries note (2); note (2) is 'Mounted on 0.2" x 0.2" (5.0 mm x 5.0 mm) copper pads to each terminal'.
- fix: In layout, join D4's pads to the VBUS and GND pours, and D3's pads to the +5V_F and GND_F pours, with at least 5 x 5 mm of copper each (for example with solid zone connections rather than thermal spokes). If wanted, add a layout check that finds this.
- verifier: I could not refute the facts. In docs/datasheets/vishay_smbj.pdf (Vishay 88392, rev. 09-Jan-2024), page 1, Maximum Ratings: PPPM 600 W carries notes (1)(2), and IFSM 100 A (unidirectional) carries note (2). Note (2) reads "Mounted on 0.2" x 0.2" (5.0 mm x 5.0 mm) copper pads to each terminal". Fig. 1 on page 4, the peak pulse power curve, carries the same "0.2 x 0.2" (5.0 x 5.0 mm) Copper Pad Areas" label.

The footprint /usr/share/kicad/footprints/Diode_SMD.pretty/D_SMB.kicad_mod has pads 1 and 2 at ±2.15 mm, each 2.5 x 2.3 mm, which is well under 5 x 5 mm. board/dual/circuit.py uses both ratings:
- line 529: "600 W peak, p1" for the SMBJ5.0A
- lines 530-533: "100 A for 8.3 ms: TVS p1"
- line 1154: "a 5 W part, 600 W for 1 ms only, TVS p1" for the SMBJ58A

Nowhere in circuit.py, layout.py or LAYOUT.md is the copper condition recorded. layout.py places the bus diode "astride" the entry copper (line 449), so it may already have large pours. The far-side SMBJ5.0A at (13.5, 90.8) (line 563) has nothing that ensures it.

Caveats, which are why this is minor and not a footprint error:
1. The footprint itself is correct. circuit.py lines 534-535 already check it against Vishay's page 5 land pattern. The requirement belongs to the layout: copper joined to the pads, not bigger pads.
2. In practice the 1 ms rating depends mostly on the die. But Vishay states it only under that copper condition, and the project rule is to cite the datasheet, not general knowledge.

A related point the reviewer missed: "a 5 W part" at circuit.py line 1154 is also conditional. Page 1 gives PD 5.0 W only "on infinite heatsink at TA = 50 °C". Page 3 gives RθJA 100 °C/W "on minimum recommended pad layout". That is about 1.25 W from TJ 150 °C at TA 25 °C. This matters more, because that comment imagines the diode conducting steadily at 64.4 V.
- corrected fix: This is a layout requirement, not a footprint change. Keep Diode_SMD:D_SMB.

1. In circuit.py, next to each SMBJ, record that the 600 W PPPM and 100 A IFSM ratings hold only with 5.0 x 5.0 mm of copper on each terminal (TVS p1, note 2; Fig. 1 p4).
2. In layout, join D4's pads (VBUS, GND) and D3's pads (+5V_F, GND_F) to at least that much copper on their own layer. Use solid zone connections, not thermal spokes.
3. Optionally, add a layoutcheck.py test that measures the copper joined to each pad, with a planted violation.
4. Also correct the comment "a 5 W part" at circuit.py line 1154. Vishay gives PD 5.0 W only on an infinite heatsink at TA 50 °C (p1). It gives RθJA 100 °C/W on the minimum pad layout (p3), which is about 1.25 W at 25 °C ambient. So steady conduction at 64.4 V is far less tolerable than the comment implies.

## 24. [assembly-risk, verifier high] Connector_Wire:SolderWire-6sqmm_1x01_D3.5mm_OD7mm: No + / - marking on the silkscreen at the battery pads; a reversed battery destroys the board

- problem: The footprint prints only the reference designator on F.SilkS. On this board that is 'J15' and 'J16'. The values 'BATTERY +' and 'BATTERY -' sit on F.Fab, which is not printed. The board itself prints no polarity text anywhere near (98..108, 6.5). Whoever solders the leads therefore sees two identical 7 mm pads labelled J15 and J16. circuit.py says a battery connected the wrong way round destroys the board: nothing on it stops reverse current.
- evidence: In board/dual/kicad/dual.kicad_pcb, J15 and J16 carry Reference on F.SilkS and Value on F.Fab. The only gr_text items on the board are 'J2 PIN 1', 'J2 (J13)', 'J1 (J12)' and 'MODULE'. circuit.py lines 1158-1160 (a reversed battery destroys the board). board/dual/layoutcheck.py checks silk only for 'PIN 1' marks and dots, not battery polarity.
- fix: In layout.py, add large F.SilkS '+' and '-' (or 'BAT+' and 'BAT-') beside J15 and J16, on both sides if the leads can be fitted from the back. Consider a check in layoutcheck.py that both marks exist and each sits within a few mm of the right pad.
- verifier: I tried to refute this and could not. Every part of the claim held when I checked it.

1. The library footprint (/usr/share/kicad/footprints/Connector_Wire.pretty/SolderWire-6sqmm_1x01_D3.5mm_OD7mm.kicad_mod) puts only "Reference" on F.SilkS. Value, the outline circle and the ${REFERENCE} copy are all on F.Fab, and the other silk property (KiLib_Generator) is hidden.

2. I loaded board/dual/kicad/dual.kicad_pcb with pcbnew:
   - J15 (at 98, 6.5) shows "J15" on F.Silkscreen at y 1.58. Its "BATTERY +" is on F.Fab at y 11.2.
   - J16 (at 108, 6.5) shows "J16" on F.Silkscreen. Its "BATTERY -" is on F.Fab.
   - No other footprint within x 88..118, y < 16 carries any text.
   - The board has four gr_text items in all: "J2 PIN 1", "J2 (J13)", "J1 (J12)" and "MODULE", all near y 91..105, far from the battery pads. None of them is a polarity mark.

3. layout.py has a text helper (around line 290), but nothing in it writes a BAT/+/- mark. layoutcheck.py (lines 311-315) checks silk only for "PIN 1" text and dots.

4. circuit.py (the block ending at line 1160) says a battery the wrong way round destroys the board and that nothing on it stops this. features.md row 4 lists the same as an open item.

The only clue on the bare board is that the + pad feeds the fuse below it. That is not a marking a builder can rely on. The two pads are identical 7 mm pads with nothing to tell + from -, and a reversal is destructive, so this is a real assembly risk.

The datasheet citation does not apply here: this is a silkscreen question, not a dimension question. No datasheet was downloaded.
- corrected fix: In layout.py, where the two battery pads are placed (around lines 445-446, using the existing text helper near line 290), add large F.SilkS marks: "+" or "BAT+" beside J15 at (sx+6, 6.5), and "-" or "BAT-" beside J16 at (sx+16, 6.5). Use a size of about 2-3 mm. The leads are 6 mm² wires in through-holes, so they can be fitted from the back too; put the same marks on B.SilkS, mirrored. Keep the marks off the bare pads, since silk does not print on exposed copper: place them beside or below each 7 mm pad. Then add a check in layoutcheck.py that each mark exists and lies within a few mm of the pad on the right net (BATT_P for +, GND for -). Following the project's rule for new checks, also add a planted case that moves or swaps a mark and confirms the check fails.

## 25. [minor, verifier high] Connector_Wire:SolderWire-6sqmm_1x01_D3.5mm_OD7mm: The wire catalogue is in docs/datasheets but not logged, and the parts carry no datasheet

- problem: The pad's size depends on the wire's size. The source of that size is the Staubli catalogue, which is already downloaded. It has no entry in board/datasheet-log.md, and the two J parts have no datasheet field in circuit.py. CLAUDE.md asks that each downloaded datasheet be logged.
- evidence: grep of board/datasheet-log.md finds no 'staubli' or 'FLEXI'. circuit.py lines 1166-1167 have no datasheet= on either J part. The library footprint's descr cites the catalogue's p11.
- fix: Log the catalogue (p11, p12, p20, p27) in datasheet-log.md against J15 and J16. Add it to the DS table in circuit.py once a wire part is chosen.
- verifier: I could not refute the logging gap. Everything below was checked read-only.

1. The catalogue is in the datasheet folder: /home/elliot/Projects/fpga-motor-controller-board/docs/datasheets/staubli_flexi_cab-main-11014119.pdf (4,236,462 bytes, SHA-256 starts 5892cfa74f04a10b).
2. /home/elliot/Projects/fpga-motor-controller-board/board/datasheet-log.md never mentions it. A search for staubli, FLEXI, Multi-Contact, CAB-Main or 11014119 finds nothing, in the Documents table or anywhere else. The only related line (around line 1420) lists the battery leads soldered to two pads ("KiCad's 6 mm² wire pad") under "No reference, design decision". It names no source for the pad's size.
3. /home/elliot/Projects/fpga-motor-controller-board/board/dual/circuit.py lines 1166-1167 confirm both J parts ("BATTERY +" on BATT_P, "BATTERY -" on GND) use FP["wire6"] = Connector_Wire:SolderWire-6sqmm_1x01_D3.5mm_OD7mm and have no datasheet= field.
4. The library footprint's descr cites the Staubli/Multi-Contact catalogue at page 11 as its size source. I read page 11 with pdftotext: the FLEXI-2V 6,0 row (60.7035) gives a 6.0 mm² conductor, 3.5 mm conductor diameter and 7.0 mm outer diameter. That matches the footprint's D3.5mm and OD7mm, so the footprint itself is correct. Only the logging is missing.
5. CLAUDE.md says datasheets kept in docs/datasheets are to be logged in board/datasheet-log.md. A downloaded file with no entry breaks that rule.

Caveats that reduce the claim:
- The file was written at 2026-12-10 14:19:41, minutes before the log's last change (14:24). It was almost certainly fetched by a reviewer in this same audit workflow, which allows downloads. So the gap is new, not an old project omission.
- This is not a footprint defect. The pad geometry is right.
- The "no datasheet= field" half is not a defect on its own. The two parts are bare copper pads with no part chosen, which the log already records as a design decision. The reviewer's own fix says to add the DS entry only once a wire is chosen.

Severity: minor or nit.
- corrected fix: Add a row for the catalogue to the Documents table in board/datasheet-log.md: Staubli FLEXI cable catalogue CAB-Main-11014119-en, fetched 2026-12-10 during the review, SHA-256 starting 5892cfa74f04a10b. Then add to the battery-pad entry: the KiCad footprint SolderWire-6sqmm_1x01_D3.5mm_OD7mm takes its 3.5 mm conductor and 7.0 mm outer diameter from catalogue page 11, row FLEXI-2V 6,0 (60.7035). This has been checked against the catalogue. Cite p12, p20 and p27 only after reading them. Leave J15 and J16 without datasheet= in circuit.py until an actual wire or lead part is chosen, because a bare pad has no maker's datasheet.

## 26. [minor, verifier high] dual:BelFuse_0ACH_12.3x4.5mm: Fuse copper below the maker's minimum (already OPEN in LAYOUT.md)

- problem: The footprint matches the maker's drawing. What does not meet Bel's note is the copper around it. Bel recommends 6 oz copper with a trace at least 33 mm wide for 80 to 100 A. The board has 2 oz outer layers, and about 1.68 mm² of copper cross-section at the fuse, about 24 % of what Bel asks for. A fuse with too little copper runs hotter, so it carries less than its curves say and may open early under the 61.7 to 95 A battery currents.
- evidence: Datasheet p3, under the pad layout: '80A-100A: Recommend trace thickness is 6oz; the minimum trace width is 33mm'. board/dual/LAYOUT.md line 34 (outer layers 70 um / 2 oz) and lines 86-89 (OPEN: 1.68 mm² at the fuse, 24 %). circuit.py line 1134 notes the same cost.
- fix: Not a footprint change. This is an open layout decision for the owner, with the options already listed in LAYOUT.md lines 86-89: wider pours either side, a bus bar or wire soldered across, heavier copper, or moving the fuse off the board. It is listed here so the footprint review does not read as a full pass on the fuse's installation.
- verifier: I could not refute it. Every factual claim checks out against the sources, but it is a layout item the project already tracks, not a footprint defect, and the finding says so itself.

- **Datasheet.** I rendered page 3 of docs/datasheets/belfuse_0ach.pdf at 150 dpi, because pdftotext gets nothing from the drawing. Under "Recommended pad layout" it says, word for word: "80A-100A: Recommend trace thickness is 6oz; the minimum trace width is 33mm". The line above it says 3 oz and 22 mm for 60 to 70 A. The part in circuit.py line 1168 is 0ACH-K100, which the page 3 FGNO table lists as the 100 A rating, so the 80 to 100 A row is the one that applies.
- **Board copper.** board/dual/LAYOUT.md line 34 gives the outer layers as 70 um and the inner layers as 35 um. Lines 86-89 mark the fuse copper as OPEN: 1.68 mm2 against 6.93 mm2, which is 24 %. Line 67 gives the 1.68 mm2 as 9.6 mm across three layers. The arithmetic holds: 9.6 mm x (70 + 70 + 35 um) = 1.68 mm2, and 6 x 35 um x 33 mm = 6.93 mm2. layoutcheck.py lines 59-60 and 260-274 compute this same comparison and report it as still open rather than as a pass.
- **circuit.py.** Line 1133 records the same cost: "Bel asks for 6 oz copper at least 33 mm wide at 80 to 100 A (FUSE p3). A layout cost."

Limits and caveats:
- I did not rerun the copper measurement on the .kicad_pcb myself. The 1.68 mm2 figure comes from LAYOUT.md and the layoutcheck.py code, and its arithmetic is consistent.
- Comparing summed cross-sections across three layers is the project's own reading. Bel gives a thickness and a width, not an area.
- Bel does not say how much the rating drops with less copper. So "may open early" is plausible but not quantified by the maker; LAYOUT.md says the same.
- The footprint matches Bel's pad layout: the file's description cites page 3, and the page shows 4.4 x 5.8 mm pads, 13.8 mm across the outer edges and 4.7 mm between them. The finding agrees with that.

Verdict: real, minor, and not a footprint fault. It is an already-open layout decision for the owner. Only the footnote framing needs a correction: the rating proper is in "Corrected fix" below.
- corrected fix: No footprint change. Keep this as the already-open layout decision in board/dual/LAYOUT.md lines 86-89, which is the owner's to settle. Rate it a layout note, not a footprint defect.

