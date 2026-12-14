# A separate overload comparator has more room than either built-in limit

**Test the Hall sensor's analog output with a separate two-sided comparator first for the heavy joint.** A Hall sensor reads the magnetic field around the current path. The comparator cuts drive when that reading crosses either threshold. In the 50.4 V comparison this combination tolerates about 38 mV of additional error at a modeled half-microsecond sensor delay. The Hall sensor's built-in warning alone cannot reliably distinguish a 62 A normal peak from a 72 A cutoff under its stated tolerance.

This is an architecture experiment. The new path must work with a stalled controller. Sharing one sensor between control and shutdown also leaves a shared failure. Retain separate protection against shorts, failed sensing, loss of power and uncontrolled rotation.

## The hardest winding case leaves little time

The [rotating 60 A trial](CARRIER.md) peaked at 61.99 A in one winding. Round up to 62 A for the comparison. The [clock study](CLOCK.md) used 72 A to expose late shutdown. Neither number is a device limit. The difference leaves 2.27 µs at a current rise of 4.40 A/µs, before allowing for any measurement error.

The [600 comparisons](../../revc/evidence/trip.csv) reuse four successful winding peaks. Each gets its own working point, a charged 50.4 V supply with a low 8.8 µH winding at 12 rad/s and a 60 V external rotation challenge at 48 rad/s. Those last two rows keep the normal peak fixed to isolate the effect of faster fault current. The 40 kHz drive already tripped with the low inductance. This study gives it no extra operating credit.

| Candidate at 50.4 V and 62 A normal | Assumed sensor delay | Nominal threshold interval | Additional error each way |
|---|---:|---:|---:|
| TMCS1133A1A built-in warning | Even ignoring delay | No overlap | Already fails static error |
| AMC23C12 across 0.5 mΩ | Even ignoring delay | No overlap | Already fails assumed static error |
| TMCS1133A1A analog | 0.15 µs | 63.59–68.13 A | 56.8 mV |
| Same Hall output | 0.50 µs | 63.59–66.62 A | 37.8 mV |
| INA790A integrated shunt | 0.25 µs | 63.58–67.50 A | 39.2 mV |
| Same shunt, one-pole approximation | 1.09 µs | 63.58–63.89 A | 3.0 mV |
| INA241A3 with ideal compensation, no hold | 0.16 µs | 63.81–67.82 A | 50.2 mV |
| Same, including a switching hold | 1.16 µs | Short by 0.28 A | None |
| Same hold, 0.20 µs compensation error | 1.16 µs | Short by 2.10 A | None |

The interval must remain open under both polarities, at all temperatures, with actual noise and propagation times. A wider margin against higher current reduces the margin against an unnecessary stop. A real overload test needs the slowest rising fault as well as the fastest. A component that responds quickly to a large step may respond much later near its threshold. The [input record](../../revc/evidence/trip.json) separates comparison assumptions from manufacturer evidence.

## Two advertised timing figures do not answer the question

- **The TMCS1133's 250 ns maximum applies to a 120% step.** Its ±10% threshold error alone requires a setting above 62/0.9 = 68.89 A and below 72/1.1 = 65.45 A. Even an instant trip cannot satisfy both. The 150 kV/µs transient immunity test at 1,000 V limits disturbances above 200 mV lasting more than 1 µs. It gives no 38 mV guarantee at our switching edges. See [TI TMCS1133 pp. 8–9 and 17](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=8).
- **The INA241A holds the output for 1 µs after it detects a fast voltage step.** Following edges in a 3 µs interval can see a different response. Even at 40 kHz, an 8% pulse lasts only 2 µs. At 33.6 V and 16 µH the ideal compensated case retains 3.16 A with the hold. At 50.4 V and 8.8 µH the gap closes. Crediting 39 mΩ of winding resistance under a constant drive and pure delay restores just 0.11 A of room. See [TI INA241A pp. 5–6 and 16](https://www.ti.com/lit/ds/symlink/ina241a.pdf#page=16).

## A small resistance makes inductance important

A shunt converts current to a small voltage. A 0.5 mΩ shunt produces 31 mV at 62 A. A mere 0.5 nH in the sensed path adds 2 mV at 4 A/µs, equivalent to another 4 A. Even a separate pair of voltage contacts cannot guarantee how much inductance the wiring picks up.

Model an effective inductance Ls and shunt resistance Rs as a lead time λ = Ls/Rs. A low-pass filter with time constant τ gives the response (1 + sλ)/(1 + sτ), where s is the complex frequency. An exact match removes the extra term. Otherwise the added signal equals (λ − τ) times the filtered rate of change of current. The [Bourns CSS4J-4026R-L500F data, pp. 1–2](https://bourns.com/docs/product-datasheets/css4j-4026.pdf) give less than 3 nH for that type. The 6.13 µs stress trial uses this figure divided by the minimum modeled resistance. The effective value, coupling and sign in an installed circuit are unknown. See also [Analog Devices' compensation example](https://www.analog.com/en/resources/technical-articles/optimizing-the-electronic-load-for-highcurrent-lowvoltage-power-supplies-part-2.html).

[TI INA790A pp. 24–26](https://www.ti.com/lit/ds/symlink/ina790a.pdf#page=24) show peaking even inside the integrated part and give filter examples. The comparison assumes successful correction. The 1.25 µs hold trial for this part is a sensitivity test only. Its data sheet does not specify the INA241A hold for this device.

## What the numbers assume

The [source log](datasheet-log.md#current-sensing-needs-separate-precision-and-shutdown-budgets) gives editions, pages and hashes. Compare both signs at 5 V with an ideal mid-supply zero and an assumed independent threshold reference. Gain and offset errors take the unfavorable sign. The temperature budget uses a 100 °C excursion from 25 °C.

| Path | Error allocation and remaining uncertainty |
|---|---|
| Hall | 25 mV/A. Allow 0.4% initial, 0.5% thermal, 0.5% lifetime and 0.1% nonlinearity. Allow 1 mV initial plus 25 µV/°C and 24 mA aging for 164 mA total. Add 0.3 percentage points to the internal flag error for setting uncertainty. Field gradients, supply and zero-reference motion need separate checks. |
| Integrated | 20 mV/A. Allow 80 mA zero error. TI pp. 5–6 give 0.35% at 5 A and 0.725% at 50 A at 25 °C. Extrapolate 0.35% + 35 ppm/°C × 100 °C + 1.5 ppm/A² × 72² to 1.48%. The power coefficient is typical through 50 A. This extrapolation has no guarantee. Reusing the 5 A figure plus drift gives the misleading 4.95 A interval saved as `internal_small_signal`. The 0.25 µs delay is to 10% response. Fitting 1% settling in 5 µs gives 5/ln(100) µs. Check the 50 A full-temperature spec and time-dependent overload curve separately. |
| External | 25 mV/A. Allow 1% initial shunt tolerance, 100 ppm/°C and the amplifier's 0.01% plus 1 ppm/°C. Round the combined gain error up to 2.04%. Use 45 mA zero allowance from 10 µV plus 100 nV/°C and a small allowance for common voltage. The 0.16 µs estimate starts from 1.1 MHz small-signal bandwidth. |
| Isolated comparator | [TI AMC23C12 pp. 8–10](https://www.ti.com/lit/ds/symlink/amc23c12.pdf#page=8). Center the nominal threshold including 4 mV hysteresis. Model ±3 mV trip variation at either polarity, 1% reference current and a 0.1% resistor. The published tests at 20 and 250 mV do not establish the exact intermediate point. The 410 ns comparison requires 10 mV overdrive at a different setting. |

All three analog paths include a ±0.2% threshold setting, 6 mV comparator offset, 1.2 mV typical hysteresis and 2 mV assumed common-mode shift. Budget 20 mV past the threshold before applying 55 ns propagation and an assumed 100 ns for the remaining shutdown. See [TI TLV3202 p. 5](https://www.ti.com/lit/ds/symlink/tlv3202.pdf#page=5) for the test load and timing. Missing evidence includes ramp response, both reference tolerances in circuit, output load, return wiring, power sequencing and actual time until drive ceases.

## Reproduce or falsify the result

The [calculation](../../revc/trip.py) models three equal star-connected windings with no neutral connection. Maximum driven phase voltage is two thirds of the bus. Add two thirds of the motor torque constant times motor speed for the largest assisting generated voltage. Divide by phase inductance for the comparison slope D. Ignore favorable resistance on rising current. For shunt lead after falling current add 72 A times phase resistance divided by inductance to D. These comparisons omit bridge overshoot, diode excursions, magnetic saturation beyond the test inductance and paths bypassing the winding.

The lower threshold allows for a high reading at the largest normal current and the lowest reference. The upper threshold allows for a low reading when the current reaches 72 A minus the rise during the total delay. For a positive averaging filter, use its mean delay if the same slope applies over its history. Treat any transient peaking separately. An ideal 10 mV/A path with 1 µs delay at 4 A/µs has 62–68 A available and 30 mV additional error per side. The [tests](../../revc/test/test_trip.py) also integrate the resistive case to 10 µA numerical tolerance.

Require recorded positive and negative ramps with representative switching edges, temperature, magnetic interference and a second independent current reference before trusting the interval. Separate hard shorts and simultaneous upper and lower switch conduction need a much faster protection study. A stopped controller, open sense lead or lost comparator supply must each leave a verified independent way to remove drive. No physical work is authorized.
