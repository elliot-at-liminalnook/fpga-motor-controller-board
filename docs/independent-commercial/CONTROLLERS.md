# Which motor controller is good enough? Real vendor code against Revision E

**Answer: nothing here calls for a custom control algorithm. Whether custom current *sensing* is worth building is still open, mainly for fast, low-inductance motors.** With the same simulated electronics and one reading per cycle, Revision E's first current law is no more accurate than moteus or VESC code, at small or large current. Its newer law was not tested that way.

**We withdraw our earlier claim that "reading 250 ns later" cuts bought drives' turning error from 120-142 mA to 1-14 mA.** It rested on an amplifier delay that we made up, and it ignored that real boards already read late. Our better estimates on the hardest motor, M83, put the stock error at about 100 mA for moteus, 300 mA for ODrive and 620 mA for VESC 6. Even the sign could be wrong, because a shunt's own inductance is unknown. **Measure it before planning around it.**

**Two inputs to the tables below were too kind to bought drives.** VESC was given too short a calculation delay, and moteus n1 and x1 too little noise. We reran the affected cases. VESC still passes every dynamic limit, with less margin. **moteus n1 and x1 can fail the wander limit at the noise their own maker shows.** See "Two corrections" below.

**There is still a promising firmware fix, but it is not a fixed number.** A coasting test that needs only the motor's encoder found a good delay for each simulated board. On M83 it cut typical error to 5-19 mA at small current. At 12 A, moteus n1 and x1 stayed under 30 mA even at twice the speed. VESC 6 and ODrive were still 80-90 mA wrong, and 90-340 mA at twice the speed.

**On an ordinary motor the gap is small.** On mj5208 at 96 rad/s, moteus is 13-15 mA wrong while turning and passes Revision E's own limit for that on all 12 units. At twice the speed it is 25-30 mA wrong, and every bought drive misses the 20 mA limit. **On the low-inductance motor M83 no bought drive meets the turning limit without changes.** The moteus boards turn with the smallest error, about 100 mA against 300 for ODrive and 620 for VESC 6. But at the maker's own noise x1 misses our wander limit on all 12 units, and n1 passes on 11, or 6 near zero current. *Corrected on 2026-12-23:* this used to call n1 and x1 "the safer choice". VESC 6 needs its reading instant fixed first.

Everything here is **vendor or project code executed on our simulated motor and board**. No hardware was measured, and Revision E has no board at all.

## Words used

- **Error**: true average current minus requested current, over 100 ms. All currents are peak phase amperes.
- **Wander**: slow variation of the true current between 10 and 100 Hz, RMS. A hand feels this band.
- **Response**: the frequency at which the current still follows 71% of a small wiggle. **Margin**: distance from ringing; 45 degrees or more is comfortable.
- **Lag**: how late the amplifier, its filter and the gate driver answer. **Shunt lead**: a shunt resistor is also a tiny coil, which makes a changing current look newer than it is. It works against lag.
- **Dead time**: the short gap when both switches of a motor lead are off. **Code**: the smallest step of the current reading.
- **Limits** come from Revision E's `EVALUATION.md` at `b4a9646`. Motor P: error 2 mA + 0.5%, wander 1 mA. Other motors: 20 mA + 0.5%, wander 10 mA. All: response at least 1 kHz, margin at least 45 degrees, overshoot at most 15%.

The simulated motors are P (small, 5 A), mj5208 (30 A), and H and M83 (60 A, very low inductance). "Turning" is 96 rad/s and "fast" is 192 rad/s, or 20 and 40 rad/s on P.

## Turning error depends on when the current is read

While a motor turns, its current ramps even when no lead is switched. On M83 at 96 rad/s the ramp is 5.3 V / 9.9 uH = 0.54 A/us. **Every 100 ns between the ideal and the real reading instant costs about 54 mA.**

Our first version assumed that every bought board reads exactly at the centre of the switching cycle, with the same 250 ns lag. Both were wrong, and our "250 ns" cure was the same invented number. These are better estimates, from vendor source, chip manuals and board drawings. **They are not measurements.**

<!-- table instants -->
| Board | Amplifier gain | Reading taken after the PWM centre (us): least / likely / most | Lag of driver, amplifier and filter (us) | Reading too old by (us) | Extra delay the coast test found (us) |
|---|---|---|---|---|---|
| moteus c1 | 40 | 0.17 / 0.23 / 0.35 | 0.43 / 0.43 / 0.81 | 0.08 / 0.20 / 0.64 | 0.14 to 0.14 |
| moteus n1 | 40 | 0.17 / 0.23 / 0.35 | 0.43 / 0.43 / 0.81 | 0.08 / 0.20 / 0.64 | 0.19 to 0.19 |
| moteus x1 | 40 | 0.17 / 0.23 / 0.35 | 0.43 / 0.43 / 0.81 | 0.08 / 0.20 / 0.64 | 0.19 to 0.19 |
| VESC 6 | 20 | 0.37 / 0.43 / 0.44 | 1.15 / 1.68 / 1.68 | 0.71 / 1.25 / 1.31 | 1.19 to 1.19 |
| VESC EDU | 50 | 0.37 / 0.43 / 0.44 | 0.44 / 0.79 / 1.60 | -0.00 / 0.36 / 1.23 | 0.27 to 0.30 |
| ODrive 0.5.6 | 80 | 0.14 / 0.30 / 0.31 | 0.61 / 0.88 / 0.88 | 0.30 / 0.58 / 0.74 | 0.60 to 0.60 |
| SimpleFOC, G431 | 9 | 0.38 / 0.42 / 0.47 | 0.22 / 0.22 / 0.32 | -0.25 / -0.20 / -0.06 | not run |
<!-- end -->

The VESC 6 figure comes mostly from a 1 kohm, 1 nF filter on the MK5 drawing. Its older 6.4 drawing has 100 ohm, 4.7 nF. We compiled the MK6 settings, whose drawing is not published. The EDU's amplifier is unknown. SimpleFOC on the G431 board reads one motor lead 1.41 us after the other two.

M83, 96 rad/s, 50 mA, error in mA. The sign shows the direction. Worst of two development units:

<!-- table clock -->
| Controller | Least lag | Likely lag | Most lag | Likely, shunt lead 0.35 us | Likely, shunt lead 1 us | Likely, reading moved | lead 0.35 us, moved | lead 1 us, moved |
|---|---|---|---|---|---|---|---|---|
| moteus c1 | -28 | -93 | -328 | +97 | +448 | -17 | +97 | +448 |
| moteus n1 | -40 | -105 | -340 | +83 | +434 | -4 | +83 | +434 |
| moteus x1 | -48 | -112 | -348 | +77 | +428 | -11 | +77 | +428 |
| VESC 6 | -381 | -624 | -653 | -448 | -120 | -14 | -12 | -7 |
| ODrive 0.5.6 | -152 | -299 | -381 | -112 | +236 | +19 | +19 | +236 |
| Revision E, b4a9646 | -0 | -0 | -1 | +0 | +1 | - | - | - |
| Revision E, e77d0b5 | +0 | +0 | -0 | +0 | +1 | - | - | - |
<!-- end -->

**What this shows.**
- **We do not know the size, or even the sign, of a real board's error.** Revision E's own studies use 0.35 to 1.6 us of shunt lead (`docs/rev-e/CLOSED.md` at `b4a9646`). With 0.35 us and the likely lag, stock moteus reads too *late*, and waiting longer makes it worse.
- **Revision E does not care.** It averages 25 readings over each whole switching cycle, so the ramp cancels. A fixed delay is not equal to that. This is a real advantage of its sampling hardware, and our first report understated it.
- **Dead time moves the target under load.** It delays one edge of each pulse, so the pulse centre moves by half the dead time. On VESC 6 that is 178 ns, or about 96 mA by hand and 92 mA on the bench. One fixed delay cannot suit both light and heavy current.

**Finding the delay without a current probe.** Spin the motor up and let it coast twice: once switched off, once with the drive asked for zero current. If the reading instant is wrong, the drive brakes or pushes. Change the delay until both coasts slow down alike. Only the motor's encoder is needed. In simulation it came within 90 ns of the delay we had built in, on every board where waiting could help, without being told that delay. On M83, 60 ns is still about 30 mA. It failed where the shunt lead exceeds the lag, because the reading must then come *earlier*. Add real-world cogging and iron losses before trusting it.

moteus can shift its reading in 47 ns steps (`LPTIM1->CMP`, `fw/bldc_servo.cc:708-711`). VESC has a compile-time constant (`MCPWM_FOC_CURRENT_SAMP_OFFSET`, `motor/mcpwm_foc.h:160`). We changed neither in real firmware.

## How much the cheap changes recover

M83, 2 codes of noise, board 35 K warmer than when it was started, four fresh confirmation units, likely lag and no shunt lead. "After" combines the coast-test delay, eight readings averaged, a zero retaken warm, an encoder table and dead-time correction. Typical error in mA:

<!-- table load M83 -->
| Controller | 96 rad/s, 50 mA | 96 rad/s, 12 A | 192 rad/s, 50 mA | 192 rad/s, 12 A | Units inside the limit after, 96 rad/s | same, 192 rad/s |
|---|---|---|---|---|---|---|
| moteus c1 | 94 to 18 | 114 to 30 | 189 to 39 | 1400 to 1189 | 4 of 4 | 0 of 4 |
| moteus n1 | 107 to 4.6 | 112 to 1.7 | 209 to 7.9 | 234 to 22 | 4 of 4 | 4 of 4 |
| moteus x1 | 113 to 11 | 114 to 2.7 | 222 to 22 | 237 to 26 | 4 of 4 | 1 of 4 |
| VESC 6 | 624 to 12 | 730 to 82 | 1261 to 14 | 1386 to 94 | 2 of 4 | 0 of 4 |
| ODrive 0.5.6 | 300 to 19 | 438 to 92 | 637 to 10.0 | 986 to 335 | 0 of 4 | 0 of 4 |
| Revision E, b4a9646 | 0.4 to 0.2 | 7.8 to 12 | 1.7 to 0.2 | 6.5 to 11 | 4 of 4 | 4 of 4 |
<!-- end -->

- **On moteus the change largely closes the gap at 96 rad/s.** All 12 board-and-unit pairs then meet the limit at both currents. At 192 rad/s only n1 does so on every unit. c1 is more than 1 A short there because of its firmware power limit.
- **On VESC 6 and ODrive it does not, under load.** Dead time explains the VESC 6 remainder and about half of ODrive's ([causes.json](../../independent/commercial/studies/faceoff/results/causes.json)).
- **This table assumes no shunt lead.** With 0.35 us of lead, moteus gains nothing from waiting.

One change at a time, on M83, typical mA before and after the change that targets each miss:

<!-- table fix M83 -->
| Controller | Error, still: zero retaken warm | Error, turning: reading moved | Wander, still: average 8 | Wander, turning: encoder table | No-load response (Hz): dead-time correction | All changes: errors still / turning, wander still / turning |
|---|---|---|---|---|---|---|
| moteus c1 | 22 to 17 | 94 to 19 | 1.4 to 0.6 | 5.2 to 1.8 | 892 to 1138 | 21 / 18 / 0.5 / 1.4 |
| moteus n1 | 30 to 12 | 107 to 6.0 | 5.5 to 1.8 | 7.0 to 4.4 | 1092 to 1199 | 21 / 4.6 / 1.9 / 2.1 |
| moteus x1 | 30 to 12 | 113 to 12 | 5.3 to 1.9 | 7.1 to 4.6 | 1145 to 1205 | 20 / 11 / 1.9 / 2.2 |
| VESC 6 | 73 to 38 | 624 to 14 | 9.3 to 3.4 | 11 to 11 | 116 to 3542 | 38 / 12 / 3.9 / 4.1 |
| ODrive 0.5.6 | 31 to 25 | 300 to 19 | 5.7 to 2.8 | 14 to 6.4 | 112 to 701 | 25 / 19 / 2.7 / 3.8 |
| Revision E, b4a9646 | 30 to 0.6 | 0.4, no change needed | 0.6, no change needed | 4.0 to 1.3 | 57 to 4800 | 0.6 / 0.2 / 0.7 / 1.1 |
| Revision E, e77d0b5 | 30 to 0.9 | 0.7, no change needed | 1.0, no change needed | 2.5, no change needed | 1157, built in | - / - / - / - |
<!-- end -->

- **A warm zero matters to everyone**, Revision E included. Stopping briefly to measure zero again fixes it.
- **Dead-time correction** restores response near zero current on VESC and ODrive.
- **Uneven gate delays are now the largest error at rest on M83**, 20 to 40 mA. Leads that switch 8 ns apart leave a small step of current that one reading per cycle misses. Averaging a whole cycle, as Revision E does, removes it. We assumed the 8 ns.
- **moteus keeps its zero as a whole code.** Keeping a fraction cut planted errors of 27 to 54 mA to about 2 mA, but it needs the warm zero as well.

These changes ran in [our wrapper](../../independent/commercial/studies/faceoff/layer.c), outside the vendor code. They were not fitted into any vendor's timing or run on a real processor. Eight readings take 1.75 us more of the switching cycle.

## The main comparison: each controller on its own board

Motor mj5208, the only larger motor that every board can run. Best settings, 50 mA, likely lag, no shunt lead. **Noise is 0.6 code for every board, which is our guess and the kind case** (the maker's n1 plots show 1.8 to 4.7, and the c1 has no figure), and the two VESC rows use too short a delay. Both are corrected further down. Twelve fresh confirmation units, four for response and steps. Errors are the worst unit; other columns are the middle unit, except margin (lowest) and overshoot (highest).

<!-- table main -->
| Controller | Worst mean error, still (mA) | same, turning | same, fast | Wander, still (mA RMS) | same, turning | Small steps passed | Response, loaded (Hz) | Response, no load (Hz) | Margin (deg) | Overshoot (%) | Settle (ms) | First reaction (us) | Low-inductance motor M83: worst mean error, turning (mA) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| moteus c1 | 8.0 | 13 | 25 | 0.5 | 1.3 | 4/4 | 2092 | 1897 | 62 | 5 | 1.3 | 87 | 97 |
| moteus n1 | 21 | 13 | 26 | 2.1 | 4.3 | 4/4 | 1392 | 1356 | 78 | 6 | 1.8 | 79 | 109 |
| moteus x1 | 20 | 15 | 30 | 1.9 | 4.1 | 4/4 | 1678 | 1664 | 72 | 5 | 1.5 | 87 | 115 |
| VESC 6 | 5.5 | 81 | 149 | 3.3 | 3.6 | 4/4 | 2299 | 160 | 72 | 0 | 1.5 | 60 | 630 |
| VESC EDU | 3.8 | 22 | 47 | 1.4 | 1.8 | 4/4 | 2304 | 1731 | 72 | 0 | 0.5 | 60 | n/a |
| ODrive 0.5.6 | 4.1 | 26 | 45 | 4.1 | 4.8 | 4/4 | 1100 | 150 | 51 | 1 | 1.3 | 352 | 306 |
| SimpleFOC, G431 | 44 | 39 | 80 | 1.4 | 2.3 | 1/4 | 1576 | 42 | 47 | 0 | 2.2 | 217 | n/a |
| Revision E, b4a9646 | 0.5 | 0.2 | 0.2 | 0.2 | 0.7 | 4/4 | 3188 | 84 | 57 | 0 | 2.0 | 114 | 1.0 |
| Revision E, e77d0b5 | 0.5 | 0.2 | 0.2 | 0.3 | 0.4 | 4/4 | 1972 | 1411 | 53 | 5 | 0.6 | 77 | 0.5 |
<!-- end -->

"First reaction" is the delay until the controller's voltage answers a sudden 0.5 V push.

Units inside the limit for *error still / turning / fast / wander*, then units meeting all dynamic limits. Both small and 20% current must pass.

<!-- table pass -->
| Controller | P | H | M83 | mj5208 |
|---|---|---|---|---|
| moteus c1 | 10/12/12/0 of 12, 4 of 4 | 12/0/0/12 of 12, 4 of 4 | 10/0/0/12 of 12, 4 of 4 | 12/12/0/12 of 12, 4 of 4 |
| moteus n1 | 1/11/12/0 of 12, 4 of 4 | 11/0/0/6 of 12, 4 of 4 | 9/0/0/12 of 12, 4 of 4 | 11/12/0/12 of 12, 4 of 4 |
| moteus x1 | 1/12/12/0 of 12, 4 of 4 | 11/0/0/5 of 12, 4 of 4 | 9/0/0/12 of 12, 4 of 4 | 11/12/0/12 of 12, 4 of 4 |
| VESC 6 | 12/12/12/0 of 12, 4 of 4 | 12/0/0/11 of 12, 4 of 4 | 4/0/0/12 of 12, 4 of 4 | 12/0/0/12 of 12, 4 of 4 |
| VESC EDU | 12/12/12/0 of 12, 4 of 4 | n/a | n/a | 12/0/0/12 of 12, 4 of 4 |
| ODrive 0.5.6 | 12/12/12/0 of 12, 4 of 4 | 12/0/0/4 of 12, 4 of 4 | 8/0/0/0 of 12, 4 of 4 | 12/0/0/12 of 12, 4 of 4 |
| SimpleFOC, G431 | 12/12/12/0 of 12, 4 of 4 | n/a | n/a | 8/0/0/12 of 12, 4 of 4 |
| Revision E, b4a9646 | 12/12/12/0 of 12, 4 of 4 | 12/12/12/9 of 12, 4 of 4 | 12/12/12/11 of 12, 4 of 4 | 12/12/12/12 of 12, 4 of 4 |
| Revision E, e77d0b5 | 12/12/12/0 of 12, 4 of 4 | 12/12/12/12 of 12, 4 of 4 | 12/12/12/12 of 12, 4 of 4 | 12/12/12/12 of 12, 4 of 4 |
<!-- end -->

- **Nobody passes wander on motor P**, Revision E included. At 1 A the cause is small mismatch and curvature in the current reading, which no controller can see. Calibration could remove it.
- **Every bought drive misses the turning limit on H and M83.** Revision E meets it on all units.
- SimpleFOC's 44 mA at rest is a loop that had not settled, because of 800 ns of dead time. Its turning error comes from reading one lead late.

### Two corrections to these tables

**VESC's calculation delay.** Its maker states about 25 µs per calculation. At 30 kHz a new voltage can load 16.7 or 33.3 µs after the reading, so it must be 33.3. The tables here used 16.7. Same units, rerun:

| | Response, loaded | Margin | First reaction | Dynamic limits met |
|---|---:|---:|---:|---:|
| VESC 6 on mj5208 | 2,299 to 3,234 Hz | 72 to 63° | 60 to 77 µs | 4 of 4, unchanged |
| VESC 6 on M83 | 2,350 to 3,293 Hz | 72 to 62° | 60 to 77 µs | 4 of 4, unchanged |
| VESC EDU on mj5208 | 2,304 to 3,238 Hz | 72 to 62° | 60 to 77 µs | 4 of 4, unchanged |

Errors and wander hardly move. The higher response is not an improvement: extra delay lifts the reply to fast wiggles, and the lost margin is its price. The settings were not chosen again for the longer delay. The matched comparison below runs at 20 kHz, where 25 µs only just fits.

**moteus noise.** The maker's plots show 2.06 codes on one n1, and 2.93 near zero current. Its forum figure for x1 is 0.36 A, or 4.5 codes. Those are at amplifier gain 20. Our tables use gain 40, where nobody has published a figure, so we ran two bounds: the same number of codes, and the same current (twice the codes). Units inside the wander limit, of 12:

| | 0.6 code, as in the tables | Maker's codes | Same current |
|---|---:|---:|---:|
| n1 on mj5208 | 12 | 9, or 5 near zero current | 0 |
| n1 on M83 | 12 | 11, or 6 near zero current | 0 |
| x1 on mj5208 | 12 | 0 | 0 |
| x1 on M83 | 12 | 0 | 0 |

50 mA steps on mj5208 still pass on all six units tried. For 5 mA steps on motor P, n1 falls from 6 of 6 to 6, 3, 2 or 0, depending on the case, and x1 to 2 or 0. [Drive evidence](EVIDENCE-DRIVES.md) reports 1 of 24 for the n1. It used amplifier gain 20, where one code is 81 mA. These rows use gain 40, where one code is 40 mA. The worst mean error at rest grows by at most 6 mA at the maker's codes. No maker publishes a figure for c1, VESC or G431, so their wander results still rest on the guess. All of this is vendor code executed on our simulation, stored in [recheck.json](../../independent/commercial/studies/ripple/recheck.json).

**Settings matter.** As we set them from the makers' defaults, moteus, VESC and ODrive respond at 160 to 670 Hz on mj5208 under load. The best settings reach 1,100 to 2,300 Hz with margins of 51 degrees or more. VESC also needs `cc_min_current` = 0: as shipped it did not move at all for 5 mA. The settings are in [picks.json](../../independent/commercial/studies/faceoff/results/picks.json).

**The finer moteus reading costs voltage.** Amplifier gain 40 instead of 20 makes the firmware wait longer before it reads. By its formula (`fw/bldc_servo_control.h:171-173`) the usable share of the supply falls from 0.88 (gain 20, 20 kHz) or 0.82 (gain 20, 30 kHz) to 0.70 (gain 40, 30 kHz). That is about 20% less top speed than the n1 default. We repeated the choice with gain-dependent lag on three selection units, and gain 40 still ranked first on all four motors. The ranking does not count voltage. Use gain 20 where top speed matters.

## Matched electronics: does the custom algorithm matter?

Every controller gets the same sensor (80.6 mA per code, 0.6 code noise), 200 ns of dead time, the same transistors, one reading per cycle at the same instant, and a request for about 1 kHz. Only the control code differs. Two things could not be matched: ODrive's loop runs at 8 kHz, and SimpleFOC switches at 25 kHz instead of 20. "Revision E law" is its **first** version. The newer law needs its many readings and **was never tested this way**.

M83 at 50 mA:

<!-- table matched M83 -->
| Control code | Typical error, still (mA) | turning | Wander, still | turning | Error, still, minus Revision E (mA) [95%] | Wander, turning, minus Revision E (mA) [95%] | Response, loaded (Hz) | no load | Margin (deg) |
|---|---|---|---|---|---|---|---|---|---|
| moteus | 16 | 104 | 4.0 | 8.3 | +3.3 [-4.6, +12.4] | +1.0 [+0.4, +1.6] | 1151 | 351 | 72 |
| moteus, angle not late | 16 | 104 | 4.0 | 8.0 | +3.3 [-4.6, +12.4] | +0.9 [+0.5, +1.3] | 1151 | 351 | 72 |
| VESC | 16 | 112 | 4.2 | 5.4 | +0.4 [-0.4, +1.2] | -2.2 [-2.8, -1.8] | 1594 | 219 | 72 |
| SimpleFOC | 17 | 102 | 3.7 | 13 | +0.1 [-0.7, +0.9] | +5.9 [+5.3, +6.7] | 2097 | 208 | 51 |
| ODrive | 15 | 125 | 7.6 | 16 | +0.2 [-1.0, +1.3] | +9.2 [+7.8, +10.7] | 1046 | 124 | 49 |
| Revision E law | 16 | 104 | 4.2 | 7.3 | - | - | 1596 | 225 | 72 |
<!-- end -->

M83 at 12 A:

<!-- table matched load -->
| Control code, 12 A | Typical error, still (mA) | minus Revision E [95%] | turning | minus Revision E [95%] | fast | minus Revision E [95%] |
|---|---|---|---|---|---|---|
| moteus | 25 | +4 [-6, +13] | 147 | -0 [-1, +1] | 298 | -1 [-2, +0] |
| moteus, angle not late | 25 | +4 [-6, +13] | 199 | +53 [+47, +58] | 520 | +215 [+201, +227] |
| VESC | 21 | +1 [-4, +6] | 151 | +4 [+4, +5] | 297 | -1 [-2, +0] |
| SimpleFOC | 27 | -0 [-1, +1] | 155 | +9 [+7, +10] | 209 | -88 [-90, -86] |
| ODrive | 30 | +11 [-6, +29] | 205 | +53 [+48, +58] | 587 | +287 [+284, +290] |
| Revision E law | 27 | - | 147 | - | 297 | - |
<!-- end -->

- **Revision E's first law is no more accurate than moteus or VESC code**, at small or large current.
- **moteus looked 46 to 53 mA worse at 12 A, and that was our mistake.** Its usual encoder, the AS5047P, answers each request with the angle from the *previous* request (datasheet, figure 15). The firmware therefore turns its angle one update ahead (`fw/motor_position.h:1359`). We had fed it a fresh angle. By hand that costs 12 A x 0.096² / 2 = 55 mA.
- **ODrive code is worse under load**, by about 50 mA turning and 290 mA fast. Its slow loop is the likely reason; we did not prove it.
- **SimpleFOC is mixed**: 9 mA worse turning, 88 mA better fast, with more wander.
- **All of them are 100 mA wrong while turning**, because all read once per cycle through the same assumed lag.

## Real noise decides which small motors a board can drive

Real converter noise is mostly unmeasured. This table gives the noise at which wander at a **held shaft** crosses its limit, in RMS codes and in milliamperes per phase. "Averaged" means eight readings per cycle.

<!-- table noise -->
| Controller | P | P, averaged | M83 | M83, averaged | mj5208 | mj5208, averaged |
|---|---|---|---|---|---|---|
| moteus c1 | 1.3 (13 mA) | 4.7 (47 mA) | >9 (>91 mA) | >9 (>91 mA) | >9 (>91 mA) | >9 (>91 mA) |
| moteus n1 | <0.25 (<10 mA) | 0.8 (32 mA) | 3.3 (133 mA) | >9 (>363 mA) | 3.0 (121 mA) | >9 (>363 mA) |
| moteus x1 | 0.3 (12 mA) | 1.1 (44 mA) | 3.3 (133 mA) | >9 (>363 mA) | 3.1 (125 mA) | >9 (>363 mA) |
| VESC 6 | <0.25 (<20 mA) | <0.25 (<20 mA) | 2.4 (193 mA) | 6.7 (540 mA) | 1.6 (129 mA) | 5.8 (467 mA) |
| VESC EDU | 0.3 (10 mA) | 0.6 (19 mA) | n/a | n/a | 3.9 (126 mA) | >9 (>290 mA) |
| ODrive 0.5.6 | <0.25 (<5 mA) | 0.6 (12 mA) | 3.5 (70 mA) | >9 (>181 mA) | 1.4 (56 mA) | 7.2 (145 mA) |
| SimpleFOC, G431 | 0.3 (9 mA) | 0.3 (9 mA) | n/a | n/a | 6.8 (200 mA) | >9 (>264 mA) |
| Revision E, b4a9646 | >9 (>44 mA) | built in | >9 (>439 mA) | built in | >9 (>439 mA) | built in |
| Revision E, e77d0b5 | >9 (>44 mA) | built in | >9 (>439 mA) | built in | >9 (>439 mA) | built in |
<!-- end -->

Small steps are easier. On M83, every board passes 50 mA steps from 0.25 to 9 codes of noise. On mj5208 only SimpleFOC fails them. For 5 mA steps on P, only c1 and Revision E pass everywhere. The other boards need noise of 2 codes or less, VESC 6 of 1 or less, and n1 and x1 also need at least 0.5.

**Placing real boards** ([EVIDENCE-DRIVES.md](EVIDENCE-DRIVES.md)): the maker measured moteus n1 at 150 to 170 mA, and 340 to 380 mA on one channel. That is above the crossing, so expect a miss as shipped and a pass with averaging. moteus x1 shows 360 mA, about the edge even with averaging. ODrive v3 is 50 to 100 mA by a forum remark, without data. For c1, VESC and G431 there is no usable figure. **A minute of raw readings at zero current would settle it.**

## What the misses mean at a joint

Torque = current miss x torque constant x gear ratio, in mN·m at the output. Friction is from published gear measurements or stated estimates ([joints.json](../../independent/commercial/bench/joints.json)). Ranges run from the best to the worst bought drive that can run that motor.

<!-- table joints -->
| Joint | Bought drives: worst error, still (mN.m) | turning | 35 K warmer | wander | after all cheap changes | Revision E, e77d0b5: worst cold / 35 K warmer | Friction, unloaded / working |
|---|---|---|---|---|---|---|---|
| direct-drive arm or gimbal, P | 0.0 to 0.3 | 0.0 to 0.0 | 0.3 to 2.8 | 0.0 to 0.1 | 0.0 to 0.0 | 0.0 / 0.2 | 0.0 / 0.0 |
| cable-drive arm, M83 | 17.7 to 20.9 | 48.5 to 314 | 13.5 to 66.6 | 0.2 to 1.3 | 10.9 to 20.6 | 0.4 / 55.4 | 0.0 / 20.0 |
| planetary leg or arm, M83 | 26.6 to 31.4 | 72.8 to 471 | 20.2 to 100 | 0.4 to 2.0 | 16.4 to 30.9 | 0.6 / 83.1 | 406 / 1371 |
| planetary leg or arm, mj5208 | 0.9 to 10.9 | 3.2 to 19.8 | 2.4 to 34.5 | 0.1 to 1.0 | 0.6 to 9.7 | 0.1 / 20.9 | 406 / 695 |
| tendon finger, P | 0.1 to 3.4 | 0.1 to 0.5 | 2.7 to 28.3 | 0.1 to 0.7 | 0.0 to 0.5 | 0.0 / 1.7 | 2.9 / 6.7 |
| geared servo joint, P | 4.0 to 92.3 | 2.1 to 12.6 | 73.2 to 772 | 2.4 to 17.7 | 0.8 to 13.3 | 0.2 / 46.4 | 175 / 1675 |
| strain-wave arm, mj5208 | 10.4 to 121 | 35.7 to 220 | 26.3 to 383 | 1.3 to 11.2 | 6.4 to 108 | 1.3 / 232 | 4250 / 7250 |
<!-- end -->

- **Planetary leg with M83:** friction is 406 mN·m or more. moteus misses by 73 to 86 mN·m while turning. **VESC 6 misses by about 470, more than the friction.** Our first report said that no bought drive did.
- **Cable drive with M83:** almost no friction hides the error, so moteus's 49 to 57 mN·m would be exposed. That is about 1% of a 5 N·m load.
- **272:1 servo gear or tendon finger with P:** the warm zero matters most. A warm VESC 6 is far too coarse for a 5 A motor. After the changes, bought drives fall to 13 and 0.5 mN·m.
- **Revision E drifts too.** 35 K warmer on M83, it misses by 83 mN·m at the planetary output, against 20 to 37 for moteus. It needs its zero retaken as well.

We did not test whether a person or a contact task would notice any of this.

## High current: the motor's iron, not the controller

Share of the wanted torque produced at a large request. "Table" stores the motor's measured curve and asks for more current.

<!-- table large -->
| Controller | M83 | M83, table | mj5208 | mj5208, table |
|---|---|---|---|---|
| moteus c1 | 97% | 100% | 96% | 100% |
| moteus n1 | 83% | 100% | 94% | 100% |
| moteus x1 | 83% | 100% | 94% | 100% |
| VESC 6 | 83% | 100% | 94% | 100% |
| VESC EDU | n/a | n/a | 94% | 100% |
| ODrive 0.5.6 | 83% | 100% | 94% | 100% |
| SimpleFOC, G431 | n/a | n/a | 94% | 100% |
| Revision E, b4a9646 | 83% | 100% | 94% | 100% |
| Revision E, e77d0b5 | 83% | 100% | 94% | 100% |
<!-- end -->

**Every controller falls short alike, and the same table fixes it.** The curve was assumed for these motors, not measured on them.

## Each controller in brief

- **moteus c1, n1, x1** ([study](../../independent/commercial/adapters/moteus/README.md)). Best match to a robot joint: stiffness control, torque limits, a cogging table and a second encoder in stock firmware. Current mode has no command timeout. A frozen encoder goes unnoticed by default. Apache-2.0.
- **VESC 6 and EDU** ([study](../../independent/commercial/adapters/vesc/README.md)). Fast after two settings change. As shipped it ignores requests below 50 mA. EDU has finer reading but is limited to 27 V and 50 A in our adapter. GPL-3.0-or-later: changes you distribute must be published.
- **ODrive 0.5.6** ([study](../../independent/commercial/adapters/odrive/README.md)). An 8 kHz loop limits it. MIT, but the maker no longer develops the board. Current ODrive products run closed firmware, and **this says nothing about them**.
- **SimpleFOC on B-G431B-ESC1** ([study](../../independent/commercial/adapters/simplefoc/README.md)). Cheap and easy to change. It has no command timeout and never switched the motor off in 21 fault trials. MIT.
- **Revision E** ([notes](../../independent/commercial/adapters/reve/README.md)). Best electrical accuracy, and robust to unknown lag. **No board exists**: its converter, transistors and calculation time are its authors' assumptions.

## What the review changed

An outside reviewer attacked the first version. Each point is now a test in `tests/test_faceoff.py`.

| Objection | Result |
|---|---|
| Bought boards do not read at the centre of the cycle | Correct. Fixed, with sources in [timing.py](../../independent/commercial/studies/faceoff/timing.py) |
| Lag and cure came from the same invented number | Correct. Lag now depends on board and gain; the delay comes from the coast test |
| Loaded and fast errors were left out | Correct. Added |
| Shunt lead was left out | Correct. Added as a sensitivity |
| "No accuracy gain" was too wide | Partly. ODrive code is worse. The moteus gap was our encoder timing, not its algorithm |
| Gain 40 costs voltage | Correct. Stated. The gain choice itself held |
| Confirmation units were reused | Correct. Error, fix and matched runs were repeated on fresh units 12 to 23 |
| Stock moteus would need almost no fix | Not shown. That holds for the old 250 ns lag. At the gain we use, its data sheet gives about 430 ns |

## Reproduce

Run from `independent/commercial`. Build the vendor adapters first (`adapters/*/build.sh`, `adapters/reve/build.py`).

```sh
bin/light python3 -m studies.faceoff.build
QTIMEOUT=3500 bin/heavy python3 -u -m studies.faceoff.run gain delay clock matched fixes confirm causes held
bin/light python3 -m studies.faceoff.joints
bin/light python3 -m studies.faceoff.report write      # refresh the tables; without "write" it also prints the longer ones
bin/light python3 -B -m unittest tests.test_faceoff
bin/light python3 -m studies.ripple.recheck vesc        # also: noise, steps. The two corrections, in short pieces
```

Any part can run as short pieces, for example `run fixes@0/40` to `fixes@39/40`, then `fixes@join/40`. Results are in `studies/faceoff/results/`. Revision E uses pin `b4a9646` for its first version and the matched law, and `e77d0b5` for the newer one.

## What this does not show

- **No hardware was measured.** Vendor code is real. The motor, transistors, amplifiers and encoder are our simulation. The project owns no drives or instruments yet.
- **Reading instants are estimates.** The moteus trigger path includes our guess of 45 ns for a memory transfer. The AD8418 amplifier speed on VESC 6 comes from a distributor's listing, because its data sheet could not be downloaded. Shunt inductance is unknown on every bought board.
- **The lag model is one simple filter.** Real amplifiers also ring, and low-side amplifiers must recover after every switching edge.
- **Best settings were chosen with the old timing.** Only the moteus gain was checked again. Noise, small-step and high-current runs also use the old timing and earlier units 0 to 3. A repeat of 16 stored points gave wander within 14% and the same pass or fail each time ([held.json](../../independent/commercial/studies/faceoff/results/held.json)).
- **Unit-to-unit spread is our estimate.** Revision E is judged on a board nobody has built, so its result is a ceiling.
- **moteus dead time is uncertain.** The setting is 50 ns; the maker's loss data imply 118 to 875 ns. With those values on M83, worst turning error rose from 97-115 to 102-132 mA, and no-load response fell to 55 Hz on x1.
- **The moteus boards may carry another encoder.** The maker also fits an MA600. We did not check how old its angle is.
- **Not tested:** processor load, current ODrive products, closed drives, motor torque ripple, communication delay, heat, noise with tones, or any contact task.
- **Other studies may share the old timing.** [TASKS.md](TASKS.md) and others built on the same adapters. We did not check them.
