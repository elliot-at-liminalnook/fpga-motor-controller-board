# Revision E supplies, start-up, stop input, connectors and protection parts

*Research page. Where it differs, the [corrected report](REPORT.md) and [second reviews](SECOND.md) replace it.*

**Revision E has no supply design to check, only a parts list with gaps. Three listed parts have margin problems as written: the 12 V converter, the 5 V reference and the surge clamp.** The start-up behaviour matters most. For up to 140 ms after power comes on, the monitor chip that is meant to block the motor is not running, and its pins pull weakly *up*. The current sensor behind the overcurrent cutoff is not valid for about 34 ms.

Written 2026-12-23. Everything here comes from data sheets, project files and hand sums. Nothing was built, simulated or measured for this page.

## The answer in short

| Item | Verdict | Why |
|---|---|---|
| Monitor chip iCE40UP5K at power-up | **Needs an external hold-off** | Pins pull up, and it needs up to 140 ms to load (findings 1, 2) |
| Order and speed of its supplies | **Inherited supply order is wrong for it** | Core first. The older board brings 3.3 V up first (finding 3) |
| Overcurrent sensor TMCS1133 at power-up | **Blind for about 34 ms** | Finding 4 |
| Supply watcher | **None chosen. Usual parts are about 10 times slower than assumed** | Finding 5 |
| 12 V converter LMR38020 | **Low voltage margin if it shares a node with the surge clamp** | 85 V limit against 100 V switches (finding 6) |
| Reference REF3450 | **Fits neither the 12 V rail nor a plain 5 V rail** | Finding 7 |
| Surge clamp SM30T56CAY | **Protects the switches, not the 63 V capacitors or a 54 V drive** | Finding 8 |
| Isolated gate supply UCC14130-Q1 | **Fits**, but stays off after a fault until reset | Finding 9 |
| Stop input | **Not designed. The Revision C circuit is under the contact's minimum load** | Finding 10 |
| Connectors, inlet fuse | **No part named** | Findings 11, 12 |

## What it would change in our design

These are proposals for the written design only.

1. **Add one supervisor with a fixed delay.** A supervisor is a small chip that holds a "not ready" line low until a supply is good. The TPS3808 waits 180 to 420 ms when its CT pin goes to its supply through 40 to 200 kΩ (pp. 4, 7). Its shortest delay is longer than the monitor's 140 ms and the sensor's typical 34 ms. Its output should block the gates directly, not only reset the monitor.
2. **Put a pull-down of 4.7 kΩ on every iCE40 pin that means "run".** 10 kΩ is not enough (finding 1).
3. **Raise the 1.2 V core first**, then 3.3 V from the core's power-good signal. Reverse this if the larger ECP5 replaces the iCE40.
4. **Watch the logic supply with a fast comparator, or store more charge.** At least 4 µF that is still there under voltage and with age, not 0.5 µF.
5. **Use a 100 V converter** (LM5013, or the smaller LM5164) instead of the 80 V LMR38020, unless its input sits behind the filtered bus.
6. **Lower the 12 V rail to 11 V**, or replace REF3450 by REF3440 (4.096 V) if the trip stays below 63 A.
7. **Name a stop input** that draws at least 5 mA at 24 V through the button.

**For the advice to buy drives:** this page supports it. A custom board must solve all of the above before its first useful test. But the stop boards that we do plan to make share two of the gaps: the supply watcher and the current through the stop button.

## Findings

### 1. Before it is loaded, the iCE40 pulls its pins up

- **Claim:** a "motor may run" line driven by this chip drifts towards "run" at power-up, unless a strong enough resistor holds it down.
- **Value:** pins float with a weak pull-up until the chip has loaded its program. Pull-up current is 11 to 128 µA at 3.3 V.
- **Hand sum:** a receiving gate SN74LVC1G08 needs less than 0.8 V for a sure "low". 0.8 V / 128 µA = 6.25 kΩ at most. With 10 kΩ: 128 µA × 10 kΩ = 1.28 V, not a sure low. With 4.7 kΩ: 0.60 V, good.
- **Source:** [Lattice FPGA-DS-02008-2.4](https://www.latticesemi.com/view_document?document_id=51968), p. 26 (pin state), p. 32 table 4.5 (current). [TI SN74LVC1G08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf), p. 5 (0.8 V).
- **Type:** maker's specification, plus our estimate. **Confidence:** high, both read directly.
- **Contrast:** the larger ECP5 pulls its pins *down* while loading, 30 to 150 µA ([FPGA-DS-02012-3.4](https://www.latticesemi.com/view_document?document_id=50461), pp. 54, 93). A circuit copied from the older ECP5 board loses that help.
- **Affects:** `docs/rev-e/MONITOR.md`, `docs/rev-e/LOGIC-TEST.md`, `docs/system-map.md`.

### 2. The monitor gives no protection for up to 140 ms

- **Claim:** after power-up or a reset, the iCE40 cannot block anything until it has loaded.
- **Value:** at most 140 ms at the default clock, at most 50 ms at the medium clock. The high-clock row is blank.
- **Conditions:** counted from the end of the chip's own reset, with a fast supply ramp and zeroed memories.
- **Source:** FPGA-DS-02008-2.4, p. 38 table 4.23 and its notes. The flash memory adds 20 µs before it can be read ([Winbond W25Q16JV](https://www.winbond.com/resource-files/w25q16jv%20spi%20revh%2004082019%20plus.pdf), p. 59).
- **Type:** maker's specification. **Confidence:** high.
- **Also:** the maker requires the reset pin CRESET_B to be held low, or pulsed low, once *all* supplies are at their minimum (p. 30). That needs an external part. The Revision E lists reserve money for "brownout" but name no such chip. The one "supervisor" named, an MSPM0 processor, has to start up itself.
- **Affects:** `docs/rev-e/MONITOR.md`, `reve/reference/items.psv`.

### 3. The two candidate FPGAs want opposite supply orders

An FPGA is a chip whose logic is loaded at power-up. Its core runs at a low voltage and its pins at 3.3 V.

| | iCE40UP5K | ECP5-25 |
|---|---|---|
| Recommended order | Core first. Then the loading bank SPI_VCCIO1, then VPP_2V5. Each must pass 0.5 V before the next | Pin supplies before or together with the core |
| Allowed ramp | 0.6 to 10 V/ms | 0.01 to 10 V/ms. The 2.5 V supply also at most 30 mV/µs |
| Core supply | 1.14 to 1.26 V | 1.045 to 1.155 V |
| Third supply | None if VPP_2V5 uses 3.3 V. Programming its internal one-time memory needs 3.0 V at most | 2.375 to 2.625 V |
| Own reset trips on falling core | 0.79 V at most | 0.77 to 0.87 V |
| Source | FPGA-DS-02008-2.4 pp. 29–31 | FPGA-DS-02012-3.4 pp. 43, 51–52 |

- **Lattice describes the damage from the wrong order.** Its support answers say an iCE40 can load wrongly, draw high current and heat up while appearing to work ([5411](https://www.latticesemi.com/support/answerdatabase/5/4/1/5411), [5461](https://www.latticesemi.com/support/answerdatabase/5/4/6/5461)). The first names the iCE40 family, not the UP5K. Neither gives measurements.
- **Evidence against worrying:** in [one forum thread](https://eevblog.com/forum/fpga/pwr-up-sequence-for-new-design-using-ice5lp4k) a builder notes that many public boards do not control the order. Nobody there reports a failure or a measurement.
- **Ramp, by hand:** 1.2 V must rise in 0.12 to 2.0 ms. 3.3 V must rise in 0.33 to 5.5 ms.
  - TLV62569 takes 0.9 ms typical (p. 4). Both rails pass: 1.33 and 3.67 V/ms.
  - TPS54302 takes 5 ms typical ([SLVS data sheet](https://www.ti.com/lit/ds/symlink/tps54302.pdf), p. 5). At 3.3 V that is 0.66 V/ms, only 10% above the minimum. At 1.2 V it is 0.24 V/ms and fails.
- **Neither chip's own reset covers a sagging core.** The iCE40 core is out of range below 1.14 V, but its reset may act only at 0.79 V or lower. That leaves 0.35 V where it may misbehave while running. The ECP5 also has no falling reset on its VCCIO8 pin supply (p. 52).
- **Type:** maker's specification, vendor support answers, one user report, our estimate. **Confidence:** high for limits. Medium for how often the wrong order hurts.
- **Affects:** `docs/rev-e/OBSERVER.md`, `docs/rev-e/FINDINGS.md`, any reuse of the older supply tree in `board/datasheet-log.md`.

### 4. The overcurrent sensor is not valid for about 34 ms

- **Claim:** the TMCS1133, which Revision E uses for the phase and branch cutoffs, needs 34 ms from supply above 3 V to a valid output. Only a typical value is given.
- **During that time** its output may move anywhere between ground and supply.
- **Source:** [TI TMCS1133](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf), p. 9 (time), p. 33 section 9 (behaviour).
- **The reference adds a second wait.** REF34xx parts need 2.5 ms typical to settle with 10 µF, and TI advises a supply slope near 6 V/ms on both edges ([SBAS804G](https://www.ti.com/lit/ds/symlink/ref34.pdf), pp. 6, 19). A 12 V rail that rises in 4 ms gives 3 V/ms.
- **Consequence:** a dip that resets only the sensor also blinds the cutoff for tens of milliseconds. The sensor supply must be part of the "may run" signal.
- **Type:** maker's specification. **Confidence:** high for the text. Medium for the worst case, because no maximum is published.
- **Affects:** `docs/rev-e/CREST.md`, `docs/rev-e/INLET.md` (which asks for "startup validity" without a time).

### 5. An ordinary supervisor misses the assumed 2 µs by about ten times

- **Claim:** `ISLAND.md` assumes that a falling supply is noticed in 2 µs. The supervisors and power-good outputs we read take 8 to 40 µs, all typical values.

| Part | Falling supply to output | Source |
|---|---:|---|
| TPS3890 | 18 µs at 3.3 V, 8 µs at 5.5 V, supply 5% under the limit | [SLVSD65A](https://www.ti.com/lit/ds/symlink/tps3890.pdf) p. 5 |
| TPS3808 | 20 µs, 5% under the limit | [SBVS050N](https://www.ti.com/lit/ds/symlink/tps3808.pdf) p. 7 |
| LMR38020 power-good | 40 µs filter | [SNVSC40E](https://www.ti.com/lit/ds/symlink/lmr38020.pdf) p. 6 |
| TLV3201 comparator | 55 ns at most over temperature | [TI TLV3201](https://www.ti.com/lit/ds/symlink/tlv3201.pdf) p. 5 |

- **Hand sum with the page's own stressed case** (90 mA, 4.5 V falling to 4.0 V):
  - Time needed with a TPS3808: 20 + 0.2 + 0.1 + 1 = 21.3 µs.
  - Charge store needed: 90 mA × 21.3 µs / 0.5 V = **3.8 µF**. The page uses 0.5 µF, which lasts 2.8 µs.
  - At the nominal 30 mA it is 1.3 µF.
- **A comparator is fast enough but not enough alone.** The TLV3201 is specified only from 2.7 V up (p. 18), and it needs a reference that outlives the falling rail. A supervisor holds its output low from about 0.8 V supply (TPS3808 p. 6, TPS3890 p. 5). Use the comparator for speed and the supervisor for start-up and very low voltage.
- **Type:** maker's specification and our estimate. **Confidence:** high that 2 µs is not met by these parts. Medium on the exact charge, since no maximum delay is published.
- **Affects:** `docs/rev-e/ISLAND.md`, `reve/reference/items.psv`.

### 6. The 12 V converter has the lowest voltage limit near the input

- **Claim:** the listed LMR38020 allows 80 V in use and 85 V absolute. The input switches beside it are 100 V parts.
- **Hand sum, clamp at 125 °C with the slower-pulse slope:** (58.8 V + 0.468 Ω × I) × 1.103 = 85 V at I = 39 A. At 72 A it is 102 V. With the faster-pulse slope, 72 A gives 73 V.
- **Our own simulations** in `SPILLWAY.md` show 78 to 102 V at the switch in the same event.
- **Alternative:** the LM5013 is rated 100 V both in use and absolute, 3.0 A or more ([SNVSCB3](https://www.ti.com/lit/ds/symlink/lm5013.pdf), pp. 5–6). The LM5164 has the same 100 V limits and gives 1 A. Neither has room above 100 V, so they do not excuse a 102 V spike.
- **Condition:** no page says which side of the input switch feeds this converter. Behind the 480 µF bus capacitors, spikes are much smaller and 80 V may be fine for a 42 V system.
- **Source:** LMR38020 SNVSC40E p. 4. Clamp: [ST SM30T56CAY, DS8599 Rev 13](https://www.st.com/resource/en/datasheet/sm30t56ay.pdf), p. 3.
- **Type:** maker's specification and estimate. **Confidence:** high for ratings, low for the actual spike.
- **Affects:** `reve/reference/items.psv` line for `buck`, `docs/rev-e/SPILLWAY.md`.

### 7. REF3450 has no rail that suits it

- **Claim:** this 5.0 V reference needs at least 5.1 V and at most 12 V at its input. The parts list offers a 12 V rail and an unspecified 5 V rail.
- **12 V rail, by hand:** converter reference ±1.5%, plus divider resistors of 1% each (±1.8% on the output). 12 V × 1.015 × 1.018 = **12.4 V**. That is above the 12 V working limit and below the 13 V absolute limit. With perfect resistors it is still 12.18 V.
- **5 V rail:** a rail at 4.75 to 5.25 V can fall below 5.1 V. The reference then follows its supply, and the trip level moves with it.
- **Two fixes:**
  - An 11 V rail gives 10.6 to 11.4 V. The isolated gate supply accepts 10 to 18 V.
  - REF3440 (4.096 V) runs from 4.2 V up. It allows trips to (4.096 − 2.5) V / 0.025 V/A = **63.8 A**. `CREST.md` proposes 8.25 kΩ and 1.91 kΩ. If those split 5 V, the trip is 5 × 8.25 / 10.16 = 4.06 V, or 62.4 A. That leaves only 1.4 A of room, so a higher trip rules this part out.
- **If the LMG1205 gate driver is used,** its supply must stay between 5.15 V (`GATES.md`, our calculation) and 5.5 V (maker's limit, p. 4). That is 5.32 V ±3.3%, not an ordinary 5 V rail. The TMCS1133 also stops at 5.5 V.
- **Source:** REF34xx SBAS804G pp. 5–7. LMR38020 p. 5. [LMG1205](https://www.ti.com/lit/ds/symlink/lmg1205.pdf) p. 4.
- **Type:** maker's specification and estimate. **Confidence:** high.
- **Affects:** `docs/rev-e/CREST.md`, `docs/rev-e/GATES.md`, `reve/reference/items.psv`.

### 8. The surge clamp cannot protect the capacitors

- **Claim:** SM30T56CAY starts to conduct at 53.2 to 58.8 V (1 mA, 25 °C). It holds the voltage down only at levels that a 63 V capacitor or a 54 V drive should never see.
- **Hand sums:**
  - Hot, 125 °C, highest part: 58.8 × 1.103 = 64.9 V. At 63 V it does not conduct yet.
  - At 25 °C, highest part, slower-pulse slope: (63 − 58.8) / 0.468 = 9 A at 63 V.
  - Cold, −40 °C, lowest part: 53.2 × (1 − 0.00103 × 65) = 49.6 V. That is below a full 12-cell pack at 50.4 V.
- **Meaning:** good for a 42 V supply. Not for 12 cells: the maker's stand-off voltage is 48 V. Returned braking energy needs its own switch and resistor. The clamp is for microsecond spikes only.
- **Source:** ST DS8599 p. 3, table 2 and notes. Capacitor: Panasonic ZU series, 63 V rated. Short surge 1.25 × 63 = 78.8 V, stated only for 15 to 35 °C (data sheet p. 1).
- **Type:** maker's specification and estimate. **Confidence:** high.
- **Affects:** `docs/rev-e/SPILLWAY.md`, `docs/rev-e/REPLACEMENT.md`.

### 9. The isolated gate supply fits, with one habit to plan for

- **Fits:** 10 to 18 V input, 32 V absolute. 12 V output. The gate driver UCC5350SB needs 9.5 V or more. The supply's own low-output alarm sits at 90%, about 10.8 V.
- **Good:** its power-good pin is an open switch when the module is off. With a pull-up on the logic side, a dead module reads "bad".
- **Habit:** after most faults it stays off until its enable pin is pulsed low for over 150 µs or its input is cycled. Too low or too high an *input* clears by itself. So a brief 12 V dip restarts the gate supply without asking anyone. The run latch must be separate.
- **Start:** it gives up if the output is not up in 28.4 ms (typical). Too much output capacitance could cause that.
- **Watch:** the UCC5350SB's own cutoff may act as low as 7.3 V. A sagging gate supply can leave the switches half driven between 10 V and 7.3 V, so use the supply's power-good signal too.
- **Source:** [UCC14130-Q1 SLUSEU7A](https://www.ti.com/lit/ds/symlink/ucc14130-q1.pdf) pp. 1, 6, 8–10, 17, 22–23, 27. [UCC5350](https://www.ti.com/lit/ds/symlink/ucc5350.pdf) pp. 6, 11.
- **Type:** maker's specification. **Confidence:** high. **Affects:** `docs/rev-e/ISLAND.md`.

### 10. The stop input is missing, and the last one draws too little current

- **Claim:** we found no stop-input part or circuit in the Revision E pages or parts list. Revision C's circuit uses 330 Ω each way and a 4.7 kΩ pull-down.
- **Hand sum at 3.3 V:** 3.3 V / (330 + 330 + 4,700) Ω = **0.62 mA**.
- **What stop-button makers ask for:**

| Contact | Minimum | Source |
|---|---|---|
| Schlegel BZOS, silver-nickel, self-monitoring | 5 V, 1 mA | [data sheet 2014](https://schlegelusa.com/wp-content/uploads/product-documents/BZOS-Datasheet.pdf) p. 1 |
| Omron A165E, one version / another | 5 V, 1 mA / 5 V, 150 mA | [data sheet](https://docs.rs-online.com/cb65/A700000015060761.pdf) p. 3 |
| EAO series 04, gold-silver / hard silver | 24 V, 5 mA / 24 V, 50 mA | [data sheet](https://docs.rs-online.com/a529/A700000015366822.pdf) p. 2 |

- **Meaning:** both voltage and current are below the lowest of these. Dirty contacts would then most often read "open", which stops the robot. That is a false stop, not a lost stop. A steady trickle of false stops still teaches people to bypass the button.
- **A ready-made input exists:** TI's ISO1211 takes 24 V, limits its current to 2.2 to 2.47 mA (type 3 setting) and tolerates ±60 V ([data sheet](https://www.ti.com/lit/ds/symlink/iso1211.pdf), p. 1). It suits the first two contacts, not the EAO ones. A 4.7 kΩ load resistor across 24 V adds 5.1 mA and burns 0.12 W.
- **Type:** maker's specification and estimate. **Confidence:** high for ratings, medium for the consequence.
- **Affects:** `docs/rev-c/PERMISSION.md`, `docs/independent-commercial/topics/STOPBOARD.md` (24 V loop, no current given).

### 11. No battery connector is named, and hobby ratings hide a large temperature rise

| Connector | Maker's rating | Estimated rise at 30 A | In 40 °C air |
|---|---|---:|---:|
| Amass XT60W-M | 35 A at up to 85 K rise, 12 AWG wire, 80 V DC | 85 × (30/35)² = 62 K | 102 °C |
| Amass XT90PW-M | 45 A at up to 85 K rise, 150 V DC | 85 × (30/45)² = 38 K | 78 °C |

- Both end at 120 °C and 100 plug cycles. At full rated current the air may therefore be at most 35 °C.
- Two contacts at 1.2 mΩ and 30 A burn 2 × 0.0012 × 900 = 2.2 W at the board's edge.
- The XT90PW-M sheet forbids plugging or unplugging under power. Charging the bus capacitors needs its own gentle-start circuit.
- For small signals, the JST GH is rated 1.0 A and 50 V with 26 AWG wire. It is fine for sensors on 42 V robots, but must not carry battery voltage from 12 cells.
- **Source:** [Amass XT60W-M 2025V0](https://www.china-amass.net/uploads/33.XT60W-M-SPEC-2025V0.pdf) p. 1. Amass XT90PW-M 2026V0E p. 1. JST GH sheet p. 1.
- **Type:** maker's specification. The rise is our estimate and assumes heat grows with current squared. **Confidence:** medium.
- **Affects:** `docs/rev-e/SOURCING.md`, `reve/reference/allowances.psv`.

### 12. The inlet fuse is an open line

- **Claim:** Revision E charges for "fusing" but names no fuse. The fuse in our stop-board plan is a candidate: Eaton JJN, rated 160 V DC for 15 to 600 A.
- **Limit:** the maker's footnote gives 10 kA breaking capacity on DC. The wording leaves open whether that applies to every size.
- **Hand check:** a 37.8 V pack with 5 mΩ in total can push 7.6 kA. With 3.5 mΩ it reaches 10.8 kA and passes the limit.
- **Source:** Bussmann JJN data sheet, p. 2 footnote (local copy). **Type:** maker's specification and estimate. **Confidence:** medium, because of the wording.
- **Affects:** `reve/reference/allowances.psv`, `docs/independent-commercial/topics/STOPBOARD.md`.

### 13. The processor's 3.3 V load is larger than a small regulator gives

- **Value:** STM32H743 at 480 MHz with all peripherals on: 226 mA typical, 550 mA at most at 105 °C chip temperature. With peripherals off: 148 and 390 mA.
- **Source:** [ST DS12110 Rev 11](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf), p. 215 table 119.
- **Meaning:** plan about 1 A for the 3.3 V rail once sensors and the monitor are added. The 1 A is our estimate.
- **Pins:** after reset its pins are in analog mode, so they do not drive (p. 32). Each gate signal needs its own pull-down.
- **Low supply:** its basic reset acts at 1.58 to 1.68 V. The flash memory needs 2.7 V or more. Set the highest brown-out level (2.54 to 2.68 V falling, p. 212) *and* use an external supervisor near 3.0 V.
- **Type:** maker's specification. **Confidence:** high. **Affects:** `docs/rev-e/SCHEDULING.md`, `reve/reference/items.psv`.

## Contradictions with our existing pages

| File and line | It says | The source says |
|---|---|---|
| `docs/rev-e/ISLAND.md` 47 | Assume a falling supply is detected in 2 µs | 8 to 20 µs typical for the supervisors read. Only a bare comparator is faster (finding 5) |
| `docs/rev-e/ISLAND.md` 49 | 0.5 µF is among the stores compared | 3.8 µF needed at the same load with an ordinary supervisor |
| `docs/rev-e/CREST.md` 7 | Feed the windows from a REF3450 | Neither listed rail suits its 5.1 to 12 V input (finding 7) |
| `reve/reference/items.psv` `buck` | LMR38020 for "42 to 12 V house supply" | 85 V absolute, below the clamp voltages in our own `SPILLWAY.md` |
| `reve/reference/items.psv` `bias`, `docs/rev-e/SOURCING.md` package note | Package of UCC14130 to be confirmed | Settled: TI p. 1 calls DWN an SSOP with 36 pins |
| `board/datasheet-log.md` 421 | 1.1 V core enabled after 3.3 V is good | Right for the ECP5 it was drawn for. Wrong if copied for the iCE40 |
| `docs/system-map.md` 111 | A pull-down makes "FPGA not ready" mean "off" | True only below about 6 kΩ with an iCE40. No value is given |
| `docs/rev-c/PERMISSION.md` 27 | Stop contacts through 330 Ω and 4.7 kΩ | 0.62 mA at 3.3 V. Contact makers ask for 1 mA at 5 V or more |

## What remains unknown

- **Where each rail connects.** There is no Revision E supply diagram. Every margin above depends on it.
- **Maximum times.** TI gives only typical values for the 34 ms, the supervisor delays and the 28.4 ms.
- **What the TMCS1133 trip output does** while it starts. The data sheet describes the analog output only. We saw no statement about the OC pin.
- **How often a wrong supply order really harms an iCE40UP5K.** Four web pages and one search gave no measured failure rate.
- **Real contact resistance and heating** of the connectors after many plug cycles.
- **Whether the capacitors survive** brief surges when hot. Panasonic gives the surge figure only near room temperature.
- **Total load of each rail.** The iCE40 working current needs Lattice's calculator. We did not run it.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**S1. Does anything switch on while the board wakes up?**
- *Why:* findings 1, 2 and 4 all fall in the first 200 ms.
- *Method:* circuit simulation of the "may run" line. Ramp 1.2 V and 3.3 V in both orders at 0.6 to 10 V/ms. Use 11 to 128 µA pull-up and 4.7 or 10 kΩ pull-down.
- *Expected by hand:* at most 0.60 V with 4.7 kΩ and 1.28 V with 10 kΩ.
- *Would change our minds:* any case with 4.7 kΩ above 0.8 V.
- *Load:* light. *Priority:* high.

**S2. Can the drive withdraw in time when its logic supply collapses?**
- *Why:* the 2 µs assumption holds up the whole input cutoff.
- *Method:* repeat the hold calculation with 8, 20 and 40 µs detection, 1 to 10 µF, 30 and 90 mA.
- *Expected by hand:* 3.8 µF at 20 µs and 90 mA. 7.4 µF at 40 µs.
- *Would change our minds:* a supervisor with a guaranteed maximum under 5 µs.
- *Load:* light. *Priority:* high.

**S3. What voltage reaches the 12 V converter in a cable short?**
- *Why:* decides between the 80 V and the 100 V part.
- *Method:* add the converter's input capacitor to the existing spill model, on either side of the switch.
- *Expected by hand:* near the clamp voltage, 73 to 102 V at 72 A hot, on the cable side. Close to 42 V behind the 480 µF bank.
- *Would change our minds:* under 70 V on the cable side in every case.
- *Load:* heavy. *Priority:* medium.

**S4. How long is the current sensor blind?**
- *Why:* only a typical 34 ms is published.
- *Method:* unpowered motor, sensor board on a bench supply, no current. Record supply, analog output and trip output over 100 starts, slow and fast ramps.
- *Expected:* about 34 ms.
- *Would change our minds:* any start over 150 ms, or a trip output that reads "fine" while the analog output is wrong.
- *Load:* hardware. *Priority:* medium, only if Revision E is ever built.

**S5. Does low current through a stop button give false stops?**
- *Why:* the same choice is open on the stop boards that we do plan to make.
- *Method:* the chosen button on a bench with nothing attached. Cycle it 1,000 times at 0.6, 2.5 and 5 mA and log contact resistance.
- *Expected:* no bad closures at 5 mA. Unknown at 0.6 mA.
- *Would change our minds:* bad closures at 5 mA.
- *Load:* hardware. *Priority:* medium.

## Sources opened

| Source | Read for |
|---|---|
| Lattice iCE40 UltraPlus FPGA-DS-02008-2.4 | pp. 26, 29–32, 38: pins, order, ramp, reset, loading time |
| Lattice iCE40 Programming and Configuration, FPGA-TN-02001-3.4 (December 2022) | Searched for reset-pin advice, pp. 14–20 |
| Lattice ECP5 FPGA-DS-02012-3.4 (local copy) | pp. 43, 51–54, 85, 93 |
| Lattice support answers 5411, 5461, 6003 | Order and heating (5411, 5461); failed start-up (6003). Read through a page summariser, not word for word |
| TI LMR38020, LM5013, LM5164, TPS54302, TLV62569 | Ratings, soft start, power-good |
| TI TPS3808, TPS3890, TPS3701, TLV3201 | Delays and minimum supply |
| TI REF34xx, TMCS1133, UCC14130-Q1, UCC5350, LMG1205, SN74LVC1G08, ISO1211 | Pages named in the findings |
| ST SM30T56CAY, ST STM32H743 | Clamp table. Current, reset and pin state |
| Winbond W25Q16JV | pp. 5, 58–59: supply range and start delay |
| Panasonic ZU capacitors (local copy) | p. 1: rated and surge voltage |
| Schlegel BZOS, Omron A165E, EAO series 04 | Minimum contact load |
| Amass XT60W-M and XT90PW-M, JST GH, Bussmann JJN | Ratings |
| Two forum threads on iCE40 supply order (eevblog, fpgarelated) | Any measured failure. None found. Read through a summariser |

**Could not open:** JST's own download address for the GH and SH sheets returned a web page instead of a PDF. An older local copy served for the GH. The SH connector is **unverified**. We found no maker's sheet for the XT60PW-M board version, so shop figures of 30 A for it are not used.
