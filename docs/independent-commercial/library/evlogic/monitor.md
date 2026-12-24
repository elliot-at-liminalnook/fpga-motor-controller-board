# Revision E's fault monitor: a careful vote, but not yet an independent stop

**The logic does what its pages say it does. It is still not independent of its own clock, its own start-up or the drive's own word, and nobody has shown that it stays quiet for more than seconds.** Reading only: nothing was run for this page. Written 2026-12-23. All project numbers are simulation or hand sums. No Revision E hardware exists.

The five results that matter most:

1. **If the monitor's own clock stops, its "allowed to run" output stays on.** Nothing in the logic clears it. The project's pages say an outside circuit must cover this. None is designed for Revision E. Its pages point back to Revision C's clock guard, which has the same weakness when its own clock stops.
2. **Before the small FPGA has loaded its program, its pins are pulled high, not low.** That is the "allowed" level. The maker allows up to 140 ms for loading. A failed load never ends.
3. **It decides 17 to 34 µs after a sudden fault, by our sum.** The page's 13.25 µs starts later, at a period boundary. Either way it cannot protect against a short circuit, and next to a 24 ms brake it is almost instant.
4. **One bad bit stops the joint, and so does one lost host message.** There is no second chance in the logic. For 24 joints that asks for very clean links.
5. **"No false shutdown" rests on 3.8 seconds of simulated running, at 18 A or less.** The goal for this drive is 60 A peak. The two current sensors may disagree by only 0.586 A.

## Terms

- **Monitor:** a small separate logic chip. It can only withdraw permission. It never switches the motor on.
- **FPGA:** a chip whose logic is loaded at power-up. Here iCE40UP5K (small) or ECP5-25 (larger).
- **Permit:** the monitor's output wire. High means "the drive may run". In the logic it is called `permit`.
- **Hard veto (`hard_ok`):** a wire from outside that removes permission without any clock.
- **Marker:** a pulse from the drive's timer, once per switching period, that shows the timer is alive.
- **Period:** one switching cycle, 1/60,000 s = 16.67 µs. The monitor counts 400 ticks of a 24 MHz clock in it.
- **Lane:** one of two data wires. The drive lane carries the drive's angle and currents. The witness lane carries a second angle and two second current sensors.
- **ppm:** parts per million. 100 ppm is 0.01%.

## What is independent and what is shared

Read from [monitor.sv](../../../../reve/controller/rtl/monitor.sv), [rearm.sv](../../../../reve/controller/rtl/rearm.sv), [reader.sv](../../../../reve/controller/rtl/reader.sv), [checker.sv](../../../../reve/controller/rtl/checker.sv), [renewal.sv](../../../../reve/controller/rtl/renewal.sv) and [pace.sv](../../../../reve/controller/rtl/pace.sv).

| Item | Independent? | Why |
|---|---|---|
| Decision logic | Yes | Separate chip, separate code. It has no path that switches a transistor on |
| Clock rate | Yes, if the board has two oscillators | A steady rate difference above about 667 ppm is refused (finding 6). A shared oscillator removes this check |
| Clock stopping | Drive's clock: yes. **Monitor's clock: no** | A missing marker stops the drive. Nothing notices a dead monitor clock |
| Hard veto | Yes, inside the chip | It clears the permit without a clock. The outside circuit that drives it is not designed |
| Reset | Unknown | One `reset` input. No page says where it comes from |
| Supply | Unknown | We searched the Revision E pages for the monitor beside "rail", "supply" or "regulator" and found no separate supply or supervisor for it |
| Shaft angle | Partly | A second optical sensor, on the same shaft and coupling |
| Current | Partly | Second sensors on two of three phases. The two data senders "still need independent physical design" ([MONITOR](../../../rev-e/MONITOR.md) line 49) |
| Four of twelve alarms | **No** | The drive computes the bits for "repeated position", "jump" and "flat reading", and part of "clipped". A lying drive can leave them clear |
| Voltage sent to the motor | **Not seen** | No gate wire, voltage or requested current enters the monitor |
| Host permission | Partly | It checks the message itself, but trusts the installed identity |

## How long each fault takes

Hand sums use 24 MHz, so one tick is 41.67 ns. Times end at the permit pin. Add about 0.2 µs for the gates ([RESISTOR](../../../rev-e/RESISTOR.md) uses 196 ns).

| Fault | Time to withdraw | Basis |
|---|---:|---|
| Winding current too high, analog path | 0.451 µs in total, assumed | 150 + 55 + 246 ns, [LEVER](../../../rev-e/LEVER.md) line 11 |
| Hard veto wire drops | No clock needed. Pin delay only | `rearm.sv` lines 19 and 33 |
| Drive's marker stops | 0.8 to 17.2 µs | Finding 4 |
| Sudden wrong angle or current | 17 to 34 µs | Finding 3 |
| Host goes silent | 1 to 2 ms | 120 periods at most, counting a partial one |
| Frozen or lost angle while moving slowly | Slowest seen: 18.2 ms | 1,091 periods, `reve/evidence/logic-streams.csv` |
| Frozen angle at rest | **Never** | [MONITOR](../../../rev-e/MONITOR.md) line 24 |
| Monitor's own clock stops | **Never** | Finding 1 |
| Monitor not loaded yet | **Never, while it lasts** | Finding 2 |

## What it would change in our design

**For Revision E, if it goes on:**

- **Make the permit a moving signal, not a level.** The logic should toggle a pin only while permission holds. A timer chip outside then gives "allowed" only while the toggling continues. A stopped clock, a frozen output or an empty chip all look the same: off. A retriggerable one-shot such as SN74LVC1G123 can do this. Its datasheet is already in the project. The timer is then a part that can fail too, so test it at every start by stopping the toggle.
- **Until then, fit a pull-down of 4.7 kΩ or less on the permit wire** (sum in finding 2), and let the hard veto stay off until the chip reports that it is loaded.
- **Put the hard veto on the gate inputs, not on a driver's enable pin,** unless that pin's delay has been checked (finding 10).
- **Allow one bad packet, and stop on the second in a row.** That costs one more period, 16.67 µs. Keep instant action for a missing marker.
- **Let the current comparison widen with current** (finding 8).
- **Feed the monitor something about the actual output.** Revision C's guard watched all twelve gate commands. Revision E's does not (finding 9).

**For the plan we advise now (moteus and our stop boards):**

- **Do not copy this monitor to gain speed.** 34 µs is 0.14% of a 24 ms brake. The brake sets how far the hand falls.
- **Keep the stop board's toggling "alive" signal.** [STOPBOARD](../../topics/STOPBOARD.md) already drops "run" when its processor stops toggling. That is the feature missing here.
- **What is worth copying is the second sensing.** A second current sensor and a second angle see faults that no firmware can.
- **This review does not make Revision E more attractive.** It adds work before its monitor can be trusted. It also does not excuse stock moteus: in our emulation, stock moteus never noticed a stopped main clock either. Our patch took 0.82 to 1.06 ms ([WATCHDOG](../../topics/WATCHDOG.md)).

## Findings

### 1. A stopped monitor clock leaves permission on

- **Claim:** `permit` is a stored bit, combined with the hard veto. Every rule that clears the bit needs a clock edge. The two time limits also count clock edges.
- **Value:** time to withdraw is unlimited, for a clock stopped while running, with the hard veto still good.
- **Source:** `reve/controller/rtl/rearm.sv` lines 33 (permit), 36–66 (clearing) and 74–99 (time limit). `pace.sv` says "Independent oscillator loss and expiry at a stopped clock remain external".
- **Evidence type:** code reading. **Confidence:** high, the logic is short and the project says so itself.
- **Not covered by the tests:** the test bench removes the hard veto with no clock edge. It never stops the clock with the veto still good (`reve/lab/monitor.cpp`). The formal checks sample on clock edges, so they cannot see it either.
- **Outside support:** TI's safety guide for its TMS320F280015x motor-control chips says a clock shared by redundant functions should be monitored, and lists an external watchdog against common supply failure ([SFFS222, section 6.3](https://ti.com/document-viewer/lit/html/SFFS222/GUID-A332A1A9-375C-43CE-9793-F305BF1229FA)).
- **Revision C has the same gap:** its study says that stopping the observer itself can leave permission on ([CLOCK, Revision C](../../../rev-c/CLOCK.md)). Revision E's [TEMPO](../../../rev-e/TEMPO.md) line 37 still relies on that supervision.
- **A small comfort:** the monitor also makes the select and clock for the data lanes. A healthy drive could notice that these stopped and switch itself off. We found no page that claims this.
- **Affects:** `docs/rev-e/MONITOR.md`, `docs/rev-e/VERIFICATION.md` (V1).

### 2. An unloaded iCE40 pulls the permit wire towards "allowed"

- **Claim:** before its program is loaded, every user pin is off with a weak pull-up to the pin supply.
- **Value:** pull-up current 11 to 128 µA at 3.3 V. Loading takes up to 140 ms at the default speed, or 50 ms at medium speed, after power-on reset.
- **Source:** Lattice FPGA-DS-02008 rev 2.0: "Typical I/O Behavior During Power-up", p. 26. Pull-up current, p. 32. Loading time, Table 4.23, p. 38. [Copy hosted by a university](https://pages.hmc.edu/brake/class/e155/fa23/assets/doc/FPGA-DS-02008-2-0-iCE40-UltraPlus-Family-Data-Sheet.pdf). A search result names a newer revision, 2.4. We did not read it.
- **No built-in cure:** iCE40 pins have a pull-up only, no pull-down ([Lattice answer 4771](https://www.latticesemi.com/en/Support/AnswerDatabase/4/7/7/4771)).
- **Sum:** to hold the wire below 0.8 V, the resistor must be at most 0.8 V / 128 µA = 6.25 kΩ. With 4.7 kΩ the wire sits at 128 µA × 4.7 kΩ = 0.60 V. (Corrected: with 10 µA leakage and a 1% resistor it is 0.66 V, and the largest safe resistor is 5.8 kΩ.) Driving it high then costs 3.3 V / 4.7 kΩ = 0.70 mA, and the pin is specified at 8 mA. The LMG1205's own input resistors are 100 to 300 kΩ ([SNOSD37B, p. 6](https://www.ti.com/lit/ds/symlink/lmg1205.pdf#page=6)), far too weak to do this job.
- **Evidence type:** maker's specification plus hand sum. **Confidence:** high for the pin behaviour. Medium for the consequence, because no circuit between the permit pin and the gates has been drawn.
- **How bad:** it removes one of two barriers at each power-up. The motor still needs the drive to switch, and the hard veto to be good.
- **ECP5:** its datasheet says its pins stay off until the supplies are up, and advises raising the pin supply first or together (FPGA-DS-02012, section 2.14.2). Corrected: its pins pull down while loading (FPGA-DS-02012 3.4, p. 93).
- **Affects:** `docs/rev-e/MONITOR.md`, `docs/rev-e/PRICE.md` (uses the UP5K), requirement SAF1.

### 3. From the physical fault, a sudden wrong reading takes 17 to 34 µs

- **Claim:** the 13.25 µs in the pages starts at a period boundary. The fault itself happened earlier.
- **Sum:** each decision uses samples 7 to 18 of the 25 in the period before ([ADJACENT](../../../rev-e/ADJACENT.md)). So the window closes about 0.75 of the way through that period. The permit falls after tick 318 of the next one, at 318/400 = 0.795 period.
  - Fault just before the window closes: 0.25 + 0.795 = 1.045 periods = 17.4 µs. This best case needs a fault big enough to show in the last samples.
  - Fault just after it closes: 1 + 0.25 + 0.795 = 2.045 periods = 34.1 µs.
- **Meaning:** at the project's own worst current slope, 12.34 A/µs, the current could rise by 34.1 × 12.34 = 421 A. So the analog cutoff must do that job alone. The pages say the same.
- **Evidence type:** estimate from code reading. **Confidence:** medium. The exact place of sample 18 depends on the converter timing, perhaps ±0.02 period.
- **Affects:** `docs/rev-e/MONITOR.md` line 28, `docs/rev-e/PACING.md`.

### 4. A dead drive timer takes up to 17 µs. Revision C's guard took 0.4 µs

- **Claim:** the monitor looks for one marker per period, between ticks 6 and 18, and decides at tick 19.
- **Sum:** if the drive's clock stops right after a marker seen at tick 6, the next decision is 400 − 6 + 19 = 413 ticks later, 17.2 µs. If it stops just before a marker, the decision comes within about 0.8 µs of the period start.
- **Comparison:** Revision C's proposed guard watched a forwarded 18 MHz clock with its own 48 MHz clock. It saw a stopped clock in 337 to 395 ns ([CLOCK, Revision C](../../../rev-c/CLOCK.md)). In that study a stopped clock could push the current above the 72 A marker with a slow response, and an extra veto after 1 µs kept every listed peak below 39 A.
- **Evidence type:** code reading and hand sum, against the project's own simulation. **Confidence:** high for the ticks. Medium for the comparison, because the two revisions use different motor cases and cutoffs.
- **Affects:** `docs/rev-e/MONITOR.md`, `docs/rev-e/FINDINGS.md` line 53.

### 5. The monitor file in the repository stops a healthy drive within 3 ms if the two clocks are real

- **Claim:** `monitor.sv` always counts 400 ticks. Two ordinary oscillators drift apart until the marker leaves its window.
- **Value:** permission lost at period 82 (1.37 ms) with 200 ppm difference, and at period 163 (2.72 ms) with 100 ppm (our simulation, [PACING](../../../rev-e/PACING.md) line 7).
- **Where the cure is:** the correcting logic is in `pace.sv`. `monitor.sv` does not use it. `reve/lab/pacing.py` joins them by replacing text in a temporary copy (lines 27–36).
- **Evidence type:** code reading plus the project's simulation. **Confidence:** high.
- **Risk:** somebody who builds the committed `monitor.sv` gets the version that fails.
- **Affects:** `reve/controller/rtl/monitor.sv`, `reve/HANDOVER.md` ("Controller implementation").

### 6. The FPGA's built-in oscillator is far too rough for this scheme

- **Claim:** the monitor accepts at most ±16 ticks of correction in 60 periods.
- **Sum:** 16 / (60 × 400) = 0.000667 = 667 ppm. The iCE40's internal 48 MHz oscillator is specified at ±10% from 0 to 85 °C, and ±20% from −40 to 100 °C (FPGA-DS-02008, Table 4.11, p. 34). That is 150 to 300 times too much. The ECP5's internal configuration clock is ±20% (FPGA-DS-02012, sysCONFIG timing table).
- **Meaning:** the monitor needs its own outside oscillator. That part's failure is exactly finding 1. The pages say "an assumed 24 MHz" and name no part for it.
- **A possible backstop:** the iCE40 also has a separate 10 kHz oscillator, ±10%. It could time out the permit when the fast clock dies, within a few of its 100 µs ticks. It shares the chip and the supply, so it does not replace an outside timer.
- **Evidence type:** maker's specification plus hand sum. **Confidence:** high.
- **Affects:** `docs/rev-e/MONITOR.md`, `docs/rev-e/PRICE.md`.

### 7. One wrong bit, or one lost host message, stops the joint

- **Claim, sensor lanes:** one failed check in one period withdraws permission at once (`rearm.sv` lines 27 and 45). Nothing waits for a second failure.
- **Sum:** 2 × 96 bits × 60,000 per second = 11.52 Mbit/s for each joint, and 276.5 Mbit/s for 24. In one hour that is 9.95 × 10¹¹ bits. With one wrong bit in 10¹², a robot would stop about once an hour. For one stop in 1,000 hours, at most one bit in about 10¹⁵ may be wrong.
- **Claim, host messages:** a missed or damaged renewal sets `waiting`. While `waiting` is set, the next good message is refused and `expired` is set (`renewal.sv` lines 45 and 66–70). Permission then ends 2 ms after the last good one.
- **Sum:** 24 joints × 1,000 messages/s × 3,600 s = 8.64 × 10⁷ messages an hour. For one stop in 1,000 hours, at most 1 message in 8.6 × 10¹⁰ may be lost.
- **The project knows half of this:** [STANDING](../../../rev-e/STANDING.md) lists zero tolerated misses at 2 ms and ten at 12 ms. It does not turn that into stops per hour.
- **Evidence type:** code reading and estimate. The error rates are examples, not measurements. **Confidence:** high for the logic. Low for any real rate, because no link exists.
- **What we could not find:** a measured error rate for a short on-board serial link beside a 60 kHz motor bridge. We did not search widely for it.
- **Affects:** `docs/rev-e/RENEWAL.md`, `docs/rev-e/STANDING.md`, `docs/independent-commercial/topics/FALSESTOP.md`.

### 8. The current comparison may stop healthy drives above roughly 24 to 42 A

- **Claim:** two sensors on the same phase may differ by 144 counts summed over 12 samples (`checker.sv` lines 62–63).
- **Sum:** 144 / 12 = 12 counts a sample. 12 × 100 A / 2048 = 0.586 A. That limit does not grow with current, but sensor gain error does.
  - TI gives the TMCS1133 up to ±0.4% gain error new, ±0.5% over life and ±50 ppm/°C ([datasheet, electrical table](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=8)). Its first page sums this up as less than 1.4%.
  - One such sensor at its limit, against a perfect one: 0.586 / 0.014 = 41.9 A.
  - Two sensors as the project models the second one, ±0.6% gain and ±0.15% offset, in opposite directions: offsets take 2 × 0.146 = 0.293 A. The rest, 0.293 / 0.012, is reached at 24.4 A.
- **Tests so far:** in the 344 histories behind MONITOR, the largest peak in the 88 ordinary runs is 18.36 A, and no request is above 15 A (`reve/evidence/logic-streams.csv`). The goal is 30 A continuous and 60 A peak (requirement ELE1).
- **Evidence type:** hand sum on a maker's specification and code. **Confidence:** medium. This is a worst case. Calibrating each board would remove most of the starting error, but not ageing or temperature.
- **Which part is the second sensor is not fixed.** The TMCS1133 is the page's choice for the analog cutoff. We use it as a realistic example.
- **Affects:** `docs/rev-e/MONITOR.md`, `docs/rev-e/DISAGREEMENT.md`, `docs/independent-commercial/topics/REVEINJOINT.md` (another cause of needless stops, besides the warm winding).

### 9. The monitor does not see what the drive sends to the motor

- **Claim:** its data inputs are the marker, the two lanes, and the permission and restart signals. Gate commands, output voltage, supply voltage and requested current are absent.
- **Meaning:** a drive with honest sensors and a wrong output is caught only if angle, current or marker looks wrong. The page says a timer marker "can look valid when the PWM writer freezes" ([PACING](../../../rev-e/PACING.md) line 17).
- **Supporting result:** in our joint simulation, a program that believes its own wrong voltage escaped the monitor about half the time ([WEAKOUT](../../topics/WEAKOUT.md) line 9).
- **Step backwards from Revision C:** its `pulse_guard` watched twelve gate commands. It found a frozen non-zero pattern in 52 to 58 µs ([CLOCK, Revision C](../../../rev-c/CLOCK.md)). We found no Revision E page that uses it.
- **Evidence type:** code reading. **Confidence:** high for the missing inputs.
- **Affects:** `docs/rev-e/FINDINGS.md` line 53, `docs/rev-e/VERIFICATION.md` (V1).

### 10. The fast analog cutoff has 28 ns to spare, and two of its times have no guaranteed maximum

- **Claim:** the cutoff keeps the current below 72 A only if sensing, comparing and switching off take 451 ns or less.
- **Check of the sum:** slope = ((55 + 0.0996 × 384) × 2/3 + 0.070 × 72) / 5.445 = 12.34 A/µs. Room left: (72 − 71.651) / 12.34 = 0.028 µs. This agrees with [LEVER](../../../rev-e/LEVER.md) line 39.
- **Sensing, 150 ns assumed:** TI gives 120 ns response as a typical value, with no maximum. Bandwidth is 1.1 MHz typical ([datasheet p. 9](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=9)). A simple filter of that bandwidth lags a ramp by 1 / (2π × 1.1 MHz) = 145 ns. So 150 ns is a typical figure, not a safe one.
- **The sensor's own alarm pin is too slow here:** up to 250 ns (same table).
- **Comparing, 55 ns:** confirmed. TLV3201 maximum over temperature at 5 V ([datasheet p. 5](https://www.ti.com/lit/ds/symlink/tlv3202.pdf#page=5)).
- **Driver input to output, 50 ns:** confirmed. LMG1205 maximum ([p. 7](https://www.ti.com/lit/ds/symlink/lmg1205.pdf#page=7)). It has no enable pin, so the veto must block all six inputs.
- **A trap in the alternative driver:** the UCC27282's enable pin takes 1.5 µs (typical) to switch off, and only one package has the pin ([datasheet](https://www.ti.com/lit/ds/symlink/ucc27282.pdf#page=5)). Sum: 71.651 − 0.451 × 12.34 = 66.09 A at the comparator limit. Adding (0.205 + 1.5) µs × 12.34 = 21.0 A gives **87 A**, above the 72 A ceiling. Its inputs take 30 ns at most, so use those.
- **Evidence type:** maker's specification and hand sum. **Confidence:** high for the datasheet values. Medium for the 87 A, which uses a typical delay and a constant slope.
- **Affects:** `docs/rev-e/LEVER.md`, `docs/rev-e/GATES.md` line 23, `docs/rev-e/CREST.md`.

### 11. "No false shutdown" covers 3.8 seconds

- **Claim:** the 88 ordinary histories hold 226,560 periods (`reve/evidence/logic-groups.csv`).
- **Sum:** 226,560 / 60,000 = 3.78 s on eight simulated machines. With no stops seen in that time, the true rate could still be up to about 3 / 3.78 = 0.8 a second (95% limit, if the periods were independent).
- **What would be needed:** to support one stop in 1,000 robot hours, about 3,000 hours × 24 joints = 72,000 joint-hours without a stop.
- **Contrary results we already have:** 8 of 704 healthy runs stopped in the newest set ([REVENEW](../../topics/REVENEW.md)). 7 of 14 healthy machines stopped in our joint, traced to warm copper ([REVEINJOINT](../../topics/REVEINJOINT.md)).
- **Evidence type:** hand sum on our simulation. **Confidence:** high.
- **Affects:** `docs/rev-e/MONITOR.md` line 17.

### 12. The restart order is strict, and the checks on it are good

- **Claim:** after any stop, five things must happen in order: 49 good readings (49 × 16.67 µs = 0.82 ms), a test with the proof signal low, the proof signal high, a new host message, then a button released and pressed.
- **Source:** `rearm.sv` lines 28–32 and 47–64. The proof uses the full 49 count and has no assumption except a reset at the first clock (`reve/lab/formal/restart.svh`). Damaged copies of the logic fail it.
- **Limits:** the monitor cannot know whether "proof low" really switched the gates off. It only sees a wire. The [page](../../../rev-e/MONITOR.md) says so.
- **A gap in the test method:** a veto pulse shorter than the flip-flop's minimum could dip the permit without latching. The test bench has ideal timing, so it cannot show this. The outside veto should latch by itself.
- **Evidence type:** code reading. **Confidence:** high for the order. Low for the short-pulse case, which is an inference.
- **Affects:** requirement SAF1, `docs/rev-e/VERIFICATION.md` (V1).

### 13. The small FPGA in the price is not the one that fits

- **Claim:** the $269 drive is priced with the UP5K. The combined monitor misses the project's own reserve on that chip: 4,346 of 5,280 cells, 122 over the 80% limit, and −1.18 ns on one timing estimate.
- **Source:** [PRICE](../../../rev-e/PRICE.md) line 15, [OBSERVER](../../../rev-e/OBSERVER.md) lines 3 and 25. OBSERVER budgets about $10 more per axis for the larger chip.
- **Limit:** the overrun comes with the extra wheel reader. Without it, 4,064 cells fit (77%).
- **Evidence type:** the project's tool results. **Confidence:** high. **Affects:** `docs/rev-e/PRICE.md`.

## Where our pages and the sources disagree

| File and line | What it says | What the source says |
|---|---|---|
| `docs/rev-e/MONITOR.md` 1 | "A small FPGA can independently withdraw a vote in time" | Not if its own clock stops or its program is missing. The body of the page says part of this, the title does not |
| `docs/rev-e/MONITOR.md` 17 | "No false shutdown" for ordinary operation | True for 3.78 s at 18.4 A or less |
| `docs/rev-e/MONITOR.md` 28 | Permission falls at count 318 "in the first bad interval" | True, but the fault began 4 to 21 µs before that interval |
| `docs/rev-e/DISAGREEMENT.md` 30 and 33 | Limits of 48 counts, 1,280 units and about 21.1° | The logic uses 72, 1,536 (8.4°) and 4,608 (25.3°), as `ADJACENT-TEST.md` later chose. DISAGREEMENT does not point there |
| `docs/rev-e/LEVER.md` 11 | 150 ns for sensing, inside a "latest possible action" | TI gives typical values only. No maximum exists for the analog output |
| `docs/rev-e/GATES.md` 23 | For UCC27282, "Input interlock and enable help" | Leaves out that the enable takes 1.5 µs typical to switch off. That alone breaks the 72 A bound |
| `docs/rev-e/PRICE.md` 15 | Drive priced with the UP5K | `OBSERVER.md` 3 prefers the larger chip for the combined design |
| `reve/HANDOVER.md`, controller row | Points to the logic folder as the implementation | `monitor.sv` there lacks the clock correction (finding 5) |
| `docs/independent-commercial/RECOMMENDATION.md` 84 | The monitor noticed half of 160 faults within 0.063 ms | Fair, but the monitor's chip, link and clock never failed in those runs |

**Claims that held up:** the hard veto acts without a clock. A held-high renewal cannot extend permission. The first cause is stored. A tag repeats after 65,536 / 60,000 = 1.0923 s. 81 ticks, 3.375 µs, remain after the decision. The monitor cannot switch anything on.

## What remains unknown

- Where the monitor's supply, reset and clock come from, and what they share with the drive.
- What stands between the permit pin and the six gate inputs. No circuit is drawn.
- Which chip sends the witness lane. If the drive's processor sends both, the two lanes are not independent.
- What the logic does in a supply dip. The iCE40 is specified from 1.14 V. Its reset trips at 0.79 V or below, for guidance only (Table 4.4, p. 31). Between those two voltages nothing is promised.
- How the ECP5's pins sit before loading.
- The real error rate of the lanes and the host link.
- The real spread between two current sensors at 30 to 60 A, hot and aged.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Stop the monitor's clock**
- **Question:** does permission end when the monitor's clock stops, high or low, at any tick?
- **Why:** finding 1. No existing test asks it.
- **Method:** in the existing test bench, run until permitted, freeze the clock with the veto good, and read the permit for 10 ms of simulated time. Repeat with a toggling output and a modelled one-shot of 40 µs.
- **Expected by hand:** level output: on for ever, 400 of 400 ticks. Toggle plus one-shot: off within 40 µs plus its tolerance.
- **Would change our minds:** any frozen tick where the level drops without the veto.
- **Load:** light. **Priority:** 1.

**Card 2. Power-up with an empty chip**
- **Question:** what do the permit wire and the gate inputs do while the FPGA is unloaded?
- **Why:** finding 2.
- **Method:** bare iCE40 board, no motor and no power stage. Permit pin with no resistor, then 10, 4.7 and 2.2 kΩ to ground. Record supply ramp, pin and "loaded" signal, with good, blank and damaged memory.
- **Expected by hand:** no resistor: near 3.3 V. 4.7 kΩ: 0.05 to 0.60 V.
- **Would change our minds:** a pin that stays low without a resistor.
- **Load:** hardware, low voltage only, after the owner's approval. **Priority:** 1.

**Card 3. False stops at real currents**
- **Question:** how often does the sensor comparison stop healthy drives at 20, 30, 45 and 60 A?
- **Why:** finding 8.
- **Method:** feed the comparison pairs of readings with gain errors of 0.3, 0.6 and 1.4%, offsets and noise. No motor model is needed at first.
- **Expected by hand:** no stops at 15 A. At ±0.6% in both sensors and ±0.146 A offset, first stops near 24 A. At 60 A and 1.4% in one sensor, 0.84 A against 0.586 A: stop.
- **Would change our minds:** no stops at 60 A with 1.4% error.
- **Load:** light. **Priority:** 2.

**Card 4. One bad packet, then two**
- **Question:** what does tolerating one bad packet cost in missed or late faults?
- **Why:** finding 7.
- **Method:** repeat the 344 stored histories with "stop on the second bad packet in a row", for transport errors only.
- **Expected by hand:** 16.67 µs later for link faults, no change for sensor alarms. If bad packets are independent at rate p, stops fall from p to about p² per period.
- **Would change our minds:** any hazard that becomes late. One motor had only one spare period.
- **Load:** heavy if the histories must be rebuilt, otherwise light. **Priority:** 3.

**Card 5. Wrong output, honest sensors**
- **Question:** which wrong gate patterns escape the monitor?
- **Why:** finding 9.
- **Method:** freeze the gate writer while the marker continues, at 30, 50 and 100% voltage. Compare the monitor alone, and the monitor plus Revision C's guard.
- **Expected by hand:** a frozen pattern goes unseen until the angle or current rules object. Revision C's guard: under 60 µs.
- **Would change our minds:** the monitor alone catches all of them within 60 µs.
- **Load:** heavy. **Priority:** 2.

## Sources opened

| Source | What we read |
|---|---|
| `reve/controller/rtl/`: monitor, rearm, reader, checker, renewal, renewed, reduced, pace, scope, observer, listener, travel, rim, split | All lines |
| `revc/rtl/pulse_guard.sv`, `docs/rev-c/CLOCK.md` | All |
| `reve/lab/monitor.cpp` (part), `monitor_proof.py` (part), `formal/restart.svh` (first 30 lines), `pacing.py` (matching lines) | Test and proof scope |
| `docs/rev-e/`: MONITOR, VERIFICATION, WIRETIME, RENEWAL, PACING, DISAGREEMENT, OBSERVER, LEVER, ADJACENT, CREST, STANDING, GUARD, LOGIC-TEST, RACK-STOP, RESPONSE, INTERLOCK, RESISTOR | Read. FINDINGS, GATES, PRICE, TRACE and VETO-TIME in parts |
| `REQUIREMENTS.md` | Requirement table and matching lines |
| `reve/evidence/logic-groups.csv`, `logic-streams.csv`, `logic-proof.csv` | Counts, peaks, delays |
| [Lattice iCE40 UltraPlus, FPGA-DS-02008 rev 2.0](https://pages.hmc.edu/brake/class/e155/fa23/assets/doc/FPGA-DS-02008-2-0-iCE40-UltraPlus-Family-Data-Sheet.pdf) | Power-up, oscillators, pin currents, loading time |
| [Lattice ECP5, FPGA-DS-02012](https://www.latticesemi.com/view_document?document_id=50461) | Section 2.14.2 and the configuration clock |
| [Lattice answer 4771](https://www.latticesemi.com/en/Support/AnswerDatabase/4/7/7/4771) | Pull-up only (read through a page summary) |
| [TI LMG1205](https://www.ti.com/lit/ds/symlink/lmg1205.pdf), [UCC27282](https://www.ti.com/lit/ds/symlink/ucc27282.pdf), [TLV3201](https://www.ti.com/lit/ds/symlink/tlv3202.pdf), [TMCS1133](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf) | Electrical and timing tables, power-up text |
| TI SN74LVC1G123 (project copy) | Function, retriggering, power-up reset of the output |
| [TI SFFS222, section 6.3](https://ti.com/document-viewer/lit/html/SFFS222/GUID-A332A1A9-375C-43CE-9793-F305BF1229FA) | Common-cause advice (read through a page summary) |

**Could not open:** Koopman's CRC tables (site did not answer, twice), so how many wrong bits the 8-bit check always catches is **unverified** here. Intel's safety drive example, AN 999 (fetch refused by a rate limit). The current iCE40 datasheet, revision 2.4, and the hardware checklist FPGA-TN-02006 were seen only as search results.
