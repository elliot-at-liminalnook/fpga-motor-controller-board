# A light moving surface takes the first hit

**Keep travel available behind the tool. Slow down before delicate contact.** In simulation a 10 g surface on a spring reduced the first peak from 17.88 to 3.59 N at about 0.20 m/s. Both drives stayed enabled and the hand pulled clear. At the fastest approach the smaller peak hid a failure. The sudden stop twisted the shoulder transmission far enough to shut down the arm. A spring that ran out of room produced a second strike.

This is an unexpected collision test. For a deliberate one gram-force (gf) touch see [the light fingertip](ENCOUNTER.md). Even 3.59 N is about **366 gf**. No result here sets an allowable force on a person or a fragile object.

## Separate inertia, contact and authority

The [coupled fixture](../../../revc/force/wrist_stage.py) carries a fixed total of 50 g on the earlier arm. The unmodified reference has no added tool. I first replayed that reference at three speeds. Seven time histories match over 15,680 frames, including the contact sensor, command, measured current, true simulated current and veto.

In the loaded cases the shoulder and elbow still drive four flexible shafts. Two emulated Cortex-M4 motor programs update current every 50 µs. Each position update takes the latest delivered joint and contact readings at 2 kHz. The separate [command check](PERMISSION.md) compares the two motors with its own calculation. When either fails, the fixture removes both drives two frames after the start of the bad frame. The brakes still have their own delays.

- The locked tool moves with the wrist. At the horizontal start, a short vertical push sees 1.025 kg of effective mass if the shafts can turn independently, or 1.239 kg if all four shafts stay rigidly geared. Without the tool these numbers are 0.975 and 1.189 kg.
- Releasing 10 g from the wrist allows that mass to move vertically. The [model](../../../revc/force/wrist/contact.hpp) subtracts its original contribution to vertical inertia and acceleration, keeps horizontal motion tied to the wrist and applies equal and opposite spring forces. A constant preload balances its weight. This ideal guide needs no sideways friction or cable force. Tilt, guide losses and the mass of an actual sensor would change the result.
- The proposed spring supplies 1.5 N/mm up to 2 N in either direction. Its damper supplies 6 N per m/s up to 1 N. The hard end stop adds 400 N/mm and 60 N per m/s on further compression. Travel is 16 mm each way in this experiment. These are proposed characteristics. The [published mechanisms](SOURCES.md#separate-the-moving-surface-from-the-arm) demonstrate other kinds of compliance and different tasks.
- The sensor rounds applied load to 0.05 N and clips at 50 N. The default here assumes the instrument sees the outside surface, with no delay beyond sample timing. An inside reading measures force through the guide and can miss the first strike. The 0.50 N trigger and 0.50 mm pullback below replace the earlier 2 N and 3 mm in **both** columns. The arm does not know the location of the obstacle.

## Shorter pullback helps at modest speed

[Loaded arm, contact 24 mm from the start](../../../revc/force/evidence/wrist_stage.csv). The obstacle has stiffness 25 N/mm. The reference adds 18 N per m/s during penetration. Speeds refer to the surface just before contact. Clearance is the final gap. A negative number means the tool still presses the obstacle.

| Approach | Locked peak | Floating peak | Travel used | Final gap, floating | Protection for both versions |
|---|---:|---:|---:|---:|---|
| 0.12 m/s | 10.90 N | 2.17 N | 0.47 mm | 0.47 mm | Both axes active |
| 0.20 m/s | 17.88 N | 3.59 N | 0.77 mm | 0.49 mm | Both axes active |
| 0.70 m/s | 72.73 N | 12.69 N | 9.39 mm | −0.074 mm | Both axes shut down |

At 0.20 m/s the old 3 mm pullback still tripped the floating arm when the trigger was 0.50 N. At about 0.70 m/s the 0.50 mm withdrawal still hit the shoulder limit. A large braking request can load the shaft even when the object barely pushes back. After shutdown the face pressed with 1.84 N at the end of that run. A reading at the end of this short move cannot establish [long-term support](AFTER_TRIP.md).

In a separate test with the earlier trigger and pullback, the same softer 0.30 N/mm spring produced **54.79 N with 4 mm available** and **13.16 N with 16 mm**. Both drives tripped in both runs. The 4 mm stop saw 0.133 mm of extra compression. The clipped sensor reported at most 50 N. At 0.12 m/s the short version still bottomed, although the drives stayed on. Waiting for 2 N took almost 35 ms.

## The contact law can create a false minimum

For a free mass *m* entering a spring of stiffness *k* at speed *v*, an undamped impact peaks at **v√(km)**. A constant damper *c* adds **cv** immediately. During compression, force changes at the rate (k − c²/m) times speed minus ck/m times depth. If c² ≥ km, force can only fall from that first value.

For 25 N/mm and 18 N per m/s, this transition is at **12.96 g**. Making a 10 g surface weigh 5 g cannot improve the first peak under that particular model. A ceiling of 1 gf would require at most **0.545 mm/s** at first touch. This is a consequence of the model. It cannot tell us whether such an abrupt start represents the actual object.

I checked the [formula](../../../revc/force/wrist_limit.py) against an adaptive integration that stops at zero speed across [48 parameter combinations](../../../revc/force/evidence/wrist_limit.csv). I then varied the depth at which the damper reaches full resistance in [48 coupled arm cases](../../../revc/force/evidence/wrist_skins.csv). The fast rows below use the stiffer, more damped transmission described below. They hit the same obstacle at about 0.71 m/s.

| Obstacle stiffness | No damping | Immediate | Full at 0.1 mm | Full at 0.5 mm | Full at 2 mm |
|---|---:|---:|---:|---:|---:|
| 2.5 N/mm | 4.29 N | 12.76 N | 11.38 N | 7.04 N | 4.54 N |
| 25 N/mm | 11.75 N | 12.76 N | 13.33 N | 11.42 N | 11.14 N |
| 100 N/mm | 22.92 N | 18.55 N | 20.72 N | 21.77 N | 22.49 N |

Smoothing the start can raise the peak. The spring has time to compress before damping reaches its full value. The two contributions then arrive together. An [independent free-mass calculation](../../../revc/force/evidence/wrist_difference.csv) predicts 12.757 N for the middle row with immediate damping. For the locked tool it predicts 103.38 N where the active arm gives 69.27 N. The face reacts within a fraction of a millisecond. The rigid arm has several milliseconds to brake. Do not replace its dynamics with a single mass.

## A pass at one location can hide four trips
The [five contact positions](../../../revc/force/evidence/wrist_grid.csv) lie at 12, 18, 24, 30 and 36 mm along one fast motion. Each run gets the same timed plan. It hits at a different speed. The proposed floating tool stays the same. Damping below multiplies twice the square root of each shaft's stiffness times its reflected inertia and acts only as it loads.

| Change from original | Trips before the end of the move | Consequence |
|---|---:|---|
| None, 40 A shoulder limit, 22,000 N·m/rad, damping 0.10 | 4/5 | Only the last position cleared |
| Limit the shoulder command to 18 A throughout | 2/5 | The 24 mm case cleared. The first two still tripped |
| Increase damping to 0.35 | 2/5 | The 24 mm case reached the exact discrepancy limit |
| Shoulder stiffness 36,000 N·m/rad | 0/5 | The two earliest cases came within 28 codes of the limit |
| Shoulder stiffness 34,000 N·m/rad, damping 0.25 | 0/5 | The largest residual was 2,240 codes. Peak travel was 3.92 mm |

Elbow stiffness changes with the shoulder and remains one quarter as large. This comparison holds mass, clearance, cost and drag fixed as stiffness changes. The last row is a target for comparison. It needs measured stiffness, damping, backlash and wear before any robot could rely on it.

The [original shaft check](../../../revc/m4/shaft_check.h) allows 2,548 electrical angle codes. With 12:1 reduction and seven pole pairs that is about 0.167° of shoulder error. The flagged rows compare the observed motor and joint readings every 0.5 ms. A stop can include both shaft and load disagreement. Relaxing the check would also allow more genuine misalignment.

## The sensor must see the right force

At 24 mm with the 34,000 N·m/rad transmission, the sensor behind the guide reported at most **3.00 N** during a **12.76 N** strike. The same observation reached 12.50 N at the outside. Both stopped the arm, but the guide delayed the decision by another 0.50 ms.

Giving the outside reading 4 ms more delay left **1.94 N** applied when the 142 ms run ended. Suppressing the reading entirely left **2.09 N** with **13.69 mm** of deflection. Both commands passed the monitor. The arm and monitor shared the bad observation. Independent sensing of the actual effect remains necessary. A [separate acceleration test](PERCUSSION.md) addresses a related problem on the rigid arm. Its calibration changes when the face can move.

The mechanical change also needs tolerance tests. Increasing the main gear clearance from 0.05° to 0.12° caused a shutdown. Reducing the assumed damping from 0.25 to 0.07 also caused one. A 45 g moving mass raised the peak from 12.76 to 20.28 N. These are individual challenges to the model.

## Check the impulse and energy before trusting a peak

Across [52 mechanism trials](../../../revc/force/evidence/wrist_stage.csv), [48 surface trials](../../../revc/force/evidence/wrist_skins.csv) and [101 position and fault trials](../../../revc/force/evidence/wrist_grid.csv), a second inventory used absolute rotor speeds, shaft springs and the released mass. Its maximum difference from logged stored energy was 0.012 nJ rounded up. Integrated force on the released surface agreed with its momentum to within 0.001 nN·s. The maximum time integration balance error was 46.69 µJ. These comparisons check different things. A correct inventory cannot exclude integration error.

Doubling the 1,800 nominal mechanical substeps per 50 µs, plus switching events, changed the 24 mm peak by 0.0074 N with the proposed transmission and 0.0036 N with the original transmission and 18 A shoulder cap. Both decisions stayed the same. Broader convergence, oblique hits, angular inertia, nonlinear material compression, actual brake behavior and measured sensor recovery remain open. [Rebuild the cases](../../../revc/force/README.md#distinguish-first-contact-full-travel-and-the-shutdown).
