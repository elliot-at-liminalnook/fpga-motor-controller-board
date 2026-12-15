# Staggering motor updates puts the readings closer together

**Test a 1.45 µs difference between two sampling schedules.** With staggered updates, the simulated 24- and 48-motor networks each stayed within the proposed 5 µs spread for one million command periods. Starting at the same instant can fail. The result needs a qualified timing signal at each motor, a way to adjust its clock and a measurement of the actual switching and sampling times.

## Equal starts put the last current samples too far apart

The [six- and seven-sample windows](COMBINED-PINS.md) end 2,768 and 2,280 processor clocks before the next 50 µs update. The difference of 488 clocks at 168 MHz consumes 2.905 µs. Moving the six-sample update 244 clocks later splits this difference equally between the update and the final sample. This is the smallest possible maximum for those two events. The [257 alternatives](../../revc/evidence/synchrony-shifts.csv) check the other events too.

Use +124 clocks on the six-sample heavy drive and −120 on each seven-sample drive. Both start on a multiple of four. A deliberate timing extreme put the last samples **5.547 µs apart** in the original alignment. It missed 19,997 of 20,000 times. With the offset the largest gap fell to **4.095 µs**. The pulse application gap increased from 2.661 to 4.109 µs. Using seven samples on every motor kept all six event spreads below 2.69 µs at this corner. That also requires the seven-sample current sensor to [work at the intended load](MAGNETIC.md).

## Run the actual command queues under changing clocks

The [C++ trial](../../revc/network/epochs.cpp) runs a [receiver](../../revc/network/route.hpp) per motor. Each gets a distinct 48-byte command every millisecond. A separate generator uses a table for the checksum. The receiver checks the bits individually. Python checks four captured packets per traffic run. The fixture verifies the applied generation and the requested torque throughout each interpolation.

| Motors | Event | Median spread | 99th percentile | 99.9th percentile | Maximum |
|---:|---|---:|---:|---:|---:|
| 24 | Next pulse update | 3.085 µs | 3.653 µs | 3.792 µs | 4.004 µs |
| 24 | Current window center | 2.506 µs | 3.062 µs | 3.192 µs | 3.397 µs |
| 24 | Final current hold | 3.102 µs | 3.659 µs | 3.790 µs | 3.995 µs |
| 48 | Next pulse update | 3.232 µs | 3.706 µs | 3.818 µs | 3.974 µs |
| 48 | Current window center | 2.634 µs | 3.108 µs | 3.219 µs | 3.400 µs |
| 48 | Final current hold | 3.231 µs | 3.706 µs | 3.817 µs | 3.999 µs |

The [results](../../revc/evidence/synchrony.csv) give the latest event minus the earliest on a shared simulated time axis. The histogram rounds each gap up to the next nanosecond. Application means the following pulse register boundary, 50 µs after the tagged computation starts. The current window belongs to the state captured at the boundary. Its center is 35.00 or 37.31 µs earlier. A position sample has a further sensor-delay assumption. A shared timestamp cannot establish simultaneous analog readings, shaft motion or delivery of torque.

Across the two million periods, the queues accepted 72 million packets and ran 1.44 billion updates. The first two commands on each axis fill the queue before motion. The final two stay queued beyond the observation window. The shortest lead at acceptance was 1,550 µs. Local 32-bit event counters crossed rollover 2,880 times. The [traces](../../revc/evidence/synchrony-points.csv) record selected extrema. [Reproduction data](../../revc/evidence/synchrony.json) pin the seeds, inputs and outputs.

Each motor sees an arrival between the first quiet command and the loaded [gateway bound](FLEET.md). The final motor sees the bound every period. The test consumes the previously calculated network delays. It does not rerun each physical packet transmission. It assumes the motor can commit at the next 50 µs check, with no extra interrupt or memory stalls.

## The clock budget leaves less than half a microsecond per motor

The [time correction](../../revc/network/discipline.hpp) accepts one independently timed marker per millisecond. We assumed ±750 ns static group offset, ±350 ns marker movement and ±100 ns at individual motors. That creates a ±1,200 ns allowance. Clock periods vary up to ±100 parts per million. Counter capture adds up to two ticks and rounding. The test also applied opposing fixed errors and reversing errors to the timing calculation.

Only the middle 16 updates may change length. Each can gain or lose four clocks, 23.81 ns, so the largest correction is 381 ns per millisecond. The first two updates allow time to check the marker. The last two retain the whole sensor window. A late, missing, repeated, untrusted or implausible marker must invalidate the schedule. The [fault tests](../../revc/test/discipline.cpp) exercise 14 failures, counter wrap and 3,003 corrections. The fixture supplies the timeout and health indication. A stuck clock needs its own [hardware response](CLOCK.md).

The [independent bounds](../../revc/evidence/synchrony-bound.csv) start with the marker allowance. Each millisecond adds at most 100 ns of drift. Capture error and rounding consume less than another 28 ns. A full correction exceeds the free drift. If the requested correction clips, it still moves toward the allowed interval. This keeps a qualified start within ±1,328 ns of its intended offset. Allow both signs, 1,452.38 ns between schedules and 10 ns relative drift over the first 50 µs. The pulse estimate rounds up to **4,119 ns**. Only **440.5 ns per motor** remains for independent errors.

The controller adjusted about 45% of the periods. The clock trial changes their durations in arithmetic. It cannot establish that sampling, voltage, current, pulse monitoring or the timer registers tolerate that adjustment. Verify those effects before granting timing credit. Real capture loss, a believable wrong time source and a partial group update still require containment.

## A timing packet by itself cannot guarantee this accuracy

The [delay calculation](../../revc/clock_paths.py) uses four timestamps. A two-way exchange that assumes equal travel times inherits half the difference in delay. A store-and-forward switch at 1 Gbps on the host and 100 Mbps on a motor group gives 5.808 µs down and 15.744 µs up in the 96-byte example. That biases the estimate by −4.968 µs. Equal bias at every gateway would cancel in a relative comparison, while still shifting the entire robot against the host.

- Correcting the fixed difference leaves the [changing delay](../../revc/evidence/clock-offsets.csv). A single extra 1,542-byte transmission at 100 Mbps can add 123.36 µs to one direction. That alone gives 61.68 µs of error. The marker must come from a clock that corrects switch residence time, a validated quiet interval or a separate physical clock path.
- An extra [two-way exchange](../../revc/evidence/clock-traffic.csv) after the existing stream reserves one 96-byte multicast and one request and reply of that size per four-motor region. At 48 motors the added cost is 129.04 µs. On the loaded 1 Gbps trunk a dedicated interval leaves 107.87 µs. Permitting a full blocker at each crossing misses by 299.22 µs. Even the quiet 100 Mbps trunk misses by 277.68 µs. This tests capacity only. The exchange would discipline a future marker.
- Keep [EtherCAT distributed clocks](https://infosys.beckhoff.com/content/1033/ethercatsystem/2469118347.html) as a competitor. Beckhoff describes synchronization below 100 ns within a configured network. The [LAN9252](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/LAN9252-Data-Sheet-DS00001909.pdf#page=197) provides hardware timing outputs. Both still need the local distribution, motor capture and switching tests. The 500 and 150 ns marker profiles in this study are hypothetical.

Run `python3 -B -m revc.native discipline`, `python3 -B -m revc.synchrony` and `python3 -B -m revc.clock_paths` after the [network comparison](FLEET.md) and [timer allocation](COMBINED-PINS.md). See the [reference notes](datasheet-log.md#clock-distribution-needs-a-delay-measurement) and [V7](../../VERIFICATION.md#v7--communication-and-synchronized-motion). Hardware verification remains outstanding. All release holds apply.
