# Adversarial testing and observability (Investigator 7)

**Status: in progress (started 16:28 EST, 2026-12-16; last update 16:58).**
Every number is labelled: *calc* (hand calculation), *sim* (simulation in the
frozen single-finger C++ bench), *pub* (published measurement or datasheet,
cited), *price* (source price, cited). There is no physical measurement of any
design here. Code: `revc/force/affordable/team/adversary/`. Raw outputs:
`revc/out/affordable/team/adversary/` (`summary.jsonl` has one line per run).

## Headline

**The 95.8% cheap-motor result is a force-sensor result, not a motor result.**
In the bench, the GM2804 brushless motor can be hot, mis-calibrated or drawn
from a wide friction spread and no task outcome changes (sim, 48 of 48 task
outcomes identical). What decides success is the tip force sensor, and the
bench gives it a near-perfect specification. Small, realistic sensor errors
destroy the result: a zero offset above 0.5 gram-force (gf), a gain error of
2-3%, a hysteresis band of 0.5 gf or 1% creep each remove whole task families
(sim, matches hand calculations). Without any force sensor, motor current and
encoder cannot tell apart states whose contact force differs by about 9-16 gf
(sim and calc), far wider than the 0.5 gf touch tolerance. So:

1. Every useful cheap finger needs a tip force (or spring-deflection)
   measurement meeting roughly: gain error under 1.5% after station
   calibration, hysteresis under about 0.2 gf, creep under about 0.3% of load,
   and a re-zero ("tare") in free air before each approach. A free-air tare
   costs nothing in hardware and fully removes even a 10 gf offset (sim).
2. Force-sensing resistors (FSRs) cannot meet this: the Interlink FSR 400
   specifies sensing only from 0.2 N, ±6% part-to-part and drift under 5% per
   decade of time (pub), against a 1 gf (0.0098 N) touch.
3. The dither result for the geared FIT0483 does not transfer: 4 of 5 on the
   hand-picked development devices, but only 4 of the 9 unseen transfer
   devices where the reference succeeds (sim).
4. On 16 unseen transfer devices the GM2804 bench result falls from 95.8% to
   92.1% retention, with One gram at 66.7%, below the protocol's 75% family
   floor (sim; unresolved because the reference has only 9 One-gram successes).
   Every loss falls on the three relaxing materials (wu_a, wu_b, delayed), so
   the score depends on the material mix, not on chance.
5. The leading $150-class idea (N20-size geared motor + small load cell,
   econ 16:44) scores 81.0% on transfer devices without dither (One gram 0
   of 9) and 87.8% with dither and a Phidgets-3132-like sensor, with One gram
   55.6% and Squeeze 71.4%, both below the 75% floor (sim). It is not a 90%
   match in this bench.
6. The cheap controller sits at a cliff just outside the protocol's gap
   range: Fragile passes at 1.7 mm and fails at 2.0 mm; at 3.5 mm it is 0 of 8
   while the reference is 8 of 8 (sim). Its safe approach speed is about one
   third of the reference's.
7. The final evaluator lets a candidate read hidden truth from the `Case` it
   receives. `honesty.py` is a tripwire that catches this (planted cheat
   caught in a test).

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

## Attack 8: skin and slip claims

Pending.

## Attack 6: bulletin posts by other investigators

Pending.

## Failed hypotheses (preserved)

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
