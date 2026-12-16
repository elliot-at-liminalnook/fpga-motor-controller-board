# Doubling the spring length made 0.025 gram-force repeatable in a dry model

**Try a separate low-force probe for the smallest touches.** With a rounded, non-sticking surface and a fixed upright support, 48 of 48 simulations reached 0.025 gram-force (gf) from air. The original spring passed ten. The longer spring cannot supply the full grip range. It also makes the probe more sensitive to turning, acceleration and vibration.

## An extra 9.5 mm of steel changes the measurement

The [two steel leaves](FOIL.md) resist movement in proportion to the inverse cube of their free length. Doubling their length from 9.5 to 19 mm lowers nominal stiffness from 60.2 to 7.53 N/m. A 0.025 gf load now moves the optical shades by about **33 µm** instead of 4 µm. Independent shifts of up to 5 µm at each sensor are much less important. The instrument uses two calibrated optical pairs to reject tilt. We assume no beneficial correlation between their drifts.

The [1,152 simulations](../../../revc/force/evidence/span.csv) used fresh seed 1178031. Each row repeats the touch with the same 48 devices, rounded interfaces and initial gaps of 40–159 µm. Each arm is stationary. The [thin layer](FILM.md) has a curved contact in all cases. We used a 1.6 mm/s speed cap and adjusted the controller to the nominal spring rate. Gravity and restoring forces balance at the initial upright position. The longer leaves add moving mass and reduce resistance to twisting. We included both effects and repeated the free guide calibration.

| Nominal length | Last calibration load | 0.025 gf complete | 0.05 gf complete | 0.10 gf complete | Median entry at 0.025 gf |
|---|---:|---:|---:|---:|---:|
| 9.50 mm | 1.60 gf | 10/48 | 32/48 | 46/48 | 706 ms |
| 15.08 mm | 0.40 gf | 46/48 | 48/48 | 48/48 | 159 ms |
| 19.00 mm | 0.20 gf | **48/48** | 48/48 | 48/48 | **97 ms** |

These are [completed trials](../../../revc/force/evidence/span_summary.csv). Entry times use only runs that settled. The 0.025 gf command lasted 1.25 s. The other two lasted 750 ms. We required actual pressure within ±25% at every mechanical step in the final 80 ms, an earlier peak at most 1.5 times the request, no premature declaration, no use above the top optical reference before opening, no protection trip and a clean release. Each optical unit uses nine evenly spaced labelled loads through its own range. Individual absolute weight uncertainty remains 1–5 mg across instruments. Negative noise around zero can still fall below the lowest reference.

## Keep the last calibration point distinct from the usable range

The 19 mm leaves gave rates of 6.57–9.03 N/m. The equivalent static load at the independent displacement threshold of 285 µm is 0.191–0.262 gf. Five devices would reach that position before 0.2 gf. The reference calibration is a separate fixture calculation. It does not issue a drive command or establish permission to press to the final reference. Retain **0.10 gf as the top of this demonstrated comparison**. A powered grip needs another load path.

The worst 0.025 gf peak was 0.0297 gf. The 95th percentile of each device’s maximum final error was 0.00428 gf. The median ripple from trough to crest was 0.00063 gf. The typical time from contact to declaration was 9.1 ms. Moving the point from one side to the other during the press still gave 48/48. One sensor close to centre in place of two gave 47/48. Cutting the assumed suspension damping to one quarter still passed 48/48. The softer motion has a free oscillation period of 19–23 ms.

At 0.010 gf we achieved 38/48 and at 0.005 gf only 18/48. All 48 readouts indicated a good final hold for both loads. Reducing the reference mass errors tenfold gave 38 and 16 successes. Buying a finer calibration weight alone would leave most failures intact.

## The smaller winding kept its reach

We substituted the [paired D63 winding](WINDING.md) with nominal position compensation. The 48 near contacts passed at all three targets. At 0.025 gf the median winding loss during the final 80 ms rose from 130 to 146 mW.

Extending the software travel allowance from 0.50 to 1.55 mm and the request to 1.50 s allowed initial gaps of 0.153–1.145 mm. All 48 compact-coil trials passed at 0.025 gf. The worst peak was 0.0299 gf. Median travel plus settling rose to 413 ms, but only 12 ms of that typically followed physical contact. The median steady current was 197 mA and winding loss 238 mW. One case dissipated 512 mW in the winding. The return spring accounts for most of this effort. Check heating, source interruption and [magnetic interaction](STRAY.md) on the actual mechanism before using these numbers for an installed design.

## Merely turning the finger can look like contact

The 74–93 mg moving face is heavier than the 25 mg mass whose weight we are trying to apply. Gravity alone deflects the upright spring by 87–133 µm. The predicted full turn exceeded the prior model’s 100 µm rest-offset range on some devices. We kept that limit and studied a smaller pose change.

A reduction by 35% in the axial gravity component, with compensation for both masses, passed **42/48**. We assumed errors up to 0.01 times standard gravity in the projection, 5% in carriage mass and 10% in face mass. All six misses declared contact early. The worst declaration preceded touch by 124 ms. The declaration does not authorize extra force in this algorithm. A host that treated it as proof of support could still unload the other fingers too soon.

The controller ran locally in compiled simulation code. The tool drive used a quantized voltage model. The [coupled arm](ON_ARM.md), independent [source interruption](ISOLATION.md) and current limit tests have different actuators or feedback. This result establishes a candidate test condition. It leaves the [adhesion and local stress](TACK.md), changing pose, material hysteresis, surface motion, stability under disturbance and fault limits open.
