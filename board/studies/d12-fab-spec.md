# Owner decision study d12: the fabrication spec

Written 2026-12-10, read-only. Nothing was run but two small arithmetic lines (marked). Nothing was ordered,
uploaded or sent. Two board makers' public capability pages were read on 2026-12-10 through a web-fetch tool. Their
text is not stored in the project, and the figures below are **not yet in `docs/reference/fabricators/limits.json`**.
The tool returns a summary made by a small model, so treat every maker figure here as "to be re-read in Firefox and
logged" before it decides anything.

## The question, in one sentence

What must the board order say about the copper, the pad finish, the holes under soldered pads, the solder-paste
stencil and the alignment marks, and which maker's limits does the board have to meet?

## Why it matters, in plain words

A board maker builds exactly what the order says, and falls back on its own defaults for anything the order leaves
out. Today the order would say almost nothing:

- The board file has **no stack-up** (no list of layers and copper thicknesses). The 2 oz outer / 1 oz inner choice
  lives only in `board/dual/layout.py` line 109 (`STACK`) and `board/dual/LAYOUT.md` line 34.
- The board file's own setup says the holes are **not filled, not capped, not plugged** (`dual.kicad_pcb`, `(setup)`:
  `(filling no) (capping no) (plugging no)`), yet `layout.py` puts solder paste over 0.3 mm holes under each of the
  12 MOSFETs (Q1 to Q12, 90 each: `thermal_vias_filled`, `board/channel/layout.py` line 1331).
- **No finish, no stencil thickness, no fiducials** anywhere (`board/reviews/ship-readiness-2026-12-10.md`, findings
  at lines 16, 28, 58, 64, 80).

Two of the gaps change the board's safety margins, not just its looks:

- **Inner copper.** JLCPCB's page says "Finished copper weight of inner layer is 0.5oz by default". The layout's sums
  assume 1 oz inside. Channel 1's ground return already "leans on the 1 oz inner plane" and rises 16 °C
  (`LAYOUT.md`, the power copper table). Left unsaid, it would be half that copper.
- **Hole plating.** Lesson 06 assumes 25 µm of copper on each hole wall (`sim/06_heat_path/run.py` line 60,
  "assumed, typical"), and says halving it takes the worst case to 141 °C, over our 125 °C limit (README line 167).
  JLCPCB's page gives "Average Hole Plating Thickness: 18μm". See option D.

## Terms, once each

- **oz copper:** copper thickness by weight per square foot. "1 oz" is 35 µm, "2 oz" 70 µm (`layout.py` line 103).
- **Annular ring:** the copper left around a drilled hole. A via of 0.6 mm copper on a 0.3 mm hole has a 0.15 mm ring.
- **Mask bridge:** the strip of solder mask (the green coat) left between two pads. If it is too thin the maker
  removes it, and solder can run from pad to pad.
- **Surface finish:** what covers bare copper pads so they stay solderable. **HASL** (hot-air solder levelling)
  dips the board in solder and blows it off: cheap, but the pads come out domed and uneven. **ENIG** (electroless
  nickel, immersion gold) plates a thin flat nickel-gold layer. **OSP** is a thin organic coat.
- **Via in pad:** a plated hole inside a pad that gets solder. **Filled and capped:** the hole is filled (epoxy, or
  copper paste) and plated over, so the pad is solid copper again. **Plugged:** filled with solder mask only.
  **Tented:** covered by mask, not filled.
- **Stencil:** a steel sheet with openings; solder paste is wiped through it onto the pads. Its thickness sets how
  much paste each pad gets. **Area ratio:** an opening's area divided by the area of its walls; below about 0.66 paste
  tends to stay in the opening. The 0.66 figure is the one Lattice's QFN note uses (`board/channel/landpatterns.md` line
  201: area ratio 0.66 and aspect ratio 1.5 "were never exceeded"); the reason given here, that paste stays in a
  smaller-ratio opening, is general knowledge, not read from a source in the project.
- **Fiducial:** a bare copper dot the assembly machine's camera finds to learn where the board sits. **Rails:**
  strips added to the board's edge for the machine's conveyor, snapped off afterwards.
- **Bow and twist:** how far the board departs from flat.

## The options, part by part

### A. Copper weight

| Option | What it gives | Maker limits at that weight | Cost and what it blocks |
|---|---|---|---|
| A1. 1 oz everywhere | Smallest features possible (JLCPCB 0.09/0.09 mm, `limits.json`) | All three makers, as read 2026-11-25 | Phase copper resistance doubles. Phase B's 32 °C rise (`LAYOUT.md`) would roughly double, past the 40 °C limit: a rough proportional guess, not computed. **Blocks** the current power layout |
| **A2. 2 oz outer, 1 oz inner (today's design)** | Halves the phase copper's heat (`LAYOUT.md` line 36) | **JLCPCB, multilayer, 2 oz:** track/gap 0.15/0.15 mm; mask bridge needs pads 0.20 mm apart (any colour); "PTH annular ring" 2 oz: 0.254 mm or above, not said whether this covers vias. **PCBWay, 2 oz:** track/gap 7/8 mil (0.178/0.203 mm) "normal", 6/7 mil (0.152/0.178) "medium"; via ring 7 mil (0.178) normal, 6 mil (0.152) medium. Both read 2026-12-10 | Board as routed: tracks 0.15 mm (1567 of 2249 segments in the routed snapshot, ship-readiness line 24; the current `dual.kicad_pcb` is mid-layout, 96 segments, all 0.6 mm), gaps 0.2, via rings 0.15 (0.6/0.3 vias and the DRV8353's 0.5/0.2 thermal vias), DF40 pads 0.2 mm apart. **JLCPCB:** tracks and gaps at or inside the limit; the DF40's mask bridge exactly at 0.20; the via ring is **open** (0.15 against 0.254 if that row applies to vias). **PCBWay:** 0.15 mm tracks are beyond "medium"; via rings just under 6 mil. If the ring rule applies, every via grows to about 0.8/0.3 mm, which costs routing room and likely a re-route (HANDOVER 5.5, "Risks") |
| A3. 2 oz inner as well | More copper for channel 1's ground return and the VBUS share in In2 | JLCPCB offers 0.5/1/2 oz inner | Price not read. Not needed by any check today |
| A4. 3 oz or more outside (for the fuse's 6 oz, 33 mm, Bel p3) | The fuse's maker's ask | JLCPCB multilayer outer copper is "1 oz / 2 oz" only (2.5 to 4.5 oz only on 2-layer boards) | **Not orderable** at JLCPCB on 4 layers. The fuse's copper (HANDOVER S2-10) must be solved another way: pours, a soldered bar, or the fuse off the board |

Feature F (`features.md` line 404) asks for the limits of **two** makers. At 2 oz, only JLCPCB is near the board as
drawn, and with one open question. MacroFab's 2 oz page was not read.

### B. Inner copper, stated

Not really a choice: **1 oz inner must be written in the order**, or JLCPCB's default 0.5 oz applies (see "Why it
matters"). No cost figure read.

### C. Surface finish

No datasheet in `docs/datasheets` recommends a finish (searched all of them for ENIG, HASL, OSP, immersion,
"surface finish" in the text of all 58 PDFs; four matched only the word "immersion", in cleaning or flux-test
wording, and none recommends a finish. Text only: words inside drawings were not searched). So this is a design decision, guided by the makers' own rules.

| Option | Numbers | Cost | Blocks / unblocks |
|---|---|---|---|
| C1. HASL (lead-free or leaded) | Domed solder on each pad | Cheapest (price not read) | JLCPCB says "0.2mm-0.25mm BGA pad diameter requires ENIG" and, for fine exposed spacing, "ENIG only (high risk of short circuit with HASL)". Our DF40 pads are 0.2 mm wide on a 0.4 mm pitch, so 0.2 mm apart (`board/dual/footprints.py` lines 42 and 44, Hirose p8; ship-readiness line 70), the same scale. Neither rule names our case: the DF40 pads are rectangles, not BGA pads, and the HASL warning is for 1 oz traces at 0.25/0.25 mm. Risk of bridges on the module's sockets (J12, J13) |
| **C2. ENIG** | Flat pads. PCBWay normal: nickel 100 to 150 µin, gold 1 to 8 µin. JLCPCB gives no thickness | Extra (not read) | Flat enough for the DF40 at 0.4 mm pitch, the 0.5 mm QFNs (DRV8353 RGZ, pads 0.24 mm; the RTE0016C converter) and a filled-and-capped pad |
| C3. OSP | Flat, thin | Cheap | Storage life and repeated heating were not read from any source here: unverified. The board is reflowed, then the wire pads are hand soldered (ship-readiness line 100) |

### D. Holes under soldered pads ("via treatment")

Where they are: 12 MOSFETs × 90 holes of 0.3 mm = 1080 under the tabs; 12 of 0.2 mm in each DRV8353 footprint
(24); four under the 12 V regulator's pad (`layout.py` line 810). Every via on the board today is 0.6/0.3 mm
(1781 in the current file, counted).

| Option | What it does | Numbers | Cost / blocks |
|---|---|---|---|
| D1. Open (as the file says now) | Solder runs down the holes | `decisions.md` 28: "melted solder runs down open holes and can leave the joint under the MOSFET short of solder" | Free. **Blocks** a sound MOSFET joint; not acceptable with paste over the holes |
| D2. Plugged with mask | Mask in the hole | JLCPCB: plugged vias "must have no soldermask openings on either side", at most 0.5 mm | **Not usable** for holes in an open pad |
| D3. Holes only in the paste gaps (`--vias=gaps`) | Open holes where no paste is printed | `decisions.md` 28: about a fifth of the via-wall copper (worked for the old 5 × 6 mm part, not the D2PAK) | Free. Much worse heat path; not laid out or computed for the dual board |
| **D4. Epoxy filled and capped** | Pad is solid copper again | JLCPCB: "default for 6-layer and above", "Compatible with via diameters from 0.15 to 0.55 mm". **Ambiguous:** the same page uses "via diameter" for the copper ("Via diameter should be 0.1mm ... larger than Via hole size"). Read that way, the MOSFETs' 0.6 mm vias are **outside** the range (the DRV8353's 0.5 mm are inside); read as the hole, 0.3 and 0.2 are inside. Ask the maker. MacroFab lists it (`decisions.md` 28) | Extra on 4 layers, price not read (`decisions.md` 28). Heat: the same as lesson 06's model, which counts only the plating |
| D5. Copper-paste filled and capped | As D4, with a conducting fill | JLCPCB: "for applications requiring high thermal conductivity" | Dearer than D4 (not read). Adds a heat path lesson 06 does not count: margin, not quantified |

**The plating finding.** Lesson 06's worst case (one MOSFET, 60 A held still, frame 50 °C) is 110 °C at 25 µm and
141 °C at 12.5 µm (README lines 5 to 9 and 167). Scaling between those two printed points with the wall area
(resistance ∝ 1 / (t × (0.3 mm − t))), a small arithmetic line run here, not the lesson: **18 µm gives about
122 °C, 20 µm about 118 °C**. JLCPCB's stated average, 18 µm, leaves about 3 °C to the limit, before any other
unmeasured figure moves. PCBWay's "normal" band is 18 to 25 µm, and its page lists a "medium" band of 30 to 50 µm, so thicker plating can
be ordered there (price not read). The lesson's 35 µm back copper (`run.py` line 73) only sets the back island's
heat capacity (line 74, used at line 159), not any resistance: the board's 70 µm would slow the rise a little and
does not change the steady 110 °C or 141 °C.

### E. Stencil

| Option | Who asks for it | Effect on our openings |
|---|---|---|
| E1. 0.10 mm | No one asks for it: one of four rows (0.1 to 0.175 mm) in the LM5164's stencil table, which draws 0.125 (SNVSAU4D p30) | Under Hirose's figure: too little paste on the DF40 |
| **E2. 0.12 mm** | Hirose: "Thickness : 0.12mm, Aperture Ratio : DS 80%" (DF40 datasheet p21; `footprints.py` line 55 already follows it) | TI's openings are drawn for 0.125 mm (`board/channel/landpatterns.md` lines 37, 66, 96, 126): 4 % less paste, a design decision. Area ratios (arithmetic run here): DF40 0.18 × 0.62 mm opening 0.58; QFN 0.24 × 0.6 mm 0.71. The DF40 is under 0.66, but it is the connector maker's own figure. The LM5164's exposed-pad opening falls between TI's 0.125 and 0.150 rows (ship-readiness line 30), so at 0.12 mm it gets less paste than TI's table would give: not worked out |
| E3. 0.125 mm | TI's drawings; Lattice's QFN note (0.125 mm "for 0.5 mm dual-row QFN packages", landpatterns.md line 201; written for the channel board's Lattice SG48 part, and for dual-row QFNs, which the dual board's QFNs are not) | 4 % more paste than Hirose asks on the DF40; Hirose gives no tolerance on the thickness |
| E4. Stepped (thicker at the MOSFETs and fuse) | No datasheet here asks for it | Dearer; nothing shows the big pads need it |

All 429 parts are on the front (ship-readiness line 8), so **one** stencil.

### F. Fiducials and rails

- **Now:** none on the dual board (ship-readiness line 30). The channel board had three (`board/channel/layout.py`
  line 147; footprint KiCad's `Fiducial_1mm_Mask2mm`, `board/channel/circuit.py` line 112).
- **JLCPCB's assembly rule:** "use 5 mm tooling edges, 2 mm tooling holes, and 1 mm fiducials centered at 3.85 mm from
  the panel edges"; its FAQ recommends 5 to 8 mm rails.
- **Cost:** three global marks, 2 mm mask circle each, about 10 mm² of board; two local marks by J12 and J13 inside
  the module's keep-out or beside it, if room. Rails add 2 × 5 × 191 = 1910 mm² of panel that is snapped off: the
  maker's material, not the board's area. Without rails, parts at 1.1 mm from the edge (ship-readiness line 80) may
  be refused by the conveyor.

### G. Thickness and flatness

- 1.6 mm (ship-readiness line 7). JLCPCB: ±10 % at 1.0 mm and over.
- Hirose asks "Max. of 0.02mm at the center in reference to both ends of the connector" (DF40 p21). PCBWay gives
  "bow and twist≤0.75%" (normal); JLCPCB's page does not say. A whole-board percentage does not prove 0.02 mm over a
  connector's length. Unverified until measured.

## Recommendation

1. **Copper: 2 oz outer, 1 oz inner, both written in the order and in the board file.** It is what every power sum
   rests on. **Before the order, put one question to the chosen maker**: does the 2 oz "PTH annular ring 0.254 mm"
   apply to 0.6/0.3 mm vias? If yes, vias grow and the board re-routes; better to know before stage 4 finishes.
   In the same question: is the filled-and-capped range "0.15 to 0.55 mm" the hole or the copper? If the copper,
   the 0.6 mm vias under the MOSFETs are outside it, and a bigger ring (above) pulls the other way.
2. **Maker: JLCPCB as the reference for 2 oz,** since its 2 oz track and gap (0.15/0.15) fit the board as drawn and
   PCBWay's do not at "normal". Feature F's "two makers" is not met at 2 oz until a second maker's 2 oz page is read;
   say so in `features.md` rather than weaken the check.
3. **Finish: ENIG.** The 0.2 mm DF40 pads and 0.2 mm gaps are the same size as JLCPCB's BGA pads that "require
   ENIG" (an analogy: the rule is written for BGA pads, not connector pads); a flat finish also suits the 0.5 mm QFNs and capped vias. Cost: an extra charge, not yet read.
4. **Via treatment: filled and capped for every via in a pad (D4); copper-paste fill (D5) if its price is
   acceptable.** Reason: open holes starve the MOSFET joints, plugging is not allowed in open pads, and the heat path
   has only about 3 °C left at JLCPCB's 18 µm average plating. Also ask whether a 25 µm minimum hole plating can be
   ordered (PCBWay lists 30 to 50 µm as "medium"; JLCPCB's page gives only its 18 µm average); if not, lesson 06 must be rerun at 18 µm before the order (by the owner's say-so, not in this study).
5. **Stencil: one laser-cut 0.12 mm stencil,** as Hirose asks. TI's 0.125 mm openings kept, as a logged decision.
6. **Fiducials: three global (1 mm copper, 2 mm mask, not in a line), and two local by J12 and J13 if room;
   5 mm rails on the two long edges** if the maker assembles.
7. **Write it down where the maker sees it:** a fab-notes file from the (not yet written) export script, plus the
   board file's own `(stackup)` and `(filling yes) (capping yes)` settings. Which of these KiCad's Gerber job file actually carries was not checked: the fab notes must state them
   regardless.

What this does **not** settle: prices and lead times (none read); the fuse's copper (A4 rules out heavier copper at
JLCPCB, the rest is S2-10); the reflow profile (DF40: 250 °C peak, 2 cycles, nitrogen recommended, p21); whether
the makers' pages are current.

## What would confirm it after the choice

- **Maker limits in the project:** re-read JLCPCB's (and one other maker's) 2 oz figures in Firefox, add them to
  `limits.json` with the page and date, and point the channel board's limits check (its `check.py` part 3) at
  `board/dual`, with a planted 0.14 mm track and a planted 0.15 mm via ring that it must refuse.
- **The board file says what the order says:** a check in `layoutcheck.py` that the board has a `(stackup)` with
  70/35/35/70 µm, finish ENIG, and filling and capping on; a planted copy with `(filling no)` must fail.
- **Heat:** lesson 06 rerun with plating at the maker's stated figure (18 µm if no minimum can be bought), failing
  over 125 °C; and with copper fill if D5 is chosen.
- **Stencil:** a script that lists every paste opening's area ratio at 0.12 mm and fails under 0.66, with the DF40
  as a named exception citing Hirose p21.
- **Fiducials:** a `layoutcheck.py` row counting three global marks not in a line and two near J12/J13, with a planted
  removal. `board/channel/test_audit.py` counts the three marks (line 113) and checks they are not in a line
  (lines 212 to 215); it has no planted removal, so that part is new.
- **On the built board:** a cut-through (cross-section) of one MOSFET's holes from the maker or measured at home for
  plating and fill; an X-ray or a pulled part for voids under a tab; a feeler or dial check of flatness at J12/J13;
  and lesson 06's 60 A case with a thermocouple. Only these replace the assumptions.

## Reviewed

Reviewed 2026-12-10 against the project files, the datasheets in `docs/datasheets` (DF40 p8 and p21, LM5164
SNVSAU4D p30, Bel 0ACH via `board/datasheet-log.md` line 1404) and a second read of JLCPCB's and PCBWay's capability
pages (web-fetch summary again, so still to be re-read in Firefox). Every other number and line citation checked out,
including the plating interpolation (122 °C at 18 µm, 118 °C at 20 µm), the area ratios (0.58, 0.71), 1781 vias all
0.6/0.3, 429 parts all on the front, and the ship-readiness, decisions.md 28, features.md 404, lesson 06 and
HANDOVER citations. Corrected:

1. DF40 pad size and gap: cited `footprints.py` line 56 (that is the paste opening) and `LAYOUT.md` line 860 (the file
   has 118 lines). Now `board/dual/footprints.py` lines 42 and 44 and ship-readiness line 70.
2. The 1567-of-2249 track count is from the routed snapshot; the current board file is mid-layout (96 segments).
3. JLCPCB's fill range "0.15 to 0.55 mm" was read as the hole size. JLCPCB uses "via diameter" for the copper, so
   the 0.6 mm MOSFET vias may be outside it. Marked ambiguous and added to the question for the maker.
4. Lesson 06's 35 µm back copper "helps; not quantified" was wrong: it sets only a heat capacity (`run.py` lines
   73, 74, 159), so it does not change the steady temperatures.
5. Lattice's stencil note is for "dual-row" QFNs and for the channel board's Lattice part; the ellipsis hid that.
   The area-ratio explanation is marked as general knowledge, not from a project source.
6. Recommendation 3 said JLCPCB "refuses HASL" for pads like the DF40's. Its rule is for BGA pads and for 1 oz
   traces at 0.25 mm. Now an analogy.
7. `test_audit.py` line 113 counts the fiducials; it has no planted removal (the not-in-a-line check is lines 212 to
   215). The fiducial footprint name is in `board/channel/circuit.py` line 112, not `layout.py` line 147.
8. The datasheet search did match four files, on "immersion" in cleaning or flux wording; none recommends a finish.
9. E1: the LM5164 does not ask for 0.10 mm; it is one row of four in TI's table. Added the LM5164 opening point from
   ship-readiness line 30.
10. Added PCBWay's "medium" hole plating band (30 to 50 µm) to the plating finding and recommendation 4.
11. Recommendation 7: whether KiCad's job file carries the fill and cap settings was not checked; said so.
