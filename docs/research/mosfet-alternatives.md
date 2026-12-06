# Cheaper MOSFETs in place of the CSD19536KTT

A study, 2026-11-30. Nothing here is decided or on the board: it lists
the choices for the owner. It follows the price estimate of 2026-11-29,
which found that the ten CSD19536KTT MOSFETs cost $17.71 each at LCSC.
That is $177 a board, about half of all the parts. LCSC also had only
one in stock.

The sums are rerun by [mosfet_alternatives.py](mosfet_alternatives.py),
which is part of `make check`.

**Outcome, 2026-11-30:** the owner chose the IPB027N10N5
(board/decisions.md, 34). Putting it on the board found three things
this study had not:

- **It cannot be the battery switch.** That MOSFET is held half on
  while the capacitors charge. At 50 V its safe area is about 0.3 A
  held, against the 1 A the start draws. The owner then chose
  Infineon's IPB020N10N5LF for the switch: see "The battery switch"
  below.
- **The board's sum uses the "max" curve.** Infineon's diagram 9 has
  one, and it rises 1.65 times by 125 °C, not the typical curve's 1.56.
  So the board's worst case is 110 °C, not this study's 107.
- **The gate driver's short-circuit setting goes from 0.4 to 0.5 V**
  (lesson 08).

## What to take away

- **The best like-for-like part is Infineon's IPB027N10N5.** It costs
  $4.08 against $17.05 (both for 10 or more), so ten on a board cost
  about $130 less. It comes in the same D2PAK package and runs a little
  hotter: 107 °C against 102 in the worst case, where our limit is
  125 °C.
- **Cheaper D2PAKs exist**, down to $0.51. Each has a catch: it runs
  too hot, it is rated only to 150 °C, it is from a small maker whose
  datasheet gives only typical values, or there is little stock.
- **The coolest parts need a new footprint** (D2PAK-7 or TOLL; TOLL is
  explained below). Most of them carry so much gate charge that the gate
  driver chip runs over its warning temperature at 20 kHz.
- **Gate charge matters as much as resistance here.** The gate driver
  (the DRV8353) fills each MOSFET's gate on every switching edge, and
  that charge heats the driver. Several low-resistance parts fail on
  this, not on their own heat.

## How the candidates were found

- **Searched:** LCSC's catalogue, through its own search on its web
  page, on 2026-11-30. The filter was single MOSFETs rated 80 or
  100 V, in stock, in D2PAK, D2PAK-7, TOLL and similar large packages.
  That gave 809 N-channel parts. LCSC is the shop JLCPCB assembles
  from.
- **Kept:** parts with at most about 3.5 mΩ at 10 V by LCSC's own
  listing, at least 100 in stock, and only 100 V parts. The owner has
  not yet settled 80 V against 100 V (features.md, row N), and the
  board uses 100 V today (decisions.md, 1).
- **Left out:**
  - parts LCSC lists under another maker's part number with a suffix
    (for example "-JSM", "-HXY", "-MS"), which are other makers' copies;
  - TI's own siblings of the current part (CSD19532KTT, CSD19535KTT,
    CSD19505KTT). They share its footprint, but LCSC had under 50 of
    each from TI, and their datasheets were not read for this study.
- **Read:** 24 datasheets, each for these figures, with page numbers:
  - resistance at 10 V (the maximum);
  - how far it rises by 125 °C;
  - junction-to-case thermal resistance;
  - gate charge, total and gate-to-drain;
  - the highest junction temperature allowed.

  Two helpers read the datasheets. Six values were checked against the
  PDF text by hand: IPT015N10NF2S, FDBL86062-F085, NCEP020N10LL,
  IPB027N10N5, NTB004N10G and STB15810.

## How each was judged

These are the board's own sums, from `board/channel/thermal.py` and
`gatedrive.py`, with the candidate's figures put in. The script first
checks that its sums give the board's answers for the CSD19536KTT.

- **Hottest MOSFET:** 60 A with the motor held still, one MOSFET
  carrying it all, the frame at 50 °C. Our limit is 125 °C.
- **Switching heat:** what one half-bridge loses on its switching edges,
  at 60 A with the motor turning. It grows with the gate-to-drain
  charge.
- **Gate driver:** its chip temperature at 20 kHz, by TI's method. Its
  thermal warning starts at 130 °C at the earliest.

## Same package as now (D2PAK, 3 leads)

These probably fit the board's pads, but not one has been compared with
our footprint yet. Prices are LCSC's for 10 or more, on 2026-11-30.

| Part | Maker | Price | In stock | Hottest MOSFET | Switching | Driver | Catch |
|---|---|---|---|---|---|---|---|
| CSD19536KTT (until 2026-11-30) | TI | $17.05 | 1 | 102 °C | 2.2 W | 117 °C | Price and stock |
| **IPB027N10N5** | Infineon | $4.08 | 2,000 | 107 °C | 3.0 W | 114 °C | Maximum values guaranteed; best of this group |
| LWT1H02H5 | Lewa | $1.27 | 651 | 98 °C | 2.8 W | 108 °C | Rated to 150 °C; figures tested at only 20 A; small, new maker |
| MDE10N026RH | Magnachip | $0.84 | 159 | 105 °C | 3.6 W | 115 °C | Few in stock; 120 A package limit |
| CRSS028N10N | CR Micro | $1.00 | 6,009 | 110 °C | 3.9 W | 120 °C | Rated to 150 °C; typical gate charge only |
| HYG028N10NS1B | Huayi | $1.20 | 762 | 114 °C | 6.2 W | 122 °C | Package limit about 115 A in a figure, 230 A in the table |
| IPB035N10NF2S | Infineon | $0.51 | 1,262 | **127 °C** | 1.8 W | 106 °C | Cheapest and easiest on the driver, but over our limit |

## A new footprint (D2PAK-7 or TOLL)

TOLL is a flat package with leads, about two-thirds the area of a D2PAK.
D2PAK-7 is a D2PAK with seven leads. These figures assume the D2PAK's
copper and 90 vias under the part. A TOLL's tab is smaller, so its real
figure is hotter.

| Part | Package | Price | In stock | Hottest MOSFET | Driver | Catch |
|---|---|---|---|---|---|---|
| IPT015N10NF2S (Infineon) | TOLL | $1.02 | 8,445 | 81 °C | **137 °C** | The driver needs about 17 kHz instead of 20 |
| FDBL86062-F085 (onsemi) | TOLL | $6.02 | 2,003 | 93 °C | 110 °C | Automotive grade (AEC-Q101); lowest gate charge here |
| IPB017N10N5 (Infineon) | D2PAK-7 | $4.42 | 1,946 | 82 °C | 130 °C | Driver at its limit; the PDF is a scan |
| MDT10N023RH (Magnachip) | TOLL | $0.92 | 2,032 | 99 °C | 120 °C | Typical gate charge only |
| AOTL66912 (AOS) | TOLLA | $2.16 | 2,320 | 84 °C | **132 °C** | The datasheet has no outline drawing |

The 17 kHz is a hand figure. The driver reaches 130 °C when its
gate-charge heat is 70/24.7 − 0.91 = 1.92 W. Then 1.92 W ÷ (3 × 242 nC ×
151.2 V) = 17.5 kHz.

## Ruled out, and why

- **Too hot at 60 A:**
  - IPB042N10N3G: 144 °C.
  - NTB004N10G: 139 °C. Its maximum is 4.2 mΩ; LCSC lists 3.4, which
    is the typical value.
  - STB15810: 137 °C. ST's datasheet is also headed "custom data", for
    one customer.
- **Gate driver over 130 °C at 20 kHz,** with about twice the Infineon
  parts' gate charge, and only a typical value at that:
  - NCEP023N10D and NCEP026N10D;
  - SFB024N100C3, whose figures also look the same as CR Micro's and
    disagree with its own tables;
  - NCEP020N10LL;
  - CRSZ025N10NZ;
  - HYG016N10NS1B6, HYG016N10NS1TA and IAUT300N10S5N015.
- **Weak datasheets:**
  - The Huayi parts give only typical figures, and some of their current
    ratings contradict their own graphs.
  - LWT1H02HB, like LWT1H02H5, is tested at only 20 A and rated to
    150 °C.
  - HYG015N10NS1TA passes (80 °C, driver 128 °C), but on a typical gate
    charge only, which leaves no room.

## What this does not cover

- **The solder pads.** Before any part goes on the board, its drawing
  must be compared with our D2PAK footprint, which comes from TI's
  KTT0002A drawing. `check.py` section 6 checks the pads.
- **The battery switch.** It holds its MOSFET half-on while the
  capacitors charge, so its part must be checked against the safe
  operating area. That is the graph of current against voltage the part
  survives. Five datasheets have no steady (DC) line on that graph:
  AOTL66912, IAUT300N10S5N015, STB15810, NTB004N10G and FDBL86062-F085.
- **Resistance when hot.** For most parts the rise by 125 °C is read by
  eye from a curve, to about ±0.1. Only AOTL66912 gives it in a table.
- **Other shops.** Stock and price were read at LCSC only. DigiKey's bot
  check refused the browser, and Mouser's page came back empty.
- **Measurement.** Nothing here is measured. Each figure comes from a
  datasheet, put into the board's existing sums.

## Documents

All were fetched on 2026-11-30 from LCSC's copies (datasheet.lcsc.com),
not from the makers' own sites, into `~/.cache/foc-datasheets/mosfet-candidates/`.
They are not stored in the project. Page numbers are PDF pages, counted
from 1. Read the "Revision" column for how current each copy is.

| Part | LCSC number | Maker | Revision as printed | SHA-256 (first 16) |
|---|---|---|---|---|
| IPB027N10N5ATMA1 | C3289234 | Infineon | Rev. 2.4, 2017-07-11 | 404e72ed35b614ee |
| IPB035N10NF2SATMA1 | C43312110 | Infineon | Revision 1.0, 2025-01-20 | cb6596ce5db78623 |
| IPB042N10N3G | C69300 | Infineon | Rev. 2.9, 2017-07-17 | 962f3900461d5c1b |
| CRSS028N10N | C497213 | CR Micro | Rev 4.0, 2023/11/20 | 963f7d31a856385e |
| NCEP026N10D | C2686676 | NCE | V1.0, no date | 9ed91804ba29087c |
| NCEP023N10D | C918239 | NCE | V4.0, no date | f6d30b4971d68674 |
| SFB024N100C3 | C49257108 | Scilicon | Rev1.0, 2023-6-23 | 40fde820b9b45045 |
| LWT1H02H5 | C54221164 | Lewa | Rev 1.0, Jan. 2022 | b82632465c1a0d4c |
| MDE10N026RH | C40262882 | Magnachip | Version 1.3, Jan. 2021 | 949f64b6aa5f04f8 |
| STB15810 | C620154 | ST | DocID030395 Rev 1, March 2017 | 5edba837287703ad |
| NTB004N10G | C898797 | onsemi | Rev. 4, January 2022 | 83fb1ea35154ab74 |
| HYG028N10NS1B | C2886382 | Huayi | V1.0, no date | aaff48720357c888 |
| IPB017N10N5 | C536479 | Infineon | Rev. 2.3, 2016-09-23 (a scan, no text) | 0f0581ab5c678cec |
| HYG016N10NS1B6 | C19268963 | Huayi | V1.0, no date | 7fc2ffa9e2e3f28c |
| LWT1H02HB | C54221166 | Lewa | Rev 1.0, Sep. 2025 | af99199b35cef211 |
| IPT015N10NF2SATMA1 | C19632811 | Infineon | Rev. 2.0, 2022-08-04 | c4fd902a1525e125 |
| HYG016N10NS1TA | C6851451 | Huayi | V1.0, no date | e61d691d5c6ad319 |
| HYG015N10NS1TA | C2979263 | Huayi | V1.0, no date | e77f27e63adbb300 |
| NCEP020N10LL | C2686687 | NCE | V3.0, no date | c8a5598dd2fd577e |
| CRSZ025N10NZ | C42407438 | CR Micro | Rev 4.0, 2023/10/26 | 406dc4cd565e5437 |
| AOTL66912 | C3291324 | AOS | Rev. 1.0, June 2019 | 9787c34f961a46d4 |
| MDT10N023RH | C5188727 | Magnachip | Rev. 1.1, June 2021 | 6adfc77c472579b3 |
| FDBL86062-F085 | C606101 | onsemi | Rev. 3, March 2019 | facf5da0f08f6342 |
| IAUT300N10S5N015 | C5151439 | Infineon | Rev. 1.1, 2023-08-16 | 616aa4700fbb92e5 |
| IPB033N10N5LF | C536498 | Infineon | Rev. 2.1, 2017-02-16 | 73cdfbd3b6029766 |
| IPB020N10N5LF | C536484 | Infineon | Rev. 2.1, 2017-02-16 | e381a5f69131702e |
| IPB017N10N5LF | C3289286 | Infineon | Rev. 2.3, 2022-09-09 | 08dc0bc383e45b96 |
| SQM120N10-3M8 | C222435 | Vishay | S13-1433-Rev. A, 01-Jul-13 | 5a1c740db6fb21e0 |

The page for each figure is in `mosfet_alternatives.py`, beside the
figure.

## The battery switch: parts made to be held half on (2026-11-30)

The battery switch is held half on while the bus capacitors charge.
For about 31 ms it carries about 1.0 A, starting with the full 50 V
across it (`board/channel/blocks.py`, "gentle start"). The IPB027N10N5
cannot do that: about 0.3 A held at 50 V. So the switch is still a
CSD19536KTT. This section looks for a cheaper part that can.

What matters is the **safe operating area** (SOA): the graph of how
much current a MOSFET survives at a given voltage, for a given time.
Modern MOSFETs are made for switching hard on and off, and many of them
fail early when held half on. Their held ("DC") line at 50 V is far
lower than their heat rating alone would suggest. Parts sold for
"linear mode" or "hot-swap" use are built to survive it.

**Read at 50 V, from each data sheet's safe-area graph, case at 25 °C.**
The lines were found by their pixels on pages drawn at 300 dpi.

| Part | Held | 10 ms | Max on-resistance at 10 V | Gate charge, typical | Highest junction | Package | Price (10+) | In stock |
|---|---|---|---|---|---|---|---|---|
| CSD19536KTT (until 2026-11-30) | about 2.6 A | about 5 A | 2.4 mΩ | 118 nC | 175 °C | TI D2PAK | $17.05 | 1 |
| **IPB020N10N5LF** (Infineon "Linear FET") | **5.1 A** | 13.4 A | **2.0 mΩ** | 195 nC | 150 °C | PG-TO263-3 | $6.70 | 551 |
| **IPB033N10N5LF** (Infineon "Linear FET") | **3.1 A** | 8.3 A | 3.3 mΩ | 102 nC | 150 °C | PG-TO263-3 | $2.74 | 376 |
| IPB017N10N5LF (Infineon "Linear FET") | 5.0 A | 13.4 A | 1.7 mΩ | 195 nC | 150 °C | PG-TO263-7 (needs another footprint) | $3.75 | 1,020 |
| NTB004N10G (onsemi, "Wide SOA") | no held line; 1.9 A for 1 s | 3.2 A | 4.2 mΩ | 175 nC | 175 °C | D2PAK | $4.40 | 788 |
| IPB042N10N3G (Infineon, older OptiMOS 3) | 0.7 A | 1.7 A | 4.2 mΩ | 88 nC | 175 °C | PG-TO263-3 | $0.49 | 32,474 |
| IPB027N10N5 (the bridge's) | 0.3 A | 0.9 A | 2.7 mΩ | 112 nC | 175 °C | PG-TO263-3 | $4.08 | 2,000 |

Where each comes from:
- **IPB020N10N5LF and IPB033N10N5LF:** data sheet Rev. 2.1 (2017-02-16). Safe area on page 6 (diagram 3);
  resistance, gate charge and junction temperature on pages 3 and 4.
- **IPB017N10N5LF:** data sheet Rev. 2.3 (2022-09-09), the same pages.
- **NTB004N10G:** page 4, figure 11.
- **IPB042N10N3G:** page 5, diagram 3.
- **CSD19536KTT:** board/datasheet-log.md.

Two more were read and set aside. Their held lines are as large as their
heat ratings alone would allow (the power rating spread over 50 V). That
suggests the line was drawn from the heat rating, not from a test at this
voltage. They were not trusted for this job:
- **Vishay SQM120N10-3M8:** about 8 A held (page 5).
- **CR Micro CRSS028N10N:** about 4.4 A held (page 5).

**Both Infineon "LF" parts in the 3-lead D2PAK fit the footprint now on
the board.** Their package drawing (page 10) is the same document,
Z8B00003324 revision 01, with the same numbers as the IPB027N10N5's.

**The controller still copes with the larger gate.** TI asks for a
bootstrap capacitor of at least the gate charge over 1 V (TPS4811
SLUSEE5E, page 31, equation 20). For 195 nC that is 195 nF; the board
has 1 µF.

**What to take away:**
- **Either LF part can do the job.**
  - The IPB020N10N5LF holds about twice the CSD19536KTT's current at
    50 V, and has less resistance. It costs $6.70 against $17.05.
  - The IPB033N10N5LF holds a little more than the CSD19536KTT, for
    $2.74. Its resistance is higher, 3.3 mΩ against 2.4.
- **Their cost is the junction limit:** 150 °C, against 175 °C for the
  others.

**Outcome:** the owner chose the IPB020N10N5LF (board/decisions.md,
34). `board/channel/blocks.py` checks it against the start-up current,
and its gate charge against the controller's bootstrap capacitor.

**Not covered here:**
- **Heat in a hot case.** Every graph above is for a case at 25 °C. A
  hotter case lowers the held line.
- **The switch's own heat when fully on.** It carries the whole battery
  current all the time. Nothing on the board checks that heat yet, for
  this part or for the reverse-battery MOSFET beside it.
- **The data sheets' origin.** They are LCSC's copies, not fetched from
  infineon.com.
