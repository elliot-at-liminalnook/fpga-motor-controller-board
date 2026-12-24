# Second reading of the stop board program's desk review

Read on 2026-12-23. **Code reading and hand arithmetic only.** Nothing was compiled, simulated or tested. Every bug stays suspected until its test has run. All project numbers are simulation or estimates.

This checks [boardfirmware.md](boardfirmware.md). Paths are relative to `independent/commercial/`. `fw/` means `studies/boardfirmware/fw/`. "Page" means [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md).

## Verdict

**All ten reported bugs are really in the code. None is refuted. Two side claims and one repair need correcting, and the most serious chain was missed.**

- **Missed, and first to fix:** when the watcher only *pauses* a joint, the program resets its drive about 2 ms after letting it go (new bug A). With bug 3, that reset then cuts the supply of the whole branch. One push on one arm can take the hold away from its neighbours.
- **Bug 3 is worse than reported.** It needs no fault at all. A joint whose brake nobody opens goes to reset after 10 s. It can then cut the supply under neighbours that are working (new bug B).
- **The repair proposed for bug 2 is not enough.** A second gate, `fw/stopboard.c:101`, hides the same runaway (new bug C).
- **The chain can reach the whole robot.** Pause, reset (A), cut (3), then one current sample over 0.5 A drops the main contactor (5).

Words used here:

- **Watcher:** the part that compares order, drive answer and joint angle. It asks for **hold** (close the brake, drive keeps holding), **grip** (reset once the brake has gripped) or **now** (reset at once).
- **Let go:** the board opens the stop wire. The drive switches off but keeps its turn count.
- **Branch:** one switched supply for several joints.
- **Step:** one pass of the program, 0.5 ms.

## The ten reported bugs

| No. | Claim | Code | Consequence |
|---|---|---|---|
| 1 | Limit notes count as faults | Upheld | Upheld |
| 2 | A runaway is ignored after a stop | Upheld | Upheld. "Does not occur if the watcher closed the brake" is only partly true. Repair incomplete |
| 3 | A resting joint counts as turning | Upheld | Upheld, and understated |
| 4 | Orders it cannot read switch rules off | Upheld | Upheld, with one more case |
| 5 | One current sample drops the main contactor | Upheld | Likely, but the amplifier alone does not reach the limit |
| 6 | One order counts for every joint | Upheld | Upheld for spread orders only |
| 7 | Clamp check has 0.1 V of room | Upheld | Upheld |
| 8 | Same drive number on two buses | Upheld | Upheld. Only matters if numbers repeat |
| 9 | Reset lead judged against fixed 3.3 V | Upheld | Unclear: the spread of the drive's 3.3 V is unverified |
| 10 | A late first order spoils the start | Upheld | Upheld, and wider than reported |

### 1. Limit notes: upheld

- `fw/stopboard.c:91` sets the fault flag for any code but 0. Line 121 then asks for "grip".
- The maker's code writes the limit codes into the same status field while it keeps working: `vendor/moteus/fw/bldc_servo_control.h`, lines 1191, 1245, 1386 and 1487.
- `studies/boardfirmware/board.py:54` sends only `r.fault`, so the program never met such a code.
- The saved rows agree: at a 43 A limit on the emulated chip, 382.2 mm off plan with the old rule and 36.0 mm without (`joint/image/results/limit.json`). Our simulation.
- **One addition to the repair:** the health wire also accepts current mode, zero velocity and "stay within bounds" (`joint/image/combined/joint.patch`, `kHealthy`). If those modes are ever used, the exception must cover them, not only mode 10.

### 2. Runaway after a stop: upheld, but the repair falls short

- `fw/decide.h:94` drops a watcher word if the brake was closed by something else and the *first* reason was "off its path" or "too fast". It does not look at the strength. Upheld.
- **The sums are right.** We repeated them: 92 / 0.308 = 299 rad/s². Reset at 10 ms gives 0.015 + 0.063 + 0.058 = 0.136 rad, or 54 mm. As written: 0.117 + 0.162 + 0.375 = 0.654 rad, or 262 mm.
- **Partly refuted:** the first reader says the bug does not occur if the watcher itself closed the brake. "Angles disagree", "over 10 rad/s" and "current too high" do then work. "Too fast, reset now" does not, see new bug C.
- **The repair needs a check for false resets.** "Now" is asked for when the drive's reported torque points the way the joint is running away. That torque includes the push against gravity.
  - By hand for this joint: damping 1.4 x √(400 x 0.308) = 15.5 N.m per rad/s. At 1.5 rad/s too fast it gives 23.3 N.m against 17.3 N.m of gravity.
  - So a healthy drive reports "I resist" with only 6 N.m to spare. Softer settings or a heavier hand would turn an ordinary stop into a reset.

### 3. A resting joint "turns": upheld, and understated

- One count is 6.283 / 4,096 = 0.00153 rad. Over five pulses that is 0.31 rad/s against a limit of 0.15.
- Noise of 0.015 degree is 0.17 count. The nearest edge is at best 0.5 count away, or 2.9 times the noise. That is passed in 0.34% of samples: about 3.4 a second, if samples are independent.
- The modelled board has the same rule (`joint/outside/boards.py:139`).
- **Understated,** because resets are more common than the first reader assumed. See A, B, D and F.

### 4. Orders it cannot read: upheld

- `fw/stopboard.c:85` takes only 32 bit floats and 8 bit numbers. An 8 bit position is read as whole turns. The maker's scale is 0.01 turn (`vendor/moteus/docs/protocol/registers.md`, line 47).
- **One more case:** the robot computer starts with readable orders and later changes the format. "Off its path" goes silent 20 ms after the last readable order (`:116`). After 100 ms "too fast" compares with a standstill. The board still counts the robot computer as alive.

### 5. One sample after a cut: upheld, size still open

- 330 A / 4,095 = 0.081 A a count, so 0.5 A is 6.2 counts. One sample is enough, at any time from 1 ms after the cut (`fw/decide.h:179`).
- INA240, Rev C, section 7.5: offset 25 µV at most, divider error 0.1% at most, both at 25 °C. That is 0.05 + 0.33 = 0.38 A at worst.
- **So this amplifier alone does not trip it.** 0.12 A is missing, or 1.5 counts of converter error or noise. With 2,000 looks a second, that is easily found. The converter's sheet was not read: **unverified**.

### 6. One order counts for all: upheld for spread orders

- Orders 1 ms apart between joints: the counter of a joint runs 1, 2, 3, 4, 5 and trips on the fifth, 5 ms after its last answer. Two lost answers in a row are enough.
- All orders at once every 2 ms: it trips on the fifth order, after 8 ms.
- `joint/host.py` sends all orders at the same instant every 2 ms, so no simulation shows it.

### 7. Clamp check: upheld

- Clamp off between 39.4 and 40.2 V, limit 39.3 V, reading error 0.3% or 0.118 V. We get 1.6% of machines, and 6.7% for an even ±0.39 V. Same as reported.

### 8. Same number on two buses: upheld

- `fw/board_g474.c:83-93` drops the bus number. It is a set-up rule today, not a fault in normal use.

### 9. Reset lead: code upheld, effect unclear

- The limits are 2.74 and 3.15 V. A healthy share of 0.930 fails above 3.39 V of drive supply, one of 0.856 below 3.20 V.
- How far the drive's 3.3 V really moves is **unverified**.

### 10. Late first order: upheld, and wider

- *Any* hold noted in "ready" is kept and closes the brake one step after it opens. Being 0.1 rad off the order for 2 ms does it too, not only a silent robot computer.
- A person must then press start again. No danger, but a confusing fault.

### Its other remarks

- **Corrected:** "a chip 6% off" cannot be a healthy one at room temperature. The MA600 sheet (Rev 1.0, General Characteristics) gives 0.975 to 1.025 kHz at 25 °C. So about one sample in 40 repeats, not one in five.
- **Upheld:** the guard of the alive pin can never fail, lost frames are never read, and the second delay's readback is never used.
- **Upheld:** the compiled program was never run with its own 600 ms wait. The consequence was missed, see new bug E.

## New bugs

### A. A pause of one joint ends in a reset

**The program means to let the drive go gently after a pause. It resets it instead, because the drive's own "stop wire open" counts as fresh bad news.**

1. The watcher finds "off its path" or "too fast, but the drive resists". It asks for hold. The joint stores that a watcher word closed the brake.
2. 45 ms later the board opens the stop wire.
3. The drive obeys and reports fault 66, "stop wire open" (`joint/image/combined/joint.patch`, `ISR_ExtStop`).
4. `fw/stopboard.c:121` raises hold to grip. The name stays "off its path", because `stop()` keeps only the first reason (`:102`).
5. The stop is older than 32 ms, so the reset is asked for at once (`:135`).
6. `fw/decide.h:94` forgives a drive fault after letting go only if the stored *name* is "silent" or "fault". It is neither. **Reset.**

- **When, by hand:** let go at 45.5 ms, next answer within about 2.3 ms, next look within 1 ms. Reset at about 46 to 49 ms.
- **Then bug 3:** from 9 ms later, one count of movement cuts the branch, at about 56 to 59 ms. The arm still rings on its gear then. The neighbours lose their hold until their brakes grip.
- **How often:** pushing on a healthy arm is enough. Another study counted 4 stops in 28 healthy runs, mostly with a person pushing. Two of the four were "off its path", which is always a pause ([WATCHMORE](../../topics/WATCHMORE.md)). Our simulation.
- **Planned stops are not affected.** There no watcher word is stored first.
- **Also in the modelled board:** `joint/outside/boards.py:120` makes the same test on the reason it is given.
- **Why nobody saw it:** none of the ten planted faults is a pause of a healthy drive. The solver treats the reason as a free input. It does not know that the name can never become "fault" after another one.
- **Repair:** after letting go, judge the *newest* reason, not the first.
- **Confidence:** high for the code path. Medium for the effect on neighbours.

### B. A joint left in "ready" for 10 s cuts its neighbours' supply

- A start wakes *all* joints of the board (`b->go`). A joint nobody opens goes to reset after 10 s (`T_READY`, `fw/decide.h:51`).
- 9 ms later the "still turning" test begins. With bug 3 it is met within about a second, or sooner if a moving neighbour shakes the frame.
- Result: `cut` is set, every brake of the board is ordered closed, and one step later the branch is off.
- **Example:** the robot computer opens three joints and leaves the fourth on its brake. All work well. After about 10 to 11 s, three healthy joints lose their supply.
- **Why nobody saw it:** the test for the 10 s rule replays one frozen angle and looks at one joint only (`tests/test_boardfirmware.py`, line 93).
- **Repair:** fix bug 3. Also do not judge "did the reset work?" for a joint that never left "ready".
- **Confidence:** high.

### C. A second gate hides a runaway for 45 ms

- `fw/stopboard.c:101`: after a hold, every "too fast" is dropped for 45 ms, also the strong form "the drive itself pushes".
- **It is meant for the joint that cannot follow a sudden stop of the plan.** It does not ask which way the drive pushes.
- **Example:** the arm is paused for being off its path. The drive then runs away. Nothing but 10 rad/s, disagreeing angles or too much current stops it before the stop wire opens.
- It also defeats the repair of bug 2: a harmless "off its path" during a planned stop starts these 45 ms.
- Same rule in `studies/watcher/watcher.c:19`.
- **Repair:** drop only the mild form here too.
- **Confidence:** high for the code, medium for how often.

### D. Letting go needs an answer within about 3 ms, or it becomes a reset

- After the stop wire opens, the pulses end. The board then allows 3 ms (`T_ASK`) for an answer newer than that moment (`fw/decide.h:71`, `fw/stopboard.c:203`).
- With orders every 2 ms, one or two answers fall into that window. **One lost frame can be enough.** With orders every 4 ms or more, many pauses and planned stops end in reset.
- If the robot computer stops asking once it has ordered the stop, *every* planned stop ends in reset, and with bug 3 in a cut.
- **Hidden:** the simulated robot computer keeps sending 500 orders a second after a stop.
- **Repair:** after letting go on purpose, missing pulses are the wanted result. Ask for a sign that the drive still *pushes* before resetting.
- **Confidence:** high for the code, medium for the rate.

### E. A shorted brake wire is not looked at for the first 0.6 s

- `fw/stopboard.c:206` reports "coil fine" for the first 1,200 steps, and in any stage but "run".
- The wait is right for "too warm" (over 1.45 A), because the coil starts at 24 V / 9.55 ohm = 2.5 A. It is not needed for "shorted" (over 5 A). A healthy coil never gets there.
- The page says a shorted coil asks for a cut "at once". With the program's own setting, that is up to 600 ms late.
- **Hidden:** all joint and emulator runs use a wait of 0.
- **Repair:** judge the 5 A limit from the first step.
- **Confidence:** high for the code. What the wire and switch survive in 0.6 s was not worked out.

### F. A stopped joint nobody asks any more is reset after 33 s

- A joint that was let go stays so while its last answer is younger than the end of its pulses. Both ages stop counting at 65,535 steps.
- 65,534 steps x 0.5 ms = **32.8 s** after the last answer both are equal, the test fails, and the drive is reset. With bug 3 the branch follows.
- **Example:** one joint was let go, and the robot computer drops it from its list and works on with the others.
- With orders to the neighbours still coming, bug 6 also counts this joint as silent. If the watcher stopped it first, path A then resets it within about 10 ms.
- **Repair:** remember "it answered after the pulses ended" as a yes or no.
- **Confidence:** high for the code, low for how often.

### G. All voltage and wire limits act on one sample

- Motion limits need two or three readings in a row. The limits for clamp, coil, reset lead, drive 3.3 V, both rails, branch voltage and current after a cut need one.
- That is eight limits, looked at 2,000 times a second. One disturbed sample stops a joint, and for the clamp it cuts the branch.
- **Repair:** ask for two or three in a row. That costs 0.5 to 1 ms.
- **Confidence:** high for the code. How noisy the real board is, nobody knows yet.

## Looked for and not found

- **Opening the brake of a drive that is not holding.** "Ready" does not check the drive's mode. But a stopped drive sends no health pulses, and without them the timer chip keeps the coil off. After 20 ms the program gives up.
- **Two pulses mixed in one angle reading.** Width and period can come from neighbouring pulses. The period hardly changes, so the angle is only newer, not wrong.
- **A restart without a person.** We found no way either.
- **Numbers in the bus code.** Units, register numbers and the order frame agree with the maker's list.

## Bugs worth fixing, in order

| Rank | Bug | Why here | Size of the repair |
|---|---|---|---|
| 1 | 3 and B: a resting joint counts as turning | Turns every reset into a cut, also without any fault | small |
| 2 | A: a pause ends in reset | A push on a healthy arm is enough | small |
| 3 | 1: limit notes count as faults | Stops a hard-working arm, already seen in our simulation | one line |
| 4 | 2 and C: runaway hidden after a stop. Fix both gates together | Unsafe, about 0.2 m more by hand | small, needs a test for false resets |
| 5 | D and F: letting go turns into a reset | One lost frame, or a quiet robot computer | small |
| 6 | 5: one sample drops the main contactor | Whole robot, end of the chain | small, needs a zero reading |
| 7 | 4: orders it cannot read | Unsafe, but only with a wrong set-up | small |
| 8 | 7 and G: limits that act on one sample | Needless stops and cuts | small |
| 9 | E: shorted brake wire unseen for 0.6 s | Rare fault, easy repair | one line |
| 10 | 6: one order counts for all | Needs lost frames | small |
| 11 | 10: a hold noted in "ready" spoils the start | Nuisance | small |
| 12 | 9, 8 | Decide when parts and bus plan are fixed | small |

**Sentences on the page that need a limit:**

- "A loaded joint nearly always does, so most resets take the branch down": practically every reset does, loaded or not.
- "At once: a shorted brake coil": only after the first 0.6 s.
- "Each bad reading leads to its stop": not while bugs 2 and C hide one.

No published table was found wrong. No table tests a pause.

## Experiment cards

None was run. All use the compiled program with made-up readings, load light, unless noted.

| Question | Method | By hand, as written | Would change our minds | Priority |
|---|---|---|---|---|
| Does a pause end in reset? (A) | One joint 0.12 rad off its order for 3 ms. After the stop wire opens, answer with mode 1 and code 66 | reset 46 to 49 ms after the stop | it stays let go for 1 s | 1 |
| Does an unopened joint cut its neighbours? (B) | Four joints, open three, angle of the fourth flips by one count now and then | branch off 10 to 11 s after "ready" | branch on after 20 s | 1 |
| Does a hold hide a runaway? (C) | Hold for "off its path", then 5 ms later angles and torque of a drive pushing away at 3 rad/s | no reset before 45 ms | reset within 10 ms | 1 |
| Does the repair of 2 and C cause false resets? | In the virtual joint: planned stops at top speed while lifting, 60 machines. **Heavy** | none for this joint, 6 N.m to spare | any reset without a fault | 1 |
| How often does letting go fail? (D) | Planned stop, orders every 2, 4 and 10 ms, with and without one lost answer | 2 ms: holds unless a frame is lost. 10 ms: mostly reset | no reset at 10 ms | 2 |
| Is a short seen while opening? (E) | Own settings, coil current 6 A from 50 ms after opening | cut at about 600 ms | cut within 1 ms | 2 |
| Does a forgotten joint reset? (F) | Joint let go, no more answers, 70,000 steps | reset at 32.8 s | still let go | 3 |

## What this reading does not cover

- `prove.py` was read for its rules only. `search.c`, `flips.py` and the emulator were read in part.
- Pins and register settings were not compared with ST's papers.
- Whether the simulated drive below chip level also reports fault 66 was not settled. Bug A follows from the patch for the real chip.
- How long a real moteus needs from reset to its first answer is **unverified**. The watcher allows 150 ms.
