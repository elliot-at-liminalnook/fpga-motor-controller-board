# Performance per installed dollar

**Early estimates in USD for a dual-axis node, December 12.** No supplier contacted, purchase authorized or cost ceiling assumed. Use sensitivity ranges until actual board dimensions, part lots, yield, thermal stack, leads, load and brake duty are known.

## Anchors

The [A BOM](../../board/dual/BOM.md) estimated $305.91/258.50/216.97 for one/ten/100 boards, parts only. The archived one-board table has $65.33 for sixteen switches including braking, $29.47 for fourteen bulk capacitors, $27.90 for six power terminals, $25.53 for the module, $24.15 for four ADCs and $19.29 for six amplifiers. Together $191.67, about 63%. A's [external candidate](../../board/dual/EXTERNAL.md) adds $572.01 per dual board for resistors alone. That is an indication of sensitivity to architecture, not a required price.

Indexed US single-unit price examples, subject to availability and exact grades. Recheck authorized supply and data before selection.

| Item | Example | Per node and reason |
|---|---:|---|
| [ADS7056](https://www.digikey.com/en/products/detail/texas-instruments/ADS7056IRUGR/7604308) | $8.63 | Six cost $51.78. Parallel timing and auxiliary sensing still required. |
| [AD7380-4](https://www.digikey.com/en/products/detail/analog-devices-inc/AD7380-4BCPZ/16123965) | $58.13 | Two cost $116.26. A spare synchronized channel per axis and stronger resolution. Additional differential drivers and reference. |
| [INA241A3 Q1 price proxy](https://www.digikey.com/en/products/detail/texas-instruments/INA241A3QDDFRQ1/18724273) | $4.62 | Six cost $27.72. Verify exact grade against [sensing study](TORQUE.md) before approving a substitution. |
| [LAN9252](https://www.digikey.com/en/products/detail/microchip-technology/LAN9252-ML/5252338) | $9.59 | One interface controller only. Add magnetics, ports, memory, timing and integration. |

Changing converters alone adds $64.48/node or $1,547.52 at 48 motors. Budget the 16-bit path as the P reference. Model both boards first with the 16-bit reference. H at 14 bits is a cost challenge that currently misses the [one-point trim screen](PRECISION.md). Budget another $64.48 per H pair plus differential drivers if it fails. Downselect P to 14 bits only if actual unfiltered linearity, switching and interaction pass. A $20 reduction in CPU or FPGA cost is a poor trade for a missed protection deadline.

## Small-run planning model

These are allowances, **not quotes**. Each row is mutually exclusive. P includes two premium ADCs. H uses six cost challengers. Shared reference design does not require identical procurement. Excludes optional external load cells and excludes sales tax, spares, capital fixtures, shipping and engineering time.

| Block | P | H | Main driver |
|---|---:|---:|---|
| FPGA module, clocks, config and local memory | 35–90 | 35–90 | Package escape, verified timing, device class |
| Acquisition including shunts, amplifier, ADC, drivers and references | 160–210 | 95–145 | Grade, settling and aperture |
| Power switches, gate drives, DC link and local sink electronics | 25–65 | 105–210 | Voltage, pulse and parasitic requirements |
| Safety, auxiliary supplies, power metering, encoder ports and passives | 50–105 | 65–135 | Fault coverage, two feedback ports and sensor power per axis |
| Connectors and wired Ethernet interface | 25–60 | 40–85 | Current, cable, shield and magnetics |
| **Parts subtotal** | **295–530** | **340–665** | Before fab and assembly |
| PCB, stencil share, assembly and inspection | 45–140 | 85–270 | P standard stack versus H heavy copper or localized special process |
| Local mounting, short harness and cooling | 25–95 | 75–260 | Plate, insulation, crimps and serviceability |
| **Node subtotal** | **365–765** | **500–1,195** | Per pair of fully populated axes |

At 24 axes evenly split, 6P + 6H gives $5,190–11,760. At 48 axes, 12P + 12H gives $10,380–23,520. All-H at 48 gives $12,000–28,680 before paying for extra light-touch sensing. Matched low/low and high/high differences of $1,620–5,160 depend on assumptions and overlap considerably. A shared precision acquisition design at volume, a four-axis P node, lower pin count and selective telemetry population are meaningful cost experiments. For four axes a $60 common block shared once instead of twice saves at most $15 per axis before larger logic and failure-domain costs.

### Robot-level services

Keep these **additional** allowances separate. They are scale examples for 48 axes. Do not add overlapping alternatives or treat incomplete totals as installed quotes.

- Add $10–35 per Ethernet cable and allocated switch port ($240–840 for 24 nodes). Compare isolated CAN at $5–15/node plus $40–150 per gateway segment ($440–1,560 at eight segments and 500 Hz), adjusting out the Ethernet interface already budgeted. EtherCAT in a chain adds an estimated $20–50 per dual node including interface, two connectors and magnetics ($480–1,200) in place of Ethernet node interfaces plus master, cables and integration. Confirm open-tool licensing and timing. These are topology allowances, not equivalent rate guarantees.
- Add a provisional $250–1,000 for pack disconnect, central sensing and precharge, $15–70 per branch for fuse, isolation and protection, and $100–600 per shared brake assembly plus local pulse elements as required. At four shared groups this is $1,010–5,080 before local resistors. Test correlated stops before choosing group count. A's $572.01 × 24 = $13,728.24 resistor reference assumes expensive continuous hardware everywhere. Pulse-rated alternatives require pulse energy, repetitive heating, terminal voltage and stuck-on protection. Saving money by removing the local sink is unacceptable without a proven alternative.
- Example 48-axis mixed node, Ethernet service and four-group supply subtotal $11,630–29,440. Still add motors, sensors, load retention, battery and BMS, computer, full-length cabling, local resistor hardware, cooling plant, fixtures and yield. **Do not label this total installed cost.** Track by joint and power group. Use actual mass and resistance per cable length, cooler and actuator before optimizing weight.
- A third range has to repay duplicated qualification and stocking. If an arm-specific board saved $80 per pair and imposed $4,000 of one-time cost, break-even would be 50 populated pairs before spares and engineering. That example favors two variants for one personal robot. Decide by observed performance gaps first.

## Process and sourcing gates

Use identical quotes or published model inputs for four-layer standard, four-layer heavy copper and six-layer close-return options. Compare two assembly sides only if the shorter current loop or cooling geometry matters. One-side assembly can save a second placement and reflow cycle. An empty back does not remove inner layers or plating cost. A's [3,498 filled holes and 1,582 paste overlaps](../../board/dual/STENCIL.md) justify a redesign experiment. Move vias off pads where loop and heat permit. Compare selective filling against full fill and capping, require aperture and annular ring acceptance, inspect voids, plate relief and standoff. Avoid a dense FPGA escape or fine socket solely to save area.

Before freeze obtain landed price, lifecycle status, lot sizes, two possible supply paths where practical, lead time, alternate footprint and requalification cost for bulk capacitors, shunts, amplifiers, converters, FPGA, power semiconductors, absolute receivers and terminals. Start from the [A exceptions](../../board/dual/AVAILABILITY.md). Price substitutions only after checking ESR, tolerance, derating, dynamic behavior and CAD compatibility. Keep a footprint population option for low-use expansion instead of fitting every accessory.
