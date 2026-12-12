# The two-channel board's bill of materials

**Rev A update, 2026-12-11.** See the [current module listing and build requirements](MANUFACTURING.md#fpga-availability). Historical USD estimates below have no guaranteed availability.

A **bill of materials** (BOM) is the shopping list: each different part
once, with how many and where. This page says what the list costs, which
parts are hard to get, and which resistors and capacitors are not rated
for the place they sit in.

- The list itself: [out/bom.csv](out/bom.csv), 129 lines (127 from
  `circuit.py`, then the FPGA module and one loose part: the CAN END
  jumper's shorting link).
- The script that makes and checks it: [bom.py](bom.py). Run
  `python3 board/dual/bom.py`. It exits 1 while any check fails.
- **It passes since 2026-12-10** (`../decisions.md`, 42). The three
  rating failures below were fixed in `circuit.py`; the checks were made
  stricter, not looser, first (each was seen to fail). `bom.py` is in
  `make check`.

## What to take away

1. **Use the quantity table below** for the current component estimate.
   It includes the FPGA module at an unconfirmed $25.53.
2. **Stock is uncertain.** The indexed listing for the specified TDK
   capacitor covered a single prototype, with two pieces to spare.
   Verify price, quantity, suffix and lead time before committing.
3. **No rating failures since 42.** The two 1 µF 16 V capacitors on the
   gate driver's VGLS pin are 25 V, the DVDD ones 10 V, and the CAN end
   resistor is a 1206.
4. **Every capacitor states its voltage and its kind** (X7R, C0G) since
   42, and the check fails a value that does not.
5. **Several key chips showed no stock at LCSC** when read on
   2026-11-29, and the Tang Primer 25K is listed as retired by two
   shops.

## Cost

Board components only. Add PCB, assembly, stencil, harness, pack fuse,
switchgear, mounting, cooling, encoder, holding brake and both external
[resistor assemblies](BRAKING.md). The estimate includes the two switched branches and four M5 brake terminals. See the CSV for
each listing, stock snapshot and quantity price. The [battery assembly](BATTERY.md)
is separate. No vendor has quoted or approved the assembly.

| Boards | Parts without the module | The module | All parts, one board | The whole run |
|---:|---:|---:|---:|---:|
| 1 | $279.60 | $25.53 | **$305.13** | $305.13 |
| 10 | $232.49 | $25.53 | **$258.02** | $2,580.24 |
| 100 | $191.11 | $25.53 | **$216.64** | $21,663.92 |

How the price at each quantity is taken: the seller's price break for
(parts per board × boards). For one board the sellers' smallest orders
add $35.54 of left-over parts (14 lines). That is not in the totals.

### How far to trust the prices

| Kind | Share of one board | What it is |
|---|---:|---|
| lcsc | $149.43 | Read from LCSC's own pages by `tools/price` on 2026-11-29, 11-30 and 12-06. **Dated: not read again.** The scripts need Selenium and geckodriver, which this machine does not have since the move to Arch. |
| stand-in | $0.12 | Estimated from a similar part. Confirm the exact order code and price. |
| distributor | $40.83 | Three brake ICs (DigiKey index) and six [Würth 74650195 terminals](https://www.mouser.com/en/ProductDetail/Wurth-Elektronik/74650195?qs=HXFqYaX1Q2xUBo7eMXPQqQ%3D%3D), 409 listed on 2026-12-11. |
| snippet | $114.44 | A web search's summary of a seller's page, 2026-12-10 to 12. The page itself could not be read. Check by eye before ordering. |
| guess | $0.30 | No price found. A placeholder (the pin headers and the shorting link). |

### The ten dearest lines (one board)

| Line $ | Quantity | Each | Part | Price kind | Stock as read |
|---:|---:|---:|---|---|---|
| 65.33 | 16 | 4.0834 | IPB027N10N5ATMA1 (the MOSFETs) | lcsc | 2,000 |
| 29.47 | 14 | 2.105 | [B40910A0107M100](https://www.digikey.com/en/products/detail/tdk/B40910A0107M100/26860487) | snippet | 16 |
| 27.90 | 6 | 4.65 | 74650195 M5 battery and brake terminals | distributor | Mouser, 409 |
| 25.53 | 1 | 25.53 | Sipeed Tang Primer 25K | snippet | retired at SparkFun and Core Electronics |
| 24.15 | 4 | 6.0387 | ADS7038IRTER (the ADCs) | lcsc | 0 at LCSC; about 5,230 at DigiKey UK (summary) |
| 19.29 | 6 | 3.2157 | INA240A1PWR (current amplifiers) | lcsc | 6,408 |
| 17.83 | 24 | 0.743 | [C1210J155K1RACAUTO](https://www.digikey.com/en/products/detail/kemet/C1210J155K1RACAUTO/26735354) | snippet | 1,574 |
| 11.54 | 2 | 5.7718 | DRV8353RSRGZR (gate drivers) | lcsc | 0 |
| 5.24 | 6 | 0.8725 | CSS2H-2512R-L500F (the shunts) | lcsc | 0 |
| 4.57 | 1 | 4.5715 | ISO7763DWR (the isolator) | lcsc | 128 |

## Rating failures (all fixed on 2026-12-10, `../decisions.md` 42)

The rule the script applies: a capacitor's stated voltage must be MORE
than 1.2 times the worst steady voltage across it (it was "at least"
until 42: a part exactly on the bound has no margin). A resistor must
dissipate no more than half its package's rated power.

### 1 and 2. C16 and C75, "1u 16V" on VGLS

- **VGLS** is the gate driver's own supply for the low-side MOSFET
  gates. The DRV8353's table gives it as 13 / 14.5 / 16 V (minimum /
  typical / maximum; `drv8353.pdf` p12, the VM = 15 V row, the highest
  it tabulates).
- 16 V × 1.2 = 19.2 V. The part is rated 16 V. **Fail.**
- TI's own pin table asks for exactly this part: "1-µF, 16-V" (same
  datasheet, pin functions). So the board follows TI and breaks this
  project's margin rule. Even the typical 14.5 V leaves only 10 %.
- A second reason to change it: a ceramic capacitor loses capacitance as
  the voltage on it nears its rating ("DC bias"). How much was not
  checked here.
- **Done (42 a):** `"1u 25V X7R"`. The footprint stays 0603. Whether a
  1 µF 25 V X7R is made in 0603 was not read in a maker's table: check it
  when the part is chosen.
- The same "1u 16V" on VCP (C15, C74) passes: 12 V at most above the
  bus, × 1.2 = 14.4 V.

### 3. R104, the 120 Ω CAN end resistor (0603)

- The **end resistor** sits across the two CAN wires at the end of the
  cable to stop echoes. It is in circuit only when the CAN END jumper is
  fitted.
- When a node sends a "dominant" bit the transceiver puts up to 3 V
  across it (`tcan1044a-q1.pdf` p6, 50 to 65 Ω load). 3² / 120 = 75 mW.
  At most five bits in six are dominant: 62.5 mW.
- A 0603 thick-film resistor is rated 100 mW (`vishay_dcrcwe3.pdf` p2).
  Half is 50 mW. **Fail** (62.5 %).
- The 5/6 is an assumption for the worst steady traffic. Real traffic is
  lighter. Inside the full rating, outside the half rule.
- **Done (42 b):** a 1206 footprint. Rev A uses the same 0.66 W Panasonic resistor for CAN and all six encoder terminations.

### Near misses (pass, with nothing spare)

- **"1u 6.3V" on DVDD** (2 parts): 5.25 V at most × 1.2 = 6.3 V exactly.
  TI asks for 6.3 V. It is 10 V since 42 a, and the stricter rule now
  fails a part exactly on the bound.
- **The 24 V wrong-plug fault** on the stop wire puts 57.6 mW in a
  10 kΩ 0603: inside its 100 mW, over half. A fault, not steady use.
- **Encoder end resistors**: 234.4 mW of 660 using 5.25 V RMS at the lowest resistance. Verify peak pulses, cable ringing and actual pad temperature.
- **Shunts at 76 A: OPEN, not a pass (42 n).** The shunt's 6 W is at a
  70 °C terminal. Above that it falls in a straight line to 0 at 170 °C
  (`bourns_css2h-2512.pdf` p3). The terminal temperature is ASSUMED to be
  82 °C: the frame at 50 °C plus phase B's 32 °C copper rise
  (`LAYOUT.md`). That gives 5.28 W. 2.888 W is 54.7 % of it: over half,
  inside the rating. The half rule holds up to a 73.7 °C terminal, and
  the rating itself up to 121.9 °C. At 70 A (2.45 W) the half rule holds
  up to 88.3 °C. `bom.py` prints the 76 A rows as OPEN only while
  `circuit.OPEN` carries them. Until 2026-12-10 this line said "passes
  by 2 %": that used 6 W at any temperature.

### Gate discharge

Each bridge switch has 100 kΩ to its own source on the switch side of
the driver trace. The twelve resistors cost about $0.02 per board and
push the upper row and its capacitors about 2 mm further down the board.
They bleed charge after an open connection over several milliseconds.
They cannot hold the switch off against a fast drain transient. See
[the open lead test](../../sim/26_gate_faults/run.py) and
[power-up model](../../sim/12_power_on/dual.py).

The DRV8353RS drives each gate directly with a set current. The gate
charge still costs heat, in the driver: 139 nC (`ipb027n10n5.pdf` p4,
maximum) × 20 kHz = 2.78 mA a MOSFET; three at 12 V and three at 16 V
is 234 mW in each driver. That is a floor; lesson 02 has the full sum.

## Ratings of the parts with no maker's number

The 43 generic 0603 values now have individual candidate codes.
The [price file](resistors.csv) records indexed US DigiKey breaks on
December 12, with the age of each listing. The 20 precision lines
(46 placements) use Yageo RT thin film, 0.1%. The other 23 use RC
thick film, 1%. Both need 0.10 W at 70 °C and a 75 V ceiling.
[Individual source documents](../datasheet-log.md#dual-rev-a-resistor-candidates-2026-12-12)
and line links are provided. Confirm temperature coefficient, thermal
derating, orderable suffix and stock. Unconfirmed listings, including
zero quantities, remain holds. Check actual divider error over temperature.
The previous column allowed 1% parts in precision positions. Discard
earlier lists. The new capacitor purchasing field also preserves the
higher of the circuit voltage rating and the calculated requirement.

The worst 0603 is the bus
and phase dividers' 41.2 kΩ at 20.4 mW and 29 V (limit 75 V).

### Ceramic selection, December 12

[The candidate list](ceramics.csv) replaces 23 generic price lines with
19 order codes. Lines sharing a code are priced separately, so a combined
purchase may cost less. Compare the current quantities before ordering.
Run `python3 board/dual/ceramics.py` with the maker sheets to verify 18
Yageo parts. The remaining 10 µF, 25 V, 0805 uses the
[Murata table](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/dynamic-model/component-list-d-mlcc-2608.ashx?cvid=20260827010000000000&la=en#page=38)
for GRM21BZ71E106KE15. DigiKey showed zero for suffix L. The
[LCSC listing](https://www.lcsc.com/product-detail/C237493.html)
showed inventory for this exact part in an older index. Check stock,
height, packing, approval and capacitance at the 12 V regulator output.

Yageo page 2 simulations show the 22 µF 25 V parts retain about 90% at
5 V and 46% at 12 V. The 1 µF 0603 25 V part retains about 40% at
12 V and 27% at 16 V. Verify the DRV8353 reservoirs and gate supply
droop under load. The open-mode 1.5 µF parts retain about 34% at
50.4 V and 28% at 60.3 V. See [the sheet log](../datasheet-log.md).
All are typical curves. Bias, tolerance, aging and temperature remain
assembly and bench holds.



The NTC thermistors are TDK B57330V2103F260 since 42 e: 10 kΩ ±1 % at
25 °C, B25/50 3380 K (`tdk_ntc_smd_0603_standard.pdf` p2, p3). The FPGA
must convert with that curve. Priced by Murata's 10 kΩ 0603 (stand-in).

## Hard to get, or one source only

| Part | Problem |
|---|---|
| Driver and bridge capacitors | TDK B40910 vibration suffix 100 only. The [100 nF KEMET](https://www.digikey.com/en/products/detail/kemet/C0805J104K1RACAUTO/26735351) showed 10,331 pieces. Verify the three capacitor listings again. |
| Sipeed Tang Primer 25K | One maker. SparkFun and Core Electronics list it as retired. Sipeed's own shop was not read. $25.53 is a marketplace listing; it was $19 at launch in 2024. |
| DRV8353RSRGZR | TI only. 0 at LCSC on 2026-11-29. Other sellers not read. |
| ADS7038IRTER | TI only. 0 at LCSC; a summary of DigiKey UK's page gave about 5,230. |
| CSS2H-2512R-L500F | Bourns only. 0 at LCSC. |
| 10NH1GBAT80B | External pack fuse. No stock or price confirmed. Excluded from board-only total. |
| LM5164DDAR, SRP7028A-6R8M, SN74LVC1G74DCTR, ESD2CAN24DBZRQ1, SRR1208-680YL | 0 at LCSC when read. Ordinary parts; other sellers likely, not read. |
| DF40C-60DS-0.4V(51) | One summary says "not recommended for new designs". Not confirmed. |
| IPB027N10N5 | Infineon only. 2,000 at LCSC. |
| CRL1206-FW-R270ELF | Bourns says 0.50 W (`bourns_crl.pdf` p1); RS and Farnell print 0.25 W. Passes either way (40 % at worst). |

Since 42 e `circuit.py` carries the maker's full order code for the
seven lines that gave a family (DRV8353RSRGZR, ADS7038IRTER,
INA240A1PWR, SN74LVC1G66DBVR, ISO7763DWR), each read from
the maker's ordering table. IPB027N10N5 stays as it is: it is the
datasheet's own "Ordering Code" (p1). Sellers list IPB027N10N5ATMA1, the
code priced; that suffix is in no maker's table read.

The CAN END header's shorting link is a line of its own since 42 h:
Sullins SPC02SYAN (2019 catalogue, printed p129). Its price is a
placeholder.

## Cheaper choices for the owner to decide

None of these is made. None has been checked against a datasheet here
beyond what is said.

1. **Bulk capacitors ($36 guessed, 16 % of the board).** The first job
   is to find any seller. If none, the choice of part goes back to
   lesson 09, which needs the ripple current rating.
2. **The module.** Buying from Sipeed's own shop at the launch price
   would save about $6.50 a board. Not read; check it is still sold.
3. **The MOSFETs ($49, 22 %).**
   `docs/research/mosfet-alternatives.md` looked for cheaper D2PAK parts
   for the other board. It has not been redone for this board's 76 A and
   60.3 V. Worth redoing before a run of 100.
4. **ADS7038 ($24).** The price barely falls with quantity at LCSC
   ($6.04 to $5.78). DigiKey's 1,000 price was summarised as about
   3.12 pounds. No drop-in from another maker was looked for.
5. **Capacitor values.** `circuit.py` has 10 µF in three forms and
   4.7 µF in two. Using one part for each value saves reel changes at
   assembly, not parts cost.

## What is not covered

- The bare board, assembly, shipping, duty, spares.
- Any price after the dates given. Stock at any seller but the one named.
- Loss of capacitance under voltage, ripple current and temperature.
- Resistor pulse ratings. Surges beyond the steady worst case (a load
  dump, a wrong plug), except the 24 V stop-wire case.
- A CAN bus where this board's 120 Ω is the only end resistor. The
  transceiver may then give more than 3 V (up to 5 V into 2240 Ω, same
  table; no row for 120 Ω). At 5 V that is 174 mW: inside the 1206's
  660 mW at 70 °C.
- Regulated rails are taken as nominal + 5 %. That is an allowance, not
  a datasheet figure.
- Whether each footprint fits the part priced.
- The shunts' real terminal temperature. 82 °C is an assumption, and it
  leaves out the heat of the low-side MOSFET's drain tab on the same
  copper.
- The chips' own ratings: `circuit.py` and `check.py` do that.

## Hand calculations the script checks (within 1 %)

| What | By hand |
|---|---:|
| One 41.2 kΩ of the bus divider: (60.3 V / 85.7 kΩ)² × 41.2 kΩ | 20.40 mW |
| A shunt at 76 A: 76² × 0.5 mΩ | 2.888 W |
| CAN end resistor: 3² / 120 × 5/6 | 62.5 mW |
| Encoder end resistor: 5.25² / 117.6 Ω | 234.375 mW |
| VGLS capacitor needs 16 × 1.2 | 19.2 V |
| A bus capacitor needs 60.3 × 1.2 | 72.36 V |
| Gate drive: 3 × 139 nC × 20 kHz × (12 + 16) V | 233.5 mW |
| 0.27 Ω at 610 mA | 100.5 mW |

The script also fails if the three totals above, or the module's price,
stop matching what it computes.

## In `make check`

Added on 2026-12-10 (42): `python3 board/dual/bom.py`.
