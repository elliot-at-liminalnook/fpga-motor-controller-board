# Footprints can pass connectivity and still fail assembly

**Use the `e631886711e3` result with the [actual component audit](../qualification/REPORT.md).** All 318 selected orientation checks agreed. These include 173 checks of the order in which pin numbers run around a package. The selection excludes symmetric commodity parts, wire pads, test points and holes. The separate component report includes every placement and exclusion. A passing orientation check cannot establish solder transfer or contact after a placement error.

The transistor comparison matched 16 mask patterns and 800 paste openings to the Infineon drawing within 0.008 mm. All 120 module contacts agreed within 1.47 µm after translation. The adapter rejected all ten deliberately broken examples, including a reversed diode, swapped sockets, mirrored contacts, a gate short and wrong paste. Keep the [module seating](../qualification/SOCKETS.md) and [lead alignment risks](../qualification/LEADS.md) open.

Run `board/rev-b/independent/run.sh orientation` and `python3 -B board/rev-b/independent/tests_drawings.py`. The first program reads the actual PCB. The second keeps examples of the earlier dimensions.

[KiCad Chirality](https://github.com/rune-lynx/kicad-chirality) by Keith and Rune Lynx Claude, Apache-2.0, parses the embedded footprints. The [adapter](orientation_run.py) invokes its unmodified winding check for packages with a meaningful circuit of numbered pins. For connectors it sends each row of pad positions to the upstream row checker. All views face the component side. Comparing a top view to a bottom view would reverse the result.

An independent [drawing transcription](drawings.py) computes local pin positions, dimensions, selected mask and stencil openings and through holes. It imports no footprint or routing code. The 0.0005 mm coordinate tolerance covers rounding of CAD entries. **It is not a fabrication tolerance.** Package pin order on chip bodies, input versus output pins and functional wiring also need [the separate connection log](../datasheet-log.md). DRC, the PCB design rule check, cannot detect a wrong hole pitch repeated in both the library and PCB.

## Problems reproduced on the December 13 board

The initial run used `75b745b`, SHA-256 `35bb12746aac8374a7c92bdd2e32d601b769cddbd9ddfd4fb957500484b05e58`. All 242 orientations passed, including 172 winding checks. Of the original 199 custom placements across 28 electrical footprints, every one was checked. Adding four module holes, a 29th type, gives 203. The complete comparison includes 246 positions. Symmetric standard chip resistors and capacitors, beads, thermistors in resistor packages, single wire and test pads and chassis holes do not have a winding. No assembly conclusion follows for those 911 positions.

| Drawing | Earlier design | Correction or remaining question |
|---|---|---|
| [Würth jack](https://www.we-online.com/components/products/datasheet/7499010121A.pdf), page 1 | Shield clip holes 15.80 mm apart, outside 16.00 ± 0.10 mm | Move each out 0.10 mm. Keep all twelve signal and LED holes and the locating pegs. Confirm panel fit. |
| [Infineon power transistor](https://www.infineon.com/assets/row/public/packages/202/footprint_download/infineon-pg-hsof-8-1-fpd-pdf-footprint-en.pdf) | 16 rectangular tab openings totaling 55.44 mm² | Use 42 round 1 mm openings totaling 32.99 mm² and eight 2.70 × 0.80 mm lead openings. The former area was 68% larger at equal foil thickness. Follow [the corrected mask and row order](../qualification/TOLL.md). Qualify the resulting wetting, voids and heat transfer. |
| [Regulator DDA0008B](https://www.ti.com/lit/ds/symlink/lm5013.pdf#page=36) | Library used a different DDA drawing with a 2.60 × 3.10 mm mask and paste opening | Keep the 2.95 × 4.90 mm copper pad. Match the current 2.71 × 3.40 mm openings at 125 µm. A planted via exposed a blind spot in [the solder check](../solder.py) for unnumbered mask-only windows. |
| [Ethernet chip RMQ0024A](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=97) | 0.675 mm extended lands and a 1.53 mm square stencil opening | Use the 0.45 mm leads on 2.95 mm centers and 1.71 mm stencil opening over a 1.90 mm ground pad at 100 µm. The tab opening now covers 81% by area before transfer losses. |

The opening changes reduce uncertainty in solder quantity. Extra area in a library land is not by itself evidence that a joint would fail. [The actual drawing register](../datasheet-log.md#drawing-checks-after-routing--december-13) records original sources and document revisions.

## Corrected board

A new ERC, full circuit and PCB comparison, through-hole spacing and solder checks passed on board SHA-256 `097f0c78203dc0840803454ba6e3f0db866b7b382c8a96dbaca1bcdf82923ad4`. The same 246 positions passed the orientation and drawing screen, now including 207 positions in 32 project footprints. Four commercial-library placements moved to three new project footprints. No pin assignments changed. The [new land definitions](../lands.py) use the listed drawings directly.

The first transcription placed the stencil on the wrong side of the transistor datum in the checker. A later correction caught that error but still reversed the order of rows on both the checker and the board. [Infineon's original vector outlines](../qualification/TOLL.md) now provide a separate comparison. The corrected order from the lead edge is 8, 8, 6, 6, 6, 8.

## Connector and polarity evidence

The [Sipeed source](../../../board/dual/compare_module.py) includes both sockets on a reference board. Independent code inside [the orientation case](case_orientation.py) reads the production positions with KiCad. It compares 120 contacts as a single arrangement after only translating their common center. Error was at most 1.47 µm against a 20 µm screening allowance for export rounding. Four mounting centers agree to within 1 µm of their nominal location. Swapping J1 and J2 fails. The upper board socket carries Sipeed J2. Align by the module designation. Housing tolerances, screw choice and assembled connector height remain open.

Other failures planted in disposable data include a mirror, a 180° turn that preserves winding, a reversed JST row, a smaller exposed pad on the wrong net and a short between gate and source. Only the two brake return devices intentionally tie their gate to source to use the body diode. The check requires the exact nets for both exceptions.

## Drawing coverage

[The code](drawings.py) associates every inspected footprint with the PDF and page that supplied the geometry. The resulting record includes all compared coordinates and the [source hashes](README.md#dependencies-and-credit). Key references beyond the four changes include

- TI ADS7038 pp84–85, AMC1306M05 p42, UCC21750 p53, UCC14141-Q1 p54, TPD2E007 p14 and TPD4E05U06 p29. Check both the pin count and the copper and stencil geometry of the exposed ADC ground. The 1.55 mm opening has rounded corners. Confirm the DQA0010A variant before assembly.
- JST GH pp2–3 for four contact counts, Hirose DF40 p8 for the 60-contact sockets and the Sipeed 52300 mechanical drawing. The 0.18 × 0.62 mm socket paste reduction is a project choice.
- TDK B40910 pp5 and 9 for polarized capacitors, Bourns CSS2H-2512 p2 for current shunts, SRP1265A p1, SRP4020TA p1, SRR1208 p1 and SRP7028A p2 for inductors. The two shunt sense fingers are local copper connections. Their millivolt accuracy needs separate checks.
- Vishay V10P10 pp1 and 4, SiTime SiT1602B pp2 and 11, Nexperia BAS21H p2, BAT54H p1 and onsemi BZX84C. Only terminal order and polarity are tested on the small generic diode lands.

Consult the assembly process review before accepting any stencil. TDK suggests 200 µm paste at the capacitor feet, and TI examples use 100 or 125 µm foils. One unqualified uniform thickness cannot establish solder volume across these cases. Confirm local steps or supplemental deposition, registration, minimum web, paste release, void acceptance and inspection access with an assembler before release.

## Drain diode revision

On PCB `b87a0743` the 12 new SOD-323 positions use the [Vishay drawing](../datasheet-log.md#changing-all-twelve-phase-fault-circuits--december-13). Seven negative controls included a reversed drain diode. The run covered 246 of 1,169 positions including 219 from all 33 custom types. In that population 242 received orientation checks, including 172 winding checks. The remainder of the board still needs assembly review. The solder process hold and physical fit checks remain.

## All 47 KEMET ceramic capacitors now have explicit drawing checks

The [new footprints](../qualification/LANDS.md) on PCB `8cd909eb` pass the dimensional checks with the stated 0805 pitch exception. The manufacturer’s unchanged 0805 suggestion fails the traction clearance at four positions. Assembly approval remains open. The orientation adapter checked 293 positions including 266 custom placements across 36 types. It ran 289 orientation tests, 172 of them winding checks. Row order on symmetric chips is a geometry test only. No electrical polarity is implied.

The [separate chip screen](../qualification/README.md) reads the original component-body and electrode tolerances. Its 847 positions include the same 47 capacitors. Do not add the two coverage counts.

## The December 14 checks also catch incorrect Ethernet paste

**All nine deliberate faults were detected** on board `da3ea6a0ca8555017c80049064810208ca8bd9a1de0f75b7fb0774c84fb7126e`. The [Texas Instruments review](../qualification/TI.md) flagged two stencil errors that can survive a width and pitch check. The checker now rejects a full-height opening on U2402 pin 3 or 8 and a square corner land on U2401. The independent tests use private copies of the real board. The 120 module contacts still agree within 1.47 µm. Review the actual stencil with the assembler.
