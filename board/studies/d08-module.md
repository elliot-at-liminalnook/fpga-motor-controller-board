# Owner decision study d08-module: where the FPGA comes from

Written 2026-12-10, read-only. Nothing was built or simulated for this study. Web facts are marked
"search summary" where only a search engine's summary was read, not the seller's own page.

## The question, in one sentence

The board's only FPGA is the Sipeed Tang Primer 25K plug-in module, two shops list it as retired, and nobody
else makes a module that fits its socket: do we keep it (and buy spares), put the same FPGA chip straight on our
board, or move to a different FPGA?

## Why it matters, in plain words

- A **module** is a small finished board carrying the FPGA chip, its power supplies, its memory chip that holds
  the design (the "flash") and its clock. Ours plugs into two 60-pin sockets on our board.
- The project's goal is a design anyone can check **and build**. If the one module it needs can no longer be
  bought, nobody can build the board, however good the rest is.
- Nothing else plugs into that socket (see option B). So the module is a single point of failure for supply.
- The FPGA design (`fpga/dual`) is written for this module's chip, the Gowin **GW5A-25**. How much of that work
  survives depends on whether the replacement uses the same chip.

## What the design depends on today

| Dependency | Figure | Source |
|---|---|---|
| The chip's size | 23,040 LUT4 (a LUT4 is one small logic cell), 28 multiplier blocks (27 × 18 bits, called DSP blocks), 56 block RAMs, 6 PLLs (a PLL is the chip's own clock multiplier) | Gowin DS1103-1.1.1E table 1-1, p2–3 |
| What our design uses | 18,028 LUT4 (78 %), 5 multiplier blocks, 6 block RAMs, 1 PLL; runs at 65.7 MHz where 36 MHz is needed | `fpga/dual/README.md`; `fpga/dual/build/report.txt` of 2026-12-10 14:57 (same figures as the 13:48 report `board/STATUS.md` cites) |
| The real ceiling | nextpnr (the open place-and-route tool) placed 17,436 places by yosys's count and could not place 18,759: about 1,300 places left | `fpga/dual/fit.py` docstring; `fpga/dual/README.md` "How full it can get" |
| Logic still to come | the gate-driver set-up block, about 110 places (`fpga/dual/DRV8353.md` 25, 451); then sys_ok, temperature reads, a speed bound, held-current fold-back, encoder-loss detection, more identification steps (scratch `integration_todo.md`, lessons 21 and 22 on their branches). None of these is sized yet | as named |
| Gowin-only building blocks | `MULTALU27X18` multiplier (`rtl/mul_dsp.v`, Gowin UG305 p43–44); `PLLA` clock multiplier (`rtl/tang25k_top.v`, UG306 p71) | `fpga/dual/README.md` |
| Open tools | yosys, nextpnr-himbaechel and apicula 0.36 (the open map of Gowin chips). The device string is `GW5A-LV25MG121NC1/I0` | `fpga/dual/README.md` section 2; `~/.local/opt/fpga-tools` |
| Pins | 42 pin assignments in `tang25k.cst` (41 board signals and the 50 MHz clock on ball E2), plus `SYS_OK` on ball G8 still to add, plus the 4 programming (JTAG) pins. All 3.3 V | `fpga/dual/tang25k.cst`; `board/decisions.md` 41 a; `board/dual/circuit.py` JTAG_PINS |
| Electrical | the chip's pins pull up by up to 400 µA while it loads, which set our 1.5 kΩ pull-downs | DS1103 table 3-16; `board/features.md` row 1 |
| Mechanics | two Hirose DF40C-60DS-0.4V(51) sockets, outline 22.86 × 17.78 mm, four 1.7 mm holes | `board/features.md` row 2; Sipeed's footprint file |
| Module supply | 3.6 to 5.5 V in; running current not published by Sipeed or Gowin (an allowance of 200 mA at 5 V is used) | Sipeed spec v1.0 section 1.4 "Working Conditions", p5 (working current: "Depends on actual operating conditions"); `board/dual/circuit.py` OPEN, first line |

## What is known about supply (2026-12-10)

- SparkFun (DEV-24511) and Core Electronics list the module as retired. Core Electronics' page was read today:
  "Retired Product … no longer available", no date, and it points to a product named only "FPGA".
- DigiKey's regional pages disagree (search summary today): Singapore 7 in stock and "no longer manufactured";
  China "Active", 9 in stock; UK "Active", 0. Mouser "non-stocked, lead time 2 weeks" (search summary).
- Sipeed's own AliExpress store, the likely remaining source, was **not read** (it needs a browser).
- Price: $25.53 a marketplace listing (`board/dual/BOM.md`); $19 at launch in 2024 (search summary).
- No announcement from Sipeed of an end of life was found.

So: probably at end of life, not yet gone. Unconfirmed until the owner reads Sipeed's own shop.

## The options

### A. Keep the Tang Primer 25K, and buy spares now

- **Numbers:** $25.53 each (`BOM.md`). Same 23,040 LUT4, same pins, same socket.
- **Cost:** money only. Five modules ≈ $128 at that price. No design change.
- **Board area:** unchanged (406 mm² of module outline, plus its keep-out).
- **Unblocks:** layout and the first board can go ahead now. All of `fpga/dual`, `sim/20_module_socket` and
  `dual/compare_module.py` stay valid.
- **Blocks / leaves open:** anyone else building the board later may find no module. The finest soldering on the
  board stays the 0.4 mm socket; "plugged in half a turn round" stays an open risk. Logic room stays ~1,300 places.

### B. Another module on the same socket

- **None found.** No source says any other module uses the Primer 25K's two-socket pinout.
- The nearest Sipeed module, the **Tang Mega 60K**, carries a GW5AT-LV60PG484A (59,904 LUT4, 118 multipliers),
  but its module is 35 × 45 mm with a different board-to-board connector whose part and pinout are not given
  (Sipeed wiki page, read today). Its chip family's map in apicula is `GW5AT-60B`; the project's research
  (`docs/research/fpga-on-the-channel.md`, line 66) records Gowin's larger parts as "work in progress" in apicula. That note dates from apicula 0.29; the apicula 0.36
  installed here does ship a `GW5AT-60B` table (`apycula/GW5AT-60B.msgpack.xz`), but whether nextpnr and gowin_pack
  build working designs for it was not checked.
- **Cost:** a new socket, pin table and constraint file, `sim/20` again, and a risk to the "open tools only"
  rule. **Area:** 1,575 mm² against 406 mm², about 1,170 mm² more. Price: not read.
- **Unblocks:** 2.6 times the logic, if the open tools handle that chip. **Blocks:** everything in block 2 and
  the FPGA's pin work is redone.

### C. Put the same chip, the GW5A-25, on our own board ("chip-down")

Same die, so the logic, the multiplier blocks and the PLL carry over, and the fit numbers should too. Timing
depends on where the pins are, so for C2 it must be built again (C1 keeps the same balls). Two packages
matter:

| | C1: MG121N (the module's own package) | C2: LQ144 (a flat package with legs) |
|---|---|---|
| Pitch, size, user pins | 0.5 mm ball grid, 6 × 6 mm, 82 pins | 0.5 mm legs, 20 × 20 mm body, 109 pins |
| Source | DS1103 table 1-2, p3 | DS1103 table 1-2, p3; pin list UG985-1.9.5E p19–25 |
| In apicula 0.36's tables | yes (`GW5A-LV25MG121NC1/I0`, our build today) | yes (`GW5A-LV25LQ144C1/I0`, 109 pins listed); never built by us, and whether anyone has run it on hardware is not known |
| Our pin file | can stay exactly as it is (the same balls) | redone from `circuit.py`, bank check against UG985 again |
| For sale | listed at LCSC (C45617374); a search summary gave about $44.55 at 30+ and 490 in stock; the page itself showed neither | not found in one search |
| Soldering | balls under the chip: not hand-solderable; a 0.5 mm grid probably needs vias in the pads (unverified: the board maker's rules not read) | legs visible: can be soldered and inspected by hand |

What comes with the chip (it is on the module today: Sipeed schematic 52300, `docs/datasheets/sipeed_tang_primer_25k/
som_52300_schematic.pdf`, shows the GW5A-25, a W25Q64 flash, a 50 MHz oscillator and three buck regulator chips: a
TMI7003C triple buck (U1300) for 1.8, 2.5 and 3.3 V, and two single bucks, SY8089AAC with ETA3409A/TCS4201 named
as alternatives (U1301, U1302), for 1.2 and 0.9 V):

- **Rails:** the core (VCC) must be 0.87 to 1.03 V with 3 % ripple; VCCX 2.375 to 3.465 V; VCCLDO 1.14 to
  3.465 V (higher costs more power; UG985's older power sheet, p11, still says 3.3 V, and DS1103 1.1.1E says it
  raised this figure on 2026-12-07); banks 1.14 to 3.465 V (DS1103 table 3-6, p48). The supply ramp limits are in
  DS1103 table 3-7 (p48). Where two supplies share a pin, both ranges must be met at once (note under table 3-6).
- **Which supply pins each package has** (UG985-1.9.5E pin lists, read for this review):
  - **C2, LQ144** (p24–25): VCC, VCCIO0_4_VCCLDO (VCCLDO shares pins with banks 0 and 4), VCCIO10_VCCX, the other
    banks, VEFUSE. No MIPI supplies. So for C2 **only the core needs a new rail**; the rest can take our 3.3 V.
  - **C1, MG121N** (p17–18): besides VCC (F4, E9, F8) and VCCLDO (J6), it has the MIPI supplies VDD12M (K3,
    1.14 to 1.32 V), VDDAM (C8) and VDDDM (D9) (both 0.87 to 1.0 V), and VCCX_VDDXM. Sipeed's module puts K3 and J6
    on its 1.2 V, C8 and D9 on its 0.9 V with the core, and VEFUSE (D3, labelled VQPS) on 1.8 V. Whether the MIPI
    supplies may be left unpowered when MIPI is unused was **not found** in UG985 or DS1103; until it is, C1 needs
    **two new rails, about 0.9 V and 1.2 V**, not one.
  - VEFUSE can go to ground or be left open when the eFuse is not written (DS1103 table 3-6 note 2).
- The TLV62569 already on the board runs from 2.5 to 5.5 V and adjusts from 0.6 V (SLVSDG1C p1), so the new
  rail(s) can use a part we already have.
- **Parts, estimated (not drawn):** one regulator (C2) or two (C1) with coil and capacitors, the flash, an oscillator,
  decoupling: some 15 to 25 parts. Minus two sockets and the four 1.7 mm holes.
- **Cost:** the bare chip alone (C1, search summary) is about $44.55, more than the whole module at $25.53.
  C2's price is not known. Plus the support parts.
- **Area:** C2's body is 400 mm² (DS1103's "20x20"); its legs stick out past the body, by an amount in Gowin's
  package drawing, which was not read. So C2 is somewhat larger than the module's 406 mm², plus the support parts (not laid out). C1's chip is
  36 mm², so C1 is likely smaller than today even with its support parts.
- **Unblocks:** a board others can build from parts sold by distributors, not one shop; the module's unknown
  current becomes a rail we design and can size; the 0.4 mm socket and the half-turn risk go. C2 adds 27 spare
  pins (109 against 82) for things now left unwired, such as the encoder supply's fault output.
- **Blocks:** the started layout around the socket (`board/dual/layout.py`, `LAYOUT.md`) is partly redone;
  block 2 and `sim/20_module_socket` are redone; the new rail (C2) or two (C1) go into `sim/17_supplies`; new datasheet-log entries
  for every pin. **It does not add logic room:** the same ~1,300 places.

### D. A different FPGA family (for example Lattice ECP5)

- **Numbers:** the LFE5U-25F has 24k LUTs and 28 multipliers of 18 × 18 (`fpga-on-the-channel.md` line 83,
  citing ECP5-DS p12; that datasheet is not in `docs/datasheets/` now). The earlier channel board used the
  LFE5U-45F: 44k LUTs, 72 multipliers, 256-ball 0.8 mm grid (`board/STATUS.md` line 220). The open tools
  (Project Trellis) "support all ECP5 devices" (`fpga-on-the-channel.md` line 65). One plug-in ECP5-25 module, the
  iCESugar-Pro, is a SODIMM card with 106 pins, priced £64 to $139 (search summaries, not read).
- **Cost:** the most work. `mul_dsp.v` (a 27 × 18 product needs two 18 × 18 blocks), the PLL, the constraint
  format, `build.py` and `pnr_facts.py` (both read apicula's tables), the pull-down sums (Gowin's 400 µA), block
  2 and `sim/20` all redone.
- **Unblocks:** only the -45F gives more room (about twice the logic). The -25F is about the same size as now.
- **iCE40UP5K is out:** 5,280 cells (`fpga-on-the-channel.md` line 83) against our 18,028.

## Recommendation

**Now: option A. The owner reads Sipeed's own shop and, if it still sells the module, buys spares for every board
planned plus some (five is a reasonable start). Keep the socket for the first board.** Reason: the first board is a
test board; the whole FPGA build, block 2 and `sim/20` are done for this module, and a spare costs $25.53 against
weeks of redesign.

**For the board other people build: plan option C, the same GW5A-25 put on our board,** and decide between C1 and
C2 only after two facts are in: whether the LQ144 chip can be bought, and whether the chosen board maker can do a
0.5 mm ball grid. Reason: C keeps every line of FPGA work and the fit figures (C1 keeps the timing figures too; C2's must be
built again), and removes the one-shop dependence. C2 is preferred if it can be bought (hand-solderable, checkable, 27 more pins, one new rail); C1 if not
(same pin file, seen listed at LCSC, but probably two new rails).

**Do not move to B or D for supply alone.** They cost the most rework and B risks the open-tools rule. They
become the real question only if the logic runs out: the integration list may well exceed the ~1,300
places left (only the gate-driver block, about 110, is sized; the README warns that more than a few hundred
places may not fit). That is a separate decision (logic room), and it should be taken together with this one, because
if a larger chip is needed anyway, option C on the 25K is the wrong place to spend the effort.

## What would confirm it after the choice

- **A:** `board/dual/BOM.md` and `bom.py` carry the seller, the date, stock and price read from Sipeed's own
  shop, not a summary; `board/questions.md` line 607 closed; spares in hand counted in `board/STATUS.md`.
- **C:** `fpga/dual/build.py` passes with the new device string (placed, routed, timed, every pin on the ball the
  new `.cst` gives); `test_cst.py` checks the banks against UG985's pin list for the new package (and its planted
  faults are still caught); `dual/check.py` gains the core rail's sums (0.87 to 1.03 V over tolerance, 3 %
  ripple, DS1103 table 3-6) and its ERC passes; `sim/17_supplies` simulates the new rail against a hand
  calculation; `sim/20_module_socket` is redone for the chip's own pins; each new IC pin is in
  `board/datasheet-log.md`. On the first board: a design loads, the PLL locks, and status bit 10 shows all five
  multiplier blocks passed their own check.
- **Either way:** `fpga/dual/fit.py` after each logic addition from the integration list, to see the remaining
  room before it is spent.

## Not covered

- Sipeed's own shop, Gowin's lifetime plans for the GW5A-25, and the LQ144 chip's price were not read.
- The board maker's rules for 0.5 mm ball grids were not read.
- The support-part count and area for option C are estimates; nothing was drawn or laid out.
- Whether apicula's LQ144 map has ever been run on hardware is not known.
- Whether the MG121N's MIPI supplies (VDD12M, VDDAM, VDDDM) may be left unpowered when MIPI is unused: not found
  in UG985 or DS1103; UG987 (the schematic guide) was searched for the names only, not read through.

Sources on the web, read 2026-12-10: [Core Electronics](https://core-electronics.com.au/sipeed-tang-primer-25k.html),
[Sipeed Tang Mega 60K wiki](https://wiki.sipeed.com/hardware/en/tang/tang-mega-60k/mega-60k.html),
[LCSC C45617374](https://www.lcsc.com/product-detail/C45617374.html); search summaries only:
[SparkFun](https://www.sparkfun.com/sipeed-tang-primer-25k.html),
[DigiKey SG](https://www.digikey.sg/en/products/detail/sparkfun-electronics/24511/22257498),
[CNX launch report](https://www.cnx-software.com/2024/01/03/sipeed-tang-primer-25k-board-23040-logic-cells-fpga-prototyping-development/),
[iCESugar-Pro on Tindie](https://tindie.com/products/johnnywu/icesugar-pro-fpga-development-board).

## Reviewed (2026-12-10)

Every figure was checked against its source: DS1103-1.1.1E tables 1-1, 1-2, 3-6, 3-7, 3-16; UG985-1.9.5E pin lists
and power sheet; UG305 and UG306 pages as cited in `mul_dsp.v` and `tang25k_top.v`; the Sipeed spec and module
schematic; `fpga/dual` README, `fit.py`, `DRV8353.md`, `tang25k.cst` (42 IO_LOC lines) and `build/report.txt`;
`board/features.md`, `decisions.md` 41 a, `BOM.md`, `STATUS.md` 220, `questions.md` 607, `circuit.py`;
`docs/research/fpga-on-the-channel.md` lines 65, 66, 83; apicula 0.36's own package table (LQFP144: 109 pins,
`GW5A-LV25LQ144C1/I0` listed); Sipeed's Tang Mega 60K wiki page (chip, 59,904 LUT4, 118 DSP, 35 × 45 mm confirmed).
The arithmetic (1,323 places, 406 mm², 1,575 mm², 2.6 times, $127.65, 27 pins) is right. Corrected:

1. **The module's regulators:** not "four bucks, ETA3409A/TCS4201". The schematic shows three chips: a TMI7003C
   triple buck (1.8, 2.5, 3.3 V) and two SY8089AAC single bucks (1.2, 0.9 V), with ETA3409A/TCS4201 as alternatives.
2. **"Only the core needs a new rail"** held for C2 (LQ144) only. The MG121N has MIPI supply pins, VDD12M (1.14 to
   1.32 V) among them, which Sipeed feeds from 1.2 V; so C1 probably needs two new rails. The "not read" pin
   question is now answered from UG985 and the module schematic. Parts estimate, "Blocks" and the C1/C2
   recommendation updated to match.
3. **Sipeed spec section:** the supply range is in section 1.4 (p5), not 1.2.
4. **UG985 page:** the LQ144 pin list runs p19–25, not p19 alone.
5. **C2 area:** 400 mm² is the body only; the legs add to it (amount not read).
6. **Timing for C2:** "every timing figure carries over" was too strong; a new package moves the pins, so it must
   be built again. Fit and logic still carry over.
7. **Build reference:** the latest build report is 14:57 with the same figures; 13:48 is the one STATUS.md cites.
8. **apicula and the GW5AT-60:** the "work in progress" note is from apicula 0.29; 0.36 ships a GW5AT-60B table.
9. **"Very likely exceed"** softened: only the gate-driver block (about 110 places) is sized.

Not re-checked (web, search summaries only): DigiKey and Mouser stock, the LCSC price, SparkFun and Core
Electronics' "retired" status, the iCESugar-Pro price.
