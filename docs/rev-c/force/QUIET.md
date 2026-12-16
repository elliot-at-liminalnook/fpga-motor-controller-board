# A holding motor can still leave the fingertip shaking

**Set a motion target at the wrist before choosing a finer sensor.** In one simulated 0.025 gram-force (gf) press, neither motor shaft moved during the final 80 ms. The wrist still moved 6.68 µm as the loaded transmissions flexed. The optical sensor reported a standard deviation of 2.37 milligrams-force (mgf). At the surface it was 4.36 mgf. Increasing transmission damping reduced that last number to 0.75 mgf.

## The pressure sensor misses a moving load

Case 4 of the [coupled experiment](../../../revc/force/evidence/probe_arm.csv) held both motor current requests constant during those 80 ms. The shoulder rotated through 11.9 microradians and the elbow through 22.1. The two 240 and 160 mm links carried the [long spring probe](SPAN.md). The [two current programs](FLIGHT.md) ran on emulated Cortex-M4 processors. The tool program and observers ran on the host computer. The arm and probe exchanged force on each mechanical step.

The spring pushes on the moving face. Its load includes a part proportional to compression and a part proportional to compression speed. The latter represents the energy lost inside the suspension. The object feels the sum minus the force accelerating the face. The optical instrument senses spring compression. A static calibration misses changes due to speed and acceleration.

| Final 80 ms on one device | Original, case 4 | More damping in arm, case 12 |
|---|---:|---:|
| Vertical wrist travel from minimum to maximum | 6.68 µm | 1.30 µm |
| Standard deviation from spring compression | 2.22 mgf | 0.39 mgf |
| From spring damping at the tip | 3.67 mgf | 0.66 mgf |
| From face acceleration | 0.18 mgf | 0.16 mgf |
| Filtered optical estimate | 2.37 mgf | 0.43 mgf |
| Actual pressure force at the object | 4.36 mgf | 0.75 mgf |
| Peak over the entire visit | 51.74 mgf | 35.21 mgf |

The three mechanical contributions vary together. Adding their standard deviations would give the wrong total. Acceleration here comes from differences in face speed at 50 µs intervals. The suspension rate, damping and mass in each row are simulation inputs. A physical test should record the wrist and face independently while holding a reference force. Start by trying to keep wrist travel **near 1 µm during the 80 ms hold** in this geometry. Frequency matters as well as distance. This is a proposed experiment.

## Changing the arm changed the result

We varied the arm on the same four probes. Each starts upright with its face clear of a dry, curved surface. The arm moves about 38 mm in 290 ms. It begins at 20 ms with the probe drawing back by 0.75 mm. The probe leaves its parked position at 325 ms. The controller requests 25 mgf from 404 to 710 ms with a nominal gap of 93 µm. It opens for the last 80 ms. [Two distinct permits](WAIT.md) cover the visit. We kept the [independent checks](ISOLATION.md) active. The command never tells the pressure controller where contact is.

A complete visit meets the [stand criteria](SPAN.md), including a 37.5 mgf peak ceiling, **every mechanical step** from 630 to 710 ms within 18.75–31.25 mgf and separation over the last 30 ms. Both drives must stay authorized, with no automatic retreat. The contact must stay inside the range of the [curved layer approximation](FILM.md). An early touch declaration, an overloaded reader, touching the mechanical stop or passing the highest optical calibration load before release also fails.

| Change from 22,000 N·m/rad, damping factor 0.10 and 12 Hz position loop | Complete | Largest peak |
|---|---:|---:|
| None | 0/4 | 51.74 mgf |
| Raise stiffness to 34,000 N·m/rad | 2/4 | 44.23 mgf |
| Raise damping factor to 0.25 | 4/4 | 35.21 mgf |
| Raise both | 4/4 | 30.61 mgf |
| Reduce position loop to 7 Hz | 1/4 | 58.94 mgf |
| Increase position loop to 17 Hz | 0/4 | 427.51 mgf |
| Reduce free play from 0.05° to 0.01° | 0/4 | 65.89 mgf |

The [shaft model](../../../revc/plant/flex_arm.hpp) applies viscous damping only when compressing a loaded drive or brake transmission. Each coefficient is twice the square root of its stiffness times its reflected inertia, multiplied by the stated factor. The factor affects all four paths. Actual vibration modes depend on the coupled structure, contact and control. The peak of 427.51 mgf is a failure indicator beyond the calibration range.

The first visits used a 200 ms reach, a faster return from parking and a 160 µm nominal clearance. Two probes tripped the optical travel monitor before reaching the object. Neither remaining visit passed. Repeating 200 ms at the new gap still gave zero complete visits. The short 9.5 mm leaves missed entirely under the new time limit. Their slower approach at 25 mgf costs them time.

## An accelerometer helped less than the mechanical change

A [second trial](../../../revc/force/evidence/quieten.csv) added a vertical acceleration channel at the wrist. We used the [ICM-42688-P](SOURCES.md) as a reference. We assumed an 8 g range in each direction, 4,096 counts per g, gain variation up to 0.5%, bias up to 0.02 g and white noise of 65 micro-g per square root hertz up to 2 kHz. Here g means standard acceleration due to gravity. A simulated 1,048 Hz filter precedes a one-sample delay at 4 kHz. A digital filter removes low frequencies twice, then suppresses high frequencies. Each section turns over at 47 Hz.

The controller uses the filtered acceleration times 0.068 kg to adjust carriage effort by up to 0.010 N. The normal start ramp, current limits and pressure protections still apply. This adjustment acts on the carriage supporting the spring. Its magnitude can greatly exceed the requested force on the other side of the spring.

- In case 4 of this second trial, true variation fell from 4.36 to 1.89 mgf. The maximum force still exceeded 37.5 mgf. The new rule passed none of the four full visits. Waiting another 24 ms and easing departure from parking with the correction passed one.
- Reversing the acceleration signal at 620 ms raised maximum final error to 20.55 mgf. A 39 Hz false acceleration of 0.05 g raised it to 10.12 mgf. Neither triggered shutdown. Keep the auxiliary channel outside the primary design for now.
- An extra 5 V at 620 ms triggered the voltage check one 50 µs frame later. With fast current interruption active, the coil reached 0.783 A. The peak contact still reached 70.46 mgf. A current ceiling cannot guarantee the force on the object.
- Raising the damping factor to 0.25 and fitting a [coarser scale](RULER.md) passed three of four. At 50 mgf with the original finer reader the damped arm passed all four. These small tuning groups used a 70 g total tool allowance. The mass estimate for the next experiment comes from the [installed cost comparison](COST.md).

The [script](../../../revc/force/attenuate.py) can also replay a saved wrist movement. A replay cannot capture the reaction of the tool on the arm. The comparisons here use live two-way coupling.
