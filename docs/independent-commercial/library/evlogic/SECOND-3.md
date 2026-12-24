# Second review 3 of 3: would the proposed changes help?

**Nothing in this report changes what to buy, wire or program first.** The advised plan is bought drives plus our stop boards. Those boards already have the "alive" timer that finding 1 asks for, and their program is already tested with planted mistakes. Findings 1 to 4 are real gaps in Revision E's written design. They should be fixed on paper before anyone builds its monitor, but three of the four fixes need a correction.

Written 2026-12-23. I assumed each finding is true and asked: does the change cure it, what new failure does it bring, is it already handled, and is there a cheaper way? This is code reading and hand sums. Nothing was run. No Revision E hardware exists.

**Terms.** *Permit* is the monitor's "may run" wire. *Veto* is an outside wire that removes permission without a clock. A *one-shot* is a timer chip whose output stays high for a set time after each input edge. *Period* is one 60 kHz switching period, 16.67 µs.

## Verdicts

| # | Proposed change | Verdict | Main reason |
|---|---|---|---|
| 1 | Make permit a toggling signal with an outside timer | **Uphold with correction** | It cures a stopped clock. But add it beside the level permit, not instead of it |
| 2 | 4.7 kΩ from permit to ground | **Uphold with correction** | Needed with the timer too, not only without it |
| 3 | Design the reset source, read the fault record first | **Uphold with correction** | Real gap. Reading first is right. Splitting the reset is not a free shortcut |
| 4 | Test the current rules at 20 to 60 A | **Uphold with correction** | The sum already shows the 0.293 A rule cannot serve 60 A. Change its shape, then test |
| 5 | Number and time-stamp every current reading, also in our firmware | **Not upheld** | Already required for Revision E. Little use on moteus. It does not catch a frozen sensor |
| 6 | Correct the fault names (`prepared.h`, `advance.h`) | **Uphold**, low priority | Two lines. A wrong name sends a builder to the wrong part |
| 7 | Keep the reason for a veto near a clock edge | **Not upheld** as a change now | The stop works, and the stored samples show the veto wire |
| 8 | Commit the generated logic | **Uphold with correction** | One note saying which script makes the tested design is enough for now |
| 9 | On our stop boards, plant each fault first | **Not upheld** as a change | Already done: 508 planted mistakes, and a start test for the timer |
| 10 | Rescale the 240-count pulse limit | **Uphold**, low priority | One line. No studied stage trips it |

Findings 6, 7, 8 and 10 are not in the report's own list of five changes. I judged the fix that each one implies.

## Details

### 1. Toggling permit: right idea, wrong place

- **It cures the fault.** `permit` is a stored bit, and only the veto clears it without a clock (`rearm.sv:19-23, 33`). An outside one-shot sees a stopped clock as "no more edges".
- **New failure if it replaces the level: slower stops.** The one-shot must outlast one period. Our stop board page allows 25% error on this timer type ([STOPBOARD](../../topics/STOPBOARD.md), line 280). So its nominal time must be at least 16.67 × 401/400 ÷ 0.75 = 22.3 µs. With 25 µs nominal, the longest is 31 µs.
  - Every stop would then take up to 31 µs more: 17 to 34 µs becomes up to 65 µs.
  - Revision E's own table shows 0 of its cases reversing at 5 µs, 1 at 50 µs and 5 at 100 µs ([WITHDRAWAL](../../../rev-e/WITHDRAWAL.md), lines 18-20).
- **Correction:** keep the level permit. Add a second pin that pulses once per period only while `running` is set. Allow the gates only when level **and** one-shot output are both high. Normal stops stay fast. A stopped clock stops within about 31 µs.
- **New failure it still brings:** the one-shot itself can stick high. Test it at each start by stopping the pulses, as STOPBOARD line 253 does.
- **Already handled?** For the stop boards, yes: alive timer U1. For Revision E, the gap is known and open: gate V1 in [VERIFICATION](../../../rev-e/VERIFICATION.md) lists "clock loss".
- **Who acts:** only somebody who takes Revision E's monitor further.

### 2. The pull-down is needed with the timer as well

- **Why the timer alone is not enough.** The one-shot SN74LVC1G123 also starts a pulse when its clear pin rises while input A is low and input B is high (TI SCES586E, section 7.1). An unloaded iCE40 pulls its pin high. If the veto drives the clear pin, releasing the veto would give one false "allowed" pulse.
- **The resistor closes that hole.** 138 µA × 4.75 kΩ = 0.66 V. That is below the same chip's 0.8 V low limit at 3 to 3.6 V. With B low, the clear pin cannot start a pulse.
- **Correction:** fit it on the level pin **and** on the pulse pin, whichever FPGA is chosen. The larger ECP5 pulls down by itself while loading, but a broken track still floats.
- **Cost:** two resistors and about 0.7 mA each while high. **New failure:** an open resistor goes unnoticed. That is acceptable, because it matters only together with an unloaded chip.

### 3. Reset: a real gap, and no free shortcut

- **Already handled in part.** [MONITOR](../../../rev-e/MONITOR.md) says to capture the reason in a separate recorder before clearing it. The [handover](../../../../reve/HANDOVER.md) asks for an explicit reset after withdrawal. What is missing: that recorder shares the same `reset` wire and loses its index (`renewed.sv`, `reduced.sv`, `capture.sv:132-137`).
- **The obvious cheap fix fails.** A separate reset for the recorder looks simple. But the recorder counts its own periods from reset and expects samples at count 318 (`capture.sv`, `if(tick!=318)desync<=1`). Reset the two at different moments and it reports missed data.
- **So "read first, then reset" is right.** Add a time limit, so a dead recorder cannot block a restart for ever. After the limit, store "record not read" and carry on to the normal manual restart.
- **How often it would matter.** 24 joints × 1,000 messages a second = 24,000 a second. If 1 message in 10 million were lost, that is one full reset every 417 s. The loss rate is an example, not a measurement.
- **A second choice the report leaves out:** the 2 ms limit covers just two message slots, and `renewal.sv` refuses the message after a lost one. Tolerating one loss needs a longer limit or more frequent messages, not only a new reset. [STANDING](../../../rev-e/STANDING.md) already studies 12 ms, which spans ten misses. Decide this before drawing the reset circuit.

### 4. The sum rule: change it, then test it

- **The answer at 60 A is known by hand.** The false sum is 2gI. To stay under 0.293 A at 60 A, g must be below 0.293 ÷ 120 = 0.24%. Revision E's own model gives its second sensors ±0.6% ([DISAGREEMENT](../../../rev-e/DISAGREEMENT.md)).
- **Our simulation already met it.** With 0.3% error between phases and 0.09 A noise, the monitor stopped 5 of 7 healthy machines ([REVEINJOINT](../../topics/REVEINJOINT.md), "Noisier current readings").
- **We already have a better number.** For the same check in the drive, moteus needs 6 A. With Revision E's sensors there was no trip in 400,000 draws even at 3 A ([FALSESTOP](../../topics/FALSESTOP.md), "Every check, on both drives"). That is our simulation, for our arms, not for 60 A.
- **Correction:** make the limit a fixed part plus a share of the measured current. Then run the experiment card on the new rule as well as the old one.
- **What it costs:** a wider limit misses a dead sensor on a joint that draws little current. At 3 A fixed, a dead sensor below 3 A goes unseen. State that on the page.
- **No effect on the bought drives.** Our 6 A rule for them does not use this limit.

### 5. Numbering current readings: not worth a change

- **Revision E already asks for it.** [TRACE](../../../rev-e/TRACE.md) E09 says to carry age and sequence and to refuse stale or repeated data. `gather.h` says transfer readiness and timing must be checked separately. The header simply has not caught up. No new decision is needed.
- **A number filled in by the caller proves little.** The caller that hands over an old buffer can also hand over a new number. The count must come from the converter's own transfer hardware.
- **It does not catch the likely fault.** A frozen sensor sends the same value under a new number. MONITOR says this itself. The sum rule and the second sensor are what see that.
- **On moteus there is almost nowhere for a repeat to come from.** The program waits for the converter in the same interrupt, reads it directly and clears the flag (`bldc_servo.cc`, `ISR_DoSenseCritical` and `ISR_DoSense`). There is no queue. If the start signal for that converter is lost, the wait never ends, and our watchdog patch is there for a hung program.
- **One small opening:** the "done" flag is checked for ADC3, ADC4 and ADC5. I found no check of ADC1 or ADC2, which carry two of the three currents. All share one trigger, so I rate this unlikely. If somebody wants a cheap extra, check those two flags. Do not build a numbering scheme.

### 6. Fault names

- `regulate.h` stores `E_SAMPLE|(issue<<8)`. `prepared.h` and `advance.h` store the raw code.
- The fix is the same expression in two places. It costs no time in normal running.
- **Possible side effect:** saved tables that hold raw fault codes from these routes would no longer match. I did not check every table. Look before changing it.

### 7. Lost veto reason

- The stop is not affected: `permit` includes the veto directly.
- The recorder stores `hard_ok` in every sample, so the cause can be found by hand.
- If the reset and recorder are redrawn for finding 3, add one held copy of the veto then. It is not worth a change alone.

### 8. Which logic is the tested one

- Both failures are in the safe direction. `observer.sv` will not build at all without `e_indexed`. `monitor.sv` builds, then stops a healthy drive.
- Committing generated copies creates a second version that can drift from its source.
- **Cheaper:** one line in the handover's "logic" row: the tested design is made by `reve/lab/pacing.py` and `reve/lab/observer.py`, so do not build the folder as it stands.

### 9. Planting faults first

- The stop board's program already went through this. A script planted 508 mistakes, and 491 were noticed. Of the other 17, 16 change nothing and one is listed. A second search found 8 of 8 old or planted mistakes ([BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md)).
- The start test already stops the toggling on purpose and checks the order of events (STOPBOARD, "Test at every start").
- The finding is fair about Revision E's saved results. It gives a reader a reason for care. It does not change our stop boards.

### 10. The 240-count limit

- Scaled to the new timer it is 240 × 4,000 ÷ 5,600 = 171. The smallest legal request is 183, so it would no longer trip.
- The width is then trimmed to at least 320 counts anyway (`EP_GUARD`), so the looser limit lets no shorter pulse out.
- The upper limit, 5,360, has the same slip. Scaled it is 3,829. Change both in one edit.

## What I did not check

- The Lattice pin currents. I took them from the report and its review.
- The 1.4% figure for the TMCS1133. My verdict on finding 4 does not need it.
- The count of 15 claims in finding 9.
- Any real message loss rate, timer tolerance over temperature, or sensor spread.
