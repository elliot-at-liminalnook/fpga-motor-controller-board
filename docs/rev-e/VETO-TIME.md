# A dedicated checker has about 8 µs left at 160 MHz

**Keep a separate processor in the comparison for application-level checks.** The modeled busiest decision needs a 127 MHz clock before allowing any extra transport. At 160 MHz the Cortex-M4 has 8.45 µs left after our reservations. An 80 MHz processor misses the 50 µs deadline. The experiments provide no reason to put a winding short or a loss of gate power on this path. Those need a separate electrical shutdown.

[Predefined test](VETO-TIME-TEST.md) · [Worst observed paths](../../reve/evidence/veto_time-summary.csv) · [All calls](../../reve/evidence/veto_time-costs.csv.gz) · [Arm artifacts and source hashes](../../reve/evidence/veto_time.json)

## Count the work that coincides

The [replay](../../reve/lab/veto_time.py) extracts the actual raw observation, current request, limited current command and shaft words on two clean landings and paired freezes at 15 and 32 ms on each device. It generates host packets and observation frames from those inputs. Each trial stops at the optical veto or 40 ms. The checker sees the delayed optical state. It has no access to the physical motion used to synthesize it.

The [test entry](../../reve/lab/veto_time.c) calls the original [integer checker](../../reve/controller/land_check.h) and [motion veto](../../reve/controller/rack.h). They share a 192-byte state record. Both emulators reproduced the native output and entire next state on **3,762 calls each**. Nominal decisions were also checked against the plant run and independent unwrapped movement comparison. This exercises compiled arithmetic and state transitions. The fixtures provide complete input records and preinstalled identities. No peripheral registers or interrupts run.

| Worst observed call | M4 busy cycles | M4 charged cycles | M4 time left at 160 MHz | M7 time left at 480 MHz |
|---|---:|---:|---:|---:|
| Fast tick between packets | 382 | 619 | 36.13 µs | 38.71 µs |
| Observation only | 2,132 | 2,719 | 23.01 µs | 34.29 µs |
| Observation and renewal coincide | 4,073 | 5,048 | 8.45 µs | 29.44 µs |
| Incorrect applied current | 4,051 | 5,022 | 8.61 µs | 29.49 µs |

We charge the busy instruction model plus 20%, rounded up, and 160 cycles for entry and handoff. We separately set aside 10 µs of the 50 µs period. A 160 MHz processor makes 6,400 cycles available in the other 40 µs. Use the time left for extra transfers, electrical withdrawal and clock uncertainty. The 168-byte input is a test fixture. Requiring it to arrive over a single serial connection after the tick would change this answer. The coincident case assumes the sensor and renewal are captured in advance. Prove independent acquisition, shared memory ordering, deadline supervision, startup, physical switch response and interference tolerance before relying on any result.

## A faulty renewal cannot buy more time

The first oracle incorrectly expected every damaged host packet to force an immediate cutoff. The [permission contract](STANDING.md) rejects a damaged first packet outright. A damaged renewal increments the refusal count and leaves the previous permission intact until its original deadline. Six explicit replays carried this state through 20 further ticks each. Expiry won even with a valid message available exactly then. A lost independent permission, damaged observation, wrong request and altered issued current each denied the applicable tick.

The freestanding Arm link initially lacked signed 64-bit division. The harness supplies a local helper for the two divisors 5 and 249,000, with a trap on any unsupported input. The speed numerator is bounded by 3 × 12,000,000 + 4,000 × 70,000 plus rounding. The acceleration numerator is bounded by 280 × (9,806,650 + 484 × 40,000 + 44 × 12,000,000) plus rounding. Both fit below 2⁴⁰. Four base-1,024 digits suffice. Each partial division has a dividend below 249,000 × 1,024. Native execution uses its own signed division. Reprice the actual runtime, memory and compiler chosen for a device. This harness is limited to the isolated proof of concept.
