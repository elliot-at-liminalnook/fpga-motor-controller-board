# Adversarial testing and observability (Investigator 7)

**Status: in progress (started 16:28 EST, 2026-12-16; last update 17:30).**
Every number is labelled: *calc* (hand calculation), *sim* (simulation in the
frozen single-finger C++ bench), *pub* (published measurement or datasheet,
cited), *price* (source price, cited). There is no physical measurement of any
design here. Code: `revc/force/affordable/team/adversary/`. Raw outputs:
`revc/out/affordable/team/adversary/` (`summary.jsonl` has one line per run).

## Headline

**No cheap design in the frozen bench is yet a protocol 90% match, and the
binding gap is the controller on relaxing objects, not the motor's price.**
On 96 unseen transfer devices (all families resolved), the best cheap
configuration I found, an N20 10:1 gearmotor with a 10:1 printed capstan,
motor-shaft encoder, dither, and a small bridge load cell with a free-air
tare (about $160 installed by `econ`'s allowances), retains 93.9% of the
reference's successes (95% interval 91.7–96.1%, resampling whole devices)
but only **66% of One gram** (the ±1 gf adjustment at 4.5 N), below the
protocol's 75% family floor. The GM2804 bench finger that started this study
does worse: 92.2% [89.8, 94.6], One gram 58%. Its 95.8% on 8 development
devices was small-sample luck. Both lose One gram on every relaxing
"delayed" object, where the reference succeeds with the same sensor signals;
a retune of the force-correction rate does not fix it without exceeding the
2 gf ripple limit (all sim).

**The motor hardly matters once a good tip force sensor closes the loop; the
sensor and its calibration decide everything.** GM2804 outcomes did not
change for a hot motor, mis-calibrated motor constants, or the reference
population's friction spread (sim, 48 of 48 outcomes identical). Realistic
sensor errors remove whole families: zero offset above 0.5 gram-force (gf),
gain error of 2–3%, hysteresis of ±0.4–0.5 gf, creep of 1% (sim, matching
hand calculations). Without a force sensor, motor current and encoder cannot
separate states whose contact force differs by 9–16 gf (sim twin and calc),
far beyond the 0.5 gf touch tolerance.

What this means for the price question:

1. **Minimum force sensor** (sim thresholds on the bench): gain error ≤1.5%
   after a per-unit station step, hysteresis ≤±0.3 gf, creep ≤0.3% of
   load, zero removed by a free-air tare before each approach (free; removes
   even a 10 gf offset), noise up to 3× the bench and latency up to 5 ms are
   harmless. A Phidgets-class 780 g bridge cell meets it on paper (390 mg
   maximum hysteresis, pub) with about 1.5× margin. An FSR cannot (0.2 N
   lower sensing limit, ±6% part-to-part, pub). Magnetic skins miss by 8–30×
   as force sensors.
2. **Joint-torque sensing (motor current, cable tension, hinge flexure,
   spring deflection) cannot replace a tip cell**: contact location along
   the finger is unobservable to it, and a 1 mm shift is a 2.9% gain error
   that removes One gram, Hold, Squeeze and Track (sim). A location estimate
   within 0.5 mm repairs it in simulation; published skins report about
   1–4 mm.
3. **Hall-on-spring sensors** work in the bench only with magnet temperature
   compensation: uncompensated, 10 K costs 3 points and 20 K collapses four
   families (sim). Two MLX90393 Hall sensors instead of the load cell cost
   Squeeze 70.7% on the N20 design (sim).
4. **Geared designs need maintenance**: friction ×1.5 from wear drops One
   gram 68% → 12%; re-identifying friction on the robot and re-sizing the
   dither restores it fully (sim). The geared One-gram results also depend
   on unmeasured gear presliding (`simaudit`, `motors`).
5. **Dither** (FIT0483, shaped controller): 4 of 5 on hand-picked
   development devices, 4 of 9 on unseen devices (sim).
6. **Speed cliff**: the cheap controller's 9 mm/s near-contact cap makes
   Fragile fail just outside the protocol gap range (pass at 1.7 mm, fail at
   2.0 mm; 0 of 8 at 3.5 mm while the reference passes 8 of 8; sim).
7. **Interface hazard**: the final evaluator hands candidates the full
   `Case` with hidden truth. `honesty.py` is a tested tripwire for that.

## Observability summary: ambiguities and the cheapest measurement that resolves each

"Shown" means demonstrated in the bench; "calc" means argued by calculation
only.

| Physically distinct states the sensors cannot separate | Size of the hidden force difference | Cheapest resolving measurement or change | Evidence |
|---|---|---|---|
| Sensorless: same current, friction stuck at either edge of its band | 2·Fc = 16 gf (GM2804); 12.5 gf realised in lumped model | Any tip force sensor | calc + independent model; `sensing`, `learn` 16–19 gf and 0.094 N RMS |
| Sensorless: hot motor (kt −7%) vs cold motor, same current and encoder | 8.6–10.3 gf at 1 N (≈7–9% of load) | Tip force sensor; winding thermometer reduces but magnet lags | **shown** (twin A) |
| Force-sensor zero error vs true force change, in contact | any size up to ≈3–8 gf hidden from motor signals | Free-air tare before each approach (no hardware) | **shown**: tare removes 10 gf |
| Force-sensor gain error vs true force | 1 N·Δβ (2–3% fails) | Station step against a reference (gain only); self-test push vs motor model catches swapped files (`calib`) | **shown** gain sweep; `calib` 92.1% with station gain |
| Contact location along the finger vs force magnitude (joint-torque sensing) | 2.9% of force per mm | Location-insensitive tip cell, or location estimate within 0.5 mm | **shown** (Attack 8) |
| Sensor creep/hysteresis vs real force relaxation of the object | creep fraction × prior load (1% × 4 N = 4 gf) | Elastic (metal) sensing element: creep < 0.3%, hysteresis < ±0.3 gf | **shown** sweep; FSR fails by pub spec |
| Magnet temperature vs force (Hall on spring) | 0.12%/K of force | On-chip thermometer + per-unit tempco, or two-axis field ratio | **shown** as gain drift; fix calc only |
| Gear wear vs nominal friction (geared + dither) | One gram 68% → 12% | Free-air friction re-identification on the robot + dither re-size | **shown** (wear repair restores 93.5%) |
| Object relaxation (delayed) vs controller drift | 0.31–0.52 gf step error | Not a sensing gap: the reference resolves it with the same signals; a controller change is needed | **shown** (Attack 0) |

## Terms

- **Retention**: per protocol, the fraction of the reference's successful
  cases that the alternative also completes, averaged over families.
- **gf (gram-force)**: 0.00980665 N. Touch asks for 1 gf ± 0.5 gf.
- **Tare**: reading the force sensor while the finger is known to be clear of
  any object, and subtracting that reading afterwards.
- **Hysteresis**: the sensor reads differently at the same force depending on
  whether force was rising or falling.
- **Creep**: the sensor reading keeps changing under a constant force.
- **Observability twin**: two physically different states (different true
  contact force) whose available sensor signals agree within noise. If such a
  pair exists, no estimator, learned or not, can tell them apart.

## Attack 0: 48 unseen devices resolve One gram, and it fails

Chunks of 16 transfer devices (indices withheld), combined with
`combine.py`; bootstrap resamples whole devices (2000 draws). Sim.

| Design | Reference successes (1,2,3,4,5,10) | Design successes | Retention [95% CI] | One gram | Squeeze |
|---|---|---|---:|---:|---:|
| GM2804 mode 4, bench sensor | 48, 48, 25, 48, 41, 48 | 48, 48, 20, 48, 38, 48 | 91.5% [87.9, 94.9] | **56%** | 92.7% |
| GM2804 mode 4, Phidgets-like sensor + tare | same | 48, 48, 19, 48, 39, 48 | 91.2% [87.7, 94.6] | **52%** | 95.1% |

The design has 20 One-gram successes in total but only 14 coincide with the
reference's 25; protocol retention counts the 14. Under the protocol this is
not a 90% match: One gram is below 75% on a resolved family and the mean's
lower bound is below 90%.

**Where One gram is lost (11 cases):** all 6 "delayed" objects (cheap step
error 0.31–0.52 gf against the 0.25 gf limit; reference 0.01–0.03 gf;
absolute error fine; ripple 0.8–2.1 gf); wu_a and wu_b (invalid: travel or
trip); hard and thin (ripple above 2 gf); index (0.273 gf, marginal).
Development device 2 is "delayed" and shows the same split; a regression
test pins it. GM2804 is direct drive, so the cause is the mode-4 force law
on a relaxing surface, not gear friction.

**A quick retune does not close it (sim, 4 train-population "delayed"
devices, One gram only):** force-correction rate omega 78 (base) / 120 / 160
/ 220 per second gives 0 / 1 / 1 / 2 passes; median step error falls from
0.38 to 0.19 gf but ripple rises to 2.1–2.5 gf on the failures (limit 2 gf).
omega 50, a faster rate_hz or a higher filter corner do nothing. The
reference controller handles these objects; the gap belongs to `control`.

*Is the ripple from cogging or sensor noise?* No (sim, same 4 devices):
cogging off 0 of 4; cogging off with omega 220, 1 of 4; sensor noise off
with omega 220, 2 of 4; both off with omega 220, 2 of 4, ripple still
2.6–2.9 gf on the failures; omega 300 goes unstable on one device (27 gf).
The trade between step tracking and ripple on a relaxing surface is in the
mode-4 law itself.

**Assembled cheaper designs on the same 48 devices (sim).** The drive
"n20_10x10" is the `motors` model of an N20 10:1 gearmotor driving a 10:1
printed capstan with an MT6701 encoder on the motor shaft, rigid stick (no
presliding inherited from the reference gear), dither 3 N chosen by
`motors` on the tune population. It approximates `econ`'s n20_capstan
designs (about $160 full boundary; econ 17:01).

| Design | Successes (1,2,3,4,5,10) | Retention [95% CI] | Below 75% |
|---|---|---:|---|
| N20 capstan, bench bridge | 48, 48, 24, 48, 38, 48 | 93.5% [89.9, 96.7] | One gram 68% |
| **N20 capstan, Phidgets-like cell + tare** | 48, 48, 24, 48, 39, 48 | **93.9% [90.4, 97.1]** | One gram 68% |
| N20 capstan, two MLX90393 Hall (sensing rig) + tare | 48, 47, 24, 48, 29, 48 | 89.4% [85.7, 92.9] | One gram 68%, Squeeze 70.7% |
| N20 capstan + cell, **96 devices** (ref 96, 96, 50, 96, 81, 96) | 96, 96, 48, 96, 79, 96 | **93.9% [91.7, 96.1]** | One gram 66% |
| GM2804 bench finger, **96 devices** | 96, 96, 42, 96, 77, 96 | 92.2% [89.8, 94.6] | One gram 58% |
| N20 capstan + cell, unit friction spread (dry ×0.79–1.28 etc.), nameplate constants | 48, 48, 24, 48, 39, 48 | 93.9% [90.4, 97.1] | One gram 68% |
| N20 capstan + cell, friction ×1.5 (wear), old constants | 48, 48, 3, 48, 38, 48 | 84.1% [81.7, 86.8] | One gram 12% |
| Same wear, friction re-identified and dither ×1.5 | 48, 47, 24, 48, 39, 48 | 93.5% [90.0, 96.8] | One gram 68% |

The N20 capstan with a small load cell is the best cheap configuration I
found: its mean and lower bound exceed 90%, and it fails only the One-gram
floor, on the same relaxing objects as GM2804. It needs scheduled friction
re-identification and dither re-sizing as the gear wears. Not modelled:
the reference cable and face it still uses, the Hall spring's travel,
temperature, contact location, the cell's overload, families 6–9.

**Output-hinge friction, the reference's hidden advantage (sim, 48
transfer devices).** The bench gives every design a frictionless output
hinge (`mech` 17:01). With 4 mN of Coulomb friction at the pad on the
candidate only (about what loaded ball bearings give, `mech` calc) the N20
capstan design keeps 93.2% (Fragile 46 of 48); at 14 mN 91.2% with One gram
52%. With the same 4 mN on **both** sides, the reference's One-gram
successes fall from 25 to 14 (now unresolved) while the candidate still
completes 24; protocol retention reads 89.0% [84.3, 93.8] with One gram 43%
only because the two success sets differ. The dither that the cheap design
needs for its gears also dissolves the hinge dead band. Retention
conditioned on the reference's successes cannot show a candidate doing
better in absolute terms; report unconditioned success too (PROTOCOL.md
already asks for it).

**The N20-class geared design without a capstan (sim, same 48 devices):**
HPCB (Pololu N20-size) mode 4 with dither: 88.9% [84.3, 93.0], One gram 52%,
Squeeze 85.4%, Fragile 95.8%.

**Wear (sim, 8 development devices; plant Coulomb and load friction ×K,
controller unchanged).** HPCB + dither: ×1.5 gives One gram 2 of 4 and Track
7 of 8 (89.6%); ×2 gives One gram 0 and Track 0 (66.7%). Re-identifying the
friction constants after wear restores Track to 8 of 8 but One gram stays at
2 of 4, because the dither amplitude was sized to the new-gear friction
band. GM2804 ×2: One gram 2 of 4. Calc: friction growth is observable on the
robot (current at constant free-air speed), so re-identification needs no
station, but it must be scheduled and the dither re-sized; its time belongs
in the maintenance price.

## Attack 1: the cheap-motor bench result (gm28, mode 4)

What the bench actually varies. `prototype.configuration()` overrides every
motor field of the device (`dry`, `viscous`, `kt`, `r`, `per_load`, `sliding`,
`stribeck`, `inertia`) with nameplate constants and gives the controller those
same constants (`coulomb = dry`, `drag = viscous`). All cheap devices therefore
have an identical, perfectly known motor. Only the object, gap, cable and face
vary. The sensor keeps zero offset 0, gain 1, no hysteresis, no creep and
0.00104 N noise per 4 kHz sample.

| Challenge (sim, 8 development devices, families 1,2,3,4,5,10) | Successes per family | Retention |
|---|---|---:|
| Reference ($805.02) | 8, 8, 4, 8, 6, 8 | — |
| Cheap baseline (reproduced) | 8, 8, 4, 8, 6, 8 | 95.8% |
| Motor spread: plant friction, kt, R, inertia scaled by each device's ratio to the reference population mean (dry ×0.79–1.28, viscous ×0.14–1.46); law nominal | 8, 8, 4, 8, 6, 8 | unchanged |
| Same spread, law given each unit's true constants (ideal calibration station) | 8, 8, 4, 8, 6, 8 | unchanged |
| Hot motor: R ×1.30, kt ×0.93, law nominal | 8, 8, 4, 8, 6, 8 | unchanged |
| **Transfer population, 16 unseen devices** (reference: 16,16,9,16,14,16) | 16, 16, 7, 16, 12, 16 | **92.1%**; One gram 66.7%, Squeeze 85.7% |

*Hot-motor numbers*: copper resistance rises about 0.39%/K, so +30% R is about
76 K of winding temperature rise (calc, standard copper coefficient); a
sintered NdFeB magnet loses 0.08–0.12%/K of remanence (pub,
[Arnold Magnetics catalogue](https://www.arnoldmagnetics.com/wp-content/uploads/2017/10/Catalog-151021.pdf),
[e-magnets UK](https://e-magnetsuk.com/?p=16120)), so -7% kt is a plausible
76 K figure. The GM2804's own magnet grade is unverified.

*Why the motor does not matter (calc):* the outer loop integrates force error
measured at the tip. At steady state the integral absorbs any constant error in
kt, friction or resistance; only transients see them. Independent sweeps by
`motors` (16:40) and `mech` agree: friction up to 9 N contact-referred still
passes families 1,2,4,5,10 because the force is sensed after the gearbox.

*Does not cover*: families 6-9; time-varying friction within a trial; real
sensor mounting; 16 transfer devices is far below the 128 the protocol needs.

## Attack 2: sensor impairments a cheap force sensor would add

One rig field at a time on the cheap profile, 8 development devices. Baseline
successes are 8, 8, 4, 8, 6, 8 (families 1, 2, 3, 4, 5, 10).

| Impairment (sim) | 1 Touch | 2 Fragile | 3 One gram | 4 Hold | 5 Squeeze | 10 Track | Hand calc |
|---|---:|---:|---:|---:|---:|---:|---|
| zero +0.3 gf | 8 | 8 | 4 | 8 | 6 | 8 | true force off by 0.3 gf < 0.5 gf limit |
| zero +0.6 gf | **0** | 8 | 3 | 8 | **0** | 8 | 0.6 gf > 0.5 gf limit |
| zero −0.6 gf | **0** | 8 | 4 | 8 | **0** | 8 | same |
| zero +2 gf | 0 | **0** | 4 | 5 | 0 | 8 | 0.0196 N vs 0.01 N fragile limit |
| zero +10 gf | 0 | 0 | 4 | **0** | 0 | **0** | |
| zero +0.6 gf, **then 60 ms free-air tare** | 8 | 8 | 4 | 8 | 6 | 8 | tare removes offset |
| zero +10 gf, **then tare** | 8 | 8 | 4 | 8 | 6 | 8 | |
| gain 0.99 | 8 | 8 | 4 | 8 | 6 | 8 | 1 N: 0.010 N mean error |
| gain 1.01 / 1.015 | 8 / 8 | 8 / 8 | 3 / 4 | 8 / 8 | 6 / 5 | 8 / 8 | |
| gain 0.98 | 8 | 8 | 4 | **3** | **2** | 7 | 1 N·(1/0.98−1) = 0.0204 N > 0.02 N |
| gain 1.03 | 8 | 8 | **0** | **0** | **0** | **0** | −0.029 N at 1 N; −0.131 N at 4.5 N |
| gain 1.10 | 8 | 5 | 0 | 0 | 0 | 0 | |
| noise ×3 (0.0031 N per sample) | 8 | 8 | 3 | 8 | 6 | 8 | |
| noise ×10 | 7 | 8 | 2 | 8 | 4 | 8 | |
| noise ×30 | 2 | 5 | 0 | 8 | 1 | 8 | |
| hysteresis ±0.2 gf (memory 0.002) | 8 | 8 | 3 | 8 | 6 | 8 | band = memory N |
| hysteresis ±0.5 gf (0.005) | 8 | 8 | 3 | 8 | **0** | 8 | gentle hold after 4 N off by 0.5 gf = limit |
| hysteresis ±1 gf (0.01) | 8 | 5 | 3 | 8 | 0 | 8 | |
| hysteresis ±3 gf (0.03) | 8 | 0 | 0 | 0 | 0 | 8 | |
| creep 0.1% / 0.3% (τ 0.35 s) | 8 / 8 | 8 / 8 | 3 / 3 | 8 / 8 | 6 / 6 | 8 / 8 | |
| creep 1% | 8 | 8 | **0** | 8 | **0** | 8 | ≈1% of 4 N = 4 gf after squeeze |
| creep 3% / 10% | 8 | 8 | 0 | 8 | 0 | 8 | |
| latency 1 ms / 5 ms | 8 | 8 | 3 | 8 | 6 | 8 | |
| nonlinearity 0.02 / 0.1 N at full scale | 8 | 8 | 4 / 3 | 8 | 6 | 8 | |

**Take-away.** Converter speed, latency and moderate noise are cheap to meet
(the `sensing` investigator independently found output rates down to 400 Hz
cost nothing). Offset is free to fix with a tare. Gain, hysteresis and creep
are the expensive specifications: they need a strain-gauge-class or similarly
elastic, low-loss sensing element and a calibration station that applies known
loads. They are exactly what cheap polymer sensors lack.

**Published check against cheap sensors.** The Interlink FSR 400 product page
specifies "Force Sensing from 0.2 N to 20 N", "Force Repeatability Part to Part
±6% (single batch)" and "Long Term Drift at 1kg for 35 days < 5% log10(time)"
(pub, [Interlink, read 2026-12-16](https://www.interlinkelectronics.com/fsr-400-series)).
Older FSR 400 datasheets list about +10% hysteresis (pub, via search; revision
not confirmed). Calc: the touch target 0.0098 N is 20× below its sensing
range; ±6% gain spread is 4× the 1.5% requirement unless individually
calibrated; 10% hysteresis at 4 N is 40 gf against a 0.2 gf requirement.
**An FSR cannot be the force sensor for families 1-5 or 10.** It may still
serve as a contact switch or slip cue.

*Does not cover*: combined impairments; temperature drift of offset during a
trial (the tare assumes the offset is constant for one approach); sensors
whose creep has a time constant other than the bench's fixed 0.35 s.

## Attack 3: sensorless force is unobservable (observability twins)

**Twin A (sim, frozen bench, Hold at 1 N).** Device X: cold motor, perfect
sensor. Device X′: the same device with a hot motor (R ×1.3, kt ×0.93, hidden
from the controller), a sensor zero error chosen so that the mean phase
current matches X, and the object gap moved so the motor encoder plateau
matches X. Result on 4 development devices:

| Material | true force difference | mean current difference | current ripple (sd) | encoder difference | gap shift |
|---|---:|---:|---:|---:|---:|
| wu_a | 8.96 gf | 0.016 mA | 15.0 mA | 0.006 µm | 172 µm |
| wu_b | 10.31 gf | 0.018 mA | 17.3 mA | 0.009 µm | 164 µm |
| delayed | 10.16 gf | 0.078 mA | 15.9 mA | 0.004 µm | 136 µm |
| index | 8.56 gf | 0.029 mA | 15.7 mA | 0.012 µm | 123 µm |

One encoder count is 1.46 µm at the tip. So the motor-side signals of the two
states are identical within resolution and noise while the true contact force
differs by 8.6–10.3 gf. Calc: equal current with kt 7% lower gives
ΔF = 0.07 · k_i · i_mean = 0.07 × 11.32 N/A × 94.3 mA = 7.6 gf for wu_a; the
simulation gives 8.96 gf, 18% more. Diagnosis (sim, device 0, all at
1 N true force): kt ×0.93 alone raises the mean current by 7.95% (calc
1/0.93 − 1 = 7.53%); R ×1.3 alone adds 0.51%; both together 8.56%. So
about half the gap is the hot winding resistance acting through the current
loop, and 0.4 points remain unexplained. The test tolerance is 30%.

*Meaning.* A hot-motor-vs-cold-motor ambiguity of about 7% of the load is
invisible to current and encoder. A sensorless finger at 1 N has at least
±7 gf error from temperature alone (Hold allows ±2 gf mean); at 4 N it is
±28 gf (Squeeze allows ±8 gf). Measuring winding temperature or resistance
would reduce it, but the magnet temperature is what changes kt, and it lags
the winding.

The same construction with a ±5 gf sensor zero error and no temperature change
matched the encoder exactly but left a 3.9–4.5 mA mean current difference
(0.86 mA per gf). With known, stable friction that is detectable in an 800 ms
average; unit-to-unit kt spread of 3% (2.8 mA) or a temperature change hides
it. So a monitor using motor current can flag a force-sensor zero drift only
above roughly 3–8 gf.

**Twin B (calc plus independent lumped model, not the bench).** With no
force sensor, a motor at rest with Coulomb friction Fc supports any contact
force in [k_i·i − Fc, k_i·i + Fc]. For the GM2804 nameplate Fc = 0.079 N at
the tip, the band is 2·Fc = 16.2 gf. In the lumped model (mass 0.218 kg,
series spring 600 N/m, object 20 kN/m) a slow ramp up to 0.12 A and a ramp up
to 0.24 A then back down to 0.12 A end at the same current with contact
forces 12.5 gf apart (77% of the band). The `sensing` investigator
independently found 16–19 gf RMS error from a fitted sensorless estimator.

**Cheapest resolving measurement.** A tip force sensor (Attack 2 spec) or a
second angle sensor across a calibrated series spring. The spring route
moves the spec onto the spring: its creep and hysteresis become the sensor's.

## Attack 4: dither (geared FIT0483, One gram only)

| Challenge (sim) | Passes | Median step error | Median ripple |
|---|---:|---:|---:|
| Original: development devices 2,3,4,5,7, phase i·0.53 | 4/5 | 0.083 gf | 0.631 gf |
| Phase fixed at 0 / at π | 4/5 / 4/5 | 0.076 / 0.078 | 0.600 / 0.629 |
| Hot motor (R ×1.3, kt ×0.93) | 4/5 | 0.083 | 0.527 |
| Reference-population motor spread | 4/5 | 0.093 | 0.597 |
| Dry friction ×1.2 / ×0.8 | 4/5 / 4/5 | 0.102 / 0.054 | 0.752 / 0.597 |
| **16 unseen transfer devices** | **5/16** (6 invalid: travel or trip) | 0.291 | 1.26 |
| — of the 9 where the reference passes | **4/9 (44%)** | | |

The dither survives phase, heat and friction on the five chosen devices but
not new devices. The five were chosen because they fit the travel budget, so
the claim was conditioned on the easy cases. `motors` (16:40) separately
found the same dither hurts GM2804 One gram (5/6 to 1–2/6).

## Attack 5: geared N20-class motors, a realistic small load cell, and material mix

All on the same 16 unseen transfer devices (reference successes 16, 16, 9,
16, 14, 16). "Phidgets-like" sensor: hysteresis ±0.195 gf (the Phidgets
load cell table lists 390 mg maximum hysteresis for the 780 g cell 3132_0;
pub, [Phidgets load cell guide](https://phidgets.com/?prodid=231), via search
summary, table not read directly), station gain residual +0.5% (assumption),
then free-air tare. Bench hysteresis model: ±memory newtons after a 0.1 N
reversal, so it reaches its full width faster than a real cell might.

| Design (sim, mode 4) | Successes per family | Retention | Families under 75% |
|---|---|---:|---|
| GM2804, bench sensor | 16, 16, 7, 16, 12, 16 | 92.1% | One gram 66.7% |
| GM2804, Phidgets-like sensor | 16, 16, 8, 16, 13, 16 | 93.3% | One gram 66.7% |
| FIT0483 geared, no dither | 16, 16, 0, 16, 12, 16 | 81.0% | One gram 0% |
| FIT0483, dither 112 mA 239 Hz | 16, 16, 7, 16, 12, 16 | 92.1% | One gram 66.7% |
| HPCB (N20-size Pololu) no dither | 16, 16, 0, 16, 12, 16 | 81.0% | One gram 0% |
| HPCB + dither | 16, 16, 7, 16, 12, 16 | 90.2% | One gram 55.6% |
| HPCB + dither + Phidgets-like sensor | 16, 16, 7, 16, 10, 16 | 87.8% | One gram 55.6%, Squeeze 71.4% |

The Phidgets-like sensor *gaining* a case on GM2804 shows the size of
chance at n = 16: one device moves a family by 6–11 points. All One-gram
comparisons are unresolved by protocol (fewer than 24 reference successes).

**Losses are not random.** For GM2804 every lost case is on wu_a, wu_b or
delayed (relaxing surfaces): Squeeze on wu_a twice, One gram on delayed twice
and wu_b once. The only gain is One gram on "hard". The same pattern holds for
the geared designs. Materials cycle with device index (8 materials), so 3/8
of any population are relaxing; a different material mix changes the score
systematically.

**Hysteresis threshold (sim, 8 development devices, Squeeze successes):**
±0.2 gf 6, ±0.3 gf 6, ±0.4 gf 4, ±0.5 gf 0 (baseline 6). The Phidgets 3132
maximum (±0.195 gf) sits at a margin of about 1.5× to the cliff.

**Overload (calc + pub).** The 780 g cell is 7.65 N full scale; families 6
and 7 allow 6–7.5 N squeeze per side, 78–98% of full scale. Phidgets warns
the 780 g cell has thin joints and may bend above 780 g (via search summary).
A mechanical overload stop is required for robustness; its cost is not yet in
any price.

## Attack 6: unexpected contact (object outside the gap range)

Gap replaced on the same 8 development devices (sim):

| Gap | Reference Touch / Fragile | Cheap Touch / Fragile |
|---:|---:|---:|
| 0.02 mm | 8 / 7 | 8 / 8 |
| 0.1 mm | 8 / 8 | 8 / 8 |
| 1.7 mm (range top) | 8 / 8 | 8 / 8 |
| 2.5 mm | 0 / 8 | 0 / 2 |
| 3.5 mm | 0 / 8 | 0 / 0 |

Device 1 first-contact times: cheap 161, 266, 312, 382, 453 ms at 1.0, 1.7,
2.0, 2.5, 3.0 mm (about 6.9 mm/s); reference 55–155 ms (about 20 mm/s).
Calc: mode 4 caps requested near-contact speed at 9 mm/s, so contact cannot
come before gap / 9 mm/s; the bench respects that bound. At the top of the
protocol range the cheap Fragile already settles at 420 ms of a 500 ms
deadline with 0.43 of 1.02 gf tail error. The speed cap exists because a
13 mm/s approach overshot the 0.15 N fragile limit (HOLD.md): heavy
reflected inertia trades reach for gentleness. "Accurate but too late" is
the failure mode here.

## Attack 7: information honesty of the candidate interface

`team/final/evaluate.py` scores functions `case -> Profile`. The `Case`
carries the object gap, material, plant `world`, seed and index. A
candidate can copy any of them into its controller and nothing would notice.
`honesty.py` wraps the case and records every read of a hidden field made
outside the simulator while the candidate builds its profile, and lists the
law/rig keys that change when only hidden plant truth changes. Results:
`common.cheap`, `common.reference` and the adversary's tare procedure are
clean; a planted `spring = case.world["series"]` and a planted
`seek = case.gap` are both caught (tests). A first version of my own tare
procedure was flagged for reading `case.gap` to build the free-air stimulus;
it now takes the stimulus from the simulator. *Does not cover*: leaks
through module globals, files, or a `Profile.world` the candidate itself
sets (for example `motors.drives.calibrate`, which is a declared ideal
station and must be labelled as such).

## Attack 8: contact location (joint-torque sensing)

A sensor that measures torque about the hinge reads F·L_contact/L. The rig
term `offcenter·offset_mm·f` with offcenter = 1/35 per mm reproduces that;
offcenter = 0 is a tip load cell that ignores load position. Sim, 8
development devices, families 1, 2, 3, 4, 5, 10 (baseline 8, 8, 4, 8, 6, 8):

| Sensor | Contact offset | Successes |
|---|---:|---|
| Tip cell | 0, ±1, ±3 mm | 8, 8, 4, 8, 6, 8 in every case |
| Joint torque | 0 mm | 8, 8, 4, 8, 6, 8 |
| Joint torque | ±1 mm | 8, 8, **0, 0, 0, 0** |
| Joint torque | ±3 mm | 8, 7–8, **0, 0, 0, 0** |
| Joint torque, rescaled by location estimate, error 0 / +0.5 / −0.5 mm (offset ±3 mm) | | 8, 8, 3–4, 8, 5–6, 8 |
| Same, estimate error 1.0 mm | | 8, 8, 0, 0, 0, 0 |

Calc: 1 mm gives 1 N/(1 + 1/35) − 1 N = −0.028 N against the 0.02 N Hold
limit (test checks within 15%). Requirement: contact location within about
0.5 mm (1.4% of the lever), or a location-insensitive tip cell.
[ReSkin](https://arxiv.org/pdf/2111.00071) reports about 1 mm spatial
resolution at 90% classification accuracy (pub, authors' evaluation); other
magnetic skins report 1.2–3.8 mm mean localization error (pub, via search
summary). A skin is not yet good enough for this correction. A plain
cantilever spring read by a Hall sensor is location-sensitive too (calc: for
load at a and readout at x_m ≤ a, deflection ∝ x_m²(3a − x_m), so
d ln δ/da = 3/(3a − x_m) = 15% per mm at a = x_m = 10 mm). It must be a
guided (parallelogram) flexure; `mech` (16:45) showed a folded double
parallelogram also cancels the side-load bias.

## Attack 9: the best cheap Hall sensor candidate

`sensing` (16:53) proposed two MLX90393 Hall sensors on a 5 N-span steel
spring with a hard stop at 92.5% on 24 development devices. I imported its
rig fields read-only and ran the 16 transfer devices with a free-air tare:

| Variant (sim) | Successes | Retention |
|---|---|---:|
| As proposed (gain 0.995, an assumed residual after Br compensation) | 16, 16, 6, 16, 12, 16 | 90.2% |
| Br uncompensated, 10 K after calibration (gain 0.983) | 16, 16, 5, 16, 11, 16 | 87.2% |
| Br uncompensated, 20 K (gain 0.971) | 16, 16, 0, 0, 0, 0 | 33.3% |

NdFeB remanence falls 0.08–0.12%/K (pub, see Attack 1). The TMAG5273
datasheet (SLYS045C, section 5.7, read 2026-12-16) also lists sensitivity
drift of ±5% typical over its temperature range, offset drift ±3 µT/°C
typical and Z-axis noise 11 µT rms at 32× averaging (pub). Offset drift is
handled by the tare; gain drift is not. A thermometer-based gain correction,
calibrated per unit at two temperatures, or a field-ratio readout (two
axes from the same magnet, whose ratio cancels Br) are the candidate fixes;
neither is demonstrated in this bench (the frozen controller has an offset
temperature term but no gain term). The datasheet was read from TI's site;
it is not stored in `docs/datasheets/` or logged in `board/datasheet-log.md`
because this investigator may not write outside its own paths
(integrator item).

## Attack 10: skin and slip claims

These are reviews of existing evidence, not new simulation.

- **Magnetic skin as the control sensor (fails by 8–30×).** SKINS.md reports
  14.98 gf RMS on new skin g with its five-press multiplier, 3.88 gf RMS in
  the 0–20 gf band, and 106.7 gf on the stiffer K (pub-derived evidence,
  `evidence/elastic_test.csv`). Touch needs 0.5 gf; Hold needs 2 gf mean.
  `sensing` independently scored the skin's real-data error at 2.8%
  retention. The skin's useful roles are contact detection and location,
  and Attack 8 shows location needs 0.5 mm, beyond published skins.
- **Slip detector (advisory only, confirmed).** I re-read
  `evidence/slip_summary.csv`: the best variant warns in time (≤250 ms) on 14
  of 63 starts (pair, guarded) with 1.21 false starts per minute. Calc: over
  a 2 s carry the false-alarm chance is 1 − exp(−1.21·2/60) = 4%, and the
  miss rate 78%. Family 7 cannot rely on it. `manip` (16:49) found a fixed 5 N
  squeeze passes family 7 for most of its objects without any slip sensor,
  which is a protocol weakness rather than a sensing success: it tests grip
  margin, not slip detection.
- **Late but accurate (calc).** For family 8 (detect within 15 ms of
  contact at 20 mm/s), a current-based detector must wait until contact
  force exceeds its friction uncertainty. Force rises at k·v for object
  stiffness k, so detection time = threshold/(k·v). With an uncalibrated
  threshold of Fc = 0.079 N the detector is late for any object softer than
  0.079/(0.02 × 0.015) = 263 N/m; with a calibrated 0.02 N threshold, softer
  than 67 N/m. `manip` (16:49) found 25–40 ms for sensorless and noisy
  sensors in its reduced model.

## Failed hypotheses (preserved)

- *"The cheap GM2804 finger is a 90% match."* Falsified on 48 unseen
  devices: One gram 56% (sim).
- *"The dither result shows geared motors can do One gram."* Not on unseen
  devices with the shaped (mode 3) controller: 4 of 9; with mode 4 and
  dither, 66.7% on 16 and 52–68% on 48 (sim).
- *"A quick force-correction-rate retune fixes relaxing objects."* Falsified
  on train devices: ripple rises past 2 gf before step error clears (sim).
- *"The delayed-object ripple comes from cogging or sensor noise."*
  Falsified: removing both leaves 2.6–2.9 gf ripple at the gain that fixes
  the step error (sim, 4 train devices).
- *"Recalibrating friction after wear is enough."* Falsified: dither must
  also be re-sized (sim, 8 development devices).

- *"Motor unit spread or a hot motor breaks the cheap result."* Falsified in
  this bench (sim): 0 of 48 outcomes changed. Valid only while the tip force
  sensor closes the loop.
- *"Sensor latency up to 5 ms hurts."* Falsified (sim): no change.
- *"A 0.5 gf-class offset needs a better sensor."* Falsified: a 60 ms
  free-air tare fixes 10 gf (sim).
- First lumped-model run used a stick test |v| < 1e-6 m/s that never
  triggered with a 10 µs step; it reported a 93 gf "difference" larger than
  the physical bound 2·Fc. Fixed to one step of friction deceleration; a test
  now checks the physical bound.

## Reproduction

```sh
R=revc/force/affordable/team/run
for st in 0 16 32; do $R python3 -B -m revc.force.affordable.team.adversary.attack transfer 16 $st; done
$R python3 -B -m revc.force.affordable.team.adversary.combine transfer
$R python3 -B -m revc.force.affordable.team.adversary.onegram 48
$R python3 -B -m revc.force.affordable.team.adversary.fixdelayed
$R python3 -B -m revc.force.affordable.team.adversary.geometry            # and: geometry corrected
$R python3 -B -m revc.force.affordable.team.adversary.surprise
$R python3 -B -m revc.force.affordable.team.adversary.honesty module:function
$R python3 -B -m revc.force.affordable.team.adversary.attack baseline 8
$R python3 -B -m revc.force.affordable.team.adversary.attack transfer 16
$R python3 -B -m revc.force.affordable.team.adversary.attack spread 8   # also spreadcal, hot
$R python3 -B -m revc.force.affordable.team.adversary.attack sensor:gain1.03 8  # any key of attack.SENSOR
$R python3 -B -m revc.force.affordable.team.adversary.attack tare:bias+10gf 8
$R python3 -B -m revc.force.affordable.team.adversary.twins
$R python3 -B -m revc.force.affordable.team.adversary.dither original   # phase0 phase_pi hot spread dry1.2 dry0.8
$R python3 -B -m revc.force.affordable.team.adversary.dither original transfer 16
$R python3 -B -m unittest revc.force.affordable.team.adversary.test_adversary
```
