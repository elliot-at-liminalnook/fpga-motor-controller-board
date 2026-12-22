# Check the authorized reflex against its inputs

**A second implementation can recognize a fast local response without granting arbitrary changes in current.** The integer checker agreed to within 1 mA on 256,000 healthy drive updates across 32 new simulated landings. It rejected a 2 A error on all 32. Freeze both position signals and every leg ran out of travel without either checker objecting.

[Registered comparison](LAND-CHECK-TEST.md) · [25 conditions](../../reve/evidence/land_check-summary.csv) · [800 results](../../reve/evidence/land_check-cases.csv.gz) · [Selected signals](../../reve/evidence/land_check-signals.csv.gz) · [Input and output hashes](../../reve/evidence/land_check.json)

## The same request needed currents 18.176 A apart

At 21.6 ms the shaped requests in devices 13368 and 13384 were 11.116 and 29.292 A. The host sent identical renewals. For any single prediction based solely on that packet history, the worst error must be at least half the gap, or **9.088 A**. This argument even allows a nonlinear predictor. An observer with additional local information can do better.

A checker interpreting permission as zero commanded current would reject 246,096 of 256,000 active-loop intervals at the earlier 6.1 mA comparison threshold. Those counts are a deliberately inadequate baseline. The [original shoulder failure](AUTHORITY.md) involved an actual straight-line predictor and a different movement. Its error cannot be directly compared as a percentage improvement.

## Watch the requested current and the current that reaches the next update

A [fixed installation](../../reve/controller/land_check.h) binds this task to the tuned [12:1 landing fixture](RESPONSE.md). The host renews a previously installed local behavior at 1 kHz. The [standing parser](STANDING.md) checks a 48-byte message using a 2 ms expiry. The research fixture assigns profile 83 to landing in a separate session. It exercises the parser with the fixed 334 µs delivery reservation rounded up from [the 48-axis network](REGIONS.md). It assumes startup checks and trusted clocks. The deployed balance-only permission logic has no new hardware mode.

1. The [sensor receiver](PORT.md) decodes micrometres in a 32-byte record at 2 kHz. Separate instances at the processor and observer check identity, sample timing, validity and content. They share a sensor source.
2. The main [floating-point program](../../reve/controller/stance.h) uses delayed compression and its filtered rate. Positive current extends the leg. The separate integer program keeps movement in micrometres and speed in micrometres per second. It implements the same physical law independently. Each update keeps 60% of the old speed and adds 800 times the change in displacement.
3. For compression beyond the 200 µm trigger, the checker applies gravity, a position gain of 484 per second squared around 25 mm and a rate gain of 44 per second. The 140 mm lever, 8 kg mass, 12:1 reduction and 0.083 N·m/A give 280/249,000 mA per µm/s². The command stays between zero and 31.5 A for up to 200 ms, then at most 20 A.
4. The checker separately predicts what the [rate limiter](../../reve/controller/transition.h) emits after two local ticks with changes limited to 8 A per 50 µs. A difference over 2 mA, an out-of-range request or loss of permission latches a denial.
5. An [additional sensor comparison](ARREST.md) uses the magnetic word received by the current controller and the compression sensor at nearly the same instant. The verifier never receives the model's true travel, motor parameters or contact force.

The [instrumented loop](../../reve/lab/land_check.py) reproduced every one of 448 result fields on four older assemblies before running 5,317,262 intervals on previously unseen assemblies 13360–13391. The independent check runs alongside the plant. Its decision is **recorded**. Continuing the simulation reveals the consequences of ignoring that decision. No claim that a physical signal reached the switches in time follows.

## An exact match can still precede a damaging event

| Challenge, 32 each | Command or link denial | Position disagreement | Physical result if allowed to continue |
|---|---:|---:|---|
| Healthy, 1.2 m/s | 0 | 0 | 32 clean |
| Fast, 1.5 m/s | 0 | 0 | 30 over the impact warning |
| Extra 2 A from 15 ms | 32 | 0 | 1 over warning |
| Reverse the request from 15 ms | 32 | 0 | 32 failed |
| Introduce 1 A after shaping at 210.15 ms | 32 | 0 | 32 met the mechanical screen despite the wrong command |
| Freeze compression at 15 ms | 0 | 32 | All exhausted travel |
| Freeze both checks but keep commutation healthy | 0 | 0 | All exhausted travel |
| Freeze both including commutation | 0 | 0 | All exhausted travel. Winding peaks reached 31.45 A rounded up |
| Supply starts at 39.6 V | 0 | 0 | All outside the supply screen |
| Incorrect 2 ms sensor age advertised as 0.5 ms | 0 | 32 | All met the mechanical screen |
| Slowly rising bias up to 0.5 mm | 0 | 1 | One failed without an alarm |

The full table includes wrong gains, a cache error, delayed action, an 8 ms premature response, shifted zero and timing faults. A single missing, late or retagged renewal at 15 ms expired at 16 ms. A damaged sensor record, stale sequence or incorrect event time failed immediately at the next check. Transport damage was applied to the checker copy. The anomalous motor requests and physical faults enter the simulated drive. A persistent 2 mA bias eventually tripped on every trajectory when rounding added to it. Single errors inside the tolerance can escape.

**Keep the limits separate.** The command checker cannot diagnose a low bus or an excessive approach speed. A false sensor can be internally consistent. A stale observer can make a true disagreement look like a fault. Independent energy, sensor, speed and load support decisions remain mandatory. Test another physical indication of movement and bound the worst delay including actual gating. Neither the C implementation nor its rate of invocation demonstrates hardware independence or realizable timing.
