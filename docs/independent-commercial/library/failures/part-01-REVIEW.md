# Review of part 1: the motor and its winding

*2026-12-23. Code reading and hand arithmetic only. Nothing was run or measured. Reviews [part-01](part-01.md).*

## Verdict

**The main claim stands.** The list has 97 cases, and "winding hot" is the only one that changes the winding. An open motor wire belongs at the top.

**Four statements need changing:**

1. The speed rule notices a jammed rotor, not the position rule, and it does so earlier.
2. Half a phase of shorted turns should not stay unnoticed. The drag pulls the arm to the edge of the position limit.
3. The pass mark for an open wire is wrong. At a few motor angles the check needs over 10 ms, and those cases do no harm.
4. Two phases shorted *at rest* was not worked out. By hand, perhaps nobody notices.

**Three failures are missing.** The worst is winding voltage reaching the temperature sensor's wires, because that can destroy the drive's processor.

## Corrections

### 1. Jammed rotor: the speed rule acts first

- **Part 1 says:** position rule, 21 ms at 4.7 rad/s.
- **The code:** the watcher also stops a joint that is over 1.5 rad/s off its ordered speed while it gets further from its path, two readings in a row (`studies/watcher/watcher.c`, `WT_FAST`; limit in `joint/outside/boards.py`). A joint that lags behind meets both conditions.
- **By hand:** the arm winds up the gear spring. Its time scale is √(0.18 / 1,614) = 10.6 ms. It has lost 1.5 rad/s when 4.7 × (1 − cos(t / 10.6 ms)) = 1.5, so t = 8.7 ms.
  - The speed reading spans 5 ms, so it lags about 2.5 ms. The second reading adds 1 ms.
  - Together **about 12 ms**.
- **What follows:** the drive reports torque against the error, so the rule chooses "hold". The brake closes and the drive keeps pushing into the jam until the stop wire opens about 45 ms later.
- **Confidence:** high for the rule, medium for the time (rigid jam, nominal gear).

### 2. Shorted turns: 50 % of a phase is probably noticed

- **Part 1 says:** 5, 20 and 50 % all unnoticed.
- **By hand, with part 1's own loop current (148 A) at 4.7 rad/s:** the drag must be carried by position error, at 400 N·m/rad.

| Share shorted | Heat | Drag at the joint | Extra lag |
|---:|---:|---:|---:|
| 5 % | 14 W | 3 N·m | 0.008 rad |
| 20 % | 58 W | 12 N·m | 0.031 rad |
| 50 % | 145 W | 31 N·m | **0.077 rad** |

- Healthy simulated machines already lag by up to 0.049 rad (`joint/outside/results/healthy-selection-0-10.json`). The limit is 0.10 rad.
- **So expect:** 5 and 20 % unnoticed. 50 % noticed by the position rule on some machines, and more often near 6 rad/s, where the drag is about 39 N·m.
- **Limit of this sum:** it is the settled lag. A short move may end sooner.
- The conclusion about slow damage does not change. The small shorts are the hidden ones.

### 3. Open wire: right rule, wrong pass mark

- **Checked and right:** 1.7 V, 5 % and "half of resistance × current" are the joint's settings (`joint/image/settings.py`, `patches/0007`). The sums of 0.91 V and 1,440 V/s are right too.
- **What is missing:** 1 ms holds for the worst motor angle only. At rest the error shrinks with the share *c* of the current that the broken wire should have carried.
  - The check acts after (1.89 / c − 0.91) / 1,440 seconds, plus its 0.3 ms filter.
  - It needs over 10 ms when c is below 0.127. That is within 7.3° of four places in each electrical turn: 4 × 7.3 / 360 = **8 % of angles**.
  - With 16 machines all at rest, at least one lands there with 1 − 0.92^16 = **74 %** chance.
- **So part 1's "would change our minds: over 10 ms" would probably fire on a sound design.**
- **Those slow cases are harmless.** At c = 0.127 the motor loses only c² = 1.6 % of its torque.
- **Better pass mark:** no machine lets the hand drop over 10 mm before the check acts. Record the motor angle in every run.
- [Part 6](part-06.md) still expects 13 ms usual and 76 ms worst. Those come from the older checks. One run should settle both pages.

### 4. Two phases shorted: add the case at rest

- **Part 1 covers only a turning motor.** Its sums there are right: 113 A, 337 W, 72 N·m.
- **At rest, by hand:** current between the two shorted wires skips the motor. The rest makes torque only at some angles, so the arm sags until the position control asks for more.
  - On average half the torque is lost, so about 28 A is needed instead of 14 A. That takes 14.1 × 1.2255 / 400 = 0.043 rad, or **17 mm** at the hand. It can catch sooner at a good angle.
  - The position rule waits for 40 mm.
  - The winding check sees at most about 28 A × 0.024 Ω = 0.7 V. Its limit there is 2.1 V.
- **So expect:** possibly unnoticed at rest, at four times the usual heat, then a hard stop at the next fast move.
- **Confidence:** low. This needs the simulation.
- **"Off within 0.15 ms" is not safe either.** At 4.7 rad/s the bridge puts battery voltage on the short for only about 4.5 µs at a time. The driver waits 4 µs before it trips ([part 6](part-06.md), findings). If the leads add 1 µH, the current reaches only about 170 A, under the 284 A trip. Put lead inductance in the model.

### 5. Smaller points

- **The model has the open-wire switch, but the joint cannot reach it.** `joint/cases/more.cpp` lists faults 0 to 10, and none sets `cut`. It needs a small addition and a rebuild.
- **The same bench has `lead_swap`** (`bench/runner.cpp`). "Two wires swapped after a repair" can therefore be planted directly, not only "partly".
- **"The maker blamed a stator that flexed" is too strong.** In [the thread](https://discuss.bluerobotics.com/t/broken-phases-on-t200-thruster/5004) the maker offered it as a possible cause, then strengthened the part.
- **The dead temperature sensor sum is right.** With the corrected setting of 15,800 Ω from the [heat study](../heat/REPORT.md), a broken lead reads about −40 °C instead of −46. The proposed limit of −20 °C still works.
- **"Winding hot" has two faults of its own.** It heats the winding twice, and the motor temperature stop is off. Fix both before adding case 2 below.
- **The dead-sensor test gives no time.** The 206 °C is the final temperature, reached after minutes. Start the run from a hot winding.

## Who notices, checked against the board rules

| Failure | Part 1 | This review |
|---|---|---|
| Motor wire opens | Winding check, 1 to 3 ms | Right under load. Over 10 ms at 8 % of rest angles, without harm |
| Wire joint gets worse | Nobody until 0.2 Ω | Right, at the worst angle. The board has no rule for it |
| Shorted turns | Nobody | Right up to about 20 %. Position rule near 50 % |
| Two phases shorted | Under 1 ms at speed | Likely at speed. Perhaps nobody at rest |
| Phase to frame, 0.3 Ω, joined frame | "20 A more than reported", 20 ms | Right. The board then closes the brake **and resets at once**, so the arm falls until the brake grips |
| Phase to frame, 1 Ω | Nobody | Right: about 19 A, just under 20 A |
| Weaker magnets | Nobody, or only fast moves | Right |
| Jammed rotor | Position rule, 21 ms | **Speed rule, about 12 ms** |
| Dead temperature sensor | Nobody | Right. The board has no input for motor temperature |

The 20 A rule is weaker on a real robot than in our model. The simulated board knows the neighbour's current exactly (`boards.py`, opening note).

## Missed failures

1. **Winding voltage on the temperature sensor's wires.** The sensor sits against the winding, and its wires go to the drive's logic.
   - If the insulation between them fails, up to 37.8 V reaches a 3.3 V input. [STOPBOARD](../../topics/STOPBOARD.md) assumes that battery voltage on a signal pin destroys the drive with its motor pushing, and that only the supply cut ends it.
   - A motor wire chafing on the encoder cable does the same.
   - *Not in the 97.* The nearest is "strong wrong voltage, output stage ignores off", which today plants nothing ([code review](../code-joint/faults.md), bug 1).
   - *Unverified:* the insulation rating of this motor's sensor.
2. **The whole motor plug comes off.** All three wires open together. There is no blind angle, so the winding check should act in about 1 ms under load. If the plug is already off at the start, the check sees nothing until the brake opens and the drive must carry the arm.
3. **An isolated frame turns the first phase-to-frame fault into noise.** The frame then jumps with the motor's switching, 20,000 times a second, next to the health wires and angle sensors. Nobody has worked out the size.

## Final short list worth simulating

In this order. "Light" still means a rebuild.

| # | Case | Plant | Expected by hand | Would change our minds | Load |
|---:|---|---|---|---|---|
| 1 | Motor wire opens | One wire; all three; one flickering for 5 to 50 ms. At rest, moving, and top speed down | Stopped on all loaded machines, 1 to 3 ms; slower only at harmless angles | Hand drops over 10 mm before the check acts | Light |
| 2 | Drive destroyed through a signal wire | Strong wrong voltage, reset and stop wire useless, **deaf stage really planted** | Only the supply cut ends the push, in about 13 ms or sooner if the branch trips ([STOPBOARD](../../topics/STOPBOARD.md), shorted transistor) | Motor still powered 30 ms later | Light, after the bug is fixed |
| 3 | Two phases shorted | 0 and 20 mΩ, lead inductance 0.3 to 1 µH, at rest and at 4.7 rad/s | Rest: sag up to 17 mm, unnoticed. Moving: 72 N·m average drag | Over 100 N·m on the force flange, or a fall | Light, new code |
| 4 | Dead temperature sensor, long push | Stop switched on, winding starts at 100 °C, 32.6 A | Nobody acts; heads for about 206 °C | Any rule acts | Light |
| 5 | Shorted turns | 5, 20, 50 % | First two unnoticed, 50 % often noticed | 20 % noticed on most machines | Light, new code |

**Not worth a simulation now:**
- *Worse wire joint and weaker magnets.* The hand sums already say "nobody notices". Spend the effort on the start test.
- *Phase to frame.* Decide first whether the frame is joined to battery minus.
- *Jammed rotor.* Rare, and the arm stays up. One run can check the 12 ms.

## What this review did not check

- The published papers behind part 1's findings C and D, and its sources 6 to 9.
- The cooling figure behind 206 °C.
- Any of these sums by running code. They use one nominal machine and ignore magnetic saturation.
