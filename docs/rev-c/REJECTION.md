# A healthy-looking voltage can hide a missing battery

**Keep a separate indication of supply permission, an independent voltage cutoff and a check on actual braking current.** The motors can sustain their own supply while braking. In a forced-motion test a stuck resistor drew 2.05 J over 6 ms. The rail ended near 24 V and both motors remained enabled. A capacitor and an ordinary voltage detector cannot tell whether the battery is still connected.

The [test harness](../../revc/tools/reject.cpp) executes the motor logic, six phase-current receivers, position channels, simulated switching and the [wired stop](PERMISSION.md). A candidate supply and fault monitor replace ideal supply inputs in this test. They are engineering proposals. The held boards are unchanged. No physical trip or support claim follows.

## The drive has milliseconds or less to react

Both motors start on a 33.6 V supply and an 8 to 1 gear. A simulated dynamometer brings each joint to 12 rad/s. The controller requests −25 A per motor. Immediately before opening, it returns about 287 W to the source. At 4 ms the supply connection opens. Fresh commands continue regardless. The table shows 2.7 ms after that event except where indicated.

| Case | Peak rail | Last power switch off after opening | What happened |
|---|---:|---:|---|
| Capacitor and local voltage veto | 38.59 V | 460 µs | The circuit removes motor torque. A passive current tail follows. |
| Only one channel driving | 38.26 V | 1,010 µs | Same storage. Roughly half the return power. |
| Veto delayed by 2 ms after threshold | 50.99 V | 2,455 µs | The rail exceeds the 46 V comparison at 1,630 µs. |
| No voltage veto or sink | 52.30 V | Still driving | Deliberate fault. The voltage keeps rising. |
| Local 2 Ω brake resistor | 35.73 V | Still driving | 0.738 J in the resistor. No loss indication. |
| Local 5 Ω resistor | 37.56 V | Still driving | 0.666 J. Less voltage margin. |
| Resistor response delayed 400 µs | 38.59 V | 460 µs | The voltage veto still works. Slow release then pulls the rail down to 27.58 V. |
| Separate contact opens with feed | 34.48 V | 5.09 µs | Either modeled contact removes the common grant. |
| Contact indicates loss 100 µs later | 35.38 V | 105.09 µs | The upstream delay passes directly to the robot. |
| FPGA clock stops with feed loss | 36.16 V | 139.90 µs | The separate watchdog acts. The inactive FPGA still reports both axes live. The winding peak reaches 51.22 A. |

When both motors instead **draw** power at a +25 A request, the 20 V low trip removes the last switch at 1,157 µs. Starting at 23.2 V it takes just 131 µs. Do not promise the [mechanical handoff](SUPPORT.md) on those stored-energy times. An unpowered motor can keep charging the rail at high speed even after a clean electrical stop. See the [passive cases](ISLAND.md).

## Check the physical current and limit how long the local sink runs

The experiment tests a 1.5 A indication against the command to the braking resistor. A 20 µs mismatch removes external permission. These are illustrative detection times and thresholds. An ideal comparator knows the actual simulated branch current except in the failed-sensor cases.

- **Switch stuck on.** The monitor detected unexpected current in 20.06 µs. Motor switching ended at 25.15 µs. The failed resistor path remained connected. It still took 0.348 J over the 0.9 ms observation. Isolate the failed path independently and keep another way to handle returning energy. A motor veto alone cannot disconnect a failed switch.
- **Open resistor.** Missing current after a real request stopped switching at 165.12 µs. A current sensor stuck low with a working resistor produced the same protective stop. An open branch can remain hidden until requested. Proof before enabling needs its own validated stimulus.
- **Welded switch with a failed sensor.** The current monitor falsely reported no flow while the drive kept the rail inside the permitted band. Both axes remained live. Never depend on this channel alone.
- **Lost feed with working local energy absorption.** A separate allowance totals sink-current time. In the emergency-only example, start near 36.5 V and stop dissipating below 35.5 V. At 150 µs cumulative time above 1.5 A the monitor requests a latched stop. The last switch turns off 582 µs after opening. The resistor consumes 0.127 J including its tail. A failed sensor defeats a timer based on that sensor. A real thermal budget also needs temperature and repeated-pulse evidence.
- **Transmission of supply state.** If both independent contact inputs stay high, the remote indication fails. One motor driving and one braking can keep the rail in range without activating the resistor. A pilot contact opening with a plug cannot prove that a different conductor is intact. Keep a separate expiring upstream permit, direct electrical measurements and a consequence-specific mechanical fallback. Those additional paths remain unverified.

The 58 trials produced 41 withdrawals of drive permission. Two intentionally slow or missing cutoffs exceeded the trial budget. An active permission after disconnection can be intended during a controlled stop. No test here proves that continuing to drive is safe for a limb.

## The capacitors see more current than the battery

Just before opening, the baseline supply current averaged −8.54 A. The bulk capacitor bank carried 19.94 A root mean square over the same 0.5 ms. Its largest absolute current in that interval was 77.56 A. With −30 A commands it carried 23.29 A root mean square. Match each actual capacitor's frequency, temperature and sharing limits. Investigate staggered switching and short local paths. An average battery current specification cannot cover this stress.

The zero-current command during a speed ramp left about −2.59 A over the half millisecond before the 4 ms disconnect. The same measurement before a 20 ms disconnect gave −0.42 A. Reversing the imposed speed reversed the sign. These short intervals motivate a full-rotation precision test.

## The numerical checks preserve energy and earlier failures

- The [rail model](../../revc/plant/supply.hpp) connects a 20 µF fast capacitor to 940 µF of bulk storage through 5 mΩ and 5 nH. The feed has 20 mΩ and 0.65 µH. A midpoint calculation integrates the currents and work. At disconnection the model charges the feed inductance energy to a separate ideal interrupter. This was 21.3 µJ in the baseline. Actual contact voltage, arcing and the absorbing circuit remain open.
- The comparison uses a 0.5 µs measurement time constant, a 38 V or 20 V latch with 5 µs delay and a 35/34 V resistor request with 3 µs delay unless overridden. A second test uses the higher emergency thresholds. The supply monitor acts on the simulated external contact and voltage permissions. Its delay, supply independence, contact timing, tolerances and common failures need physical implementation. The two damped mechanical masses and emergency brake are absent. The dynamometer supplies whatever power is required to maintain speed.
- With two and four electrical subdivisions per 36 MHz clock the peak changed by 4.46 mV in the capacitor case and 0.51 mV with a 2 Ω resistor. The worst rail energy mismatch was below 3.3 pJ. The motor used voltage from the beginning of each step. The separate energy error from this coupling was below 63 µJ after opening and fell from 5.45 to 1.41 µJ with four subdivisions on the baseline.
- Run `python3 -B -m revc.native supply` for the [charge and oscillation checks](../../revc/evidence/supply-test.json), then `python3 -B -m revc.reject` for the [source hashes](../../revc/evidence/reject.json), [case results](../../revc/evidence/reject.csv) and [sampled traces](../../revc/evidence/reject-trace.csv). Raw time −9999 µs indicates no event. A negative resistance in the input specifies a deliberately stuck-on path of that positive magnitude after opening. Status codes 1 through 4 identify feed indication, unexpected current, missing current and exhausted local allowance. The last reported active switch time equals the test duration if switching is ongoing. Traces are decimated. Score the peaks from the full-resolution run.
