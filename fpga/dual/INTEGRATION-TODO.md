# Remaining FPGA integration

See [driver settings](DRV8353.md) for per-start programming and the stop guard.

- speed bound: back-EMF line-line peak <= 58 V (sqrt3 * flux * w_e); lesson 15 motor 15,660 rpm; derive from identified flux
- held-current fold-back: 30 A in both motors (bulk capacitor ripple, sim/09_bus_capacitors/DUAL.md) or time limit
- over-temperature: read M<n>_TEMP_FET (converter 1 AIN4) and motor thermistor (converter 2 AIN3); full scale = cable out
- SAMPLE_LAG second value for the slow filter (aux[0]), ~292 clocks (lesson 03)
- minimum pulse width: one-clock pulses reach the pins (rtl-pwm3_deadtime); clamp compare away from 0/HALF edges
- deadtime counter width check (elaboration error if DEAD>255)
- register 32 cap vs measured inductance: owner decision (lesson 01)
- lessons 14-16 check weaknesses: board/reviews/claims-2026-12-10.md findings 11-26 (after merging the worktrees: sim/14-16 run.py are in their diffs)
- lesson 22 (branch worktree-agent-aaabf56e3ba05300d, cd12634): merge sim.cpp/rig.py/sim/22; trip below FPGA limit on corner boards -> 20.5k middle trip resistor (circuit) or i_max default 66 A; SENSE_LIMIT 6.4 A (1271); ADS7038 CAL bit never set; L noise 16 uH motor (identify.v more steps); 0.1 % rail feedback resistors
- FMEA H13: FPGA answers TRIP with a ramp, not a stop (current-trip block); H23: sys_ok must get a pull-DOWN in make_cst (not pull-up)
- lesson 21 (branch worktree-agent-a5f06cdf5fdd45424, 9e5d01e+2175c2e; sim.cpp surge diode, drv_sleep, vbus_sense_c, fault events; netlist.py tvs_v/tvs_r): merge; FPGA: speed limit from ff (speed x flux) register; latch sys_ok low like tripped (no self-restart); run into turning motor (zeroing 'moved' hunk, channel_core.v ~271); clear ignored after trip above base speed (.fast(fast && !t2 && nf2)); encoder-loss/slow error detection via vq-ff and vd over several periods. Circuit (propose): AND SYS_OK into trip gates' B inputs for 0.2 us cut-off; VBUS_SENSE cap 100n->10n (74.2 -> 66.7 V)
