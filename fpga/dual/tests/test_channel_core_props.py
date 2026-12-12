#!/usr/bin/env python3
"""fpga/dual/rtl/channel_core.v (one motor channel's logic) as a block, against rules written here.

Run:  python3 fpga/dual/tests/test_channel_core_props.py              (exit 0 = all pass, 1 = a FAIL, 2 = not run;
                                                                       about a minute, over two on a busy machine)
      python3 fpga/dual/tests/test_channel_core_props.py --seed 7     other random runs (the default seed is 1)
      python3 fpga/dual/tests/test_channel_core_props.py --rtl DIR    a directory holding another copy of the modules
      python3 fpga/dual/tests/test_channel_core_props.py --no-planted skip the planted faults and the proposed change
      python3 fpga/dual/tests/test_channel_core_props.py --work DIR   build in DIR and keep the scripts and logs there

WHAT IS RUN. The real channel_core.v with everything inside it (the PWM, the converter link, the encoder counter,
the current loop, the motion loop, the safety block), built by Verilator, at its real numbers: 1,800 clocks to a PWM
period (50 us), a clock 27.8 ns. Two things stand in for the board (channel_core_props_harness.cpp):
  the converters  two ADS7038 that answer the link's real frames. What they read is set by the test: fixed codes with
                  noise, or phase currents that "answer" the loop (the current the loop asks for is the current read
                  one period later, once the loop is at work; none before). There is NO MOTOR: no inductance, no
                  back-EMF, no torque, and the current does not answer the voltage.
  the encoder     two square waves a quarter step apart, turned at a set rate or stepped by hand.
This is not the closed loop of sim/14_closed_loop. It checks the logic's own rules, clock by clock.

Terms. "iq" is the torque-making current and "id" the current along the rotor's magnets; currents are in Q15 of
165 A (32768 = 165 A, 198.6 to the amp). The "winding limit" (i_max, register 32) is the most current allowed in
the windings: id and iq are at right angles, so the winding carries sqrt(id^2 + iq^2). "Field weakening" puts negative
id against the magnets so the motor can go faster; id_fw is that current. "cut" is the number 0 to 1.0 (0 to 32768)
that scales the torque current down while the battery current is over its limit. The "trip" is the board's own
latch: it goes high when a comparator on the board sees over 80 A or over 60 V, and the board then holds the six
gate commands low by itself. "trip_reset" is the pulse that clocks that latch back. "Wake" is the 1.2 ms the gate
driver needs after it is enabled, and the "zero measurement" is the 40 PWM periods after it in which the three
legs are driven alike and the converters' reading of zero current is averaged.

WHAT IS CHECKED (each line of the output is one of these; "by hand" lines compare with a number worked out below)
  limit     The torque current asked for (iq_asked) against the rule, for every id_total and i_max: estimated size
            max(|id|, |iq|) + 3/8 min(|id|, |iq|) <= i_max + 2 counts; zero when |id| alone is at or over i_max, or
            i_max is negative; never larger than, or of the other sign to, what was wanted; and when it was cut
            back, not cut by more than the rule needs. By hand: the estimate is never more than 2.8 % under the true
            sqrt (worst when |id| = |iq|: 1.375 / 1.4142 = 0.9723), so the true current is at most i_max / 0.9723.
  limit=m   The same answers against a bit-for-bit model of the rule's arithmetic.
  cut       cut is within 0 .. 32768 at every clock, and follows cut + room / 8 held to 0 .. 32768 each period,
            where room = limit - battery current; it is 32768 when the bridge is off.
  cut=batt  The battery current figure is sqrt 3 / 2 x (vd id + vq iq), from the numbers the loop itself used.
  id_fw     id_fw is within [-fw_max, 0] after every change, fw_max = min(held amps x 198, max(0, i_max - 1024)); and it follows
            id_fw + (31130 - voltage) / 32 each period.
  brake     While the safety block is stopping (its state 2), the torque asked for is I_BRAKE with the sign
            OPPOSITE to the true electrical speed: the encoder's direction as the stand-in turns it, turned round
            when dir = 1. Both values of dir, both ways round, slow, and still (then zero).
  trip-stop After the trip input rises, all six gate commands are low from N_STOP = 8 clocks later (0.22 us) and
            stay low for as long as the trip is high, and after it until a clear-faults command is taken, if the
            channel was on when it came. In every state: off, wake, zero measurement, running, ramping down,
            braking, identify.
  trip-go   A narrower rule inside the last: after a trip the PWM never STARTS (commands that have been low for a
            whole period do not come on) until a clear-faults command.
  reset-pls trip_reset is high for exactly the 8 clocks after reset is released, and the 8 clocks after each clock
            on which clear_fault is high with the safety block off, and at no other time.
  zero      The zero measurement, period by period: given up at the first reading where the encoder count differs
            from the count when it began, with the zeros left as they were; otherwise it ends after 40 readings
            with zero = the mean of the last 32 readings of each phase.
  mul-ok    With the shared multiplier's self-check not passed (ident_mul_ok low) the channel never runs and
            status bit 10 says so.
  reach     Every run got to the states its script waited for (otherwise the lines above checked less than they say).

Every rule has a PLANTED FAULT: a copy of channel_core.v with one line changed, which the named check must FAIL on.
All the planted faults are in one copy, each switched on by a number ("plant"), so one build serves them all.

THE PROPOSED CHANGE. If trip-stop or trip-go fail on the real module, the test goes on to run the same scripts
on the copy with this one-line change switched on, and says whether they pass then:
    pwm3 ... .run(run && awake)   ->   .run(run && awake && !t2 && !tripped)
The trip planted faults are planted on top of that change (a rule that already fails cannot show a planted fault).

NOT COVERED
  - Any motor. The currents here follow the loop's request exactly or not at all, so nothing here says the limits
    hold in a real transient (sim/14_closed_loop and sim/15_limits do that), or that braking torque has the sign
    that slows a real motor (it depends on foc_core2.v's sign convention, checked there, not here).
  - The board's latch and comparators: the trip input is a wire set by the test. Whether 8 clocks of trip_reset
    is long enough for the latch on the board is not checked here.
  - iq_asked is the request BEFORE pacing (8 A a period). After i_max is lowered, or field weakening grows, the
    loop's target is above the new limit for up to (step / 8 A) periods. Not judged.
  - A lowered field-weakening limit (aux bits 15:8) takes effect at the next reading: up to one period late, two
    if the filter setting changed in the same period. Not judged a fault.
  - An encoder that moves by a count and back between two readings during the zero measurement is not seen by
    the module (it compares once a period). The model here says the same, so this is not judged.
  - A gate-driver fault (nfault) is not exercised. The motion loop's modes (motion.v) and the current loop's sums
    (foc_core2.v) have their own tests. identify.v is not in the build: its inputs are set by the test.
  - Reset in the middle of a run is exercised only in the trip_reset run.
  - The check that the three currents add up to zero is not judged here, but it was met: it works in the wake
    period and the zero measurement too, against the zeros of the start before, so converter codes whose sum moves
    by more than 62 codes (5 A) between two starts stop the channel with a sensor fault. The scripts keep the sum
    still. Whether real sensors drift that far is a question for the board, not for this test.
  - How long the PWM goes on after a trip on the module as it is depends on the current asked for (the ramp is 60
    counts a period, so up to 32767 / 60 = 546 periods, 27 ms, and RAMP_MAX = 2000 periods, 100 ms, at the most).
    The runs here ask for 13000 at most: 217 periods, 10.9 ms.
"""
import argparse
import bisect
import concurrent.futures
import datetime
import hashlib
import os
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
HARNESS = HERE / "channel_core_props_harness.cpp"
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
DUAL = ["channel_core.v", "drv8353_cfg.v", "mul_dsp.v", "foc_core2.v", "motion.v", "ads7038_link.v"]
TRIAL = ["pwm3.v", "quad_enc.v", "safety.v", "sin1024.hex"]

PERIOD = 1800            # clocks in a PWM period (HALF = 900)
I_BRAKE = 1986           # channel_core.v's parameter: 10 A
WAKE = 24
ZERO_SKIP = 8
N_STOP = 8               # clocks from the trip input to all six commands low (the rule checked)
PULSE = 8                # clocks of trip_reset

# ---------------------------------------------------------------------------------------------------------------
# Planted faults: (number, the check that must fail, what it is, the line as it is, the line with the fault)
# ---------------------------------------------------------------------------------------------------------------
PLANTED = [
    (1, "limit", "no torque current allowed is no longer zero when |id| is over i_max",
     "wire signed [15:0] iq_lim = (room_i <= 0) ? 16'sd0 :",
     "wire signed [15:0] iq_lim = (room_i <= 0 && plant != 8'd1) ? 16'sd0 :"),
    (2, "limit", "the rule for a small torque current beside a large id is left out",
     "(lim1 >= aid) ? lim1[15:0] : lim2[15:0];",
     "(lim1 >= aid || plant == 8'd2) ? lim1[15:0] : lim2[15:0];"),
    (3, "limit", "negative torque current is not limited",
     "(iq_src < -iq_lim) ? -iq_lim : iq_src;",
     "(iq_src < -iq_lim && plant != 8'd3) ? -iq_lim : iq_src;"),
    (4, "cut", "cut is not held at 1.0",
     "(cut_n > 18'sd32768) ? 16'd32768 :",
     "(cut_n > 18'sd32768 && plant != 8'd4) ? 16'd32768 :"),
    (5, "cut", "cut is not held at 0",
     "(cut_n < 18'sd0) ? 16'd0 : cut_n[15:0];",
     "(cut_n < 18'sd0 && plant != 8'd5) ? 16'd0 : cut_n[15:0];"),
    (6, "cut", "cut never comes back up",
     "wire signed [17:0] cut_n  = $signed({2'b0, cut}) + (room >>> 3);",
     "wire signed [16:0] room_p = (plant == 8'd6 && room > 0) ? 17'sd0 : room;\n"
     "    wire signed [17:0] cut_n  = $signed({2'b0, cut}) + (room_p >>> 3);"),
    (7, "id_fw", "id_fw is not held at 0 (it can strengthen the field)",
     "(fw_n > 18'sd0) ? 16'sd0 :",
     "(fw_n > 18'sd0 && plant != 8'd7) ? 16'sd0 :"),
    (8, "id_fw", "id_fw is not held at -fw_max",
     "(fw_n < -fw_max) ? -fw_max : fw_n[15:0];",
     "(fw_n < -fw_max && plant != 8'd8) ? -fw_max : fw_n[15:0];"),
    (9, "id_fw", "field weakening ignores the winding current headroom",
     "(fw_w > {1'b0, fw_cap}) ? $signed(fw_cap) :",
     "(fw_w > {1'b0, fw_cap} && plant != 8'd9) ? $signed(fw_cap) :"),
    (10, "brake", "the brake pushes the way the motor turns",
     "wire signed [15:0] brake = (turn > 16'sd0) ? -I_BRAKE : (turn < 16'sd0) ? I_BRAKE : 16'sd0;",
     "wire signed [15:0] brake0 = (turn > 16'sd0) ? -I_BRAKE : (turn < 16'sd0) ? I_BRAKE : 16'sd0;\n"
     "    wire signed [15:0] brake = (plant == 8'd10) ? -brake0 : brake0;"),
    (11, "brake", "dir is ignored (the brake goes by the sensor's own direction)",
     "angle <= ident_force ? ident_angle : dir ? -electrical : electrical;",
     "angle <= ident_force ? ident_angle : (dir && plant != 8'd11) ? -electrical : electrical;"),
    # The independent safety state machine now goes OFF at the next tick
    # too. Corrupt the synchronised indication itself during wake. Corrupting
    # only the PWM mask can prolong PWM but cannot cause the forbidden start.
    (12, "trip-go", "the trip indication is lost while waiting for the first current zero",
     "t1 <= trip; t2 <= t1;", "t1 <= trip && !(plant == 8'd12 && !zeroed); t2 <= t1;"),
    (13, "reset-pls", "a trip clocks the board's latch by itself",
     "if (t2 && run) tripped <= 1'b1;",
     "if (t2 && run && plant != 8'd16) tripped <= 1'b1;\n"
     "            if (t2 && run && plant == 8'd13) pulse <= 4'd8;"),
    (14, "reset-pls", "clear_fault clocks the latch while the bridge is running",
     "if (clear_fault && state == 2'd0) begin tripped <= 1'b0; pulse <= 4'd8; end",
     "if (clear_fault && (state == 2'd0 || plant == 8'd14)) begin tripped <= 1'b0; pulse <= 4'd8; end"),
    (15, "zero", "the zero measurement goes on though the encoder has moved",
     "if (count != zcount) zeroed <= 1'b1;",
     "if (count != zcount && plant != 8'd15) zeroed <= 1'b1;"),
    (16, "trip-stop", "a trip is not remembered once the input has gone low again  [on the proposed change]", None, None),
    (17, "mul-ok", "the shared multiplier's self-check is not asked about",
     "foc_checked && !foc_bad && ident_mul_ok;",
     "foc_checked && !foc_bad && (ident_mul_ok || plant == 8'd17);"),
    (18, "trip-stop", "the PWM stops 20 clocks late  [on the proposed change]",
     "    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD), .START(PWM_START)) pwm (",
     "    reg [7:0] plant; reg fixon;\n"
     "    reg [19:0] gate_d;\n"
     "    always @(posedge clk) gate_d <= {gate_d[18:0], run && awake && !halt};\n"
     "    wire late_gate = gate_d[19];\n"
     "    pwm3 #(.HALF(HALF), .W(W), .DEAD(DEAD), .START(PWM_START)) pwm ("),
    (19, "reset-pls", "the latch is not clocked after reset",
     "if (!booted) begin booted <= 1'b1; pulse <= 4'd8; end",
     "if (!booted) begin booted <= 1'b1; pulse <= (plant == 8'd19) ? 4'd0 : 4'd8; end"),
]
# "plant" and "fixon" are declared at the top of the module. Nothing in the module sets them: the harness does, and
# Verilator starts them at 0.
DECL_OLD = "    localparam W = 11;\n"
DECL_NEW = "    localparam W = 11;\n    reg [7:0] plant; reg fixon;\n"
ON_FIX = {12, 16, 18}
PROPOSED = (".run(run && awake && !halt), .cmp_a(cmp_a)", ".run(run && awake && !t2 && !tripped), .cmp_a(cmp_a)")


def s16(x):
    return ((np.asarray(x, dtype=np.int64) + 32768) & 0xffff) - 32768


# ---------------------------------------------------------------------------------------------------------------
# Scripts for the harness
# ---------------------------------------------------------------------------------------------------------------
class Script:
    def __init__(self, name, head=()):
        self.name = name
        self.lines = list(head) + ["reset 4", "set hb 5", "set kp 2000", "set ki 500", "set i_max 13903"]
        self.untils = []                    # (what was waited for, must it be reached)
        self.until("ready", 1, 20000, "the converters set up")

    def add(self, *lines):
        self.lines += lines

    def until(self, sig, val, timeout, tag, must=True):
        self.lines.append(f"until {sig} {val} {timeout}")
        self.untils.append((tag, must))

    def text(self):
        return "\n".join(self.lines) + "\n"


def sc_wl(seed, head, periods=400, n=200):
    s = Script(f"winding limit, bridge off, seed {seed}", head)
    s.until("mok", 1, 5000, "the multipliers checked")
    s.add(f"set seed {seed}", f"wl {periods} {n}")
    return s


def sc_batt(seed, head, n=60):
    r = random.Random(seed * 7919 + 1)
    s = Script(f"battery limits, seed {seed}", head)
    s.add("set ki 0", "set mode 1", "set trk 256", "set kff 4000", "set rate 5120", "set iq_cmd 10000", "set run_req 1")
    s.until("zeroed", 1, 400000, "the first start")
    s.add("per 150", "mark free", "set batt_max 2000", "per 500", "mark lim1", "set batt_max 0", "per 12", "mark rec1",
          "set iq_cmd -10000", "per 150", "set regen_max 1500", "per 500", "mark lim2", "set regen_max 0", "per 12",
          "mark rec2")
    special = [0, 0, 1, -1, 500, 2000, 32767, -32768, 100, 3000]
    for _ in range(n):
        s.add(f"set batt_max {r.choice(special) if r.random() < 0.7 else r.randint(-32768, 32767)}",
              f"set regen_max {r.choice(special) if r.random() < 0.7 else r.randint(-32768, 32767)}",
              f"set iq_cmd {r.randint(-13000, 13000)}", f"set rate {r.choice([5120, -5120, 2560, 8000, -8000, 0])}")
        if r.random() < 0.15:
            s.add("set run_req 0", f"per {r.randint(1, 6)}", "set run_req 1")
        s.add(f"per {r.randint(5, 80)}")
    return s


def sc_fw(seed, head, n=60):
    r = random.Random(seed * 7919 + 2)
    s = Script(f"field weakening, seed {seed}", head)
    s.add("set ki 20000", "set mode 1", "set trk 0", f"set aux {40 << 8}", "set iq_cmd 3000", "set run_req 1")
    s.until("zeroed", 1, 400000, "the first start")
    s.add("per 400", "mark deep", *RELAX, "per 40", "mark back", "set trk 0", f"set aux {200 << 8}",
          "per 400", "mark wide", *RELAX, f"set aux {40 << 8}", "per 60", "mark narrow")
    for _ in range(n):
        a8 = r.choice([0, 1, 2, 40, 40, 100, 165, 166, 200, 255, r.randint(0, 255)])
        s.add(f"set aux {a8 << 8}", f"set trk {r.choice([0, 0, 256])}", f"set iq_cmd {r.randint(-6000, 6000)}",
              f"set id_cmd {r.choice([0, 0, -2000, 1500, r.randint(-4000, 4000)])}")
        if r.random() < 0.1:
            s.add("set run_req 0", f"per {r.randint(1, 4)}", "pulse clear_fault 1", "set run_req 1")
        if r.random() < 0.2:
            s.add("pulse clear_fault 1")
        s.add(f"per {r.randint(5, 90)}")
    return s


def sc_brake(seed, head, d, n=40):
    r = random.Random(seed * 7919 + 3 + d)
    s = Script(f"braking stop, dir = {d}, seed {seed}", head)
    s.add("set ki 20000", f"set dir {d}", "set mode 1", "set trk 0", f"set aux {40 << 8}", "set kff 0", "set iq_cmd 3000", "set rate 2560",
          "set run_req 1")
    s.until("zeroed", 1, 400000, "the first start")
    s.until("fast", 1, 600 * PERIOD, "field weakening at work")
    s.add("per 50", "set run_req 0", "per 40", "mark brk+", "set rate -2560", "per 40", "mark brk-", "set rate 0", "per 12",
          "mark brk0")
    for _ in range(n):
        s.add(f"set rate {r.choice([100, -100, 300, -300, 600, -600, 2560, -2560, 10000, -10000, 0, r.randint(-9000, 9000)])}",
              f"per {r.randint(6, 20)}")
    s.add("set rate 2560", "per 10", "mark held", *RELAX)
    s.until("state", 0, 700 * PERIOD, "the stop finishing once field weakening has let go")
    # the same when the link is lost instead of a stop being asked for
    s.add("per 3", "pulse clear_fault 1", "set trk 0", "set rate -2560", "set run_req 1")
    s.until("zeroed", 1, 400000, "the second start")
    s.until("fast", 1, 600 * PERIOD, "field weakening at work again")
    s.add("per 20", "set hb 0")
    s.until("state", 2, 300 * PERIOD, "the link lost")
    s.add("per 40", "mark lost-", "set rate 2560", "per 40", "mark lost+", "set rate 0", "per 42", "mark torque_zero", "per 98", "mark rested", *RELAX)
    s.until("state", 0, 700 * PERIOD, "the second stop finishing")
    s.add("per 3")
    return s


# No motor answers here, so the loop's voltage does not come down by itself once its sums have run up. This takes it
# down: the currents read follow the request again, and the loop is opened for two periods, which empties its sums.
RELAX = ["set trk 256", "set ident_vd 0", "set ident_open 1", "per 2", "set ident_open 0"]
BASE = ["set id_cmd 0", "set iq_cmd 0", "set ident_active 0", "set ident_id 0", "set ident_iq 0", "set aux 0", "set rate 0",
        "set trk 256", "set mode 1", "set kff 0", "set latch 1", "set hb 5", "set ki 500"]


def trip_tail(s, name, latch=1):
    """After the trip: wait for the safety block to be off, hold on, clear, and show the channel starts again."""
    s.add("per 5", *RELAX)
    s.until("state", 0, 2300 * PERIOD, f"{name}: the safety block off after the trip")
    s.add("per 30")
    if not latch:
        s.add("set trip 0", "per 30")
    s.add("set run_req 0", "per 2", "pulse clear_fault 1", "per 2", *BASE, "set run_req 1")
    s.until("zeroed", 1, 400000, f"{name}: a new start after clear-faults")
    s.add("set run_req 0")
    s.until("state", 0, 300 * PERIOD, f"{name}: off again")
    s.add("per 2")


def sc_tripd(head):
    """A trip in each state, by hand."""
    s = Script("a trip in each state", head)
    s.add(*BASE)
    s.until("mok", 1, 5000, "the multipliers checked")
    s.add("per 8")

    def case(name, setup, latch=1, trip=("set trip 1",)):
        s.add(*BASE, f"set latch {latch}", f"mark {name}")
        setup()
        s.add(*trip)
        trip_tail(s, name, latch)

    def started(extra=()):
        s.add(*extra, "set run_req 1")
        s.until("zeroed", 1, 400000, "a start")

    def off():
        s.add("per 3", "run 333")

    def wake(idc):
        s.add(f"set id_cmd {idc}", "set run_req 1")
        s.until("waking", 10, 400000, "the wake period")
        s.add("run 500")

    def zero(idc):
        s.add(f"set id_cmd {idc}", "set run_req 1")
        s.until("zn", 20, 400000, "the zero measurement")
        s.add("run 700")

    def running():
        started(["set iq_cmd 13000"])
        s.add("per 30", "run 411")

    def ramp():
        started(["set iq_cmd 13000"])
        s.add("per 30", "set run_req 0", "per 20", "run 900")

    def braking():
        started(["set ki 20000", "set trk 0", f"set aux {40 << 8}", "set iq_cmd 3000", "set rate 2560"])
        s.until("fast", 1, 600 * PERIOD, "field weakening at work")
        s.add("per 20", "set run_req 0", "per 20", "run 100")

    def ident():
        started()
        s.add("set ident_active 1", "set ident_id 6000", "set ident_iq 2000", "per 30", "run 1234")

    def filt():
        started(["set iq_cmd 8000"])
        s.add("per 30", "set aux 1", "run 100")

    case("off", off)
    case("wake", lambda: wake(0))
    case("wake,id", lambda: wake(-5000))
    case("zero", lambda: zero(0))
    case("zero,id", lambda: zero(-5000))
    case("running", running)
    case("ramp", ramp)
    case("braking", braking)
    case("identify", ident)
    case("filter", filt)
    case("pulse", running, latch=0, trip=("pulse trip 1",))
    case("pulse,wake", lambda: wake(-5000), latch=0, trip=("pulse trip 2",))
    return s


def sc_tripr(seed, head, trials=10):
    r = random.Random(seed * 7919 + 4)
    s = Script(f"trips at random moments, seed {seed}", head)
    s.add(*BASE)
    s.until("mok", 1, 5000, "the multipliers checked")
    s.add("per 8")
    for i in range(trials):
        latch = r.choice([0, 1, 1])
        s.add(*BASE, f"set latch {latch}", f"set id_cmd {r.choice([0, 0, -3000, -8000, 4000])}",
              f"set iq_cmd {r.randint(-13000, 13000)}", f"set trk {r.choice([0, 256, 256])}",
              f"set aux {r.choice([0, 40 << 8, 40 << 8])}", f"set rate {r.choice([0, 2560, -2560])}",
              f"set ki {r.choice([500, 20000])}", f"mark t{i}")
        where = r.random()
        if where < 0.08:
            s.add(f"run {r.randint(1, 5000)}")                               # off
        else:
            s.add("set run_req 1")
            if where < 0.38:
                s.add(f"run {r.randint(0, 24 * PERIOD)}")                    # the wake period (after the first tick)
            elif where < 0.68:
                s.add(f"run {r.randint(25 * PERIOD, 66 * PERIOD)}")          # the zero measurement
            else:
                s.add(f"run {r.randint(66 * PERIOD, 180 * PERIOD)}")         # running
                if r.random() < 0.4:
                    s.add("set run_req 0", f"run {r.randint(0, 40 * PERIOD)}")   # ramping down, or braking
        if latch:
            s.add("set trip 1")
        else:
            s.add(f"pulse trip {r.choice([1, 1, 2, 7, 3000])}")
        trip_tail(s, f"t{i}", latch)
    return s


def sc_reset(seed, head, n=150):
    r = random.Random(seed * 7919 + 5)
    s = Script(f"trip_reset: clear-faults, trips and resets at random moments, seed {seed}", head)
    s.add(*BASE, "set iq_cmd 12000", "set run_req 1")
    # by hand first: a clear-faults while running, a trip while running, a clear-faults while ramping down, one when off
    s.until("zeroed", 1, 400000, "a start")
    s.add("per 5", "run 77", "pulse clear_fault 1", "per 3", "run 300", "set trip 1", "per 4", "pulse clear_fault 3", "per 2",
          "set run_req 0")
    s.until("state", 0, 2300 * PERIOD, "off after the trip")
    s.add("run 123", "pulse clear_fault 1", "run 50")
    for _ in range(n):
        a = r.random()
        if a < 0.30:
            s.add(f"run {r.randint(1, 5000)}", f"pulse clear_fault {r.choice([1, 1, 1, 2, 5, 9, 20])}")
        elif a < 0.40:
            s.add("pulse clear_fault 1", f"run {r.randint(0, 12)}", "pulse clear_fault 1")
        elif a < 0.60:
            s.add("set run_req 1", f"run {r.randint(0, 250000)}")
        elif a < 0.75:
            s.add("set run_req 0", f"run {r.randint(0, 30000)}")
        elif a < 0.85:
            s.add("set trip 1", f"run {r.randint(0, 20000)}")
        else:
            s.add(f"reset {r.randint(1, 5)}", f"run {r.randint(0, 3000)}")
    s.add("run 100")
    return s


def sc_zero(seed, head, n=30):
    r = random.Random(seed * 7919 + 6)
    s = Script(f"zero measurement, seed {seed}", head)
    # The three codes always add up to about 3 x 2048. The module's check that the three currents add up to zero works
    # in the wake period and the measurement too, with the zeros of the start before: codes whose sum moved by more
    # than 62 (5 A) from one start to the next would stop the channel with a sensor fault, rightly.
    s.add("set mode 0", "set noise 0", "set ca 2040", "set cb 2055", "set cc 2048")
    s.until("mok", 1, 5000, "the multipliers checked")

    def stop():
        s.add("set run_req 0")
        s.until("state", 0, 300 * PERIOD, "off")
        s.add("per 2", "pulse clear_fault 1")

    s.add("set run_req 1")
    s.until("zeroed", 1, 400000, "start 1")
    s.add("per 3", "mark still")
    stop()
    s.add("set ca 2000", "set cb 2100", "set cc 2060", "set run_req 1")
    s.until("zn", 20, 400000, "start 2, in the measurement")
    s.add("run 300", "mark move+", "step 1", "run 2100", "mark moved+", "per 3")
    stop()
    s.add("set run_req 1")
    s.until("waking", 10, 400000, "start 3, in the wake period")
    s.add("step 5")
    s.until("zeroed", 1, 400000, "start 3")
    s.add("per 3", "mark wakemove")
    stop()
    s.add("set ca 2020", "set cb 2090", "set cc 2050", "set run_req 1")
    s.until("zn", 35, 400000, "start 4, in the measurement")
    s.add("run 900", "mark move-", "step -1", "run 2100", "mark moved-", "per 3")
    stop()
    s.add("set rate 300", "set run_req 1")
    s.until("awake", 1, 400000, "start 5")
    s.add("per 4", "mark turning", "per 3", "set rate 0")
    stop()
    for _ in range(n):
        ca, cb = r.randint(1990, 2110), r.randint(1990, 2110)
        s.add(f"set noise {r.randint(0, 5)}", f"set ca {ca}", f"set cb {cb}", f"set cc {6144 - ca - cb + r.randint(-10, 10)}",
              "set run_req 1")
        kind = r.random()
        if kind < 0.25:
            pass                                                              # still
        elif kind < 0.45:
            s.until("waking", r.randint(1, WAKE - 2), 400000, "a start, in the wake period")
            s.add(f"run {r.randint(50, 1700)}", f"step {r.choice([1, -1, 3, -7])}")
        else:
            s.until("zn", r.randint(1, ZERO_SKIP + 30), 400000, "a start, in the measurement")
            s.add(f"run {r.randint(50, 1600)}")
            if r.random() < 0.25:
                s.add("step 1", "run 20", "step -1")                          # there and back inside one period
            else:
                s.add(f"step {r.choice([1, -1, 2, -7])}")
        s.until("zeroed", 1, 400000, "the measurement ending")
        s.add("per 2")
        stop()
    return s


def sc_mulok(head):
    s = Script("the shared multiplier's self-check", head)
    s.add("set ident_mul_ok 0", "run 200", "set run_req 1", "per 300", "mark never", "set ident_mul_ok 1")
    s.until("zeroed", 1, 400000, "a start once the check has passed")
    s.add("per 2", "mark runs", "per 3")
    return s


# ---------------------------------------------------------------------------------------------------------------
# Reading what the harness printed
# ---------------------------------------------------------------------------------------------------------------
class Log:
    def __init__(self, text):
        self.ev = {k: [] for k in "LFGTRKZASEUM"}
        rows = []
        self.names = []
        self.end = 0
        for line in text.splitlines():
            f = line.split()
            if not f:
                continue
            k = f[0]
            if k == "P":
                if len(f)-1 != len(self.names):
                    raise ValueError(f"period record has {len(f)-1} fields, expected {len(self.names)}")
                rows.append(f[1:])
            elif k == "H":
                self.names = f[1:]
            elif k == "END":
                self.end = int(f[1])
            elif k in ("U", "M"):
                self.ev[k].append((int(f[1]), f[2:]))
            elif k in self.ev:
                self.ev[k].append(tuple(int(x) for x in f[1:]))
        self.P = np.array(rows, dtype=np.int64) if rows else np.zeros((0, max(1, len(self.names))), np.int64)
        self.col = {n: i for i, n in enumerate(self.names)}
        self.resets = sorted([c for (c,) in self.ev["A"]])
        self.rst = [(0, 1)] + sorted([(c, 1) for (c,) in self.ev["A"]] + [(c, 0) for (c,) in self.ev["Z"]])

    def p(self, name):
        return self.P[:, self.col[name]]

    def seg(self):
        """Which stretch between resets each P record is in."""
        return np.searchsorted(np.array(self.resets, dtype=np.int64), self.p("cyc"), side="right") if len(self.P) else np.zeros(0, int)

    def mark(self, name):
        """Index of the P record at or after the mark."""
        for c, f in self.ev["M"]:
            if f[0] == name:
                i = int(np.searchsorted(self.p("cyc"), c))
                return i if i < len(self.P) else None
        return None

    def mark_clock(self, name):
        for c, f in self.ev["M"]:
            if f[0] == name:
                return c
        return None


def at(events, c, default=0):
    """The value of a signal logged on change, at clock c. events: sorted [(clock, value)]."""
    i = bisect.bisect_right(events, (c, 1 << 60)) - 1
    return events[i][1] if i >= 0 else default


# ---------------------------------------------------------------------------------------------------------------
# The checks. Each returns (number wrong, number checked, the first wrong one in words, notes)
# ---------------------------------------------------------------------------------------------------------------
def limit_model(idt, imax, cut16, ia, iiq):
    aid = np.abs(idt)
    room = imax - aid
    lim1 = imax - (aid >> 2) - (aid >> 3)
    lim2 = (room << 1) + (room >> 1) + (room >> 3)
    lim = np.where(room <= 0, 0, np.where(lim1 >= aid, s16(lim1), s16(lim2)))
    cut16 = np.where(ia == 1, iiq, cut16)
    want = np.where(cut16 > lim, lim, np.where(cut16 < s16(-lim), s16(-lim), cut16))
    return want, room, lim1 >= aid


def check_limit(log):
    L = np.array(log.ev["L"], dtype=np.int64).reshape(-1, 7)
    L = L[L[:, 0] > 8]                              # the first clocks, in reset
    res = {}
    if len(L) == 0:
        return {"limit": (0, 0, None), "limit=m": (0, 0, None)}, {}
    cyc, idt, imax, cut16, ia, iiq, asked = L.T
    model, room, big = limit_model(idt, imax, cut16, ia, iiq)
    bad = np.nonzero(model != asked)[0]
    first = None
    if len(bad):
        i = bad[0]
        first = (f"clock {cyc[i]}: id_total {idt[i]}, i_max {imax[i]}, wanted {cut16[i]}, ident {ia[i]}/{iiq[i]}: "
                 f"iq_asked {asked[i]}, the model {model[i]}")
    res["limit=m"] = (len(bad), len(L), first)
    # the rule itself, in ordinary arithmetic
    n = np.ones_like(ia, dtype=bool)
    cut16 = np.where(ia == 1, iiq, cut16)
    a, d = np.abs(asked).astype(float), np.abs(idt).astype(float)
    est = np.maximum(a, d) + 0.375 * np.minimum(a, d)
    none = room <= 0
    wrong = n & none & (asked != 0)
    wrong |= n & ~none & (est > imax + 2)
    wrong |= n & (np.abs(asked) > np.abs(cut16))
    wrong |= n & (asked * cut16 < 0)
    cutback = n & ~none & (asked != cut16)
    wrong |= cutback & (est < imax - room / 60.0 - 3)
    wrong |= n & ~none & (asked != cut16) & (np.abs(asked) == np.abs(cut16))
    true = np.sqrt(a * a + d * d)
    wrong |= n & ~none & (true > (imax + 2) / 0.9723 + 1)           # the true size, by hand
    bad = np.nonzero(wrong)[0]
    first = None
    if len(bad):
        i = bad[0]
        first = (f"clock {cyc[i]}: id_total {idt[i]}, i_max {imax[i]}, wanted {cut16[i]}: iq_asked {asked[i]}, "
                 f"estimated size {est[i]:.0f}")
    res["limit"] = (len(bad), int(n.sum()), first)
    ok = n & ~none & (imax >= 1000)
    notes = dict(none=int((n & none).sum()), big=int((cutback & big).sum()), small=int((cutback & ~big).sum()),
                 passed=int((n & ~none & (asked == cut16)).sum()), ident=int((ia == 1).sum()),
                 worst=float(np.max(true[ok] / imax[ok])) if ok.any() else 0.0,
                 worst_abs=float(np.max(true[ok] - imax[ok] / 0.9723)) if ok.any() else 0.0)
    return res, notes


def check_cut(log):
    P = log.P
    if len(P) < 3:
        return {"cut": (0, 0, None), "cut=batt": (0, 0, None)}, {}
    cyc, cut, lo, hi, ib, bm, rm, run = (log.p(n) for n in ("cyc", "cut", "cutmin", "cutmax", "ibatt", "bmax", "rmax", "run"))
    seg = log.seg()
    out = (lo < 0) | (hi > 32768)
    room = np.where(ib >= 0, np.where(bm == 0, 32767, bm - ib), np.where(rm == 0, 32767, rm + ib))
    nxt = np.clip(cut + (room >> 3), 0, 32768)
    want = np.where((run[:-1] == 1) & (run[1:] == 1), nxt[:-1], 32768)
    same = seg[:-1] == seg[1:]
    wrong = same & (want != cut[1:])
    first = None
    if out.any():
        i = np.nonzero(out)[0][0]
        first = f"the period ending at clock {cyc[i]}: cut went from {lo[i]} to {hi[i]} (allowed 0 to 32768)"
    elif wrong.any():
        i = np.nonzero(wrong)[0][0]
        first = (f"clock {cyc[i + 1]}: cut {cut[i + 1]}, the rule gives {want[i]} (cut {cut[i]}, battery current {ib[i]}, "
                 f"limits {bm[i]} / {rm[i]}, running {run[i]} then {run[i + 1]})")
    res = {"cut": (int(out.sum() + wrong.sum()), int(same.sum()), first)}
    # the battery current figure from the loop's own numbers (kept 2 to 8 clocks after each reading)
    p = log.p("m2vd") * log.p("m2id") + log.p("m3vq") * log.p("m3iq")
    p = ((p + 2 ** 31) & 0xffffffff) - 2 ** 31
    ma = (((p >> 15) + 65536) & 0x1ffff) - 65536
    want_b = s16((ma * 28378) >> 15)
    ok = np.zeros(len(P), bool)
    ok[2:] = (seg[2:] == seg[1:-1]) & (seg[2:] == seg[:-2])
    wrong = ok & (want_b != ib)
    first = None
    if wrong.any():
        i = np.nonzero(wrong)[0][0]
        first = f"clock {cyc[i]}: battery current {ib[i]}, by sqrt 3 / 2 (vd id + vq iq) {want_b[i]}"
    res["cut=batt"] = (int(wrong.sum()), int(ok.sum()), first)
    return res, dict(cut_low=int((cut < 32768).sum()), cut_zero=int((cut == 0).sum()))


def fw_max(a8, imax):
    return np.minimum(np.asarray(a8) * 198, np.maximum(0, imax - 1024))


def check_fw(log):
    F = log.ev["F"]
    P = log.P
    wrong, checked, first = 0, 0, None
    recent = []                                      # (clock, fw_max) of the settings in force lately
    for c, idfw, a8, imax in F:
        if c <= 8:
            continue
        recent.append((c, int(fw_max(a8, imax))))
        recent = [x for i, x in enumerate(recent) if i == len(recent) - 1 or recent[i + 1][0] > c - 2 * PERIOD - 300]
        allowed = max(m for _, m in recent)
        checked += 1
        if idfw > 0 or idfw < -allowed:
            wrong += 1
            first = first or f"clock {c}: id_fw {idfw} with the limit {a8} A (fw_max {int(fw_max(a8, imax))}; allowed {-allowed} to 0)"
    notes = dict(fw_changes=checked)
    if len(P) >= 3:
        cyc, idfw, aux, vd, vq, run = (log.p(n) for n in ("cyc", "idfw", "aux", "vd", "vq", "run"))
        seg = log.seg()
        a8, imax = log.p("fw_amps"), log.p("imax")
        avd, avq = np.abs(vd), np.abs(vq)
        vmag = np.maximum(avd, avq) + (np.minimum(avd, avq) >> 2) + (np.minimum(avd, avq) >> 3)
        nxt = np.clip(idfw + ((31130 - vmag) >> 5), -fw_max(a8, imax), 0)
        want = np.where((run[:-1] == 1) & (run[1:] == 1) & (a8[:-1] != 0), nxt[:-1], 0)
        fc = np.array([c for c, _, _, _ in F], dtype=np.int64)
        # leave out a period in which the setting changed between two readings (the scripts change it at a reading)
        a8f = np.array([a for _, _, a, _ in F], dtype=np.int64)
        chg = fc[1:][a8f[1:] != a8f[:-1]]
        inside = np.zeros(len(P) - 1, bool)
        for c in chg:
            i = int(np.searchsorted(cyc, c))
            if 0 < i < len(P) and cyc[i] != c:
                inside[i - 1] = True
        same = (seg[:-1] == seg[1:]) & ~inside
        bad = same & (want != idfw[1:])
        if bad.any():
            i = np.nonzero(bad)[0][0]
            first = first or (f"clock {cyc[i + 1]}: id_fw {idfw[i + 1]}, the rule gives {want[i]} (id_fw {idfw[i]}, "
                              f"vd {vd[i]}, vq {vq[i]}, limit {a8[i]} A)")
        wrong += int(bad.sum())
        checked += int(same.sum())
        notes["fw_low"] = int((idfw < 0).sum())
        notes["fw_floor"] = int(((idfw == -fw_max(a8, imax)) & (idfw < 0)).sum())
    return {"id_fw": (wrong, checked, first)}, notes


def check_brake(log):
    P = log.P
    if len(P) < 3:
        return {"brake": (0, 0, None)}, {}
    cyc, st, want, rate, age, d, run = (log.p(n) for n in ("cyc", "m4state", "m4want", "rate", "rateage", "dir", "run"))
    sign = np.sign(rate) * np.where(d == 1, -1, 1)
    exp = -I_BRAKE * sign
    rows = (st == 2) & (age >= 3)
    rows[:2] = False
    quick = rows & (np.abs(rate) >= 512)
    slow = rows & (np.abs(rate) < 512) & (rate != 0)
    still = rows & (rate == 0)
    wrong = (quick & (want != exp)) | (slow & (want != exp) & (want != 0)) | (still & (want != 0))
    first = None
    if wrong.any():
        i = np.nonzero(wrong)[0][0]
        first = (f"clock {cyc[i]}: the encoder turning at {rate[i] / 256:.1f} counts a period, dir = {d[i]}: the torque asked "
                 f"for is {want[i]}, the rule gives {exp[i]}")
    notes = {f"brake_{'fwd' if s > 0 else 'back'}_dir{k}": int((quick & (sign == s) & (d == k)).sum()) for s in (1, -1) for k in (0, 1)}
    notes["brake_slow"] = int(slow.sum())
    notes["brake_still"] = int(still.sum())
    return {"brake": (int(wrong.sum()), int(rows.sum()), first)}, notes


def check_trip(log):
    T = [(c, v) for c, v in log.ev["T"]]
    S = [(c, v) for c, v in log.ev["S"]]
    G = [(c, v) for c, v in log.ev["G"]]
    E = [(c, (a, z)) for c, a, z, *_ in log.ev["E"]]
    K = [c for c, st in log.ev["K"] if st == 0 and at(log.rst, c) == 0]
    highs = [(c, G[i + 1][0] - 1 if i + 1 < len(G) else log.end) for i, (c, v) in enumerate(G) if v == 1]   # [first, last]
    cyc = log.p("cyc") if len(log.P) else np.zeros(0, np.int64)
    fast = log.p("fast") if len(log.P) else np.zeros(0, np.int64)
    stop = [0, 0, None]
    go = [0, 0, None]
    notes = {}
    worst = (0, "")
    for i, (ct, v) in enumerate(T):
        if v != 1 or ct == 0:
            continue
        cf = T[i + 1][0] if i + 1 < len(T) else log.end                  # the first clock it is low again
        on = at(S, ct + 2) != 0 or any(ct + 2 < c <= cf + 1 and s != 0 for c, s in S)
        end = cf + 1
        if on:
            k = bisect.bisect_right(K, ct + 2)
            end = max(end, K[k] if k < len(K) else log.end)
        r = bisect.bisect_right(log.resets, ct)
        if r < len(log.resets):
            end = min(end, log.resets[r])
        begin = ct + N_STOP
        # the state the trip found
        st = at(S, ct + 2)
        a, z = at(E, ct + 2, (0, 0))
        j = int(np.searchsorted(cyc, ct)) - 1
        f = int(fast[j]) if j >= 0 else 0
        kind = "off" if st == 0 else ("wake" if not a else "zero" if not z else "running") if st == 1 else \
            ("braking" if f else "ramp") if a and z else "ramp before the loop began"
        notes["trip_" + kind] = notes.get("trip_" + kind, 0) + 1
        stop[1] += 1
        go[1] += 1
        last = None
        started = None
        for n, (h0, h1) in enumerate(highs):
            if h1 < begin or h0 > end:
                continue
            last = min(h1, end)
            prev_off = highs[n - 1][1] + 1 if n > 0 else 0
            if h0 >= begin and h0 - prev_off >= PERIOD and started is None:
                started = h0
        where = f"{log.name}: trip at clock {ct}, the channel {kind}"
        if last is not None:
            stop[0] += 1
            stop[2] = stop[2] or (f"{where}: a gate command is still high {last - ct:,} clocks "
                                  f"({(last - ct) * 27.8e-6:.2f} ms) after the trip; allowed {N_STOP}")
            if last - ct > worst[0]:
                worst = (last - ct, where)
        if started is not None:
            go[0] += 1
            go[2] = go[2] or (f"{where}: the PWM starts {started - ct:,} clocks ({(started - ct) * 27.8e-6:.2f} ms) "
                              f"AFTER the trip, with no clear-faults command")
    notes["trip_worst"] = worst
    return {"trip-stop": tuple(stop), "trip-go": tuple(go)}, notes


def check_reset_pulse(log):
    trig = sorted([c for (c,) in log.ev["Z"]] + [c for c, st in log.ev["K"] if st == 0 and at(log.rst, c) == 0])
    want = set()
    for t in trig:
        r = bisect.bisect_right(log.resets, t)
        stop = log.resets[r] if r < len(log.resets) else 1 << 60       # reset takes the pulse away from the clock after
        want.update(c for c in range(t + 1, t + 1 + PULSE) if c <= stop and c < log.end)
    R = log.ev["R"]
    got = set()
    for i, (c, v) in enumerate(R):
        if v == 1:
            got.update(range(c, R[i + 1][0] if i + 1 < len(R) else log.end))
    diff = sorted(got ^ want)
    first = None
    if diff:
        c = diff[0]
        first = (f"{log.name}: clock {c}: trip_reset is {'high' if c in got else 'low'}, the rule says "
                 f"{'high' if c in want else 'low'} (safety state {at([(a, b) for a, b in log.ev['S']], c)})")
    busy = sum(1 for c, st in log.ev["K"] if st != 0)
    return {"reset-pls": (len(diff), len(trig), first)}, dict(rp_clear=len(trig) - len(log.ev["Z"]), rp_reset=len(log.ev["Z"]), rp_busy=busy)


def check_zero(log):
    P = log.P
    if len(P) < 3:
        return {"zero": (0, 0, None)}, {}
    cyc, run, awake, zeroed, zn, count, zcount = (log.p(n) for n in ("cyc", "run", "awake", "zeroed", "zn", "count", "zcount"))
    d = np.stack([log.p("d0"), log.p("d1"), log.p("d2")], axis=1)
    z = np.stack([log.p("za"), log.p("zb"), log.p("zc")], axis=1)
    seg = log.seg()
    wrong, checked, first = 0, 0, None
    notes = dict(zero_given_up=0, zero_done=0)
    acc = np.zeros(3, np.int64)
    for k in range(len(P) - 1):
        if not (run[k] and awake[k]):
            acc[:] = 0
            continue
        if zeroed[k] or seg[k] != seg[k + 1] or not run[k + 1]:
            continue
        checked += 1
        why = None
        if not awake[k + 1]:
            # A hardware trip now aborts the ADC/driver transaction before
            # safety drops run. Verify the abandoned accumulator was cleared.
            if zeroed[k + 1] or zn[k + 1] != 0:
                why = "driver disabled during calibration, accumulator still active"
            acc[:] = 0
        elif count[k] != zcount[k]:
            notes["zero_given_up"] += 1
            if not zeroed[k + 1] or (z[k + 1] != z[k]).any():
                why = (f"the count is {count[k]}, it began at {zcount[k]}: the measurement should be given up and the zeros "
                       f"left at {z[k].tolist()}; zeroed = {zeroed[k + 1]}, zeros {z[k + 1].tolist()}")
        elif zn[k] == ZERO_SKIP + 31:
            notes["zero_done"] += 1
            mean = (acc + d[k]) >> 1
            if not zeroed[k + 1] or (z[k + 1] != mean).any():
                why = f"the 40th reading: zeros {z[k + 1].tolist()}, the mean of the last 32 readings x 16 is {mean.tolist()}"
        else:
            if zn[k] >= ZERO_SKIP:
                acc += d[k]
            if zeroed[k + 1] or zn[k + 1] != zn[k] + 1 or (z[k + 1] != z[k]).any():
                why = f"reading {zn[k]} with the encoder still: zeroed = {zeroed[k + 1]}, reading number {zn[k + 1]}"
        if why:
            wrong += 1
            first = first or f"{log.name}: clock {cyc[k + 1]}: {why}"
    return {"zero": (wrong, checked, first)}, notes


def check_reach(log, untils):
    U = log.ev["U"]
    wrong, first = 0, None
    for i, (tag, must) in enumerate(untils):
        ok = i < len(U) and U[i][1][2] == "1"
        if must and not ok:
            wrong += 1
            first = first or f"{log.name}: never reached: {tag}" + (f" (waited until clock {U[i][0]})" if i < len(U) else " (the run ended first)")
    return {"reach": (wrong, len(untils), first)}, {}


CHECKS = ["limit", "limit=m", "cut", "cut=batt", "id_fw", "brake", "trip-stop", "trip-go", "reset-pls", "zero", "mul-ok", "reach"]


# ---------------------------------------------------------------------------------------------------------------
# The points worked by hand: (words, got, wanted, tolerance, the working)
# ---------------------------------------------------------------------------------------------------------------
def pts_batt(log):
    out = []
    cut, ib = log.p("cut"), log.p("ibatt")

    def mean(name, col, n=50):
        i = log.mark(name)
        return float(np.mean(col[i - n:i])) if i is not None and i >= n else float("nan")

    out.append(("battery current with no limit (mean of 50 periods)", mean("free", ib), 4624, 0.02,
                "vq = 20 counts x 7 pairs x 8 x kff 4000 / 256 = 17500; 17500 x 10000 / 32768 = 5340; x 28378 / 32768"))
    out.append(("battery current held at the limit of 2000", mean("lim1", ib), 2000, 0.03, "the limit, register 30"))
    out.append(("cut while held", mean("lim1", cut), 14173, 0.05, "2000 / 4624 x 32768"))
    i = log.mark("lim1")
    out.append(("cut 9 periods after the limit is taken away", int(cut[i + 9]) if i is not None else None, 32768, 0,
                "room 32767 / 8 = 4095 a period; 32768 / 4095 = 8.002, so 9 periods from any value"))
    out.append(("charging current held at the limit of 1500", mean("lim2", ib), -1500, 0.03, "the limit, register 31"))
    out.append(("cut while held", mean("lim2", cut), 10630, 0.05, "1500 / 4624 x 32768"))
    i = log.mark("lim2")
    out.append(("cut 9 periods after that limit is taken away", int(cut[i + 9]) if i is not None else None, 32768, 0, "as above"))
    return out


def pts_fw(log):
    idfw = log.p("idfw")

    def v(name):
        i = log.mark(name)
        return int(idfw[i]) if i is not None else None
    return [("id_fw with 40 A allowed and the voltage at its limit", v("deep"), -7920, 0, "40 x 198: 39.9 A"),
            ("id_fw once the voltage is small again", v("back"), 0, 0, "31130 / 32 = 972 a period back up, held at 0"),
            ("id_fw with 200 A allowed", v("wide"), -12879, 0, "200 x 198 = 39600, held at 13903 - 1024 = 12879"),
            ("id_fw when the limit is lowered back to 40 A", v("narrow"), 0, 0, "back up at 972 a period"),
            ]


def pts_brake(log):
    out = []
    st, ref, want, d = log.p("state"), log.p("iqref"), log.p("m4want"), log.p("dir")
    for name, sgn, what in [("brk+", 1, "stop asked for, encoder forwards"), ("brk-", -1, "encoder backwards"),
                            ("brk0", 0, "encoder still"), ("lost-", -1, "link lost, encoder backwards"),
                            ("lost+", 1, "link lost, encoder forwards")]:
        i = log.mark(name)
        if i is None:
            out.append((what, None, 0, 0, "the run did not get there"))
            continue
        e = sgn * (-1 if d[i] else 1)
        out.append((f"{what}: safety state", int(st[i]), 2, 0, "still ramping: field weakening is at work"))
        if not sgn:
            # The merged protections leave fast braking after two periods.
            # At period 12 the ordinary 60-count ramp has taken ten steps.
            out.append((f"{what}: request before safety ramp", int(want[i]), 0, 0, "no speed: no braking requested"))
            out.append((f"{what}: remaining current after 12 ticks", int(ref[i]), (I_BRAKE-10*60)*(-1 if d[i] else 1),
                        0, "ten 60-count steps from the last braking target"))
            continue
        out.append((f"{what}: the loop's torque target", int(ref[i]), -I_BRAKE * e, 0,
                    f"electrical speed {'+' if e > 0 else '-' if e < 0 else '0'}: {'-' if e > 0 else '+'}10 A = 1986" if e else "no speed: no braking"))
    i = log.mark("torque_zero")
    out.append(("encoder held still after link loss", int(ref[i]) if i is not None else None, 0, 0,
                "42 ticks exceeds 2 plus ceil(1986 / 60)"))
    # The field current, unlike torque, can be as large as the 40 A
    # field-weakening setting. The bridge waits for BOTH axes to ramp.
    i = log.mark("rested")
    for axis in ("idref", "iqref"):
        out.append((f"{axis} after rest", int(log.p(axis)[i]) if i is not None else None, 0, 0,
                    "140 ticks exceeds 2 + ceil(40 x 198 / 60) + 1"))
    out.append(("bridge off after link loss and rest", int(st[i]) if i is not None else None, 0, 0, "both targets zero"))
    return out


def pts_zero(log):
    z = np.stack([log.p("za"), log.p("zb"), log.p("zc")], axis=1)
    E = log.ev["E"]
    out = []

    def zs(name):
        i = log.mark(name)
        return z[i].tolist() if i is not None else None
    out.append(("zeros after a start with the encoder still, codes 2040, 2055, 2048", zs("still"), [32640, 32880, 32768], 0, "code x 16"))
    for mv, done, what in [("move+", "moved+", "one count forwards at reading 20"), ("move-", "moved-", "one count back at reading 35")]:
        c = log.mark_clock(mv)
        rise = [e[0] for e in E if e[0] > (c or 0) and e[1] == 1 and e[2] == 1]
        out.append((f"{what}: clocks until the measurement is given up", rise[0] - c if c is not None and rise else None,
                    (0, PERIOD + 9), "range", "by the next reading: at most one period, and 9 clocks for the count of one step"))
        out.append((f"{what}: zeros kept", zs(done), [32640, 32880, 32768] if mv == "move+" else [32000, 33600, 32960], 0,
                    "those of the start before"))
    out.append(("five counts during the WAKE period, then still: zeros, codes 2000, 2100, 2060", zs("wakemove"),
                [32000, 33600, 32960], 0, "code x 16: measured, not given up"))
    i = log.mark("turning")
    out.append(("encoder turning from the start: given up within 4 periods, zeros kept",
                [int(log.p("zeroed")[i])] + z[i].tolist() if i is not None else None, [1, 32000, 33600, 32960], 0,
                "those of the last measurement that finished"))
    return out


def pts_mulok(log):
    run, status = log.p("run"), log.p("status")
    i, j = log.mark("never"), log.mark("runs")
    out = [("periods running in 300 with the shared self-check not passed", int(run[:i].sum()) if i is not None else None, 0, 0, "never"),
           ("status bit 10 then", int((status[i - 1] >> 10) & 1) if i else None, 1, 0, "set"),
           ("status bit 10 once it has passed", int((status[j] >> 10) & 1) if j is not None else None, 0, 0, "clear"),
           ("running then", int(run[j]) if j is not None else None, 1, 0, "the bridge starts")]
    return out


def judge_point(got, want, tol):
    if got is None or (isinstance(got, float) and got != got):
        return False
    if tol == "range":
        return want[0] <= got <= want[1]
    if tol == 0:
        return got == want
    return abs(got - want) <= tol * abs(want)


# ---------------------------------------------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------------------------------------------
def scenarios(seed, small=False):
    """name -> (script maker taking the head lines, which checks apply, points by hand)"""
    k = 4 if small else 1
    return {
        "wl": (lambda h: sc_wl(seed, h, 400 // (8 if small else 1), 200), ["limit"], None),
        "batt": (lambda h: sc_batt(seed, h, 60 // k), ["limit", "cut", "fw", "brake", "zero"], pts_batt),
        "fw": (lambda h: sc_fw(seed, h, 60 // k), ["limit", "cut", "fw", "brake", "zero"], pts_fw),
        "brake0": (lambda h: sc_brake(seed, h, 0, 40 // k), ["limit", "cut", "fw", "brake", "zero"], pts_brake),
        "brake1": (lambda h: sc_brake(seed, h, 1, 40 // k), ["limit", "cut", "fw", "brake", "zero"], pts_brake),
        "tripd": (lambda h: sc_tripd(h), ["limit", "cut", "fw", "trip", "zero"], None),
        "tripr0": (lambda h: sc_tripr(seed, h, 10 // (2 if small else 1)), ["limit", "cut", "fw", "trip", "zero"], None),
        "tripr1": (lambda h: sc_tripr(seed + 1, h), ["limit", "cut", "fw", "trip", "zero"], None),
        "tripr2": (lambda h: sc_tripr(seed + 2, h), ["limit", "cut", "fw", "trip", "zero"], None),
        "tripr3": (lambda h: sc_tripr(seed + 3, h), ["limit", "cut", "fw", "trip", "zero"], None),
        "reset": (lambda h: sc_reset(seed, h, 150 // k), ["limit"], None),
        "zero": (lambda h: sc_zero(seed, h, 30 // k), ["limit", "cut", "zero"], pts_zero),
        "mulok": (lambda h: sc_mulok(h), ["limit", "cut", "zero"], pts_mulok),
    }


def one_run(job):
    """Run one script on one build; return (tag, scenario, results, notes, points)."""
    tag, scen, exe, cwd, work, seed, head, small = job
    t_run = time.time()
    make, which, pts = scenarios(seed, small)[scen]
    sc = make(head)
    path = pathlib.Path(work) / f"{tag}_{scen}.txt"
    path.write_text(sc.text())
    r = subprocess.run([exe, str(path)], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"the harness stopped on {path}: {r.stderr[-500:]}")
    (pathlib.Path(work) / f"{tag}_{scen}.log").write_text(r.stdout)
    log = Log(r.stdout)
    log.name = sc.name
    res, notes = {}, {}
    fns = [check_reset_pulse, lambda lg: check_reach(lg, sc.untils)]
    fns += [f for key, f in (("limit", check_limit), ("cut", check_cut), ("fw", check_fw), ("brake", check_brake),
                             ("trip", check_trip), ("zero", check_zero)) if key in which]
    for f in fns:
        a, b = f(log)
        res.update(a)
        notes.update(b)
    points = pts(log) if pts else []
    if scen == "mulok":
        bad = [p for p in points if not judge_point(p[1], p[2], p[3])]
        res["mul-ok"] = (len(bad), len(points), f"{bad[0][0]}: {bad[0][1]}, expected {bad[0][2]}" if bad else None)
    with open(pathlib.Path(work) / "times.txt", "a") as f:
        f.write(f"{tag} {scen} {log.end} clocks {time.time() - t_run:.1f} s\n")
    return tag, scen, sc.name, res, notes, points, log.end


def build(rtl_dir, objdir, verilator, planted):
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator")) if (V / "bin/verilator").exists() else None
    cmd = [str(verilator), "--cc", "--exe", "--build", "-j", "4", "-Wno-fatal", "--public-flat-rw", "-CFLAGS",
           "-O2 -DPLANTED" if planted else "-O2", "--top-module", "channel_core", "-Mdir", str(objdir), "-y", str(rtl_dir),
           str(rtl_dir / "channel_core.v"), str(rtl_dir / "pwm3.v"), str(HARNESS), "-o", "t"]
    b = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if b.returncode:
        raise RuntimeError(f"Verilator could not build {rtl_dir}:\n{b.stdout[-1500:]}\n{b.stderr[-1500:]}")
    return str(objdir / "t")


PLANT_RUNS = {1: "wl", 2: "wl", 3: "wl", 4: "batt", 5: "batt", 6: "batt", 7: "fw", 8: "fw", 9: "fw", 10: "brake0",
              11: "brake1", 12: "tripd", 13: "reset", 14: "reset", 15: "zero", 16: "tripd", 17: "mulok", 18: "tripd", 19: "reset"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rtl", help="a directory with channel_core.v and the eight files it needs (default: copied from the repository now)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--no-planted", action="store_true")
    ap.add_argument("--work", help="a directory to build in and keep (default: a temporary one, removed)")
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 2))
    a = ap.parse_args()
    verilator = V / "bin/verilator" if (V / "bin/verilator").exists() else shutil.which("verilator")
    if not verilator:
        print("not run: Verilator is not installed")
        return 2
    t0 = time.time()
    tmp = None
    if a.work:
        work = pathlib.Path(a.work).resolve()
        work.mkdir(parents=True, exist_ok=True)
    else:
        tmp = tempfile.TemporaryDirectory(prefix="channel_core_props_")
        work = pathlib.Path(tmp.name)
    # a copy of the modules, so that an edit to the repository in the middle of the run changes nothing here
    real = work / "rtl_real"
    real.mkdir(exist_ok=True)
    srcs = [(pathlib.Path(a.rtl) / n) for n in DUAL + TRIAL] if a.rtl else \
        [REPO / "fpga/dual/rtl" / n for n in DUAL] + [REPO / "fpga/trial/rtl" / n for n in TRIAL]
    for src in srcs:
        if not src.exists():
            print(f"not run: {src} is missing")
            return 2
        shutil.copyfile(src, real / src.name)
    text = (real / "channel_core.v").read_text()
    sha = hashlib.sha256(text.encode()).hexdigest()
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "fpga/dual/rtl/channel_core.v"],
                           capture_output=True, text=True).stdout.strip()
    print(f"channel_core.v copied {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} from {srcs[0].parent}: sha256 {sha[:16]}"
          + ("" if a.rtl else f", git {head}{' with changes not committed' if dirty else ''}") + f"; seed {a.seed}")
    planted = not a.no_planted
    if planted:
        ptext = text
        for num, _, _, old, new in [(0, 0, 0, DECL_OLD, DECL_NEW)] + PLANTED:
            if old is None:
                continue
            if num == 18:
                new = new.replace("    reg [7:0] plant; reg fixon;\n", "")
            if text.count(old) != 1:
                print(f"not run: the line for planted fault {num} is not in channel_core.v exactly once: {old}")
                return 2
            ptext = ptext.replace(old, new)
            if num == 18:
                ptext = ptext.replace(".run(run && awake && !halt), .cmp_a(cmp_a)",
                                      ".run(plant == 8'd18 ? late_gate : (run && awake && !halt)), .cmp_a(cmp_a)")
        if text.count(PROPOSED[0]) != 1:
            print("not run: the line the proposed change is made to is not in channel_core.v exactly once")
            return 2
        pdir = work / "rtl_planted"
        pdir.mkdir(exist_ok=True)
        for src in srcs:
            shutil.copyfile(real / src.name, pdir / src.name)
        (pdir / "channel_core.v").write_text(ptext)
    fails = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        b_real = pool.submit(build, real, work / "obj_real", verilator, False)
        b_plant = pool.submit(build, pdir, work / "obj_planted", verilator, True) if planted else None
        exe = b_real.result()
        jobs = [("real", sc, exe, str(real), str(work), a.seed, [], False) for sc in scenarios(a.seed)]
        if planted:
            pexe = b_plant.result()
            for num, *_ in PLANTED:
                jobs.append((f"p{num}", PLANT_RUNS[num], pexe, str(pdir), str(work), a.seed,
                             [f"set plant {num}"] + (["set fix 1"] if num in ON_FIX else []), True))
            jobs += [("fix", sc, pexe, str(pdir), str(work), a.seed, ["set fix 1"], False) for sc in ("tripd", "tripr0", "tripr1", "tripr2", "tripr3")]
            jobs += [("p0", sc, pexe, str(pdir), str(work), a.seed, [], True) for sc in sorted(set(PLANT_RUNS.values()))]
        results = list(pool.map(one_run, jobs))

    def gather(tag, only=None):
        tot = {k: [0, 0, None] for k in CHECKS}
        notes = {}
        for t, scen, _, res, nt, _, _ in results:
            if t != tag or (only and scen != only):
                continue
            for k, (n, cov, first) in res.items():
                tot[k][0] += n
                tot[k][1] += cov
                tot[k][2] = tot[k][2] or first
            for k, v in nt.items():
                if k == "trip_worst":
                    notes[k] = max(notes.get(k, (0, "")), v)
                elif k in ("worst", "worst_abs"):
                    notes[k] = max(notes.get(k, -1e9), v)
                else:
                    notes[k] = notes.get(k, 0) + v
        return tot, notes

    tot, nt = gather("real")
    clocks = sum(r[6] for r in results if r[0] == "real")
    print(f"channel_core.v with stand-ins for the converters and the encoder: {len(scenarios(a.seed))} runs, {clocks:,} clocks "
          f"({clocks / PERIOD:,.0f} PWM periods)")
    what = {
        "limit": "iq_asked within the winding limit rule",
        "limit=m": "iq_asked = a bit-for-bit model of the rule",
        "cut": "cut within 0 .. 1.0 at every clock, and = cut + room / 8 each period",
        "cut=batt": "battery current figure = sqrt 3 / 2 (vd id + vq iq)",
        "id_fw": "id_fw within [-fw_max, 0], and = id_fw + (31130 - voltage) / 32 each period",
        "brake": "braking torque has the sign opposite to the electrical speed",
        "trip-stop": f"all six commands low from {N_STOP} clocks after a trip until clear-faults",
        "trip-go": "the PWM never starts after a trip until clear-faults",
        "reset-pls": "trip_reset high for 8 clocks after reset and after clear_fault with the bridge off, only",
        "zero": "zero measurement given up when the encoder moves, else the mean of 32 readings",
        "mul-ok": "no run unless the shared multiplier's self-check has passed",
        "reach": "every run reached the states its script waited for",
    }
    unit = {"limit": "requests", "limit=m": "requests", "cut": "periods", "cut=batt": "periods", "id_fw": "changes and periods",
            "brake": "periods stopping", "trip-stop": "trips", "trip-go": "trips", "reset-pls": "resets and clear-faults",
            "zero": "readings in a measurement", "mul-ok": "points", "reach": "waits"}
    g = nt.get
    extra = {
        "limit": (f"; none allowed {g('none', 0):,}, cut back beside a small id {g('big', 0):,}, beside a large id {g('small', 0):,}, "
                  f"let through {g('passed', 0):,}; true current at most {g('worst', 0):.4f} x i_max (by hand 1 / 0.9723 = 1.0285, "
                  f"and 2 counts of rounding)"),
        "limit=m": f"; {g('ident', 0):,} of them with identify.v's own request passed through",
        "cut": f"; cut below 1.0 in {g('cut_low', 0):,} periods, at 0 in {g('cut_zero', 0):,}",
        "id_fw": f"; id_fw at work in {g('fw_low', 0):,} periods, at its limit in {g('fw_floor', 0):,}",
        "brake": (f"; forwards {g('brake_fwd_dir0', 0)} (dir 0) {g('brake_fwd_dir1', 0)} (dir 1), backwards {g('brake_back_dir0', 0)} "
                  f"(dir 0) {g('brake_back_dir1', 0)} (dir 1), under 2 counts a period {g('brake_slow', 0)}, still {g('brake_still', 0)}"),
        "trip-stop": "; found the channel: " + ", ".join(f"{k[5:]} {v}" for k, v in sorted(nt.items()) if k.startswith("trip_") and k != "trip_worst"),
        "reset-pls": f"; {g('rp_reset', 0)} resets, {g('rp_clear', 0)} clear-faults taken, {g('rp_busy', 0)} clocks of clear_fault with the bridge on (no pulse due)",
        "zero": f"; given up {g('zero_given_up', 0)} times, finished {g('zero_done', 0)} times",
    }
    need = {"limit": ("none", "big", "small", "passed"), "cut": ("cut_low", "cut_zero"), "id_fw": ("fw_low", "fw_floor"),
            "brake": ("brake_fwd_dir0", "brake_fwd_dir1", "brake_back_dir0", "brake_back_dir1", "brake_slow", "brake_still"),
            "trip-stop": ("trip_off", "trip_wake", "trip_zero", "trip_running", "trip_ramp", "trip_braking"),
            "reset-pls": ("rp_clear", "rp_busy"), "zero": ("zero_given_up", "zero_done")}
    for k in CHECKS:
        n, cov, first = tot[k]
        ok = n == 0 and cov > 0
        missing = [x for x in need.get(k, ()) if not g(x, 0)]
        if missing:
            ok = False
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {k:9s} {what[k]}: {n} wrong of {cov:,} {unit[k]}{extra.get(k, '')}")
        if first:
            print(f"             first: {first}")
        if k == "trip-stop" and nt.get("trip_worst", (0, ""))[0]:
            w = nt["trip_worst"]
            print(f"             longest: {w[0]:,} clocks ({w[0] * 27.8e-6:.1f} ms) -- {w[1]}")
        if missing:
            print(f"             THE RUNS NEVER GOT TO: {', '.join(missing)}")
    print("  points worked by hand:")
    for t, scen, name, _, _, points, _ in results:
        if t != "real" or not points or scen == "mulok":
            continue
        print(f"    {name}")
        for label, got, want, tol, why in points:
            ok = judge_point(got, want, tol)
            fails += not ok
            gs = f"{got:.0f}" if isinstance(got, float) else f"{got}"
            ws = f"{want[0]} to {want[1]}" if tol == "range" else f"{want}" + (f" within {tol * 100:.0f} %" if tol else "")
            print(f"      {'PASS' if ok else 'FAIL'}  {label}: {gs}, by hand {ws} ({why})")
    if planted:
        if tot["trip-stop"][0] or tot["trip-go"][0]:
            ftot, fnt = gather("fix")
            print("  with the proposed change (pwm3's run input: run && awake && !t2 && !tripped), the same trip scripts:")
            for k in ("trip-stop", "trip-go", "reach"):
                n, cov, first = ftot[k]
                ok = n == 0 and cov > 0
                print(f"    {'pass' if ok else 'STILL FAILS'}  {k:9s} {n} wrong of {cov:,} {unit[k]}")
                if first:
                    print(f"             first: {first}")
        print("  planted faults (one line of channel_core.v changed; the named check must fail on it, and pass on the "
              "same short run without the fault):")
        for num, check, title, _, _ in PLANTED:
            ptot, _ = gather(f"p{num}")
            btot, _ = gather("fix" if num in ON_FIX else "p0", PLANT_RUNS[num])
            caught = ptot[check][0] > 0
            clean = btot[check][0] == 0 and btot[check][1] > 0
            ok = caught and clean
            fails += not ok
            others = [k for k in CHECKS if k != check and ptot[k][0] > 0 and btot[k][0] == 0]
            print(f"    {'PASS' if ok else 'FAIL'}  {check:9s} {title}: {ptot[check][0]:,} wrong of {ptot[check][1]:,}"
                  + (f" (also caught by {', '.join(others)})" if others else "")
                  + ("" if clean else "  -- BUT THE CHECK DOES NOT PASS WITHOUT THE FAULT EITHER"))
    print(f"{'FAIL' if fails else 'PASS'}: {fails} failing line(s); {time.time() - t0:.0f} s")
    if tmp:
        tmp.cleanup()
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
