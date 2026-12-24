# Fourth review: the core of version 4 holds, its edges do not yet

Attack on [small-stop-board.md](small-stop-board.md), version 4. 2026-12-23. Reading and hand sums only. Nothing was drawn, simulated, built or measured. Joint numbers are our simulation or estimates.

## Verdict

- **The two direct reset paths survive.** I found no single stuck chip *on the board* that leaves the motor on after a button press, if the drive obeys its reset.
- **The page is not finished at its edges.** It does not say what feeds wires A and B, and it leaves the shared ARM wire unprotected. One touching wire there can reach every joint.
- **One failure is named but not priced.** A shorted minus switch or clamp makes the brake slow. By hand the arm then drops **128 to 184 mm** from rest, against 16 mm.
- **The board is blind while a drive wakes,** for up to 2 s.
- **The page's own conclusion stands:** do not build it as a board of its own. The repairs below add about one chip per joint, so the count gets worse, not better.

**Words.** *A, B, OPEN, ARM, latch, clamp, W1, W2, Q1, Q3, Waking:* as in the specification. *Demand:* the next moment a stop is needed. *Hidden:* no listed test finds it. *Lead ground:* the ground wire in the reset cable between board and drive.

## Must fix, or say openly

### M1. Nobody says what feeds A and B

- **Gap 1.** B belongs to one joint, yet the button has *one* contact "in B". With 24 joints, one contact cannot sit in 24 separate wires. It must sit in something they share, or be multiplied by more parts. The page draws neither.
- **Gap 2.** The receiving end survives 24 or 42 V (R22). The sending end is not mentioned.

| Likely circuit | One failure | Result |
|---|---|---|
| Contact 2 feeds one shared line, a switch per joint passes it on | One joint's B wire touches 3.3 V. Current flows back through that switch's body diode | With the button pressed, **B stays high on every joint**. A still stops them |
| A and B come from the same 3.3 V supply | A touches 24 V. The voltage runs back through the closed contact 1 into that supply | **B's senders may be destroyed, perhaps stuck high.** A is high too. Both paths gone, only contact 3 is left (about 0.31 s) |

- **Repair:** separate feeds for A and B. A diode and a resistor at each sending end. Draw the source side, then repeat the walk with it.
- *Type:* logic reasoning about a circuit the page does not define. *Confidence:* high that it is undefined, medium for the consequences. *Affects:* R7, R22, R27, R28.

### M2. The shared ARM wire is the most delicate wire, and R22 leaves it out

| What happens to ARM | Result |
|---|---|
| Short noise pulse | The latch needs only **2.7 ns** of "low" to arm (TI SN74LVC1G74, SCES794G, section 6.6). No filter is listed. A stopped joint wakes without a person |
| Broken wire at one joint | The latch input floats. No pull-up resistor is listed. It may read "armed" for good, which is the stuck latch |
| Touches 24 or 42 V | The input allows 6.5 V (section 6.1). **The latches of every joint on that button may die at once,** in an unknown state |

- **What limits it:** A and B still reset every drive directly. A woken joint opens its brake only if pulses run and OPEN is high.
- **What does not:** requirement R30 (start locked) is not written, so a woken drive may obey an old position order.
- **Repair:** the same input network as A and B, a Schmitt chip and a pull-up at each joint. The one-pulse timer must then sit behind that filter, or its pulse must outlast it: the filter needs about 29 µs, the pulse is 10 µs.
- **Cost:** about one chip per joint. By the page's own count 28 becomes 29 for one joint, and 106 becomes 110 for four. If each joint needs its own pulse timer, more.
- *Type:* maker's specification plus reading. *Confidence:* high for 2.7 ns, 6.5 V and the gap. *Affects:* R8, R22, fault table, part count.

### M3. A slow brake is written as "yes, slowly", without its price

The table says 90 to 108 ms when the minus switch or gate M sticks. A shorted clamp, or the minus wire touching ground, does the same. **Neither is in the fault table.**

| Grip after | Hand drops, from rest, motor off at once |
|---:|---:|
| 32.4 ms, healthy | 16 mm |
| 90 ms | **128 mm** |
| 108 ms | **184 mm** |
| About 199 ms, stop at the end of the opening push | **about 630 mm** |

- *By hand for 108 ms:* 56.2 × 0.108 = 6.07 rad/s and 0.328 rad. Stopping: 6.07² / 277 = 0.133 rad. 0.461 × 0.4 m = 184 mm.
- *Last row:* the current starts at 2.51 A instead of 0.84 A. Extra time 83 ms × ln(2.51 / 0.84) = 91 ms, so 199 ms. That gives 11.2 rad/s, 1.11 + 0.45 rad.
- **When it is found:** the minus wire voltage shows it at the next *normal* closing. A switch that shorts while the brake is open stays unseen until the stop that needs it.
- **Repair:** put these millimetres in the table. Make "motor off, brake slow" a separate result in the logic check. For a raised arm, a planned stop is far better here than a reset.
- *Type:* hand sum on simulated values, gear friction left out. *Confidence:* high for the direction, low for the last row. *Affects:* the "stuck at run" table, R3, R11c.

### M4. While a drive wakes, nothing watches it for up to 2 s

- In Waking the latch is armed, both timers are quiet, and quiet is allowed. The first computer rule is switched off there by its own words, "outside Waking".
- Some drive modes make torque **without** pulses: the maker's raw voltage modes ([wires](../patches/wires.md), finding 9). One wrong order at start is enough.
- *By hand, if the current reaches 60 A:* 74.7 + 17.3 − 60 = 32 N·m past the closed brake. 32 / 0.308 = 104 rad/s². One radian takes √(2 / 104) = **0.14 s**. The rule waits 2 s.
- R30 helps only if its lock also covers the raw voltage modes. The page does not ask for that.
- **Repair:** a computer rule for Waking: any motion, or no answer from the drive within about 100 ms, drops B. The motion part matters most: 100 ms alone already allows ½ × 104 × 0.1² = 0.52 rad, about 0.2 m. The drive answers 24 to 27 ms after its program starts, plus 1 to 8 ms for the reset pin ([RESETSTOP](../../topics/RESETSTOP.md)).
- *Type:* code reading by an earlier page, hand sum. *Confidence:* high for the gap, medium for the likelihood. *Affects:* computer rules, R30, start test.

## Should fix

| No. | Problem | Evidence | Repair |
|---|---|---|---|
| S1 | **"24 V converter passes the battery through" is safe for the logic, not for the brake side.** Both plus-side switches work to 40 V, 48 V only for 400 ms. The branch can reach 42.3 V. The 8 V converter is not named, so its input limit is unknown. If it fails too, the coil sees about 42 V | TI TPS1H100-Q1 SLVSCM2D, absolute and operating tables; [STOPBOARD](../../topics/STOPBOARD.md), clamp_peak (our simulation) | Name an 8 V converter that takes the battery voltage. Change "Works" in the fault row to "brake should close, switches outside their rating" |
| S2 | **The board's power ground is missing from the fault table.** If it breaks, the coil current returns through the lead ground | By hand: 2 m of 0.08 mm² copper is about 0.43 Ω. 2.5 A gives **1.1 V**, over the 0.98 V limit of R16. Holding gives 0.36 V. With the 10 Ω that the larger board puts there, the board rises by about 12 V, and Q1's body diode passes that to the drive's reset pin | Two ground wires in the supply plug. State whether the 10 Ω is fitted |
| S3 | **A broken lead ground is missing too.** The larger board's page says no pin sees it | STOPBOARD, note under the wire table | Add as hidden |
| S4 | **Report wires can push back into the logic.** Latch, W1 and W2 are reported from the same nets that hold the stop. "Series resistors" has no value. With 1 kΩ, 42.3 V drives 42 mA into an output meant for 24 mA | SN74LVC1G74, section 6.3 | At least 10 kΩ: 4.2 mA. For the reset pin 100 kΩ |
| S5 | **A shorted coil can cost more than its own joint.** The plus-side switch limits only at 7 to 13 A. 13² × 0.122 Ω = 21 W in the minus switch, and a shared 24 V rail collapses. All its joints stop | TPS1H100-Q1, current limit row; Diodes DMN10H120SE p. 2 | Set the limit with its resistor, near 4.5 A. Say how many joints share the rail |
| S6 | **The small regulator may overheat when the 5 V converter fails.** 275 K/W. At 50 °C ambient, 75 K allows 0.27 W. Its own ground current takes 5 mA × 26.4 V = 0.13 W. The rest allows about **6 mA** for all the logic | TI TLV760 SNVSAV1A, sections 6.4, 6.5 | Add up the logic current. Overheating should switch off, which is safe, but the row says "3.3 V" |
| S7 | **Holding current that is too low has no rule.** "Coil current gone" has no number. A sagging 8 V supply may let the brake drag against a working drive | 7.2 V in a coil at 120 °C (13.3 Ω) is 0.54 A. An earlier count proposes: report at 0.54 A, close at 0.40 A ([count](../followup/brake-low-supply-COUNT.md)) | Take over those two levels |
| S8 | **The c1's pulses have no margin on a high rail.** At 3.465 V the input may need 2.17 V, by straight line between the 3 V and 4.5 V rows. The pulse arrives at 2.18 V, or 2.12 V with a larger capacitor | SN74LVC1G17 SCES351Y, table 5-1; [watching](../stopboards/watching.md) (our simulation) | Concerns the c1 drive, not the x1 of the virtual joint. Fails towards "stop" |
| S9 | **"Not remembered" needs plainer words.** With a stuck latch, letting the button out wakes the drive **without ARM** | Logic reading | Say so. The computer must keep B low after every press |

## The walk

"Yes" assumes a drive that obeys its reset. *On* and *open* are the bad results. "Computer" means it reacts by the page's rules.

### Inputs and memory

| Failure | Motor off on demand? | Brake closed on demand? | Who notices |
|---|---|---|---|
| A input chip or wire high | Yes, by B | Yes | Start, step 2 |
| B input chip or wire high | Button: yes, by A. Computer: only by stopping the whole robot | Same | Step 4 |
| A or B low, broken or slow supply | At once | At once | At once |
| A touches B | Button: yes. Computer's B: held up by A, or it pulls A down | Same | Step 2 or 4 |
| **A or B sending end destroyed by 24 V (M1)** | **Perhaps on** | **Perhaps open** | Nobody listed |
| OPEN high | Yes, for all stops except the planned one | Same | Computer |
| OPEN low or broken | Works against the closing brake until B drops | Yes | Computer |
| Health wire at a level, or broken | At once | At once | At once |
| Health wire broken and noisy | **On**, if the drive then freezes | **Open** | Hidden |
| Latch armed, or quiet gate stuck | Button, computer: yes. Silence: **on** until B drops | Yes | Step 9 |
| Latch cleared, watcher output low | Off | Closed | At once |
| Quiet gate has lost *one* of its inputs | Yes, by the other timer | Yes | **Hidden, new** |
| Gate P or M has lost its latch or timer input | Yes | Yes, by the other gate | **Hidden, new** |
| **ARM wire broken, noisy or at 24 V (M2)** | Button, computer: yes | Yes | **Not listed** |
| Slow-clear capacitor open / shorted | Yes / never arms | Yes | Step 4 / at once |

### Timers, reset and stop wire

| Failure | Motor off on demand? | Brake closed on demand? | Who notices |
|---|---|---|---|
| W1 or W2 on, off, or slow | Yes, by the other | Yes, through the latch if its own timer is the stuck one | Step 9. Slow: hidden |
| Q1 or its release parts dead | Yes, by Q3. Silence with a frozen drive: **on** until B drops | Yes | Step 2 or 3 |
| Q3 or its release part dead | Yes, by Q1 | Yes | Step 4 |
| Q1 or Q3 shorted | Off | Closes | At once |
| Drive's 3.3 V lead broken | As Q1 dead | Yes | Step 2 |
| Reset lead broken or at 3.3 V | By the stop wire, if the program lives | Yes | Pin voltage, at once |
| Lead ground broken (S3) | Yes, through the power ground | Yes | Hidden |
| Stop wire low | Yes, by reset | Yes | Hidden |
| Drive ignores reset, shared branch | **On** | Yes, but overpowered | Computer |

### Brake side and supplies

| Failure | Motor off on demand? | Brake closed on demand? | Who notices |
|---|---|---|---|
| Plus switch shorted, plus wire at 24 V | Yes | Yes | Minus wire voltage |
| **Minus switch or clamp shorted, minus wire to ground (M3)** | Yes | **Slowly, 128 to 184 mm** | Next normal closing |
| Either switch open, coil or its wire broken | Works on until B drops | Yes | Computer |
| Coil shorted, plus wire to ground (S5) | Yes | Yes, perhaps on every joint of the rail | Rail report |
| Minus wire at 24 V | Rail shorted by the minus switch: all its joints stop | Yes | At once |
| 8 V diode shorted | Yes | Yes. The push reaches the 8 V converter's output | **Hidden, new** |
| 8 V too low, not missing (S7) | Works on | **May drag** | Nobody listed |
| 24 V missing or dipping | Yes, when the logic rail falls | Yes | Rail report |
| 24 V rail at battery voltage (S1) | Yes | Should close; switches outside their rating | Rail report |
| 5 V or 3.3 V converter passes through | Yes | Yes | Rail report (S6) |
| 3.3 V low, slow or dipping | Yes, watcher acts at 2.75 to 2.83 V | Yes | At once |
| Same, watcher's voltage check dead | Unknown | Closed until OPEN and pulses | Hidden |
| Board dead | Yes, by Q1 | Yes | At once |
| Board's power ground broken (S2) | Yes, while the shift is under 0.98 V. With 10 Ω the drive's pin may be destroyed | Yes | Nobody listed |

**Hidden kinds:** the page counts 7. The walk adds four: a lost gate input, a shorted 8 V diode, a broken lead ground, a slow timer. All four are harmless alone.

## Attacked and not broken

| Claim | Check |
|---|---|
| Slow clear, 18 to 170 ms | 10 kΩ with 70 kΩ gives 8.75 kΩ and 0.41 V. 8.75 k × 4.8 µF × ln(2.89 / 1.90) = 17.6 ms. 8.75 k × 12 µF × ln(2.89 / 0.58) = 169 ms. TPS3808 SBVS050N, 70 kΩ row, 0.3 and 0.7 of the supply |
| The 10 µF capacitor may stay charged when the 3.3 V dies | That input allows 7 V whatever the supply is (TPS3808, section 6.1) |
| Reset levels | 0.14 mA × 100 Ω = 14 mV. BSS138 threshold 0.8 to 1.5 V at 1 mA (onsemi BSS138/D Rev. 7, p. 2) |
| Q1 when hot | Worst leakage 5 µA at 50 V and 125 °C. Through 330 kΩ that is 1.65 V, so 1.65 V is left, against 1.5 − 0.2 = 1.3 V. Thin, but it switches on |
| A and B act in time when a *contact* opens | The capacitor then empties through 20 kΩ, not 10 kΩ: 44 µs × 1.31 = **58 µs**, not 29 µs. Still under 0.1 ms |
| Watcher G30 with a 5 % regulator | Lets go at 2.90 V, regulator gives 3.135 V at least |
| Minus switch driver at 8 V through 2.2 kΩ | Starts by 4.65 V, needs 2.4 V at its input. Holds its output low with a floating input (TI UCC27517 SLUSAY4D, sections 7, 8.5) |
| Drop table, 5 and 12 ms | 40 and 76 mm repeated by hand |
| Part count | 26 per joint plus 2 is 28; four joints 106 |

## What the logic check must add

- The *sending* ends of A and B, and all wires R22 leaves out: ARM, six reports, supply order, reset lead, both grounds, coil wires.
- "Motor off, brake slow" as its own result.
- Every input of every gate broken on its own, not only every output stuck.
- Torque without pulses during Waking.
- **By hand:** with M1, M2, M4, S1, S2 and S7 repaired, only three cases stay bad with a working computer: a noisy broken health wire, a drive that ignores its reset on a shared branch, and the slow brake. **Would change my mind:** a fourth.

## Experiment cards

*Proposals only. Any hardware step needs its own decision first.*

| Question | Why it matters | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Can any one failure at the sending end defeat both A and B? | The button | Draw two source circuits for 24 joints. Walk each part and wire | Shared feed fails, separate feeds with diodes pass | A single failure with separate feeds | reading, 1 |
| How long does the brake take with the clamp shorted, holding and at the end of the push? | M3 | Brake on a fixture, no arm, coil current and grip time, 30 closings each | 90 to 108 ms, and about 199 ms | Under 50 ms | hardware, 2 |
| Does the ARM wire pick up pulses beside motor cables? | M2 | Unloaded motor switching, latch watched, wire open and closed | Unknown, no basis for a number | No event in an hour, open and closed | hardware, 3 |

## Not checked

- Prices, the stored runs, the patches themselves, LTC6993, and the brake maker's sheets.
- The drive processor's own limit for voltage on its reset pin.
- WIMA, ES1D, SMCJ58A and the TPS48111 delay sums, beyond a glance at the switch chip's input levels.
- Two failures at once, except where a hidden one is named.
- Data sheets were local copies, except BSS138 and DMN10H120SE, fetched today from their makers.
