# Review: the small stop board has one silent hole in its stop button and must be repaired before anyone models it

Attack on [small-stop-board.md](small-stop-board.md). 2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. Joint numbers are our simulation or estimates.

## Verdict

- **The core stands.** Brake and reset at once on silence, two timers, a clamp, and a planned stop that looks before it lets go: I found no error in these.
- **"One stuck timer or switch never costs the brake" is true, but it hides the latch.** One stuck latch makes PERMIT, and so the stop button, do nothing at that joint (attack 1).
- **Pressing the start button can itself drop a load or start a joint**, depending on how a drawing reads R8 (attack 2).
- **The opening push has no guard.** Both ways it can fail are missing from the fault table, although our own pages describe them (attack 3).
- **One rule cannot be obeyed.** Settings may only be saved in Stopped, but in Stopped the drive is held in reset (attack 4).
- **Repair 1 to 5 on paper before the logic simulation (open question 3).** Most repairs are a gate or a sentence.

**Words.** *Latch, PERMIT, OPEN, ARM, reset lead:* as in the specification. *D input:* the latch copies this input when its clock input rises. *Opening push:* the short 24 V that opens the brake before 8 V holds it.

## Attacks, worst first

### 1. A stuck latch disconnects the stop button

| Step | What happens |
|---|---|
| Before | The latch output sticks at "armed". Nothing shows until self-test step 7 or 8, up to a shift later |
| Demand | The stop button opens, PERMIT falls |
| Board | PERMIT reaches only the latch. The latch does not move. Both timers still see healthy pulses, and OPEN is still high |
| Result | **Brake open, motor on, supply on** |

- *Why:* the drawing sends PERMIT only to "clears". Both brake switches need "latch, their own timer and OPEN".
- *The page says less:* its row "Latch stuck armed" covers only a drive that goes silent later. Its summary counts the latch as weak only "for reset and cut".
- *Also lost:* the trip for a low 24 V rail, which takes the same way.
- *What still helps:* the computer can drop OPEN or stop its orders, if it knows about the button. The page does not require that.
- *Repair:* PERMIT also blocks both brake switches and works the reset transistor directly, beside the latch. Add a fault row, and test PERMIT with the latch output forced high.
- *The page's own improvement* (timer W2 acts on the supply cut) does not repair this, because the pulses go on.
- Type: logic reading. Confidence: high for the logic as written. Affects: R7, drawing, fault table.

### 2. R8 allows two circuits, and each has a trap

R8 says: ARM sets the latch by its edge, only while PERMIT is high and OPEN is low. It does not say what a press does while the joint is running.

| Natural drawing | Sequence | Result |
|---|---|---|
| Condition on the D input | Joint runs, so OPEN is high and D is low. Somebody presses ARM | The latch copies "low". **A healthy joint trips and drops its load** |
| Condition gates the clock | Button is held or stuck. A trip comes, then OPEN is low and PERMIT returns | The gate output rises. **The latch arms without a new press** |

- The first case is likely in use: the page suggests one button for all joints. Restarting one joint would then trip all the others.
- **Contact bounce** is a third trap. A button also chatters when released. Hold it, trip, release: the chatter gives rising edges, and the joint arms. R8 promises "one press, one start".
- A slow, filtered button signal cannot go straight to the latch: its inputs must change within 10 ns per volt at 3.3 V (SN74LVC1G74 sheet, recommended operating conditions). A Schmitt input is needed.
- *Limit:* arming alone does not open the brake. It releases the reset and starts Waking.
- *Repair:* write "a press while armed changes nothing", "a release never arms", and "the button must have been open for 50 ms before a press counts" (our choice). Then draw it.
- Type: logic reasoning, maker's specification. Confidence: high that the text permits both. Affects: R8, state table, open question 3.

### 3. The opening push can stick on or stay away, and nobody notices

**Stuck on: 24 V stays on a coil meant for 8 V.**

- Current is 24 / 9.55 = 2.5 A instead of 0.84 A. Heat is 60.6 W instead of 6.7 W (mayr B.8981.EN p. 15).
- By an estimate in [brake-low-supply](../followup/brake-low-supply.md), 60 W takes the brake from 60 to 120 °C in about 4 min. mayr takes off 30 % of the torque above 100 °C.
- [STOPBOARD](../../topics/STOPBOARD.md) gives up to **81 ms** to grip then, not 32. With reset at once, from rest: 39.4 × 0.0816² × 0.4 m = **105 mm**, not 16.
- The larger board closes the brake above 1.45 A for this reason. The small board reports only "above 0.4 A".

**Missing: only 8 V arrives.**

- The coil still takes 8 / 9.55 = 0.84 A. The report says "above 0.4 A", so all looks well.
- The brake may stay partly closed, and the drive turns against it. mayr lists "No overexcitation" as prohibited (p. 19).
- [The low supply review](../followup/brake-low-supply-REVIEW.md) already reported exactly this for the larger board.

*Repair:* two current levels, not one: above about 1.1 A at the end of the push, and below 1.45 A from 0.6 s on. A push that fails either check closes the brake. The first level proves only that 24 V arrived.
Type: maker's specification, our simulation, estimate. Confidence: high that both rows are missing, medium for 81 ms and 105 mm. Affects: R11a, R21, fault table.

### 4. "Save settings only in Stopped" is impossible

- In Stopped the reset pin is low. A drive in reset runs no program, so it cannot save.
- The first state with a living program and a motor that is off is Waking. It ends in a reset after 1.4 to 2.6 s. A reset during a save can damage the settings ([RESETSTOP](../../topics/RESETSTOP.md)). **So the only possible place is the one the rule should forbid.**
- For the same reason nobody can read the drive's fault memory after a stop, load firmware, or watch the motor angle.
- *Repair:* a service state: brake closed, coil feed blocked, reset released, no time limit. A plug that a person fits is enough.
- Type: reading of the page's own table. Confidence: high.

### 5. The low-voltage trip sits below what the push needs

- R11a wants 24 V ± 10 % **at the coil**, so at least 21.6 V. R5 trips at 21.0 to 21.6 V **at the rail**. The whole band lies at or under the limit.
- Wires and switches lose more. Our earlier page asks for at least **22.6 V** on the rail at the end of the push.
- So between about 21.3 and 22.6 V the board gives a push outside mayr's range, does not trip, and does not report it: R21 has no rail voltage.
- **The rule "open one brake at a time" is missing.** The larger board has it, because its 24 V supply gives 3 A for sure and one coil takes 2.5 A. Two pushes together ask for 5 A. The rail sags, R5 trips, and **every joint on that rail drops its load.**
- *Repair:* two levels: no push below 22.6 V, trip while holding at 21.3 V or lower. Add the one-at-a-time rule and report the rail.
- Type: maker's specification and our own limits. Confidence: high for the contradiction, medium for 22.6 V.

### 6. The self-test cannot find noise on the health wire

- The page says step 7 finds a broken health wire that picks up false pulses. In step 7 the drive ends its pulses **and its motor stops switching**. The strongest noise source is then gone, so the test passes.
- In the real fault a frozen drive may go on switching. The noise is there exactly when it matters.
- *Repair:* call this fault "not found at start". Test it once per cable: health wire unplugged at the drive, unloaded motor switching. A receiver that also rejects pulses that come too fast would help. R1 checks only for silence.
- Type: reasoning. Confidence: medium. The filter may be good enough: simulated noise was 0.44 V against 1.48 V.

### 7. The stop button takes a healthy drive away at the worst moment

- "Why reset at once" compares a silent drive and a deaf stage. It leaves out the most common user of PERMIT: a person presses the button and the drive is healthy.
- Hand sum, arm moving down at 2 rad/s, brake at 32.4 ms:
  - *Reset at once:* speed 2 + 56.2 × 0.0324 = 3.82 rad/s, angle 0.065 + 0.029 = 0.094 rad. Stopping adds 3.82² / 277 = 0.053 rad. Total 0.147 rad × 0.4 m = **59 mm**.
  - *Healthy drive brakes at 60 A:* (74.7 − 17.3) / 0.308 = 186 rad/s². 2² / 372 = 0.011 rad = **4 mm**.
- With all joints on one button, every load drops at once.
- *This does not refute R13.* The board cannot tell a healthy drive from a lying one. It shows a price that the page does not state.
- *Repair:* the button tells the computer first and lowers PERMIT a fixed, short time later, by hardware outside this board. Compare 0, 50 and 100 ms.
- Type: estimate, no gear friction. Confidence: high for the direction, low for the exact numbers.

### 8. OPEN has no memory, no filter and no fault row for "low"

- **Broken OPEN wire:** the brake closes on a moving joint while the healthy drive pushes on. At 60 A the motor gives about 4.9 N·m against 4 N·m. The table lists this for a broken coil wire, not for OPEN.
- **Loose OPEN wire:** each return starts a new push. A stop during a push puts up to 3.5 J into the clamp. At two per second that is 7 W, above the 6.5 W that Vishay allows at best (SMCJ sheet, maximum ratings, unlimited heat sink).
- The page does not say whether a short dip restarts the push. If it does not, the brake may be left with 8 V only (attack 3).
- *Repair:* after OPEN falls, ignore it for a fixed time (100 ms would be our choice). Every reopening gets a full push. OPEN low without an order makes the computer drop PERMIT.
- Type: logic reasoning, maker's specification, our simulation. Confidence: medium.

### 9. The supply is missing from the state table

- R19 cuts the supply 4 ms after **every** trip, also at the end of every planned stop. No line says when it returns.
- The 2 s window counts the drive's start *from release*, with the supply already on. If ARM also has to bring the supply back, precharge comes on top (110 ms for two heavy drives in STOPBOARD). Nobody is named to do it.
- **False pass in step 1:** an unpowered drive has no pull-up on its reset pin. "Reset pin low" then passes with a broken lead. STOPBOARD instead checks that the *released* lead sits at 86 to 93 %.
- *Repair:* add a supply column. Check the lead's level in Waking, not in Stopped.
- Type: reading. Confidence: high.

### 10. Requirements that cannot be checked or met as written

| Requirement | Problem | Better |
|---|---|---|
| R11a, 171 to 209 ms | ± 10 % is too tight for this timer type. The chip alone spreads 1.0 to 1.1 (TI SCES586E, switching table). With 1 % resistor and 5 % capacitor: about ± 11 %, so 169 to 211 ms. Large ceramic capacitors are worse | A counter, or 175 ms with ± 20 %, which is exactly mayr's 140 to 210. The shorter time costs margin on a worn brake |
| R1, 0.44 to 0.55 ms | Reachable only with a 5 % capacitor that is stable with temperature: 0.47 × 0.99 × 0.95 = 0.44; 0.517 × 1.01 × 1.05 = 0.55. Not stated | State it |
| R3, "at least 3 A" | At 26.4 V and 0 °C, copper falls to about 8.8 Ω: 26.4 / 8.8 = 3.0 A. No margin, and mayr's range goes to −20 °C | 4 A, or limit the temperature |
| R10, "first good pulses" | Not defined. FAULTWIRE warns that one change of the pin is not a pulse train. One stray edge would end the window and trip 0.5 ms later: a joint that will not start | For example 8 rising edges in a row |
| R6, "too high must end in stopped" | No level and no time | Give both |
| R22 | "Values open" | Not a requirement yet |

## Claims that need a more honest number

- **R12 quotes only the old failure.** The blind delay dropped 16 of 16 arms. The careful handover still dropped **5 of 20** with a dead brake ([HOLDARM](../../topics/HOLDARM.md)). That handover ran in a board with a processor. Run by the computer over the bus, it has never been simulated.
- **276 hours is not complete.** The subtraction is right: 445 − 29 − 20 − 120. But 445 is without the expected replacement board; STOPBOARD gives 545 with it. The self-test in the computer is also left out, as the page says.
- **"Three more wires can drop the load":** a trip also puts the drive in reset, which *might* block its shared CAN bus for 1.2 to 4 ms (RESETSTOP, unproven). The page does not mention it.

## Needless cost

- **Nine wires per joint are 9 × 24 = 216 signals** into the computer. The page names no computer with that many inputs. Collecting them needs chips on a bus, or the processor that this board avoids. Count that before calling the board small.
- **Five presses per start.** Steps 2, 3 and 8 test logic that rarely changes. Doing them daily or after service leaves two presses, at steps 4 and 9. The price: a stuck latch stays hidden longer. After repair 1 that is acceptable; before it, it is not.

## What I attacked and could not break

| Claim | Check |
|---|---|
| 16, 20 and 290 mm | Redone by hand: 16, 20 and 290 |
| 32 mm at 45 ms, 66 mm in the first 0.6 s | 39.4 × t² × 0.4 m gives both |
| Times in the trip table | Sums agree with the parts' ranges |
| The bought module misses mayr's limits | Opened: push ± 20 %, output ± 20 %, "not the only safety disconnection" |
| mayr's 140 to 210 ms, 8 V, 24 V, "prohibited" | Opened: pp. 15, 18, 19, 20 |
| TPS1H200A at 2.5 A, BSS138 from 0.8 V, SMCJ58A 64.4 to 71.2 V | Opened, right |
| One stuck timer or brake switch | Brake still closes, as claimed |

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A.** Do repairs 1 and 2 close the holes? Both are silent | Add to open question 3: latch output forced high, then PERMIT low; ARM pressed in every state; button held through a trip, then released with 5 ms of bounce | As written: brake stays open; a running joint trips, or a joint arms by itself | The written logic already passes | light, 1 |
| **B.** What does a failed push cost? | Repaired comparison, two rows: push stuck on, push missing | 105 mm from rest; a dragging brake | Under 32 mm, and noticed without new levels | heavy, 2 |
| **C.** How long may PERMIT wait after the button? | Same runs: 0, 50, 100 ms, healthy and lying drive, moving arm | Healthy: 59 against 4 mm at 2 rad/s | Lying drive loses more than the healthy one gains | heavy, 2 |
| **D.** Does the health filter hold beside a switching motor? | Bench, unloaded motor, health wire open at the drive | No pulses below 183 pF per metre | Any pulse counted | hardware, 2 |

## Not checked

- Prices, the drive code, and the stored runs behind 119 and 28 of 154.
- `circuits.py`: the 81 ms and 64 ms were taken from STOPBOARD and `circuits.json`.
- No web search was made. All data sheets were local copies.
