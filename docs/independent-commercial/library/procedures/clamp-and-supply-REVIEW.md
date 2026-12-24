# Safety review of the clamp and supply procedure

2026-12-23. Review of [clamp-and-supply.md](clamp-and-supply.md). Method: reading, maker's documents, drive source code and hand sums. **Nothing was run, built or measured.** Line numbers for moteus refer to the copy in `independent/commercial/vendor/moteus/`.

**Verdict: do not run it as written.** The order of the parts is sound: supply, clamp, then small energy steps. Most of the energy table is right. But one step can put more current through the drive than its peak rating, the first drive switch-on cannot work, and the check of the emergency stop cannot fail.

**The three to fix first**
1. C5: the maker's inertia script shorts the spinning motor. By hand that is about 135 A at 12 turns a second. The drive's peak is 120 A and the motor's is 80 A.
2. C6 and B5: the "prove the stop" checks give a pass whether the stop works or not.
3. C1: a 50 V capacitor is allowed on a bus that the page's own table takes to 58 and 70 V.

## Must fix

### 1. C5 shorts the motor at speed, then saves a changed setting

- **What the script does.** It pushes with rising torque, then calls `set_brake` (`utils/measure_inertia.py`). Brake mode shorts the three motor wires together (`docs/reference/configuration.md`, `servo.timeout_mode`, value 15). `servo.max_current_A` limits commanded current, not this short-circuit current.
- **How fast it goes.** It stops raising the torque once a push gains more than 4,000 × the measured speed noise. The noise is never taken below 0.003, so the end point is 12 turns/s **or more**. A noisy sensor raises it: noise of 0.006 gives 24 turns/s.
- **By hand.** Magnet strength = 0.083 ÷ (1.5 × 20 pole pairs) = 2.77 mWb. Winding: 27.1 mΩ and 9.9 µH. The drive's own resistance is left out, so real currents are somewhat lower.

| Speed when shorted | Voltage per phase | Winding impedance | Current, peak |
|---:|---:|---:|---:|
| 5 turns/s | 1.7 V | 28 mΩ | about 60 A |
| 12 turns/s | 4.2 V | 31 mΩ | **about 135 A** |
| 24 turns/s | 8.3 V | 40 mΩ | **about 205 A** |

- **Limits.** x1 peak output 120 A (`docs/reference/hardware.md`, line 20). Motor 80 A for 3 s ([ODrive table](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), read through a page summary).
- **The plate.** At 12 turns/s the short brakes with about 118 A × 0.083 = 10 N·m for a few milliseconds. The guard section plans for 2.5 N·m.
- **The script also will not start.** It demands a sensor filter of 400 Hz or more. Calibration as written in C4 sets 200 Hz (`moteus_tool.py`, `--cal-bw-hz` default 200).
- **It changes a setting and leaves it changed.** It sets `servo.max_current_desired_rate` to 10,000,000; the factory value is 10,000. C5 then says `conf write`, which saves it. The maker says a raised value weakens flux braking (`docs/troubleshooting/overvoltage-fault-34.md`). That is the second safety layer.

**Fix:** drop the script from this day. Use the estimate of 5.33 × 10⁻⁴ for the feedforward. Get J from a small known torque with a time limit, ending in a coast, under 8 turns/s (option `f` of `d pos`, with `t`; a proposal, not tried). If the script is kept, it needs a speed cap and a coast instead of `set_brake`, and the old current-rate value must be put back before `conf write`.

Confidence: high for the code reading, medium for the currents (hand sum, resistance and inductance from two sources).

### 2. C2 cannot bring the bus up

The limit is 0.1 A. The two 470 Ω bleed resistors alone draw 2 × 23.4 ÷ 470 = **0.10 A**. Nothing is left for the drive. The bus stalls below 23.4 V, or drops when the drive starts. The page then says "voltage sags: output off", so a good setup looks broken. A beginner may just turn the limit up without thinking.

**Fix:** 0.3 A for the first switch-on. The 3 mF on the page then fill in about 0.4 s, a little longer with the drive's own capacitors. State the steady current expected: 0.1 A for the bleeds plus the drive's idle current (**unverified**: we found no x1 figure).

### 3. C6 does not prove the emergency stop

- After the first test, the drive sits in its timeout state. It ignores new `d pos` commands until it gets `d stop` (`fw/bldc_servo_control.h`, `ISR_MaybeChangeMode`; also `configuration.md`, `servo.default_timeout_s`). So "send it again" does nothing, and a motor that stands still looks like a pass.
- With `d stop` added, the command still carries `t2`. The motor coasts after 2 s whatever S1 does.

**Fix:** `d stop`, then `d pos nan 3 0.3 a30 t10`. Open S1 at about 2 s. Pass: the drive lets go well before 10 s. Record the bus, because the capacitors keep the drive alive for a while.

### 4. B5 cannot fail

Output 2 is set to 28 V and D2 drops about half a volt. OUT can therefore never go much above 27.5 V, which is the pass limit. A clamp that is dead with S1 open still passes.

This matters because **opening S1 is the page's emergency action**, and the maker says nothing about the clamp with IN disconnected.

**Fix:** output 2 at 30 V, 0.3 A. Judge by channel 3: the clamp must keep pulsing for the whole 5 s. Fail: pulses stop, or OUT climbs towards 29.5 V. If it fails, the stop order must become `d stop` first, then S1.

### 5. C1 at 50 V is under-rated

The page's own dead-clamp column shows 58 V at D6 and 70 V at D7. The drive's over-voltage fault should end it earlier, but not at once. By hand: 32 V, plus at most 12.8 ms × 158 W = 2.0 J into 3 mF, gives √(32² + 2 × 2.0 ÷ 0.003) = **49 V**. That leaves 1 V on a 50 V capacitor. An over-stressed electrolytic can burst.

**Fix**
- C1 rated 80 V or more. 63 V covers only the case where the fault works.
- Set `servo.cooldown_cycles` to 64 for this test. [REGEN](../../topics/REGEN.md) found that this removes the 12.8 ms of extra braking after a fault. It costs nothing. Our simulation and code reading, not a measurement.

### 6. The 10 Ω fallback cannot run on these settings

It draws 24 ÷ 10 = 2.4 A. Output 1 is set to 1.0 A, so the bus would sit near 9 V, below the drive's 10 V minimum. With spin-up it needs about 3.5 A. The parts list asks for only 2 A per output.

**Fix:** either delete the fallback, or give it its own settings: a supply of 4 A or more, limit 3.5 A, D1 on a heatsink, and a warning that the resistor makes 58 W **all the time**, even with the motor still.

### 7. The clamp's temperature switches are not mentioned

The ODrive clamp has an over-temperature input for a PT1000 sensor and a switch marked "OTP EN". When it trips, the clamp **turns itself off** until it cools by 10 °C ([data sheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html), over-temperature section, read through a page summary). The sheet does not say what happens with the switch on and no sensor fitted, nor how it is shipped.

**Fix:** add a line before part B: no sensor, so "OTP EN" is off; write down all switch positions. Red light means the clamp is disabled: stop. Blue light means it is burning energy, a useful second witness beside channel 3.

## Should fix

1. **The go-on rule contradicts D1 and D2.** It asks for a visible clamp pulse at every step, but the table expects none at D1 and perhaps none at D2. A dead clamp gives 26.9 V at D2, under the 27.5 V limit. Say: D1 and D2 say nothing about the clamp; D3 is the first proof.
2. **"Parts A to D pass: yes" claims too much.** Part D tests peak power with at most 6.6 J a stop. [BENCHDAY](../../topics/BENCHDAY.md) line 47 gives up to 11 J for one stroke down. [Second look](../bench/SECOND-3.md) line 102 gives 54 J (light arm) or 115 J (heavy arm) over 2 s. That is 27 W and 57 W on average. B4 tests 24 W. For the heavy arm, `a320` checks power only. Add a B4 run at the arm's average power.
3. **Give D1 a second witness in A4.** The table judges only the supply's rise. A supply that can absorb current would hold 12.0 V even with D1 shorted. Add a row: C1 must reach about 20 V. If it stays near 12 V, D1 is shorted.
4. **The 5 A fuse protects nothing here.** The supply is limited to 1 A and the parts list allows a 2 A supply, so the fuse cannot blow. Say that the current limit is the real protection, or fit 2 A.
5. **No wire sizes are given.** The clamp resistor carries 13 A in pulses and the motor wires up to 30 A. State a size for each, and ask for strain relief. The drive's maker warns that a loose power connector alone can destroy it (`docs/guides/electrical-setup.md`).
6. **One loose wire between clamp and drive leaves the drive alone.** C1 and the clamp are then both missing in mid-stop. D3 cannot foresee that. Put C1 at the drive's end, use screwed or soldered joints, and pull-test them. `cooldown_cycles` = 64 helps here too.
7. **A loose minus wire can send motor current through the data cable.** The path is drive, USB adapter, computer earth, oscilloscope earth. Whether the adapter is isolated is unverified. Use a laptop on battery, and connect the drive's minus first and remove it last.
8. **"Nothing on the rotor" hides a needed part.** The x1's own sensor needs a magnet fixed to the rotor, centred, about 2 mm from the board (`docs/guides/mechanical-setup.md`). The page never mentions it or the bracket. A magnet that slips gives wrong torque direction, which is a way to a runaway. Add: check the glue and gap before closing the box.
9. **"It coasts" after S1 opens may be wrong.** At 25 turns/s the motor makes 15 V. If the clamp turns on as IN falls, that voltage feeds the 2 Ω resistor and brakes the motor. By hand under 8 A, so harmless, but it should not surprise anyone.
10. **Switch-off is hard to read.** It is 0.75 V, the difference of two channels near 24 V. One per cent on each is 0.24 V; together 0.34 V. The pass window is ± 0.35 V. Say that A1's probe corrections must be applied first. Without them a good clamp can fail and a bad one pass.
11. **Do not throw away short spikes.** The page says to believe only peaks longer than 20 µs. A real spike above 54 V can still harm the drive. At 100,000 readings a second, 20 µs is two points. Take one fast record at D3 and stop if any spike passes 45 V.
12. **A2 connects 2 Ω with the output set to 24 V.** If the current limit is wrong, a 4 A supply puts 32 W in the resistor. Set 2 V first.
13. **Limits leave gaps.** Energy ratio 1.05 to 1.2 has no verdict. The cold resistor has no pass band: use 1.9 to 2.1 Ω.
14. **D3 with real parts can pass 32 V.** C1 may measure 1.8 mF and still pass. Then a dead clamp gives √(23.4² + 2 × 0.59 ÷ 0.0026) = 31.7 V, and with J = 7.6 × 10⁻⁴ at 6.5 turns/s 32.2 V. The drive faults instead of showing a clean result. Work out the D3 speed from the measured C1.
15. **Say what to do about fire.** Hot resistor, no word on an extinguisher or on never leaving it powered alone.

## Wrong numbers

| Where | Page says | Should be | Why |
|---|---|---|---|
| Part B, clamp stuck on | 2 W or less in the resistor | up to 4.5 W in B4 | Both supplies add: (0.5 + 1.0)² × 2 |
| C2 | 0.1 A is enough | 0.3 A | The bleeds take 0.10 A |
| Guard | twist up to 2.5 N·m | about 10 N·m during C5 | Shorted windings, sum above |
| Parts | C1 "50 V or more" | 80 V or more | Own table: 58 and 70 V |
| Parts | supply 2 A each | 4 A, if the fallback stays | 2.4 A for 10 Ω, plus the drive |
| D table, dead clamp, D6 and D7 | 58 and 70 V | also state 49 V or less if the fault works | 12.8 ms of braking after 32 V |
| Settings, 24 W against 16 W | enough | thin | Bleeds take 2.3 W. Drive idle and friction are unknown. 1.5 A is safer |
| Clamp, 0.8 mF | counted on OUT | side unverified | The sheet does not say. On IN, OUT holds 2.2 mF: a dead clamp at D3 gives 33 V |

## Checked and found right

- Rotor energy, stop times, peak powers and dead-clamp voltages in the D table, recomputed with 3.0 mF.
- Clamp: 10 to 58 V, on at 2.35 V (2.50 V at most), off at 0.75 V (0.5 V at least), 800 µF. ODrive sheet, page summary.
- D1: 100 V, 10 A, at most 0.85 V at 5 A (Diodes DS44340 rev. 6-2, p. 1).
- HSA50: 50 W with heatsink, 20 W without (TE 1773035, 10/2011).
- EX354: withstands 40 V from outside and cannot absorb current (manual, PDF pp. 3, 9 and 10). **It does not cover the EX354RD that the page prices.** The page says so too.
- x1: 10 to 54 V. Typed `d pos` has no time limit without `t`. Factory `timeout_mode` is 12, flux margin 3 V.
- Pololu 3776: the page's warning matches the shop text.
- S1 closed before the supply comes on: agrees with the drive's maker and the clamp's maker.

## What this review does not cover

- The clamp's real reaction time, its behaviour with IN open, and its behaviour if one of its transistors shorts. No source found.
- The box: no source for panel thickness, as the page admits.
- Rotor strength and highest safe speed of the motor. Not published in the table we read.
- Whether the fixes work. Each changed step needs a second reading before anyone uses it.
