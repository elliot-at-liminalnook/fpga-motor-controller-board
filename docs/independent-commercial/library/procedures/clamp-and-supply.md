# Bench procedure: braking energy, clamp and bench supply, with a free flywheel

**Not yet approved for use: desk study, never carried out.** Corrected after its [safety review](clamp-and-supply-REVIEW.md). The two sections before the sources say what changed and what a second person must check.

*2026-12-23. Nothing here was bought, built, run or measured. Expected values are hand sums. This is not a safety certificate.*

**In short:** test the supply first, then the clamp without a motor, and only then stop a bare spinning motor in seven small energy steps. The motor's own rotor is the flywheel. Fit no disc, gear, arm or brake. The bus must stay at or below 27.5 V in every stop.

**Before planning a date**
- The clamp we would buy was listed as sold out. Our own clamp board does not exist. Only part A works without a clamp.
- Buying anything needs the owner's written yes.
- A second person must have ticked the list at the end of this page.

## Words

- **Bus:** the plus and minus wires that feed the drive.
- **Returned energy:** a braking motor works as a generator and pushes current into the bus.
- **Clamp:** a switch and a resistor that burn returned energy.
- **Dead clamp:** one that never switches on.
- **IN and OUT:** the supply side and the drive side of the clamp.
- **Series diode:** a one-way valve in the plus wire. It keeps returned current out of the supply.
- **Bleed resistor:** a resistor that is always connected and empties the capacitors after switch-off.
- **Flux braking:** the drive burns energy in the motor windings when the bus rises too far.
- **Coast:** the drive lets go and the rotor runs down by itself.

## Purpose, and the decision it settles

**Question:** may [BENCHDAY](../../topics/BENCHDAY.md) steps 5 to 8 run from an ordinary bench supply with a diode and this clamp?

The arm loads the clamp in two ways, and both must be covered. All arm figures are estimates.

| | Light arm | Heavy arm | Covered by |
|---|---:|---:|---|
| Highest returned power [10] | 57 W | 165 W | Part D: 158 W at step D7 |
| Average over 2 s of quick strokes [11] | 54 J, 27 W | 115 J, 57 W | B4: 29 W. B4b: 57 W |

| Result | Decision |
|---|---|
| Parts A to D pass | The supply and clamp are good enough for the **light** arm. BENCHDAY's other conditions still apply |
| Also B4b passes, and D7 repeated with `a320` (168 W) | The same for the **heavy** arm |
| Part A fails | Use another supply, or one that can absorb current (*two-quadrant*) |
| Part B fails, B5 included | No motor is connected. Replace the clamp |
| Part C or D fails | The arm is not fitted. Find the cause first |
| Part E passes | The drive's own settings are a second layer. They never replace the clamp, because they stop when the program stops |

**What it cannot settle**
- The robot's 40.8 V, 1 Ω clamp on nine cells. That needs its own test.
- A clamp that fails in the middle of a stop.
- Any behaviour of a battery, a gear or an arm.

## Parts and instruments

"Seen" means a price read or recorded on 2026-12-21 to 23. "Guess" means our estimate in [MEASURE](../../MEASURE.md), no shop checked.

| Item | What it must do | Price |
|---|---|---|
| Bench supply with **two isolated outputs**, or two supplies | 0 to 30 V, 2 A each, adjustable current limit. B4b needs 2.4 A from output 2. The manual must state the highest outside voltage it survives | EX354RD: $825 seen in a search result. Two simple ones: $50 to $150 each, guess |
| Series diodes D1 and D2 | 60 V or more in reverse, 10 A. Example: MBRF10100CT(LS), 100 V, 10 A, at most 0.85 V at 5 A per element [1] | not checked |
| Clamp under test | See the next table | $89, sold out |
| Clamp resistor, if not supplied | 2 Ω, 50 W, on a metal plate. TE HSA50: 50 W with heatsink, 20 W without [2] | set of eight 2 Ω, 50 W: $19 seen in a search result, sold out |
| Capacitor C1 | 2.2 mF, **100 V** | not checked |
| Bleed resistors, two | 470 Ω, 5 W or more. Each burns 24² ÷ 470 = 1.2 W | part of $15 to $60, guess |
| Fuse 2 A, and switch S1 rated for 30 V DC at 5 A | S1 must state a **DC** breaking rating | $30 to $80, guess |
| moteus x1, ODrive M8325s, USB to CAN adapter | The parts of the virtual joint | motor $149 (PARTS.md), adapter $39, guess |
| Sensor magnet and rigid bracket | See "Guard". The x1 cannot run the motor without them | not checked |
| Oscilloscope, 4 channels | 100,000 readings a second for 1 s, and 1 µs or finer for short records. Single trigger. Within 1 % after the check in A1 | about $373 seen in a search result |
| Multimeter | 0.5 % on DC volts, or better | $20 to $60, guess |
| Thermometer with a wire probe | ± 3 °C, for the clamp resistor | in the meter |
| Laptop that runs **on battery** | See "Wiring" | – |
| Steel plate and clamps, closed box, eye protection, fire extinguisher suited to live electrical equipment | See "Guard" | $25 to $90 without the extinguisher, guess |

- **Why C1 needs 100 V:** a dead clamp together with a failed drive fault gives up to 81 V at step D7 (table in part D). An overstressed electrolytic capacitor can burst.
- **The fuse is only a backup.** The supply's current limit is the real protection. A supply that gives 2 A at most may never blow the fuse.
- **Wire sizes are our design choice, no source:** 2.5 mm² for OUT, the clamp resistor and the motor. 1 mm² for the rest. By hand, 2.5 mm² copper has about 7 mΩ per metre: 30 A burns about 6 W per metre, for less than 0.1 s a stop.

**Which clamp?** Two kinds switch on in different ways.

| | Relative clamp (ODrive Regen Clamp) | Fixed clamp (our own board, not built) |
|---|---|---|
| Switches on | OUT is 2.35 V above IN, 2.50 V at most [3] | OUT reaches 28 V |
| Switches off | OUT is 0.75 V above IN; 0.5 V at least [3] | about 27 V |
| Resistor in this test | 2 Ω | 1 Ω |
| Burns while on | 25.75² ÷ 2 = 332 W | 28² ÷ 1 = 784 W |

**This page is written for the relative clamp only.** The fixed clamp needs its own limits and settings, and nobody has worked those out step by step.

What the ODrive data sheet says, and does not say [3]:
- It works from 10 to 58 V and does **not** survive reversed wires.
- It has 0.8 mF inside. **The sheet does not say on which side.** We therefore use 2.2 mF for the dangerous sums and 3.0 mF for the pulse times.
- Lights: green is powered, blue is burning energy, red is too hot.
- **When its temperature protection trips, the clamp turns itself off** until it has cooled by 10 °C. The protection needs a PT1000 sensor and a switch marked "OTP EN". The sheet does not say how that switch is shipped, or what happens when it is on without a sensor.
- It does not say what the clamp does when IN is switched off. Step B5 tests that.

**Do not use a small shunt board as the clamp here.** Pololu's 33 V, 9 W board is made for pulses of tens of milliseconds. Its page warns that steady voltage above the set point destroys it almost instantly [4]. Our stops last up to 83 ms.

**Do not swap in an always-on 10 Ω resistor.** An earlier version offered that. It draws 24 ÷ 10 = 2.4 A, so our 1.5 A limit would hold the bus near 15 V. It would need its own supply, limits and heatsink, and its own procedure.

## Wiring in words

Do all wiring with the supply off and its mains plug out. Use soldered or screwed joints. **Pull on every one.** Fix the cables so that nothing hangs on a connector: the drive's maker warns that a loose power connector can destroy the drive [5].

1. Supply output 1 plus → fuse → diode D1 → switch S1 → clamp IN plus.
2. Supply output 1 minus → clamp IN minus.
3. One 470 Ω bleed resistor across IN, on the clamp's side of S1.
4. Clamp resistor on R plus and R minus. Its case can get hot. Keep it 10 cm from wires and plastic.
5. **C1 at the drive's end of the OUT wires,** plus to plus. The second 470 Ω beside it. If a clamp wire comes loose, the drive then still has C1.
6. The drive on OUT, wires as short as possible. **It stays off until part C.** Connect its minus first and remove its minus last.
7. Supply output 2 plus → diode D2 → OUT plus. Its minus → OUT minus. **Only for parts A and B. Remove both wires before part C.**

**S1 is always closed before the supply output is switched on.** Never close it onto a live supply: empty capacitors then draw a large current pulse [5].

**Never put a switch or fuse between clamp and drive.** The clamp would be missing exactly when it is needed.

**Why a laptop on battery:** if the drive's minus wire comes loose, motor current can look for a way back through the data cable, the adapter, the computer and the oscilloscope's earth. Whether the adapter is isolated is unverified. A laptop without its charger opens that path.

**Oscilloscope**

| Channel | Tip on | Why |
|---|---|---|
| 1 | OUT plus | the bus |
| 2 | IN plus | the clamp's reference |
| 3 | R minus | shows when the resistor is on: resistor voltage = channel 1 − channel 3 |
| 4 | supply output 1 plus | does anything reach the supply? |

**All ground clips go to one point: OUT minus.** On most mains-powered oscilloscopes the clips are joined to mains earth. A clip on any other wire makes a short circuit. Use probes at 10×.

## Guard and layout

- **Clamp the motor's plate to the bench.** A heavy loose plate is not enough. At the drive's 30 A limit the motor twists with 30 × 0.083 = 2.5 N·m. If a failed drive shorts the motor wires at speed, it is about 10 N·m for a few milliseconds.
- **Only the sensor magnet sits on the rotor:** no disc, pulley, tape flag, key or loose screw.
- **Check the magnet.** It must be glued so that it cannot slip, centred, about 2 mm from the board, on a rigid bracket [12]. A magnet that slips makes the drive push the wrong way. That is one path to a runaway.
- **Put a closed box over the motor, fixed with screws.** We found no source for how thick the panel must be. So distance also counts: stay 1.5 m away and out of the plane in which the rotor turns.
- **S1, the supply, the oscilloscope and the computer stand outside the box,** within your reach.
- No rings, watch, loose sleeves or long hair. Wear eye protection. Nothing burnable near the clamp resistor or C1.
- **Fire:** the extinguisher stands within reach, between you and the door. Never leave the set-up powered alone. If something burns: supply off at the mains if you can reach it safely, then leave and call for help.
- Do not work alone. If someone must, a named person knows the start time and the time of the next call. Do not run it when tired.

**How bad can a runaway be?** At 24 V this motor cannot pass about 100 × 24 = 2,400 turns a minute. The rotor then holds about 17 J. The box has to hold that, and its strength is not proven.

## Settings

| Setting | Value | Why |
|---|---|---|
| Supply output 1 | 24.0 V, 1.5 A from step C2 on | 36 W. The spin-up needs about 16 W at its end, the bleeds 2.3 W. Drive idle and friction are unknown |
| `servo.max_voltage` | 32 | The maker asks for 5 V or more above the supply [5] |
| `servo.flux_brake_margin_voltage` | 3 (factory value) | Flux braking starts at 32 − 3 = 29 V |
| `servo.cooldown_cycles` | **64** (factory 256) | After a fault the drive then lets go at once, not after 12.8 ms |
| `servo.max_current_desired_rate` | **10000** (factory value) | Check it. The maker's inertia script raises it a thousandfold and does not put it back. High values weaken flux braking [13] |
| `servopos.position_min`, `servopos.position_max` | **`nan`** | The factory range is ± 0.01 turn. Outside it a `d pos` command gives fault 39, and inside it the speed command stops at the edge |
| `servo.max_regen_power_W` | `nan` in parts C and D, 0 in E2 | `nan` sends everything to the bus |
| `servo.max_current_A` | 30 | Below the motor's 40 A in free air [6] |
| `servo.max_velocity` | 28 | turns a second. Torque is gone at 30 |
| `servo.inertia_feedforward` | 0 until step C6, then your J | Without it the factory gains lag behind the asked braking |
| `servo.timeout_mode` | 0 | The motor coasts if commands stop. The factory value 12 brakes instead |

- Write down every old value first. Put them back at the end.
- **A typed `d pos` command has no time limit of its own** (code reading: `fw/board_debug.cc` 713 and 752 set it to "never"). If the computer hangs, the motor keeps turning. Every command below therefore carries `t`, a limit in seconds.
- **After a time limit has run out, the drive ignores new commands until it gets `d stop`** (code reading: `fw/bldc_servo_control.h`, 1755). So type `d stop` before every new test.
- **Never use `d brake` or timeout mode 15 here.** Both short the motor wires. By hand that gives about 135 A at 12 turns/s. The motor allows 80 A for 3 s [6], the x1 peaks at 120 A [9].

## Check before power

Supply unplugged. Tick each line.

- [ ] Meter on ohms, OUT plus to OUT minus: it climbs to about 470 Ω as C1 charges. Near 0 Ω: stop.
- [ ] IN plus to IN minus: about 470 Ω.
- [ ] Diode test on D1 and D2: conducts towards the clamp, not back.
- [ ] Clamp resistor measured cold, leads subtracted: ____ Ω. Pass 1.9 to 2.1. Anything else: replace it.
- [ ] Plus and minus checked three times. The clamp and the drive do **not** survive reversed wires.
- [ ] C1 says 100 V and is the right way round. S1 open. Fuse fitted.
- [ ] Every joint pulled. Cables fixed.
- [ ] Clamp switch "OTP EN" is **OFF**, because no sensor is fitted. Positions of all four switches written down: ____
- [ ] Supply manual read: highest outside voltage ____ V. The EX354 series states 40 V and cannot absorb current [7]. **No figure in the manual: do not use that supply.**
- [ ] The drive is not connected.

## Part A. The supply alone, no clamp, no motor

Disconnect the clamp. Connect S1 straight to C1 and its bleed resistor.

1. **A1.** S1 open. Set output 1 to 24.0 V. Read it with the meter and with all four probes. Write down each probe's correction. **Use the corrections in every later reading.**
2. **A2.** Output off. Set it to **2.0 V**, limit 0.5 A. Put the 2 Ω resistor across output 1. Output on. Expect 0.5 × 2 = 1.0 V. Output off, remove it. If the limit does not work, 2 V only makes 2 W.
3. **A3.** Set output 1 to 12.0 V, 0.5 A. Close S1, then switch the output on. C1 charges to about 11.5 V.
4. **A4.** Output 2, still off, goes through D2 to C1. Set it to 21 V, 0.1 A, and switch on. C1 should reach about 20 V while output 1 stays at 12.0 V.
5. **A5.** Both outputs off. Time C1 falling from 20 V to 10 V. Expect 0.693 × 470 × 0.0022 = 0.72 s. This gives the real C1.

| Reading | Expected | Pass | Fail | Cannot tell | Mine |
|---|---:|---|---|---|---:|
| A2 voltage at 0.5 A | 1.0 V | 0.9 to 1.1 | over 1.2 | anything else | |
| A4 rise at output 1 | 0 V | under 0.2 V | over 0.5 V | between: check D1 | |
| A4 voltage on C1 | 20 V | 19 to 21 | under 15: D1 shorted | between: check D1, D2 | |
| A5 time | 0.72 s | 0.55 to 0.90 | outside | – | |
| C1 = time ÷ (0.693 × R) | 2.2 mF | 1.8 to 2.7 | outside | – | |

**Why A4 needs both lines:** a supply that can absorb current would hold 12.0 V even with D1 shorted. Then C1 stays near 12 V.

**A4 fails:** D1 is reversed, shorted or bypassed. Go no further.

## Part B. The clamp alone, no motor

Output 2 plays the part of the braking motor. If the clamp is dead, OUT only reaches output 2's setting minus D2, about 27.5 V, or 29.5 V in B5. If it is stuck on, both supply limits add up in the resistor: at most (0.5 + 1.2)² × 2 = 5.8 W in B4.

Connect the clamp as in "Wiring". The drive stays off. **Red light at any time: the clamp has switched itself off. Outputs off, stop.**

1. **B1.** Output 1 at 24.0 V, 0.5 A. Output 2 off. Close S1, then switch output 1 on. IN and OUT should settle near 23.4 V: 24.0 minus the diode. Green light. *Supply drops to a few volts: clamp stuck on or a short. Output off.*
2. **B2.** Output 2 at 28 V, 0.3 A, on for 10 s. OUT rises to IN + 2.35 V, then saws up and down. The blue light flickers.
3. **B3.** Record 200 ms. Read switch-on, switch-off, time on and time between pulses.
4. **B4.** Output 2 at 1.2 A for 10 s, then off. Read the resistor's temperature with the wire probe, not a finger.
5. **B4b. Only for the heavy arm, and only if output 2 can give 2.4 A.** Let the resistor cool below 40 °C. Then 2.4 A for 10 s, about 58 W. Same limits as B4. Clamp stuck on: at most (0.5 + 2.4)² × 2 = 17 W.
6. **B5. The clamp with S1 open.** Output 2 off. Set it to **30 V, 0.3 A**, then on. Record 5 s on channels 1 and 3. Open S1 and leave it open for 5 s. Then switch both outputs off.
7. **B6.** Wait until OUT and IN read under 2 V. Remove the two wires of output 2.

**Why B5 decides:** opening S1 is this page's emergency action. It must not switch the clamp off as well. The maker does not say what happens. We expect OUT to follow IN down, with pulses. Below its 10 V minimum the clamp may drop out and come back, which is acceptable as long as OUT stays low.

**By hand.** OUT carries 2.2 to 3.0 mF. One saw-tooth is 2.35 − 0.75 = 1.6 V, or 3.5 to 4.8 mC of charge. The bleed resistor takes 25 ÷ 470 = 0.05 A.
- At 0.3 A: 3.5 to 4.8 mC ÷ 0.25 A = 14 to 19 ms to rise. The resistor draws 25 ÷ 2 = 12.5 A, so about 0.3 to 0.4 ms to fall.
- At 1.2 A: 3.5 to 4.8 mC ÷ 1.15 A = 3 to 4 ms to rise.
- Average heat: about 25 V × 0.25 A = 6 W, then 25 × 1.15 = 29 W.

| Reading | Expected | Pass | Fail | Cannot tell | Mine |
|---|---:|---|---|---|---:|
| Switch-on, OUT − IN | 2.35 V | 2.0 to 2.7 | over 3.0, or never | anything else | |
| Switch-off, OUT − IN | 0.75 V | 0.4 to 1.1 | under 0.2: may stick on | anything else | |
| Highest OUT, B2 to B4b | 25.8 V | up to 26.5 | over 27.0 | between | |
| Pulse spacing at 0.3 A | 14 to 19 ms | 10 to 30 | – | outside: find out why | |
| Pulse spacing at 1.2 A | 3 to 4 ms | 2 to 7 | – | outside: find out why | |
| Resistor after B4: 290 J in | some tens of °C | under 80 °C | over 120 °C | between: better heatsink | |
| Resistor after B4b: 580 J in | about twice B4's rise | under 80 °C | over 120 °C | between: better heatsink | |
| B5: pulses with S1 open | keep coming | seen until output 2 goes off | stop, and OUT climbs | – | |
| B5: highest OUT, S1 open | falls with IN | up to 27.5 | over 27.5, or climbing towards 29.5 | – | |

**The switch-off reading is the weakest one.** It is a small difference between two channels near 24 V. One percent on each gives √(0.24² + 0.24²) = 0.34 V, as wide as the pass window. Without the corrections from A1 a good clamp can fail and a bad one can pass.

**Any fail in part B, B5 included: no motor.** "Cannot tell" also means no motor until it is explained.

## Part C. Drive and motor, no fast motion

1. **C1.** Everything off and under 2 V. Close S1. Connect the drive to OUT, minus first, then the motor and the data cable. Repeat "Check before power", except its last line. Check the magnet's glue and gap. Close the box.
2. **C2.** Output 1 at 24.0 V, **0.3 A** for the first switch-on. By hand the bus is up in about 0.3 to 0.4 s, a little longer with the drive's own capacitors. The meter then shows 0.10 A for the two bleeds plus the drive's idle current, which is unverified. *Bus stalls, or something smells: output off. Do not just turn the limit up: find out where the current goes.* If all is well, set 1.5 A.
3. **C3.** Enter the settings above, `servo.inertia_feedforward` at 0. `conf write`, then read every value back.
4. **C4.** Calibrate with `--cal-force-kv 100`. This turns the rotor only one turn each way [8]. The motor must turn freely. Then read all settings back again.
5. **C5. Prove the three stops,** at 3 turns a second. Record channel 1 for 10 s in the third.
   - *Time limit:* `d stop`, then `d pos nan 3 0.3 a30 t2`. Do nothing. After 2 s the motor must coast.
   - *Command:* `d stop`, then `d pos nan 3 0.3 a30 t10`. **It must turn.** After about 2 s send `d stop`. It must coast.
   - *Switch:* `d stop`, then `d pos nan 3 0.3 a30 t10` again. **It must turn.** After about 2 s open S1. It must start to coast **within 3 s**, long before the 10 s run out. Then `d stop`, output off, wait for under 2 V, S1 closed, output on.
6. **C6. Measure the rotor's inertia with one small push.** Do **not** use the maker's `utils/measure_inertia.py`: it shorts the motor at 12 turns/s or more, and it demands a sensor filter that C4 does not set.
   - In `tview`, plot `servo_stats.velocity`. You need at least 20 readings during the push. How to get that rate is unverified.
   - `d stop`, then `d pos nan 0 0.15 p0 d0 i0 f0.05 t0.25`. This is a plain torque of 0.05 N·m for 0.25 s. Then the drive lets go and the rotor coasts.
   - Read how fast the speed climbs during the push and how fast it falls just after it, both in turns per second².
   - J = 0.05 ÷ (2π × (climb + fall)). Adding the fall removes friction from the sum.
   - Five pushes, `d stop` before each. J = the middle value = ____ kg·m².
   - *The rotor does not move:* use `f0.1 t0.12` and put 0.1 in the sum. **Never let f × t pass 0.0125.** That keeps the rotor under 5 turns/s for the smallest J we expect, and under 8 for half our estimate.
   - Enter J as `servo.inertia_feedforward`, `conf write`, and read back.

**The C6 command is our proposal from reading the code. Nobody has tried it.**

**By hand for C5, third stop:** OUT falls through its bleed resistor from 23.4 V to 4 V, where the drive reports a fault and lets go. That takes 470 × 0.003 × ln(23.4 ÷ 4) = 2.5 s at most. The drive's own current and the clamp make it faster.

| Reading | Expected | Pass | Fail | Cannot tell | Mine |
|---|---:|---|---|---|---:|
| C5, each of the three stops | coasts | coasts in time | keeps turning | it never turned: `d stop` was missing, repeat | |
| C5, S1 opened to coasting | under 2.5 s | up to 3 s | over 5 s | between: repeat | |
| C6, climb + fall | 14.9 turns/s² | 10.5 to 18 | – | outside: measure again | |
| J | 5.33 × 10⁻⁴ | 4.4 to 7.6 × 10⁻⁴ | – | outside: no part D | |

The expected J is our estimate from weight and size. The maker publishes none.

**C5 fails: stop for the day.** Do not go on to C6.

## Part D. Stops from rising speed

Send each line in `tview`. `:1500` means wait 1,500 ms. `a` is acceleration in turns per second², `t` the time limit, 1.5 the torque limit in N·m.

```
d stop && d pos nan <speed> 1.5 a30 t3 && :1500 && d pos nan 0 1.5 a300 t1 && :500 && d stop
```

Trigger the oscilloscope on channel 1 rising through 24.2 V. Record 200 ms. Do each step three times, 10 s apart.

**First work out the D3 speed from your own C1 and J:**

D3 speed = 6.6 × √(C1 ÷ 2.2 mF) × √(5.33 × 10⁻⁴ ÷ J) = ____ turns/s. Never above 6.6.

This keeps the bus at 31 V or less with a dead clamp, 1 V under the drive's limit. Example: C1 = 1.8 mF and J = 7.6 × 10⁻⁴ give 5.0 turns/s.

**When to go to the next step**
- **After D1 and D2:** all three peaks at or below 27.5 V. These two steps say **nothing** about the clamp. A dead one can pass them.
- **After D3 and every later step:** all three peaks at or below 27.5 V, **and** channel 3 shows the clamp pulse in all three.
- **Before D5, D6 and D7:** repeat D3 once before every single stop. Clamp not seen: finished for the day.

**By hand, with J = 5.33 × 10⁻⁴.**
- Energy: K = ½ × J × (2π × speed)².
- Braking torque: J × 2π × 300 = 1.00 N·m, or 12.1 A. Winding heat: 1.5 × 0.0271 × 12.1² = 6 W.
- Peak power = torque × 2π × speed.
- Bus with a dead clamp: √(23.4² + 2 × K ÷ 0.0022). This counts only C1 and ignores every loss, so it is a worst case.
- The torque limit of 1.5 N·m caps the peak power at 1.5 × 157 = 236 W, even if the speed control overshoots. The clamp can take 332 W.
- Energy in the resistor = K − winding heat − about 0.1 J kept by the capacitors. Friction is unknown and makes it smaller.

| Step | Speed, turns/s | K, J | Stop time | Peak power | Dead clamp **and** no drive fault | Bus with clamp | Resistor, J | Time on |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D1 | 3 | 0.095 | 10 ms | 19 W | 25.2 V | 25.2 V | 0 | 0 |
| D2 | 5 | 0.26 | 17 ms | 32 W | 28.0 V | 25.8 V | 0 to 0.1 | 0 to 0.3 ms |
| D3 | 6.6 or less | 0.46 | 22 ms | 42 W | **31 V** | 25.8 V | 0.2 | 0.7 ms |
| D4 | 10 | 1.05 | 33 ms | 63 W | 39 V | 25.8 V | 0.7 | 2 ms |
| D5 | 15 | 2.4 | 50 ms | 95 W | 52 V | 25.8 V | 2.0 | 6 ms |
| D6 | 20 | 4.2 | 67 ms | 126 W | 66 V | 25.8 V | 3.7 | 11 ms |
| D7 | 25 | 6.6 | 83 ms | 158 W | 81 V | 25.8 V | 6.0 | 18 ms |

**What the drive's own fault changes.** At 32 V the drive should report a fault and let go, so the bus should stop near 32 V. With the factory `cooldown_cycles` it could go on for up to 12.8 ms. As an upper bound that adds 158 W × 0.0128 s = 2.0 J: √(32² + 2 × 2.0 ÷ 0.0022) = 53 V, against the x1's 54 V limit [9]. That is why the setting is 64. This is code reading and hand sums ([REGEN](../../topics/REGEN.md)), not a measurement.

**Why the order matters.** A dead clamp shows itself at D3, where the bus still cannot reach the drive's 32 V limit.

**D3 shows no pulse on channel 3. Two cases:**
- *Peak above 26.5 V:* the clamp is dead. Finished for the day.
- *Peak below 25.7 V:* the bus never reached the switch-on point, so losses are larger than we thought. "Cannot tell": stop here and work out a new D3 on paper.

**One fast record at D3.** Set the oscilloscope to 1 µs per reading or finer and look for short spikes on channel 1. A spike above 54 V can harm the drive even if it is very short. **Any spike above 45 V: stop,** then shorten the wires and move C1 closer.

**If your measured J is higher,** multiply every K by J ÷ 5.33 × 10⁻⁴. At 7.6 × 10⁻⁴ the torque becomes 1.44 N·m, still inside the 1.5 limit.

**D1 measures the capacitors' energy:** ½ × C × (highest V² − first V²). Compare it with K. It also shows whether the clamp's 0.8 mF sits on OUT.

| Step | First V | Peak V, three stops | Time on, ms | V²/R × time = J | Supply rise, V | Drive fault? |
|---|---:|---|---:|---:|---:|---|
| D1 | | / / | | | | |
| D2 | | / / | | | | |
| D3 | | / / | | | | |
| D4 | | / / | | | | |
| D5 | | / / | | | | |
| D6 | | / / | | | | |
| D7 | | / / | | | | |

**D8. Ten stops in a row** from 25 turns/s, 10 s apart, with D3 before the first only. This is the one exception to the rule above, so use it only after three clean D7 stops. Watch the clamp's blue light: **no flash in one stop, no further stop.** Heat: 10 × 6 J in 100 s = 0.6 W on average. Ten equal peaks show that nothing drifts.

## Part E. The drive's settings, clamp still fitted

1. **E1.** `servo.max_regen_power_W` stays `nan`. Stop from 10 turns/s with `a100` instead of `a300`. The clamp should fire.
2. **E2.** Set it to 0. Same stop. The clamp should stay quiet.

By hand: torque 0.335 N·m at 62.8 rad/s is 21 W. The drive burns that with √(21 ÷ (1.5 × 0.0271)) = 23 A of heating current, inside our 30 A limit. At `a300` it would need 39 A and could not keep up.

| | Expected peak | Pass | Fail | Cannot tell | Mine |
|---|---:|---|---|---|---:|
| E1 | 25.8 V, clamp fires | clamp seen | over 27.5 V | not seen: losses are larger than thought | |
| E2 | near 23.4 V | rise under 1.0 V | clamp fires | between | |

E2 counts only if E1 passed. Otherwise a quiet clamp proves nothing.

## Limits for the whole test

| | Pass | Fail | Cannot tell |
|---|---|---|---|
| Peak bus, every stop | up to 27.5 V | over 29 V: flux braking has begun, the clamp is not in charge | 27.5 to 29 V: stop, shorten wires, start part D again |
| Short spikes, fast record at D3 | up to 45 V | over 45 V | – |
| Supply terminals | rise under 0.2 V | over 0.5 V | between |
| Resistor energy ÷ K, D5 to D7 | 0.6 to 1.05 | over 1.2: J, speed or R is wrong | 1.05 to 1.2: measure J and R again. Under 0.6: friction or drive losses. Not dangerous, but the arm may return more |
| Drive faults | none | fault 34 (over-voltage) | any other fault: solve it, start part D again |
| Clamp seen in D3 | every time | missed once with a peak above 26.5 V | missed with a lower peak |

**One fail means "no" for the bench day.** "Cannot tell" also means no arm yet.

## Uncertainty

| Quantity | Parts | Sum |
|---|---|---:|
| Bus peak | 1 % of 25.8 V = 0.26 V; reading the trace 0.1 V | ± 0.3 V |
| Switch-off, OUT − IN | two channels, 1 % each, before correction | ± 0.34 V |
| Resistor energy, V² ÷ R × time | V 1 % counts twice: 2 %; R 1 %; time 3 % | √(4 + 1 + 9) = ± 4 % |
| Rotor energy K | J ± 15 % (guess: the push depends on the drive's own torque figure); speed 0.5 % counts twice: 1 % | ± 15 % |
| Their ratio | √(4² + 15²) | ± 16 % |
| Capacitor energy, D1 | C ± 3 %; each voltage ± 0.05 V, so 3.5 V² of 87 V² | ± 5 % |

- The 27.5 V limit sits 1.7 V above the expected peak, over five times the error. So the main verdict does not depend on J.
- The energy ratio does depend on J. It is a cross-check, not a safety limit.
- The D3 speed depends on J too. With J 15 % too low, a dead clamp gives √(23.4² + 1.15 × 414) = 32.0 V. The drive may then report a fault instead of showing a clean peak. That is still a fail, and still safe.

## Stop at once if

- the bus passes 29 V, or the drive reports any fault
- the supply terminals rise by more than 0.5 V
- the D3 check shows no clamp pulse
- the clamp's red light comes on, or its green light goes out
- the clamp resistor passes 120 °C, or anything smells, smokes or crackles
- the motor moves on its plate, scrapes, or keeps turning after `d stop`
- you want to open the box "just for a second"

**How to stop:** open S1. Then switch output 1 off, then send `d stop`. Do not reach for the motor.

**What you will see:** the motor runs down. If the clamp switches on as IN falls, the resistor may brake it a little. By hand that is under 15 V ÷ 2 Ω = 8 A, so harmless.

**This order is valid only after B5 and the third stop in C5 have passed on the same day with the same clamp.**

## Make it safe before touching anything

1. `d stop`, open S1, supply outputs off, mains plug out.
2. **Wait until the rotor has visibly stopped.** While it turns it makes voltage: at 25 turns/s about 1,500 ÷ 100 = 15 V, even with everything off.
3. Watch OUT and IN on the meter until both are **under 2 V**. By hand: 470 × 0.003 × ln(24 ÷ 2) = 3.5 s. Wait at least 30 s.
4. *Not under 2 V after 30 s:* a bleed resistor is open. Do not touch the wires or short them with a tool. Leave it, box closed, until it reads low.
5. Check the resistor with the probe: under 40 °C.
6. Only now open the box.

## What could still fool us

- **The clamp may see its own reference move.** If the supply sags at its current limit, IN falls and the clamp fires early. Channel 2 shows this.
- **Long probe or power wires add spikes.** For the 27.5 V limit, use peaks that last longer than about 20 µs. Judge shorter ones by the 45 V limit. Do not ignore them.
- **The clamp can turn itself off** through its temperature protection, if the switch is on. It comes back by itself after cooling, so a later check may look fine.
- **D3 cannot foresee a wire that comes loose in mid-stop.** Pulled joints, C1 at the drive and the 32 V fault limit the damage.
- **One motor, one clamp, one day.** Ten good stops do not show how often it fails.
- **Room temperature only.** A warm clamp and resistor were not tried.

## Proposed changes to our pages

1. BENCHDAY should name a **relative** clamp for its 24 V steps. It cannot be left at a wrong fixed voltage. Our 28 V idea would burn 1.4 kW at the 37.8 V step ([second look](../bench/SECOND-3.md)).
2. BENCHDAY and MEASURE should list D1, the bleed resistors and a supply manual with a stated outside voltage.
3. MEASURE should say that typed `d pos` commands need `t`, a `d stop` before each new test, and position limits at `nan`.
4. Any page that names `utils/measure_inertia.py` should warn that it shorts the motor at speed and leaves a raised current rate behind.

## Unknown

- Price and stock of the clamp today. The shop refused automated reading. A search result said sold out, as did our record of 2026-12-21.
- Rotor inertia, friction and highest safe speed of the M8325s. ODrive's table gives none of them [6].
- What the clamp does with IN disconnected, how fast it reacts, on which side its capacitors sit, and how "OTP EN" is shipped. Its data sheet is silent on all four.
- What the clamp does if one of its own transistors shorts.
- The x1's idle current.
- The pulse energy of the 2 Ω, 50 W resistor. Ours is at most 6 J a stop. We did not find its maker.
- How thick the box must be.

## What changed after the review

The review found seven faults that had to be fixed. All seven are:

1. **Inertia:** the maker's script is gone. It would have shorted the spinning motor, about 135 A by hand. One small push with a coast replaces it (C6).
2. **First switch-on:** 0.3 A, not 0.1 A. The bleeds alone take 0.10 A.
3. **Proof of the stops:** now C5, before the inertia test. Each stop is tested by itself, with `d stop` first and a 10 s limit that cannot hide a failure.
4. **B5 can now fail:** output 2 at 30 V, and the clamp must keep pulsing. A fail means no motor. That is stricter than the review, because S1 is the only stop that does not need the computer.
5. **C1 is 100 V, not 50 V.** The review asked for 80 V. Counting C1 alone gives 81 V. `cooldown_cycles` is 64.
6. **The 10 Ω fallback is deleted.**
7. **The clamp's temperature switch and lights** are now in the checks.

Also changed:
- D3 speed comes from the measured C1 and J. The dead-clamp column counts C1 alone.
- D1 and D2 no longer count as proof of the clamp.
- B4 covers the light arm's average heat, and B4b the heavy arm's. The decision table says which arm.
- Second witness for D1 in A4, 2 V in A2, limits for the cold resistor, no gaps in the main verdict tables.
- 1.5 A supply limit, 2 A fuse, wire sizes, joints, laptop on battery, magnet, spikes, fire.
- The fixed clamp's limits are removed, because the steps never covered it.

**Found while repairing, not in the review:** the drive's factory position range is ± 0.01 turn (`fw/bldc_servo_structs.h` 784). With it, the speed commands on this page would fault or stand still. The settings table now sets both limits to `nan`.

## What a second person must check

Someone who did not write this page ticks each line before anyone uses it.

- [ ] **The C6 push.** Read `fw/board_debug.cc` and `fw/bldc_servo_control.h`: does `p0 d0 i0 f0.05 t0.25` really give a plain torque that ends in a coast? Try it first in a simulation.
- [ ] **All `d pos` lines** against the firmware version on the real drive. We read one copy of the source.
- [ ] **`cooldown_cycles` = 64** lets go at once, and does no harm when the current is cut at 12 A.
- [ ] **B5:** is "pulses may drop out below 10 V" an acceptable pass? Ask the maker what the clamp does with IN open.
- [ ] **The clamp's data sheet itself,** page open. We read it through a page summary: 2.35 V, 0.75 V, 10 to 58 V, "OTP EN", lights.
- [ ] **The manual of the supply you really have:** outside voltage, and whether the outputs are isolated. We read the EX354D and EX354Tv manual, not the EX354RD's.
- [ ] **Dead-clamp column and D3 formula,** worked out again by hand with the measured C1 and J.
- [ ] **Box, plate and magnet:** will they hold 17 J, 10 N·m and 40 turns/s? We have no source for the box.
- [ ] **Wire sizes, fuse and S1's DC rating** against the makers' tables.
- [ ] **The extinguisher type** for the place where this is done.

## Sources

1. [Diodes Inc. MBRF10100CT(LS), DS44340 rev. 6-2](https://diodes.com/datasheet/download/MBRF10100CT%28LS%29.pdf), p. 1. Maker's specification.
2. [TE HS series, 1773035, 10/2011](https://static.chipdip.ru/lib/434/DOC012434695.pdf), electrical table. Maker's specification.
3. [ODrive Regen Clamp data sheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html), read twice through a page summary. Maker's specification.
4. [Pololu 3776](https://www.pololu.com/product/3776), read through a page summary. Maker's warning.
5. moteus `docs/guides/electrical-setup.md`, "Power Connectorization", "Inrush current management" and "Hardware design considerations"; settings in `docs/reference/configuration.md`; factory values in `fw/bldc_servo_structs.h` 597, 644 to 695 and 784.
6. [ODrive motor table](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV, read through a page summary.
7. [EX354 manual](https://people.ece.ubc.ca/~eng-services/files/manuals/Man_PowerSupply_TTI-EX354Tv.pdf), printed p. 2, and "Series or Parallel Connection". It covers the EX354D and EX354Tv; we did not read the EX354RD's.
8. moteus `docs/guides/calibration.md`, "Limited rotation". Command syntax: `docs/protocol/diagnostic.md`, `docs/reference/client-tools.md` line 42.
9. moteus `docs/reference/hardware.md`, table line for the x1.
10. [Bench report](../bench/REPORT.md), finding 7. Estimate.
11. [Second look](../bench/SECOND-3.md), section 7. Estimate, losses ignored.
12. moteus `docs/guides/mechanical-setup.md`, items 1 and 2.
13. moteus `docs/troubleshooting/overvoltage-fault-34.md`, last section; script `utils/measure_inertia.py`.

The moteus files are the copy in `independent/commercial/vendor/moteus/`. Under-voltage fault at 4 V: `fw/bldc_servo_control.h` 1790.

Prices from a search result, page not opened: EX354RD, the oscilloscope, the clamp and the resistor set.
