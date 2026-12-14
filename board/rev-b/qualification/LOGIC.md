# Delay the 3.3 V supply until the 5 V rail can support it

**Choose TPS628303KRZER with a separate start detector.** The [original U902 circuit](BIAS.md) exceeds the output capacitor range in the [TLV62569P data sheet](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=10). Changing the regulator alone can still overload its 5 V source at startup. With the added detector, the worst estimated demand in this comparison falls from 3.47 A to 2.83 A. U901 is a 3 A part. This justifies the extra hardware and a controlled startup test. It cannot establish stability or a safe physical operating limit.

The comparison starts from PCB `161302fec85f4fd3def8f3c4bf55e32ddfb5f7359682350d2b69f738db0fd7cd`. To reproduce it, run `python3 -B qualification/logic_supply.py` after the [bias check](README.md). The [test](tests_logic_supply.py) also models the original capacitor values on later boards. See the [manufacturer register](../datasheet-log.md#33-v-regulator-replacement-study-december-14).

## The original filter exceeds 47 µF

The old rail has 67.91 µF nominal. Including the Ethernet branch beyond its noise filter gives 79.02 µF. The [maker curves](BIAS.md) give 60.89 and 69.60 µF at 3.288 V. The pin-compatible TPS62A02 also specifies up to 47 µF. Reducing the bypass capacitance could leave the drivers or the Ethernet chip short of local energy.

The [replacement](https://www.ti.com/lit/ds/symlink/tps628302.pdf#page=5) specifies 12 to 200 µF **effective** with a 0.47 µH inductor. Use 10 µF and 100 nF at its input and 22 µF beside its output. The trial gives 5.61 µF on the input at 5 V, 22.03 µF on the local output and 84.03 µF across the entire 3.28 V network. Page 17 table 8-5 marks 100 µF for individual application checks. Measure loop response and load steps including the Ethernet filter and the impedance of the six-layer board. The local estimate exceeds the minimum through a −10% capacitance trial. Verify the effects of temperature, bias, aging and the production lot separately.

## The slower regulator also fits the FPGA ramp

The [Gowin data sheet](https://cdn.gowinsemi.com.cn/DS1103E.pdf) table 3-7 gives 0.06 to 15 mV/µs on the bank supply. Reaching 95% of 3.28 V in 180 µs would mean 17.31 mV/µs. The K version takes 530 to 1,300 µs and gives 2.40 to 5.88 mV/µs on a linear ramp. These are averages during the rise. Check the actual waveform and configuration timing on the module. The K version retries after current limit. That cannot grant permission for motor restart. Both independent permission paths must still agree.

## Earlier charging can overlap with the external loads

Each line uses 72 combinations of voltage, timing and capacitor assumptions with the higher [trial load](../fields/rail_budget.py) applied from the start. Use the 3 A output rating of [U901](https://www.ti.com/lit/ds/symlink/tps62933.pdf) to flag a question. The count describes test cases. It cannot predict the frequency of a fault.

| 3.3 V regulator | Wait for 5 V | Worst 5 V demand | Above 3 A |
|---|---|---:|---:|
| TPS628303BDRLR | No | 4.88 A | 72/72 |
| TPS628303BDRLR | Yes | 3.73 A | 48/72 |
| TPS628303KRZER | No | 3.47 A | 44/72 |
| TPS628303KRZER | Yes | 2.83 A | 0/72 |

[The calculation](logic_supply.py) also sweeps loads that rise with the supplies and a lighter robotics load. In each 0.5 µs step it multiplies the voltage-dependent capacitance by the requested slope. It adds the loads and refers the power back to U901 with the same provisional efficiency as the rail model. It counts the Ethernet branch once. It lets the 3.3 V supply follow a slower rising 5 V input. It omits dropout voltage, current-limit behavior, downstream inrush beyond the board and converter dynamics. When an estimate exceeds the rating, test for sag, repeated starts or reset. No damage follows automatically from a predicted overload.

A separate [TPS3808G33](https://www.ti.com/lit/ds/symlink/tps3808.pdf#page=6) reads 5 V through 3.83 kΩ and 10 kΩ. The estimated release threshold spans 4.168–4.432 V. Add the delay of a 130 pF capacitor before enabling U902. The timing trial spans 0.7125 to 1.8375 ms. This scales the published delay extremes by ±5% to explore capacitor tolerance. It does not extend the manufacturer's guarantee. The separate open-drain output needs a pull-up. Two additional 10 kΩ resistors reduce its worst assumed low to 0.206 V or less and provide at least 1.349 V when high. The enable thresholds are 0.35 V and 0.8 V.

The feedback pair targets 3.28 V using 55.6 kΩ over 10 kΩ. The lower resistor is smaller than the 200–600 kΩ suggestion for light-load efficiency. At 50 µA the divider uses 164 µW. At the specified 70 nA feedback leakage the upper resistor contributes only 3.9 mV of possible error. Check the loading and noise in the actual application. Connect the separate fast sense input at the inductor output. Keep the slow divider away from the switch node.

Review `logic-candidates.csv`, `logic-startup.csv` and `logic-startup.json`. Check startup and interrupted ramps, the module's internal regulators, minimum supply at the supervisor, interaction with input undervoltage resets and prebiased rails. Prove that the hardware stays inhibited before both logic supplies and the sensor paths are valid.
