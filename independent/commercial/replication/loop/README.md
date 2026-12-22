# Blind replication: current loop of moteus and VESC

> **Read with [COMPARE.md](COMPARE.md).** The text below is the blind record and is left as written. Three points have been settled since:
>
> - **Current-mode delay at 30 kHz** ("not settled" below). In the maker's emulator the pinned commit acts after half a period. Release 1.2.1 on c1 acts after a full period.
> - **The bandwidths at the tool's cap leave out a firmware limit** of 10,000 A/s on the requested current. They hold only for swings below about 0.6 A.
> - **The low-current errors assume 1 or 4.5 counts of noise.** One real n1 has since been read at 1.8 to 4.7 counts across its three channels ([drive evidence](../../../../docs/independent-commercial/EVIDENCE-DRIVES.md)).

**Finding.** Both stock current loops are slow by choice and very stable: 87 degrees of margin
at the defaults, 72-79 degrees at moteus's own cap. On paper stock moteus reaches 0.7-0.8 kHz
command bandwidth on low-inductance motors at its default and 1.4-2.7 kHz at its cap. Stock VESC gives
about 170 Hz. At 5 mA no 0.5 milliohm board gives a trustworthy absolute current: moteus is wrong by about
19 mA (one standard deviation) because it stores its zero as a whole converter count.

All results here are **our simulation / reimplementation**. No vendor code was executed and nothing was measured.

## Method
- `loop.py`: discrete-time formula for the loop (hand analysis). `sim.cpp`: three-phase motor and
  bridge, averaged or switched (compare-count rounding, dead time with switch-node capacitance,
  12-bit converter, noise, zero calibration). `bandwidth.py`, `lowcurrent.py`: studies. `test_loop.py`: 7 checks.
- Reproduce: `./run.sh` (all steps through `bin/light`, each under 60 s). Numbers are in the JSON files.
- Vendor pins: moteus `dfd74db6`, bldc `87253a99`. Profiles H and P: `revb/profiles.json` at `e77d0b55`; the file calls them synthetic.

## Sample-to-PWM delay found in source
"Peak" is when all low switches are on and current is sampled; "valley" is half a PWM period later.
Compare registers are preloaded, so a new value starts at the next peak or valley.

| | control period T | new voltage starts | basis |
|---|---|---|---|
| moteus r4, c1 (30 kHz) | 33.3 us | 1.0 T (33 us) | position mode ends at 3316-3331 cycles (`fw/emulator/tests/modes_test.rs`), past the valley at 2833 |
| moteus n1, r5 (20 kHz) | 50 us | 0.5 T (25 us) | ends at 3305-3309 cycles, valley at 4250 |
| moteus x1 (15 kHz) | 66.7 us | 0.5 T (33 us) | ends at 3299 cycles, valley at 5667 |
| VESC (`foc_f_zv` 30 kHz, so 15 kHz loop) | 66.7 us | 0.5 T (33 us) | vendor comment "~25usec" (`conf_general.h:162`) plus about 3 us conversion |

Add T/2 for the voltage being held. The moteus cycle counts are the vendor's emulator expectations.
moteus preload was read from the disassembled release 1.2.1 file, not the pinned source.
moteus *current* mode skips the position code and may beat the valley on r4/c1; not settled. The effect at the cap is 72 against 78 degrees.

## Bandwidth and margin
"Command bandwidth" is where actual current falls 3 dB below the command. moteus adds R x command as feedforward,
so its command bandwidth is much higher than its feedback crossover.

| setting | motor | crossover Hz | margin deg | command bandwidth Hz |
|---|---|---|---|---|
| moteus r4, tool default 200 Hz | reference / H / P | 202 / 202 / 201 | 87 / 87 / 87 | 727 / 788 / 331 |
| moteus r4, tool cap 1000 Hz | reference / H / P | 1034 / 1037 / 1008 | 72 / 72 / 72 | 2577 / 2697 / 1798 |
| moteus n1/r5, cap 667 Hz | reference / H / P | 692 / 694 / 671 | 79 / 79 / 78 | 1611 / 1700 / 1022 |
| moteus x1, cap 500 Hz | reference / H / P | 523 / 524 / 504 | 79 / 80 / 78 | 1362 / 1445 / 804 |
| VESC default, 1000 us | reference / H / P | 161 / 161 / 161 | 88 / 88 / 86 | 168 / 168 / 172 |

- Reference motor: 0.047 ohm, 22 uH, 24 V. The vendor's similar motor has 7 pole pairs and 28.6 uH, not 14 and 22.
- An uncalibrated moteus uses 100 Hz (`bldc_servo_structs.h:594`). The tool defaults to 200 Hz and caps at control rate / 30.
- VESC publishes no recommended maximum in this source tree. 1000 us is its automatic setting; faster rows in the JSON are ours.
- At 500 electrical Hz the smallest margin falls to 20-38 degrees at the moteus r4 default and 12-33 for VESC, because
  the slow loop meets the rotating motor pole. It remains stable. At the moteus r4 cap it is 58-68 degrees.
- Around zero current, dead time swallows small voltages. With 360 ns, a 2 A swing at VESC's 168 Hz
  gives 4-5 % of the commanded current on the low-resistance motors; with 15 A bias it gives the expected 71 %.

## Error at 5 and 50 mA (reference motor, standstill, 12 simulated units per point)
| board | mA per count | fixed error, 1 sigma, 1 count noise | at 4.5 counts | 10 ms average scatter, 1 / 4.5 counts |
|---|---|---|---|---|
| moteus r4 / x1 (0.5 mohm x20) | 80.6 | 18 | 32 | 4-5 / 15-23 |
| moteus c1 (2 mohm x20) | 20.1 | 4.5 | 8 | 1 / 4 |
| VESC 6 (0.5 mohm x20), 5 mA / 50 mA | 80.6 | 2.5 / 14 | 11 / 16 | 2.5 / 10 |
| VESC EDU (0.5 mohm x50) | 32.2 | 0.9 | 4 | 2 / 8.5 |
| VESC Maxim (0.05 mohm x33.5) | 480 | 26 | 64 | 12 / 62 |

- Read 18 mA against the command: 360 % at 5 mA, 36 % at 50 mA. The error is fixed for a held shaft and
  averages to about 1 mA RMS over whole turns (6 units).
- 4.5 counts is the vendor's own figure for moteus: 0.36 A RMS per phase (`fw/test/simulation_fixture.h:195`).
  We have no VESC noise figure; its columns are "if the noise were this".
- With no noise at all, results get worse (VESC EDU 11 mA): noise is what lets averaging see between counts.
- Dead time does not bias the *sampled* average, but the true average differs from the sample. At 50 mA with an ideal sensor:
  0.3 mA at 50 ns, 4 mA at 200 ns, 26 mA at 360 ns (1 nF node). At 360 ns it ranges from 3 to 26 mA for 4 to 1 nF.
- By default VESC releases the motor below 50 mA (`mcconf_default.h:206`, `mcpwm_foc.c:795`), so a 5 mA command
  gives zero drive. The 5 mA VESC rows assume that limit is lowered.

## A failure kept as a test
The first dead-time model used a fixed current per edge and oscillated above 2 sqrt(L C), about 297 ns.
It produced false 60-90 mA errors. It was replaced; `test_dead_time_is_not_a_model_oscillation` guards it.

## Assumptions and what is not settled
- Motor constants are known exactly, inductance does not saturate, the rotor angle is perfect, the bus is stiff.
- Switch-node capacitance (1 nF) is an estimate. Diode drop, gate delays and amplifier settling are left out.
- Amplifier zero drift with temperature, gain error, shunt tolerance and converter nonlinearity are left out, so
  absolute errors are lower limits.
- VESC's switchable analog current filter and actual interrupt time are not in the source, so they are not modelled.
- With 12 units an RMS has about 20 % sampling error.

Licence: our own code. It transcribes the published control equations and contains no copied vendor code.
