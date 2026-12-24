# Desk review: the stop board's program (`studies/boardfirmware`)

Read on 2026-12-23. **Code reading and hand arithmetic only.** Nothing was compiled, simulated or tested, so every bug below is suspected until its test has run. All project numbers are simulation or estimates.

Paths are relative to `independent/commercial/`. `fw/` means `studies/boardfirmware/fw/`. "Page" means [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md).

## Verdict

**The program is a faithful translation of the modelled board. That is also its weakness: it copies the model's mistakes, and "same as the model" cannot show them.**

- **Fix three things before the program meets a real drive:**
  - It takes the drive's "I am at a limit" notes for faults (bug 1).
  - After any stop that the motion watcher did not start, it ignores a runaway drive for up to 45 ms (bug 2).
  - Its "still turning" test is finer than one step of its angle sensor, so a joint at rest can cut the whole branch (bug 3).
- **No published table in the page is shown to be wrong.** The bugs sit where the page did not look. Some of its sentences need a limit added.
- **The start, stop and cut logic is good work.** I found no way to restart a stopped joint without a person.

Words used here:

- **Watcher:** the part of the program that compares order, drive answer and joint angle.
- **Branch:** one switched supply that feeds several joints.
- **Step:** one pass of the program, every 0.5 ms.
- **Count:** the smallest change a sensor or converter can show.

## Suspected bugs

| No. | Bug | Unsafe or needless stop | Also in the modelled board | Confidence |
|---|---|---|---|---|
| 1 | Limit notes count as faults | needless stop of a loaded arm | no, repaired there | high |
| 2 | A runaway is ignored after a stop | unsafe | yes | high for the code, medium for how often |
| 3 | A resting joint counts as turning | neighbours lose their hold | yes | high |
| 4 | Orders it cannot read switch two rules off | unsafe | no, the model reads orders directly | high |
| 5 | One current sample can drop the main contactor | whole robot loses supply | yes | medium |
| 6 | One order counts as a question to every joint | needless stop | yes | medium |
| 7 | Clamp check has 0.1 V of room | needless cut | yes | medium |
| 8 | Same drive number on two buses is mixed up | both | no | high for the code |
| 9 | Reset lead is judged against a fixed 3.3 V | needless stop | yes | medium |
| 10 | A late first order spoils the start | start fails | not checked | medium |

### 1. "I am at a limit" is taken for a fault

- **Where:** `fw/stopboard.c:91` sets `rep_fault = r.v[15] != 0`. The watcher then asks for brake and reset, reason "drive reports a fault".
- **What the drive really sends:** codes 96 to 106 in the same register while it works on. 99 means its current limit, 104 flux braking (burning energy in the motor). Sources: `vendor/moteus/docs/protocol/registers.md`, lines 249 to 263, and `vendor/moteus/fw/error.h:61-71`. Maker's specification.
- **Should do:** in mode 10 (position), treat 96 to 106 as a note. `joint/drives.py:25`, `split()`, already does this for the model.
- **Why nobody saw it:** `board.py:54`, `answer()`, sends only `r.fault`. The joint has already moved the limit code into `r.limit`, so the program never receives one.
- **Example:** the drive holds at its limit and sends mode 10, code 99. One answer is enough. The brake is ordered closed, and the drive is reset 32 ms later.
- **How bad:** the same mistake in the modelled board was measured in our simulation (`joint/image/results/limit.json`, 43 A limit, drive on the emulated chip). With it the healthy arm stopped and went 382 mm off its plan. Without it: 36 mm and no stop.
- **Published result that moves:** none in the present tables. The page's "a healthy joint keeps running" would fail for hard work at a limit.
- **Confidence:** high.

### 2. After an ordinary stop, a runaway drive is ignored for up to 45 ms

- **Where:** `fw/decide.h:94` and `fw/stopboard.c:102`.
- **What it does:** after a stop, "off its path" and "too fast" are no news, because the closing brake causes both. The test looks only at the reason, not at the strength. So "too fast, the drive itself pushes, reset now" is ignored too.
- **It gets worse:** `stop()` stores only the *first* reason. If a harmless "too fast" came first, later and stronger findings keep that name. Over 10 rad/s, angles disagree, current too high, sensor bad: all are ignored.
- **When:** the brake was closed by a planned stop, missing health pulses, a missing angle, a wrong lead voltage or a silent bus. If the watcher itself closed the brake, the bug does not occur.
- **Should do:** ignore only the mild form ("hold"). Store the new reason each time a stop becomes stronger. `studies/watcher/watcher.c` keeps it as `later`, but nobody reads that.
- **What still protects:** the stop wire opens after 45 ms. A joint 0.05 rad further is reset from 60 ms on.
- **Example, by hand.** Planned stop while holding. At the same moment the drive pushes down with 60 A. Friction left out.
  - Inertia: 0.18 + 5.69e-4 x 15² = 0.308 kg m². Load 17.3 N.m. Motor: 60 A x 0.083 N.m/A x 15 = 74.7 N.m. Brake: 4 N.m x 15 = 60 N.m from 28 ms on (`joint/outside/data.py`).
  - Together 92 N.m, so 299 rad/s². 1.5 rad/s is passed after 5 ms. With sensor delay and averaging, allow 10 ms.
  - **Reset at 10 ms:** 0.015 rad and 3.0 rad/s. It falls until 28 ms: 0.063 rad more, 4.0 rad/s. The brake stops it in 0.058 rad. Together 0.135 rad, or **about 54 mm** at 0.4 m.
  - **As written, drive on until 45.5 ms:** 0.117 rad and 8.4 rad/s at 28 ms. The brake is weaker than drive plus load, so 0.162 rad more and 10.2 rad/s. Then 0.374 rad to rest. Together 0.65 rad, or **about 260 mm**.
- **Published result that moves:** none, because no case plants a drive fault during a stop. The proof has the exception written into its rule (`prove.py:178`), so it proves the bug as intended behaviour. "Each bad reading leads to its stop" needs this limit.
- **Confidence:** high that the code does this. Medium on how often it matters: it needs a second event, or one fault that first shows on a wire. The drive's own checks may act earlier and are not counted here.

### 3. A joint at rest counts as "still turning" and cuts the branch

- **Where:** `fw/stopboard.c:204`, `turning = speed > 0.15 rad/s`, and `fw/decide.h:131`.
- **What it does:** speed is the angle change over five pulses, about 5 ms. One count of the 12 bit angle is 6.283 / 4096 = 0.00153 rad. **One count in 5 ms reads as 0.31 rad/s**, twice the limit. Anything but "no change at all" is turning.
- **How soon:** the project's sensor noise is 0.015 degree RMS (`joint/outside/sensors.py`), or 0.17 count. Even in the middle of a count, the edge is only 2.9 times the noise away. That is passed in about 0.3% of samples, so about three times a second.
- **It never stops looking:** the test runs in every step from 9 ms after the reset for as long as the branch is on.
- **Effect:** practically every reset cuts the branch within a second, also with an unloaded joint that stands still. The neighbours then lose their hold until their brakes grip.
- **Should do:** use a distance, for example more than 3 counts in one direction, or a limit well above 0.31 rad/s that must last. The `drift` value next to it already measures distance.
- **Published result that moves:** the three-joint table would not, since that joint really falls. The page's "a loaded joint nearly always does, so most resets take the branch down" should read "practically every reset, loaded or not".
- **Confidence:** high for the arithmetic. The rate assumes that the noise of each sample is independent.

### 4. Orders it cannot read switch two motion rules off without a word

- **Where:** `fw/stopboard.c:85`. An order counts only if mode, position and speed arrive, as 32 bit floats (or 8 bit numbers), and neither position nor speed is NaN ("not a number").
- **What it does:** any other order still counts as "the robot computer is alive", but gives no reference. If none ever came, "off its path" and "too fast" stay off (`:116`, `:127`). `f.warm` (`:207`) does not ask for a reference, so the brake opens.
- **Real cases:** the protocol also allows whole numbers. Orders in 16 or 32 bits are skipped without a word. An 8 bit position is read, but as whole turns, without the maker's scale. The maker's registers also give NaN a meaning of its own, and speed control without a position uses it.
- **Example:** orders in 16 bit numbers and a runaway. The first speed rule left is 10 rad/s instead of 1.5 rad/s above the order. At 0.4 m that is 4 m/s at the hand. The comparison of motor and joint angle still works.
- **Should do:** open no brake before a readable order has come. Stop when orders keep coming but cannot be read for 20 ms.
- **Published result that moves:** none; the simulated robot computer always sends floats. The page should add "with an order it can read" to its rule on opening a brake.
- **Confidence:** high.

### 5. One current sample over 0.5 A after a cut drops the main contactor

- **Where:** `fw/stopboard.c:163` (`flow = amps > .5`) and `fw/decide.h:179`.
- **What it does:** from 1 ms after a cut, a single sample is enough, at any later time. Only a power cycle ends it. The main contactor feeds more than this branch.
- **How small 0.5 A is:** the range is 330 A over 4,095 counts, so 0.0806 A a count. 0.5 A is **6.2 counts**, or 5 mV of 3.3 V.
- **What a real part does:** as an example, TI's INA240 (sheet Rev C, electrical characteristics) allows 25 µV of input offset and 0.1% error of its reference divider. With 0.5 mohm and gain 20 that is 0.05 A plus 0.33 A. The converter's own offset comes on top (**unverified**, its sheet is not in the folder).
- **Hidden by the simulation:** `board.py:87` gives the current a scale error only. At 0 A a scale error is 0 A. There is no offset and no noise.
- **Should do:** measure zero before each start, use a limit of several amperes, and ask for it to last, for example 1 ms.
- **Published result that moves:** none today. With an offset in the model, some supply cuts would become main contactor drops.
- **Confidence:** medium. The code is clear; the size of the real error depends on parts not yet chosen.

### 6. An order to one joint counts as a question to all of them

- **Where:** `fw/stopboard.c:83` sets one `poll` flag for the board. Line 117 adds one missed answer to **every** joint for each millisecond with any order.
- **What it should do:** count only orders to that joint.
- **Example:** each joint gets an order every 2 ms. If all orders go out together, "silent" needs five orders without an answer, about 8 to 10 ms. If the four joints' orders are spread over both milliseconds, it needs five ticks, **about 5 ms**. Two lost answers in a row can then stop a healthy joint.
- **Hidden by the simulation:** `joint/host.py` sends all orders at the same instant.
- **Published result that moves:** "drive answers nothing" would be noticed earlier, and stops for nothing would rise with lost frames.
- **Confidence:** high for the code, medium for the effect.

### 7. The check "clamp on without cause" has 0.1 V of room

The clamp is the resistor that burns braking energy.

- **Where:** `fw/stopboard.c:164`. Clamp gate on while the branch reads under 40.8 - 1.5 = 39.3 V means a fault. One sample is enough: all joints of the board are reset and the branch is cut.
- **Healthy range:** the clamp switches on between 40.4 and 41.2 V and off 1 V lower. So it may still be on at 39.4 V.
- **Example:** a reading 0.3% low gives 39.4 x 0.997 = 39.28 V. That is a cut during normal braking. A 1% divider can be 0.39 V off.
- **How many machines:** with the project's 0.3% spread (`joint/outside/data.py:42`) I get about 1.6% of machines by hand. With an even spread of ±0.39 V, about 7%.
- **Should do:** ask for several samples in a row and set the limit from the tolerances.
- **Published result that moves:** none in seven machines, as expected at 1.6%. A large run with braking should show it.
- **Confidence:** medium.

### 8. The program does not know which bus a frame came from

- **Where:** `fw/board_g474.c:83-93` puts three buses into one list. `sb_frame` has no field for the bus.
- **Effect:** two drives with the same number on two buses look like one. The board may judge joint A by joint B's answers. A silent drive A is then hidden by B.
- **Also:** every unknown drive that reports power counts as a neighbour on *this* branch, and only the last one is remembered.
- **Should do:** keep the bus number and compare it with a stored one. Until then, write down the rule "every drive number is unique on all buses the board hears".
- **Published result that moves:** none; the simulation has one bus with unique numbers.
- **Confidence:** high for the code.

### 9. The reset lead is compared with 3.3 V, not with the drive's own voltage

- **Where:** `fw/stopboard.c:205`. The limits are called shares (0.83 to 0.955), and the board measures the drive's 3.3 V in the same step. Yet it multiplies by a fixed 3.3 V.
- **Conflict:** the line accepts a drive supply of 2.9 to 3.6 V as healthy.
- **Example:** a healthy lead share of 0.930 (top of `data.py:42`) fails once the drive's supply is over 3.3 x 0.955 / 0.930 = 3.39 V. A share of 0.856 fails under 3.20 V. That is about ±3%.
- **Hidden by the simulation:** `board.py:92` always gives exactly 3.3 V.
- **Should do:** divide by the measured voltage.
- **Confidence:** medium. The real spread of the drive's 3.3 V is **unverified**.

### 10. If the robot computer's first order comes late, the start fails without a clear sign

- **Where:** `fw/stopboard.c:133`, and "ready" in `fw/decide.h`.
- **What it does:** the watcher is warm after 150 ms in "ready". If no order came in the last 100 ms, it stores "robot computer silent, hold". "Ready" accepts that and stays. The order to open then works for one step, and the brake closes again. A person must press start again.
- **Hidden by the simulation:** time zero comes about 59 ms after "ready" (steps 582 to 700 in `board.py:79`), and orders begin at once.
- **Should do:** clear the note when orders arrive in "ready", or refuse to open and say why.
- **Confidence:** medium. This stops the robot; it does not endanger it.

### Small ones

- **The alive pin's guard can never fail.** Line 219 of `fw/stopboard.c` feeds the timer only if all joints were looked at. The loop has no way to skip one, so the test is always true.
- **Lost frames are counted and never used.** `raw.lost` is filled in `fw/board_g474.c:86-91` and read nowhere. The board cannot report a flooded bus.
- **The second delay's readback is wired and never read** (`PIN_D2`).
- **`tables.py`, `joint()`:** "largest difference in when it was noticed" leaves out a machine if only one of the boards noticed. The outcome column would still show it. No present row is affected as far as I read.

## Hidden assumptions

- **The compiled program was never run with its own settings.** `sb_default` waits 600 ms before it judges the brake current and has one joint. Joint and emulator runs use a wait of 0 and their own joint count (`board.py:73`, `emulate.py:66`).
- **Full and holding coil voltage look the same in the joint.** `board.py:126` turns duty 1 and duty 2 into "coil on". Dropping to a third of the voltage after 140 ms is not tried there.
- **Deciding takes no time.** Readings and orders share one instant. The page's own longest step is 0.32 ms, so real stops come up to that much later.
- **Answers carry their exact time.** `board.py:104` gives answer time plus exactly 0.3 ms, and the program takes 0.3 ms off again. On the chip the time is taken when the frame is read, up to about 0.3 ms later. At 5 rad/s that is 0.0015 rad against a limit of 0.065 rad: harmless.
- **The angle chip runs at exactly 1 ms.** Speed is computed from a fixed 1 ms. With a chip 6% off, one sample in five may repeat, and speed reads up to 20% wrong for a moment.
- **Rails and most readings are perfect.** 24 V, 12 V and 3.3 V never move, and no converter has noise.
- **Drive settings:** motor turns, not joint turns, in the position register, and joint and motor turning the same way.
- **A patched drive.** The repeat check needs our register 0x1e0. If the robot computer asks for it and a stock drive answers with a read error, the whole answer counts as silence. That is the safe side.
- **"Limits far too large" is weaker than its name.** `board.py:144` changes the limits while the program runs, so the checksum finds it within 27 ms. A wrong limit from power-up on would not be found.

## Right, and checked

- **Units in the bus code.** Turns to radians, motor to joint side by the gear ratio, and torque times ratio are right. Motor power is formed on one side only. Copper loss uses 1.5 x R x I² for peak current.
- **Register numbers** 0, 1 to 4, 7, 13, 15, 32 and 33 fit the maker's list and the simulated frames.
- **Clock counter.** The age of a health pulse is right across the 71.6 minute wrap, and an old edge cannot look fresh.
- **Bus timing.** 170 MHz / 2 / (1 + 67 + 17) = 1 Mbit/s. 170 MHz / (1 + 25 + 8) = 5 Mbit/s.
- **Angle pulse.** 42.5 MHz x 1 ms = 42,500 counts, which fits 16 bits. A missing pulse gives 85,000 - 65,536 = 19,464 and is refused.
- **Processor watchdog.** 41 x 4 / 32 kHz = 5.1 ms.
- **Brake holding current.** 24 V x 1/3 = 8 V, over 9.55 ohm = 0.84 A. It sits between the limits of 0.4 and 1.45 A.
- **Checksum time.** 108 bytes at 4 a step is 27 steps, twice at most: 27 ms, as published.
- **Order inside a step.** Every joint decides before the branch. A cut is told to all joints one step before it happens.
- **The start button.** One wire alone cannot look like a press. A press is used once and forgotten after 10 s.
- **Random numbers.** The program has none. Both boards get the same machine and moment on purpose.
- **Energy.** This study has no mechanics of its own, so nothing can appear or vanish here.

## Tests to write

All are small and can fail. None was run.

| Bug | Test | Expected now | Expected after the repair | Load | Priority |
|---|---|---|---|---|---|
| 1 | Feed answers with mode 10 and each code from 96 to 106, then 33 | stop at all | stop at 33 only | light | 1 |
| 1 | Repeat `joint/image/limit.py` with the program in place of the model, and let `answer()` send `fault or limit` | arm stops | arm works on | heavy | 1 |
| 2 | Planned stop, then 5 ms later answers and angles of a drive pushing down | reset after 45 ms or more | reset within 10 ms of the push | light | 1 |
| 2 | Solver rule: watcher says "now" in "braked", whatever the reason: reset | rule broken | rule holds | light | 1 |
| 3 | Joint in reset, branch on, angle flips by one count | cut | no cut | light | 1 |
| 3 | Same, angle runs at 0.5 rad/s | cut | cut | light | 1 |
| 4 | Orders as 16 bit numbers, then an order to open | brake opens | brake stays closed, with a reason | light | 2 |
| 5 | After a cut, current reads 0.6 A for one step, then for 5 ms | contactor drops both times | second time only, or by the new limit | light | 2 |
| 6 | Four joints, orders spread over 2 ms, one drive loses two answers | stop | no stop | light | 2 |
| 7 | Clamp gate on, 39.28 V, one step | cut | no cut | light | 2 |
| 8 | Two drives with number 1 on two buses, one goes silent | not noticed | noticed | light | 3 |
| 9 | Lead share 0.93, drive supply 3.45 V | stop | no stop | light | 3 |
| 10 | "Ready" for 300 ms without orders, then orders and an order to open | brake closes again | brake opens | light | 3 |

**Would change our minds:** for bug 2, a reset before 45 ms in the first test. For bug 3, a branch that stays on for 10 s with a resting joint in reset and the project's own sensor noise.

## What this review does not cover

- `emu/`, `prove.py`, `search.c` and `flips.py` were read in part, mainly for what they assume.
- Pin numbers were compared with `pins.csv`, not with ST's sheet.
- Register settings were checked for arithmetic, not against the reference manual.
- Already found elsewhere in the library and not repeated: precharge stays on in normal running, the 230 µs health limit, and the stop wire that closes in "ready".
