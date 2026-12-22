# A coarse wheel signal caught the paired freeze

**Keep an optional, separately wired motion comparison for balancing wheels. A withdrawal still leaves a falling machine.** A simple disc and two optical switches could tell the controller that the wheel had turned while the motor's two built-in signals reported a standstill. The [electrical warning](MOVEMENT.md) alone also tripped during a real standstill. The [proposed optical check](RIM-TEST.md) stayed quiet on those wheels.

## Compare distance since any point in the past

The wheel sends a magnetic sector and 3,200 counts per turn. The new sensor would read a second target fixed to the wheel. Each of its 384 transitions covers 0.9375°. If one count advances, add three units. If the new reader advances, subtract 25. Each unit is 0.0375°. Keep the largest accumulated discrepancy since any prior low and since any prior high. This avoids choosing a shared zero, forgetting motion at reversal or losing a slow error between checks.

Withdraw permission when either difference exceeds 44 units, if a sample is missing or if either count makes an impossible step. The [software](../../reve/controller/rim.h) and [hardware](../../reve/controller/rtl/rim.sv) use two small running counts. A separate analysis reconstructs the entire path, unwraps both angles and compares the running maximum minus minimum. They agree through each first trip.

## An extra signal kept the controller out of the wrong quadrant

[All 376 cases](../../reve/evidence/rim-trials.csv.gz) · [By failure](../../reve/evidence/rim-summary.csv) · [Selected trajectories](../../reve/evidence/rim-signals.csv.gz) · [Model](../../reve/lab/rim.py)

The [closed wheel](WHEEL-CLOSED.md) used the two original signals for commutation, which means directing current according to the magnetic angle. It retained its own checks. The extra path could only withdraw. I repeated the restrained and hot cases on lots 8510–8525 and drew wheels 8540–8555 for the other cases. Cases share wheels. The counts below describe simulations.

| Condition | Result |
|---|---|
| 64 restrained, 40 moving with valid signals | No false withdrawals. All moving trials met the balance screen |
| Both built-in readings froze, eight versions per new wheel | 128/128 withdrawals in 2.6–44.15 ms. Largest travel from just before the freeze to the last enabled sample was 1.624° |
| Same freezes without this withdrawal | 127/128 reached 90° electrical error. The new signal gave at least 24.1 ms of warning in these cases |
| One built-in reading froze | Existing check caught all 32. The added logic indicated 14 count freezes and no magnetic sector freezes before that stop |
| Separate sensor alone froze | 16/16 tripped within 23.8 ms. The pair alone cannot identify which reading is wrong |
| Every reading froze together | **16/16 missed**. The error reached 151.1° electrical. The balance limit intervened later |
| Separate reader reversed, impossible transition, missing or late input | 64/64 tripped |
| Installation shifted alternating edges by about 0.46 mm | 16/16 false withdrawals |

Without the new check, 410,373 samples in the eight freeze sets had over 90° error, over 1 A requested and opposing torque above 0.1 N m. None remained before withdrawal. The enabled replay matched the untreated trajectory up to the last sample. The model cuts torque after the comparison. It omits current decay, body support and braking distance. The [separate winding study](WITHDRAWAL.md) shows why this distinction matters.

### The installation remains a proposal

The [geometric bound](RIM-TEST.md) requires each edge within 0.20 mm at 60 mm radius, bounded timing error, no skipped transitions, correct polarity and speed within 18 rad/s. The simulated in-tolerance spread reached 0.1694 mm, lag 45.4 µs and speed 6.8 rad/s. Larger errors were deliberate. These traces sample only part of the allowed range. The model reads a fixed sequence of displaced edges. It omits dirt, beam overlap, vibration near a transition, cable pickup, loss of a shared supply, target slip and common movement of the optical support. Test those failures before choosing the sensor. It cannot establish absolute angle or distinguish a standstill from the loss of every reading.

## A fourth signal group fits beside the recorder

[Combined logic](../../reve/controller/rtl/wheel.sv) · [63 serial tests](../../reve/evidence/rim-port.csv) · [Four proof tasks](../../reve/evidence/rim-formal.csv) · [Place and route](../../reve/evidence/rim-fit.csv)

Use the [compact recorder and vote](CAPTURE.md) plus two optical inputs and a serial counter lane. This build has no raw absolute encoder listener. At 24 MHz the observation arrives every third 400-clock period. It uses the first 40 bits of the existing transfer for a 16-bit advancing tag, a 12-bit count, a fixed nibble and an 8-bit cyclic redundancy check. Optical inputs pass through two registers. The signals need a common timing specification. The vote can first become healthy after two usable reports, with test, renewal and manual acknowledgement still required.

- **Replay.** Verilator executed 396,320 position reports, including 323,100 from 14 model trajectories. All first indications matched the software decision or the injected link failure. For distance errors the permit went low at clock index 203, about 8.46 µs from the modeled period boundary or 3.46 µs after select. The harness exercised the tag wrap, each of 40 bit flips, a repeated tag, missing data and legacy vetoes. The original 96-bit reports carried valid constant observations except in directed failures. The recorder input toggled. These were separate replays of the position path, with idealized source timing and no gate propagation.
- **Proof.** With a required initial reset, induction proves selected properties of the arithmetic block, including a latched trip, limits on excursion state and withdrawal on the registered threshold or an invalid word. Two reachable examples include the trip. Increasing the positive threshold and ignoring invalid data each broke the check. The proof does not cover physical transition order, the whole decoder or clock failure.
- **Resources.** Three placements of the iCE40UP5K used 4,040/5,280 logic cells, 27 signals, two block memories and one large memory. Lowest predicted internal clock was 32.36 MHz against the 29 MHz screen. The ECP5 25K used 3,317/24,288 cells and 17 memories at 90.77 MHz or better. Neither has assigned pins or verified external setup and hold. The extra signal shares the transfer clock. A corrupt source that retags an old word, a missing clock, and mechanical separation between wheel and shaft still need independent treatment. A single alarm line also loses the detailed wheel reason. The diagnostic store does not yet log the added readings.

The C comparison requires a fresh authorized session before 2³²−2 samples, about 59.65 hours. The serial tag wraps every 3.2768 s. Neither is a replay-proof session identifier. Under the [shared queue](../../reve/README.md) run `python3 -Bm reve.lab.rim --workers 4` followed by `python3 -Bm reve.lab.rim_logic` with `proof`, `fit` and `test` individually. [Regression checks](../../reve/tests/test_ring.py).
