# Judge force at the object

**Use a separate force reference under the object.** Comparing the command with the sensor that closes the loop can conceal a large error. Averaging can also make a quiet-looking trace while hiding the short force peak that damaged a fragile object.

## Public data reveal errors that a finger can miss

I reanalyzed 20 tests from the US National Institute of Standards and Technology (NIST). The table compares the five full records for a constant 1 N command. The original experiment measured three force components on the hand and independently on the test stand. The coordinate frames differ. I compared force magnitudes and retained the external vertical component separately.

| Fingertip sensing method and file index | Mean reported on hand | Mean on stand | Stand RMS error from 1 N |
|---|---:|---:|---:|
| Impedance F0 | 1.33 N | 0.54 N | 0.48 N |
| Impedance F1 | 1.63 N | 0.89 N | 0.18 N |
| Impedance F2 | 1.27 N | 1.22 N | 0.23 N |
| Resistance F1 | 0.57 N | 2.56 N | 1.61 N |
| Resistance F2 | 0.42 N | 3.58 N | 2.82 N |

These are window averages from different clocks. A mean can include lost contact or zeros in the file. The data cannot identify the cause by themselves. The [draft NIST report](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1227-draft.pdf#page=51) by Falco, Van Wyk and Messina describes the apparatus on printed pp. 39–41. Its Table 5 reports pooled force magnitude errors of 0.567 and 2.121 N at 1 N for the two methods under its own scoring rules. The table above uses a new window and keeps individual records separate. Neither study establishes a limit for a different hand.

### The two files have different clocks

The archive labels the reference sample rate as 3 kHz in §10.2.6. Each load record has six columns without timestamps. I used its first three force components. The hand CSV includes time and separate vectors for the estimate and desired force. Its median intervals span 14 to 31 ms across files. The hand records last about a minute. The reference files also include varying amounts of setup time.

For every 1, 5 and 10 N trial and every variable trial on Hand 1, I took the hand window from 5 to 45 s. For the stand I found the first four consecutive 100 ms windows whose mean force magnitude exceeded 0.2 N. I then took seconds 5–45 relative to the start of the first window. Moving the threshold from 0.12 to 0.30 N changed the 1 N trial means by at most 0.0065 N. The archive lacks a shared trigger. I exclude reference tracking errors for changing targets, differences at corresponding samples and timing comparisons. Hand 2 lacks paired in-hand records for this test.

### Report bandwidth with every small force

The first three seconds of the stand records illustrate the effect of averaging. Across 20 runs the median standard deviation of the vertical channel was 2.17 gram-force (gf) for individual samples, 0.49 gf for separate 10 ms averages and 0.11 gf for separate 100 ms averages. These are observed variations of an entire setup. They include disturbances and drift.

One 5 N impedance record began with a transient. Its first 200 ms averaged −0.176 N vertically. That made the 10 ms statistic 6.78 gf over the first three seconds. Scoring 0.2–3 s instead brought **every** 10 ms result below 0.56 gf. Preserve the outlier. Taring a sensor during startup, preload or motion could silently set a large false zero. A quiet interval alone cannot prove the sensor is unloaded.

## A modern tactile system provides a different benchmark

In [Kim et al., 2026](https://arxiv.org/pdf/2605.01434v2#page=6), an external load cell supplied the reference in the indentation experiment. The force estimator had 0.148 N RMS error above 0.05 N in that test. In their separate [pinch experiment, p. 8](https://arxiv.org/pdf/2605.01434v2#page=8), they controlled the grip at 200 Hz and compared the target with unfiltered estimates over 3.0–4.8 s. The errors ranged from 0.032 to 0.055 N, or 3.3 to 5.6 gf. The experiments differ in object, force history and reference. The lower numbers do not measure absolute grip error on the objects. Their [project page](https://srl-ethz.github.io/scalable-sensor-readout/) shows the hand and the measurement architecture.

## Reuse the evidence

[All 20 records](../../../revc/force/evidence/nist.csv) · [Analysis code](../../../revc/force/metrology.py) · [Source log](SOURCES.md) · [Replay](../../../revc/force/README.md)

The downloaded archive stays outside Git. The reader checks its SHA-256 and reads named data streams without extracting or executing files. A synthetic test gives the hand a perfect 1 N reading while the independent reference sees a 3–4–5 N vector. Scoring must find the full 4 N magnitude error and preserve the separate normal coordinate.
