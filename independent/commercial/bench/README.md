# One simulated motor bench for every controller

**Use this bench to compare motor controllers on identical motors, wiring faults and disturbances, without owning any.** It runs a controller's real code, gives it the raw sensor readings a board would give, and works out the motor current between every switching of the transistors. All output is **our simulation**. No hardware was measured. A vendor's code running here still sees a modelled motor and board.

## Start here

**1. Install, once.** On Arch Linux:

```sh
sudo pacman -S --needed git gcc make curl fmt boost python-numpy python-scipy python-yaml ngspice
```

`ngspice`, an open circuit simulator, is only for one cross-check. Without it those tests are skipped. Other systems were not tried. Clone with full Git history: no `--depth` and no zip file.

**2. Set up, once.** From the repository root. It needs a network and takes 1 to 3 minutes. It fetches and compiles moteus, VESC, ODrive, SimpleFOC and the pinned Revision E controller inside this folder. It installs nothing on your system.

```sh
independent/commercial/studies/fresh/setup.sh
```

**3. Compare two controllers.** 15 seconds to a minute:

```sh
python3 -B -m independent.commercial.studies.fresh.compare force/tendon/pad "moteus, newer settings" "Revision E, newer settings"
```

**What appears.** One table row per controller. Twelve simulated tendon fingers each press to four forces. Expect 12 of 12 passed for both, and a warning that twelve fingers are too few to rank them. The [main page](../README.md) shows how to rank them on 48 and why the settings matter.

**4. Check that the bench works on your computer.** About 40 seconds:

```sh
cd independent/commercial && python3 -B studies/fresh/suites.py --jobs 3 test_bench
```

Expect six lines that start with `pass`, and 103 tests. `part` means some tests were **skipped**: something they need is missing, and the line says what. A skipped test proves nothing, good or bad. `NOTHING TESTED` means all were skipped. `FAIL` means something is wrong, with the full text in `build/fresh/logs/`. A pass means our arithmetic holds, not that the model matches a real motor.

## Run a case of your own

From `independent/commercial`, with the lines saved as `mine.py` and started by `PYTHONPATH=. bin/light python3 -B mine.py`:

```python
from bench import bm
c = bm.case('smoke', 'H', speed=96, iq=10, duration=.25, more={'windows': [{'t0': .1, 't1': .2}]})
r = bm.run(c, trace=True)                    # r['windows'], r['energy'], r.tr['iq'], r.err
print(r.err, r['windows'][0]['iq'])          # no error text, and close to the 10 A asked for
bm.current('reve_heavy', 'H', .05, 96)       # 100 ms mean and 10-100 Hz screens
```

Or give a [case file](#case-file) to the program itself: `bin/light build/bench/bm_run case.json --out summary.json`. To rebuild one part only: `bin/light make -C bench` for the runner, `bin/light python3 -B adapters/reve/build.py` for Revision E, `adapters/*/build.sh` for the rest.

`bm.adapter(name)` finds `build/*/<name>.so`. A crash, timeout or refused setup comes back as `r.err` or `refused_init`, never as an exception. `run_many` uses one process at a time under `bin/light` and up to four under `bin/heavy`. Each process is capped at 1.5 GB.

`smoke_adapter.c` is a textbook current loop with invented board values. It is an ABI example (a sample of the interface between controller and bench) and a test tool. **Never quote it as a competitor.**

## Facts an adapter author needs

| Topic | What the bench does |
|---|---|
| Electrical angle | Zero when the magnet's d axis lines up with phase A. `theta_e = pole_pairs * theta_m + theta_e0`. Magnet flux in A is `flux*cos(theta_e)`, so positive q (90° ahead of d) gives positive torque. |
| `enc_elec_offset_rad` | `theta_e = pole_pairs * enc_sign * 2*pi*enc/enc_cpr + enc_elec_offset_rad`. The word is rounded **down**; add half a count for the unbiased angle. |
| `phase_swap = 1` | Exchange channels 1 and 2 in **both** currents and duties. The angle formula then still holds. |
| Current code | `(csa_bias_v + amps*shunt*gain)/vref * 2^bits`, amps positive into the motor, for low-side boards too. If the real board inverts it, invert inside the adapter. |
| `low_side_sense` | The amplifier really sees zero current while the low transistor and its diode carry none. There is no validity flag: sample at the right time. |
| `sense_mask` | Which driver leads have a current sensor. 0 means leads 0 to `current_channels`−1. An unsensed lead reads code 0. |
| Lead voltages | `adc_v[3]` with `adc_v_ok`, if the board sets `vphase_scale`. With no current flowing, the lowest lead sits at 0 V. |
| Missing encoder frame | `enc_ok = 0` and the last good word. `encoder.drop_word` gives `ones`, `zero` or `random` instead. `drop_silent` leaves `enc_ok = 1`, as an interface without a checksum would. |
| Order of calls | `set_option` for each case option, **then** `board`, `init`, `bm_get_ext`, then per event: `command`(s), extra samples, `step`. So `board` may depend on options. `telemetry` is read once per event. |
| Per-mode delay | Set `out.latch_halves` for one update to override the board's delay. 0 keeps the board's. |
| Duty | Kept between 0 and 1 and otherwise applied as given. `max_duty` is the controller's job; violations are counted in `duty_over_limit`. Quantize in the adapter, or set `bridge.timer_hz`. |
| `enable`, `brake` | `enable=0`: all transistors off, whatever `brake` says. `enable=1, brake=1`: all three low transistors on. |
| `r_ohm` in `bm_config` | Winding plus one transistor's on-resistance, because a drive measuring its own motor would include it. Set `config.r_includes_bridge` to 0 otherwise. |
| Host | Resends the latest command at `host_hz` (1 kHz default; 0 sends once). The adapter owns the timeout. |
| First event | The first whose samples all lie at or after t = 0. `seq` may start above zero. |

**A controller averaging many readings per event** cannot be served by `bm_obs`, which carries one. Export the optional `bm_get_ext()` from [`bm_ext.h`](bm_ext.h). It delivers a run of raw codes ending at the normal sample instant. Revision E needs 75.

**Interface version 2.** Libraries built before 2026-12-21 23:00 UTC are refused with "adapter ABI version". Rebuild with `adapters/*/build.sh`. Two scripts copy the C structures by hand; a test compares their sizes.

## Switch-node capacitance

The bench once held a phase at zero current during dead time. Real transistors store charge, so a small current moves the node part of the way. **Use `bm.stage(name)` for any result below about 1 A.** It sets `bridge.coss_f`; the default is still 0, the old rule.

- Each floating node follows C·dV/dt = −i, rings with the winding, and stops at a body diode.
- A transistor closing on a node partway moves the rest of the charge at once. That energy becomes heat (`energy.node_charge_j`).
- `coss_curve` (0 to 0.8) makes capacitance larger near both rails, with the same charge formula Revision E uses.
- After all gates go off, ringing is kept for 20 µs. Then, or with a lead open, the old rule applies.

| Stage name | nF per leg | Basis |
|---|---:|---|
| `reve_held` | 6.2 | Datasheet output charge |
| `moteus_c1` | 0.83, limit 3.1 | Part named by the maker. **Charge from a search summary, unverified**: the datasheet site refused us. Limit from the maker's measured switching loss |
| `moteus_n1` | 4.5, limit 10.5 | As c1 |
| `moteus_x1` | 8.3, limit 12.5 | Datasheet capacitance at one voltage, scaled |
| `odrive36` | 4.0 | Same, for the 24 V version |
| `vesc6`, `vesc_edu`, `g431_esc1` | 4, 0.3, 3 | **Guesses.** The part is not named or not looked up |

Sources are in [`stages.json`](stages.json). `bm.stage(name, high=True)` selects the limit.

## Protection that does not trust the controller

These act at their own time, whatever the controller outputs.

| Fault `type` | Effect after `delay_s` |
|---|---|
| `ext_off` | All gates off. Ends at `until`, if given. Diodes still conduct when back-EMF exceeds the bus |
| `supply_cut` | Source disconnected. `bus.local_c_f` is the capacitance left behind (0 = all) |
| `ext_brake` | `mech.brake{torque_nm side presliding_rad}` engages on the `rotor` or `output` |
| `hang` with `at_elec_rad` | Freezes the last duties when the rotor next passes that electrical angle |
| `hang_full` | Freezes at 95% voltage, 90° ahead of the rotor. `value` −1 reverses it |
| `sup_enc_freeze` | Freezes the supervisor's own encoder |

`bus.clamp{on_v off_v r_ohm delay_s}` is a resistor across the bus with hysteresis. The delay applies to switching on and off. The summary gives its energy, on time, peak power and count.

`bm.worst_hang(case, t)` tries 12 rotor angles. A frozen output is a fixed magnetic direction, so the rotor swings towards it and does not run away. Running away needs a live controller with a wrong angle.

**A supervisor** is a second processor with its own sensors and clock. Give rules, or a shared library using [`bm_sup.h`](bm_sup.h):

```python
{'supervisor': {'rate_hz': 1000, 'speed_window_s': .005, 'encoder': {'cpr': 16384, 'side': 'output'},
  'rules': [{'signal': 'speed', 'above': 6, 'for_s': .002, 'action': 'ext_off', 'delay_s': .005}]}}
```

Signals: `speed` (magnitude), `vbus`, `supply_a`, `heartbeat_age_s`, `encoder_bad`. Actions: `ext_off`, `supply_cut`, `ext_brake`. Each rule fires once. The heartbeat proves only that the controller's code still runs. `gates_off_t` in the summary is whichever came first, controller or cut-off; `disabled_t` is the controller alone.

## Gears with measured friction

`bm.joint(name, load_j, load_nm=..., rotor_j=...)` returns a gear from [`joints.json`](joints.json): `direct cable capstan planetary planetary_ripple spur_servo tendon harmonic`. Any gear key can be overridden.

- **Friction** is a fixed part plus a share of the output torque. It remembers the last direction, so a range of motor torque holds the same load.
- **Do not also set `eff`** below 1: that counts the loss twice.
- **Stiffness is the weakest number.** Only the cable stage has a published one. The planetary borrows it, so sweep 243 to 21,762 N·m/rad.
- `gear.ripple` adds torque ripple per output turn. Its order in the preset is invented.
- `motor.torque_curve` takes `[[amperes, fraction of torque per ampere kept]]`. It lowers back-EMF equally, so energy balances, but leaves out the matching change in winding coupling. Use it or `flux_half_a`, not both.

Above roughly 100 A of d-axis current the `flux_half_a` model stops being physical. The run now finishes with a capped coupling, and `model_limit` counts how often. **Treat any result with a nonzero `model_limit` as qualitative.**

## What the plant solves

State: d and q current, bus capacitor voltage, rotor and load angle and speed, friction bristle, temperatures. Fourth-order Runge-Kutta runs from event to event with steps of at most 4 µs (less with a fast bus). Events are transistor edges, samples, control calls and half-period marks.

- **Winding.** Star connected, floating neutral, separate Ld and Lq, optional 5th/7th/11th/13th back-EMF harmonics. Optional saturation: incremental inductance falls by half at `l_half_a`, magnet flux by half at `flux_half_a`. Both follow from one energy function, so the energy ledger still closes.
- **Bridge.** Each leg is low, high or off. In dead time the node moves with its capacitance if `coss_f` is set. Otherwise the diode is chosen by the sign of the current, and a phase that reaches zero current stays there until its floating voltage turns a diode on. Crossings are located inside the step. Turn-on and turn-off delay are set per leg.
- **Bus.** Source behind a resistance, a capacitor with optional series resistance. `refuse_regen` blocks returned current so the capacitor charges.
- **Mechanics.** Direct load, or a gear with ratio, play, spring and load-dependent loss. The friction model holds a load at rest and creeps before it slips. The wall is a one-sided spring and damper. `imposed` fixes the speed.
- **Sensing.** Offset, gain, drift, curvature, noise, one amplifier pole, shunt inductance, switching-edge pickup, rounding, clipping. Encoder: latency, refresh, noise, eccentricity, dropped words. Drift uses the heat-sink temperature.

## Case file

Only `adapter` is required. **An unknown key stops the run.**

| Block | Keys |
|---|---|
| top | `adapter name meta seed duration_s host_hz allow_unknown_options` |
| `board` | overrides any `bm_board` field, for matched-electronics studies |
| `motor` | `pole_pairs r_ohm l_h` or `ld_h lq_h`, `kt_nm_a` or `flux_wb`, `emf_harm[4] emf_phase[4] l_half_a flux_half_a torque_curve tc_r tc_flux theta_e0_rad theta0_rad vbus0` |
| `bridge` | `rds_ohm vf_v rd_ohm rds_tc switch_s prop_on_s[3] prop_off_s[3] deadtime_s min_pulse_s timer_hz coss_f coss_curve coss_coast_s` |
| `bus` | `v r_ohm c_f esr_ohm refuse_regen stiff local_c_f clamp{on_v off_v r_ohm delay_s}` |
| `mech` | `mode` (`free`/`imposed`) `speed_rad_s accel_rad_s2 speed_amp speed_hz rotor_j friction{coulomb_nm static_nm stribeck_rad_s viscous presliding_rad} cogging[[order,nm,phase]] gear{ratio eff backlash_rad k_nm_rad d_nm_s_rad fric_fixed_nm fric_load ripple[[order,nm,load_fraction,phase]]} brake{torque_nm side presliding_rad} load{j friction gravity_nm gravity_zero_rad torque_nm wall{pos_rad k_n_m c_n_s_m arm_m dir}}` |
| `sense` | `offset_a gain_err offset_tc_a_k gain_tc_1_k inl_codes inl_cycles noise_codes bandwidth_hz shunt_lead_s cm_a_per_v edge_a_per_v edge_tau_s vbus_gain_err vbus_offset_v vbus_noise_codes cal_samples cal_temp_c vphase_bw_hz vphase_noise_codes` |
| `encoder`, `encoder2` | `cpr sign mount_rad latency_s refresh_s noise_rad drop_prob drop_word drop_silent ecc[[order,rad,phase]]` (`encoder2` reads the output shaft) |
| `aux` | force sensor: `n_per_code bandwidth_hz delay_s noise_n offset_n` |
| `config` | `r_err l_err kt_err elec_offset_err_rad r_includes_bridge phase_swap vbus_nominal i_max_a v_max_v current_bw_hz kp_nm_rad kd_nm_s_rad watchdog_s` |
| `wiring` | `swap_vw` (also sets `phase_swap` unless `config` overrides it) |
| `thermal` | `ambient_c c_wind r_wc c_case r_ca c_fet r_fh c_sink r_ha` |
| `commands` | list of `{t, mode, id_a, iq_a, torque_nm, pos_rad, vel_rad_s, kp_nm_rad, kd_nm_s_rad, ff_nm, max_torque_nm}` |
| `modulate` | sine added to a command field: `field tones[[hz,amp,phase]] t0 rate_hz` (0: every control event) |
| `inject` | voltage added after the controller, to measure loop gain: `axis tones t0` |
| `supervisor` | `rate_hz t0 speed_window_s so encoder{… side} vbus{gain_err offset_v lsb_v} supply{gain_err offset_a lsb_a} rules[{signal above below for_s action delay_s}]` |
| `faults` | list of `{t, until, type, ch, value, delay_s, at_elec_rad}`, protection types above, and: `adc_stuck`(code) `adc_zero` `gain_step`(factor) `enc_freeze enc_jump`(rad) `enc_drop lead_swap open_phase bus_loss bus_refuse host_loss hang`(seconds to a watchdog reset, 0 = none) `ext_torque`(N·m at the output) |
| `windows` | list of `{t0, t1, name}` averaged from the true current and torque |
| `trace` | `path decimate t0`; float64 rows, columns in `bm.COLS` |

Faults start on the next half-period mark. `hang` keeps the last duties running, as a free-running timer would.

## Metrics and thresholds

Screens come from `docs/rev-e/EVALUATION.md` and `reve/reference/contract.json` at the pin. They are project targets, not standards.

| Function | Definition | Screen |
|---|---|---|
| `current` | 100 ms mean of true q current minus request; RMS of the 10–100 Hz bins of the per-update means | P 2 mA, others 20 mA, plus 0.5% of request; band 1 / 10 mA |
| `step` | 10–90% rise, overshoot, last exit from ±2% (5-update mean) | overshoot ≤ 15% |
| `bandwidth` | Command-to-current −3 dB, and loop gain by voltage injection | ≥ 1 kHz, margin ≥ 45° |
| `increments` | 30 random paired ±5 or ±50 mA changes | error ≤ 20%, 95% interval above zero, 29 of 30 signs |
| `first_response` | First applied voltage that differs from an identical undisturbed run | ≤ 1 ms |
| `contact`, `stop_travel` | Peak wall force; output travel, bus peak and shutdown time after a fault | reported, no screen |

`torque` is magnetic torque at the rotor. `tout` is torque delivered to the load after friction, cogging and gear loss. `force` is at the wall. Currents are peak phase amperes.

Motor values and their sources are in [`motors.json`](motors.json). `bm.device(stream, index, span)` draws one imperfect unit. **Its spreads are our estimates**, not anybody's tolerance data. Tune on `development`, choose on `selection`, report on `confirmation`. The seeds are ours and differ from Revision E's.

## First results: small currents come back, fast response at rest does not

**The dead band near zero current was mostly our old simplification. A slow response at rest was not.** With realistic transistor capacitance, Revision E's controller reaches a requested 5 or 50 mA from rest. But with 400 ns of dead time its response at rest is still only 50–73 Hz on the low-inductance motors, against 1,000 Hz wanted. Under 30% load it is about 2,400 Hz.

Dead time is the pause between switching one transistor off and its partner on. 400 ns is [recorded for the held board's gate driver](../../../board/channel/firmware-notes.md). The pinned controller does not correct for it. This is **our simulation** of project code at `b4a9646`, from [`baseline.py`](baseline.py) into [`baseline.json`](baseline.json). Each motor has 16 current cases. "Node" adds 6.2 nF per leg.

| Motor | Mean / band misses: ideal | 400 ns | 400 ns + node | −3 dB at rest: ideal | 400 ns | 400 ns + node |
|---|---:|---:|---:|---:|---:|---:|
| P | 0 / 0 | 0 / 5 | 0 / 0 | 2,262 Hz | 44 Hz | 2,101 Hz |
| H | 0 / 0 | 1 / 2 | 0 / 0 | 2,444 Hz | 35 Hz | 70 Hz |
| H-low | 0 / 0 | 1 / 2 | 0 / 0 | 2,531 Hz | 35 Hz | 73 Hz |
| M83 | 0 / 0 | 2 / 2 | 0 / 0 | 2,452 Hz | 28 Hz | 50 Hz |
| mj5208 | 0 / 0 | 0 / 0 | 0 / 0 | 2,391 Hz | 35 Hz | 70 Hz |

The test tone is 5% of the motor's current limit.

**Why.** Charging the node during dead time costs voltage in proportion to current, so the motor seems to gain resistance. For H that is 0.69 Ω at a 30 kHz switching rate, and twice that at Revision E's 60 kHz, against 0.044 Ω real. It falls once a body diode conducts. Slow integral action still reaches the right average. Fast action is lost unless the loop's gain, 2π × 1,100 Hz × inductance, exceeds the added resistance. That gain is 6.2 Ω for P and 0.11 Ω for H.

**A shorter dead time fixes it in this model, with the same capacitance:**

| Dead time | 50 ns | 100 ns | 200 ns | 400 ns |
|---|---:|---:|---:|---:|
| H at rest | 2,283 Hz | 785 Hz | 169 Hz | 70 Hz |
| M83 at rest | 2,149 Hz | 391 Hz | 124 Hz | 50 Hz |

Whether a given bridge can safely run 50 ns is a gate-drive question this bench cannot answer.

**Purchased drives, same question.** Vendor code executed on our simulated motor, with no measured dead times. The moteus values are the longest its published loss fit implies; its register asks for 50 ns.

| Firmware, motor | Dead time | −3 dB at rest, 5% tone: old rule | With node | 50 mA steps with node |
|---|---:|---:|---:|---|
| moteus n1, mj5208 | 118 ns | 629 Hz | 1,262 Hz | 49.8 mA, pass |
| moteus c1, mj5208 | 231 ns | 138 Hz | 165 Hz (257 at the limit) | 51.9 mA, pass |
| moteus x1, mj5208 | 875 ns | 31 Hz | 50 Hz (61 at the limit) | 60.0 mA, just inside the 20% screen |
| VESC 6, H, cut-off removed | as set by firmware | 159 Hz | 221 Hz | 50.5 mA, pass |

**Eight imperfect units** (development stream, our assumed spreads), asked for +5 mA (P) or +50 mA at rest and one speed. These are 8 units at 2 speeds, not 16 independent ones.

| Motor | Board at | Mean / band misses of 16: old rule | With node |
|---|---:|---:|---:|
| P | 25 °C | 0 / 10 | 0 / 0 |
| P | 60 °C | 4 / 10 | 3 / 8 |
| H | 25 °C | 3 / 8 | 0 / 0 |
| H | 60 °C | 5 / 9 | 4 / 0 |
| M83 | 25 °C | 8 / 8 | 0 / 0 |
| M83 | 60 °C | 4 / 5 | 6 / 0 |

What remains at 60 °C is sensor zero drift, whose size we assumed. The four cases with no current at all are gone.

**Limits.** Capacitance is a constant per leg, scaled from datasheets. Gate timing, wiring inductance and reverse recovery are left out. A bench measurement of current response at standstill would settle this quickly.

## Why you can believe the arithmetic, and where to stop

- **Second solver.** A separate scipy model with flux states and resistor-like diodes agreed within 0.03 µA in 17 A with ideal edges, saliency and harmonics. With dead time and currents dying out it agreed within 1.6 mA in eleven trial cases; two are kept as tests at 5 mA.
- **Revision E's own simulator.** Its pinned program and this bench, running the same control code, gave the same 10 A step within 10 µA for seven updates. After that single converter codes round differently and the gap stays below 75 mA.
- **Hand calculations** in `tests/test_bench.py`, `test_bench_node.py` and `test_bench_protect.py` cover the winding step, ripple, dead-time loss, speed limit, coasting, impact, gear, wall, bus and heat. The electrical energy ledger closes to one part in a million.
- **Third solver.** ngspice, with capacitors, diodes and switches in all three legs, matched mean phase current within 1 mA in six cases: ringing, partial movement, diode conduction and a turning rotor.
- **Revision E's charge formula**, taken from `reve/lab/terminal.hpp` at `e77d0b5`, gave the same dead-time voltage within 0.2 ns of equivalent pulse length in 120 cases.
- **Planted bugs.** Eighteen wrong lines in copies of the plant or runner and three controller faults are all detected. The clamp mutant first escaped because no test reached it; that case is now included.
- **Speed.** One simulated second takes about 0.15 s with one sample per update, and 0.8 s with Revision E's 75. Node capacitance makes a run two to four times slower.

**Not modelled:** ringing in the board's wiring, reverse recovery, gate-charge timing, amplifier overload recovery, core loss, uneven phases, bearing play, shared-bus partners and processor timing. Amplifier step input at a low-side turn-on ignores shunt inductance. The clamp has no inductance or temperature limit. The supervisor's processor and clock are perfect. Friction is quiet at rest: a load applied suddenly at 45 mN·m breaks a 50 mN·m grip because the bristle spring overshoots. `flux_half_a` below about 0.65 × flux / L is refused at the start, because it would need more mutual than self inductance.

**Reading latency.** `first_response` with `floor_v=0` counts a one-count change. Set a floor that means something physically, and state it.
