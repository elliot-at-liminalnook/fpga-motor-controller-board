# Blind repeat: STM32G4 reset pin to transistors off through a DRV8353

**Best value: about 3.5 µs from the reset pin going low to all six transistors off. Likely range: 1 to 10 µs.**
This is an estimate. Neither maker publishes the full delay, and three searches found no measurement of it.

- The STM32G4 lets go of its pins within roughly 0.35 µs. It does not drive them low.
- The DRV8353 then needs about 0.2 to 0.3 µs once it sees a low input.
- Most of the time lies between the two. A released wire has to drain through the driver's own weak resistor, which takes about 3 µs.
- **One exception matters more than any delay.** Pins PA13, PA15 and PB4 are pulled up after reset. If one of them drives a DRV8353 input with no external pull-down resistor, that input can stay high.

Method: outside sources and hand arithmetic only. No project page was opened, so the actual board's pins, wiring, resistors and transistors are unknown here.

## The chain, step by step

Time zero is the reset pin (NRST) crossing the chip's low threshold, 0.3 x VDD. The assumed logic supply is 3.3 V.

| Step | Low | Best | High | Basis |
|---|---|---|---|---|
| 1. Reset filter accepts the low level | 0.07 µs | 0.35 µs | 0.35 µs | Inferred from ST's pulse limits |
| 2. Released wire drains to a logic low | 0.56 µs | 2.8 µs | 7.4 µs | Hand calculation, assumed capacitance |
| 3. DRV8353 propagation delay | 0.2 µs | 0.2 µs | 0.3 µs | TI typical; the high value is assumed |
| 4. Transistor gate discharges | 0.02 µs | 0.1 µs | 0.8 µs | Hand calculation |
| **Total** | **0.85 µs** | **3.45 µs** | **8.85 µs** | Sum, rounded above to 1, 3.5 and 10 |

A pin that was already low when reset arrived skips step 2. Only the transistors that were on have to be turned off.

## Findings

### 1. The reset pin has a filter of between 70 and 350 ns

- Claim: a low pulse up to 70 ns is ignored, and one of 350 ns or more is accepted (VDD 1.71 to 3.6 V).
- Source: [ST DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474re.pdf), Table 58, page 133. The table is marked "guaranteed by design", so ST does not test it on each part.
- Evidence: maker's specification for the pulse widths. **Reading them as a delay is my inference.**
- Confidence: high for the limits, medium for the inference. ST gives no reset-to-pin delay.

### 2. Reset releases the pins; it does not pull them low

- Claim: all I/O pins go to analog mode, a disconnected state, during and after reset.
- Sources: [ST's STM32G4 reset and clock training](https://www.st.com/resource/en/product_training/STM32G4-System-Reset_and_clock_control_RCC.pdf), page 6; DS12288 section 3.11.5, page 25.
- ST's wording varies. DS12288 page 56 says "floating inputs" instead. Either way the pin stops driving.
- [ST AN5093](https://www.st.com/resource/en/application_note/an5093-getting-started-with-stm32g4-series-hardware-development-boards-stmicroelectronics.pdf), pages 12 to 13, says a valid reset on the pin reaches the internal logic, and that a system reset returns registers to their reset values.
- Evidence: maker's specification. Confidence: high for the state, medium for "at once", because no source states the timing or says whether a running clock is needed.
- The often-quoted 20 µs is the minimum length of a reset pulse the chip generates itself (AN5093 page 13). It is not a delay before the pins release.

### 3. Three pins are pulled up instead

- Claim: after reset PA13, PA15 and PB4 have an internal pull-up, and PA14 a pull-down. All three pulled-up pins can also be timer outputs.
- Sources: DS12288 page 72, note 5, and pages 73 to 74. The pull-up is 25 to 55 kΩ, typically 40 kΩ (I/O static characteristics, page 128). A copy of the reference manual, [RM0440 section 9.3.1](https://docs.dirba.io/rm0440-stm32g4/09-general-purpose-i-os-gpio/), agrees; it is a third-party copy.
- An [ST forum reply](https://community.st.com/stm32-mcus-products-25/stm32g474-pin-pb4-stays-high-for-27ms-approx-after-reset-and-before-making-it-low-as-gpio-164683) says the PB4 pull-up is also active while reset is held and cannot be disabled on the STM32G474. The user there saw PB4 high for about 27 ms.
- Hand check, typical: 3.3 V x 100 / (100 + 40) = **2.36 V** at the DRV8353 input.
- Hand check, weakest pull-up against the strongest pull-down: 3.3 V x 71.4 / (71.4 + 55) = **1.86 V**.
- Both exceed the 1.5 V that the DRV8353 is specified to read as high. The transistor could stay on.
- A 4.7 kΩ external pull-down gives at most 3.3 V x 4.49 / (4.49 + 25) = 0.50 V, which is a valid low.
- Confidence: high.

### 4. The released wire takes microseconds to fall

- DRV8353 inputs: low is 0.8 V or less, high is 1.5 V or more, pull-down is 100 kΩ typical. Source: [TI SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf), page 12.
- TI gives no limits for that resistor. Its 70 µA maximum input current at 5 V implies at least 5 V / 70 µA = 71.4 kΩ.
- The STM32 pin adds 5 pF typical (DS12288 page 128). TI does not publish the driver's input capacitance, so the total below is **assumed**.

Fall time = R x C x ln(3.3 V / threshold). The real threshold lies somewhere between 0.8 and 1.5 V.

| Case | R | C (assumed) | R x C | Threshold | Time |
|---|---|---|---|---|---|
| Low | 71.4 kΩ | 10 pF | 0.71 µs | 1.5 V (ln = 0.788) | 0.56 µs |
| Best | 100 kΩ | 20 pF | 2.0 µs | 0.8 V (ln = 1.417) | 2.8 µs |
| High | 130 kΩ (assumed) | 40 pF | 5.2 µs | 0.8 V (ln = 1.417) | 7.4 µs |

- The best case uses the guaranteed-low threshold, so it leans slow. At 1.5 V it would be 1.6 µs.
- With a 10 kΩ external pull-down: 10 kΩ in parallel with 100 kΩ is 9.1 kΩ, and 9.1 kΩ x 20 pF x 1.417 = **0.26 µs**. The best total becomes about 0.9 µs.
- Evidence: estimate. Confidence: medium that this step takes microseconds, low for the exact figure.

### 5. The DRV8353 responds in about 200 ns, typical

- Claim: 200 ns from an input edge to a gate output change. TI gives a typical value only, with no maximum.
- Source: SLVSDY6A page 12. The delay includes the input noise filter (section 8.3.1.4.3, page 37). The later [DRV8353M datasheet](https://www.ti.com/lit/ds/symlink/drv8353m.pdf), page 9, gives the same figure.
- In 6-input mode, both inputs low turns both transistors of that phase off (Table 1, page 30). In 3-input mode, INLx low does the same (Table 2, page 30).
- Evidence: maker's specification. Confidence: high for typical, low for worst case.

### 6. The gate discharges in roughly 20 to 800 ns

- The DRV8353 sinks a chosen gate current of 100 mA to 2 A. With the hardware IDRIVE pin open it is 600 mA (page 14). The SPI version resets to its strongest setting (pages 60 to 61).
- Example transistor: [TI CSD19532Q5B](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf), page 3, with 48 nC total gate charge and 9.5 nC at threshold. That leaves 38.5 nC to remove. TI fits this part to its DRV8353Rx evaluation board, according to TI's [tool page](https://www.ti.com/tool/DRV8353RS-EVM), seen only as a search extract.
- At 2 A: 38.5 nC / 2 A = 19 ns. At 600 mA: 64 ns. At 100 mA: 385 ns.
- Upper case: all 78 nC of TI's design example (page 67) at 100 mA = 780 ns.
- Evidence: estimate from maker's figures. Confidence: medium, because the real transistor and setting are unknown here.

### 7. The ENABLE pin is not a proven faster route

- Claim: TI allows up to 1 ms from ENABLE low to sleep mode, in which all transistors are disabled (pages 12 and 53).
- TI does not say how soon the gates turn off within that 1 ms. ENABLE also has a pull-down, so an ENABLE wire released by the STM32 decays in the same slow way.
- Confidence: high for the limit; the actual gate-off time is unpublished.

## What this does not include

- **How fast the reset wire falls.** ST's Figure 27 (DS12288 page 134) shows 100 nF on NRST. Falling to 0.3 x VDD takes R x C x ln(1 / 0.3) = 1.2 x R x C. A 100 Ω pull-down path gives 1.2 x 100 Ω x 100 nF = **12 µs**, longer than the whole chain above. A 10 Ω path gives 1.2 µs.
- **Motor current.** Transistors off is not zero current. The current continues through the transistors' body diodes until the winding energy is gone.
- **Board parts.** An external pull-up, a buffer or a filter capacitor on a PWM wire changes step 2 completely.
- **Faults.** A failed driver or a shorted transistor does not respond to reset at all.

## How sure

- Under 20 µs, with no pulled-up pin in use, no added capacitor on the PWM wires and a reset wire that falls quickly: high confidence.
- Between 1 and 10 µs: medium confidence.
- 3.5 µs as the exact figure: low confidence, because it rests on an assumed 20 pF.
- Not found: a maximum DRV8353 delay, the DRV8353 input capacitance, or any measured NRST-to-pin delay. The three searches covered measured reset-to-output delay, pin state during reset, and pin release latency.

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** how long after NRST falls do all six gate signals fall below the transistor threshold?
- **Why it matters:** it replaces the assumed capacitance and TI's missing maximum.
- **Method:** drive board with no motor and a low-voltage, current-limited supply. Run a fixed PWM pattern, pull NRST low, and record NRST, one INHx, one INLx and their gates. Repeat for all three phases and for resets at different points in the PWM cycle. Use a low-capacitance probe: 10 pF extra on a PWM wire adds about 100 kΩ x 10 pF x 1.417 = 1.4 µs.
- **Expected by hand:** about 3.5 µs, or about 0.9 µs with 10 kΩ pull-downs.
- **Would change our minds:** any gate still high after 20 µs, or any PWM wire settling above 0.8 V.
- **Load:** hardware. **Priority:** high if a stop function relies on reset; first check by reading whether PA13, PA15 or PB4 drives a gate-driver input.

## Sources opened

Read as full text: ST DS12288 Rev 6, ST AN5093 Rev 2, ST STM32G4 reset training, TI SLVSDY6A, TI DRV8353M (SLVSFO2), TI CSD19532Q5B (SLPS414B).
Read through an automatic page summary only: the RM0440 copy (chapters 7 and 9) and the ST forum thread. ST's own RM0440 file was too large to open.
