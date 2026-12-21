# The first single-core implementation misses even an optimistic budget

**Separate the deadline-critical operation from the general magnetic model.** At 168 MHz one Cortex-M4 gets 8,400 cycles in 50 µs, 2,800 per switching period. The [12-sample observation](WINDOW.md) leaves just 728 cycles between its last midpoint and reload. The shortest captured three-pulse path including the angle update used 9,303 instruction positions even before processing the converter stream. The correct comparison is a specialized processor path against a specialized hardware path.

## Execute the control law, including the refusals

The [dispatcher](../../reve/controller/dispatch.h) separates a 20 kHz joint update from three 60 kHz voltage decisions. A separate comparison entry generates three duties in one 20 kHz call. Each checks ordering and permission, limits the requested current, corrects pulse width for estimated switch charge and carries a fractional width remainder. Faults suppress new duties. Invalid output must withdraw permission. It must never hold a previous width. No reboot or rearm action is part of the replay.

The [workload](../../reve/lab/dispatch.py) ran the two native implementations on independent switching trajectories using eight motor profiles and four new development devices, IDs 3872–3875. For 224 selected instants it copied all four arguments, the updated state and output. Clang 23.1.7 generated 23,136 bytes of Arm code and constants together. Unicorn, configured for Cortex-M4, executed 1,628 calls. Every resulting state and report matched native execution byte for byte. This includes five examples each of six separate faults and a retry after each fault. The tests withdraw permission, clip a sensor, change the current request, repeat or skip a sequence, put a slot out of order or change its timestamp. The [planted mismatch](../../reve/lab/word_check.py) changes an expected word from 96 to 97. Passing this check requires rejecting that exact byte for that reason.

The independent frame and [instruction traces](../../reve/evidence/instructions-traces.csv.gz) measure computation. Calls start with recorded native states. This does not test peripheral service, a linked firmware image, memory errors, interrupts, an independent veto or a physical device. Neither the stopped-sensor failures nor the loss of support after shutdown are resolved here.

## Reject a schedule even before measuring processor contention

The first column counts executed instruction positions less all if-then prefixes, crediting perfect folding. The middle estimate adds transfers, branch refills and operation penalties from the [C model](../../revc/service.py) based on [Arm's Cortex-M4 reference, pp. 30–34 and 67–68](https://documentation-service.arm.com/static/5fce431be167456a35b36ade). The final estimate adds one more per data word, refill and modeled floating-point operation. None is a measured worst case. A table branch may change refill timing. Multiword loads can overlap other operations. Flash waits and shared memory can add much larger delays.

| Work over 50 µs | Fewest optimistic | Highest table estimate | Highest busy estimate |
|---|---:|---:|---:|
| One 20 kHz block including edge correction | 5,701 | 10,661 | 15,338 |
| Three carrier decisions plus angle | 9,303 | 18,771 | 27,681 |
| Reduce 75 triples without correction | 4,371 | 6,825 | 8,889 |
| Reduce with 24 KiB correction | 6,765 | 10,344 | 13,083 |
| One block plus raw processing | 10,072 | 17,486 | 24,227 |
| Three decisions plus angle and mapped processing | 16,068 | 29,115 | 40,764 |

The separate reduction workload runs 25 triples and multiplies its cost by three. It measures a synthetic lookup table, ordinary clipping checks, sum and time moment. It does **not** route that corrected data into the controller. The latter uses the original simulated integral. Combining overlapping windows, transfer setup, output writes, telemetry and execution margin all cost more. Even the shortest block plus raw path already exceeds the complete frame. The largest 12-sample fast slot includes 50 divisions and 3,142 instruction positions. In the slowest full schedule the 20% capacity reserve alone would require an equivalent 728 million table cycles/s. Do not scale these counts directly to a superscalar or different processor.

[Costs by operation](../../reve/evidence/instructions-tasks.csv) · [Same-frame totals](../../reve/evidence/instructions-frames.csv) · [Tool and input hashes](../../reve/evidence/instructions.json) · [Tool isolation](TOOLS.md) · [Rebuild](../../reve/README.md#replay-the-processor). The proposed full-window angle path closes 16.67 µs before its output pulse. It competes with the previous slot's arithmetic and acquisition. The deadline analysis has to include that overlap.
