# Second review 2: physics and engineering

**Nothing in the report changes what we build or buy first.** Most sums repeat. Four conclusions go further than the physics allows: the gate resistor, the sampling time, the divider and the stopping time. The start-up block stands, with one addition: the "alive" proof must be a moving signal.

Written 2026-12-23 by a reviewer who did not read the other second reviews. All sums were redone by hand. Nothing was built, run or measured. "Our joint" is the virtual joint: 37.8 V, M8325s motor, 15:1 gear, 17.3 N·m.

## Verdicts

| Finding | Change | Verdict | Our evidence in one line |
|---|---|---|---|
| Headline | Keep buying drives | **Uphold** | No finding shows a gain that our joint would notice |
| 1 | Separate on and off gate resistors in the next study | **Uphold with correction** | Vary the off resistor alone, with the on resistor kept near 11 Ω. Do not adopt 0.47 Ω with the LMG1205 |
| 2 | Block gates until a delay ends *and* the monitor proves it is alive | **Uphold with correction** | A steady high level proves nothing, because an unloaded pin pulls high. Ask for a toggling signal |
| 2 | 4.7 kΩ pull-downs | **Uphold** | 0.63 V with receiver leakage included, below 0.8 V |
| 3 | Remove the divider, or use a matched pair and a buffer | **Uphold with correction** | A matched pair is enough. The error is about 0.6% of our load at worst |
| 4 | Sampling time leaves no room for a divider | **Not upheld** | The next setting, 8.5 clocks, fits the schedule and allows about 570 Ω |
| 5 | Amplifier sets the random noise | **Uphold**, no change follows | 104 mA per reading repeats. The step mean is 0.012 N·m at the joint |
| 6 | Stopping may take 230 ns | **Not upheld** as a reason to change | It waits until 18 mA. The extra 34 ns adds at most 0.37 A |
| 7 | Gate supply between 5.15 and 5.5 V | **Uphold with correction** | Right for the written design. Our joint never comes near 92% duty |
| 8 | Draw the supply tree first | **Uphold** | Position decides the converter's stress: 0.23 V rise behind the bus capacitors |
| 8 | Clamp cannot protect 63 V capacitors | **Uphold with correction** | True, but returned braking energy is the threat, not the clamp's voltage |
| 9 | Sensor blind for 34 ms | **Uphold** | Free to fix: wait before closing the inlet and releasing the gates |
| 10 | Store 3.8 µF, or use a comparator | **Uphold with correction** | It matters only for a shorted rail, and then only with a blocking diode |

## Details

### Finding 1: the gate resistor

**The effect is real, and the report understates it.** Its 0.9 V assumes that the "off" gate has already reached zero. With 11 Ω it has not.

- Off path: 11 + 0.6 + 0.4 = 12.0 Ω. Capacitance: 28 nC ÷ 5 V = 5.6 nF. Time constant: 67 ns.
- The other gate gets its command 95.8 ns later. It needs 13.5 Ω × 5.45 nF × ln(5.15 ÷ 3.05) = 39 ns more to reach the 2.1 V plateau.
- So the voltage swing begins about 134 ns after the first command. The first gate still holds 5.15 × e^(−134/67) = **0.70 V**. It falls to about 0.54 V during the 17 ns swing.
- The swing adds 0.6 V (with 5.45 nF) to 0.9 V (with 3.6 nF).
- Total: about **1.2 to 1.4 V**, above the typical 1.1 V threshold.

**But the harm is small.** Our own simulation already shows this overlap, with a peak of 0.71 A (`RESISTOR.md`, first table). At 42 V for 17 ns, 60,000 times a second, 0.71 A costs 0.71 × 42 × 17 ns × 60 kHz = 0.03 W. The leg already loses 5.5 W at 56 A.

**EPC's result fits the same sum.** With 2.07 Ω the time constant is about 11 ns, so nothing is left after 50 ns. The bump alone is 0.25 A × 2.07 Ω × 0.75 = 0.4 V. EPC measured under 0.4 V. Our estimate therefore has support at one point.

**Why not copy 0.47 Ω.**
- The LMG1205 pin limit is −0.3 V, with no allowance for short pulses (p. 4). Its pull-down is 0.6 Ω typical.
- −0.3 V needs 0.5 A. With 0.47 Ω, a shift of 0.5 × (0.6 + 0.47 + 0.4) = **0.74 V** is enough. Our model predicts 0.98 to 1.79 V.
- `RESISTOR.md` shows the margin shrinking from 61 mV at 11 Ω to 11 mV at 9.1 Ω. That table changes both directions together. Nobody has tried a small off resistor with a large on resistor.

**Correction to the change:** keep the on resistor near 11 Ω. Sweep the off resistor alone, for example 1, 2, 4 and 8 Ω. First check the model against EPC's figure (card A).

**Benefit for our joint:** small. Holding 17.3 N·m needs 17.3 ÷ (15 × 0.083) = 14 A before gear losses, a quarter of the 56 A test point.

### Finding 2: start-up

- Pull-up: 128 µA at most at 3.3 V (Lattice p. 32). The receiver leaks up to 5 µA more. 133 µA × 4.7 kΩ = 0.63 V. The limit is 0.8 V. The largest safe resistor is 0.8 ÷ 133 µA = 6.0 kΩ.
- 140 ms is the maker's maximum at the default clock (p. 38). The medium clock gives 50 ms.
- **The trap is right, but its size does not depend on the delay.** If one output releases both the gates and the monitor's reset, both start from the same edge. The gap is up to 140 ms for a 180 ms delay and for a 420 ms delay.
- **Missing point:** pins pull high until the chip is loaded. A steady "alive = high" could be made by an empty chip if the pull-down is missing or broken. Use a toggling signal and a circuit that times out without edges.
- **Size of the danger:** the motor moves only if the processor also sends wrong commands in that time. At 56 A the joint would make 56 × 0.083 × 15 = 70 N·m, four times the load. So the block is worth its few parts.
- **For the planned stop boards:** no change. They use no iCE40. `STOPBOARD.md` already uses a toggling "alive" signal, with brakes closed and drives in reset at power-up.

### Finding 3: the divider

The sum is right: 0.34 × 50 ppm/°C × 2.5 V ÷ 25 mV/A = 1.7 mA/°C. It is a worst case, with both resistors at opposite limits.

- If each resistor lies anywhere within ±25 ppm/°C (our assumption), the typical difference is 25 ÷ √3 × √2 = 20 ppm/°C. That gives **0.7 mA/°C**, not 1.7.
- Over 35 °C the worst case is 60 mA per phase, or 60 × 4/3 = 79 mA of false torque current.
- At the joint: 0.079 × 0.083 × 15 = **0.10 N·m, or 0.6% of 17.3 N·m**. Gear friction is expected to be far larger.
- It does break Revision E's own 15 mA allowance. So it matters for the page, and perhaps for light fingers.

**A buffer is not needed.** It answers finding 4, which does not hold. A pair whose ratio holds to 2 ppm/°C would give 0.34 × 2 ppm × 2.5 V ÷ 25 mV/A = 0.07 mA/°C. We did not choose such a part.

**Removing the divider has a price that the report's list leaves out.** On 3.3 V, gain 50 and 0.5 mΩ, the range is (3.3 − 0.2 − 1.65) ÷ 25 mV/A = 58 A. Simulated peaks reach 55.7 A. Gain 20 restores the range but raises noise to about 138 mA per reading. A 1 mΩ shunt doubles the heat, from 1.8 to 3.6 W at 60 A.

### Finding 4: sampling time

**The table is read correctly, but the conclusion depends on a setting we are free to change.**

- The H743 offers 1.5, 2.5, **8.5**, 16.5 and more clocks (RM0433, sampling time list).
- Our schedule gives 320 processor clocks per reading, which is 20 converter clocks at 30 MHz.
- With 8.5 clocks, one reading takes 8.5 + 6.5 = 15 clocks. That fits in 20.
- 8.5 clocks last 283 ns. Table 175 gives 239 ns for 470 Ω and 329 ns for 680 Ω. By straight line, 283 ns allows about **570 Ω**.
- A 0.66 divider of 570 Ω source resistance totals 570 ÷ (0.66 × 0.34) = 2,540 Ω. It draws 1.0 mA at 2.5 V, not 12 mA.
- **Cost:** data arrive (8.5 − 2.5) ÷ 2 = 3 converter clocks later. That is 100 ns, or 48 processor clocks. The chosen schedule has 676 spare in the middle case and 435 in the stretched case. The busy case already fails by 87 and would fail by about 135.

The table is also for a 1.6 V supply, as the report says. At 3.3 V the real limit is probably looser. No figure is published there.
*Check still needed:* the amplifier's output swing is specified only into 10 kΩ.

### Finding 5: noise

- Amplifier: 39 nV × √(1.1 MHz × π/2) = 51.3 µV, or 102.5 mA in 0.5 mΩ.
- Converter: 10 mA of noise and 14 mA of rounding. Total: √(102.5² + 10² + 14²) = 104 mA.
- Mean of 75: 12.0 mA. Torque current: × √(2/3) = 9.8 mA, or 0.012 N·m at the joint.
- That is 0.07% of the load. No decision depends on it.

### Finding 6: stopping time

- The sum repeats: 12.4 Ω × 6.8 nF × ln(5.25 ÷ 0.8) = 159 ns. With 50 and 20 ns it makes 229 ns.
- **The end point is too strict.** 0.8 V is where the transistor carries 18 mA. A fault current of tens of amperes stops growing much earlier, near the plateau. For a low-threshold part we take 1.8 V: 84 × ln(5.25 ÷ 1.8) = 90 ns. The total is then about 160 ns.
- Even if 230 ns were right, it stays inside the 249 ns budget.
- The difference from 196 ns is 34 ns. At the fastest modelled rise, 10.78 A/µs, that is **0.37 A** on a 72 A ceiling that we chose ourselves.
- Mention it in `RESISTOR.md`. Change nothing.

### Finding 7: gate supply

- The 92% sum repeats: 178 nC in 1.28 µs is 139 mA. The diode loses 1 + 0.039 × 3.6 = 1.14 V. 5.15 − 1.14 = 4.01 V.
- It leaves out the 0.7 Ω charging path that `GATES.md` uses. That costs 0.10 V more, so about 3.9 V before ripple.
- **Our joint does not go there.** The watching board trips at 10 rad/s, which is 150 rad/s at the motor. Back voltage: 5.31 × 150 ÷ 96 = 8.3 V. Winding loss: 56 A × 29 mΩ hot = 1.6 V. Duty: 0.5 + 9.9 ÷ 37.8 = **76%**.
- At 76% the refill current is 154 nC ÷ 3.95 µs = 39 mA. The upper supply stays above 5.15 − 1.0 − 0.07 = 4.08 V.
- 92% needs about 17 rad/s at the joint.
- **Correction:** a rail set to 5.32 V within ±3.3% meets both limits. That is a normal adjustable regulator, not a special part.

### Finding 8: supply tree

- **Converter.** The inlet cable holds 4.70 mJ. Into 480 µF at 42 V that raises the bus by 4.7 mJ ÷ (480 µF × 42 V) = 0.23 V. Behind the capacitors the 80 V part is comfortable. Beside the inlet switch it is not. A drawing settles it.
- **Reference.** 12 × 1.015 × 1.018 = 12.4 V is a worst case. It passes the 12 V working limit but not the 13 V damage limit. An 11 V rail costs nothing.
- **Clamp.** A clamp on the inlet sees microseconds. The capacitors are threatened by returned motion energy. Our load is about 4.4 kg at 0.4 m, so 0.70 kg·m². At 3 rad/s it holds 3.2 J. If the battery is cut and all of it returned, 480 µF would rise from 42 V to √(42² + 2 × 3.2 ÷ 480 µF) = 123 V. Friction and copper loss reduce this. No clamp diode of this size is the answer; a braking resistor is. The stop board already plans one.

### Finding 9: blind sensor

The 34 ms is typical, with no maximum (TMCS1133 p. 9). TI's own advice is to apply current only after that time. Order the start: sensor supply, wait, inlet, gates. A wait of 100 ms is about three times the typical figure. It is not a guarantee, so also check that the output sits near its mid-point.

This does not touch the first stop boards, which use a different trip chip.

### Finding 10: supply watcher

- 90 mA × 21.3 µs ÷ 0.5 V = 3.8 µF. At the nominal 30 mA it is 1.3 µF.
- 90 mA is already three times the expected load.
- **An ordinary failure is slow.** With 22 µF on the rail, 90 mA takes 122 µs to pull it down 0.5 V. A 20 µs watcher is quick enough.
- **A shorted rail is fast.** Then neither 3.8 µF nor a quick comparator helps unless a diode blocks the reverse path. `ISLAND.md` already says so: 0.1 Ω empties the store in 20 ns.
- **Change:** ask for a blocked store of about 10 µF nominal. The comparator is optional.
- For the stop boards, 20 to 40 µs is nothing beside a brake that needs 24 to 32 ms.

## What we did not check

- EPC's schematics and the picture in figure 8. We read the guide's text only: "400 mV max. bump", 50 A, 50 ns pause.
- The iCE40 supply order, the isolated gate supply and the contradictions table.
- Any web source. We used the saved data sheets and the project's pages.
- The gate sums use a constant capacitor and no wiring inductance. They show direction and rough size only.
