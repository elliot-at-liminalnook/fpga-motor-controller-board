# A cheap position check can catch a convincing wrong map

**Keep independent angle calibration as a shared setup option.** Leave the optical equipment off the controller. Retain two timestamped input channels and the ability to record raw magnetic codes alongside voltages. Two inexpensive light gates and a wheel with deliberately uneven marks could distinguish some magnet errors from weak motor poles. No physical fixture or accuracy was demonstrated.

## The same motor readings can demand different currents

The [passive test](COAST.md) infers torque per ampere from voltage as a motor turns. A voltage record measures the product of speed and magnetic field strength. A shaft encoder that reads faster over just part of a turn can disguise a stronger magnetic field or create one in software.

An [explicit pair of motors](../../reve/evidence/whole-ambiguity.csv) follows that ambiguity. The first has angle θ. The second follows ψ = θ + 0.08 sin(nθ)/n. Its encoder reads the inverse transform. Its flux gradient is the first motor's gradient divided by 1 + 0.08 cos(nθ). Multiplying by the new speed gives the original voltage on all three leads. Full turn boundaries coincide. For n = 6 the largest angle change is 0.764°, and the maximum voltage disagreement is 2.6 × 10⁻¹⁴ in normalized units. Yet the same phase currents give 92.59% to 108.70% of the first motor's torque. This is a constructive limit on what the recordings can identify. It does not establish how often that pair occurs.

An independent fixed interval changes by up to 0.16 |sin(nλ/2)|/n radians between these two descriptions when observed at different angles. A separation λ of 60° hides n = 6 entirely. At 50.3° it reveals up to 0.743° of variation. The [regression](../../reve/tests/test_optical.py) checks this difference, blind geometries and an exact inverse before adding noise.

## Measuring an imperfect mark twice can remove its error

Follow the **same physical edge** as it passes gate A and then gate B. The shaft turns through the angle between gates. Its speed may change. The placement of that edge among other edges does not matter if the two pickups see the same point. The wheel need not be centered if it is rigid and both gates read the same effective radius. At unequal radii a slanted edge or an off-center hub can change the crossing angle.

Let x be a magnetic encoder reading and c(x) the correction. At the two measured crossings the relation is

    c(x_B) − c(x_A) = λ − (x_B − x_A)

The fitted constant per sweep absorbs unknown spacing and constant threshold shifts. A constant encoder zero remains unobservable. Sine and cosine terms of integer order k enter with amplitude 2 |sin(kλ/2)|, explaining the blind spacing. The [selection sweep](../../reve/evidence/optical-placement.csv) maximizes the smallest gain across up to ten orders with ±1.5° mounting uncertainty. The largest worst-case gain for six orders is 0.826 at 50.3°. The main four-order choice, 60°, instead won on held geometry among the four candidate layouts. See [methods and prior work](INDEX-TEST.md) and the [registered stress comparison](OPTICAL-TRIAL.md).

| Selection on the same 24 simulated assemblies | Maps proposed | Bad proposals | 95th percentile of static root mean square error among fitted maps |
|---|---:|---:|---:|
| Assume equal pitch, 24 positions, four orders | 13 | 13 | 0.522° |
| Two gates, 24 positions, 60°, four orders | 24 | 0 | 0.0351° |
| Two gates, 96 positions, 60°, four orders | 24 | 0 | 0.0281° |
| Two gates, 96 positions, 60°, six orders | 0 | 0 | 0.475° |
| Two gates, 96 positions, 50.3°, six orders | 24 | 0 | 0.0314° |

[All 1,080 selection cases](../../reve/evidence/optical-search.csv) reused the same devices across conditions. The printed wheel has 32 mm observation radius, two missing consecutive marks and a 3-pitch index gap. The lab creates unequal spacing with 110 µm standard deviation, 0.0025 rad twofold angular distortion, 230 µm hub shift per axis, 120 µm individual radius error, 0.45° spacing error, 0.030 edge slope, 12 µm differential threshold scatter, 7 µm edge jitter and 7–24 µs gate delays. These are sensitivity assumptions, distinct from the [printing literature](../rev-d/PRINT.md). [Wheel and motion code](../../reve/lab/optical.py) solves the intersection at each actual radius and the crossing time at uneven speed. Capture uses synthetic 168 MHz timestamps and 4 kHz [real frame decoding](ANGLE.md).

Each pose uses separate 2.28-turn sweeps at ±5 and ±11 rad/s for fitting and ±8 rad/s for validation. Raw simulated motion takes about 11.92 s per pose before reversal and mounting time. Offline interpolation uses a centered 3.5 ms window. The solver sees neither true edge numbers nor actual angle, motion, errors or exact spacing. Ground truth separately checks that the open interval between the first two index gaps contains the same physical marks. A good mapping requires ≤0.05° root mean square and ≤0.15° maximum over 4,096 fresh uniform positions after removing constant offset. The test includes quantization. Instantaneous noise is assessed separately.

## Repositioning exposes only some defects

**Both layouts met the geometric target on all 64 new nominal devices.** At 60° the 95th percentile of uncorrected smooth error was 0.302°, corrected quantized error 0.0280° and corrected instantaneous error with read noise 0.0694°. The noise number exceeds the static target. At twenty pole pairs that noise case gives 1.39° electrical root mean square. These scans do not establish moving control performance or instrument uncertainty.

The [1,136 challenges](../../reve/evidence/pickup-cases.csv) compare the initial fitted map with an additional spacing test and relocation of the second gate to roughly 136°. Selected four-order cases follow. Each fault covers 24 of the 64 devices. Counts describe maps, independent of whether a correctly detected defect also allowed a usable first fit.

| Change | Bad proposals initially | After both checks | Consequence |
|---|---:|---:|---|
| Repeatable 100 µm ripple at B only | 24 | 0 | All refused after moving B |
| Same ripple at both heads | 0 | 0 | The common edge error cancels |
| 0.54° order-six encoder error | 24 | 0 | Second spacing exposed the blind order. The six-order layout corrected all 24 |
| Extra 1.2 mm radius mismatch plus repeating edge tilt | 24 | 0 | Need similar viewing radii |
| 0.03 rad shift in one holdout pass | 0 | 0 | Stable-spacing rule rejected all 24 usable initial maps |
| Loose assembly and rougher edges | 7 | 7 | Two positions still leave bad fits or geometry |
| Error fixed to shaft phase rather than an individual edge | 24 | 24 | Both optical geometries agree on a wrong reference |
| Cyclic distortion in the connection to the reference wheel | 24 | 24 | A flexible or geared connection invalidates the independent angle |
| Additional 1 mm axial wobble | 24 | 24 | Computed slot interference. A fit cannot certify clearance |

Missing marks and corrupted packets both prevented all 24 fits. A deliberately mistimed second channel by one nominal pitch during one sweep left one fit, which was refused. The detector did not encounter an incorrectly paired accepted interval. The axial challenge intentionally still generates edges even where the plate would foul. This is a missing mechanical check exposed in software, with no simulated rubbing force. Changing encoder zero by 0.16 rad before moving B still admitted 15/24. Recovering the shape never suffices to preserve alignment after mounting work.

## A pair of sensors costs about $3 before integration

[Vishay TCST2300, pp. 1–3](https://www.vishay.com/docs/81147/tcst2103.pdf#page=2) has a 3.1 mm gap, 0.25 mm aperture and typical 0.2 mm travel between 10% and 90% output. If linear, the modeled 12 µm standard deviation corresponds to 4.8 percentage points of full light. A 10 µs timing shift at 11 rad/s moves 3.52 µm along the wheel. At 96 pitches the nominal width of half a pitch is 1.047 mm. The script screens a minimum 0.25 mm residual and thickness plus twice peak wobble below 3.1 mm. It does not check housing clearance.

The specified collector current at 20 mA emitter and 5 V collector bias is 0.25 mA minimum and 0.5 mA typical. Published 10 µs on and 8 µs off times use 2 mA collector current. Saturation, ambient light, opacity at 950 nm, threshold noise and actual switch delays need separate evidence. [DigiKey](https://www.digikey.com/en/products/detail/vishay-semiconductor-opto-division/TCST2300/1681172) indexed $1.54 for one and $1.292 at ten, [Mouser](https://www.mouser.com/en/ProductDetail/Vishay-Semiconductors/TCST2300?qs=%2Fjqivxn91cfG9h%2Fy7%252BSCVg%3D%3D) $1.36 and $1.13. These are cached US observations on December 21, with no confirmed live stock. The pair excludes capture inputs, amplification, plate, fixture, coupling, alignment check and labor. [Source register](../../reve/reference/indexing.tsv).

Only consider the option when independent timing, clearance and shaft attachment can be verified. A motor with no accessible rigid shaft end, a captive gear train, uncertain indexing or no supported free rotation remains unqualified by this procedure. A future authorized comparison against a separately characterized rotary reference should deliberately vary angle, radius, illumination and hub attachment. Keep verification of physical direction separate.
