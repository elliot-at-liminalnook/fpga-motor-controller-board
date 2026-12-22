# What published motor measurements say about the Revision E simulations

**Finding.** Real recordings support the simulated back-EMF harmonics, cogging and stale-angle errors. They contradict three simplifications: torque that rises in proportion to current, equal inductance on both motor axes, and a voltage error that is a pure step in current sign. Nothing in these recordings points to a need for a custom board: a motor calibration or software correction addresses all three in principle. We did not test those corrections.

The largest gap is torque. One 238 g robot motor lost **21%** of its torque per amp at 50 A. Two maker-fitted motors lose 23% and 25% at 57.83 A, and a third loses nothing. Revision E assumes 0% at 57.83 A for the M8325s, and we found no measurement of that motor.

We measured nothing ourselves. Every result is our analysis of someone else's published measurement unless a row says otherwise. Most sets cover **one motor or one drive**, so they show that an effect is real and how big it can be. They do not give its value on your motor. Sources read 2026-12-21.

## Verdict on each simulated effect

Project files are read at commit `b4a964611aa18faf94900b588df1fafdd03a2535`.

| Revision E assumption | What measurements show | Verdict |
|---|---|---|
| Torque is proportional to current (`docs/rev-e/DYNAMOMETER.md:9`, `MOTORS.md:24`, `revb/profiles.json`) | −21% per amp at 50 A on the U8Lite. −23%, −25% and 0% at 57.83 A on three others | **Contradicted** as a general rule |
| Winding is nonsalient, meaning equal inductance on both axes (`DYNAMOMETER.md:9`) | U8Lite fit: 14 and 46 µH. mjbots lists 26 and 46 µH for its mj5208 | **Contradicted** for two motors of this type |
| Dead-time error follows the sign of current (`MOTION.md:31`) | Averaged error rises smoothly over about 10 A on a 200 V drive | **Contradicted as an average model.** Not a direct test of the switched simulation |
| Harmonics of order −5, +7, −11, +13 (`FIELD.md:11`) | 5th up to 2.8%, 7th up to 0.9% on the U8Lite. 11th and 13th not separable from drive distortion | **Supported** for 5 and 7 |
| Harmonics up to 7.5% (5th) and 7% (7th) (`COAST.md:51`) | Above this one motor, as intended for a challenge | Plausible stress, **not typical** |
| Angle delay of about 100 µs matters (`ANGLE.md:32`) | A commercial drive showed 385 µs plus 7.3° | **Strongly supported.** Real cases can be worse |
| Magnets weaken by 5 to 10% (`COAST.md:57`, `MOTION.md:41`, `DYNAMOMETER.md:26`) | −0.107% per kelvin, so 5% needs about 47 K of magnet heating | **Supported** |
| Cogging at 1% of the one-amp torque stops coast calibration (`COAST.md:57`) | 26 to 35 mN·m peak-to-peak on an unpowered motor. The 1% case is 0.83 mN·m on M83 | **Supported.** The tested case was mild |
| No heat model in `profiles.json` | Coils heat in seconds, installed joints cool over one to three hours | **Missing effect** |
| Unequal switch delays of 80 to 120 ns (`DYNAMOMETER.md:40`) | No open low-voltage recording found | **Speculative** |
| Transistor heating steps | No open recording found | **Speculative** |

## Torque per amp falls at high current

*Saturation* means the motor's iron cannot carry much more magnetic flux, so extra current buys less torque.

**Published measurement, U8Lite, 100 rpm, peak phase amperes.** The zero-current torque reading is subtracted.

| Current (A) | 9.9 | 19.8 | 29.7 | 39.7 | 49.7 |
|---|---:|---:|---:|---:|---:|
| Shaft torque (N·m) | 0.786 | 1.511 | 2.149 | 2.693 | 3.140 |
| N·m per A | 0.080 | 0.076 | 0.072 | 0.068 | 0.063 |

A straight line fitted below 12 A misses three held-back points by up to 22.8%. The moteus logarithmic formula misses them by at most 0.8%.

**Hand check.** Voltage recorded with no current gives 1.5 × 21 pole pairs × 2.675 mWb × cos 12° = 0.082 N·m/A. The torque sensor gives 0.080.

**Documented by vendor** (moteus `docs/mpat.html:2764`, dynamometer fits): torque kept at 57.83 A is 77% for the mj5208, 75% for the be8108 and 100% for the MAD8318.

**Why it matters.** Revision E asks the M8325s for 57.83 A to reach 34.56 N·m at 8:1. If it behaved like the first two motors, that current would give about 26 to 27 N·m (estimate). This affects every controller equally. Measure the motor before choosing a gear. **This is still open.** [Gearing](topics/GEARING.md) expects about 5% loss. [Package](topics/PACKAGE.md), sized at 14:1, passes with 5%, but fails its bad day with 21–25%. The [leg ratio](topics/LEGRATIO.md) study counts this loss against low ratios.

## A commercial drive used a stale angle

A controller must know where the magnets are now. If its angle is old, some current makes no torque.

**Published measurement, our fit.** Current lagged the correct direction by 12° at 100 rpm and 56° at 1,000 rpm. Six speeds fall on one line within 0.3°: a fixed 7.3° plus **385 µs** of delay. At a 20 A command, shaft torque fell 54%, from 1.51 to 0.69 N·m.

Angle alone predicts a 42% loss. Adding unequal inductances, fitted only to voltages, predicts 51%. A second check is weaker: the fit predicts how far in-phase voltage should drop, and the data show only 59 to 68% of it from 500 rpm up. Iron loss could account for the rest. We did not separate it.

This drive had a 100 kHz switching rate and a 50 kHz current loop, so fast hardware did not prevent the error. We do not know which part caused the delay or whether a setting could remove it. The same delay at M83's 144 rad/s would be 64° electrical (estimate).

## Back-EMF harmonics are real but modest here

*Back-EMF* is the voltage a spinning motor generates. Harmonics are faster ripples on top of its main wave.

At the U8Lite's terminals the 5th harmonic was 1.3 to 2.8% of the main wave and the 7th 0.35 to 0.9%. The drive was live with zero current requested, and harmonic current still flowed. True magnet harmonics may therefore be larger, especially above 500 rpm. The 13th stays near 20 mV at every speed, which looks like drive distortion rather than magnet voltage.

At 500 rpm and 50 A, 3.0% of the current was 5th harmonic at 875 Hz. A 50 kHz loop did not remove it.

## The drive's voltage error is smooth

Before turning on one switch of a pair, a drive waits for the other to turn off. That *dead time* shifts the output voltage by an amount that depends on current.

**Published measurement, 200 V drive, controller voltage request near standstill.** Fitted at four loads and tested on three others:

| Error shape | Miss on unseen loads (V RMS) |
|---|---:|
| None | 1.27 |
| Step at zero current | 0.74 |
| Straight ramp, then flat | 0.28 |
| Smooth curve (tanh) | **0.25** |

The smooth fit levels off at 3.4 V, with a knee near 9.5 A. Near zero current it acts like 0.36 Ω, or 55 times the 6.5 mΩ winding. Fine current control therefore depends on this curve more than on resistance.

**Limits.** This is a much larger, higher-voltage drive. Use the shape, not the volts. The equivalent 1.7 µs assumes 10 kHz switching, which we could not confirm. The simulation in `MOTION.md` switches on instantaneous current including ripple, which also softens the average. This result does not show that simulation is wrong.

## Heat works on three time scales

| What heats or cools | Result | Source |
|---|---|---|
| Coil during a 3.5 s burst | 20 K rise at 50 A, 61 J/K effective | U8Lite |
| Whole motor on a bench, still air | 749 s time constant (mj5208, R × C) | Documented by vendor |
| Joint motor inside a robot | Median 4,500 to 7,800 s by joint, range 2,535 to 9,345 s | Unitree Go2, 52 fits, 5 sessions |
| Magnets after stopping | Median 1,080 s, range 495 to 1,853 s | Paderborn, 20 stops |

*Time constant* is the time to finish 63% of a temperature change.

The burst figure is about 255 J/K per kg of motor. mjbots' whole-motor values are 857 to 1,138. A one-lump model would therefore understate this burst's coil rise about 3.4 to 4.5 times. Bench cooling figures also understate how long an installed joint stays hot.

Robot temperatures come in 1 °C steps. One time constant fits them to about 1 K. Two fit better, but the separate values were not unique, so we do not report them.

## Magnets weaken as they warm

**Published measurement, Paderborn test bench, 21 to 114 °C magnets.** Magnet strength fell **0.107% per kelvin**. Five fits, each hiding different sessions, gave 0.099 to 0.110%. Leaving magnet temperature out made every hidden set worse.

Coast calibration requires a torque constant within 5% (`COAST-TEST.md:20`). Magnets 47 K warmer than at calibration would use all of that. Winding temperature is a poor substitute: in one stop the winding reached 20 °C while the magnets were still at 44 °C. This was one liquid-cooled industrial motor, and magnet grades differ.

## Cogging is large next to fine-force targets

*Cogging* is the pull a rotor feels toward certain angles with no current.

We digitised two mjbots plots. Our readings of 25 and 32 mN·m peak-to-peak compare with 26 and 35 printed on them. In the clearer plot, the largest components per turn are:

| Cycles per turn | 1 | 14 | 84 | 28 | 60 |
|---|---:|---:|---:|---:|---:|
| Amplitude (mN·m) | 5.3 | 4.7 | 1.5 | 1.4 | 1.3 |

Orders 14, 28 and 84 would fit a 12-slot, 14-magnet motor. That is our inference, since the post does not name the motor. The once-per-turn part may come from the test rig.

The peak-to-peak size is about 13% of the plot's 0.20 N·m command. The motor's rated torque is unknown, so we cannot give a share of rated. For scale, [Brock and Deskur](https://doi.org/10.6084/m9.figshare.723450) report cogging up to 4% of nominal torque, and current-related ripple of 2 to 5%.

mjbots also found that its controller added ripple at zero torque, then removed it in firmware. That is direct evidence that a software fix can matter more than new electronics.

## Industrial flux map

A measured 5.6 kW Baldor motor's q-axis incremental inductance fell from 141 mH at zero current to 31 mH at rated current. This supports warning against small-signal inductance in `DECAY.md`. The motor's design relies on this effect, so do not copy the size to a robot motor.

## What to change in the simulations

The shared bench can already represent most of this. `external/motors/library.json` holds suggested settings under `bench_values`.

1. Run `flux_half_a` at 91 to 102 A and again with no loss. The bench formula follows the three motors that lose torque within 2.7%, up to 60 A.
2. Run unequal inductances, such as 26 and 46 µH.
3. Add a 385 µs encoder delay as a stress case.
4. Set `tc_flux` to −0.00107 per kelvin.
5. Add cogging of orders 14, 28 and 84.
6. Treat results near zero current as unproven until the bench includes switch capacitance.

## What this does not cover

- No M8325s, D6374 or other Revision E catalogue motor was measured.
- We found no openly licensed raw cogging map, transistor heating step, or dead-time recording from a 24 to 48 V drive.
- The U8Lite data repository has no licence file. Its paper is CC BY 4.0 and says the data are openly available. We analyse the files locally and do not redistribute them.
- The mjbots plots are under a non-commercial licence (CC BY-NC-SA 1.0). Do not reuse the images in a product.
- Two MIT theses, a Mendeley set and two IEEE DataPort sets were not obtained. `library.json` lists each reason.
- Output torque and contact force through a gearbox are outside this file.

## Reproduce

From `independent/commercial/external/motors`:

```
../../bin/light python3 -B fetch.py            # check raw files; add --fetch to download about 1.1 GB
../../bin/light python3 -B run.py              # rewrite results.json, about 10 s
../../bin/light python3 -B -m unittest test_motors
```

`--fetch` may exceed the light runner's time limit. Synthetic tests with hand-worked answers run without any download. `sources.tsv` lists the address, size and SHA-256 of all 992 files.

**Credits.** Hsieh, Yeon and Herr ([10.3390/act12080318](https://doi.org/10.3390/act12080318)). Kozovsky ([10.5281/zenodo.13889418](https://doi.org/10.5281/zenodo.13889418), CC BY 4.0). Ségas, Opra, Ghafari and Stewart ([10.5281/zenodo.24274994](https://doi.org/10.5281/zenodo.24274994), CC BY 4.0). Kirchgässner, Wallscheid and Böcker ([Kaggle](https://www.kaggle.com/datasets/wkirgsn/electric-motor-temperature), CC BY-SA 4.0). [mjbots](https://blog.mjbots.com/2020/08/26/measuring-torque-ripple/). Aalto [motulator](https://github.com/Aalto-Electric-Drives/motulator) (MIT).
