# Owner decision study d02-fuse: the battery fuse

Written 2026-12-10, read-only. No simulation, build or check was run. The only sums are the short Python
arithmetic shown under "Numbers worked here".

## The question in one sentence

The board's own fuse (Bel Fuse 0ACH-K100) can break 1000 A, but a battery that meets `features.md` can push
1206 A or more into a short. The fuse also sits on about a quarter of the copper Bel asks for. So: which fuse
goes where, and does the board keep its own fuse at all?

## Why it matters (plain words)

- **Breaking capacity** means the largest current a fuse is tested to stop safely. Above that, the arc inside the
  fuse may not go out. Bel gives no behaviour above 1000 A (`circuit.py` block 4: "NOT READ: how a 0ACH behaves
  above 1000 A"). A fuse that cannot stop the current does not protect anything.
- **Prospective short current** is the current a dead short would draw: battery voltage divided by the resistance
  of the battery and its lead. The figure `check.py` part 13 [2] uses is 60.3 V / 0.05 Ω = 1206 A. At the full
  12-cell voltage of 50.4 V it is 1008 A. **"0.05 Ω or less" makes 1206 A a minimum, not a size**: a 0.02 Ω pack
  gives 2520 A at 50.4 V, and a 0.01 Ω pack gives 5040 A. The real figure depends on the actual pack.
- **I²t** ("I squared t") is the heat a short sends through something: current squared, times time. A fuse melts
  after its *pre-arcing I²t*. A wire or a copper track is damaged when it takes more I²t than its copper can
  absorb. A fuse protects a wire only if the fuse's I²t is well under the wire's.
- **What the fuse is for on this board.** It does not protect the MOSFETs (next section). It is there so that a
  MOSFET that has failed short, a capacitor or surge diode that has failed short, a chafed battery lead or **a
  battery connected the wrong way round** cannot keep feeding the battery's full current into a fire. Nothing on
  the board blocks a reversed battery (`circuit.py` block 4, "A BATTERY THE WRONG WAY ROUND DESTROYS THE
  BOARD"). In that case the current runs through twelve body diodes and the surge diode until a fuse opens. That
  current is of the order of the battery's short current, less a couple of volts of diode drop: about 970 A for a
  0.05 Ω pack at 50.4 V, and above 1000 A for any stiffer pack or at 60.3 V.

## Fuse against MOSFETs, wires and copper

| Item | Figure | Source |
|---|---|---|
| 0ACH-K100 pre-arcing I²t | 5000 A²s, **typical**, measured at 10 × rated current. Bel gives no maximum and no total clearing I²t | `docs/datasheets/belfuse_0ach.pdf` p2 table and note |
| Time to melt, 0ACH-K100 | about 4.9 ms at 1008 A, 3.4 ms at 1206 A (5000 / I², worked here; the I²t is typical and was measured at 1000 A, so the sum is fair only near 1000 A). At 664 A Bel's average time-current curve gives about 25 ms (read by eye); 5000 / I² would say 11 ms, which is too short there | p2 table and curve |
| MOSFET IPB027N10N5 pulsed current | 664 A at 25 °C case | `ipb027n10n5.pdf` p3 Table 2 |
| MOSFET safe area | single pulse, 25 °C case. 664 A is allowed for 10 µs from about 4 V to about 20 V across the MOSFET, and for 100 µs only near 4 to 5 V. The 1 ms line peaks near 400 A (at about 2.3 V), the 10 ms line near 275 A (about 1.7 V), DC near 165 A (about 1 V). Read by eye from the log grid | p6 Diagram 3 |
| What switches the MOSFETs off in a short | the board's latch, within 2 µs of 80 A. A short between two motor wires is cut 2.06 µs after 80 A | `sim/21_faults/README.md` lines 52-53, 131 (branch `worktree-agent-a5f06cdf5fdd45424`, not merged) |
| 6 mm² wire (Stäubli FLEXI-2V 6,0) | rated 54 A; **no short-circuit rating in the catalogue** | `staubli_flexi_cab-main-11014119.pdf` p11 |
| 6 mm² copper, adiabatic I²t | about 476,000 A²s from 70 °C to 160 °C. Copper constants from textbooks, and 160 °C as an insulation limit are **not from the maker: unverified** | worked here |
| Board copper, + pad to fuse | 1.68 mm²: about 61,000 A²s from 60 °C to 217 °C, where the solder melts (same constants; unverified) | `LAYOUT.md` line 67; worked here |
| Board copper, fuse to band | 3.26 mm²: about 232,000 A²s, same terms | `LAYOUT.md` line 68 |
| Charging the 1.2 mF bus at plug-in | 1/2 C V² / R = 44 A²s at 60.3 V (30 A²s at 50.4 V in `circuit.py`) | worked here |

**What to take away:**

- **No fuse protects these MOSFETs.** At 1000 A any of these fuses takes milliseconds. The MOSFET's safe area
  allows 664 A for about 10 µs, and only about 400 A for 1 ms. The MOSFETs are protected by the 2 µs trip and the gate driver, not by the
  fuse. The fuse comes in after a MOSFET has already failed.
- **Wires and copper are not the weak point for short-circuit heat.** The 0ACH's typical 5000 A²s is about 1/95
  of the 6 mm² wire's figure, and about 1/12 of the thinnest board copper's. The fuse's *clearing* I²t (melting
  plus the arc) is not given, so the margin is not known exactly. A factor of 12 leaves room for it, but only
  for shorts the 0ACH can break (1000 A or less). Above that it may not clear at all, and its I²t then says
  nothing. In Option 2 below the copper and lead lean on the JJN-100's I²t instead, which was not read.
- **The wire's weak point is overload, not short circuit.** The battery lead's 6 mm² wire is rated 54 A
  (Stäubli p11), but the board draws 61.7 A to 95 A (`HANDOVER.md` S2-09; the 95 A is 2 × 47 A by hand, not
  simulated: `decisions.md` 39 a, correction). A 100 A fuse does not protect a 54 A wire from being overloaded
  for a long time. This is a separate question (lead size), but it limits the fuse choice: a fuse no larger than
  the wire's rating (general practice, not from a source read here), or a thicker lead. SILI-S 16 mm² is rated 100 A
  (Stäubli p20). The board's pads take 6 mm² only.
- Plugging in (44 A²s) is about 1/100 of the fuse's melting I²t. Plugging in does not blow the fuse.

## The options

Prices are those in the project's own files. Where none was read, the table says so. **No price was invented.**

### Option 1: keep the 0ACH-K100 on the board AND require a high-breaking fuse at the battery (today's state, `decisions.md` 41 b)

- **Off-board fuse, a real part with a datasheet read:** Bussmann **JJN-100** (Class T, "T-Tron", very
  fast-acting). From `bussmann_jjn.pdf` (Cooper Bussmann Data Sheet 1025, form JJN, dated 3-17-04,
  page 2 of the PDF): 300 V AC; footnote "15-600A rated 160Vdc, 601-1200A rated 170Vdc and 10 KAIC". Read as
  **160 V DC and 10,000 A DC interrupting** for the 100 A part. That covers any pack of more than 5.04 mΩ at
  50.4 V, or more than 6.03 mΩ at 60.3 V (a 5 mΩ pack at 50.4 V gives 10,080 A, just over). Body for 70 to 100 A:
  2.16 in (55 mm) over the tabs, 1.56 in between the hole centres, 0.75 in (19 mm) across, 0.284 in holes.
  0.163 kg per carton of 5.
  **Not read:** its time-current curve, its I²t (page 2 of the data sheet is not in the copy), its fuse block
  (Bussmann Data Sheet 1115). Search results quote a newer Eaton edition with 20 kA DC. That edition was not
  read (Eaton's site answered 403). The DC footnote's wording is my reading: "and 10 KAIC" is taken as the DC
  interrupting rating. This copy is old and was hosted by RS, not Eaton. A current Eaton data sheet should
  replace it before ordering.
- **On the board:** the 0ACH-K100 stays, 12.3 × 4.5 × 4.5 mm, $8.95 at quantity 1 (`bom.py` line 353, from a
  snippet: 0 in stock at LCSC). Its copper must then be fixed (Option 1a to 1d below).
- **A problem this option has that no file mentions yet: the two fuses in series must be coordinated.** Both carry
  the same current. In a short, whichever melts first has to break the whole current. If the small 0ACH
  (5000 A²s typical) melts before the JJN-100 has cleared, the 0ACH arcs at a current above its 1000 A rating
  until the JJN clears. Bel says nothing about what the 0ACH's body does then (it may rupture on the board). The
  JJN is still in series and still breaks the circuit, so the big fuse is not wasted, but the board is not
  spared either. The JJN-100's clearing I²t at 1206 A and above was not read, so **whether
  the JJN opens first is unknown**. It is likely, since the JJN is called "current limiting", but that is the
  catalogue's own claim, not a number.
- **Copper for the 0ACH** (`LAYOUT.md` lines 86-89; Bel p3, "80A-100A: Recommend trace thickness is 6oz; the
  minimum trace width is 33mm", quoted in `reviews/footprints-2026-12-10.md` 26). The board has 1.68 mm²
  against 6.93 mm² (24 %).
  - 1a. Wider pours either side: the seam is 22 mm wide, under 33 mm even on 6 oz. Cannot reach Bel's figure.
  - 1b. A copper bar or wire soldered across the fuse's lands: keeps 2 oz. Not Bel's recommendation in its own
    words, so the fuse's ratings on it are **unverified**. A bench measurement would settle it (1e).
  - 1c. A 6 oz outer-copper board: costs the whole board. No board maker's rules or price for it were read.
  - 1d. Accept it and lower the battery current limit in the FPGA. Warm, the fuse is sure of 83 A
    (`circuit.py` block 4, curve read by eye). With less copper it carries less again, by an amount not known.
  - 1e. Measure: run 95 A through a built board and log the fuse's temperature. Bel gives an operating range of
    -40 to 125 °C (p1) and a re-rating curve against ambient temperature (p2), but no maximum body temperature,
    so a limit to measure against would itself be a design decision.
- **Cost:** about $8.95 for the 0ACH, plus a JJN-100 and its block (prices not read). On the board: 12.3 mm of
  the seam and the copper fix. 0.29 mΩ cold in the battery path (`belfuse_0ach.pdf` p2), about 2.6 W at 95 A
  cold (worked here). Hot it is higher: the typical voltage drop is 55 mV (p2; the table does not say at what
  current, rated current is assumed), so about 5.2 W at 95 A.
- **Blocks:** the copper question stays open, and the coordination question is new. **Unblocks:** a board that
  is still fused if the builder leaves out the battery fuse. For a pack with 1000 A or less of short current, the
  0ACH is a real fuse on its own.

### Option 2: take the fuse off the board; one fuse, at the battery's terminals

- **The part:** the same Bussmann JJN-100 (figures above), in a Class T block at the battery's + terminal.
  It protects the lead as well as the board. The 0ACH never could do that: it sits after the lead
  (`circuit.py`: "does nothing for a chafed lead in any case").
- **On the board:** F1 goes. BATT_P and VBUS become one net. The lead's + pad feeds the bus directly.
- **Cost:** a JJN-100 and its block, price not read. Minus about $8.95 and a part with no stock at LCSC
  (`BOM.md` line 166). The board gains the 12.3 mm of seam and loses 0.29 mΩ and about 2.6 to 5.2 W of heat
  near the battery pads. One less part on the board.
- **Blocks:** the board is unfused if a builder ignores `REQUIRED_OFF_BOARD`. The board's own safety then
  rests on a part the board cannot check. This is the same kind of rule as the pre-charge and the isolator
  (`decisions.md` 39 b, 41 e). The owner's row 4 says "fuse and a plain switch on the battery lead". "On the
  lead" fits this option word for word, but the owner should say so. `sim/14_closed_loop/netlist.py` has the
  fuse in group "supply", which it leaves out, so removing it should not stop that simulation (`circuit.py`
  block 4, last comment). Not tried.
- **Unblocks:** the copper OPEN in `LAYOUT.md` (86-89) and footprint review 26 close. The coordination
  question does not arise. Breaking is covered up to 10 kA.
- **Not shown for this option:** with no fuse on the board, the board's copper (1.68 mm², about 61,600 A²s) and
  the 6 mm² lead (about 476,000 A²s) are protected only by the JJN-100's clearing I²t, which was not read (page 2
  of the data sheet is missing). The comparison above used the 0ACH's 5000 A²s.

### Option 3: a higher-breaking fuse on the board

- `decisions.md` 41 b: "A fuse with a higher breaking rating on the board (none read)". This study found none
  either. Bel's 0ACH series stops at 100 A and 1000 A DC (p1). Littelfuse, Schurter and Eaton documents
  answered 403 again today. A board-mounted fuse with ≥ 1206 A at ≥ 60 V DC breaking **cannot be cited**, so
  it is not an option until one is read.

### Option 4: one 0ACH per channel (split bus)

- 0ACH-9600 (60 A): 0.60 mΩ, 900 A²s typical; copper advice 3 oz, 22 mm at 60 to 70 A (Bel p2, p3 as quoted
  in the footprint review). One channel takes 47 A at its corner (`sim/15_limits`).
- Still **1000 A DC breaking** each (p1). So it does not answer the breaking question, needs the bus cut in two
  (`decisions.md` 39 a), and still wants more copper than 2 oz. **Rejected.**

### Not options: parts read and ruled out, or not readable

- **Littelfuse MIDI 0498 series** (the common bolt-down automotive fuse): **32 V DC, 1000 A at 32 V DC**
  (`littelfuse_midi_498.pdf`, single page, "INTERRUPTING RATING: 1000A @ 32 VDC"). Under the 50.4 V battery.
  It is ruled out, and it shows why a car-type fuse will not do here.
- **58 V battery-terminal fuses** (Bussmann MRBF, Littelfuse CF8 58V, MIDI 58V): fit the voltage on their
  labels, but their datasheets could not be downloaded (403 from Eaton and Littelfuse). A web search summary
  quoted "2000 A @ 58 V DC" for the CF 58V. That is not a datasheet reading. **Unverified, not usable**
  until read. 58 V is also under the 60.3 V that `check.py` uses.

## Recommendation

**Option 2: one fuse, a JJN-100 (Class T) at the battery's + terminal, and no fuse on the board.** The owner
confirms the wording of row 4. The current Eaton data sheet must be read before ordering.

Why:

1. It is the only option where a fuse read from a datasheet can break the current: 10 kA DC against 1206 A or
   more.
2. It protects the lead. Both the chafed-lead case and the reversed-battery case need that, and the board's
   fuse could not give it.
3. It removes a problem (the copper, 24 % of Bel's figure) instead of solving it with a measurement or an
   unverified bus bar. The board's copper then leans on the JJN-100's clearing I²t, which must be read and
   shown to be well under about 61,600 A²s before this is settled.
4. It avoids the series-coordination question of Option 1, which cannot be answered until the JJN's I²t is read.

What it costs: the board relies on the builder for its fuse, as it already does for the switch, plug and
pre-charge. `check.py` part 13 already prints the battery fuse as REQUIRED.

**If the owner prefers a fuse on the board as a backup (Option 1)**, two numbers are needed before it is safe to
keep: the JJN-100's total clearing I²t at 1206 A and above, which must be under the 0ACH's pre-arcing I²t
(5000 A²s typical, so in practice well under, because Bel gives only a typical figure); and a fix for the copper
(1b and a 1e measurement).

**Either way, two linked items for the owner:**
- the battery lead's 6 mm² wire is rated 54 A, under the 61.7 to 95 A drawn;
- the fuse's ampere rating should not exceed what the lead may carry. Either the FPGA's battery-current limit
  stays at or under 54 A, or the lead and pads grow (SILI-S 16 mm², 100 A, Stäubli p20). With a 54 A limit, the
  rule above picks a JJN-50 (60 A is already over 54 A). JJN-50 has the same footnote rating (15 to 600 A: 160 V
  DC, 10 kA); its body is the 35 to 60 A size (0.88 in long, 0.56 in diameter, p2), a ferrule with no bolt tabs,
  so it needs a clip-type Class T block (the JJN-45 product page names the T30060 series; Data Sheet 1115 not
  read). The JJN's carrying rating against temperature was not read, so a 50 A fuse under a 54 A limit may be
  too close.

## What would confirm it after the choice

- **A check, written to fail first:** extend `check.py` part 13 [2] so that `REQUIRED_OFF_BOARD["battery fuse"]`
  names the part and its DC interrupting rating (10,000 A, Data Sheet 1025). The check fails if that rating is
  under battery voltage ÷ the least pack resistance allowed. Today that least resistance is open-ended ("0.05 Ω
  or less"), so `features.md` must state a floor (for example 7 mΩ: 8,614 A at 60.3 V, which the JJN's 10 kA
  covers; 5 mΩ would not, being 10,080 A even at 50.4 V). Planted
  fault: a 1000 A part, or a 2 mΩ floor, must fail.
- **Option 2:** after F1 is removed, run `dual/check.py` and `kicad-cli pcb drc --schematic-parity` (the
  BATT_P/VBUS merge changes nets). Then run `layoutcheck.py` with its fuse-copper part changed to look for "no
  on-board fuse" (a plant: put F1 back, which must fail). Re-run `bom.py`.
- **Option 1:** a check that fails while both fuses are fitted and the JJN's clearing I²t is unread. Then the
  same check with that number. On the first board, the 1e temperature run at 95 A.
- **Neither option is tested by breaking a real short.** That is destructive. The breaking rating rests on the
  maker's test. The pack's real resistance should be measured (voltage drop for a known load step) so the
  "≥ 1206 A" can be replaced by the real figure.

## Numbers worked here (Python arithmetic, nothing simulated)

- Short current V / R: 0.05 Ω → 1008 A at 50.4 V, 1206 A at 60.3 V; 0.02 Ω → 2520 / 3015 A; 0.01 Ω → 5040 /
  6030 A; 0.005 Ω → 10,080 / 12,060 A. JJN-100's 10 kA covers R ≥ 5.04 mΩ at 50.4 V, ≥ 6.03 mΩ at 60.3 V.
- Melt time from 5000 A²s: 4.92 ms at 1008 A, 3.44 ms at 1206 A, 11.3 ms at 664 A.
- Adiabatic copper (textbook constants, **unverified**: 3.45 MJ/m³K, 1.72e-8 Ω·m, 0.00393 /K): k = 115 A·√s/mm²
  (70 → 160 °C), 148 (60 → 217 °C). 6 mm²: 476,000 A²s. 1.68 mm²: 61,600 A²s. 3.26 mm²: 232,000 A²s.
- Bus charge 1/2 · 1.2 mF · 60.3² / 0.05 = 44 A²s.
- Bel copper: 6 × 35 µm × 33 mm = 6.93 mm²; 1.68 / 6.93 = 24 %.

## Datasheets downloaded by this study (log rows owed to `board/datasheet-log.md`; not written, this study was read-only)

| Name | Part | Document | Edition | sha256 (16) | Where from |
|---|---|---|---|---|---|
| JJN | Bussmann JJN Class T fuses | "T-Tron Very Fast Acting Fuses, Class T", Data Sheet 1025, form JJN, page 1 of 2, behind a Cooper Bussmann product web page for JJN-45 (2 PDF pages) | 3-17-04 (web capture 2008) | 7364de1ef373d82c | assets.rs-online.com (RS's copy; Eaton answered 403). `bussmann_jjn.pdf`. Page 2 of the data sheet (curves) not in it |
| MIDI | Littelfuse MIDI 0498 | "MIDI FUSE", catalogue page 441 | 2007 PDF | f84bc6d25ef11554 | assets.rs-online.com. `littelfuse_midi_498.pdf`. Used only to rule the part out |
| refused | Eaton EVK, Eaton JJN (current), Eaton MRBF, Littelfuse CF 58V, Littelfuse automotive catalogue | | | | 403 to a plain request, 2026-12-10. None read |

## Reviewed (2026-12-10)

Every number and citation was checked against the datasheets in `docs/datasheets`, the project files and the
lesson 21 branch. Arithmetic was redone in Python. Corrected:

- **MOSFET safe area (Diagram 3, p6):** the study read the curves one step off. Read again on a zoomed render:
  10 µs holds 664 A from about 4 to 20 V; 1 ms peaks near 400 A (not 250 to 300 A); 10 ms near 275 A (not
  170 A); DC near 165 A. The conclusion (no fuse protects the MOSFETs) stands.
- **Melt time at 664 A:** 5000 / I² gave 11 ms, but Bel's I²t is measured at 1000 A; Bel's own average curve
  (p2) gives about 25 ms at 664 A. Marked.
- **JJN coverage:** "5 mΩ or more at 50.4 V" was slightly wrong (5 mΩ gives 10,080 A, over 10 kA). Now "more
  than 5.04 mΩ / 6.03 mΩ", and the example floor for the check is 7 mΩ instead of 5 mΩ.
- **JJN-60 for a 54 A lead** contradicted the study's own rule (60 A is over 54 A). Now JJN-50, with the note
  that 35 to 60 A JJNs are ferrules needing a clip block.
- **Hot loss:** 55 mV × 95 A is 5.2 W, not 5.5 W; Bel's table does not state the current for the 55 mV.
- **Reversed battery:** "so it is also above 1000 A" is not so for a 0.05 Ω pack at 50.4 V (about 970 A after
  diode drops). Reworded.
- **Series coordination:** "the big fuse did not help" overstated it; the JJN still breaks the circuit, the
  risk is the 0ACH arcing beyond its rating on the board. Reworded.
- **Gap added:** in Option 2 the copper and lead are protected only by the JJN-100's unread clearing I²t; the
  "copper is not the weak point" comparison used the 0ACH's figure.
- Small additions: the 95 A is by hand, not simulated (`decisions.md` 39 a); Bel's -40 to 125 °C operating range
  (p1); 1.56 in hole centres for the JJN-100 body; prices marked as dollars.

Confirmed as written: Bel p1 (72 V, 1000 A DC), p2 (0.29 mΩ, 5000 A²s typical at 10 In, 0.83 at 60 °C by eye),
p3 (6 oz, 33 mm; 3 oz, 22 mm); IPB027N10N5 p3 (664 A); JJN Data Sheet 1025 footnote, dimensions and weights;
MIDI 0498 (32 V DC, 1000 A, catalogue p441); Stäubli p11 (54 A) and p20 (SILI-S 16, 100 A); `circuit.py`
block 4 quotes and `REQUIRED_OFF_BOARD`; `check.py` [2] (60.3 V, 1206 A); `LAYOUT.md` lines 67, 68, 86-89;
`bom.py` line 353; `BOM.md` line 166; `HANDOVER.md` S2-09; `decisions.md` 39 a, 39 b, 41 b, 41 e; footprint
review item 26; lesson 21 README lines 52-53 and 131; the sha256 prefixes of both downloaded PDFs. Not
re-checkable here: the 403 answers and the search-summary figures, which the study already marks unverified.
