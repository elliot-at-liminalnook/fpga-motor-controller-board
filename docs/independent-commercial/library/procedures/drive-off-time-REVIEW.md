# Review of the drive-off time procedure: not ready to run

2026-12-23. Safety review of [drive-off-time.md](drive-off-time.md), on paper. Nothing was run or measured. Line numbers of the drive's source refer to the project copy in `independent/commercial/vendor/moteus`.

**Do not use it as written.** The basic plan is sound: resistors first, 12 V, a current limit, a diode, a cover. But three steps cannot work with the drive's delivered settings. The motor is spun before its voltage limits are set. And a recording taken after the 10 s limit can look like a perfect stop.

**The worst hazard is the calibration, not the stop test.** That is when the motor turns fast, before the limits go in.

## Must fix

### 1. Set the voltage limits before the first spin, not after

- **Problem:** step 21 calibrates. Step 22 then sets `servo.max_voltage 17` and `max_regen_power_W 0`. During calibration the x1 still has its delivered limit of 56 V.
- **Energy sum:** the diode stops energy going back to the supply, so it stays in 2.2 mF + 1.2 mF = 3.4 mF. This is the worst case, with no losses:

| Rotor speed | Rotor energy | Capacitors rise from 12 V to |
|---|---:|---:|
| 12 turns a second, the tool's target | ½ × 5.33e-4 × 75.4² = 1.5 J | √(144 + 2 × 1.5 ÷ 0.0034) = **32 V** |
| 1,200 rpm, the page's own worst case | 4.2 J | √(144 + 2 × 4.2 ÷ 0.0034) = **51 V** |

- **Why it matters:** 51 V is over the capacitor's 50 V and near the x1's 54 V. Pololu says that its current sensor is meant for use below 30 V. The real rise should be smaller, because the winding burns part of the energy.
- **Fix:** set and save `max_voltage 17`, `max_regen_power_W 0` and `timeout_mode 0` before calibration. Read them back. At 17 V the drive faults and lets go. The regeneration limit alone is not enough: we found it only in the position-control code, not in the calibration modes.
- *Source:* `fw/bldc_servo_structs.h` 518–526; `fw/bldc_servo_control.h` 1434–1456, 1786; `moteus_tool.py` 2966 (12 Hz); `docs/reference/hardware.md`; [Pololu 4045](https://www.pololu.com/product/4045). *Type:* code reading, maker's specification, hand sum. *Confidence:* high for the order and the limits, medium for the rise. Rotor inertia is our estimate.

### 2. The calibration asks for more power than the supply may give

- **Problem:** the tool aims for 7.5 W in the motor. The page's supply limit gives 12 V × 0.5 A = 6 W. The supply can sag, and the calibration can fail or be wrong. The page's own stop rule would also end the day.
- **Current:** √(7.5 ÷ (1.5 × 0.027)) = 13.6 A in the winding. The page never mentions this. It is 1.1 N·m by hand (13.6 × 0.083).
- **Fix:** use `--cal-motor-power 3`. By hand that is 8.6 A and 0.7 N·m, plus the drive's own use. Check on the day that the supply stays out of its limit. Whether 3 W gives a good calibration is unverified.
- *Source:* `moteus_tool.py` 1729–1732, 2126, 2963. *Type:* code reading. *Confidence:* high for 7.5 W, medium for the effect.

### 3. The delivered position limits stop three of the steps

- **Problem:** the drive arrives with `servopos.position_min -0.01` and `position_max 0.01`, in turns. A start outside that range is a fault. This check also applies to the `o` and `c` options.
- **Steps 5 and 9:** a bare c1 has no magnet, so its angle can be anything. A fault is likely, and step 6 then ends the test for the wrong reason.
- **Steps 23 to 25:** the same fault, unless the rotor happens to rest near zero.
- **Step 26:** the angle command is held at 0.01 turn. **The rotor will not turn, yet the current looks right.** The table would then report a "motor turning" result that never happened.
- **Fix:** set both limits to `nan` for this bench test only, and write them back afterwards. Or add `b1` to each command. Step 26 needs a mark on the rotor's face, drawn with a pen, and a note that it turned.
- *Source:* `bldc_servo_structs.h` 784–785; `bldc_servo_control.h` 556–561, 1728–1733; `bldc_servo_position.h` 814–820; `docs/protocol/diagnostic.md` (`b`). *Type:* code reading. *Confidence:* high.

### 4. A stop after the 10 s limit looks like a perfect stop

- **Problem:** if the switch is flipped after `t10` has run out, the output is already off. The recording shows no output after t = 0. That reads as an instant pass.
- **Second trap:** after a time-out the drive ignores new `d pos` commands until it gets `d stop`. Step 23 ends in a time-out, and step 24 does not send `d stop`. So step 24 gives no current.
- **Fix:** send `d stop` before every new command. Count a recording only if switching, or at least 2.5 A, is visible right up to t = 0. Flip within 5 s. Reject and log the rest.
- *Source:* `docs/protocol/diagnostic.md`, "d tmt"; `bldc_servo_control.h` 1755 (time-out mode returns), 1805–1809. *Type:* code reading. *Confidence:* high.

### 5. With resistors, "off" and "shorted" look the same

- **Problem:** the three resistors meet at a floating point. If the drive joined all three outputs to minus, both traces would also go flat. That state brakes a motor. It is not "off".
- **Fix:** add 10 kΩ from the joined point to drive plus, and 10 kΩ to drive minus. By hand: off reads about 6 V on every phase, joined to minus reads 0 V, joined to plus reads 12 V. The current is 0.6 mA.
- **Gain:** this also shows most of the hidden "off" time. The drive's own leakage may shift the 6 V. That is unverified, so record the level once with the drive stopped.
- *Type:* hand reasoning. *Confidence:* high for the ambiguity, medium for the fix.

### 6. Check the big capacitor's polarity

- **Problem:** the checklist covers the drive's plus and minus, but not the 2.2 mF capacitor. A capacitor of this size is normally polarised. Fitted backwards, it can heat, vent and burst. The 5 A fuse will not blow on a 0.5 A supply.
- **Fix:** add "capacitor stripe to minus, checked by a second look". Fit it inside the cover. Check the diode's direction too.
- *Type:* engineering judgement. *Confidence:* high. The page names no part, so there is no data sheet to cite.

## Should fix

7. **The supply switch does not stop the motor at once.** Between 12 V and the drive's 4 V fault level, 3.4 mF holds ½ × 0.0034 × (144 − 16) = 0.22 J. At 2 W that is about 0.1 s. Say so beside "the supply switch is the way out". (`bldc_servo_control.h` 1790. The 2 W is our guess.)
8. **Step 21 does not say how to mount the x1.** The drive must sit centred behind the motor's magnet, with about 2 mm of air (`docs/guides/mechanical-setup.md`). A loose drive gives a wrong angle, and the first position command can then run away. ODrive lists this motor [with an encoder magnet](https://odriverobotics.com/shop/m8325s) (seen in a search result, page not opened).
9. **State the jumpers for calibration:** stop wire tied to ground, ARM off, reset transistor connected to nothing. The health wire is quiet during calibration, so an armed box would reset the drive in the middle of it (`first.patch`, `kHealthy`).
10. **In stage 1, leave AUX1 D and E unconnected.** With the maker's program the x1 uses AUX1 as a serial port (`docs/reference/configuration.md` 497–500). The box needs only power, ground and pin 2.
11. **The programmer and the reset lead need the same plug.** Say which is fitted, and change it only with the supply off and the meter below 1 V. Whether the programmer feeds power into the drive is unverified.
12. **Ground has a second path.** The USB adapter may join the drive's minus to the computer's earth, and the scope clip joins it to mains earth. A clip on the wrong wire then has a hard short to earth, even with a floating supply. Fix: before power, measure from the clip to drive minus. Never move a clip with the supply on.
13. **The first switch-on will hit the 0.1 A limit.** The 470 Ω takes 26 mA, so 3.4 mF needs at least 3.4 mF × 12 V ÷ 0.074 A = 0.55 s to fill. "Off again if it hits the limit" stops every first try. Allow 2 s. Whether the x1 then starts on 0.1 A is unverified.
14. **Use a 10 W discharge resistor.** 1 W is enough at 12 V (0.31 W). At 32 V it burns 2.2 W, and at 51 V 5.5 W. Our [safety page](../bench/safety.md) already asks for 10 W.
15. **Name the diode's ratings:** at least 5 A and 60 V, our choice. The page gives none.
16. **Two names collide.** `c1` is a drive and also "1 A of fixed current". One wrong letter, `o` for `c`, turns a current into a voltage. Print the commands on a card and paste them. For the motor stage, remove every `o` line from the card.
17. **Put a small capacitor at each logic chip,** 0.1 µF from supply to ground, our choice. The parts list has none. A false trip beside a switching motor would spoil recordings.
18. **Watch phase C once.** With A and B both under 0.5 A, C can still carry almost 1.0 A. Move one sensor to C for 20 recordings, or call the limit "under 1 A in every phase".

## Wrong numbers

| Where | Page says | Should be | Why |
|---|---|---|---|
| Headline, reset | about 0.03 ms | **0.03 to 0.08 ms** | Its own table: 28–77 µs |
| Pass limit, reset, motor | ≤ 100 µs | **≤ 96 µs** | The page also calls 96–104 µs "cannot tell" |
| Pass limit, reset, resistors | ≤ 100 µs | **≤ 89 µs on c1, ≤ 79 µs on x1** | Readings can be 11 or 21 µs too short. Fix 5 may remove this |
| 3 V on the winding | 111 A, from 0.027 Ω | **Say which resistance.** 125 A with the page's own 24 mΩ | 0.0271 Ω appears in our bench pages, 24 mΩ in PARTS |
| The same line | a steady 111 A | **A short, hard kick** | 1.5 × 111² × 0.027 = 499 W. The 0.24 J in the capacitors lasts about 0.5 ms. Still forbidden |
| Energy if everything goes wrong | 4.2 J in the rotor | **Add: up to 51 V on the capacitors** | Item 1 |

## Checked and found right

- Timer pins, 100–110 µs at 10 kΩ and 10 nF, and 340–420 µs after scaling (TI SCES586E pp. 3 and 7).
- The health filter works at the c1's 15 kHz. By hand the filtered wave swings from 0.6 to 2.7 V. The buffer needs under 0.89 V and over 1.92 V (TI SN74LVC1G17, 3 V row).
- Reset pin: low below 0.3 × supply, pull-up 25–55 kΩ (ST DS12288 p. 133).
- Sensor: ±20 A, 100 mV per ampere, 4 µs typical with no maximum (Allegro ACS724).
- AUX1 D is stop, E is health, fault 66, and the stop wire has a pull-up in `first.patch`.
- Current decay 5.6 µs, discharge 4 s, 0.2 mJ in the windings, 1.35 W in the resistors, 1,200 rpm, and the 3 in 100 and 14 in 100 statistics.

## Not checked

- The BSS138 data sheet: no copy in the project folders we searched.
- Prices, and the 15 and 61 µs simulation behind the reset row.
- Whether an x1 draws under 0.1 A when idle at 12 V.
- The maker's CAD drawings for connector positions.

## Before anyone runs it

Fix items 1 to 6, then have a second person read the new steps against the drive's source. The page's rule stands: the motor stage is not for someone working alone.
