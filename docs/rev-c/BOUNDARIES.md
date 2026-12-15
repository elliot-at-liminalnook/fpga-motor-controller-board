# The digital controller runs in feedback with simulated motors

**The bench accepts a current request, executes the controller, changes the simulated switches, moves two loads and returns their sensor signals.** It reproduces failures a controller can miss. It does not qualify a complete physical board. The control variants, electrical tests, commercial estimates and mechanical studies have different interfaces. Use the [evidence matrix](COVERAGE.md) for the release consequences.

## Follow one command around the loop

1. In the [moving joint test](MOTION.md), a simulated 2 kHz software task reads the joint angle decoded by the field-programmable gate array (FPGA). It calculates the current request from the target motion, position error, speed and assumed load. Positive and negative requests reach two independent channels.
2. Verilator executes the [logic](INTEGRATION.md) including the control calculation. It checks the available sensor data, accepts a fresh request and generates three complementary switch pairs per motor. A separate [permission model](PERMISSION.md) can disable both bridges. The [combined FPGA experiment](COMBINED.md) uses generated C variants of the control logic for rate and range comparisons.
3. A [circuit and winding model](PLANT.md) calculates the switching sequence, phase voltage, current, magnetic torque and energy. In the motion fixture a compliant transmission couples the motor to a separate load. The actual simulated state drives the next position and current inputs.
4. The simulator generates motor encoder transitions, serial joint positions and bit streams representing phase current. The [receivers](RECEIVERS.md) assemble the observations used by the next controller cycle. The scorer reads separate simulated load and winding states. It can see errors that the controller cannot.
5. The [independent motor test](PARTNER.md) replaces the predicted electrical and mechanical states with motulator’s response every 0.25–1 µs. An added 2 N·m on A for 4 ms moved its final speed by −0.03985 rad/s against a −0.040 prediction. B changed by less than 0.00001 rad/s. This checks feedback on one defined experiment. Other traces use the faster local model.

The original digital test article clips requests at 30 A. A 60 A trial uses a generated change to the arithmetic and request ceiling. The [control comparison](CARRIER.md) keeps the original clamp as a reference. The [preserved B design](../../board/rev-b/HANDOVER.md) and its failures remain unchanged. The simulator has no physical support mechanism and drives no device.

## The later processor experiments use a different path

**The [arm review](decision.html) executes motor software in an emulator.** It uses a separate instance for each motor. The [capture calculation](ARM-CAPTURE.md) and [current calculation](PROCESSOR.md) execute compiled instructions. The host mechanics, position controller, supply, task schedule, switch transitions, sensor transfer, independent shutdown and brakes use models. See the [flexible arm](FLEX-ARM.md) and [cable inventory](ROUTED-ARM.md). The [FPGA review](review.html) uses the logic path above. Neither path includes a complete production electronics design.

**One interface is incompatible.** The [signed torque comparison](COMMAND-FIT.md) rejects the pattern of requests stored in the arm recordings. The arm model uses a local witness of its own request. The separate monitor expects independently authorized ramps. No combined arm trial demonstrated operation with that monitor.

A comparison uses the same installed functions and loading assumptions where stated. The fast FPGA clock tests, processor timing tests, commercial specifications, mechanical tests and isolated circuit simulations cover different configurations. A strong result on one path cannot fill a missing test on another.

## Each shortcut has a consequence and an exit test

| Boundary | What ran or was substituted | Test needed before giving the complete system credit |
|---|---|---|
| Pin map, phase and polarity | The [independent path audit](BOUNDARY.md) compared 4,053 schematic assignments with 4,054 copper contacts. The motor B connector has the opposite phase order. The nominal shunt produces −0.5 mV/A. The FPGA test exercises 42 used signals. | Check the assembled variants against manufacturer pin views and polarity. Verify all routed delays, unused defaults and startup voltages with the actual interfaces. |
| Startup and clock | Ideal clock conversion and a controlled initial state replace oscillator startup. The [stop chain](PERMISSION.md) models the reviewed logic. [Clock qualification](RELOCK.md) is separate. | Establish power sequencing, missing clocks, domain crossings, configuration loss and independent veto with a failed output and a fresh manual restart. |
| Current feedback | The logic consumes six converted streams. The improved trial adds two backup readings per motor from an ideal timed interface. The processor study has different acquisition timing. | Correlate mounted shunts, amplifier settling and saturation, reference drift and coherent errors against independent electrical measurements. See [the timing test](TRIGGER.md). |
| Position and contact | The moving loads synthesize encoder levels and a provisional serial format. Initial alignment is supplied. The tip sensor has modeled delay and range. | Test an actual encoder and cable through motion, noise and a stopped shaft. Demonstrate angle, gear and [force calibration](INTERACTION.md) without using the control estimate as truth. |
| Power switches | Long motion tests use an event-driven bridge. [ngspice and Xyce](RAIL-POWER.md) solve selected transitions with device models. They do not run an entire stroke transistor by transistor. | Match actual geometry, voltage, parasitics and cooling. Repeat the worst [voltage and current cases](DAMPING.md) with bounded errors and characterized instrumentation. |
| Supply and support | The joint bench has fixed voltage and unsupported travel. The [disconnect fixture](REJECTION.md) imposes speed. [Load transfer](TRANSFER.md) uses an idealized support and separate sensors. | Combine supply, branches, energy return, brake and moving joint. Prove load retention through complete loss of power or a broken transmission and bound travel until rest. |
| Per-motor processor | The [compiled motor loop](PROCESSOR.md) executes Arm instructions against a switched motor. The [paired receiver](TWO-COMMANDS.md) uses actual command code with ideal timing, health and delivery. | Demonstrate processor deadlines, memory transfer, interrupt contention, real clocks and [timer allocation](COMBINED-PINS.md) together. Repeat the FPGA’s moving-load cases on that implementation. |
| Communication and logging | [Synchronization](SYNCHRONY.md) is a timing model. [Event capture](REPLAY.md) ran alongside the calculation. The motion fixture supplies local requests directly. The [timed queue](REACTION.md) ran separately. | Integrate the transport and independent event capture. Stress the actual clocks, stalled reader, corrupt chunks, message loss, processor starvation and restart. |
| Commercial comparison | The [purchase analysis](BUYER-RATES.md) evaluates the manufacturer model, current convention and advertised power rules. No purchased firmware drives these motion traces. | Use the same motor, cables, contact, thermal state and timing reference. Obtain independent stop access, sensor and diagnostic evidence before crediting equivalent behavior. |

## Six deliberate mistakes have observable effects

The [motion event data](../../revc/evidence/events.csv) distinguish what the experiment detects from what the drive itself detects. Times are measured from fault application. An automated test that recognizes an escape leaves the product failure open.

| Disposable defect | Independent observation | Controller response |
|---|---|---|
| Exchange V and W motor wires | A’s mean was −8.659 A while digital feedback read +9.922 A. Its motion reversed. | Both continued. |
| Invert all current readings | A winding reached 64.92 A. | Common permission fell at 1.430 ms. Survival is unproven. |
| Reverse the motor encoder | A’s final switch turned off at 13.77 ms. | B continued. A stopped after motion exposed disagreement. |
| Exchange the FPGA V and W output pin pairs | A winding reached 64.80 A. | The phase trip removed both channels after the current rose. The separate [path tests](../../revc/test/test_paths.py) also catch changed pin identities. |
| Delay all six current streams by 120 µs | Startup disagreement rose from 0.079 A to 2.160 A. | Both continued. Repeated plausible data can also hide two frozen positions. |
| Lose a bit in current conversion | At 60 A, [900 of 2,048 vectors](ARITHMETIC.md) missed tolerance. The narrowed two-motor test tripped around 5.15 ms. | Restoring a signed 17-bit difference reduced vector failures to zero. The matched [40 kHz trial](../../revc/evidence/sweep.csv) then delivered about ±60.005 A. |

The [assessment checker](../../revc/assessment.py) independently reads the recorded values for these tests. It also verifies the [clock mutation counts](RELOCK.md). MCY changed 255 logic operations one at a time. Simulation detected 229. A separate output equivalence check covered the other 26 after the specified three reset samples. This narrow result cannot establish complete FPGA coverage. [SymbiYosys proofs](RESERVATIONS.md) apply to specified properties of named blocks.

## Use the artifacts together

Open [the replay](review.html) for movement, current and permission. See [the reproduction guide](REVIEW.md) for time resolution and commands. Run [the C suite](../../revc/README.md) for the recorded experiments, including deliberately broken inputs. Preserve all escaped cases as test obligations for any replacement architecture.
