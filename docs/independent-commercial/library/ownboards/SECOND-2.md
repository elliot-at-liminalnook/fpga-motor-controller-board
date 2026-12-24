# Second review 2 of 3: physics and engineering

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Reviews [REPORT.md](REPORT.md). The other second reviews were not read.*

**The main advice stands: buy the first drives. Four of the report's tests need correcting before anyone uses them.**

- **The current sum needs a wider limit.** A healthy x1 may show a swing of up to 6%, so "over 5%" does not mean faulty.
- **The x1 current step cannot be seen reliably at rest.** It appears as current passes through zero.
- **One extra millisecond of reset costs about 9 to 21 mm, not 3.2 mm,** if the joint is being driven at full current.
- **"0 false stops in 60" is too short a test.** A monitor that stops the robot four times an hour would usually pass it.

Terms: *sum* means the three phase currents added together, which should be zero. *Swing* means the peak of that sum over one electrical turn. *Sigma* means the typical size of noise.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdicts

| Finding | Change | Verdict | Evidence in one line |
|---|---|---|---|
| 1, 2 | Stop boards: capacitors away from edges and tabs, flexible ends there, exact parts, no substitutes | **Uphold** | Counts and cause reopened. NASA: broken parts still held over twice their rating |
| 1 | Ask for X-ray, at most 50% empty solder | **Uphold with correction** | Ask mainly for shorts and open joints. Evenly spread 50% voids cost under 1 °C |
| 3 | Add up the three currents on every drive | **Uphold with correction** | Sums are right. Use the swing after zeroing, and a limit above 6% |
| 3 | A sum check in firmware sees a dead sensor | **Uphold with correction** | At our 6 A limit it misses about 28% of standing angles at full load, and all of them below about 7.5 N·m |
| 4 | Check a new x1 for the false step | **Uphold with correction** | Real, but small for this joint. Logging at rest is the wrong test. Our pinned source already has the cure |
| 5 | Copied moteus: set boot option and identity | **Uphold** | ST's production value has bit 26 set |
| 5 | Read the boot option on bought drives | **Uphold, low priority** | It would leave the drive silent, not pushing, as far as we can tell |
| 6 | Two reset limits, 100 µs and 1 ms | **Uphold with correction** | Keep two limits. 1 ms is not harmless at speed |
| 6 | Vary the drive's state, not only the count | **Uphold** | Repeats of one state are not independent |
| 7 | Revision E no longer clearly ahead on wrong readings | **Uphold** | 91 against 82 of 630 is within chance |
| 7 | Trigger: 0 false stops in 60 | **Not upheld as written** | 60 runs of 1.1 s are 66 s in all. State it in hours |
| 8 | Try a faster motor winding before a finger copy | **Uphold with correction** | Halves force noise, doubles drive current. Simulate first |
| 8 | 11.5, 8, 7 and 4.5 mA limits | **Could not check** | Copied correctly from SHAKE. They rest on a dollar value only the owner can give |
| 9 | Price cannot justify a copy for one robot | **Uphold** | Sums repeat |

## Details

### Findings 1 and 2: capacitors and X-ray

- **Counts:** 8 ÷ 40 = 20%, 25 ÷ 60 = 42%, 94 ÷ 100 = 94%. The [maker's post](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/), [post 800](https://forum.esk8.news/raw/13631/800) and the [builder's log](https://hackaday.io/project/167173-custom-bldc-motor-board-using-fpga/log/174196-the-bad-batch) were read through a page-reading tool. The first gives 20% of 40, so the 8 is worked out.
- **Missing cause:** the 94% batch also had a design fault. The solder mask was open around the chip. That is a check for our own layout, not only for the factory.
- **Why it applies to us:** bending cracks a capacitor when boards are separated or a plug is pushed. The stop board has plugs, large capacitors and a stiff 37.8 V battery behind them.
- **NASA, checked in the PDF, conclusions on breakdown:** broken parts lost about 69% of their breakdown voltage and still held more than twice their rating. These were loose parts, not parts on a board.
- **X-ray and heat, by hand:** take 75 µm of solder, 50 W/(m·K) and a 16 mm² pad (our estimates). Resistance is 75e-6 ÷ (50 × 16e-6) = 0.09 °C/W. Half empty doubles it. At 6 W that adds about 0.6 °C.
- **Limit of that sum:** one large void under the hot spot is worse than many small ones.
- **So:** TI's 50% ([SLUA271C](https://www.ti.com/lit/pdf/slua271), p. 11) is a fair acceptance limit. The useful result is finding hidden shorts and opens, which caused the 94% batch.

### Finding 3: the current sum

**The report's sums are right.** With phase B reading 10% high at angle zero:

- Measured direct current = ⅔ × (1 + 0.275 + 0.25) = 1.0167. That is 1.7% high.
- Sum = 1 − 0.55 − 0.50 = −0.05. That is 5%. The peak over a turn is 10%.

**Correction 1: healthy boards also have a swing.**

- The x1's driver amplifier gain may be 19.4 to 20.6 at a setting of 20, so ±3% (TI DRV8353 data sheet, current shunt amplifier table).
- The worst mix of +3%, −3% and −3% gives a swing of 6% of the current. Shunt tolerance adds to that.
- Three amplifiers on one chip probably match better. Nobody has published how much better.
- **Use:** under 6%, record it. From 6 to 10%, compare with a second board. Over 10%, reject. These bands are our proposal.

**Correction 2: zero drift is as large as the signal.**

- The same table gives 10 µV/°C of drift, typical. The x1 shunt is 0.5 mΩ (`fw/bldc_servo_structs.h:513`).
- 10 µV ÷ 0.5 mΩ = **20 mA per °C per phase**. Warming by 12 °C gives 0.24 A, equal to the report's 0.25 A signal.
- **Use the swing over a full turn,** and stop and re-enable the drive just before the test. A constant offset then drops out.

**The noise figure is sound, and better founded than the report says.** The maker measured the *sum* at about 0.62 A and divided by √3 to get 0.36 A (`fw/test/simulation_fixture.h:195-201`). So 0.62 A is the original figure. Averaging 100 readings gives 0.06 A only if the noise is random from reading to reading.

**What it means for our joint:**

- Holding 17.3 N·m takes 17.3 ÷ (15 × 0.083) = 13.9 A, ignoring friction.
- A 10% error on one phase changes average torque by about 3.3%, or 0.6 N·m. That is 1.4 N at the hand. It is a calibration fault, not a danger.
- A dead sensor is a danger. The sum then equals that phase's current.
- **A standing joint can hide it.** With a 6 A limit, the sum stays under the limit when that phase carries under 6 A. At 13.9 A that is 2 × arcsin(0.43) ÷ 180° = 28% of angles. This assumes the true currents stay as ordered.
- Below 6 A of peak current, about 7.5 N·m, a dead sensor never reaches the limit.
- So `WHERE-CUSTOM.md:16` should say "can see it in most loaded positions", not simply "can see it".

### Finding 4: the false step on x1

- **Confirmed:** the change is under "Unreleased", above 1.2.1. It lists n1, x1, r5 and r4.8 or later, not c1.
- **What the step is:** the source comment says a step of several converter counts, in phase 2, as the current crosses zero (`fw/drv8323.cc`, comment above `reg7`).
- **So card B tests the wrong thing.** The firmware also takes a fresh zero at each enable, which hides a constant error at rest.
- **Better test:** hold a small current, turn its angle slowly, and plot the sum against phase 2 current. Look for a jump at zero. With 0.06 A left after averaging, a jump of 0.24 A is visible.
- **Size, by hand:** if "several" is 3 to 5 counts, that is 0.24 to 0.40 A. Worst torque error is ⅔ × 0.40 × 0.083 × 15 = 0.33 N·m, or 0.8 N at the hand. That is 2% of our load.
- **It should not delay buying an x1.** The project plans its own firmware, and the pinned copy (`dfd74db`) already has the cure.

### Finding 5: boot option and identity

- **Bit 26, checked:** ST's production value is 0xFFEFF8AA (RM0440 Rev 9, p. 111). The top half, 0xFFEF, has bit 26 set. Table 5 (p. 91) then takes the boot choice from pin PB8.
- **After the maker's script:** bit 26 clear and bit 27 still set selects main flash in the same table. The cure works on paper.
- **PB8 can float.** RM0440 describes it as a plain input during reset, and we found no built-in pull-down in the pages read. The x1 net does reach diodes only.
- **Effect on a stop:** a drive that starts the factory loader does not run motor code. We expect the motor to stay off and the drive to go silent. **Unverified:** what the loader does with every pin.
- So a bought drive needs this check for reliability, after the reset test, not before it.

### Finding 6: what 1 ms of delay costs

**The report counts only the wait for the brake.** Extra speed also lengthens the braking itself, and the joint moves during the extra millisecond.

Our joint, from `joint/outside/data.py`:

- Inertia at the output: 0.18 + 5.69e-4 × 15² = 0.308 kg·m².
- Drive stuck at 60 A, gravity helping: (0.083 × 60 × 15 + 17.3) ÷ 0.308 = 299 rad/s². One millisecond adds **0.30 rad/s**.
- Falling with the drive off: 17.3 ÷ 0.308 = 56 rad/s².
- Brake gripping: (4 × 15 − 17.3) ÷ 0.308 = 139 rad/s².

| Extra hand travel from 1 ms, slowest brake (32 ms) | At 2.7 rad/s | At 12 rad/s |
|---|---:|---:|
| During the extra 1 ms | 1.1 mm | 4.8 mm |
| Waiting for the brake | 3.8 mm | 3.8 mm |
| Extra braking distance | 4.0 mm | 12.1 mm |
| **Total** | **8.9 mm** | **20.7 mm** |

- 2.7 rad/s is the speed after a 9 ms runaway from rest. 12 rad/s is the job's top speed. Both assume full current until the cut.
- The project's usual limit is 25 mm, so 1 ms can use most of it.
- **Proposed limits:** over 100 µs, find out why. Over **0.3 ms** (about 3 to 6 mm), treat as not good enough. The 0.3 ms is our design choice.
- **Keep it in proportion:** noticing the fault takes 9 to 65 ms in our estimates. That still matters far more than 15 or 61 µs.
- **Pull count:** 0 of 3,000 gives 1 − 0.05^(1/3000) = 0.1%, for that board and those states only. Vary supply voltage, temperature, running or halted, current level and pulse length.

### Finding 7: wrong current readings

- **All faults:** 91 ÷ 630 = 14.4% and 82 ÷ 630 = 13.0%. The gap is 1.4 points with a chance error of about 1.9. It shows nothing.
- **Current sensors:** 13 of 35 against 5 of 35 is borderline (chi-squared 3.7 with the small-sample correction, p about 0.06). The 35 runs share 7 machines, so the real evidence is weaker.
- **The false-stop test is too short.** The page's 98 healthy runs total 0.030 h, or 1.1 s each. Sixty such runs are 66 s.
- **By hand, at the 0.104 A estimated for Revision E's own stage:** the sum flickers by 0.052 A, and the limit of 0.293 A is 5.6 sigma.
- REVEINJOINT gives about 3 crossings a second at 4 sigma. Scaling by the normal curve gives about 0.001 a second at 5.6 sigma, or **one false stop every 16 minutes**.
- Sixty runs would then expect 0.07 false stops, so the monitor would pass about 93 times in 100.
- **Use a rate:** no false stop in at least 3 ÷ (allowed rate) hours. To show under one in 500 hours takes 1,500 simulated hours, or a hand calculation checked by a shorter run.

### Finding 8: finger noise

- **Formula repeats:** √(3² + (14 ÷ 9.7)²) = 3.3 mA and √(10² + (48 ÷ 9.7)²) = 11.2 mA.
- **Faster winding:** half the torque per ampere halves the force made by the same current noise. 11.2 mA then acts like 5.6 mA, under the 8 mA limit.
- **Its price:** twice the current for the same force. The finger's normal 5 A becomes 10 A. The c1 lists 20 A peak, and its wire and transistor heating rises four times.
- The project's own page says no run yet shows a gain. **Simulate before buying a second motor.**

### Finding 9: price

- 155 − 15,500 ÷ 500 = $124. 155 − 30,000 ÷ 500 = $95. 15,500 ÷ 24 = $646. All repeat.
- No build change follows. The input costs are our estimates and were not rechecked.

## Changes to the experiment cards

| Card | Change |
|---|---|
| A, current sum | The emulator can only repeat the arithmetic. Add ±3% gain spread and 20 mA/°C drift to all phases, then see which limit separates healthy from faulty |
| B, incoming check | Replace "currents at rest" with a slow turn at small current. Plot the sum against phase 2 |
| C, reset stop | Change "over 1 ms" to "over 0.3 ms", and list the states to vary |

## What this review does not cover

- The c1 driver chip's tolerances were not checked. The 6% figure is for x1.
- The dollar values, hours and prices were not rechecked at source.
- The heavy-joint sums ignore friction, gear play and loss of torque at high current. Friction would shorten the distances.
- No real board has shown any of these effects to us.
