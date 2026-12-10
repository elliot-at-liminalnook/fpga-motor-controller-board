# Owner decision study d11: bulk capacitors, static protection, the programming port's ground, motor wire

Written 2026-12-10. Read-only: nothing in the project was changed and nothing was run except small arithmetic.
Every rating below was read from a file in `docs/datasheets/` (page given). No datasheet was downloaded. Two web
searches were made for sellers; what they found is given in 1.2.

Four questions, one recommendation each. Two of them have moved on since the question was written:

- The bulk capacitor's **datasheet is no longer missing**. `panasonic_zsu.pdf` and
  `panasonic_hybrid_catalog_2026.5.pdf` are in `docs/datasheets/` and logged in `board/datasheet-log.md`, "The
  bulk capacitors: Panasonic's two files". What is still open is whether the part can be **bought**.
- The motor wire **was already changed** from 2.5 mm² to 6 mm² pads (`decisions.md` 42 g, Claude's choice for the
  owner to confirm). The layout already has the 6 mm² pads: eight of them in `dual.kicad_pcb` (16 mentions of `SolderWire-6sqmm`, the footprint name and its 3D model for each). What is open is
  whether 6 mm² is enough, and for what. A new fact below changes the answer: the wire's rating is for 40 °C
  around it, and falls when it is warmer.

---

## 1. The bulk capacitors: can EEHZS1K101UP be bought, and what if not?

**The question in one sentence.** Keep the twelve Panasonic EEHZS1K101UP (100 µF, 80 V) though no seller has
been found, or change them now for a part that can be ordered?

**Why it matters.** A **bulk capacitor** is a large store of charge across the battery supply (the "bus"). It
supplies the pulses of current the motor switches draw, so that the long battery lead does not have to. The
pulsing part of that current is the **ripple current**; it heats the capacitor, so each one has a ripple rating.
The twelve cans set the board's sustained-current limit (about 35 A in both motors, lesson 09) and the bus
voltage rise when braking with the battery disconnected (lesson 21). If they cannot be bought, the board cannot
be built, and any substitute changes those two numbers.

**Facts.**

- The part exists in the maker's catalogue: ZSU p2 (one row, 80 V, 100 µF, size G16 = 10.0 mm across, 16.5 mm
  tall, 3,500 mA ripple at 100 kHz/125 °C, ESR 15 mΩ, marked "NEW"). PCAT pdf p44 (printed 42) gives the same row.
  The UP and UV codes share one row; UV is the vibration-proof version (ZSU p1, p2).
- Ripple allowed at the board's switching rate: 3.5 A × 0.85 = 2.98 A a can (ZSU p2, frequency correction). The
  bridges switch at 20 kHz and most of the ripple is at 40 kHz (lesson 09 README lines 73, 172 to 174); ZSU gives 0.85
  for both the 20 to 30 kHz and the 30 to 50 kHz bands.
- Surge voltage = 1.25 × rated = 100 V, but only at 15 to 35 °C (ZSU p1). Rush current at most 100 A (PCAT pdf p6).
- Selling: `board/dual/BOM.md` line 161: no seller found in four searches. My own search on 2026-12-10 also found
  no distributor listing. It did find a product page on Panasonic's own North American site
  (na.industrial.panasonic.com, polymer hybrid series 121774, model 121719). So the part is real, new, and not yet
  stocked where we looked. Price in `bom.py` is a $3 guess, $36 for twelve, 16 % of the board (HANDOVER E2).
- Board area: each can's land is about 10.3 × 12.8 mm (body 10.3 mm square, ZSU p1; land a 4.6 + 2 × b 4.1 mm,
  PCAT printed p17). Twelve: about 1,580 mm².

**Options.**

| | Part | Numbers (cited) | Cost | Area | Blocks / unblocks |
|---|---|---|---|---|---|
| A | Keep EEHZS1K101UP; ask Panasonic or a distributor for a quote and lead time | as above | $3 guess each; real price unknown | 1,580 mm², unchanged | Nothing changes in the drawing or lessons. Ordering stays blocked until a quote arrives |
| B | **EEHZS1K820P**, the ZS series' 80 V, 82 µF part, as a fallback | Same G16 case, same 3,500 mA ripple at 100 kHz, same 15 mΩ ESR, also marked "NEW" (PCAT pdf p42, printed 40; G16 dimensions identical, PCAT pdf p41). **But its frequency correction is lower:** for 82 to 150 µF the ZS table gives 0.80 at 20 to 30 kHz and 30 to 40 kHz, 0.85 only from 40 kHz (PCAT pdf p42), against ZSU's 0.85 (ZSU p2) | Not priced; no listing found in one search | Same footprint, same 1,580 mm² | Ripple limit falls about 6 %: by lesson 09's method (the 20 to 30 kHz factor) 3.5 × 0.80 = 2.80 A a can, not 2.98 A, so lesson 09 DUAL's "about 35 A in both motors" becomes about 33 to 34 A (30 A × 2.80 / 2.47 = 34.0; 30 × 2.80 / 2.52 = 33.3). With the battery lead's help ignored (lesson 09's worst row) the ripple each can carries does not change, because all twelve cans are alike; with the lead's help counted, an 82 µF can (about 49 mΩ of reactance at 40 kHz, against 40 mΩ for 100 µF, more than its 15 mΩ ESR) passes a little more to the lead. Capacitance falls 1,200 → 984 µF (−18 %). Lessons 04, 12, 13 and 21 must be re-run: lesson 21's worst row (both channels braking at 60 A, battery lead opens) peaked at 74.2 V (branch `worktree-agent-a5f06cdf5fdd45424`, `sim/21_faults/README.md`), close to the 80 V parts, and less capacitance lets it rise faster |
| C | A 63 V part (e.g. EEHZS1J181UP, 180 µF) | ZSU p2 | — | — | Excluded: under the 72.4 V the board needs (`BOM.md` line 161) |
| D | Panasonic ZA or ZC series, 80 V, 47 µF, size G (10 × 10.2 mm) | EEHZA1K470P: 1,700 mA ripple, 36 mΩ (PCAT pdf p22, printed 20); EEHZC1K470P: 1,360 mA, 36 mΩ (pdf p25, printed 23) | Not priced | By ripple alone at 100 kHz: ZA about 2.1 cans for each one now (~25 cans), ZC about 2.6 (~31 cans), so two to two and a half times the area. Size G has the same land as G16 (a 4.6, b 4.1 mm, PCAT printed p17); their frequency factors were not read | Lesson 09 re-done from scratch; layout redone |
| E | Another maker's hybrid capacitor | none read | — | — | Needs a datasheet downloaded and logged first |

**Recommendation: A, with B named as the drop-in fallback.** Keep the drawing as it is and get a real quote
before the layout is final. B is the only option read so far that keeps the footprint and nearly the ripple limit (about 6 % lower, so
about 33 to 34 A held in both motors instead of 35 A); it costs re-runs of four lessons and lesson 09's rating, so
it is the right fallback. D and E cost a redesign of the capacitor bank.

**Check after the choice.** For A: `bom.py`'s row for EEHZS1K101UP changes from "guess / NO SELLER FOUND" to a
quoted price and stock, and `make check` passes. For B: change the value in `circuit.py`; `check.py`'s
bulk-capacitance comparison with `circuit.ENTRY` (decision 42 k, claim 37) must fail until ENTRY is updated; re-run
lessons 04, 12, 13 and 21 with 984 µF and confirm their hand sums still agree; in lesson 09/DUAL the per-can ripple
rows with the lead ignored should not move, but the rating column changes from 2.98 A to 2.80 A (PCAT pdf p42), and
`circuit.ENTRY["held_current_bulk_caps_A"]` (35.0, `circuit.py` line 1291) falls to about 33 A. Also, when merging lesson 21's branch: its README line 73 still says the datasheet is not in
`docs/datasheets`. That line is out of date and should cite ZSU p1 and p2.

---

## 2. Static protection (ESD) on the cable connectors and the programming header

**The question in one sentence.** Keep the 24 V CAN protection diode, and add the two clamps the pin review
found missing (the stop wire and the programming header)?

**Why it matters.** **ESD** (electrostatic discharge) is the spark from a charged hand or cable, thousands of
volts for nanoseconds. A **clamp** (ESD diode, or TVS) is a part that does nothing at normal voltages and
conducts above its **stand-off voltage**, steering the spark to ground before it reaches a chip. A clamp also has
a limit the other way: a steady voltage above its **breakdown voltage** makes it conduct continuously, and it
overheats. So a clamp sets the highest steady voltage a wire can survive.

Three places are involved.

### 2a. The CAN pair (ESD2CAN24 on CANH and CANL)

- ESD2CAN24-Q1: stand-off ±24 V, breakdown 25.5 to 35.5 V at 10 mA (CANESD p6), ±30 kV contact discharge (p1),
  leaks 50 nA at most at 24 V (p6).
- The CAN chip alone, TCAN1044A-Q1: its bus pins take ±58 V steady (CAN p4, 6.1) and ±8 kV contact discharge,
  ±15 kV through air, by ISO 10605 / SAE J2962-2 (CAN p4, table 6.3).
- The battery is 36 to 50.4 V. With the diode, a CAN wire touching battery + (possible if another node on the
  bus takes its ground from the same pack) breaks the diode down and is not survived (pins review P28, P29).
- But the other wires in the same cable do not survive it either: the 5 V wire's surge diode "does not make a steady 12 V or
  24 V on the 5 V pin survivable" (`circuit.py` lines 549 to 550, SMBJ5.0A note), the stop wire puts 11 V on the far side at 50 V (`circuit.py`,
  "NOT COVERED"), and the JST GH connector itself is rated 50 V (GH p1), under the 50.4 V battery.

| Option | Numbers | Cost | Blocks / unblocks |
|---|---|---|---|
| Keep it; write down "the CAN wires take at most 24 V steady against the cable's ground" and a rule that the CAN harness never meets battery conductors | ±30 kV ESD; 24 V DC limit | Words in `circuit.py`, `decisions.md` 36 z, `features.md` row 7 | Closes P28/P29 as documented |
| Remove it; rely on the chip's own rating (as decision 40 f does for the encoder wires) | ±8 kV contact; 58 V DC | One part fewer | Gains nothing while the 5 V wire, stop wire and connector fail at battery voltage anyway; loses ESD margin |
| A CAN-FD clamp with stand-off over 50.4 V and breakdown under 58 V | none read; the window is 7.6 V wide | Unknown | Needs a datasheet; may not exist |

### 2b. The stop wire (CAN connector pin 5)

The one wire that runs board to board with no clamp (pins review P17). The far-side inverter SN74LVC1G14 is rated
2000 V HBM and 1000 V CDM, with no IEC system-level figure, and has clamps to ground only (G14 p5, p11). Fix proposed and verified there: a second
ESD2CAN24DBZRQ1, pin 1 on RUN_F_IN, pin 3 on GND_F, at the connectors. Its ±24 V stand-off keeps the 24 V
wrong-plug sums in `circuit.py` true (exactly at the stand-off, with no margin: 25.5 V is its lowest breakdown, CANESD p6); its 50 nA leakage (CANESD p6) is tiny against the 30 µA already in the
open-wire sum. Cost: one SOT-23 (3-pin), about 3 × 3 mm with pads, plus a layout rule to keep it at the connector
(CANESD p13, 9.1).

### 2c. The programming header (JTAG)

**JTAG** is the four-wire port (TCK, TMS, TDI, TDO) used to load the FPGA. Gowin's own reference circuit puts a
four-line ESD array on those lines and 0.1 µF at the header's reference pin (UG987-1.3.3E, figure 4-1, pdf p20).
The board has neither (pins review P43). The proposed array is the TPD4E1U06, already used on the encoder ports:
stand-off 5.5 V, breakdown 6.5 to 8.5 V, 0.8 pF typical (TPD4E1U06 p5), ±15 kV contact (p4). Its low capacitance
suits JTAG at 3.3 V. Cost: one SOT-23-6 and one 0603 capacitor next to the header.

**Recommendation (one, covering all three places): keep the ESD2CAN24 on the CAN pair and write its 24 V steady
limit and the harness rule into the documents; add the two missing clamps, a second ESD2CAN24 on the stop wire
and a TPD4E1U06 plus 100 nF at the programming header.** Reason: every wire that leaves the board then has a
clamp or a named rating. The battery-voltage fault is not survivable by the cable as a whole, so removing the CAN
diode would give up ESD margin for nothing. Total cost: two new small parts (an ESD2CAN24 and a TPD4E1U06) and one capacitor.

**Check after the choice.** ERC after the block. A new `check.py` row: every net that reaches a connector pin
has a clamp part on it, or is listed with the chip rating relied on (encoder pairs, decision 40 f). Plant one bare
connector net and confirm the row fails. The stop line's open-wire sum adds the 50 nA. The 24 V limit appears in
`features.md` row 7's "Not covered". Each new pin goes in the datasheet log.

---

## 3. The programming header's ground is the battery's negative

**The question in one sentence.** Isolate the programming port on the board, or keep it as drawn and use an
isolator off the board?

**Why it matters.** Only CAN is isolated. The FPGA module sits on the battery side, so the header's ground pin
is the battery's negative (`decisions.md` 42 j; OPEN list entry). A programmer plugged into a computer joins the
computer's ground to the battery's. If anything else also grounds the battery side differently (a charger on
the pack, the motor's frame earthed elsewhere, a mains oscilloscope), current flows through the USB cable's
ground (a **ground loop**) and can damage the computer, the programmer or the module. Programming is needed at
bring-up and for updates, not in normal running. No programmer or loader has been chosen yet (BRINGUP stage 4;
`fpga/dual/README.md` section 4).

| Option | Numbers | Cost | Area | Blocks / unblocks |
|---|---|---|---|---|
| A. No board change; a written rule: programme only with the charger unplugged and nothing else earthed | — | Nothing | None | Relies on the user every time |
| B. No board change; an off-board USB isolator between computer and programmer, part not chosen | No isolator datasheet read: its data rate and whether the chosen programmer works through it are **unverified** | One bought item, price not read | None | Safe whatever else is connected; must be checked with the programmer once chosen |
| C. Isolate JTAG on the board: a second ISO7763 (three channels each way, ISO p5 table 4-1; 100 Mbit/s, p1) for TCK, TMS, TDI out and TDO back, and a supply for the header side | 100 Mbit/s is ample for JTAG; the header side's supply is not designed (the programmer's reference pin is not a supply) | One SOIC-16W (7.5 × 10.3 mm body) plus capacitors and a supply | Roughly 150 to 200 mm², not laid out | Redraws block 2 near the module; adds the isolator's delay to TDO, not worked out |
| D. Sipeed's base board's USB-JTAG | Shares the same ground (OPEN entry) | — | — | Does not answer the question |

**Recommendation: B, with A written as the fallback rule.** No board change. Programming is rare, and the
isolator protects in every case rather than relying on memory. C costs board area and a new supply, for a port
used only a few times. Choose the isolator together with the programmer and the open-source loader, which must be
chosen anyway before bring-up stage 4.

**Check after the choice.** No circuit check can prove this. The OPEN entry stays, reworded to name the
isolator. BRINGUP stage 4 gets a line "programmer through the USB isolator; the charger unplugged if not". Once a
programmer and isolator are chosen, read their datasheets and log the isolator's rated speed against what the
programmer needs.

---

## 4. Motor wire: 2.5 mm² (32 A) against the motor current

**The question in one sentence.** Is the 6 mm² wire pad (already drawn) the right choice, and what wire should
the builder use in it?

**Why it matters.** The wire's current rating is the heat it can carry without its insulation getting too hot.
Two things change what "enough" means:

- **Peak against RMS.** The project's phase currents are peaks of a sine wave (lesson 09 README line 66 states its
  capacitor ripple "for each amp of phase current peak"; that 0.459 A RMS figure is the bus capacitors' ripple, not
  the wire's current). **RMS** is the steady current that heats the same. In a turning motor a
  wire carries peak ÷ 1.41. In a motor held still against a load, one wire can carry the full peak steadily.
- **Derating** (lowering a rating for a hotter place). Stäubli's rated current holds only to 40 °C around the wire
  for PVC insulation. Read by eye from the graph (catalogue pdf p27, VDE 0298-4): about 82 % at 50 °C, 58 % at
  60 °C, 0 at 70 °C. Silicone keeps 100 % to 60 °C. The lessons assume a 50 °C frame (lesson 06 DUAL); this study takes that
  as the air around the wire, which is an assumption, not a figure from a lesson. This was not counted in decision 42 g.

**Numbers.** Ratings from the Stäubli catalogue: 2.5 mm² 32 A (pdf p9, FLEXI-E 2,5); 4 mm² 42 A and 6 mm² 54 A
(pdf p11, FLEXI-2V; also FLEXI-S 6,0, pdf p12); silicone SILI-S 6,0 54 A, 6.2 mm outer diameter (pdf p20),
silicone good from −50 to +150 °C (pdf p16). FLEXI (PVC) is good from −10 to +70 °C (pdf p8).

| Wire | Rated (≤40 °C) | PVC at 50 °C (by eye) | Phase current it allows, turning (peak = 1.41 × RMS) | Held still (peak = DC) |
|---|---|---|---|---|
| 2.5 mm² PVC | 32 A | ~26 A | 37 A peak at 50 °C | 26 A |
| 4 mm² PVC | 42 A | ~34 A | 49 A | 34 A |
| 6 mm² PVC | 54 A | ~44 A | 63 A | 44 A |
| 6 mm² silicone | 54 A | 54 A (100 % to 60 °C) | 76 A | 54 A |

Against: about 35 A peak in both motors all day (the bulk capacitors, lesson 09 DUAL); 70 A, the FPGA's limit
after reset; 76 A, the bridge's own limit with typical parts and a cool motor (trip at 80 A; `features.md` line 182).

So: decision 42 g's reason ("2.5 mm² is under 35 A") compares an RMS rating with a peak current. For a turning
motor at 35 A peak, 2.5 mm² would have been enough at 40 °C. But 70 A is the current the FPGA allows, and no wire
above carries it held still. 6 mm² silicone covers 76 A peak turning on a 50 °C frame, and 54 A held still.

**Cost.** 6 mm² pads are 7 mm across with a larger hole (`circuit.py` FP "wire"; decision 42 g). They are already
in the layout. The motor pads were moved 0.9 mm towards the edge to clear an amplifier (`layout.py` line 456).
Six motor pads and two battery pads. Silicone wire costs more than PVC, but the price was not read. Larger copper
also needs more heat to solder (`reviews/ship-readiness-2026-12-10.md`).

**Recommendation: keep the 6 mm² pads, and specify silicone-insulated 6 mm² wire (for example Stäubli SILI-S
6,0) in the build notes.** Also correct the reason in 42 g and `features.md` line 182: say peak against RMS,
state the 40 °C condition, and say that the held-still limit is 54 A. The FPGA allows up to 70 A, more than the wire's 54 A, so either
the planned current fold-back (integration list: ~35 A held) or a time limit is needed in the FPGA.

**Check after the choice.** Extend `check.py`'s 42 g row: compare the wire's rating, derated to the frame
temperature, with the held-still current (peak) and with the turning current (peak ÷ 1.41). Include a planted
case, PVC 6 mm² at 50 °C against 54 A held, that must fail. Add a `BRINGUP.md` or `BOM.md` line naming the wire.
The FPGA's fold-back gets its own test when it is written.

---

## What this study does not cover

- No seller's stock or price was confirmed for any part; the Panasonic page was seen only as a search result.
- The derating percentages were read by eye from a graph, not from a table.
- The wire's heating near the pad, where the board itself is hot, is not worked out.
- The bus rise with 984 µF was not simulated; option 1B depends on those re-runs.
- No USB isolator or programmer datasheet was read.

Sources used from the web (search results only, nothing downloaded):
- [Panasonic, polymer hybrid series 121774, model 121719](https://na.industrial.panasonic.com/products/capacitors/polymer-capacitors/lineup/polymer-hybrid-aluminum-electrolytic-capacitor/series/121774/model/121719)

---

## Reviewed (2026-12-10)

Every number and citation was checked against `panasonic_zsu.pdf`, `panasonic_hybrid_catalog_2026.5.pdf`,
`staubli_flexi_cab-main-11014119.pdf` (graph on p27 viewed), `esd2can24-q1.pdf`, `tcan1044a-q1.pdf`, `tpd4e1u06.pdf`,
`sn74lvc1g14.pdf`, `jst_gh.pdf`, `iso7763.pdf`, `gowin_ug987e.pdf`, `circuit.py`, `check.py`, `layout.py`,
`dual.kicad_pcb`, `decisions.md` 42 g/j/k, `features.md` lines 125 and 182, `BOM.md` line 161, `HANDOVER.md` E2,
the pins review (P17, P28, P29, P43), lesson 09 README and DUAL, and lesson 21's README on its branch. Most held.
Corrected:

- **1B, the 82 µF fallback (the material error).** The study said its ripple limit was unchanged. The ZS table's
  frequency factor for 82 to 150 µF is 0.80 at 20 to 40 kHz (PCAT pdf p42), not ZSU's 0.85, so the rating is
  2.80 A a can and the held limit about 33 to 34 A, not 35 A. The reasoning "equal ESR shares current the same way"
  was replaced: at 40 kHz the cans' reactance, not their ESR, dominates. The recommendation and its check now say
  this (lesson 09's rating column and `ENTRY["held_current_bulk_caps_A"]` must change).
- **1D.** ZC needs about 2.6 cans for each one now (~31), not 2; the G-size land *was* in the catalogue (same as
  G16), so "land not read" was removed; ESRs and ZC's printed page added.
- **1 facts.** Added the 20 kHz / 40 kHz context for the 0.85 factor.
- **"16 references"** in the layout is eight pads (footprint plus 3D model each).
- **2a.** The SMBJ5.0A note was paraphrased as the diode not surviving; it says the board's 5 V pin is not made
  survivable. Quoted now.
- **2b.** G14 is 2000 V HBM *and* 1000 V CDM; the point is no IEC rating. Added that the 24 V wrong-plug case sits
  exactly at the ESD2CAN24's stand-off.
- **2 recommendation.** Cost was "three small parts"; it is two new parts and one capacitor.
- **4.** The 0.459 A quote is the capacitors' ripple, not wire RMS; said so. "The bridge's corner" replaced by what
  `features.md` says. Using the 50 °C frame as the wire's ambient is now marked as an assumption. "54 A stays under
  70 A" reworded so it is clear the FPGA allows more than the wire.

Not checked: the two web searches and the Panasonic product page (not repeated); the 150 to 200 mm² estimate for
on-board JTAG isolation (a guess, labelled as such).
