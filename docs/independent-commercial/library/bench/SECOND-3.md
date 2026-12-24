# Second opinion 3 on the bench report: most warnings are right, but three of the proposed cures need changing first

2026-12-23. Lens: *if the finding is true, does the change help, what does it break, and is it already done?* Reading and hand sums only. **Nothing was run or measured.** Project numbers are simulation or estimates. I did not read the other second opinions.

**Nobody within reach of a powered joint or a hanging weight, at any step.**

## Answer

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

- **Do these:** fit the series diode, make one stop action open both circuits, and correct the bench page.
- **Change these before doing them:** the 4 N·m brake test (use 3.2), the 28 V clamp (dangerous if left in for the full-voltage step), and the one-button stop (it does not help when the computer freezes).
- **Skip as new work:** the travel question, the gear test, the larger returned-power figure and a softer line about the reset wire.

## Words

- **Clamp:** a switch and resistor that burn energy returned by a braking motor.
- **Bus:** the plus and minus wires that feed the drive.
- **Contactor:** a relay built to switch motor power.
- **Kit:** the bench-day program in `independent/commercial/studies/benchday/`.

## Table

| Finding | Change | Verdict | Main reason |
|---|---|---|---|
| 1 | Correct BENCHDAY: the arm is raised | **Uphold with correction** | Only the page is behind. The program already says it and tests the brake first |
| 2 | Limit the brake test to 4 N·m | **Uphold with correction** | mayr's test leaflet allows 3.2, held 1 to 5 s. The pass mark must change too |
| 3 | One stop action for power and coil | **Uphold with correction** | Right, but a frozen computer still leaves the coil on |
| 4 | Time a real brake before the stop boards | **Uphold with correction** | Time the click only. The kit already times the torque |
| 5 | "Plain relay" had no contact delay | **Uphold** as wording | Already found by the stop-board pages. Card F is not priority 1 |
| 6 | Check the winding without the drive | **Uphold with correction** | The useful fix is a pass mark for a cold motor |
| 7 | Quick strokes return 57 to 165 W | **Not upheld** as a change | The clamp burns 784 W either way |
| 8a | Series diode | **Uphold** | MEASURE requires it, BENCHDAY and the kit omit it |
| 8b | Clamp near 28 V | **Not upheld as written** | At 37.8 V it would burn 1.4 kW without stopping |
| 8c | State the supply's current limit | **Uphold with correction** | It needs a number, and the coil needs its own feed |
| 9 | Torque-per-ampere methods differ by 3 and 12 % | **Uphold with correction** | Swapping the drive cannot reveal an error of the method |
| 10 | Judge the gear with ruler and scale | **Not upheld** as a required step | The kit and FIRSTJOINT already measure it. Card C cannot give its number |
| Answer 1 | Owner states allowed travel | **Not upheld** as new | MEASURE line 15 already asks it |
| Answer 5 | Reset test on a bare c1 | **Uphold with correction** | A fail counts. A pass does not clear the x1 |
| Contradictions, last row | Soften RECOMMENDATION 13 | **Not upheld** | The project's own back-up table shows what the reset lead does |

## Details

### 1. Bench page: the program is already right

- The kit's opening text says that three steps raise the arm to 70 degrees (`steps.py` line 5). Its list now runs silence, brake torque and brake delay **before** the slow strokes (lines 96 to 100).
- The page was last saved at 15:51 and the program at 16:18. So the page describes an older program.
- **What a builder should do:** follow the program's list, not the page's table.
- **Fix:** make the tables again with `report.py`, and rewrite line 37 by hand. It is plain text, so the table maker will not touch it.
- The report's row about line 72 is partly settled too: `marks.json` now has 18.6 to 30.2 ms to 2 N·m, with the reason written beside it.
- **New care needed:** the page's results came from 95 machines on the older order. They must not be shown as results of the new order.

### 2. Brake test: 3.2 N·m, not 4

- The manual says to push up to the lower tolerance limit (B.8981.EN p. 25). That is 4 N·m, because the tolerance is only "+75 %" (p. 15).
- The leaflet which that page points to is stricter. The brake's lowest torque must be 1.25 times the test torque. It also suggests holding 1 to 5 s (`docs/datasheets/library/brake_mayr_statictest_en.pdf` p. 1).
- 4 ÷ 1.25 = **3.2 N·m** cool. 3.6 ÷ 1.25 = 2.9 N·m between 60 and 80 °C. The project's own [brake page](../brakes/torque.md) already says so (line 50).
- The load needs 17.28 ÷ 15 = 1.15 N·m, or 1.5 with a factor of 1.3. So 3.2 is still about twice what holding needs.
- **Changing only the push breaks the kit.** Asking 4.0 with 5 % weaker magnets gives 3.8. The kit takes off 8 % for "it held" (`fits.py` line 109), which leaves 3.5. The pass mark is 3.6, so a healthy joint gets "cannot tell". That is why the program asks for 4.3.
- With 3.2 and the old mark, no brake that holds could ever pass.
- **Do together:** push 3.2 N·m, hold at least 1 s, and pass on "held 3.2 within the method's error". Today the top is held for only 25 ms, which the code itself blames for two wrong readings.
- **What this gives up:** it no longer shows the full 4 N·m. The steps that stop a moving joint, `tap` and `close`, must show stopping ability.

### 3. One stop action: right, but it covers one case of two

- **True gap.** The kit gives the coil "its own switch" (`steps.py` line 94). Cutting motor power alone leaves the brake open.
- **It does not cover a frozen computer.** `hardware.py` switches the coil only when its loop runs (line 48) or ends (line 56). If the program hangs, the coil stays on. With our patch the drive lets go after about 20 ms. Then the raised arm falls with an open brake.
- A button is too slow for that. The safety page gives 0.3 to 0.5 s to press and 0.23 to 0.38 s to fall.
- **Add:** the coil switch must drop by itself when the computer goes quiet, for example a retriggerable timer as in [relay](../stopboards/relay.md). Then card D's frozen-computer test should pass **without** pressing the button.
- **Three ways to build the button wrongly:**
  1. Clamp on the supply's side of the contactor. The drive then loses it just when the arm returns energy.
  2. Coil fed from the drive's bus. The bus capacitors and the falling arm can keep the brake open.
  3. Contact ahead of a plain diode across the coil. mayr calls that 6 to 10 times slower (p. 21).
- **So:** two separate contacts. The coil's contact sits between its supply and the coil, with the high-voltage clamp across the coil.
- **The brake can take it.** A stop from 6 rad/s holds ½ × 0.308 × 36 = 5.5 J, plus some from gravity. mayr allows 200 J for one stop (p. 16).

### 4. Time the brake, but only the click

- The result can change the build: a slow click means another coil circuit. RECOMMENDATION step 5 already says not to start the boards yet, so the order costs nothing.
- Card B also wants torque against time, without an arm and before any drive. That needs a spinning mass or a torque sensor, which the card does not list.
- The kit's `tap` step already times the brake to 2 N·m, within 17 degrees of hanging.
- **Smaller test:** coil current and plate click, for each coil circuit. Leave torque timing to `tap`.
- **Limit:** no arm travel can be judged from the click alone.

### 5. Relay delay

- `layers.py` line 22 switches the boards off but keeps the health timer, and the full brake circuit stays. So "plain relay" is the wrong name.
- [The stop-board report](../stopboards/REPORT.md) already lists the four lines to correct.
- **A builder should act differently:** do not put a bare mechanical relay in the coil wire as the only fast switch.
- **Card F is not priority 1.** The hand sum (44 mm more at 6 rad/s, against a 25 mm mark) already settles the wording. A heavy run would only refine it.

### 6. Winding: fix the pass mark

- Measuring first changes no purchase, because the motor is already bought by then. The report itself withdrew "fails by 10 %".
- The kit's first powered step reads resistance, and the maker's set-up reads it too. A meter check is a good ten-minute cross-check, no more.
- **The real gap:** the mark runs to 0.038 Ω because it allows copper at 110 °C. A real bench motor starts at room temperature.
- Cold, by hand: 24 × 1.1 + 3.1 = 29.5 mΩ with 10 % spread (my allowance). With 7.5 % for the method that is about **32 mΩ**.
- A 32 mΩ motor reads 35.1 mΩ and passes today. It would be caught with a cold mark.
- **Change:** write down the motor's temperature and correct the reading to 25 °C.

### 7. Returned power

- The corrected figure is better. It still leads to no other part: 28² ÷ 1 = 784 W is far above 165 W.
- **One open point it does raise:** the clamp resistor is rated for 50 to 72 J in a short burst (STOPBOARD, `clamp_time`). My upper sum for the six quick strokes is 6 × 6.0 J of motion + 18 J of height = 54 J with the light arm. With the heavy arm it is 6 × 16 + 18 = about 115 J. Losses are ignored and it is spread over 2 s. Check the resistor's rating for that.

### 8. Supply protection

**a. The diode: yes.** MEASURE line 68 requires it. Neither BENCHDAY nor `steps.py` mentions it. It is cheap and protects the supply whatever the clamp does.

**b. The 28 V clamp: not as written.**

- The kit runs at 24 V, then goes to full voltage in its last step (`steps.py` line 94). A 1 Ω clamp set to 28 V would be on all the time at 37.8 V: 37.8² ÷ 1 = **1,430 W**.
- At 50 to 72 J the resistor is past its rating in 35 to 50 ms.
- The clamp is also part of the stop board (`steps.py` line 14), and that board is not built. So BENCHDAY line 39 asks for a part that does not exist yet.
- With the diode fitted, 40.8 V no longer reaches the supply. It is below the drive's 47.8 V setting.
- **Cheaper idea, for a first bench at 24 V (estimate, not tested):** a plain 10 Ω power resistor across the bus, on the drive's side of diode and contactor.

| | 10 Ω resistor, always on |
|---|---|
| Burns at 24 V | 58 W, 2.4 A more from the supply |
| Bus with 57 W returned | √(57 × 10) = 24 V |
| Bus with 165 W returned | √(165 × 10) = 41 V |
| Empties 2.4 mF | time constant 24 ms |
| If forgotten at 37.8 V | 143 W: hot, not explosive like 1,430 W |

- It needs no electronics, and the supply's meter shows at once if it has come loose. It runs hot, so it needs a rating well above 165 W and a cover.
- **If a switched 28 V clamp is used anyway:** make it a separate, labelled part, and let the kit refuse to start above 26 V with it fitted.
- The kit's own voltage stop is 46 V (`player.py` line 11). Lower it for the bench as well.

**c. The current limit needs a number.** "Stated" is not enough.

- Too low is a hazard too: the bus sags, and the kit stops below 20 V while the arm is up.
- By hand, a quick stroke with the light arm needs about 57 W plus 20 to 25 W of losses, so 3.5 A at 24 V. A 10 Ω resistor adds 2.4 A.
- **Start from about 5 A without that resistor and 8 A with it.** The heavy arm needs more, or slower strokes.
- The brake coil takes 60.6 W while opening (p. 15), or 2.5 A. Give it its own supply, so a sagging bus cannot close or half-open the brake.

### 9. Torque per ampere

- The kit compares the drive with a weighed arm, which is a good reference. It overturns the advice above 7 %.
- Its remedy is a second drive of the same type. **If the method is wrong, the second drive will show the same gap,** and the builder would wrongly blame the design.
- **Cheap cure:** in the kit's first powered step, 5 to 30 A stands still against the closed brake. Put a direct-current clamp meter round one motor lead and compare. Demand this before "advice overturned" counts.
- **Limit:** the reading on one lead depends on the rotor's angle, so the comparison must use that phase's current.
- I did not reopen the two papers. My verdict rests on the kit's logic, not on the 12 %.

### 10. Gear

- The sum holds: (0.6 + 0.12 × 17.28) × 2 ÷ 15 = 0.36 N·m, or about 360 g at 0.1 m.
- But it needs a known 17.28 N·m at the output, raised and lowered. Card C puts the output **on a stop**. Then friction and wind-up mix, and the load is unknown. A second scale at the stop would cure that.
- The kit measures friction, play and stiffness. FIRSTJOINT step 12 does too, with known weights.
- Useful as an optional check when the gear arrives. It changes no order and no design.

### Answer 5. Reset test on a bare c1

- It is a safer first step than MEASURE test 3, because no motor is connected. The c1 is already the first purchase.
- **A pass does not clear the x1.** The c1 has another driver chip, as the area's own card D says. RESETSTOP says that the all-off line rests only on a resistor inside that chip, with no stated maximum.
- **So:** a fail ends the reset lead. After a pass, repeat it on the drive that will be used. The half with a halted program still needs the experienced helper.

### RECOMMENDATION 13

- "0 of 66" comes from a list where another part always acted first. When that part was broken too, the motor let go after 3.8 ms with the reset lead and after 30 ms without it ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md), back-up table).
- The report calls its own evidence weak, and I agree. Leave the line as it is.

## What I could not check

- Whether any chosen bench supply survives back-feeding. No model has been picked.
- The forum post, the blog and the two papers. I took their figures as given.
- What the brake coil's switch will be. The kit leaves it to the owner.
