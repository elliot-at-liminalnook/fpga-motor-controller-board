# A round trip can disprove a clock, but cannot certify one by itself

**Keep clock evidence independent of command delivery.** The [interval checker](../../reve/controller/time_evidence.h) refused all 48 incorrect time ramps before any crossed 1.2 µs. Changing the return delay by exactly the amount saved going forward fooled it 19,200 times out of 19,200. Never trust the assumed minimum time spent in a switch without evidence.

[Predeclared question](TIME-EVIDENCE-TEST.md) · [Outcomes](../../reve/evidence/dates-choices.csv) · [Individual observations](../../reve/evidence/dates-paths.csv.gz) · [Timing consequence](ARRAY.md)

## Bound what local time could really be

Send at host time t1, receive at local t2, reply at local t3 and capture host t4. The unknown is the number of nanoseconds by which the local clock leads the host. A message cannot arrive before it travels. With directional minimum transit times D and U and combined timestamp error B, at t3 the lead lies in this interval.

```text
lower = t3 − t4 + U − B
upper = t2 − t1 − D + B + drift during turnaround
```

Intersect with the previous interval enlarged by allowed relative clock drift. An empty intersection signals contradiction. Enlarge again to the proposed marker time and allow for distribution error. The worst distance between the proposed offset and either endpoint must be at most 1,200 ns. Reject stale sequences and out-of-range fields. A separate alternative generates a date from the interval midpoint whenever that date itself is sufficiently bounded. Do not silently switch to it on an active axis. A discrepancy should block coordinated commands pending investigation. The procedure only evaluates dates.

Two independent ±100 parts-per-million oscillators permit 200 ns relative movement per millisecond. Each test launches once per millisecond, responds after 500 µs and scores a marker 1.4 ms after the reply launch. The host can return prior timestamps in the next management packet. Allow 510 µs of turnaround, 1.1 ms between reply launches, 1.5 ms of prediction, 64 ns of timestamp uncertainty and 100 ns of final distribution uncertainty. Actual injected timestamp errors sum to at most 60 ns and final error to 95 ns. Device time and true drift never enter the checker. Session identity, elapsed-time bounds and trusted timestamps must be independently supplied.

With an interface timestamp just after the preamble and a 108-byte frame, 1 Gbit/s in and 100 Mbit/s out require 864 ns plus the 640 ns outgoing preamble for store-and-forward. The other way requires 8,640 ns plus 64 ns. A shared assumed minimum 4 µs service gives D = 5,504 ns and U = 12,704 ns. Even a perfect quiet link then needs a **3.6 µs correction** to a naive half-round-trip estimate. The 4 µs allowance in the [traffic calculation](REGIONS.md) is a proposed maximum there. It provides no measured minimum here. The synthetic test adds 20–260 ns of media and queue time per direction to those minima. It represents a single stage. A measured residence-time correction or additional calibrated stage is needed on a real tree.

## Refuse unsupported dates even when they happened to be good

Each row has 48 new clocks × 400 dates. The unprotected estimate uses nominal directional correction. The interval veto uses recent evidence. The independent midpoint column counts refusals when it generates dates without accepting the proposal.

| Condition | Wrong ordinary estimates | Refused proposals | Wrong proposals admitted | Refused midpoint dates |
|---|---:|---:|---:|---:|
| Reserved path with assumed minimum | 0 | 0 | 0 | 0 |
| Credit only serialization as minimum | 0 | 19,200 | 0 | 19,200 |
| False 100 ns per millisecond ramp | 17,569 | 17,953 | 0 | 0 |
| Added forward queue up to 30 µs | 17,641 | 17,946 | 0 | 17,268 |
| One full frame every 40 exchanges | 480 | 480 | 0 | 0 |
| Four consecutive return blocks every 40 | 1,920 | 1,920 | 0 | 251 |
| Both directions blocked equally once per 40 | 0 | 59 | 0 | 0 |
| Extra 1.2 and 0.5 µs unaccounted transit | 0 | 19,200 | 0 | 19,200 |
| Forward 3.6 µs faster and return 3.6 µs slower | 19,200 | 0 | 19,200 | 0 |
| Shared time observations track the lie | 17,569 | 470 | 17,139 | 470 |

The last two rows violate the claimed evidence. A midpoint generated from the same bad clocks also fails. On a 2,400 ppm rate excursion 48 wrong dates slipped through before conflict. A silent output counter step escaped all 480 injections. A delayed report or repeated sequence refused all 480 occurrences with history. The stateless version cannot detect repetition. Counts are independent opportunities for diagnosis after a refusal. No rearming protocol or automatic torque recovery was tested.

## Select a timing route that can be checked

One 128-byte message each way per region is reserved in [the Ethernet schedule](REGIONS.md). Limit background traffic before critical windows. At 100 Mbit/s a maximum sized nonpreemptible packet requires 123.36 µs of guard time. Protecting two separate windows could exclude 246.72 µs of background work. That capacity has to come from an actual traffic plan. A [KSZ9477S transparent clock](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/KSZ9477S-Data-Sheet-DS00002392C.pdf) can report residence corrections. A [DP83640](https://www.ti.com/lit/ds/symlink/dp83640.pdf) offers 8 ns timestamp resolution and timed pins. A [STM32H563](https://www.st.com/resource/en/datasheet/stm32h563zi.pdf) offers a media controller with timing support. None supplies independent evidence of its own error. A simulated corrected path with 5–44 ns of remaining delay gave no false admissions or refusals. So did a separate last-hop timing path with 110 ns minimum plus 5–80 ns each way. The latter still depends on its regional clock.

Test both against a common external timebase at every motor, before and after resets, cable replacement, asymmetric loading and switch failure. Compare actual acquisition and gate outputs. Check frequency, derivative, session continuity, supply authorization and unannounced topology change independently. Mark the entire affected group unavailable when time cannot be bounded. No firmware, pin map or measured calibration exists for either route. The clock experiment ran separately from the million-period trial.

Reproduce with `python3 -Bm reve.lab.time_evidence`. The [generator](../../reve/lab/time_evidence.py) uses four development clocks and 48 separate confirmation clocks for each of 20 conditions. Only the latter appear in the table.
