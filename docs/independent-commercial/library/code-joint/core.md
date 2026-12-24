# Desk review: `joint/core.cpp` and `joint/core.py`

**Verdict: the mechanics and the order of steps hold up. I found no error that overturns a main result.** One real bug makes a crashed drive look alive for up to 9 ms. It changes one published row, and that row is too pessimistic. The other findings are small, dormant, or about checks that prove less than the text says.

Read on 2026-12-23. This is code reading and hand arithmetic. **Nothing was run.** All distances and voltages quoted from the project are simulation results, not measurements. Paths are under `independent/commercial/`.

I read both core files completely. I also read the parts they call that matter here: `joint/load.py`, `drives.py`, `host.py`, `outside/`, `image/level1.py`, `cases/play.py`, `studies/capstone/joint.hpp`, `bench/plant.hpp`. I did not review the board's rules, the scoring, or level 0 in depth.

## Words

- **Health wire:** a line the drive toggles at every control step while it works. Silence closes the brake.
- **Exchange step:** 50 µs, the time for which all parts hold their outputs to each other.
- **Level 1:** the maker's control source compiled for a PC, inside our motor model.
- **Energy account:** energy in, minus energy out, minus energy stored. It should be zero.

## Suspected bugs

### 1. A drive that crashed or is held in reset goes on running its program

- **Where:** `joint/core.cpp:19` (`jc_reset`), `studies/capstone/joint.hpp:78` (`control`), `joint/image/level1.py:47-48`, `joint/cases/level1.py:114`.
- **What it does:** a reset only calls `stop_gates()`, which turns the transistors off. `control()` stops for `hang` and `dead_mcu`, but not for a reset. So the program keeps computing, and `ImageDrive.advance` keeps reporting its health pulses.
- **What it should do:** a chip in reset executes nothing. Its pulses must stop within one control step.
- **What ends the pulses today:** the drive's own checks. With the transistors off, the current no longer follows the voltage, and the program trips after a while.
- **Evidence in the stored results** (`cases/results/level1-confirmation.json`), same machines, same moments:

| | Program frozen | Drive crashes |
|---|---:|---:|
| Board notices, middle of 16, ms | 0.18 | 0.70 |
| Board notices, latest, ms | 0.21 | 8.86 |
| Machine 11: noticed, ms | 0.15 | 4.10 |
| Machine 11: brake grips, ms | 27.4 | 31.4 |
| Machine 11: hand moved, mm | 55.8 | 63.6 |
| Machine 11: beyond a healthy stop, mm | 17.5 | 25.2 |

- **Second sign:** with the stop wire stuck, the board resets the drive at 96.4 ms. The log then shows the drive raising its own error 75 at 96.65 ms. A chip in reset cannot raise an error.
- **By hand, machine 11:** the joint falls at 3.0 rad/s when the fault strikes, and at about 4.4 rad/s when the brake grips. The brake is 4.0 ms late. 4.4 rad/s x 0.4 m x 4.0 ms = 7.0 mm. The stored difference is 7.8 mm.
- **What would move:** only the row "drive crashes in motion". Its worst "beyond" should fall from 25 mm to about 17 mm, close to the frozen program. Its middle, 9.7 mm, should fall to about 9.2 mm. One more run would count as within 25 mm. The row is not in the top-speed table or the layer tables.
- **Wrong conclusion to avoid:** "a crash is noticed later than a freeze". That comes from this bug.
- **Limit:** a real chip needs a moment to restart, and its pins float meanwhile. The model has neither.
- **Confidence: high.** Code and stored rows agree.

### 2. "Orders lost" uses the same dice for all 16 machines

- **Where:** `joint/cases/play.py:94` and `:102`. The generator is `default_rng(79)`, a fixed number.
- **What it does:** the draws begin when the fault strikes. So order number k after the fault gets the same random number on every machine. Only the share that is lost differs.
- **What it should do:** seed from the machine, as `aim()` and `Sensor` do.
- **By hand:** if draw 7 is 0.05, order 7 is lost on all 16 machines, because every share there is 0.10 or more. The drive lets go after 20 ms without an order, so about 10 losses in a row. At the largest share, 0.48, that is 0.48^10 = 0.0007 for each starting point, and about 225 orders follow the fault. That gives roughly a 10 % chance on that machine and far less on most others.
- **What would move:** probably nothing. "16 of 16, no effect" would likely stay near that. But it is **one draw of the dice, not 16**, so no 16-machine limit applies to this row.
- **Confidence:** high that the dice are shared, high that the effect is small.

### 3. "Winding hot" heats a winding that is already hot

- **Where:** `joint/cases/more.cpp`, case 6, together with `joint/outside/data.py:27` (`hot`) and `bench/plant.hpp:78`.
- **What it does:** `hot()` stores the resistance **at the machine's temperature** as the base value. The motor model takes the base value as the one at 25 °C. It also starts the winding at 25 °C. The fault then sets the temperature and multiplies again.
- **By hand, machine 2** (110 °C machine, fault value 197 °C):
  - 24 mΩ x (1 + 0.00393 x 85) = 32.0 mΩ stored as "25 °C".
  - The fault gives 32.0 x (1 + 0.00393 x 172) = 53.7 mΩ.
  - Copper at 197 °C has 24 x 1.676 = 40.2 mΩ. The model is 33 % too high, which matches copper at about 340 °C.
- **It also leaves out** the weaker magnets. By the project's own estimate, 0.064 % per °C, that is about 6 % for this jump of 87 °C.
- **What would move:** the resistance error makes the fault harsher than stated, and still all 16 runs showed no effect. The missing magnet loss works the other way. I expect the row to stay.
- **Same root:** the drive's motor temperature input starts at 25 °C on a 110 °C machine (`openstack/twin/twin.cpp:29`). A rule that uses this temperature could not be tested here.
- **Confidence: high** for the arithmetic, medium for "the row stays".

### 4. Correction current is carried over in amperes, not in charge

- **Where:** `joint/core.py:57` cuts a step short at an event. `joint/outside/supply.py:44` (`owed`) then carries the current over without the step's length.
- **What it does:** the supply guesses what the drives will draw. The error, in amperes, is put back in the next step. If the next step is longer, too much charge comes back.
- **By hand:** a 10 µs step misses the guess by 5 A, so 50 µC. The next step lasts 40 µs and returns 5 A x 40 µs = 200 µC. 150 µC appeared from nothing. On 2.4 mF that is 0.06 V, and at 37.8 V it is 5.7 mJ.
- **What it should do:** carry ampere-seconds and divide by the new step's length.
- **What would move:** almost nothing. It touches one or two steps for each fault or push that falls between two exchange steps. Highest voltages could shift by hundredths of a volt.
- **Confidence: high** for the code, high that it is small. The 5 A is my example, not a stored value.

### 5. Two fault doors in the drive do not do what they say (dormant)

- **`supply_cut`:** `core.cpp:25` sets `bus.open` from the lead input at every step. `core.py:73` never passes that input, so it is always "connected". The fault opens the switch, and the next step closes it again, at once and without an error.
- **`gate_off`:** the transistors go off, the program lives on, but `core.cpp:27` treats the drive as dead. It stops answering on the bus. A real program would still answer.
- **Why it matters:** SPEC says a fault that cannot be done raises an error and never counts as passed. `supply_cut` breaks that promise: it would look like a fault with no effect.
- **What would move:** nothing published. The fault list uses `lead_cut`, which `play.py` does correctly, and I found no use of the other two in `joint/`.
- **Confidence: high.**

### 6. The energy account proves less than the text says

- **The supply account cannot see a wrong loss.** `supply.py:44` books the battery loss as (E − V) x I. That is whatever is left over, so it always fits. Put in, the account reduces to V x (sum of the currents) x h. It checks charge, not heat. *By hand:* change the battery's resistance from 20 to 200 mΩ. The branch sags more, and the account still closes.
- **The stated limit is not the tested limit.** SPEC says 0.01 % of the energy moved, 0.1 % for the supply while the clamp works. `tests/test_joint_all.py` allows 1 %, plus 10 mJ, plus 50 µs of peak power. In `level1-confirmation.json`, 44 of the 222 stored accounts miss 0.01 % and 16 miss 0.1 %. The worst is 0.6 %: 86 mJ of 14.2 J, "branch pulled down by a neighbour", machine 2. The misses are in the supply account. The account inside the drive stays under 0.01 % in all 222.
- **"Every row" is not every row.** SPEC and VIRTUALJOINT say that every run now stores its account. That holds for new runs. The published main table still has it in only 222 of 1,536 played rows. The top-speed table has it in all 384.
- **What would move:** no distance. The sentences should be corrected.
- **Confidence: high** for the counts. I did not find the cause of the 86 mJ. Bug 4 and the way `owed` is priced at a changing voltage are candidates.

### 7. Peak current and peak voltage include the time before the fault

- **Where:** `joint.hpp:90` (`i_peak`), `supply.py:41` (`top`), stored by `play.py:232`.
- **What it does:** both are the highest value since power-up. If healthy work reached 28 A and the fault 15 A, the row says 28 A.
- **What would move:** stored `peak_a` and `peak_v` for each fault, downwards. No distance.
- **Confidence: high** for the code. I did not trace every use on the pages.

### 8. Dead code that looks alive

`core.py:26` (`felt`) works out how the lead and capacitor look to the branch over one step. The formula is right: 10 mΩ and 1.2 mF over 50 µs give 42 mΩ. But `supply.py` never uses that number. It solves lead and capacitor itself, in 5 µs steps. No result is wrong. `parts.py` tells the writer of another supply that the number matters. Confidence: high.

## Hidden assumptions

| Assumption | Where | Which way it pushes |
|---|---|---|
| The link's own bearing has no friction (`drag=0`). After the brake grips, only the gear's estimated damping calms the arm | `data.py:36`, `load.py:14` | Longer ringing. The page says so |
| The motor has no drag of its own: no magnet cogging, no iron loss | `data.py:33` | A let-go arm falls a little too fast: cautious |
| Gear friction acts on the motor side only | `plant.hpp:220` | With the shaft held, friction cannot damp the arm |
| The brake holds a sliding shaft as hard as a resting one, at any speed | `core.cpp:25` | Stops look shorter if real sliding friction is lower |
| The arm is one stiff body on a base that does not move, with no end stops | `load.py` | Falls have no end. Reaction on other joints is missing |
| The motor angle within one turn is perfectly calibrated to the joint | `host.py:38` | Optimistic |
| The robot computer sees the drive's answer 0.3 ms before it arrives (`self.said`) | `core.py:67-68` | Harmless: used only to find the motor turn at start |
| The board knows the neighbour's current exactly and at once | `supply.py:61` | Optimistic. The page says so |
| The three joints of the leg study are identical, noise included | `leg.py:22` | Braking peaks line up: harsh for the supply. Says nothing about spread |
| After any reset the drive never comes back | `drives.py:65` | Hides a restart that obeys old orders |

## Right, and checked by hand

- **Fall of the frozen drive.** Lowering at 4.69 rad/s, moving mass 0.18 + 0.000569 x 15² = 0.308 kg·m².
  - Gravity less friction speeds it up by (17.3 − 1.5) / 0.308 = 51 rad/s².
  - In 28 ms it turns 0.131 + 0.020 = 0.151 rad and reaches 6.1 rad/s.
  - The brake then slows it by (60 + 2 − 17.3) / 0.308 = 145 rad/s², which takes 0.129 rad.
  - Together 0.28 rad, or 112 mm. The brake starts to bite about 7 ms before the 28 ms, which takes off about 9 mm. The model says 102.9 mm.
- **Gear side.** The brake acts on the motor shaft: 4 N·m x 15 = 60 N·m at the joint. Friction is given at the joint and divided by 15 at the rotor. Orders are turned to the motor side once.
- **Signs.** Positive lifts, gravity is −G cos q, and at the start the gear is wound up so that it carries +G cos q.
- **Mean speed handed to the drive** (`core.py:73`): speed plus half a step of the last acceleration. The error is of second order. A sudden 20 N·m push gives 20 / 0.18 x 25 µs = 0.003 rad/s for one step.
- **Link energy** (`load.py:14-15`): the work uses the average of old and new speed, so motion energy fits exactly.
- **Step length.** The arm on its gear spring swings at √(1614 / 0.18) = 95 rad/s. One step is 0.005 rad of that swing. The stored runs at 25 and 50 µs agree to 0.01 mm.
- **Branch equations** (`part.c`): the signs and the implicit step for lead and capacitor are right.
- **Drive account** (`core.cpp:32`, `core.py:89`): every term has the right sign. The copper loss since the last heat update is included.
- **No foresight.** Faults reach only the part they break. Board and robot computer get old sensor values.
- **Dice inside one machine:** current sensors, motor encoder, angle sensor and force sensor use separate streams.
- **Branch cut after a reset** is not caused by bug 1. In the rows I read it comes 9 ms after the reset, which is the rule for movement. Live pulses would have cut after 4 ms.

## One test for each bug

None of these is coded or run. All are light: a few short level 1 runs at most.

1. **Reset silences the wire.** Hold the joint, crash the drive, and separately pull its reset. Expected: no health edge later than one control step (50 µs) afterwards, and no new error code. Today it should fail.
2. **Independent losses.** Two machines, same share lost, same moment. Expected: different lists of lost orders, and the same list again for the same machine.
3. **One temperature, one resistance.** Set the fault to 150 °C on a 20 °C and on a 110 °C machine. Expected: 24 x 1.491 = 35.8 mΩ on both.
4. **Charge survives a cut step.** Constant draw, wrong guess of 5 A, steps of 10 and 40 µs. Expected: returned charge 50 µC, not 200.
5. **Every accepted fault acts.** Inject each fault the drive accepts. Expected: the capacitor stops charging after `supply_cut`, and the drive still answers after `gate_off`, or an error is raised.
6. **A wrong loss is caught.** Book the battery loss as R x I² plus the cable's stored energy. Then plant a wrong resistance in the booking only. Expected: the account opens. Also use one limit in SPEC and in the test.
7. **Peaks start at the fault.** 28 A before the fault, 15 A after. Expected: 15 A.
8. **No unused input.** Change the resistance handed to `solve()` by a factor of ten. Expected: either the result changes, or the input is removed.

## Do first

Fix bug 1, then play "drive crashes in motion" again on the same 16 machines. The expected result by hand is the frozen-program row, within about 1 mm. If the distances stay where they are, my reading is wrong.
