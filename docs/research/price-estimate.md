# What five boards would cost to have made

A study, 2026-11-29 and 2026-11-30, with the parts and JLCPCB's assembly
worked again on 2026-12-06. It estimates what three makers would charge
for five assembled boards, as the circuit stood on 2026-12-06 (with the
Infineon MOSFETs of board/decisions.md, 34, and the audit fixes of
board/decisions.md, 35). The makers are the three
in [docs/reference/fabricators](../reference/fabricators/README.md):
JLCPCB, PCBWay and MacroFab.

Nothing was ordered, uploaded or added to a cart. Every price was read from
a maker's public calculator or price list. The board itself is not finished
(its routing is incomplete), but its price depends on its size, layers,
holes and parts, not on its tracks.

The sums are redone by [price_estimate.py](price_estimate.py), which is
part of `make check`. It fails when the circuit or the price list no longer
gives the parts figure below. The lines each calculator showed are kept in
[price-estimate/quotes.txt](price-estimate/quotes.txt). The LCSC prices
used are kept in
[price-estimate/lcsc-prices.json](price-estimate/lcsc-prices.json).

## What to take away

| Five boards | JLCPCB | PCBWay | MacroFab |
|---|---|---|---|
| Bare boards | $127.13 | $372.15 | $740.38 (33 working days) |
| Assembly | $303.65 (worked out from their fee table) | $393.80 (their calculator, **read on 2026-11-30 and not since**) | not priced: needs the design uploaded |
| Parts (5 × $231.96) | $1,159.79 | $1,159.79 (LCSC's prices as a stand-in) | $1,159.79 (the same stand-in) |
| Shipping | about $35 | $28.95, offset by an assembly discount | not priced |
| **Total** | **about $1,626 ($325 a board)** | **about $1,926 ($385 a board)** | **$1,900 + assembly and shipping** |

- **JLCPCB is the cheapest** by about $300.
- **The parts are most of the cost:** $232 a board, of which $28.20 are
  placeholders for parts whose price was not read.
- **The audit fixes of 2026-12-06 added about $4 a board:** $1.71 of
  parts, and eight more kinds of part for JLCPCB to load ($12.17 an
  order). The new parts are a diode, two Zener diodes, a surge diode,
  gates and resistors, and two keyed CAN connectors in place of pin
  headers. Mounting holes, test points and alignment marks are bare
  board: nothing to buy or place.
- **Each board costs this much partly because five is so few.** Most
  fees are the same for 5 boards or 100.

## Before and after the MOSFET change

The first estimate, on 2026-11-29, used ten TI CSD19536KTT MOSFETs at
$17.71 each: $177 a board, half of all the parts. The owner then chose
Infineon parts (board/decisions.md, 34):
- nine IPB027N10N5s at $4.77 each;
- one IPB020N10N5LF, the battery switch, at $7.47.

| Five boards | 2026-11-29 (TI) | 2026-11-30 (Infineon) | 2026-12-06 (audit fixes) |
|---|---|---|---|
| Parts per board | $356.91 | $230.25 | $231.96 |
| JLCPCB | about $2,237 | about $1,605 | about $1,626 |
| PCBWay | about $2,551 | about $1,917 | about $1,926 (assembly not read again) |
| MacroFab | about $2,525 + labour | about $1,892 + labour | about $1,900 + labour |

## How each figure was found

**Bare boards: each maker's calculator.** The board is 180 × 150 mm with
4 layers. Each setting below is chosen because the board needs it
(docs/reference/fabricators has each maker's limits):
- **JLCPCB:** ENIG finish; vias epoxy filled and capped (under the
  MOSFETs, decisions.md 28); its 0.2 mm via option, which also adds a
  4-wire test. Each step's price is in quotes.txt. Two ounces of outer
  copper would add $42.10, but no copper weight is chosen yet.
- **PCBWay:** its 3/3 mil class, because the FPGA's 0.1 mm gaps are just
  under its 4 mil standard. At 4/4 mil the same boards are $144.85.
  Filled vias were not found in its form.
- **MacroFab:** its Extended class (3 mil) and Extended drill (the
  0.2 mm holes).

**Assembly at JLCPCB: worked out from its published fee table**
(jlcpcb.com/help/article/pcb-assembly-price, Standard PCBA, read
2026-11-29), not quoted. `price_estimate.py` prints each line. The counts
come from `circuit.py` and the footprint files:
- **Kinds of part:** 133, at $1.53 each. This is most of the charge.
- **Machine-placed joints:** 1,738 per board.
- **Hand-soldered joints:** 26 per board, the pin headers and the USB
  socket's shell.
- **X-ray:** 12 leadless parts per board (the FPGA's ball grid and the
  QFNs).

**Assembly at PCBWay: its calculator.** It was given turnkey, 5 boards,
129 kinds, 446 surface-mount parts, 6 ball-grid or QFP parts and 5
through-hole parts. The figure excludes the board and the parts. **Those
are the counts of 2026-11-30.** The calculator was not asked again after
the audit fixes, which added eight kinds of part; expect a little more.

**Parts: LCSC's prices**, the shop JLCPCB assembles from. They were read
from LCSC's search pages on 2026-11-29, for the two Infineon MOSFETs
on 2026-11-30, and for the five parts the audit fixes added on
2026-12-06.
- **Price used:** the first price break, which for resistors and
  capacitors is often 100 or more.
- **Resistors and capacitors:** one typical part of each kind stands in
  for every value. The 100 V 0805 capacitors are priced as ordinary ones,
  so they are under-priced.
- **Placeholders:** the Panasonic bus capacitors are not at LCSC ($3 each
  assumed). The motion sensor is sold there only by the reel of 5,000 ($10
  assumed). The pin headers are $0.10 each, assumed.
- **PCBWay and MacroFab** buy parts from their own distributors, whose
  prices were not read. LCSC's stand in for them.

## What could stop an order

LCSC showed **none in stock** of several parts:
- the FPGA (LFE5U-45F);
- the gate driver (DRV8353RS);
- the 12 V converter (LM5164);
- both ADCs (ADS7038);
- the shunts (CSS2H);
- the USB socket (USB4105);
- the RS-422 driver (AM26LV31E);
- the CAN protection diode (ESD2CAN24);
- the trip latch (SN74LVC1G74);
- the 12 MHz oscillators;
- the 12 V and 5 V inductors (SRN8040TA, SRP7028A).

The resistor and 0402 capacitor that stand in for many values also showed
none in stock. JLCPCB can source parts it does not stock, for a fee and a
delay that were not priced. Some of these zero figures may be a page that
had not finished drawing when it was read: a common 10 kΩ resistor showing
none is suspicious. Check by eye before ordering.

**Now in stock:** both MOSFETs (2,000 IPB027N10N5, 548 IPB020N10N5LF).

## What would make it cheaper

- **Fewer kinds of part.** JLCPCB charges $1.53 for each kind loaded onto
  its machines, $191 of its $291. Using the same resistor and capacitor
  values wherever the design allows would cut this.
- **The USB bridge chip** is now the dearest part, at $33.68. LCSC sells
  it only by the reel. The tray version is $7.28, but none was in stock.
- **The FPGA's 0.1 mm gaps.** Widening them to 4 mil would cut PCBWay's
  bare boards from $372 to $145. It makes no difference at JLCPCB.
- **Buying in tens.** LCSC's price for 10 or more IPB027N10N5s is $4.08.
  At that price the 45 needed would save about $31.

## What this does not cover

- **A maker's own review** of the real files, which can add charges.
- **Duties and taxes:** PCBWay says it excludes them. JLCPCB's shipping
  figure was for UPS with duties paid, for a lighter board.
- **Spares** the assembler orders, and minimum order quantities.
- **MacroFab's assembly labour.** Its pages say labour is priced per line
  of the parts list, from the design's density and its BGAs; no rate is
  published.
- **DigiKey and Mouser.** DigiKey's bot check refused the browser, and
  Mouser's page came back empty.
- **Prices after the dates above.**
- **Anything about whether the board works.** It is not finished, not
  routed, and not reviewed by the owner. Nothing is sent for fabrication
  without that review (CLAUDE.md).

## Sources

- JLCPCB fee table: https://jlcpcb.com/help/article/pcb-assembly-price
- JLCPCB board quote: https://cart.jlcpcb.com/quote
- PCBWay board quote: https://www.pcbway.com/orderonline.aspx
- PCBWay assembly quote: https://www.pcbway.com/quotesmt.aspx
- MacroFab quick quote: https://factory.macrofab.com/quick_quote
- MacroFab, how ordering works: https://help.macrofab.com/knowledge/how-do-i-order-a-pcb
- LCSC search pages: the address of each is in lcsc-prices.json

The scripts that read these pages are in [tools/price](../../tools/price/README.md).
