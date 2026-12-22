# A shorter clamp path earns more than a larger surge diode

**In the 72 A hot short-pulse case, shortening the path from 20 to 2 nH reduced the switch peak from 97 to 78 V.** Replacing the suppressor with a larger one using its published long-pulse slope yielded 101 V. Neither comparison qualifies a part. The biggest gain came from changing the path carrying the current.

## The battery keeps feeding the fault

The charged cable contains 4.70 mJ at 72 A and 1.812 µH. On a controller-side short it remains connected to a live 42 V source while its current decays through a suppressor. A lower clamp voltage lets the current last longer. More energy then reaches the part. The [closed solution](../../reve/lab/spillway.py) integrates each conducting interval, including a second diode joining in. A separate integration over 8,193 current samples agreed within four parts per billion in [360 cases](../../reve/evidence/spillway-leads.csv). This checks the equations under identical assumptions.

| 125 °C comparison at 72 A, 2.05 mΩ | Initial clamp | To half current | To zero | From supply | Absorbed |
|---|---:|---:|---:|---:|---:|
| ST short slope | 72.88 V | 2.25 µs | 4.88 µs | 7.00 mJ | 11.68 mJ |
| ST long slope | 102.02 V | 1.30 µs | 3.38 µs | 4.30 mJ | 8.99 mJ |
| Larger Vishay part, long slope | 82.19 V | 1.82 µs | 4.23 µs | 5.80 mJ | 10.48 mJ |
| Two identical ST parts, long | 83.44 V | 1.78 µs | 4.17 µs | 5.68 mJ | 10.36 mJ |
| Two ST parts at opposite knees, long | 80.35 V | 1.94 µs | 4.73 µs | 6.26 mJ | 10.94 mJ |

At opposite knees one device took 66% of absorbed energy. Actual package paths would further change sharing. With −72 A and a dead source, the [forward rectifier](https://www.st.com/resource/en/datasheet/stps30h100djf.pdf#page=2) model conducts for 166 µs and takes 4.21 mJ. A residual 3 V shortens this to 34 µs and 0.98 mJ. Source location and fault direction belong in every test.

## Pulse shape dominates part choice

[ST table 2](https://www.st.com/resource/en/datasheet/sm30t56ay.pdf#page=3) lists 0.101 Ω at 8/20 µs and 0.468 Ω at 10/1000 µs for the SM30T56CAY. Use those as two hypotheses from 58.8 V, scaled by 1.103 at 125 °C. The first shape comes closer in time to our calculated pulse. Even it takes longer to reach its maximum than the entire calculated event. Its ideal peak is already 5.25 kW. A 95 A interruption at 4.42 µH reaches 48 mJ hot. Neither the rated waveform nor pulse-energy scaling gives a bound on the first nanoseconds.

The [Vishay SM8S48CA](https://www.vishay.com/docs/98229/sm8s10cathrusm8s85ca.pdf#page=2) comparison uses the 25 °C point at 85.3 A and 77.4 V with 58.9 V upper knee. It borrows the temperature factor and separately increases the design slope 50%. Different curves and package inductance could reverse this ranking. Keep the original combined 750 pF load and equal wiring when comparing slopes.

| Hot controller-side interruption, nominal 72 A | ST short | ST long | Two identical, long |
|---|---:|---:|---:|
| 20 nH path, 100 nF at 40 mΩ | 96.98 V | 101.63 V | 100.98 V |
| 2 nH path | 78.05 V | 101.49 V | 86.28 V |
| 20 nH, 220 nF at 250 mΩ | 80.11 V | 98.23 V | 84.93 V |
| 20 nH, 22 nF at 40 mΩ | 101.65 V | 101.68 V | 101.66 V |

These [switch voltages](../../reve/evidence/spillway-options.csv) include parasitic inductance. The 95 A version of every 20 nH starting case exceeded 100 V and took the inductor slightly over 100 A. Any result above 100 V is a failure against the [transistor rating](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf#page=1). The repeated peaks near 101.6 V come from the model entering breakdown. They cannot establish actual survival.

## One disagreement stays even with a finer time step

Of 56 [attempts](../../reve/evidence/spillway-pairs.csv), 52 finished, nine paired comparisons agreed and 30 were single-program runs. Four original-charge attempts failed. At 0.125 ns and 0.5 ns the two programs still differed by about 18 µJ in positive terminal work with the rectifier removed. At the finer step ngspice gave 3.647 mJ, Xyce 3.666 mJ. Their contributions **above 100 V** were 3.577 and 3.595 mJ. The difference resides almost entirely in that unsupported interval. Reject the missing path.

For simultaneous positive terminal voltages and currents up to 100 V, use a comparison curve from 390 A at 30 V to 57 A at 100 V, straight on logarithmic axes. Hold it at 390 A below 30 V and scale by (175 − case temperature)/150. This is a deliberately lower guide to [TI figure 4-10 at 100 µs](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf#page=6) and its [temperature method](https://www.ti.com/lit/an/sluaao2/sluaao2.pdf#page=4). At 125 °C it compares low-voltage pulses with 130 A. A shorter pulse can tolerate a different current. The guide screens credibility without extrapolating a higher rating. It does not convert package current, including displacement current, into silicon temperature. Inspect [the onset](SHOCK.md) before selecting a capacitor.

[Protocol](SPILLWAY-TEST.md) · [Original driver study](ISLAND.md) · [Independent power holds](../../VERIFICATION.md)
