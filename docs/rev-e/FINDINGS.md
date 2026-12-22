# Revision E · Give a motor a job it can prove it is ready for

**Build one controller interface and several electrical options.** Let the builder choose a motor, describe what it must do and see which measurements and protections the job needs. Run fast responses next to the motor. Give a separate observer enough information to veto a bad response. The most useful feature we found is the ability to explain **why this particular assembly can or cannot do a job**.

The investigation supports developing that controller in software. **No configuration clears the hardware gates.** The results below come from models, executable code, formal checks on selected logic and published data. This study measured no motors and operated no hardware.

[Explore the controller](index.html) · [Try your motor](index.html#fit) · [Inspect a fault](index.html#faults) · [Review the costs](index.html#price) · [Check the evidence](VERIFICATION.md) · [Continue the work](../../reve/HANDOVER.md)

**Have a motor in mind?** [Enter your own specification](index.html#fit/custom). Choose the output type and job first. Leave unknown ratings blank. For three-phase motors, confirm the winding and current conventions before entering electrical data. The form creates a local description for the standalone planner. It never connects to hardware.

## Four results changed the recommendation

| Question | What happened in simulation | What to give the builder |
|---|---|---|
| Can a host computer tell whether the motor is doing the right thing? | With identical host instructions two healthy legs needed **11.116 and 29.292 A** at 21.6 ms. A single prediction must miss at least one by 9.088 A. A separate local calculation stayed within 1 mA across 32 ordinary landings. | Authorize a particular response for a limited time. Check it against the input it actually received. [Replay both legs](LAND-CHECK.md). |
| Can software make an ordinary sensor useful? | The calibrated finger completed **95/96** obstacle trials with an amplified 4 kHz sensor. An offset equivalent to **0.39 gram-force** erased every success. Rechecking zero while unloaded recovered most. A later offset defeated that check. | Supply a guided zero check, drift limits and a reason to stop. Preserve a direct reading beyond the gears for a contact-force claim. [Inspect the sensor](PORT-HAND.md). |
| Can a controller learn a new mechanism? | Personalizing the motion model reduced a 95th-percentile angle error from **4.61° to 0.34°**. Ten of 48 movements hit the 8 A ceiling. Allowing more time avoided normal clipping in the separate scheduling comparison but put 21 of 48 outside the original schedule. | Offer the longer movement to the host and explain the cost. Never silently raise current or change a coordinated deadline. [Movement](SPIN.md) · [Timing](RETIME.md). |
| Is a quick shutdown enough? | On a fresh set of 160 paired sensor freezes, a separate optical check caught the movement. Cutting all drive by itself let **160/160** legs run out of travel. | Make permitted speed and load depend on an independently demonstrated way to catch them. [What stopped the fall](RACK-STOP.md). |

## The same motor can need different answers

A motor drive controls the current in windings. Magnetic force converts part of that current into torque. Gears, flexible cables, friction, the object and where it touches the finger determine what reaches the outside. The controller should distinguish these four numbers on every display and in the recorder.

1. **Requested current** tells us what the controller asked for.
2. **Measured winding current** tells us what the power electronics delivered, within measurement error. A torque estimate also needs a motor model and rotor angle.
3. **Output torque** can be measured after the transmission. Estimating it from the motor imports uncertain friction, inertia, ratio and compliance.
4. **Contact force** needs an appropriate sensor and a known force path. Normal force is pressure into the surface. Tangential force acts along it. A strong normal reading cannot establish that the object is stationary.

This distinction explains why a [gearbox compensation](DELIVERED.md) reduced one 50 Hz tracking error from 47% to 17% and harmed another drive. It also explains why [shear information and remaining travel](GRIP.md) matter on a slipping object. Earlier work found similar limits with both central processors and programmable logic. The [29 translated findings](TRACE.md) record what must be sensed, controlled locally, left to the host or resolved mechanically. Their [machine-readable version](../../reve/reference/needs.tsv) links back to the stable requirements.

## Use a common controller without insisting on one power circuit

| Application | Architecture to compare first | Evidence that could rule it out |
|---|---|---|
| Hand, small geared drive | Low-voltage reversible bridge for brushed motors. Separate load input and shaft sensor. A small local processor owns contact and release. | [Brushed current experiments](CHOP.md) still exceed the proposed current bound when delay or measurement error changes. A coarse stop can spoil a delicate grip. |
| Gimbal, precision arm, small three-phase drive | Three half bridges, a more sensitive current path and a motor encoder. Add output position or a force sensor where the job needs it. | [Setup](INTAKE.md) refused all 12 low-current gimbals on the original range. [More sensitive acquisition](QUIET.md) helps only if it stays calibrated. |
| Wheel, medium joint, direct drive | A common three-phase interface with local torque, motion and damping. Add an inertial sensor for balance and an independent motion reference where movement can harm. Compare an existing drive first. | A [frozen wheel estimate](WHEEL-CLOSED.md) hid substantial torque. A [second physical reference](RIM.md) caught paired freezes but failed when it stopped too. |
| High-demand leg | One fast drive per motor. Separate observer and power permission. Use the 42 V, 12:1 M8325s study for development. | [Reduced target](LEVER.md) of 28.33 N·m through 18 rad/s survived its short electrical comparison. It has no continuous rating. Supply faults and load support remain open. |
| Stepper or integrated commercial servo | Use appropriate winding bridges for a bipolar stepper. Treat a servo with an internal drive as a communication endpoint. | Require its winding convention or protocol, documented limits and independent fault behavior. These paths have no complete E motion demonstration. |

The [motor catalog](MOTORS.md) covers **22 examples** across 15 three-phase motors, three brushed motors, two steppers and two complete servos. The [screen](MOTOR-SCREEN.md) checks electrical headroom. Missing winding data stays unknown. A matching voltage label does not establish compatibility. A [catalog D50 comparison](BUILDER.md) makes the difference visible when a research motor's torque constant is silently assumed for another motor.

**Keep setup independent of the example actuators.** The [offline planner](../../reve/controller/review.py) accepts another motor definition, checks units and winding conventions and explains the missing evidence. The [examples](../../reve/examples) supply jobs and failure cases. Only the [laboratory](../../reve/lab) sees true physical parameters. The controller never imports a simulated hand or leg to decide a real motor's limits.

## Keep the fast loop small and the protection independent

The most useful split is by **when a decision must happen and what it may override**. A legitimate local correction can change current before the next host message. A faulty current sensor can fool two copies of the same calculation. A welded transistor can defeat a perfectly timed command to turn off.

| Responsibility | Working comparison | Why and what could change it |
|---|---|---|
| Check the electrical limits | Separate current and voltage channels, supply supervision and a way to inhibit the gates even without a working processor or its clock | [Earlier phase cutoff](LEVER.md) eliminated 576/576 pre-cut violations at one interference setting. With a longer sensor delay or much lower inductance, violations return. A hardware signal chain has yet to be qualified. |
| Choose winding voltages | A fast Arm processor per demanding axis, using rotor-aligned current control. Keep a fine switching timer and a parallel logic alternative. | The [prepared M7 comparison](PREPARED.md) passed 965/1,008 imposed motions in a 480 MHz study. The [workload](SCHEDULING.md) can still miss deadlines. Move acquisition or voltage selection into logic if the service margin fails. |
| Observe timing and permission | A field-programmable gate array (FPGA) for parallel capture, timing, permission expiry and an independent veto. Compare a separate processor for task-specific checks. | On the [combined wheel design](OBSERVER.md), the small UP5K lost the required reserve. The larger ECP5-25 fit the three implementation attempts. A [dedicated Arm observer](VETO-TIME.md) also looks plausible for a different, leg-specific calculation. They have different jobs. Neither can restore a lost electrical permission. |
| Read optional sensors | Timestamped expansion, local signal conditioning, a service processor where required | The [earlier clock marker](OPTION.md) opened 56/117 candidate schedules. A separate service core on the same chip still shares power and failure modes. It does not count as an independent protection channel. |
| Plan and coordinate | The host selects a previously reviewed local behavior, scheduled targets, per-axis limits and power allocations. The robot power supervisor can reduce or withdraw those grants. | Keep trajectories and gait planning on the host. Report a refused request early enough to replan. An [identical wrong installation](RENEWAL.md) can still fool both ends. |

The [controller source](../../reve/controller) and [executable checks](VERIFICATION.md) cover specific paths. They have not yet run as one complete embedded image. Programmable logic earns its strongest place where it can observe many events in parallel, keep a clock boundary and deny a command. Increasing the size of the FPGA cannot make an unmeasured slipping fingertip visible.

### Give fine timing to the jobs that use it

The [matched clock study](CLOCK.md) changed switching resolution and kept the rest of that comparison paired. With retained rounding error, the fine 4.17 ns setting settled 42 of 64 small steps. The coarse 20 ns setting settled 20. The wider motion screen moved much less. Time resolution, computation latency and current resolution are separate purchases. Compare the actual timer before deciding an entire control loop needs custom logic.

The [current readout](READOUT.md) compares different shunt resistances for sensitive and high-current paths. A nominal 4.88 mA or 48.83 mA per converter count describes a scale. Accuracy needs a separate check. [Temperature mismatch](TRIM.md), switching-edge contamination and biased references survive averaging. Keep raw samples, phase identity, time, valid range, clipping and calibration version alongside the filtered value. Preserve a genuinely independent fast trip even on the sensitive range.

### Give each mechanism the observations it can use

Use the [sensor record](PORT.md) for up to four signed 24-bit readings with identity, timing, sequence, validity and an error check. A 4 kHz amplified force channel is the first comparison for a finger. An inertial sensor plus shaft motion is a better starting point for a balancing wheel. Prefer a motor encoder for commutation and an output reading for transmission deflection. Give a distant encoder a differential electrical link and verify polarity and timing. An absolute reading can locate a shaft after startup. It cannot tell whether a coupling has slipped.

Use [gain and motion fitting](DYNAMICS.md) before adding a learned residual. Only enable friction or vibration correction inside a measured, repeatable band. A correction that worked in one direction may inject energy on reversal. Ask whether a different spring or a direct observation would remove the need for the correction. The [preceding hand work](../rev-c/force/affordable/INTEGRATION.md) and [manufacturing investigation](../../REV-D-PLAN.md) retain the calibration failures and the original ten manipulation families. E reuses selected challenges and makes no new ten-family retention claim.

## Let a builder discover a limit before connecting a load

The [commissioning study](INTAKE.md) linked winding response, direction, angle and a held-out comparison. It produced useful profiles on 84/96 ordinary simulated installations. A [low-current experiment](QUIET.md) recovered the gimbal case on a separate population. Shared mistakes remained dangerous. For instance, using the wrong known mass in both calculations can give an apparently consistent but wrong mechanical estimate.

| Step in the proposed assistant | What it can tell the builder | What it must leave unresolved |
|---|---|---|
| Enter the label and job | Which windings, supply and sensor types the job needs. Flag uncertain line-to-line versus per-phase data. | Continuous and peak limits, insulation, gearing strength, support and allowed travel need independent evidence. |
| Check the stationary machine | Fit resistance and inductance within the tested range. Reject the fit if the measurement is too small, clipped or inconsistent. | An unsaturated measurement cannot authorize high current. The [saturation challenge](GUARD-CHALLENGE.md) preserves false admissions. |
| Compare independent movement | Check pole count, encoder direction and phase offset when separately authorized motion is observable. [Reversed tests](MIRROR.md) help expose some errors. | An unknown fixture scale or common direction error needs an outside reference. No motion test grants itself permission. |
| Offer a movement profile | Estimate inertia and friction, bound gain and acceleration, then check another motion. Flag a slower possible schedule. | No automatic increase in speed, current, contact force, energy or restart permissions. |
| Monitor changes | Track heat, offset, disagreements, lost packets and configuration identity. Preserve evidence across a refusal. | Wrong common references and drift after a zero check still need another observation or a stop. |

A controller may know the motor resistance and still have no basis for selecting safe holding current. A configuration error should say which evidence failed, what it prevents and which independent fact could clear it.

## Check the work at the object and at the supply

| Job | Result worth retaining | Counterexample to keep testing |
|---|---|---|
| Delicate grasp | The amplified remote reading matched the local result in the tested obstacle comparison. | Only 63/96 passed the ±1 gram-force changes with that path. [Slip and clearance](BOUNCE.md) still limit lifting. |
| Arm contact | [Adding travel](APPROACH.md) reduced a slow contact peak by about twelvefold. | The same tip ran out of travel in half the fast collisions. In a [separate retreat](PROVISIONAL.md), lower current still did more positive work. |
| Balance | [Correcting mounting height](HEIGHT.md) improved low-frequency behavior. A fast response near the motor reduced dependence on host delay. | A frozen angle or stale clock can defeat a plausible estimate. [Losing communications](STANDING.md) can require a stop, limited holding or another predeclared response. |
| Leg landing | [Tuning the contact response](RESPONSE.md) improved full passes from 60/64 to 64/64 at 1.2 m/s. The worst final speed fell from 40.1 to 5.70 mm/s. | Peak ground load rose from 310 to 324 N. Only 3/64 passed at 1.5 m/s. The leg with good sensors can still approach too fast. |
| Low-inductance windings | [Finer voltage choice](SECONDS.md) and a different reduction improved headroom for an early trip. | A supply dropping to 8 V after cutoff produced excess current in 306/576 cases. A spinning motor still generates voltage. |

**A 60 A result has to name a winding, a duty cycle and a cooling path.** The [stationary comparison](HOT.md) estimates about 211 W of winding heating at the 60 A operating point. The model favored discrete gallium nitride switches over the silicon comparison at the selected high switching rate. The [return path](RETURN-PATH.md) and [stored charge](SHOCK.md) still threaten component limits. A change in reduction can buy more than a different transistor. It can also make the motor spin fast enough that the supply cannot impose the requested torque.

Treat acceleration, reversal and braking as demands on a common battery and a place to put the returned energy. The [four-axis experiment](QUARTET.md) and [lost sink](RETURN.md) rule out summing independent single-axis peaks. The [branch interruption study](INTERRUPT.md) shows the local switch can become the weak point. Keep explicit limits on both power directions, local energy, shared cable current and thermal history. A [thermal estimate](THERMOMETER.md) helps spend burst time only with credible temperature inputs.

## Coordinate the robot without putting the host in the fast loop

Try a dedicated switched Ethernet network with four independent axis endpoints per group. At 48 motors the [one-switch schedule](REGIONS.md) had the last checked command at 334 µs rounded up, measured state by 448 µs and two recorder replies per axis by 716 µs inside each millisecond. Two switches pushed the last reply to 783 µs. This assumes reserved traffic and specific endpoint service times. A conventional network with arbitrary competing traffic has no such promise.

Keep CAN FD, a faster version of the controller area network, for fewer axes or smaller, slower messages. Retain EtherCAT, an industrial real-time Ethernet option, where existing integration justifies it. Compare equal information and deadlines. The [clock experiment](ARRAY.md) kept simulated updates within 3.071 µs across two million 24- and 48-axis periods under bounded errors. A [slowly misleading clock](DATES.md) escaped normal checks. Require a separate expiry timebase.

The [flight recorder](CAPTURE.md) preserves 150 records through the trigger and 50 afterwards. It can expose selected live samples while retaining the incident for a full read. [Twenty network replays](JOURNAL.md) recovered all 200 records. Under pressure, lose a live sample before sacrificing control or the first incident. Preserve the identities of the motor, calibration, response law and firmware so the host can interpret what happened. Software transfer, boot recovery and physical isolation of shared faults still need a combined demonstration.

## Compare a new drive with a well-configured existing one

VESC, ODrive and moteus already offer substantial motor control and setup capabilities. The [commercial comparison](COMMERCIAL.md) links source code, manuals, cooling conditions, current conventions and price snapshots. We have no physical head-to-head result. The differentiator worth testing is the **combination** of job-specific setup, synchronized sensing beyond the motor, bounded local reflexes, separate evidence of motion and a useful record of a refusal. Offer the planner and diagnostic approach to builders using another drive wherever its interfaces provide the evidence. Mark unavailable checks as missing.

| Cost question | December 2026 study estimate in US dollars | Decision |
|---|---|---|
| First heavy joint comparison, 24 axes | **$268.62 per drive**, approximately **$1,204 per installed controller axis**, $1,614.14 with the studied motor, mechanism and allocated host and fixture | The installed estimate includes $288.72 sensing, $253 support and $267.10 shared costs. It prices a 10:1 proposal. The later 12:1 study, independent checker and revised catch have no complete price. |
| Off-the-shelf drive with one cooling option at that quantity | $159 ODrive S1 with plate, $168 moteus-n1 with fan, $197 moteus-x1 with fan | These drive prices omit task-specific instruments, energy handling and support. Prefer this route where an independent job review can show enough margin. |
| Separate small brushed path | About $101–110 for the drive, $202–217 deployed in the comparison | The motor and hand remain separate. Resolve the current and contact failures before optimizing another dollar of electronics. |

[Change quantities and inspect the basket](index.html#price) · [Price assumptions and selected alternatives](PRICE.md) · [Manufacturer and assembly gaps](SOURCING.md)

The 24-axis alternate drive still has 15 outside supply lines and one unverified stock quantity. An assembly-library listing, a distributor's stock and qualification of a substitute answer different questions. The lowest priced design cannot be treated as an available controller. The cost of a separate support or its removal needs a physical basis. A heavier robot shares infrastructure, but it can lose several axes when that infrastructure fails.

## What would justify implementation?

1. **Close independent withdrawal and energy handling first.** Combine driver return voltage, sensor delay, common power loss, local storage, cable opening, a missing brake path and forced switching faults in one declared installation. Reduce the permitted job or replace the power stage if a single credible case defeats the limits.
2. **Run one complete controller image and observer.** Use the same motor identity, pulse and sensor schedule, local response, expiration, recorder and service load. Include a deceptive common sensor and an error after the last comparison. Compare against an existing drive plus the same outside equipment. Require evidence for its real input and output paths.
3. **Try the smallest useful demonstration.** Start with an unloaded, low-energy motor in the digital test environment, then an independently supported wheel and a force-instrumented finger. Keep the leg as an adversarial load. Do not make builders pay for a leg-class bridge to run an inexpensive finger.
4. **Reprice the tested combination.** Include independent clocks, support, assembly loss, fixture, cables and replacements. Choose custom electronics only when an existing drive plus external observation cannot meet a measured need at lower installed cost.
5. **Leave physical validation to a separately authorized phase.** The [gate register](VERIFICATION.md) identifies the missing evidence. No board development, ordering, programming, powered or physical work follows from this recommendation.
