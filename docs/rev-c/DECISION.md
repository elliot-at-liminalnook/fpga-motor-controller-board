# Put one controller per motor near the base of the limb

**Develop the nearby, replaceable drive first. Keep a purchased drive as the cost benchmark and paired programmable logic as the timing alternative.** Put four drives by a gateway that schedules commands, with a processor for each motor. Give each drive a way to stop switching independently. Give each weight-bearing joint a mechanical way to support its load if the drive or its shaft fails.

**Resolve the [command conflict](COMMAND-FIT.md) first.** The independent torque check would reject the first millisecond of the ordinary lift. It expects a smooth ramp while the arm makes quick local corrections. [Compare the requests](decision.html#permission/start_shoulder) and keep the protection. Test which controller can authorize a real retreat and still block an erroneous reversal.

This is a recommendation for the next design experiment. Revision C has no circuit board. The [earlier boards](../../board/rev-b/HANDOVER.md) and all [release gates](COVERAGE.md) remain on hold. The [plain-English guide](GUIDE.md) explains the terms.

[Follow one command or fault](SYSTEM.md) · [Explore the arm and cost](decision.html) · [Explore the FPGA and circuit tests](review.html) · [Check the math](FINDINGS.md) · [See which interfaces ran](BOUNDARIES.md) · [Reproduce the evidence](../../revc/README.md)

## Why I would keep the electronics off the moving arm

A robot can weigh less overall and still spend more energy lifting a hand. In the [matched installation](ROUTED-ARM.md), moving the cards onto the motors saved 150 g across 24 drives. It put 761 g more on this particular moving arm. The estimated electrical energy of the same lift, pause and return rose from 7.90 J to 14.38 J. The shorter 68 ms rise tripped the shoulder and left the hand 133 mm off target. A cabinet worked but used 8.95 J on the ordinary motion and added 2.31 kg to the installed drives.

The example uses a 40 cm arm with four finger drives, a 97 ms rise, two driven joints and a stiff 26.1 V source. The [operating audit](OPERATING-AUDIT.md) varied voltage and winding inductance. The nearby placement saved 44.5–45.1% of drive energy on the ordinary lift across all six pairs. Both fixed placements used the entire position-disagreement allowance at 68 ms. Treat the fast motion as a stress case.

A light arm with one finger narrowed the energy difference to 2.66 versus 3.64 J. Real mass distribution, motor selection and duty can change the result. Preserve the motor-mounted option for simpler mechanisms.

## Why give each motor its own processor?

The [matched joint tests](SHORTLIST.md) gave the processor and paired programmable logic almost the same result on the loaded heavy joint. The difference in tracking error was 0.3 percentage points. A springy load increased the processor’s error by 71.5 points. Both controllers missed a [tiny fingertip adjustment](decision.html#joint/P_small). These simulations point to the transmission, force measurement and feedback as the next places to look for better precision.

Separate processors save an estimated $40 per motor on the first 24-drive installation. A control processor fault also affects fewer axes directly. Keep paired logic as the alternative if a processor cannot meet the timing requirements with all services active. The [test limits](BOUNDARIES.md) explain which functions actually ran.

## What each part should do

| Part | Job | Consequence if it fails |
|---|---|---|
| Robot computer | Plan the motion, balance and interaction of the whole robot. Send short, timed commands. | Replace stale intent with a joint-specific response. A support joint needs a controlled transfer to independent support. |
| Gateway near a limb | Deliver times and commands to four replaceable drives. Collect diagnostic data without delaying motor control. | A fault can affect the group. Avoid putting indispensable supports behind the same gateway, power interruption or stop path. |
| Motor processor | Switch the motor phases in sync with rotor position. Regulate current and validate sensor timing. Compare the motor angle with the actual joint position. | Stop on expired authority, a bad sample or a detected control fault. Require a startup test and a fresh manual restart. |
| Independent protection | Check current, supply, clock and actual pulses. Remove permission even if a processor freezes. | A stuck transistor can keep conducting. Reserve a separately verified interruption and energy path. |
| Power system | Measure current at the pack and branches, assign limits, protect wiring and absorb braking energy. | A turning motor can keep a disconnected supply live. Check both sides of the disconnect. |
| Mechanical support | Carry a suspended load when torque disappears. Provide a path around a broken drive shaft if its loss would drop the load. | Brake travel and shock matter even when the brake can hold the final static weight. |

The [network study](FLEET.md) and [failure groups](CONTAINMENT.md) describe why this division matters. The proposed motor processor is a 168 MHz microcontroller. The command model sends a trajectory point each millisecond. The arm model supplies two position corrections per millisecond from a simulated host. The [queue audit](REACTION.md) took 2.05–3.00 ms to begin returning a new correction through the regular network schedule. Keep the fast correction local. The present [monitor](COMMAND-FIT.md) cannot accept the arm’s reversal pattern. A field-programmable gate array (FPGA) is a chip whose internal circuits can be configured for precise parallel timing. The tests support keeping compact independent timing logic in contention. They do not establish the final chip, wiring, part count or timing closure.

## What the robot can ask for

Keep the [owner's current goals](../../REQUIREMENTS.md) of 30 A continuous and 60 A peak on the heavy drive. The simulations use phase amplitude. Motor current, battery current and joint torque are different quantities. The 12-to-1 gearbox can produce the example effort with 40 A where an 8-to-1 gearbox needs 60 A, subject to actual losses and speed. Neither gearing proves the 60 A hardware goal.

- **Ordinary motion.** The [nearby arm](ROUTED-ARM.md) tracked the 97 ms lift and return with 1.33 mm peak error. Electronics on the motor did slightly better on that move and used more energy. The faster fixed placements reached the full modeled angle allowance.
- **Brief effort.** With the other heavy drives moving at 20 A, the [24-drive calculation](FULL-OUTPUT.md) reserves 138.75 A upstream for two 40 A requests, 141 A for one 60 A request and 168.5 A for two. The assumed source budget is 142.5 A. Two 60 A requests fit when the others hold at 30 A. Moving all eight heavy joints at 30 A already needs 161.5 A before any burst. Duration and recovery depend on heat and available voltage.
- **Contact.** A [slow search](APPROACH.md) at 0.12 m/s reached five hidden barriers with peaks of 8.28–9.34 N. A stiff barrier at 24 mm raised the peak to 28.32 N. A silent force sensor allowed a sustained push near 70 N. These simulations establish no human contact limit.
- **Forced motion.** At 26.1 V the [voltage estimate](SPEED-LIMIT.md) allows about 19.78 rad/s with no requested current and 15.35 rad/s at 60 A. At 24 rad/s the original processor loop produced about 39 A of braking current on a zero request. Early shutdown stopped that flow. At 30 rad/s the motor still returned 180 W with all switches off.
- **Power loss.** The [timing scan](CUT-SCAN.md) found 33.53 mm of hand movement with intact brakes, a 3 ms delay and fast coil response. Changing the shoulder backup reduced this to 28.64 mm. With broken main shafts and an 11 ms delay the 300 ms scan reached 65.87 and 54.30 mm. A separate slow-coil case reached 161.19 mm in the first 120 ms and **228.67 mm** when we kept watching for 300 ms. The [electrical shutdown run](ARM-LOSS.md) also failed one numerical sensitivity check.

These examples use assumed loads, feedback, stiffness, contact and temperature. The motion tests do not include a complete battery or cooling system. The timing scan used an earlier cable inventory. Keep [electrical shutdown](REJECTION.md), [mechanical support](LOAD-PATH.md) and [continuous heating](REPEAT-HEAT.md) as separate obligations.

## When buying the controller wins

**For a small run, investigate buying first. For a product, advance the custom architecture only if its missing functions justify the extra engineering.** A price comparison alone cannot qualify either stop path. A purchased motor controller also needs sensors, a way to enforce power limits, a separate stop, wiring and support for the load.

| Option for 24 motors | Estimated installed electronics | Mass | Why it stays in consideration |
|---|---:|---:|---|
| Individual processors at the limb base | $9,913 | 11.50 kg | Lowest cost in the comparison and low moving mass |
| Same, separate power feeds | $9,917 | 11.85 kg | Helps contain branch failures at a small cost |
| Individual processors on the motors | $9,967 | 11.35 kg | Lowest steady input of these custom choices and short motor wires |
| Paired FPGA near the limb | $10,879 | 12.44 kg | Precise parallel timing if individual processors cannot keep up |
| Purchased moteus-c1 and x1 at the motors | $11,591 | 11.34 kg | Could avoid much of the development effort if the protection gap closes |

The [matched comparison](INSTALLED-CHOICE.md) uses eight light, eight intermediate and eight heavy drives. At the assumed 1,791 W of joint output, the nearby processors draw 2,798 W and the motor-mounted processors draw 2,788 W. A 10 W steady difference and a 6.47 J difference per simulated arm cycle describe different jobs. The actual mix of holding, moving and impacts can change the ranking.

The purchased estimate includes $158.41 per motor of extra interfaces. At **$88.49** the recurring costs tie for one 24-motor robot. If building also costs $100,000 more up front, the custom option first recovers that difference at **57 robots** under the assumed price breaks. At that volume its margin across the whole order is only $434. Just $20 in [additional custom hardware](SHORTLIST.md) per motor moves recovery to 79 robots. Use the [cost controls](decision.html#layout/region) to test a different volume. No supplier quoted these totals.

The partial subtotal for the nearby design is $19,452 and 57.94 kg. It includes 17.36 kg of brake bodies without their price. A $50 difference on each of 32 brakes changes the bill by $1,600. Structure, extra gearing and remaining pack hardware are outside the subtotal. We need actual mounting and support choices before treating the estimate as a robot budget.

### Where the moteus-n1 fits

The [n1 comparison](COMMERCIAL.md) makes sense for an intermediate joint. Its advertised peak cannot establish sustained heavy-joint performance. A [cooled x1 model](REPEAT-HEAT.md) handles 20 to 40 A on the geared heavy example, yet exceeds its temperature envelope for 200 ms at 60 A every ten seconds from a 30 A hold. This test assumes a 37.8 V supply, 40 °C air and a particular fan. The [interface review](BUYER-INTERFACE.md) found no demonstrated external stop independent of the drive processor. A verified solution to that problem plus a realistic adapter price would materially change the decision.

## Which engineering choices deserve the next experiment?

| Decision | Starting point | What would change it |
|---|---|---|
| Drive size | Keep one command and diagnostic format. Size sensing and power for three different jobs. The [switch comparison](STAGES.md) favors discrete switches at high load and an integrated pair on the light joint. | A common size saves enough test and stocking effort to outweigh excess cost, heat, noise and carried mass. |
| Feedback | Use differential rotor position for commutation and a separate absolute reading after the gears. Require an independent starting reference. Use a force sensor where actual force matters. | The [starting angle test](SHAFT-WORD.md) missed a whole motor turn and left a 136 mm hand error. A third source of position information or a different mechanism may be necessary. |
| Current control | Start with a 20 kHz field-oriented control loop and 60 kHz switching. Carry fractional timing forward and align measurements to switching. Keep the [magnetic sensor](MAGNETIC.md) alternative. | A change of just 10 nanoseconds caused an error in the [hot switch test](HOT-PATH.md). Prefer whichever acquisition path meets error and drift limits across temperature and load. |
| Compute | Give each motor a processor. Keep separate logic for timing and protection. Reserve distinct counters for motor motion and network time. | The [timer conflict](COMBINED-PINS.md) has a proposed reassignment. If the complete processor misses deadlines with all services active, compare [paired logic](COMBINED.md) again and separate indispensable supports. |
| Communications | Use a switched Ethernet link per group of four. Give motor traffic priority. Keep independent stop authority. | The [48-motor schedule](FLEET.md) used 492 µs for the full modeled stream. EtherCAT with independent local transfers used 776 µs. A [separate simulation](SYNCHRONY.md) kept the spread under 5 µs using staggered sampling. The real controller, network and clock still need one combined test. |
| Supply and gearing | Compare nine series groups, 26.1–37.8 V at the source, with 12-to-1 heavy gearing. Meter signed current at the source and branches. | Actual low voltage, backlash, winding inductance, manual movement or high speed could favor [other gearing](GEARBOX.md) or a [different source](RAIL-CHOICE.md). Test the voltage at the drive. |
| Thermal limits | Track heat in each drive and winding. Reduce effort after heavy use while maintaining a separate absolute shutdown. | A [repeated pulse model](REPEAT-HEAT.md) can rank cooling options. Only measured heating, cooling and sensor error can justify a recovery rule. |

### The controller must know when to stop trying

In a [slower approach](PROGRESS.md), a joint-motion alarm reduced the 70.79 N peak to 21.26 N when the force sensor returned zero. It also withdrew on two of nine unobstructed slow moves. It missed a wall as the target slowed. Keep the diagnostic, direct sensing and an independent limit on the consequences of contact.

A live processor can keep repeating a stale electrical command. The [clock monitor](CLOCK.md) and [pulse monitor](REPEAT.md) address different failures. A shared measurement error can fool both current readings. The [FPGA experiment](COMBINED.md) applied nearly 30 A on a 15 A request when both readings were halved. Keep an independently scaled electrical cutoff.

## What actually ran

The [digital loop](BOUNDARIES.md) runs control logic in Verilator. It returns simulated encoder signals and current samples after the switches and winding model move the joint. A separate experiment used motulator for the plant. The flexible arm runs two compiled control programs as emulated processor instructions. The host, timing delays, sensors, switches, mechanical compliance and brake contacts remain models. Detailed circuit solvers cover selected electrical transitions separately. The commercial comparison uses published material and models. No physical comparison ran.

The [coverage matrix](COVERAGE.md) keeps all ten release gates open. Reproducing a missed fault confirms the test works. It leaves the fault open. The [review guide](REVIEW.md) explains which recordings belong to each experiment.

## Resolve these risks before committing to hardware

**Start with the consequences of losing control.** No layout, order, fabrication or hardware operation follows from this study. The next offline comparison should try to disqualify the preferred architecture cheaply.

1. **Stop the electrical fault in time.** The [reversed angle tests](ARM-TRIP.md) reached 72.85 A with the earlier cutoff. An earlier trigger and a modeled 440 ns total response reduced the worst simulated peak to 70.65 A. The separate upper calculation left only 27 mA below a provisional 72 A ceiling. The [166 ns figure](TRIP-PAIR.md) covers just the sensor allowance in one low-inductance case. Match the actual winding under load, sensor tolerances, switch delays and independent power interruption. Reject any design that trades away necessary protection to keep a normal 60 A request.
2. **Give returning energy a destination.** Keep local storage, voltage shutdown and a supervised shared energy sink in the comparison. In the [feeder test](FEED-STOP.md), doubling wire current dropped the number of viable settings from seven of 50 to zero on the nine-group system. During a separate [60 V disturbance](DAMPING.md), changing gate resistance from 3.3 to 4.7 ohms reduced one spike from 100.67 to 92.22 V. Current return geometry changed the result substantially. This disturbance is a fault study, separate from the proposed operating voltage. Test battery rejection, a broken connection and forced motion together.
3. **Keep a loaded arm supported.** Define acceptable hand travel, joint travel and shock for the robot. Include broken shafts and support delays in the same electrical and mechanical run. Verify that the substitute load path survives the force. If the limb cannot tolerate the modeled travel, change the mechanism before refining the controller.
4. **Verify motion and precision across faults.** Resolve the [two conflicting command formats](COMMAND-FIT.md) on the ordinary lift first. Require correct phase order, starting position, force calibration and restart authorization. Repeat the low-current, hot-switch, timing and jam cases with realistic tolerances. Include a test in which measurement and control make the same mistake. One favorable current estimate cannot establish touch force.
5. **Match the actual robot and production volume.** Supply the duty cycle, inertia, contact task, cable routes, cooling surface, independent support and expected quantity. Price the missing interfaces and support. Compare the commercial and custom finalists on the same jobs again.

Under a separate future hardware authorization, the highest-value measurements would be winding inductance under load, switch and detector timing, true fault current and voltage, brake travel and shock, thermal response and calibrated output torque. No physical measurements were made in this study.
