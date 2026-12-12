#!/usr/bin/env python3
"""Shows that each simulation check in check.py can fail: breaks a copy of the design in one small way at a time,
and expects check.py to print FAIL on the line that fault is meant to trip.

Not covered: the two build checks (size and speed), the sine-table check, and the two "highest current" lines
have no fault of their own planted here. Takes about nine minutes.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# (name, file, text to find, text to put instead, words that must appear on a FAIL line)
FAULTS = [
    ("park_sign", "foc_core.v", "oh[13]: begin xa_n = p15; xb_n = t3; xsub_n = 1'b1; end", "oh[13]: begin xa_n = p15; xb_n = t3; xsub_n = 1'b0; end", "Clarke and Park"),
    ("pi_no_integral", "foc_core.v", "oh[24]: begin integ_d <= hold ? 32'sd0 : iclamp; pd <= p12; end", "oh[24]: begin integ_d <= 32'sd0; pd <= p12; end", "PI controllers"),
    ("clarke_constant", "foc_core.v", "SQRT3_2   = 16'sd28378", "SQRT3_2   = 16'sd18378", "inverse Park"),
    ("adc_wrong_bits", "adc_spi.v", "if (!second) begin da <= sha[15:4]; db <= shb[15:4]; end", "if (!second) begin da <= sha[14:3]; db <= shb[15:4]; end", "one sampling instant"),
    ("b_read_a_frame_late", "adc_spi.v", "if (!second) begin da <= sha[15:4]; db <= shb[15:4]; end\n                    else dc <= sha[15:4];", "if (!second) da <= sha[15:4];\n                    else begin dc <= sha[15:4]; db <= shb[15:4]; end", "one sampling instant"),
    ("c_from_late_reading", "trial_top.v", "ic <= (nsum > 17'sd32767) ? 16'sd32767 : (nsum < -17'sd32768) ? -16'sd32768 : nsum[15:0];", "ic <= ic_read;", "-(A + B)"),
    ("sensor_check_off", "safety.v", "bad_long <= (bad >= TRIP_N - 1);", "bad_long <= 1'b0;", "a sensor breaks"),
    ("sensor_check_slow", "safety.v", "bad_long <= (bad >= TRIP_N - 1);", "bad_long <= (bad >= 12);", "a sensor breaks"),
    ("sensor_check_too_tight", "trial_top.v", "SENSE_LIMIT = 16'sd993", "SENSE_LIMIT = 16'sd3", "healthy board"),
    ("gain_halved", "regs.v", "4'd3: kp <= value;", "4'd3: kp <= value >> 2;", "63 %"),
    ("sum_stalls", "foc_core.v", "oh <= start ? 66'd1 : {oh[64:0], 1'b0};", "oh <= start ? 66'd1 : oh[20] ? oh : {oh[64:0], 1'b0};", "did not stall"),
    ("extra_delay", "trial_top.v", "always @(posedge clk) go <= adc_done;", "reg go0; always @(posedge clk) begin go0 <= adc_done; go <= go0; end\n    reg [3:0] go_pad;", "sampling instant"),
    ("dead_time_gone", "pwm3.v", "h <= 1'b0; t <= DEAD;", "h <= 1'b0; t <= 0;", "less than"),
    ("dead_time_long", "pwm3.v", "h <= 1'b0; t <= DEAD;", "h <= 1'b0; t <= 3 * DEAD;", "of dead time"),
    ("both_on", "pwm3.v", ".want_h(ha && start_h[0]), .want_l(la && start_l[0]), .h(inh[0]), .l(inl[0]));", ".want_h(ha && start_h[0]), .want_l(la && start_l[0]), .h(inh[0]), .l());\n    assign inl[0] = la;", "on together"),
    ("timeout_ignored", "safety.v", "alive    <= seen && (quiet != TIMEOUT);", "alive    <= seen;", "the heartbeat stops"),
    ("ramp_skipped", "safety.v", "if (at_zero || ramp_end) state <= OFF;", "state <= OFF;", "the ramp:"),
    ("ramp_never_ends", "safety.v", "id_ref <= id_next; iq_ref <= iq_next;", "id_ref <= id_ref; iq_ref <= iq_ref;", "the ramp:"),
    ("unplug_ignored", "safety.v", "wire link_ok = lp[1] && alive;", "wire link_ok = alive;", "loses power"),
    ("trip_ignored", "safety.v", "tripped  <= (hits >= TRIP_N - 1);", "tripped  <= 1'b0;", "over-current fault"),
    ("gates_on_when_off", "pwm3.v", "ha <= run && (cnt < ca);", "ha <= (cnt < ca);", "after ENABLE went low"),
    ("watchdog_stuck", "trial_top.v", "else if (foc_done) wdt_kick <= !wdt_kick;", "else if (foc_done) wdt_kick <= 1'b1;", "watchdog output"),
]
only = sys.argv[1:] or None
bad = 0
for name, file, find, put, words in FAULTS:
    if only and name not in only:
        continue
    tmp = tempfile.mkdtemp(prefix="fpga_planted_")
    rtl = os.path.join(tmp, "rtl")
    shutil.copytree(os.path.join(HERE, "rtl"), rtl)
    text = open(os.path.join(rtl, file)).read()
    if text.count(find) < 1:
        print(f"  FAIL  {name}: the text to break is not in {file} any more"); bad += 1; continue
    open(os.path.join(rtl, file), "w").write(text.replace(find, put))
    run = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), "--rtl", rtl, "--skip-build"], capture_output=True, text=True)
    hit = [x for x in run.stdout.splitlines() if "FAIL" in x and words in x]
    good = run.returncode != 0 and hit
    bad += not good
    print(f"  {'PASS' if good else 'FAIL'}  planted {name}: check.py {'failed on' if good else 'did NOT fail on'} \"{words}\"")
    if not good:
        print("\n".join("          " + x for x in (run.stdout + run.stderr).splitlines() if "FAIL" in x or "rror" in x)[:1500])
    shutil.rmtree(tmp, ignore_errors=True)
print("Every planted fault was caught." if not bad else f"{bad} PLANTED FAULTS WERE NOT CAUGHT.")
sys.exit(1 if bad else 0)
