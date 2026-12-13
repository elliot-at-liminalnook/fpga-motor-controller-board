# Project state · December 13, 2026

[Power and protection](revb/RECOVERY.md) · December 13 follow-up covers switching in both directions, independent shutdown and loaded joints during power loss. All physical gates remain open.

**[Revision B implementation checkpoint](revb/RESULT.md) is on engineering hold. Revision A remains on engineering hold.** No physical performance, protection, manufacturing yield or human-contact safety has been established. No purchases, fabrication, programming or powered work.

[Read the plain-language guide](docs/rev-b/GUIDE.md) or [explore the design](docs/rev-b/review.html) locally. Change the grip, joint count, recording depth or current to compare the tradeoffs.

## December 13 engineering run

The owner requested offline debugging and optimization through 08:00 EST (13:00 UTC). [Follow-up evidence](revb/RECOVERY.md) covers paired damping and clamp tests, restart, recorder, encoder, power grants and support. [Full-cycle monitoring](revb/CONTROL.md#between-control-samples) found a 249 mA modeled peak at a 50 mA H request. The default FPGA fixture remains correction-disabled.

[Loaded-axis commands](revb/RECOVERY.md#fresh-commands-across-support-release) now require a fresh session after release. [Failed initial proof](revb/RECOVERY.md#faults-before-the-first-transfer) now latches off the affected channel in software. The longer supervised wait remains experimental. [Feedback checks](revb/RECOVERY.md#feedback-validity-before-motion) now reject out-of-range state and repeated encoder timestamps. The [startup contact fix](revb/RECOVERY.md#startup-contact-proof) now rejects a permission outage as proof of a stop test. Both default profiles passed [seed 2 timing](revb/evidence/proof-default.json). The earlier clean build matched the [pre-contact fixture](revb/evidence/recorder-clear-timing.json) byte for byte. The [motor sweep](revb/CONTROL.md#motor-matching) confirms a ripple and tracking tradeoff. Run only one heavy task at a time. [Combined shutdown timing](revb/RECOVERY.md#can-shutdown-beat-the-sensor-range) rejects reliance on the passive pull-up. [Support transfer](revb/RECOVERY.md#stale-support-feedback) now checks stale data. The [gain test](revb/CONTROL.md#gain-scaling-tradeoff) improved average scores but worsened some peaks. [Extended H sensing](revb/RECOVERY.md#wider-acquisition-without-raising-a-current-limit) is experimental. [Precharge](revb/RECOVERY.md#startup-and-total-installed-cost) now rejects backfeed and stale proof. [Loaded motion](revb/RECOVERY.md#block-motion-until-transfer-is-confirmed) now requires fresh support transfer in the Node model. [Experimental placement](revb/RESULT.md#december-13-experimental-timing-follow-up) passed three seeds per variant and retained rejected cases. [Supply loss](revb/RECOVERY.md#losing-the-battery-while-braking) can cause undervoltage before standstill. [Thermal budgeting](revb/RECOVERY.md#thermal-budgeting-with-two-loaded-axes) is a simulation candidate. Remaining priorities include integrated faults, support timing and the cost of the installed energy system. Reserve the last 20 minutes for checks and a local held archive. The historical A failure record remains in force.

## Read in five minutes

1. [Vision](PRODUCT-VISION.md) and [owner choices](DECISIONS.md#owner-review). Low-torque interaction and usable high torque take priority over rpm.
2. [Architecture](ARCHITECTURE.md). Two ranges with common commands. [Compare existing heavy drives](docs/rev-b/COST.md#should-we-build-the-heavy-controller) before committing to two custom boards. The middle range is an experiment on paper.
3. [Torque evidence](docs/rev-b/TORQUE.md), [failure register](docs/rev-b/AUDIT.md) and [next run](REV-B-PLAN.md). Start by challenging switching stress, sensing and loss of braking. Use provisional inputs and retain all release holds.

| Baseline | Established | Boundary |
|---|---|---|
| B candidate 59c5ca1 | Offline dual motor control, independent decoders, encoder faults, switching and thermal simulation, FPGA fit, single-leg schematic. | [Small-current behavior](revb/CONTROL.md), [bridge](revb/BRIDGE.md), energy handling, physical support and external timing remain open. |
| B planning | [Numerical screens](docs/rev-b/RESULTS.md) for current, sampled control, heat, power and network sizing. [Review checks](VERIFICATION.md) are repeatable. | See [implementation checks](revb/README.md). No production layout, complete device image or measured result. |
| A integrated code 93bbe87 | Host drove two simulated motors. 25K placement met the specified 36 MHz clock. 101/110 command exits zero, including independent continuations. | **make check failed** at command 23. [Nine failures](board/dual/REGRESSION.md) and successful tests exposing hazards both matter. |
| A review d4bed7c | Routed candidate R, clean project-profile board checks and 543 placements. [Full record](board/STATUS.md) and [backup instructions](docs/rev-b/BASELINE.md). | Switching stress even at ordinary current, driver, sensing, braking, recovery, heat, process and timing holds. Never submit. |

The root documents govern B. Paths below board, fpga, host, sim and tools describe A or earlier work. The [engineering audit](docs/rev-b/AUDIT.md) is the bridge. Older dates, speed-first language, part choices and register maps do not set B requirements.
