# One busy drive core misses the combined budget

**Move message handling and timing preparation away from the busy drive.** In the middle estimate for the 480 MHz Cortex-M7, the current loop and its evidence sender consumed 379,420 clocks every millisecond. The proposed 20% reserve left 4,477 clocks. Preparing and reviewing the next pulse table consumed 4,323. The first command and state exchange put this design 3,675 clocks over budget. Earlier claims of processor fit must be read as tests of individual functions.

[Processor traces](../../reve/evidence/endpoint-work.csv) · [Simultaneous work](../../reve/evidence/endpoint-total.csv) · [Regional service](../../reve/evidence/endpoint-allowances.csv) · [Compare pin deadlines](DELIVERY.md)

## Finishing a job on time is different from having enough total cycles

The [test](../../reve/lab/endpoint.py) compiled the C permission checker, state encoder and pulse scheduler for Cortex-M4 and M7. Both executed 34 arithmetic calls in the instruction emulator. Independent Python calculations checked every output byte and changed state, including 17 timing choices and six command variants. We count the multiply-high and long accumulate instructions with two extra cycles in the middle and high estimates. The estimate retains the compiler's actual copy loops. It supplies no processor timing guarantee.

| Worst call in the sample | M4 middle cycles | M7 middle cycles | M4 busy × 1.2, 168 MHz | M7 busy × 1.2, 480 MHz |
|---|---:|---:|---:|---:|
| Validate command alone | 1,521 | 1,519 | 12.01 µs | 4.19 µs |
| Validate and update at a boundary | 1,769 | 1,773 | 14.23 µs | 4.99 µs |
| Midpoint check without new data | 286 | 291 | 2.66 µs | 0.95 µs |
| Encode 48-byte state | 1,765 | 1,765 | 13.67 µs | 4.78 µs |
| Prepare and recheck all 60 periods | 4,078 | 4,323 | 35.57 µs | 13.34 µs |

Use the **whole** update once and the midpoint once. A separate validation cost shows the precheck option and is omitted from the sum. A 1 ms interval can be 128 clocks shorter under [timing correction](TEMPO.md). Round down the remaining 80% to 383,897. The source path uses the [earlier 18,971-cycle schedule](../../reve/evidence/periodic-summary.csv) twenty times, including the larger transfer allowance. Eight extra clocks per pulse reduce timer-only room to −326. Even fitting the average with a prebuilt table would leave 168 clocks for everything else with those eight extra clocks. The 32-clock stressed reload margin already excludes unrelated interrupts.

## Assign explicit deadlines to separate workers

One M4 has enough total time for these four support jobs in the sampled cases. Four simultaneous encodes would need 54.67 µs under the stressed assumptions, missing the 20 µs scheduling allowance. A separate M7 could do four in 19.14 µs before any data movement, contention or interrupts. Staggered collection can change this because the last three motors have later local slots. The current calculation tests the stricter common availability time. Each motor must still own its independent stop.

The 100 µs between marker capture and the boundary must also cover moving the timing plan. A 248-byte page over a 10.5 MHz serial port alone takes 189 µs. Do **not** send that page every millisecond. A practical proposal is 17 locally stored templates with a separately verified index and a hardware check on actual intervals. Page selection, protection of the stored words, transfer latency and local failover need new evidence. A supervisor on another chip cannot directly see a timer register through a general network.

A 14 µs validation and update on a 168 MHz worker would miss a 5 µs alignment bound if it started at the target. Even a 4.99 µs estimate leaves little margin on a dedicated M7. Prepare the proposed permission early, check actual clock and veto conditions at application and latch the result on a hardware boundary. The [renewal experiment](RENEWAL-TEST.md) exercises one restricted permission type. It does not schedule general trajectories. A host's successful CRC check is insufficient.

Reproduce with `python3 -Bm reve.lab.endpoint` under the queue followed by `python3 -Bm reve.lab.endpoint_budget`. [Tool and trace record](../../reve/evidence/endpoint.json) · [Budget inputs](../../reve/evidence/endpoint_budget.json).
