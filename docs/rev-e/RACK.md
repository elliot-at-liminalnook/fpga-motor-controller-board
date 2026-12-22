# A strip that moves with the joint exposed 160 paired freezes

**A separate observation can catch a convincing lie.** With the [main position readings frozen](LAND-CHECK.md), the simulated leg kept moving and the command checker correctly accepted the wrong response. An optical strip on the joint warned before **156 of 156** large hidden rotations and **128 of 128** freeze-related overtravels. The same test missed two overtravels with correct feedback at 1.5 m/s. Motion agreement alone cannot enforce a safe approach speed.

[Registered test](RACK-TEST.md) · [Selection](../../reve/evidence/rack-summary.csv) · [Confirmation](../../reve/evidence/rack_fresh-times.csv) · [All comparisons](../../reve/evidence/rack_fresh-cases.csv.gz) · [Selected traces](../../reve/evidence/rack_fresh-signals.csv.gz) · [Run record](../../reve/evidence/rack_fresh.json)

## Compare distances instead of absolute positions

Two beams see a repeating strip, with one beam shifted a quarter of the pattern plus any whole periods needed for spacing. Crossing the four successive boundaries changes one bit at a time. Their order gives the direction. The selector picked **250 µm per transition**, a 1 mm repeating pattern with 0.5 mm openings. A separate count at the 14-bit motor encoder corresponds to about 4.474 µm on the 12:1, 140 mm lever. Neither device needs to tell the other where zero lies.

The [integer comparison](../../reve/controller/rack.h) runs on pairs of words at 20 kHz. Either direction of motion can cause an alert. Over **any** recent interval, allow one optical count plus 240 µm and about 3% of the total distance reported by the shaft, including reversals. The checker needs only two running discrepancy sums. Subtract each interval's allowed error from both sums and discard negative totals. This preserves the worst starting point. Reject a jump across two optical states, a shaft jump of more than 96 counts, invalid inputs or time discontinuities. The program latches the first fault. This bounded 400 ms experiment has no automatic reset.

An [independent calculation](../../reve/lab/rack.py) unwraps every angle and computes the extremes of integrated displacement differences at all start times. The programs agreed through the first alarm. The checker uses the last received magnetic word with its configured direction and a separate delayed two-bit stream. Only the simulator sees true displacement.

## Motion after the freeze sets the time available

Sixteen selection devices supplied 112 trajectories for 32 choices of pattern and tolerance. None of the 32 confirmation devices influenced the choice. Their 224 trajectories include 32 ordinary approaches, 32 fast approaches and 160 simultaneous freezes. The sensor model adds two stored samples plus 10–50 µs latency, ±0.5% pattern stretch, ±45 µm beam offset and ±30 µm edge error. This is a tolerance experiment. We have no measurements of manufacturing yield.

| Both primary reports freeze at | Time to vote plus 50 µs, min–max | Warned before quarter turn | Warned before 65 mm |
|---:|---:|---:|---:|
| 15 ms | 0.75–3.40 ms | 32/32 | 32/32 |
| 22 ms | 0.35–0.95 ms | 32/32 | 32/32 |
| 32 ms | 0.30–0.65 ms | 32/32 | 32/32 |
| 58 ms | 0.40–0.90 ms | 32/32 | 32/32 |
| 120 ms | 2.00–18.70 ms | 28/28 | No crossings |

There were no false or premature warnings on these 224 trajectories. Four late freezes moved less than a quarter electrical turn but were still detected. The smallest lead after a nominal extra 50 µs was 450 µs before a quarter turn and 30.6 ms before a travel crossing caused by frozen sensors. Here 20 pole pairs make 4.5° of motor movement equal 90° electrically. The threshold counts movement since the fault. Existing angle error and load dynamics can cause trouble sooner.

A single 2 mm marker checked against a compression reading under 0.8 mm got **0/156** in time for the rotation criterion and 32/128 before the associated travel limit. At the other extreme, fast devices 13470 and 13483 ran out of travel with the sensors still telling the truth. The [all-cause table](../../reve/evidence/rack_fresh-summary.csv) therefore reports 128/130 for the two beams.

## An installation error can reverse the apparent direction

| Controlled change, same 224 trajectories | Early or false alarms | Timely rotation warnings | Timely travel warnings, all causes |
|---|---:|---:|---:|
| Nominal ranges | 0 | 156/156 | 128/130 |
| One beam shifted 190 µm | 155 | 69/156 | 69/130 |
| Device latency 400 µs | 11 | 154/156 | 128/130 |
| Freeze the strip too | 0 | 0/156 | 0/130 |

The first attempt rejected a misaligned target because its transitions crossed. The revised experiment generated each beam separately. It exactly recovered the original ordering where valid. With 190 µm displacement one modeled spacing fell to −0.098 µm, and 131 trajectories skipped a state. Nine healthy controls tripped under the delay alone. The −1,000,000 in the summary represents missing lead time on failed trials. It serves only as a sorting penalty.

## The installed cost and independent signal path remain open

The [Vishay TCST2300 drawing and specifications, pp. 1–3](https://www.vishay.com/docs/81147/tcst2103.pdf#page=2) give a 0.25 mm aperture, 3.1 mm slot and typical 0.2 mm transition. The two beams have separate thresholds, but the open-loop simulation assumes a crisp transition at each computed location. The smallest nominal spacing was 0.152 mm. Test optical contrast, delay, alignment, mounting stiffness, direction and missing edges before relying on a signal. The 10/8 µs switching examples use a different collector current from the stated illuminated-current test.

The [component snapshot](OPTICAL.md) puts two sensors at $2.72–$3.08 at single quantities. It excludes the carrier, mask, wiring, conditioning, installation, independent capture, calibration and environmental protection. This is a mechanism-specific option. Backlash and changing lever geometry could invalidate the fixed conversion. A separate signal must also have independent power, capture and withdrawal. The [interruption study](RACK-STOP-TEST.md) checks what a timed withdrawal would ask of the mechanics.
