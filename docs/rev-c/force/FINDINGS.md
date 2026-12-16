# One gram-force at a time

**The same finger can make a one gram-force adjustment while carrying a substantial load in simulation. It cannot promise an exact force on both sides of an arbitrary object.** How the object sits between the fingers determines whether that promise is even possible. For the lightest first contact, a separate soft probe produced a much stronger result than a high-force finger.

[Explore the recordings](index.html) · [Reproduce the study](../../../revc/force/README.md) · [Read the sources](SOURCES.md) · [Project requirements](../../../REQUIREMENTS.md)

One gram-force (gf) is the weight of one gram under standard gravity, 0.00980665 newton (N). A 4.5 N grip is about 459 gf **per finger**. A 0.025 gf push equals the weight of 25 milligrams. Unless specified, force here means the push perpendicular to each surface. Pressure also depends on the area carrying that force. The force on the object, the controller's estimate and the command are three separate quantities.

All performance below comes from offline models. Published measurements belong to the original investigators. We have no measured precision, certified protection, qualified parts or release for this machine. No circuit board or hardware work is part of this study.

## What I would test first

Use two opposing fingers for lifting. Start with the [8 to 1 reduction](SPIN.md) and a 35 mm effective lever in the comparison. Put a light, spring-mounted force sensor behind each contact, after the last rubbing joint. Couple the two control loops. Set the average squeeze, damp side-to-side drift and track the vertical load on each finger.

If both forces must be accurate, first check whether gravity allows it. For objects that can turn, use one motor to raise one finger and lower the other. On a fixture, register two optical marks to the workpiece. For ordinary surfaces, compare a light measuring stroke against the time it adds to each grip. Give the robot a separate spring-return probe for very light touches. Reserve a second small moving coil on a gripping finger for tasks with quick, irregular changes.

Start with a local processor per powered hinge near the limb base. Keep a separate monitor that checks the planned motion, the sample identity, the observed contact and the permitted correction. The current loop can also run in programmable logic. The next deciding tests are worst-case timing, fault independence and installed cost. [Revision C's original alternatives](../DECISION.md) remain candidates.

### Match the performance claim to the task

| What the user asks for | Strongest useful evidence | What still fails |
|---|---|---|
| First touch at 0.025 gf | [24/24 mounted probes](GLIDE.md) held 0.01875–0.03125 gf for the last 80 ms, peaked at or below 0.0375 gf and withdrew | Only a dry, rounded, stationary contact. A [flat face](FILM.md), [adhesion](TACK.md) or [water](WET.md) changes the load |
| Gentle touch, squeeze, lift and release | [Same simulated finger pair](index.html#replay/cycle) went from 1 gf to 4 N and back with a 360 g guided block | A good example cannot establish performance with different surfaces. Opening on a false zero can [drop an object](CHECK_SUPPORT.md) |
| Change a loaded grip by 1 gf | [All 48 paired trials](TAKE_WEIGHT.md) changed both fingers, verified by replaying each without the change | Only 38 carried the object with limited slip. Only two also held both levels within ±0.25 gf |
| Hold both sides accurately during a lift | [A shared height drive](LEVEL.md) improved 2 to 19 of 24 free lifts at 4.5 N per side with a 1 gf change | This result needs calibrated marks. Tracking ordinary texture gave 13/24. A [1 mm offset](OFFCENTRE.md) could make the block slip before the drive started |
| Ask for half a gram-force or less while carrying the load | [Signed pulses](LOADED_STEP.md) with marks gave 16/24 complete grips at ±0.5 gf, 11/24 at ±0.25 and 2/24 at ±0.1 | Both signs still require a ±25% change and a fixed ±0.25 gf absolute limit. Tightening both to a quarter of the step left 6, 0 and 0 |
| Change force on short notice | [Second winding](BALANCE.md) at 4 N cut median error from 0.375 to 0.112 gf. 20/24 passed the full screen | Softer objects took more stroke. At 10.5 N, 16/24 passed. Unexpected [200 Hz motion](INTERFERENCE.md) could get worse |
| Repeat the same fast motion | [New devices](HARMONY.md) tracked a smooth ±0.5 gf wave at 50 Hz within 0.10 gf root mean square error on 18/18 settled records | Needs time to learn. The [first few cycles](COMMON.md) and an [unexpected obstacle](WALL.md) require separate tests |
| Grip harder | [On a second set of fingers](STRENGTH.md), revised control met the strict hold check at 4, 10.5, 20 and 31.4 N on 23, 22, 22 and 20 of 24 | Only 23, 14, 1 and 0 finished the cycle within 8 mm. At 31.4 N the winding alone would dissipate about 20 W at rest before additional losses |
| Tell a wrist pull from a load | [During 6 ms of acceleration](LOAD_OR_PULL.md), a 250 g load plus 1 N pull gave a 95th percentile force error of 0.054 N, about 5.5 gf | At rest, joint torque alone cannot separate the two. A poorly placed accelerometer can [invent contact](PERCUSSION.md) |

**Detecting a change is easier than holding it accurately.** A [simple reader](index.html#increments) saw the finger sensors and knew the possible change size and when to look. It had to identify an increase, a decrease and no change on both sides. With the marked grip it got 24/24 sets right for 1 gf using the first 45 ms, and 24/24 for half a gf using the first 120 ms. At 0.025 gf it got just one set right using the final 45 ms. Normal fluctuations can hide a small response.

The denominators count test cases, sometimes the same virtual hardware under different conditions. Each comparison holds its own criteria fixed. Pooling them into one success percentage would be misleading.

## Three findings most likely to change a design

### Weight and angle can set a hard limit

Imagine the two faces of a block leaning one degree in the same direction. Look along the line perpendicular to the faces. Friction acts across that line. The two pushes have to differ by the component of the block's weight along it. For a stationary 360 g load supported only by those two contacts, the difference is **6.28 gf**. Even perfectly split, at least one side will miss an equal target by **3.14 gf**. To fit ±0.25 gf the parallel faces would need to be within about **0.080°** of vertical. Try the [angle calculator](index.html#geometry).

Uneven contact can still carry weight in the model if the object permits the stronger push. Start with a minimum load needed for grip, a maximum permitted force on each patch and a limit on slip. If those conditions cannot coexist, change the pose or support the weight elsewhere. Keep equal-force tracking as a separate diagnostic. On the original 48 cases, [momentum and friction](DISTRIBUTION.md) rule out the equal-force target on 32 even with a guide.

At 4.5 N per finger and a friction coefficient of 0.50, [measuring sideways motion](ALIGNMENT.md) and presenting the work again improved the individual pressure result from 1/24 to 10/24. Even perfect initial tilt correction only achieved 14/24. The guide in that test prevented the block from turning. When it [let go at 1 mm of lift](FREE_LIFT.md), even perfect starting alignment yielded just 9/24.

A [shared height drive](index.html#balance) helped while the block moved. It estimated tilt and allowed a slight lean to compensate for unequal vertical support on tapered sides. On the same 24 centred objects without initial repositioning, the median worst error fell from 2.593 to 0.180 gf. The typical error from [imbalance between the two fingers](LEVEL.md) fell from 2.386 to 0.049 gf. The error in the average force fell much less, from 0.137 to 0.116 gf. These are medians at each grip's worst instant. The score counts **every 50 µs sample** in three 45 ms windows, the size of the increase and return, slip, clearance and travel. These cases end under load. Putting a freely turning object down is a separate challenge.

Even at the same force, the [time since pickup](SETTLING.md) mattered. Another 200 ms of settling improved the 0.1 gf result from 2 to 10 of 24. Only one of the ten also kept the fluctuation in every judged window within 0.05 gf from low to high. None held the absolute force within 0.025 gf. On another 12 objects, the same wait raised the score from three to five. Waiting 400 ms yielded four.

Moving the [wrist by only 25 µm](LOADED_MOTION.md) and back over 30 ms changed force by up to 0.537 gf with the same constant grip request. On 78 of 108 comparisons the biggest change followed the end of motion. A still wrist does not guarantee a settled fingertip.

For one off-centre load, [slowing the lift by 460 ms](OFFCENTRE.md) stopped the slip without tightening the grip. On another, the slow lift still slipped. An extra 0.25 N per finger carried that load but missed the force target even when the controller removed the extra pressure after pickup.

With surface texture instead of marks, [a 10% error in one reader](FLOW_GAIN.md) reduced 13 complete grips to one. Measuring the same 3 mm inspection stroke already used for shape recovered 13. On 12 new blocks with uneven mass it recovered seven from two. The marked setup passed 11 on these new blocks. Checking scale once cannot protect against continuing changes in texture.

### A better resting position can help more than finer current steps

The mounted 0.025 gf probe deflects about 33 micrometres (µm). At one arm posture, a single shoulder encoder count moves the tip about 38 µm. In the [recorded example](index.html#replay/raw259), the average was 0.025007 gf. The tip spent at least 42.85 of the last 80 ms completely off the object.

The revised hold keeps a stationary angle estimate anywhere consistent with the new reading. It moves the estimate to the nearest boundary only when necessary. Smoothing acceleration over 80 ms also reduces vibration during the approach. With both changes, [the same arm](index.html#replay/interval9) reached a peak of about 0.028 gf. The controller still sees the original joint counts. A slow, unwanted motion inside one count remains possible.

The separate [19 mm steel springs](SPAN.md) turn small loads into measurable motion. Two matched optical ratios reject brightness changes and tilt. An independent scale measures travel. The top calibration force is just 0.20 gf. Trying to transmit a 4 N lift through that same soft spring would require about half a metre of compression in the linear model.

### The chip matters at a different point in the chain

We repeated the [Revision C request](COMMON.md) at 4 N with a ±2.04 gf staircase at 50 Hz. Root mean square error gives larger misses more weight and keeps a constant offset. These are late-window medians in gf for the positive-start records.

| Test | Arm processor | Field-programmable gate array (FPGA) |
|---|---:|---:|
| Original shaft held fixed, one simulated axis | 1.443 | 1.443 |
| Moving fingers with pad sensing, 15 devices | 0.999 | 0.994 |
| Same fingers with lighter sensing and motion correction | 0.945 | 0.941 |
| Also learn the repeating motion | 0.146 | 0.146 |
| Also calibrate under motion at other frequencies | **0.106** | **0.106** |

On the final moving pairs the largest processor difference was 0.00183 gf. Finer numerical integration changed one result by 0.00197 gf. That comparison cannot rank the chips on precision. The test changes the current calculation. Both systems model the sensor, mechanism, power switches and force controller in software. [Separate clock and instruction tests](CLOCK.md) cover the digital computations. On the [loaded paired trials](CLOCK.md), changing processors changed zero lift verdicts.

On [16 new fingers](REPEAT_START.md), starting with the average correction from 12 other fingers cut typical settling time from 80 to 40 ms. None held the first 20 ms below 0.25 gf RMS. When the motion ended without warning, its next 0.5 ms looked identical to a continuing wave. Sending the end time with the plan prevented up to 1.49 gf of unnecessary added command.

[Practicing the start separately](OPENING.md) reduced first-period median error from 0.638 to 0.355 gf on another 12 Arm models. The settling time increased from 60 to 100 ms. **Reversing the correction** kept the requested target valid. The command gate missed all 56 injections. A separate calculation with an intact reference detected all 56 offline. It did not stop the drive.

The [largest improvement on a known command](index.html#prepare) came from authorizing the controller to start taking up elastic load **3 ms early**. All 12 fingers passed the first 20 ms in both directions. Median error fell to 0.129 gf. The largest departure from the original 4 N during preparation was 0.188 gf. A 20 ms average can hide a brief miss of 0.431 gf. This needs a known schedule and six pairs of practice movements. It cannot anticipate an unexpected collision. With the extra correction fading out at 80 ms, four of the twelve fingers kept **every** cycle within 0.25 gf RMS in both directions. Extending it to 200 ms raised that to eleven. Finger 8 still missed during periods 8–10. On [12 more fingers](index.html#prepare), ten passed preparation and all 37 cycles in both directions at nominal compliance. Median first-period error fell from 0.656 to 0.124 gf, but the worst cycle rose from 0.862 to 1.056 gf. Two fingers failed at every tested compliance.

In this [preview trial](OPENING.md), the supervisor checked the actual extra request before the drive used it. A separate correct copy blocked 12/12 wrong contributions at the first affected frame. A shared bad copy missed all 12. The motor could still react to the original request, and the worst error with the veto was 2.10 gf. The comparison covers only the first 23 ms.

Electrical details still matter. A [shared scale mistake](RECEIVER.md) turned 1.4 A into 1.54 A even though both sensors agreed. Removing the common offset from three phase readings prevented [13 wrong current directions](OFFSET.md) in a 48-command test. A quieter sensing resistor cut estimated noise from 17.09 to 5.43 milliamperes per primary sample. It rescued none of the seven failed fast-force cases. Choose the current measurement for its operating range, heating, timing and fault coverage. Keep a separate force measurement at the fingertip.

## What limits precision and what to change

These effects were isolated under different conditions. Adding their magnitudes would count some errors twice. Reproduce each with its stated preload, direction and time window.

| Source | Size of the effect in the study | Design response |
|---|---|---|
| Transmission stiction, the extra force needed to start sliding | [Locked shaft](CLAMP.md) reproduced less than 0.007% of the requested settled variation. With friction removed, both controllers responded | Measure after friction. Minimize rubbing in the correction path |
| Inertia of the moving pad | [Changing the sensing point](PLACEMENT.md) reduced the worst initial overshoot from 3.92 to 0.35 gf in 32 light grasps | Keep the moving face light and account for gravity and acceleration |
| Current sampling instant | Moving the [sampling instant](TIMING.md) cut 95th percentile current error from 6.96 to 1.28 mA on one circuit. That is 5.34 to 0.98 gf of motor effort at the test lever | Match the trigger to the receiver. Motor effort includes everything between the shaft and fingertip |
| Independent finger commands | Less than 0.01 millinewton mean error still allowed 2.61 mm of drift in 250 ms. [Pair control](OPPOSED.md) left 0.0016 mm | Coordinate travel as well as pressure |
| Hysteresis and calibration | The sensor responds differently during loading and unloading. On a [virtual weighing stand](WEIGHTS.md), two-point calibration kept 13/64 warm fixtures within ±0.25 gf under all test loads. Including squeeze history and a fresh zero gave 64/64 under repeatable conditions | Calibrate in both directions. A reset under load can erase a real force |
| Sensor gain and brightness | [Two light readings](SHADOW.md) cut 95th percentile error on a 0.25 gf increase from 0.224 to 0.013 gf in a static calibration | Use a ratio and test drift after mounting, motion and heat |
| Sensor drift under load | On the [simulated strain sensor](TAPS.md), independent residual strain up to one part per million left 1.217 gf absolute grip error at the 95th percentile. The same calculation with short leads and independent ±0.1 °C lead changes gave 0.080 gf | Test thermal gradients and zero shifts while loaded. Follow the excitation voltage and check it separately |
| First contact and surface condition | [Dry adhesion](TACK.md) allowed 0.127 gf of local compression at 0.025 gf net. At smaller radius it fell to 0.034 gf while centre pressure climbed from 9.5 to 25.9 kilopascals | Limit contact pressure and area as well as net force. Measure separation on release |
| Stiffness and available travel | At 10.5 N on a 2 N/mm surface the object consumed 5.25 mm. Total travel reached [10.85 mm](BALANCE.md) against an 8 mm study allowance | Retain travel reserve and adapt the requested load. More stroke cannot fix every force peak |
| Reaction time and kinetic energy | A [separate elbow check](EFFECT.md) caught all 40 missing and 40 false contacts in a new sensor panel. The fastest reach still exceeded 100 N | Reduce approach energy, yield mechanically and bound residual travel after stopping |

### A touch can peak before the controller knows it happened

The [24 mounted probe visits](GLIDE.md) took 6.6–11.4 ms from physical contact to the controller declaring a touch. The median was 8.55 ms. On arm 9 the [original reach](index.html#replay/fused259) peaked 0.60 ms after touch, before the controller detected contact at 1.95 ms. The [gentler reach](index.html#replay/interval9) detected it at 8.80 ms and peaked at 20.45 ms. Its peak fell from 0.15169 to 0.02781 gf. The motion and feedback both changed.

For a faster collision, let the end of the arm [yield](FLOAT.md) and bring in shoulder braking gradually. On [32 new impacts](BRAKING.md), a 2 mm pullback with a gentler shoulder response reduced median peak force from 25.69 to 12.98 N. It cleared 32 obstacles within the study limits, up from five. Force during the first millisecond barely changed. The arm would still damage many delicate objects at these loads.

### A positive slip warning needs a second check

A flat lifting force can mean the object left the support, or that it is slipping between the fingers. On a robust object already supported by a table, a small permitted squeeze tests whether upward load grows again. Rechecking for 40 ms and considering the slope [removed three early decisions in 256 simulated pickups](SUPPORT.md). The underlying model assumes no rotation and a prescribed wrist trajectory. Do not perform the stronger probe when the object cannot tolerate the load.

[Public shear records](SLIP.md) support testing four sensing regions. In a tuned replay, four sums retained 145 of 162 timely warnings. Two retained 87. For the four-region method the median delay among timely detections was 220 ms. This cannot cover a pickup that starts slipping within a few tens of milliseconds of leaving the table. The screen required the first alarm at least 20 ms before the last available slip marker. This cannot establish how many drops the robot would have prevented. In the separate [moving model](PICKUP.md), confusing soft deformation with lift-off led to 24 premature decisions in 24 trials at 450 N/m. On [human fingertip records](TRACTION.md), assigning 25% extra grip based on an early estimate of friction would still leave 73 of 311 cases short. Reduce the planned lift demand or keep support until the observation is credible. Do not use a slip flag as blanket permission to squeeze.

Keep a supported release as a distinct task. In [one failure](CHECK_SUPPORT.md), an error of 0.088 N in one channel made the hand open on a suspended 10 g object. Test a check against an independent observation of the support. The [light probe](WET.md) also needs a signed release test because a surface can pull on it after the positive reading disappears.

## Allow real corrections and reject dangerous ones

The [Revision C conflict](PERMISSION.md) came from a monitor that was unaware of contact. At 139.50 ms the recorded shoulder request could legitimately change from +4.827 A to −22.523 A. The same reversal in open air is wrong. A second calculation used its own motion plan, a timestamped sample and local observations. It kept the one-code tolerance, accepted all 46 legitimate joint reversals and rejected the two injected free-space reversals. [Try changing which signal lies](index.html#limits).

The calculation also accepted a shared false contact. A physically different measurement at the [elbow](PERCUSSION.md) helped. Its placement depended on the arm's mass distribution. On the tool, [detecting sudden pressure changes](WATCH.md) caught 12/12 abrupt faults in at most 0.10 ms of sampled time. A slow failure could exceed the force screen before the veto. A failed sensor that was already wrong in free air could remain believable.

Even a second position scale can fail in step with the force reading. The [voltage across a moving coil](COIL_MOTION.md) provides a third clue because motion generates a voltage. After compensating for [drift](COIL_DRIFT.md), six simulated joint faults at ±2 millivolts per second stopped within 6 ms. At −5 millivolts per second the tip still reached 0.04346 gf against a 0.0375 gf study ceiling. Slowly disappearing scale counts could escape altogether. Keep a physical travel limit and independent interruption in the design.

A veto is only the first step. Verify actual [source interruption](ISOLATION.md), current decay, motion after shutdown and independent load support. In one [brake comparison](AFTER_TRIP.md), the same electrical stop allowed 1.85 mm or 94.69 mm of drop. Keep the original restart, timeout, protection and hold requirements. No timing, accuracy or shutdown result in this study establishes a safe force for people.

## Compare the installed system

For a 24-axis system and eight copies of the mechanism, [our costing model](COST.md) assigns **$566 per powered pressure hinge** and **$805 per lifting hinge with sideways sensing**. Two opposing single-hinge lifting fingers cost about $1,610 before the supporting arm. Each includes a $239 drive and position allocation, assembly and calibration. These estimates exclude the repositioning fixture. They are not quotes. A multi-joint finger needs more than one hinge.

- **Add $611 and about 126 g per pair for the height drive** with the proposed [custom winding and marks](LEVEL.md). That puts the pair at about $2,221. The catalogue reference costs $2,574 per pair and passed the same 19 cases. The custom texture version costs $2,273. All 24 centred blocks already passed the relative 1 gf change with fixed fingers. Only pay for alignment when the task needs the absolute force as well.
- **Add $119 and about 93 g for a rapid correction path** on the pressure finger when frequent 1–12 ms commands matter. A modeled amplifier and winding passed 23/24 light sequences, 20/24 at 4 N and 16/24 at 10.5 N. The mass estimate uses packaged weight for one part. Rapid correction on a full lifting finger needs its own integrated test.
- **Spend $485 on the separate probe** for a calibrated arm already in place. The smallest modeled touches need its soft suspension and low moving mass. Test the actual upright installation, stray field, light rejection and winding temperatures.
- **Defer the $93 precision conversion upgrade** unless better stiffness recognition changes the motion. The upgrade cut the 95th percentile error in estimated stiffness from 19.7% to 4.3% but saved zero lifts on two fixed schedules. Taking another 240 ms to load the fingers saved nine of twelve in one separate comparison.

At the original accuracy goal for a 1 gf change, [each $1,000 of catalogue pair cost](GRIP_PRICE.md) corresponds to 1.2 qualifying objects with fixed heights, 7.4 with marks and 4.9 with texture. If the job requires the change alone, fixed heights already meet all 24 cases. At 0.25 gf the fixed design made 15 of 24 changes against 11 with marks. But only one fixed grip also held both absolute levels. These comparisons weight the simulated objects equally.

The [larger cost comparison](COST.md#the-whole-robot-costs-more-than-the-quoted-axes) starts with a 24-axis example. Including eight lifting hinges and one probe gives about $23,453 before the separate height drives, brake prices, full structure, battery and validation. A shared calibration setup in the same study adds about $3,470 once, or $434 each if split over just eight builds. These estimates make a one-off build substantially harder to justify.

For simpler tasks, compare a [published $150 parallel gripper](https://arxiv.org/abs/2602.10013v2) first. In the authors' calibrated 1 N task the reported standard deviation was about 6 gf on loading and 8 gf on unloading. A low purchase price and a wide force range are compelling if the task can tolerate that variation. The published system has actual measurement evidence. Our more expensive concept still has to earn its cost with independent tests.

[Change cost assumptions](index.html#cost) · [Parts, work and quantities](../../../revc/force/shop.csv) · [Matched performance per $100](../../../revc/force/evidence/shop_tasks.csv)

## How close does this come to a hand?

The [3,528 human lifts](HUMAN.md) we analyzed had a median holding grip of 4.27 N. That makes the 4–4.5 N tests relevant. The median peak was 6.10 N and the 99th percentile reached 18.27 N. The original 7.65 N sensing range would miss at least 1,224 peak events. The median time from both fingers touching to lift-off was 394 ms. Our two [shape](CALIPER.md) and [stiffness](PROBE.md) checks alone add 870 and 585 ms before the lift. Reapplying them on every grasp is too slow for many tasks.

A useful comparison is to remember the last successful grip, then check whether the object has changed. Test a roughly 12 N sensing range with higher transient capacity before making a strength claim. Those are proposals informed by the distribution. The published [WAY experiments](https://doi.org/10.6084/m9.figshare.c.988376.v2) measured ordinary lifts by twelve people. They did not test the smallest perceptible force or the limit of human strength.

Real robots also show why we need an external reference. In our [reanalysis of public NIST measurements](METROLOGY.md), a hand reporting a mean force magnitude of 0.42 N corresponded to a stand mean of 3.58 N in one nominal 1 N run. The clocks differ. In [Kim and colleagues' separate tests](https://arxiv.org/pdf/2605.01434v2), the in-hand pinch error was 3.3–5.6 gf, while external indentation had a different task and reference. Neither comparison establishes that a simulated hand beats a working one.

**We have a plausible route to precise components of dexterity.** A freely moving hand also has to find the part, select safe contacts, redistribute loads among fingers, keep its grip during rotation and recover from an unexpected disturbance. These remain separate engineering problems.

## The experiments that would most change the recommendation

Physical work requires separate authorization and the existing [verification gates](../../../VERIFICATION.md). The following tests define priorities for a future program.

1. **Measure two loaded contacts independently.** Use synchronized, calibrated force and displacement references on both sides. Compare the same 1 gf request and an unchanged command. Vary orientation, friction, centre of mass and surface stiffness. Record each normal and tangential force, motion, contact loss, stroke and the actual load path. A mismatch after alignment would redirect effort toward mechanics and calibration.
2. **Try to disprove the smallest touch.** Measure initial impact, the entire hold and signed release with a reference that resolves the proposed 0.00625 gf tolerance over the actual bandwidth. Include a flat surface, a curved one, heat, tilt, vibration and wet or sticky contacts. A quiet 80 ms average alone cannot establish the peak.
3. **Separate unintended motion from sensor failure.** Challenge independent current and contact observations, calibration at startup, pre-existing sensor faults, timing and missing power. Measure current after a stop, travel until the arm settles and continued mechanical support. Failure here blocks physical use regardless of tracking performance.

The [replay and experiment guide](../../../revc/force/README.md) separates recorded hardware descriptions, executed software, analytical limits and numerical mechanisms. The [source register](SOURCES.md) identifies publications, public records, data checksums, examples and licenses. Keep the bad cases. They distinguish a controller that follows its own sensor from one that changes the force at the object.
