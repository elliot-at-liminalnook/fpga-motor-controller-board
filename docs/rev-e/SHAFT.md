# Public waveforms confirm cycle counting and expose a timing trap

**The frequency estimator recovered both pole pairs on 32 of 32 complete turns.** A mistaken uniform 100 µs interval would bias the voltage integral by −5.30% or +4.17%. This real example supports independent time checks. It cannot validate a torque calibration.

## Check capture time before integrating voltage

The [data release](https://doi.org/10.5281/zenodo.3235668) describes a four-pole MOTROM synchronous generator with an energized field under resistive load. Its summary gives 10 kHz. We verified all three processed records and corresponding raw voltage and optical records against the authors' six checksums, then compared every processed row to its source. The raw records each contain 125,000 rows. The files also have one extra processed column beyond the listed eight. We left that column unused.

| Capture | Raw interval | Decimation | Effective rate | Full turns | Inferred rotor speed |
|---|---:|---:|---:|---:|---:|
| 1 | 3.2 µs | 33 | 9,469.7 Hz | 10 | 1,652–1,661 rpm |
| 2 | 8 µs | 12 | 10,416.7 Hz | 16 | 885–1,114 rpm |
| 3 | 3.2 µs | 33 | 9,469.7 Hz | 6 | 983–1,058 rpm |

Selecting every 33rd or 12th raw row, then appending the last row, reproduces all 17,996 processed timestamps, three voltage columns and shaft pulses to the printed precision. The largest time difference is 5 µs and the largest other difference is 0.000004 in the recorded units. Use the raw clock and actual stride, excluding the short last interval. The timing bias in the integral is exactly the ratio of the assumed to actual period minus one under fixed sample values and angle bins.

## Use independent counts and a deliberately narrow claim

The optical reference supplies one mark per turn under our interpretation of the release. Keep groups with four of five readings above 0.055 in column five. A separate sweep at 0.045 and 0.065 gives the same intervals by count and the same pole decisions. Between marks use a linear angle estimate. The [production candidate's frequency routine](../../reve/controller/coast.py) selects the strongest signed angular frequency of the projected terminal voltage. Two other calculations count rising crossings with hysteresis in one line voltage and unwrap a three-phase voltage vector directly. All agree on two cycles to within 0.1 turn on continuous cycle estimates.

These are multiple turns from **one** machine. Winding current is substantial. The reported voltage scaling, field, load, quiet reference, exact angle, shaft direction and probe timing do not provide an independent permanent-magnet torque reference. We used only the frequency and voltage integral operations. The passive service profile rejects this equipment and the current angle fitter also excludes two-pole-pair machines, where the distortion terms can overlap. [Per-turn evidence](../../reve/evidence/shaft-turns.csv) · [Recording audit](../../reve/evidence/shaft-summary.csv).

## Data and changes

J. M. V. Grzybowski and C. L. Baratieri, [Synchronous generator experimental data (voltage, current and rotor position data)](https://zenodo.org/records/3235668), 2019, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived the statistics and cycle measurements above. No endorsement is implied. We keep raw files outside version control. [Acquisition list](../../reve/reference/shaft.tsv) and [source hashes](../../reve/evidence/shaft-sources.json) identify the inputs. [Readback](../../reve/lab/shaft.py) checks their sizes and upstream checksums as well as local SHA-256. [Reproduction](../../reve/README.md).
