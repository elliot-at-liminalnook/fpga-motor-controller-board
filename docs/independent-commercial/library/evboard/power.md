# Revision E power stage, checked against the data sheets

*Research page. Where it differs, the [corrected report](REPORT.md) and [second reviews](SECOND.md) replace it.*

**The part choices mostly match their data sheets. The gate network does not match how the transistor's maker uses it.**
Revision E drives each EPC2361 transistor through one 11 Ω resistor, both to turn on and to turn off.
The maker, EPC, publishes two motor-drive boards built with the same transistor. Both use 10 Ω to turn on and **0.47 Ω** to turn off, on separate driver pins.
We found no project page that mentions those two schematics.
That one difference explains much of Revision E's long pause between switches, its extra heat and its slower stop.

**Do not simply copy 0.47 Ω.** On paper it makes Revision E's worst problem, the driver pin limit, harder. The next step is to run Revision E's own circuit model on EPC's published network and see whether it condemns the maker's boards.

**Revision E has no schematic, no board and no complete part list.** This page reviews its written values and priced parts. Nothing here was run or measured. "Hand estimate" means arithmetic shown on this page. Checked 2026-12-23.

## What this would change in our design

1. **Split the gate resistors.** Give turn-on and turn-off their own resistor in every future study. All three GaN drivers discussed here with split pins (LMG1205, MP8699B, STDRIVEG600) support it.
2. **Add two drivers to the comparison:** ST STDRIVEG600 and MPS MP8699B. The ST part has a shut-down pin that turns both outputs off within 60 ns, and it refuses to turn both on. The LMG1205 has neither.
3. **Do not count on the LMG1205's own low-voltage lockout.** It may let a transistor run half on (finding 4).
4. **Do not use the UCC27282's enable pin as the fast stop.** It takes 1.5 µs typical (finding 7).
5. **Add small ceramic capacitors to the part list.** None is named today, yet the simulated 0.8 nH loop depends on them (finding 9).
6. **Choose the vibration-proof bus capacitor**, EEH-ZU1J151V, before pricing a robot joint (finding 8).
7. **Our main advice is unchanged.** Revision E's power stage is still a study, which supports buying drives. One comment in moteus's source shows that bought drives met gate ringing too (finding 12).

## The values at a glance

| Item | Revision E now | Source says | Result |
|---|---|---|---|
| Transistor | EPC2361, 42 V bus | 100 V continuous, 120 V repetitive at ≤1% duty ([EPC2361 p. 1][epc]) | Fits |
| Gate voltage | 5.15 V, clamp up to 5.25 V | 5 V typical, 6 V maximum, −4 V minimum (p. 1) | Fits, 0.75 V spare before ringing |
| Driver supply | 5.15 V | 4.5–5.5 V ([LMG1205 p. 4][lmg]) | Fits |
| Driver supply above the motor terminal | At least 4 V | 4–5.5 V (p. 4) | Correct limit, narrow in use |
| Bootstrap capacitor | 1–2.2 µF effective | Sized by TI's equation 2 (p. 14); EPC fits 4.7 µF | Fits at moderate duty, not at 92% |
| External bootstrap diode | None | An external diode bypasses the clamp (p. 12) | Correct |
| Gate resistor, on | 11 Ω | EPC motor boards: 10 Ω | Close |
| Gate resistor, off | 11 Ω, same part | EPC motor boards: 0.47 Ω | **23 times higher** |
| Pause between switches | 95.8 ns (46 clocks at 480 MHz) | EPC motor boards tested at 50 ns | **About twice** |
| Driver output pin | Screened at −0.3 V | −0.3 V, no allowance for short pulses (p. 4) | Correct reading |
| Bus capacitors | Four 150 µF, 63 V, 10 mΩ | Same values, 5.2 A at 125 °C and 100 kHz ([Panasonic ZU p. 2][zu]) | Fits; vibration unchecked |
| Snubber, on hold | 2 Ω and 1 nF per switch | A Nexperia rule gives about 0.4–0.9 Ω and 2 nF | Weak damping |
| Inlet switch | CSD19536KTT driven at 12 V | ±20 V gate, 100 V, avalanche rated ([p. 1][ktt]) | Fits |
| Inlet driver | UCC5350SB at 12 V | 9.5–33 V ([p. 6][ucc53]) | Fits |

*Terms.* The **gate** is the transistor's control pin and behaves like a small capacitor. **Dead time** is the pause when both switches of a pair are off. A **bootstrap** capacitor is the small moving supply for the upper switch. A **snubber** is a resistor and capacitor that absorb ringing.

## Findings

### 1. EPC's own EPC2361 motor boards turn off through 0.47 Ω, not 11 Ω

- **Value:** 10 Ω on, 0.47 Ω off, separate pins, on both boards.
  - EPC91202: STDRIVEG600 driver, 14–76 V input, 50 A RMS maximum phase current.
  - EPC91124: MP8699B driver, 18–80 V input, 35 A RMS phase current.
- **Conditions:** published thermal tests used 48 V, 20–100 kHz and 50 ns dead time. Both guides say the switching slope is held below 10 V/ns for motors.
- **Source:** [EPC91202 schematic][s202] Rev 1.1, sheets 3–4. [EPC91124 schematic][s124] Rev 1.0, sheet 6. [EPC91202 guide][g202] p. 3 and [EPC91124 guide][g124] p. 3.
- **Evidence type:** maker's schematic. The temperature tests on these boards are measured by the maker.
- **Confidence:** high for the values, read on the drawings. Low for why EPC chose them, because neither guide explains it.
- **Affects:** `docs/rev-e/RESISTOR.md`, `docs/rev-e/PAUSE.md`, `docs/rev-e/GATES.md`.

The general-purpose EPC2361 board uses less still. The EPC2361 sheet, p. 6, lists 1 Ω on and 0 Ω off for its waveforms.

### 2. The single 11 Ω resistor uses up nearly all of the 95.8 ns pause

**Typical case, by hand.** The off path is 11 Ω + 0.6 Ω driver + 0.4 Ω inside the gate = 12.0 Ω.
The average gate capacitance is 28 nC ÷ 5 V = 5.6 nF. The time constant is 12.0 × 5.6 = 67 ns.
Falling from 5.15 V to the 1.1 V threshold takes 67 × ln(4.68) = **104 ns**.
The other switch needs 13.5 Ω × 5.45 nF × ln(5.15 ÷ 4.05) = 18 ns to reach its threshold.
Spare time: 95.8 + 18 − 104 = **about 10 ns**.

**Data-sheet extremes, all together.** Use 34 nC, a 0.8 V threshold, 1 Ω in the driver, 5.25 V and 8 ns of mismatch.
Off takes about 160 ns and on about 12 ns. Spare time: 95.8 + 12 − 160 − 8 = **about −60 ns**.
This does not mean a full short. The threshold is defined at only 18 mA. It means the pause no longer guarantees separation.

**With EPC's network** and the ST driver's typical 1.2 Ω, the off path is 2.07 Ω. The same fall takes about **18 ns**.

- **Source:** EPC2361 pp. 1–2 for charge, threshold and gate resistance. LMG1205 pp. 6–7 and 11 for driver resistance and mismatch. [STDRIVEG600 pp. 7–8][st].
- **Evidence type:** hand estimate from maker's specifications.
- **Confidence:** medium. A constant capacitor is a simplification. Our simulation agrees in direction: forward current was still above 1 A near the next command in 218 of 332 cases, and overlap peaked at 0.71 A.
- **Affects:** `docs/rev-e/RESISTOR.md:3`.

### 3. A slow turn-off path also weakens the "stay off" grip

When one switch turns on, the moving motor terminal pushes current into the other gate. This is called Miller turn-on.

- **Value, by hand:** turn-on current is about (5.15 − 2.1) ÷ 13.5 = 0.23 A. The voltage swing lasts about 3.8 nC ÷ 0.23 A = 17 ns.
  - Off path of 12 Ω and 3.6 nF: the off gate rises about 0.23 × 12 × (1 − e^(−17/43)) = **0.9 V**.
  - Off path of 2.07 Ω: about **0.4 V**.
- **Compare:** the threshold is 0.8 V minimum and 1.1 V typical.
- **Source:** EPC2361 pp. 1–2 (charges and threshold) and Figure 7 (2.1 V plateau). LMG1205 p. 11 calls its 0.6 Ω pull-down "necessary to eliminate undesired turnon". An 11 Ω resistor in series removes most of that benefit.
- **Evidence type:** hand estimate.
- **Confidence:** medium for the comparison, low for the exact voltages. Shared wiring inductance is left out, and it matters.
- **Affects:** `docs/rev-e/RESISTOR.md`, `docs/rev-e/PAUSE.md`.

### 4. The LMG1205's lockout can release below the transistor's threshold

A lockout should hold the switch off when its supply is too low.

- **Value:** the LMG1205's upper lockout rises at 2.5–3.9 V over temperature, with 0.2 V typical hysteresis. It can therefore let go only near **2.3 V**.
- **Compare:** the EPC2361's threshold can be as high as **2.5 V**. A typical hot part at 50 A shows roughly 5 mΩ at 2.5 V, read by eye, against about 1.2 mΩ at 5 V. At 50 A that is about 12 W instead of 3 W.
- **Other drivers:** LMG1210 releases at 3.30–3.65 V. STDRIVEG600 releases at 3.4–4.0 V. MP8699B releases near 3.1 V typical, with no limits given.
- **Source:** LMG1205 p. 6. EPC2361 p. 1 and Figure 4, p. 2. [LMG1210 p. 5][l1210]. STDRIVEG600 p. 6. [MP8699B p. 4][mp].
- **Evidence type:** maker's specification, with one graph reading.
- **Confidence:** high for the limits, medium for the resistance.
- **Affects:** `docs/rev-e/GATES.md:30`, `docs/rev-e/FLOATING.md`. A separate "gate supply is good" check is needed with the LMG1205. `FLOATING.md` already asks for one in general terms.

### 5. The bootstrap values are sound, but 92% duty is not

- **Charge per cycle, by TI's equation 2, hot and worst case, 60 kHz, 92% duty:**
  34 nC gate + 9 mA × 15.3 µs leakage + 0.12 mA × 15.3 µs bias + 4 nC diode = **178 nC**.
- **Voltage drop per cycle:** 0.18 V with 1 µF, 0.08 V with 2.2 µF, 0.04 V with 4.7 µF. TI's 0.1 µF example would drop 1.8 V.
- **Refill:** only about 1.28 µs remains, so the average current is 178 nC ÷ 1.28 µs = **139 mA**. TI specifies the internal diode only to 100 mA. Extending its worst slope gives about 1.24 V of loss. 5.15 − 1.24 = **3.9 V**, below the 4 V minimum.
- **At 85% duty** the same sum needs about 68 mA, inside the specified range.
- **Source:** LMG1205 pp. 4, 6 and 14. EPC2361 pp. 1–2. EPC fits 4.7 µF on both motor boards. EPC91202 adds an outside diode and 2.2 Ω. Both boards show a 5.6 V Zener as a limiter.
- **Evidence type:** hand estimate from maker's specifications.
- **Confidence:** medium. It agrees with the project's own 3.70 V and 189 mA at 92%.
- **Affects:** `docs/rev-e/GATES.md:30`. TI also advises a local supply capacitor at least five times the bootstrap one, in the LMG1210 sheet, p. 17.

### 6. The −0.3 V pin limit is real, and it is not special to the LMG1205

- **Value:** output pins may go no lower than −0.3 V against their own return.
  - LMG1205, MP8699B, STDRIVEG600 and uP1966E: all −0.3 V, with no short-pulse allowance printed.
  - LMG1210: −0.5 V.
  - UCC27282, for silicon switches: −2 V for pulses under 100 ns.
- **Source:** LMG1205 p. 4, MP8699B p. 3, STDRIVEG600 p. 4, [uP1966E p. 7][up], LMG1210 p. 4, [UCC27282 p. 4][ucc27].
- **Evidence type:** maker's specification.
- **Confidence:** high.
- **Affects:** `docs/rev-e/RETURN-PATH.md:3`.

**This cuts both ways.** EPC sells boards with −0.3 V drivers and a 0.47 Ω turn-off resistor.
By a simple steady hand sum, the ST driver's 1.2 Ω would reach −0.3 V at 0.25 A. That needs only 0.25 × 2.07 = **0.5 V** of shift between the transistor and the driver return.
Revision E's model computes shifts of 0.98–1.79 V for just 0.10–0.23 nH of shared wiring.
So either EPC's shared wiring is far smaller, or brief dips below the limit are common in working boards, or the model is too harsh. We cannot tell which. A working board does not prove that exceeding a maximum is safe.

**The model's weak driver is weaker than the data sheet's static limit.** Its "loaded" pull-down gives 0.0426 A at 0.06 V, or 1.4 Ω. TI's limit is 0.1 V at 0.1 A, or 1.0 Ω. The curve was fitted to TI's 3.5 ns fall time, so it is a reasonable challenge, not a data-sheet corner. (Code reading: `reve/lab/small_edge.py`, `reve/evidence/small_edge-stages.csv`.)

### 7. Two silicon-driver assumptions are too kind

**UCC27282.** `GATES.md:23` says the enable pin helps. Its turn-off time is **1.5 µs typical, with no maximum** (p. 5).
The project's budget after the comparator is about 249 ns. The two command inputs take 30 ns maximum (p. 6), so a stop must act on those.

**DRV8353.** `GATES.md` models a 180 ns off interval, varied by ±12%.
The data sheet describes an extra **100–200 ns** in one case: upper switch to lower switch while current flows into the half-bridge (p. 37).
That is far more than 12%, and it depends on current direction. At 60 kHz and 42 V, 200 ns equals 200 ns × 60 kHz × 42 V = **0.5 V** of average output error.

- **Source:** UCC27282 pp. 5–6. [DRV8353 pp. 12–13 and 37][drv].
- **Evidence type:** maker's specification. The 0.5 V is a hand estimate.
- **Confidence:** high for the text. Medium for its effect, because the page calls the delay approximate.
- **Affects:** `docs/rev-e/GATES.md:15`, `:20`, `:22`, `:23`. The DRV8353 effect also applies to bought drives that use this chip.

### 8. The bus capacitor numbers are right, but the standard part is a poor fit for a robot

- **Confirmed for EEH-ZU1J151P:** 150 µF ±20%, 63 V, 10 mΩ at 100 kHz and 20 °C, 5.2 A at 125 °C, 3.6 A at 135 °C. The factor from 50 to 100 kHz is 0.90. The aged limit at −40 °C is 0.3 Ω. All match `REPLACEMENT.md`.
- **Vibration:** Panasonic tests the standard P part at 10–55 Hz and up to 9.1 G. The V part is tested at 5–2,000 Hz and up to 30 G. Both are sine tests, and random vibration is "not guaranteed".
- **Source:** Panasonic ZU series sheet, pp. 1–2, and its vibration table in the handling notes.
- **Evidence type:** maker's specification.
- **Confidence:** high.
- **Affects:** `docs/rev-e/REPLACEMENT.md:3` and `:7`, `docs/rev-e/FIFTH.md:3`. The V part has the same electrical ratings. Its pads differ, and we did not check its price.

### 9. The small capacitors beside the switches are missing from the part list

Large capacitors are too slow and too far away to feed a switching edge. Small ceramics do that job.

- **Revision E:** no value, part or count found. The price file covers it with a general "heavy bypass" allowance.
- **EPC's boards:**

| Board | Close to each pair of switches | Shared bus |
|---|---|---|
| EPC91124 | 3 × 100 nF and 3 × 1 µF, 100 V | 18 × 10 µF, 100 V ceramic |
| EPC91202 | 3 × 100 nF, 100 V | At least 39 × 10 µF, 100 V ceramic |
| EPC90156 | 7 × 220 nF, from the project's own log | Not checked |

- **Why it matters, by hand:** a 56 A edge lasting 15 ns moves 0.84 µC. That pulls 0.3 µF down 2.8 V, but 3.3 µF only 0.25 V. Ceramics lose capacitance under voltage, so real drops are larger.
- **Source:** EPC91124 schematic sheets 5–6. EPC91202 schematic sheets 4 and 9. `reve/reference/allowances.psv:6`.
- **Evidence type:** maker's schematic, code reading and hand estimate.
- **Confidence:** high for EPC's values. Medium for "missing", because we searched the pages listed below and not every evidence file.
- **Caution:** EPC says its bus capacitors are deliberately oversized, to suit firmware written for slower silicon drives (EPC91202 guide).
- **Affects:** `reve/reference/items.psv`, `docs/rev-e/PRICE.md`.

### 10. The proposed snubber was sized for convenience

- **Revision E:** 2 Ω and 1 nF across each switch. `RETURN-PATH.md:27` says 2 Ω was used "to reuse the inlet part".
- **Rule:** for critical damping, R = ½√(L ÷ C). A good starting capacitor sets the snubber's corner at the ringing frequency, which works out as 2 × C.
- **By hand, with C = 1.02 nF at 50 V:**

| Loop | Ringing | Rule: R and C | Damping with 2 Ω (1 = critical) |
|---:|---:|---|---:|
| 0.8 nH | 176 MHz | 0.44 Ω, 2.0 nF | 0.22 |
| 3 nH | 91 MHz | 0.86 Ω, 2.0 nF | 0.43 |

- **Cost:** heat is C × V² × f. For 2 nF at 42 V and 60 kHz that is 0.21 W per snubber, against 0.11 W for 1 nF.
- **Counter-evidence:** EPC91202 fits only 4.7 Ω and 330 pF, once per pair. EPC91124 shows none. A good layout may need little or no snubber.
- **Source:** [Nexperia AN11160][nx] Rev 2.0, pp. 3–6. EPC2361 p. 2. EPC91202 schematic sheet 4.
- **Evidence type:** maker's application note plus hand estimate.
- **Confidence:** medium. Loop inductance is assumed, and the rule ignores the snubber's own wiring.
- **Affects:** `docs/rev-e/RETURN-PATH.md:27`.

### 11. A split network could shorten the stop and save heat

**Stop time after the comparator, by hand, at data-sheet extremes, with the project's 20 ns for logic:**

| Option | Driver delay | Gate fall | Total | Left of 249 ns |
|---|---:|---:|---:|---:|
| LMG1205, 11 Ω | 50 ns max | 160 ns | **230 ns** | 19 ns |
| STDRIVEG600 shut-down pin, 0.47 Ω | 60 ns max | 39 ns | **119 ns** | 130 ns |

The project's simulation gave 196 ns for the first row. Its model does not combine maximum gate charge with minimum threshold, so 196 ns is not a data-sheet bound.

**Dead-time heat:** at 56 A the off transistor drops about 2.2 V, read from Figure 8. Two 95.8 ns pauses at 60 kHz cost 56 × 2.2 × 191.6 ns × 60 kHz = **1.4 W per pair**. At 50 ns the cost is 0.7 W.

- **Source:** LMG1205 p. 7. STDRIVEG600 pp. 7–9. EPC2361 Figure 8, p. 3.
- **Evidence type:** hand estimate. ST marks its delay as tested at no load, and its over-temperature resistance as characterized, not production tested.
- **Confidence:** medium.
- **Affects:** `docs/rev-e/RESISTOR.md:33`, `docs/rev-e/SECONDS.md`.

**Costs of the ST driver:** it needs at least 4.4 V on its upper supply, against 4 V for the LMG1205 (p. 5). Its mismatch is 10 ns, against 8 ns (p. 8). Its internal bootstrap path is about 140 Ω, so EPC adds an outside diode (p. 7). Very short pulses may be stretched to 120 ns or dropped (p. 9). A search listing showed about $5.25 for one. We did not verify price or stock.

### 12. A bought drive also had to respect gate ringing

- **Claim:** moteus's source says one board revision uses a DRV8353 that is "sensitive to damage" from gate ringing. The firmware lowers that revision's gate current. A later revision got a better layout and an added gate resistor.
- **Value:** upper-switch turn-on current is set to 50 mA for that revision, against 370 mA for earlier ones.
- **Source:** `independent/commercial/vendor/moteus/fw/drv8323.h:240–250`, at `dfd74db`.
- **Evidence type:** code reading of a maker's comment. No failure data is given.
- **Confidence:** high for the text, low for how often damage happened.
- **Meaning:** Revision E is right to study pin voltage. The maker of the drive we recommend has already met the problem and changed its design. That is an argument for buying.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| `docs/rev-e/SURFACE.md:18` | The cooling fit to EPC91124 and EPC91202 uses 3.3 Ω gate resistance | Both schematics show 10 Ω on and 0.47 Ω off. The fitted cooling slopes absorb this error |
| `docs/rev-e/GATES.md:17` | EPC2361 with LMG1205 stops in 120 ns, 129 ns left | `RESISTOR.md:3` withdraws 120 ns. The later figure is 196 ns, and our hand extreme is 230 ns |
| `docs/rev-e/GATES.md:23` | UCC27282 enable helps | 1.5 µs typical to disable, UCC27282 p. 5 |
| `docs/rev-e/GATES.md:15` and `:20` | DRV8353 off interval 180 ns, ±12% | An extra 100–200 ns in one current direction, DRV8353 p. 37 |
| `docs/rev-e/GATES.md:22` | Links CSD19532 p. 2 for the 62 nC maximum | The value is right, but the table is on p. 3 |
| `docs/rev-e/SHOCK.md:32` | 101.56 V on the inlet switch fails the screen | A fair design screen, but not proof of damage. The CSD19536KTT is avalanche rated: 806 mJ for one pulse at 127 A, starting at 25 °C, p. 1 |
| `docs/independent-commercial/topics/SHORT.md:97` | Revision E "has chosen no gate driver" | True at the commit it names. Revision E now carries the LMG1205 into tests, still on hold |

## Inherited blocks

- **Revision C** is the real parent. Its LMG1210 values check out: 3.8–5.25 V upper supply, 18 ns maximum delay, and both switches can turn on together in independent mode (LMG1210 pp. 4, 7 and 18).
- **The LMG1210 is technically better on two of Revision E's problems.** It allows −0.5 V on its output and is 32 ns faster at worst. It was dropped for stock and a $24.72 saving per drive. Its built-in dead time stops at 20 ns typical, so 11 Ω needs independent mode.
- **Revisions A and B** use other power stages: a DRV8353RS with IPB027N10N5 switches in A, and isolated UCC21750 drivers with 200 V IPT067N20NM6 switches in B. Revision E does not reuse those gate values, so we did not recheck them.

## What remains unknown

- The real voltage at a driver pin on any EPC2361 board. The EPC guides we read do not show it.
- Whether EPC picked 0.47 Ω for motor drives after pin measurements, or carried it over from another board.
- Whether TI allows short dips below −0.3 V. One web search found only the data sheet.
- Shared wiring inductance for any Revision E layout, because there is no layout.
- The real tolerance of EPC's 5.6 V Zener limiter against the 6 V gate maximum. We did not open its data sheet.
- Price, stock and assembly route for the STDRIVEG600, the MP8699B and the V-type capacitor.
- Gate charge and threshold over temperature as limits. EPC gives maximum charge at 25 °C only.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**P1. Does our model condemn EPC's own boards?**
- *Why:* it decides whether the LMG1205 rejection reflects reality or a harsh model.
- *Method:* run the existing `reve/lab/small_edge.py` circuit with 10 Ω on and 0.47 Ω off, 5.2 V and 50 ns. Use the ST and MPS driver limits, 48 V, ±50 A, and 0.025–0.23 nH of shared inductance.
- *Expected by hand:* failures of the −0.3 V screen above roughly 0.5 V of source shift, so probably at 0.10 nH.
- *Would change our minds:* passes at 0.10 nH and above. Then the single resistor, not the driver, was the problem.
- *Load:* heavy. The model needs a new separate-resistor option. *Priority:* 1.

**P2. Best split network for Revision E**
- *Why:* it may cut heat, dead time and stop time together.
- *Method:* cross 6, 8, 10 and 12 Ω on with 0.47, 1, 2.2 and 4.7 Ω off, for all candidate drivers. Keep every existing screen. Report pin voltage, overlap, heat and stop time.
- *Expected by hand:* gate fall near 18 ns at 0.47 Ω and 54 ns at 4.7 Ω with the ST driver, against 104 ns today.
- *Would change our minds:* no split value beats 11 Ω on pin voltage without failing another screen.
- *Load:* heavy. *Priority:* 2, after P1.

**P3. Refit the cooling study with the real gate values**
- *Why:* `SURFACE.md` used 3.3 Ω for boards that use 10 and 0.47 Ω.
- *Method:* repeat the 36-point fit with the published network.
- *Expected by hand:* slower turn-on raises modeled loss, so the fitted degrees per watt should fall. The size is unknown.
- *Would change our minds:* error at the withheld frequencies grows instead of shrinking.
- *Load:* heavy for new loss tables, light for the fit. *Priority:* 3.

**P4. Direction-dependent dead time in the DRV8353**
- *Why:* it affects the silicon option, and any bought drive with this chip.
- *Method:* add 100 and 200 ns to the upper-to-lower change, only for current flowing in. Repeat the low-speed torque test.
- *Expected by hand:* up to 0.5 V of average error at 60 kHz and 42 V, or 0.25 V at 30 kHz.
- *Would change our minds:* torque error stays inside the existing 2% screen without new compensation.
- *Load:* light to heavy, depending on cases. *Priority:* 3.

**P5. Measure the pin on a maker's board**
- *Why:* only a measurement settles finding 6.
- *Method:* on an unmodified EPC evaluation board and a bench supply, with no motor or mechanism, measure driver output against driver return with a high-bandwidth isolated probe.
- *Expected by hand:* unknown. That is the reason to do it.
- *Would change our minds:* dips clearly below −0.3 V in normal use, or none at all.
- *Load:* hardware, and it needs the owner's approval. *Priority:* 4.

## Sources opened

| Source | What was read |
|---|---|
| [TI LMG1205, SNOSD37B][lmg] | Pins, limits, electrical and timing tables, clamp, truth tables, equations, layout: pp. 3–7, 11–18 |
| [EPC2361, July 20, 2026][epc] | pp. 1–8. Figures on pp. 2–3 read by eye |
| [EPC91202 schematic Rev 1.1][s202] | Sheets 3–4 viewed. Sheet 9 text only, so its capacitor count is a minimum |
| [EPC91124 schematic Rev 1.0][s124] | Sheets 5–6 viewed |
| [EPC91202 guide][g202], [EPC91124 guide][g124] | Ratings, dead time and capacitor notes |
| [EPC90156 guide][g156] | pp. 2–6 and 9 |
| [TI LMG1210, SNOSD12D][l1210] | pp. 3–7 and 11–18 |
| [ST STDRIVEG600, DS13548 Rev 1][st] | pp. 4–9. Later pages searched by keyword |
| [MPS MP8699B Rev 1.1][mp] | pp. 1–5, from a distributor-hosted copy of the maker's sheet |
| [uPI uP1966E, May 2021][up] | pp. 7–9 |
| [TI UCC27282, SNVSAQ5B][ucc27] | pp. 3–6, and pp. 13–14 for the interlock |
| [TI DRV8353, SLVSDY6A][drv] | pp. 10–15 and 36–37 |
| [TI CSD19532Q5B][q5b], [TI CSD19536KTT][ktt] | pp. 1–3 of each |
| [TI UCC5350, SLLSER8J][ucc53] | pp. 1, 6 and 11–13. The 100 ns maximum delay is on p. 13 |
| [Panasonic ZU series][zu] | Ratings, frequency factors, vibration table |
| [Nexperia AN11160 Rev 2.0][nx] | pp. 1–7, from a mirror. A newer revision exists and was not opened |
| EPC AN030, local copy | pp. 1–5. It treats turn-on and turn-off resistance separately |

**Project files read:** in `docs/rev-e/`: GATES, RETURN-PATH, RESISTOR, PAUSE, FLOATING, SHOCK, HOT, SURFACE, REPLACEMENT, PRICE, SOURCING, INTERLOCK and WITHDRAWAL. We read parts of SECONDS, FIFTH, EDGE and the test definitions. We also read `reve/reference/items.psv`, `allowances.psv`, `reve/lab/small_edge.py` and part of `recharge.py`.

**Could not open:** TI's seven-step snubber article returned only a title. DigiKey's snubber article timed out. MPS's own document page would not load.

**Search for prior mentions:** we searched `docs/rev-e`, `docs/rev-c` and both reference folders for the two driver names and the two schematic file names. There were no hits.

[lmg]: https://www.ti.com/lit/ds/symlink/lmg1205.pdf
[epc]: https://epc-co.com/epc/Portals/0/epc/documents/datasheets/EPC2361_datasheet.pdf
[s202]: https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91202_Schematic.pdf
[s124]: https://epc-co.com/epc/Portals/0/epc/documents/schematics/EPC91124_Schematic.pdf
[g202]: https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf
[g124]: https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91124_qsg.pdf
[g156]: https://epc-co.com/epc/Portals/0/epc/documents/guides/EPC90156_qsg.pdf
[l1210]: https://www.ti.com/lit/ds/symlink/lmg1210.pdf
[st]: https://www.st.com/resource/en/datasheet/stdriveg600.pdf
[mp]: https://atta.szlcsc.com/upload/public/pdf/source/20260625/0E7D6EC22EF9B25E5A5CD21729CEA819.pdf
[up]: https://www.upi-semi.com/wp-content/uploads/2022/01/uP1966E-DS-P0100.pdf
[ucc27]: https://www.ti.com/lit/ds/symlink/ucc27282.pdf
[drv]: https://www.ti.com/lit/ds/symlink/drv8353.pdf
[q5b]: https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf
[ktt]: https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf
[ucc53]: https://www.ti.com/lit/ds/symlink/ucc5350.pdf
[zu]: https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/ast-ind-156944.pdf
[nx]: https://docs.ampnuts.ru/nexperia.com.datasheet/application-note/AN11160.pdf
