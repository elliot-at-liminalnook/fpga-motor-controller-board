# Interference timing changes the result of an independent stop

**A delayed, interfering transition can defeat the proposed 72 A screen.** With a 1 µs disturbance on the decisive phase, I found 0 overruns at the first bad switching edge and 163 of 384 when the same disturbance started just before detection. The second timing deliberately hits a vulnerable point. It is a challenge to the architecture, not an estimate of failure frequency. Find out whether other switching nodes can produce that pickup, on which channels, at what time and for how long.

## Spend the unused current on stopping time

The [initial search](CREST.md) nearly exhausted the budget. The [second search](FORCED-TEST.md) used the 55.51 A earlier maximum rounded up. Maximize the smaller margin to an early stop and a late peak with the original 32 rad/s bound. This selects 10.2 kΩ and 2.43 kΩ, no added filter, nominal 61.52 A. Its earliest possible comparison is **56.88 A**, latest powered estimate **70.61 A**, spare time **129 ns**. An estimated 325 ns total delay includes the 150 ns sensor, 55 ns comparator and 120 ns override. That estimate is unverified.

The practical cost appeared on the next eight unseen assemblies. Run the compiled M8325s controller at joint speeds ±24 rad/s with 8:1 gearing, 42 V, a [four-part bank](REPLACEMENT.md), 8 A maximum change, quarter correction and 49.9 A request. Retain the full command, including acceleration and braking.

| Winding | Normal trials | Peak | Possible early stops |
|---|---:|---:|---:|
| 9.9 µH | 16 | 55.29 A | 0 |
| 5.445 µH | 16 | 57.54 A | 4 |

The peak comparison finds conflicts. It does not predict which real comparator will fire. All 32 simulated drives finished with their ordinary controller. For the fault experiment force the event even if the preceding motion might have been rejected. At nominal assumptions 336 of 384 injections pass the prior peak screen.

## Challenge every active switching vector

Freeze the bridge in each of six rail combinations, one event per trial, at a different point during a moving push on each device. A functioning independent override can still remove this erroneous command. Continue the three winding currents at imposed speed with the actual shaft harmonics and a stiff supply at the modeled link voltage or 55 V. After gate removal, simulate 2 ms of passive return onto the isolated local capacitor. No continuing connection to the source, switch short, connector arc, loss of detector bias, high-frequency ringing or simultaneous load drop is included.

| Challenge | Over 72 A near 42 V | Over 72 A at 55 V | Largest powered peak |
|---|---:|---:|---:|
| Nominal conditions | 0 / 192 | 0 / 192 | 69.82 A |
| Sensor takes 500 ns | 0 / 192 | 27 / 192 | 72.73 A |
| Twice the assumed noise | 0 / 192 | 0 / 192 | 71.51 A |
| 25% differential inductance during fault | 0 / 192 | 58 / 192 | 73.06 A |
| 200 mV through the entire crossing | 192 / 192 | 192 / 192 | 76.91 A |
| 200 mV for 1 µs at the initial edge | 0 / 192 | 0 / 192 | 69.82 A |
| 200 mV for 1 µs at detection | 53 / 192 | 110 / 192 | 76.91 A |

The long interference row applies the adverse sign at every detector through the crossing. No previous trace clears its early-stop comparison. The last two rows use a single adverse disturbance on the first channel that would respond, allow a different detector to act and restore the ordinary comparison at pulse end. Actual coupling, minimum pulse width, recovery and non-Gaussian noise require measurement. The doubled noise case still violates the general analytical bound even though these cases fit.

## Two numerical checks changed four calls

The [first solution](../../reve/lab/forced.py) integrates each winding analytically, then looks for terminal overdrive on a 5 ns grid. Two of 320 worst cases changed sides of 72 A at 1 ns. A first 70 µs horizon also proved too short for two sustained interference tests. The recorded run extends the search to 250 µs when necessary.

The [second calculation](../../reve/lab/crossing.py) solves for a rotating voltage vector plus decaying initial current, including backwards fifth and eleventh harmonics. It agrees at every rounded cutoff within 0.1 µA. Locating crossings within 10⁻¹⁴ s inside those brackets corrects **four** apparent failures at 25% inductance. The table uses these corrected calls. Numerical precision says nothing about the accuracy of the physical model.

The integrated 55% case changes the winding from startup. The 25% case changes the local slope during the fault and omits subsequent energy comparisons. For the others, the original gridded passive replay reached at most 57.55 V with the 55 V initial condition. For 256 worst cases the finer replay changed that voltage by at most 12 mV. Keep the independent [interruption](SHOCK.md), [rail collapse](SAG.md) and [mechanical support](HOLD.md) holds.

**Next decision.** Use a lower service demand if the actual detector and winding cannot meet both sides. Test saturation, pickup and timing on the intended installed wiring under separately authorized work. Do not silently raise the trip or mask the most vulnerable interval to cure nuisance stops.

[Motion](../../reve/evidence/forced-jobs.csv.gz) · [First calculation](../../reve/evidence/forced-cuts.csv.gz) · [Rechecked events](../../reve/evidence/crossing-roots.csv.gz) · [Regression](../../reve/tests/test_crest.py).
