# Four available capacitors cover the modeled duty, until one disappears

**Carry four Panasonic EEH-ZU1J151P units for the 42 V cost comparison and price a fifth as an alternative.** All 24 repeated tests with one of four missing still tracked motion. **Twelve overloaded the remaining parts** by the same frequency-corrected calculation. An apparently good motor test cannot diagnose this failure. Keep service inspection, an independent capacitance check and a measured ripple test open.

## What changed at the input

We could not establish a practical price for the [ZL 220 µF part](https://industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZL1J221V). The [ZU 150 µF part](https://industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZU1J151P) is physically available in an indexed [DigiKey listing](https://www.digikey.com/en/products/detail/panasonic-industry/EEH-ZU1J151P/14114135) with 6,250 shown and $3.74 at one, $1.8574 at 100. This supports a $14.96 small-quantity and $7.43 volume component comparison for four. Confirm the standard P construction, vibration limits, land pattern and reflow. The previous V construction is a different option.

- At minimum initial capacitance, four ZU parts provide 480 µF against 704 µF for ZL. At 42 V their respective stored energies are 0.423 and 0.621 J. Resistance including 1 mΩ of common path is 3.5 versus 4 mΩ in this trial. [Manufacturer values](https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/ast-ind-156944.pdf#page=2) apply at stated frequency and temperature.
- Add 8 mΩ in the feed for an estimated hot disconnect pair and magnetic sensor. Use the 2.2 µH inductor with the short and base cables. Include ±20% initial capacitance, a 30% decline from initial value and twice the nominal resistance limit after endurance, and an extra 4 mΩ in the feed. The cold challenge combines that capacitance decline with the 300 mΩ per-part after-endurance limit at −40 °C. It tests sensitivity. It does not predict operation at that temperature.
- Run the [staged motor controller](../../reve/lab/spectrum.py) through the actual two-second command. Score the last 500 ms of hold, 240 ms push, 30 ms braking and 1.23 s at the hold setting. Use the 8 A step limit and 60 kHz carrier. The early voltage and current comparisons are 40.4 V, 47 V and 35.48 A. The [other hardware tests](SHOCK.md) still apply. A dynamometer imposes speed.

## The motion determines how much of the rating is usable

Use root mean square (RMS) for heating. First integrate the actual capacitor current over every simulated interval. Separately [collect charge in fixed bins](../../reve/lab/spectrum.hpp), then divide the squared Fourier amplitudes by the square of each published current factor and sum. The square root is the equivalent demand at 100 kHz under this heating approximation. Attribute below 100 Hz to the lowest factor 0.15 and remaining unresolved variance to the unity factor at high frequency. Treat this last assumption as a risk. The [spectrum](../../reve/evidence/spectrum-bands.csv.gz) splits fewer than 4 mA RMS below 100 Hz in the new minimum tests. Finer bins matter for individual frequency estimates.

The 125 °C comparison is 5.2 A at 100 kHz and 4.68 A at 60 kHz. Allow one part to carry 25% more than an even share. These [selection runs](../../reve/evidence/spectrum-duty.csv) use 3 devices, 7 feed configurations and 6 jobs. Eight extra runs check numerical sensitivity. H is the historical test motor. M83 represents the ODrive M8325s. Each minimum covers only this current comparison across the three devices.

| Motor and reduction | Joint speed | Push current | Smallest ZU count among 2–6 | Worst corrected demand per part with four |
|---|---:|---:|---:|---:|
| H at 8 | 0 | 60 A | 2 | 2.53 A |
| H at 8 | 12.12 rad/s | 60 A | 4 | 4.47 A |
| H at 12 | 0 | 40 A | 2 | 1.39 A |
| H at 12 | 12.12 rad/s | 40 A | 3 | 3.20 A |
| M83 at 8 | +24 rad/s | 49.9 A | 4 | 4.73 A |
| M83 at 8 | −24 rad/s | 49.9 A | 4 | 4.62 A |

A blanket 0.90 factor for every frequency takes the positive M83 case to 5.25 A and would require a fifth. Most modeled variance lies above 100 kHz. Increasing the observation rate from 0.6 to 2.4 million samples per second changed the corrected demand for either numerical example by under 1 mA. Four times finer drive integration changed it by under 5 mA. The estimator preserves charge within 50 pC per 50 µs interval. ESR during switches, finite connection inductance and unequal heating need a separate check. A radians-per-second input in the first analysis mistakenly received a second conversion from cycles. The corrected analysis retains the wrong harmonic in `rejected_hz_fit` and checks a known 1,200 Hz tone. The capacitor spectrum uses time samples and did not depend on the mistaken fit.

## The extra resistance damps resonance and costs voltage

Across [128 other two-second tests](../../reve/evidence/replacement-long.csv.gz), four intact parts passed the modeled motion and 125 °C ripple comparisons in the first 96 ordinary, high-capacitance, endurance and added-resistance jobs. At 135 °C the lower 3.6 A rating missed half. Even when the **average** permits a job, the moving H push alone drew about 25.5 A RMS across the bank. Eight cold stress jobs failed the voltage comparison. The model reached 38.07 V and 17.68 W bank heating. Three remaining parts in the missing-unit job reached 6.34 A equivalent each.

[Shorter motions](../../reve/evidence/replacement-motions.csv.gz) with eight new M83 devices covered 1,872 runs, all inside the stated electrical, speed and mean-effort comparisons. For the same 25% power blend over 176 paired jobs each, the largest cable magnitude fell from 30.83 A at ZL4 without the extra resistance to 30.07 A with it and 29.13 A at ZU4. Minimum voltage went from 40.858 to 40.733 to 40.646 V. These devices had less disturbance than [the earlier population](BEAT.md). Retain that population and its higher peaks. Heat from the extra path reached 1.75 W during repeated ZU4 M83 duty.

All [96 separate late source failures](../../reve/evidence/replacement-faults.csv.gz) interrupted within the original simplified model with a 54.4 A cable comparison, 39.6 V voltage comparison and 2 µs delay. Peak opening current reached **99.70 A** against the 100 A limit of the choke assumption. Phase current stayed within 55.30 A and local voltage within 43.70 V including the modeled passive tail. This simulation opens the device ideally. The [actual opening comparison](SHOCK.md) already failed before 100 A on other faults. Verify that protection, surge control and post-loss energy disposal separately.

[Protocol](REPLACEMENT-TEST.md) · [Fresh cases](../../reve/lab/replacement.py) · [Source identity](../../reve/reference/replacement.tsv) · [Local reproduction](../../reve/README.md)
