# Commands reach twelve switch outputs through the existing digital controller

**Both motors passed the scripted wiring and startup test.** A rejected encoder message stopped motor B alone. Removing communications from A expired its command after 5 ms and no new command could restart it on its own. These tests exercise digital paths. A moving motor needs a separate power and mechanical model.

## What executed

The [trial wrapper](../../revc/rtl/node.sv) instantiates the [unchanged two-axis controller](../../revb/rtl/pair.sv), its fixed-point field-oriented control arithmetic, multiplier self-test, sine table and pulse-width modulation (PWM). The H configuration limits the requested torque-producing current to 30 A. A request of 60 A cannot exercise 60 A through this controller. Continuous heating and phase peaks are separate questions. The correction table is disabled in this test.

[Verilator](https://verilator.org/guide/latest/) executed 844,994 clock edges. The [scripted source](../../revc/test/node.cpp) returned six different balanced currents as individual bits, moved both encoder patterns in opposite directions, and presented every one of 40 diagnostic bits individually. The [record](../../revc/evidence/node.json) contains tool, input and result identities.

| Event | What the model observed |
|---|---|
| Before grant | Old commands discarded, both PWM groups idle |
| Stop, restart key and grant | A new command on both channels was necessary |
| First fresh commands | All twelve outputs switched during the run. The shortest uncommanded gap between opposing transistors was 25 clock periods, 694 ns. The configured count is 24 plus a re-entry cycle. |
| Encoder corruption | One channel stopped. Good frames did not restart it. |
| Command expiry | Motor A stopped. Further writes alone did not restart it. |
| Repeated joint sequence and stuck phase stream | Both were flagged. This test injected them after shutdown. |

## The integration adds latency and has explicit limits

- The [pin binding](../../revc/evidence/pins.json) maps 42 used and 22 inactive signals. The [test generator](../../revc/pins.py) uses independently specified electrical balls on the controller side and the physical carrier contact names on the plant side. It models the buffer paths as pure logic. The [wiring checks](BOUNDARY.md) run before the executable test.
- The 50 MHz oscillator, frequency conversion to 36 MHz, power-on reset timing and input/output delays are idealized. The trial models a synchronous internal 36 MHz clock. The 18 MHz sample clock is a registered divide by two. There is no measured timing margin, metastability model or complete placed FPGA.
- [Current conversion](RECEIVERS.md) uses separate filters for all six phases. The wrapper latches the group at carrier tick 876, writes ten words at 877–886, commits at 887 and starts arithmetic at 900. Commands update at the following valley about 25 µs later. The effective current sample is already about 11.4 µs old at arithmetic start. The average effect over a whole subsequent pulse period can arrive later than its first changed edge.
- The [encoder channel](../../revc/rtl/serial.sv) uses a provisional 1 MHz serial clock. It reads a 16-bit output angle, an 8-bit rolling sequence and an 8-bit cyclic redundancy check using polynomial 0x07. It compares the output and motor angle at an ideal 8 to 1 ratio. A two-degree rotor threshold includes transfer time, speed and quantization. It needs validation with a measured encoder, transmission compliance and a chosen protocol. The test starts at the index.
- A synchronous command port replaces network decoding, scheduling and motor identification. One fresh command per channel is required after the [wired restart](PERMISSION.md). The lease lasts 180,000 ticks. The two watchdog pulses share one clock. They show carrier progress, not independent correctness. The diagnostic clock is 2 MHz. Its snapshots can miss brief faults.
- Both physical release outputs remain low. The unmodified control core runs on a bench with no suspended load. No support or torque proof has been invented. The serial monitor converters, communications physical interfaces, calibration store, external event recorder and live mechanical support mechanism are outside this test. The [actual hardware gaps](../../board/rev-b/HANDOVER.md) still apply.
