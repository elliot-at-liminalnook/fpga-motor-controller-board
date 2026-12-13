# Project state · December 13, 2026

[Power and protection](revb/RECOVERY.md) · December 13 follow-up covers switching in both directions, independent shutdown and loaded joints during power loss. All physical gates remain open.

**[Revision B implementation checkpoint](revb/RESULT.md) is on engineering hold. Revision A remains on engineering hold.** No physical performance, protection, manufacturing yield or human-contact safety has been established. No purchases, fabrication, programming or powered work.

[Read the plain-language guide](docs/rev-b/GUIDE.md) or [explore the design](docs/rev-b/review.html) locally. Change the grip, joint count, recording depth or current to compare the tradeoffs.

## December 13 engineering run

[Startup proof](revb/RECOVERY.md#sensor-dropout-during-stop-proof) now rejects either feedback dropout across the stop test. Fresh internal timing checks passed for both defaults and the loaded H build.

The owner requested offline debugging and optimization through 08:00 EST (13:00 UTC). [Follow-up evidence](revb/RECOVERY.md) covers paired damping and clamp tests, restart, recorder, encoder, power grants and support. [Full-cycle monitoring](revb/CONTROL.md#between-control-samples) found a 249 mA settled peak at a 50 mA H request. [Early reversal](revb/CONTROL.md#the-first-two-milliseconds) reached 1.644 A with experimental correction. The default FPGA fixture remains correction-disabled.

| Area | Latest evidence and remaining limits |
|---|---|
| Switching | [Symmetric gate bias](revb/STORAGE.md#both-gates-on-the-same-supplies) with 15 Ω stayed below 120 V in four full-pack simulations. Reverse stress remains unresolved. [Diode recovery](revb/STORAGE.md) puts ordinary switching margin in doubt even at 30 A. The original 64 storage groups remain unresolved. [A separate study](revb/STORAGE.md#closing-the-numerical-gaps) obtained 24 numerical comparisons and supports testing switch damping. [Shared inductance](revb/STORAGE.md#a-smaller-voltage-spike-can-hide-unwanted-turn-on) can still produce unintended conduction. [Gate return simulations](revb/RETURNS.md) exposed 23.41 A of unintended idle channel current with 5 nH shared. A separate ideal return with fast fault shutdown drove the model past its 150 V rating. [Partial return simulations](revb/RETURNS.md#a-practical-return-tap) favor testing 10 Ω with a short loop. The [earlier fault retries](revb/RECOVERY.md#resolving-incomplete-switching-simulations) resolved three numerical gaps under different assumptions. |
| Independent protection | [Both stop contacts](revb/RECOVERY.md#startup-contact-proof) must prove inhibition. The passive pull-up alone missed the [shutdown budget](revb/RECOVERY.md#can-shutdown-beat-the-sensor-range). The [held-clear trial](revb/RECOVERY.md#independent-latch-and-a-stuck-clear-input) prevented modeled restarts. [Separate discharge](revb/RECOVERY.md#capturing-short-trips) caught 2 ns plateaus but missed shorter events. [Coincident clear](revb/RECOVERY.md#reset-and-trip-arriving-together) exposed a restart race. A smaller memory fixed tested cases but has little timing margin. Physical protection remains unverified. |
| Loaded joints | [Mid-tick expiry](revb/RECOVERY.md#deadlines-between-motion-ticks) now revokes release even on peer traffic. [Support logic](revb/RECOVERY.md#acquisition-age-in-the-support-guard) checks acquisition age. [Initial failure](revb/RECOVERY.md#faults-before-the-first-transfer) latches off the affected software channel. [Fresh commands](revb/RECOVERY.md#fresh-commands-across-support-release) require a new handle. [Counterbalance](revb/RECOVERY.md#backlash-and-overbalance-after-power-loss) can reverse travel at light load. Longer supervised waiting is experimental. |
| FPGA | [Rebuilt after the sensor fix](revb/evidence/sensor-routes.json). Six of seven seed 2 checks passed. [Replay](revb/evidence/sensor-replay.json) passed 15 steps and reproduced 24,816 plant rows including the separate transient study. Nominal-range H with correction had only seven calibration segments. [Earlier placements](revb/RECOVERY.md#timing-after-integrating-support) retain all rejected cases. No external timing claim. |
| Sensing and motion | [Commissioned limits](revb/RECOVERY.md#commissioned-motion-limits) survive caller edits. [Late commands and reversals](revb/RECOVERY.md#late-motion-commands-and-index-reversals) now respect remaining segment time and require the index on return. [Feedback checks](revb/RECOVERY.md#feedback-validity-before-motion) reject out-of-range state and repeated timestamps. [Motor selection](revb/CONTROL.md#motor-matching) affects ripple and response. [Gain scaling](revb/CONTROL.md#gain-scaling-tradeoff) worsened some peaks. [Wide H](revb/RECOVERY.md#wider-acquisition-without-raising-a-current-limit) remains experimental. |
| Pack limits | The [shared grant ledger](revb/SHARED.md) prevents overlapping old and new allowances in 729 delivery histories. [Expiry trials](revb/SHARED.md#expiry-with-current-still-flowing) now reserve polling and settling time. Physical enforcement and response remain open. |
| Shared braking | [Simultaneous stops](revb/SHARED.md#when-a-shared-brake-can-save-money) may consume most of the savings from sharing. Retain local energy handling on each branch. |
| Energy and cooling | [Precharge](revb/RECOVERY.md#startup-and-total-installed-cost) rejects backfeed and stale proof. [Supply loss](revb/RECOVERY.md#losing-the-battery-while-braking) can cause undervoltage before standstill. [Local switching loss](revb/STORAGE.md#local-heating-in-the-switching-transistor) raises the dual 30 A frame estimate to 122–128 °C at elevated resistance. |

Remaining priorities include integrated faults, support timing and installed energy cost. Run heavy jobs serially. Reserve the last 20 minutes for checks and a local held archive. The historical A failure record remains in force.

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
