# Slow encoder motion caused a false processor shutdown

**Use separate indications for incomplete speed information and invalid encoder data.** In the original [processor comparison](PROCESSOR.md), four legitimate intervals over five milliseconds set the same fault as a broken timer. A small movement of a supporting joint could remove powered effort. Independent load support remains essential. The [processor replay](SERVICE.md) now uses the revised reader in motion. It retains missed common freezes and the original slow-speed failure.

## The five-millisecond limit applies to a speed correction

With 4,096 counts per motor turn and an 8 to 1 gear, four counts at a joint speed of 0.1 rad/s take 7.67 ms, or about 1,288,544 ticks of a 168 MHz timer. The 10 to 1 case takes 6.14 ms. These are ordinary speeds near a hold. The [current calculation](../../revc/m4/step.c) rejects any reported four-edge period above 840,000 ticks. The boundary is inclusive. A raw value of 840,001 latches fault 32. The original fixture reported a long period whenever five consecutive edges were present.

The [new acquisition stage](../../revc/m4/edges.h) accepts a time-ordered list of edges and a simultaneous counter snapshot every 50 µs. It verifies the final count, unit motion, time order, frame length, freshness indication and buffer capacity. It restarts the speed estimate at low-speed reversals. Five recent edges yield the duration of four intervals. When the valid duration exceeds five milliseconds, the stage suppresses the voltage correction and reports a slow interval. No long duration enters the current calculation. Invalid data still produce a rejected sentinel and the first cause stays latched.

## Preserve rapid-motion protection

At a four-interval duration of at most 31,733 ticks the stage checks every subsequent edge, including several that arrive during one control frame. It bounds a new interval between half and twice the average, with 14 ticks for timing uncertainty and integer rounding. An unexpected reversal or overdue edge in this range is a fault. These are study settings based on the [mechanical assumptions](ROTORS.md). A measured bound on acceleration and encoder spacing is still needed.

The [native test](../../revc/test/edges.cpp) reconstructs 108 constant-speed streams at 18 pitches, two directions and three counter origins. They include rollover, direction, low-speed startup, the upper period boundary and exact multiples of the control frame. It checks 13 damaged streams, both timing boundaries, an excessive speed and retention of the first cause. The [result](../../revc/evidence/edges-test.json) covers 17,259 snapshots. Rebuild with `python3 -B -m revc.native edges`.

The calculation assumes a timestamp for every edge paired with an unambiguous direction, a synchronized snapshot, a 24-record buffer and a separate validity indication. The test does not demonstrate physical peripheral configuration, independent commissioning or output support. A simultaneous freeze of the count and edge stream at low speed can still look like a stationary joint.
