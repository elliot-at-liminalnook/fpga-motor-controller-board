#!/usr/bin/env python3
"""Trial build of one channel's fast logic for the iCE40UP5K: does it fit, and does it do what the hand sums say?

board/channel/fpga-plan.md, step 1. Two halves:
  1. SIMULATION (Icarus Verilog): the design in rtl/ drives a model of the motor, held still, through tb.v. Each
     result is compared with a figure worked out here by hand, and fails if they differ by more than the stated
     tolerance.
  2. BUILD (yosys, nextpnr-ice40): the same design is placed and routed for the iCE40UP5K in its 48-pin package.
     Fails if it takes more than 80 % of the logic cells, or cannot run at the clock with 10 % in hand on any of
     four placements ("seeds": the placer starts from a different random arrangement each time).

Not covered: listed in README.md. The big ones: the converter's real protocol and timing, a turning motor, and
everything on the "left out" list.

usage: check.py [--rtl DIR] [--skip-build]
"""
import math
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RTL = sys.argv[sys.argv.index("--rtl") + 1] if "--rtl" in sys.argv else os.path.join(HERE, "rtl")
SKIP_BUILD = "--skip-build" in sys.argv
CAP = ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=2500M", "-p", "MemorySwapMax=0"]
FILES = ["trial_top.v", "pwm3.v", "adc_spi.v", "quad_enc.v", "uart.v", "foc_core.v", "safety.v", "regs.v"]

# ---- the trial's numbers (rtl/trial_top.v, tb.v). PLACEHOLDER means nobody has chosen it yet.
CLK = 36e6                  # Hz                                                              PLACEHOLDER
HALF = 900                  # PWM counter top: 36 MHz / (2 x 900) = 20 kHz
DEAD = 15                   # clocks asked for; the logic gives DEAD + 1 (one clock to notice the timer is at zero)
V_BUS, R, L = 50.4, 0.039, 16e-6     # V; ohm and H per phase, ODrive D5065 (docs/system-map.md)
FS_I = 165.0                # A at converter full scale: 1.65 V / (gain 20 x 0.5 mohm)        PLACEHOLDER
FS_V = V_BUS / 2            # V that "1.0" means for a phase voltage
BANDWIDTH = 1000.0          # Hz, current loop                                                PLACEHOLDER
I_TARGET = 30.0             # A
TIMEOUT, RAMP_STEP, TRIP_N = 40, 60, 3        # as tb.v sets them (TIMEOUT is short there to keep the run short)
I_TRIP = 15887 / 32768 * FS_I                 # 80 A
Q15 = 32768.0
T_PWM = 2 * HALF / CLK

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def simulate(folder, dead, scenario):
    """Compile and run tb.v; return (records, events)."""
    out = os.path.join(folder, "tb.vvp")
    subprocess.run(["iverilog", "-g2005", "-o", out, f"-Ptb.DEAD={dead}", f"-Ptb.SCENARIO={scenario}",
                    os.path.join(HERE, "tb.v")] + [os.path.join(RTL, f) for f in FILES], check=True)
    subprocess.run(CAP + ["vvp", "-n", out], cwd=folder, check=True, stdout=subprocess.DEVNULL, timeout=600)
    recs, events = [], []
    for line in open(os.path.join(folder, "tb.log")):
        w = line.split()
        if w[0] == "REC":
            v = [int(x) for x in w[1:18]] + [float(x) for x in w[18:21]]
            recs.append(dict(zip("n ia ib ic angle sin cos id iq vd vq ca cb cc id_ref iq_ref state ra rb rc".split(), v)))
        else:
            events.append((w[1], [float(x) for x in w[2:]]))
    return recs, events


def first(events, name, after=-1):
    return next((v for n, v in events if n == name and v[0] > after), None)


def sat(x):
    return max(-32768, min(32767, x))


# ---------------------------------------------------------------------------------------------------------------
print("Trial build, part 1: simulation against a motor held still")
work = tempfile.mkdtemp(prefix="fpga_trial_")
import atexit, shutil  # noqa: E401,E402
atexit.register(shutil.rmtree, work, True)     # /tmp is held in memory on this machine: leave nothing behind
with open(os.path.join(RTL, "sin1024.hex")) as f:
    table = [int(x, 16) for x in f.read().split()]
report(len(table) == 1024 and all(abs((t - 65536 if t > 32767 else t) - 32767 * math.sin(2 * math.pi * i / 1024)) <= 0.5
                                   for i, t in enumerate(table)),
       "sine table: 1024 entries, each within half a step of 32767 x sin")
for name in ("sin1024.hex",):
    open(os.path.join(work, name), "w").write(open(os.path.join(RTL, name)).read())
recs, events = simulate(work, DEAD, 0)
stalled = any(n == "timed_out" for n, _ in events)
report(not stalled, "the simulation ran to its end (the design did not stall)")
if stalled:
    print("TRIAL CHECKS FAILED.")
    sys.exit(1)

# 1. The arithmetic, period by period, against the same sums in floating point.
#    Tolerances: 6 steps of 32768 on a current (0.03 A) and a voltage, 2 counts on a compare value. The fixed-point
#    sums drop the bits below one step after every multiply, and there are up to five multiplies in a row.
worst = {"current": 0.0, "voltage": 0.0, "compare": 0.0}
integ = [0.0, 0.0]
kp, ki = 2696 / 4096, 2629 / Q15
for r in recs:
    th = 2 * math.pi * (r["angle"] >> 6) / 1024                  # the table has 1024 entries: the angle is cut to 10 bits
    s, c = math.sin(th), math.cos(th)
    beta = (r["ib"] - r["ic"]) / math.sqrt(3)
    i_d, i_q = r["ia"] * c + beta * s, beta * c - r["ia"] * s
    worst["current"] = max(worst["current"], abs(i_d - r["id"]), abs(i_q - r["iq"]))
    v = []
    for k, (ref, meas) in enumerate(((r["id_ref"], r["id"]), (r["iq_ref"], r["iq"]))):
        err = sat(ref - meas)                                    # from the design's own id and iq, so errors do not pile up
        integ[k] = 0.0 if r["state"] == 0 else max(-Q15, min(Q15, integ[k] + ki * err))
        v.append(sat(kp * err + integ[k]))
    worst["voltage"] = max(worst["voltage"], abs(v[0] - r["vd"]), abs(v[1] - r["vq"]))
    alpha, bet = r["vd"] * c - r["vq"] * s, r["vd"] * s + r["vq"] * c
    three = [alpha, -alpha / 2 + math.sqrt(3) / 2 * bet, -alpha / 2 - math.sqrt(3) / 2 * bet]
    shift = (max(three) + min(three)) / 2
    for x, got in zip(three, (r["ca"], r["cb"], r["cc"])):
        want = max(0, min(HALF, HALF / 2 + HALF / 2 * (x - shift) / Q15))
        worst["compare"] = max(worst["compare"], abs(want - got))
report(worst["current"] <= 6, f"Clarke and Park, {len(recs)} periods: d and q currents within 6 steps of the floating-point sum (worst {worst['current']:.1f} steps = {worst['current'] / Q15 * FS_I * 1000:.0f} mA)")
report(worst["voltage"] <= 6, f"the two PI controllers: d and q voltages within 6 steps (worst {worst['voltage']:.1f})")
report(worst["compare"] <= 2, f"inverse Park, inverse Clarke, centring, scaling: compare values within 2 counts of {HALF} (worst {worst['compare']:.2f})")

# 2. Does the motor's real current settle where it was told to?
run_at = int(first(events, "run")[0])
silence = int(first(events, "silence")[0])
steady = [r for r in recs if silence - 20 < r["n"] <= silence]
iq_seen = sum(r["iq"] for r in steady) / len(steady) / Q15 * FS_I
th = 2 * math.pi * steady[0]["angle"] / 65536
iq_real = sum(2 / 3 * sum(-math.sin(th - k * 2 * math.pi / 3) * r[p] for k, p in enumerate(("ra", "rb", "rc"))) for r in steady) / len(steady)
report(abs(iq_seen - I_TARGET) < 0.01 * I_TARGET, f"steady current as the FPGA measures it: {iq_seen:.2f} A, within 1 % of the {I_TARGET:.0f} A asked for")
report(abs(iq_real - I_TARGET) < 0.01 * I_TARGET, f"steady current in the motor model itself, at the sampling instant: {iq_real:.2f} A, within 1 % of {I_TARGET:.0f} A")
# A and B are read by two converters at the same instant. So what the FPGA holds for A and for B should each be the
# motor model's current at that one instant, to within the converter's rounding: half a step of 81 mA, plus a hair.
STEP = FS_I / 2048
running = [r for r in recs if r["state"] == 1 and r["n"] < silence]
skew = max(max(abs(r["ia"] / Q15 * FS_I - r["ra"]), abs(r["ib"] / Q15 * FS_I - r["rb"])) for r in running)
report(skew <= 0.55 * STEP, f"phases A and B as the FPGA holds them against the model's currents at the one sampling instant, {len(running)} periods including the step: "
       f"worst difference {skew * 1000:.0f} mA, within the converter's rounding ({0.55 * STEP * 1000:.0f} mA)")
c_used = max(abs(-(r["ia"] + r["ib"]) - r["ic"]) for r in running)
report(c_used == 0, f"phase C as the current loop uses it is -(A + B), not the later reading: worst difference {c_used} steps")

# 3. The voltage that takes, by hand. Held still, the only voltage the motor needs is I x R. The dead time takes
#    some away: once per period a phase waits one dead time with both switches off before its next switch turns
#    on, and for that time the current, not the logic, decides where the phase sits. A phase whose current flows
#    OUT of the bridge sits at 0 V when it should have been at V_BUS, so it loses V_BUS x dead / period; one whose
#    current flows IN gains the same. Take the average of the three off (the motor has no neutral wire) and turn
#    the rest into the q direction.
def vq_by_hand(dead_clocks):
    i3 = [-I_TARGET * math.sin(th - k * 2 * math.pi / 3) for k in range(3)]
    lost = [-math.copysign(V_BUS * dead_clocks / (2 * HALF), i) for i in i3]
    lost = [x - sum(lost) / 3 for x in lost]
    return I_TARGET * R - 2 / 3 * sum(-math.sin(th - k * 2 * math.pi / 3) * x for k, x in enumerate(lost))
vq_sim = sum(r["vq"] for r in steady) / len(steady) / Q15 * FS_V
hand = vq_by_hand(DEAD + 1)
report(abs(vq_sim - hand) < 0.05 * hand, f"q voltage with {DEAD + 1} clocks ({(DEAD + 1) / CLK * 1e9:.0f} ns) of dead time: by hand {I_TARGET:.0f} A x {R * 1000:.0f} mohm = {I_TARGET * R:.2f} V "
       f"plus {hand - I_TARGET * R:.2f} V lost to dead time = {hand:.2f} V; simulated {vq_sim:.2f} V (within 5 %)")
recs0, events0 = simulate(work, 0, 1)
steady0 = recs0[-20:]
vq0 = sum(r["vq"] for r in steady0) / len(steady0) / Q15 * FS_V
report(abs(vq0 - vq_by_hand(1)) < 0.03 * vq_by_hand(1), f"q voltage with the least dead time (1 clock): by hand {vq_by_hand(1):.3f} V; simulated {vq0:.3f} V (within 3 %)")

# 4. How fast it gets there. Gains were set as kp = L x w, ki = R x w x period, with w = 2 pi x bandwidth: on paper
#    that makes the current follow a step like a single time constant 1/w. The new voltage only takes effect from
#    the next valley of the PWM counter, half a period after the sample, so add half a period.
start = next(r["n"] for r in recs if r["iq_ref"] != 0)
target = 0.632 * steady[0]["iq_ref"]
rise = next(r for r in recs if r["n"] > start and r["iq"] >= target)
before = recs[rise["n"] - 2]
crossed = before["n"] + (target - before["iq"]) / (rise["iq"] - before["iq"])
t_sim = (crossed - start) * T_PWM
t_hand = 1 / (2 * math.pi * BANDWIDTH) + T_PWM / 2
report(abs(t_sim - t_hand) < 0.15 * t_hand, f"time to reach 63 % of a step: by hand 1 / (2 pi x {BANDWIDTH:.0f} Hz) + half a period = {t_hand * 1e6:.0f} us; simulated {t_sim * 1e6:.0f} us (within 15 %). "
       "The gap: the hand figure treats the loop as smooth, the real one acts once per 50 us period")

# 4b. How long one round takes, counted by hand from the design: 1 clock to start the converters; two frames of
#     16 bits x 4 clocks, each with a 4-clock gap; 1 clock to start the sum; 66 steps; 1 clock for the last result.
lat = first(events, "latency")[0]
by_hand = 1 + 2 * (16 * 4 + 4) + 1 + 66 + 1
report(lat == by_hand, f"from the sampling instant to new compare values: by hand 1 + 2 x 68 + 1 + 66 + 1 = {by_hand} clocks = {by_hand / CLK * 1e6:.1f} us; "
       f"simulated {lat:.0f} clocks. The new values wait for the next valley, {T_PWM / 2 * 1e6:.0f} us after the sample")

# 5. Safety.
print("Trial build, part 2: stopping by itself (simulation)")
beats = [v[0] for n, v in events if n == "heartbeat"]
last_beat = max(b for b in beats if b <= silence + 1)
ramp1 = first(events, "state2", silence - 1)
off1 = first(events, "state0", silence)
report(ramp1 and 0 <= ramp1[0] - (last_beat + TIMEOUT) <= 2, f"the heartbeat stops: the ramp starts {TIMEOUT} periods after the last heartbeat (period {last_beat:.0f}), give or take 2: started at {f'{ramp1[0]:.0f}' if ramp1 else 'never'}")
steps = math.ceil(steady[0]["iq_ref"] / RAMP_STEP)
report(ramp1 and off1 and abs(off1[0] - ramp1[0] - (steps + 1)) <= 1, f"the ramp: by hand {steady[0]['iq_ref']} / {RAMP_STEP} = {steps} periods to reach zero, 1 more to see it; took {off1[0] - ramp1[0] if off1 and ramp1 else -1:.0f}")
en0 = [v for n, v in events if n == "enable0"]
report(len(en0) >= 2 and all(max(abs(x) for x in v[2:5]) < 1.0 for v in en0[:2]), f"at the end of each ramp ENABLE goes low with under 1 A in every phase: {', '.join(f'{max(abs(x) for x in v[2:5]):.2f} A' for v in en0[:2])}")
unplug = first(events, "unplug")[0]
ramp2 = first(events, "state2", unplug - 1)
report(ramp2 and ramp2[0] - unplug <= 1, f"the logic side loses power: the ramp starts within 1 period (at {ramp2[0] - unplug if ramp2 else -1:.0f}), with no wait for a timeout")
over_at = first(events, "overcurrent")[0]
trip = first(events, "state0", over_at)
status = first(events, "status")
first_over = next((r["n"] for r in recs if r["n"] > over_at and max(abs(r[p]) for p in ("ia", "ib", "ic")) > 15887), None)
report(trip and first_over and status and int(status[0]) & 2 and not int(status[0]) & 1 and trip[0] - first_over <= TRIP_N,
       f"90 A asked for against the {I_TRIP:.0f} A limit: off, with the over-current fault set, {TRIP_N} readings over the limit after the first (first over at period {first_over}, off at {trip[0] if trip else -1:.0f})")
sensor = first(events, "sensor")[0]
trip2 = first(events, "state0", sensor - 1)
status2 = first(events, "status2")
report(trip2 and status2 and int(status2[0]) & 8 and not int(status2[0]) & 1 and trip2[0] - sensor <= TRIP_N + 1,
       f"a sensor breaks (converter 2 reads zero with {I_TARGET:.0f} A flowing): A + B + C is no longer zero, and the bridge is off with the sensor fault set within {TRIP_N + 1} periods (took {trip2[0] - sensor if trip2 else -1:.0f})")
report(status2 and status2[1] < I_TRIP, f"the highest current while that was noticed: {status2[1] if status2 else -1:.1f} A, under the {I_TRIP:.0f} A limit")
report(status and not int(status[0]) & 8, "no sensor fault in the three tests before it (a healthy board does not trip the cross-check)")
report(status and status[1] < 1.15 * I_TRIP, f"the highest current in that test: {status[1] if status else -1:.1f} A, under {1.15 * I_TRIP:.0f} A (the limit plus 15 %)")
count = {n: v for n, v in events if n in ("both_on", "short_dead", "on_while_off", "kicks")}
report(count["both_on"][0] == 0, f"both switches of a phase on together, over {len(recs)} periods: {count['both_on'][0]:.0f} clocks")
report(count["short_dead"][0] == 0, f"a switch turned on less than {DEAD} clocks after its partner turned off: {count['short_dead'][0]:.0f} times")
report(count["on_while_off"][0] == 0, f"a switch commanded on more than 3 clocks after ENABLE went low: {count['on_while_off'][0]:.0f} clocks")
report(count["kicks"][0] == count["kicks"][1] == len(recs), f"the watchdog output changes once per finished current-loop sum: {count['kicks'][0]:.0f} changes in {len(recs)} periods")

# ---------------------------------------------------------------------------------------------------------------
if not SKIP_BUILD:
    print("Trial build, part 3: does it fit an iCE40UP5K-SG48, and how fast can it run?")
    build = os.path.join(work, "build")
    os.makedirs(build)
    script = f"read_verilog {' '.join(FILES)}; synth_ice40 -top trial_top -dsp -json {build}/trial.json"
    subprocess.run(CAP + ["yosys", "-q", "-l", f"{build}/yosys.log", "-p", script], cwd=RTL, check=True)
    bad = [x for x in open(f"{build}/yosys.log") if re.search("implicitly declared|out of bounds|is assigned in a block", x)]
    report(not bad, f"yosys: no warning of the kinds that mean a mistake (an undeclared name, a bit that does not exist): {len(bad)}")
    speeds, used = [], {}
    for seed in (1, 2, 3, 4):
        log = f"{build}/seed{seed}.log"
        subprocess.run(CAP + ["nextpnr-ice40", "--up5k", "--package", "sg48", "--json", f"{build}/trial.json", "--freq", str(CLK / 1e6),
                              "--seed", str(seed), "--timing-allow-fail", "-l", log, "-q"], check=True, stderr=subprocess.DEVNULL)
        text = open(log).read()
        speeds.append(float(re.findall(r"Max frequency for clock[^:]*: ([0-9.]+) MHz", text)[-1]))
        for kind, a, b in re.findall(r"(ICESTORM_LC|ICESTORM_RAM|ICESTORM_DSP|SB_IO|SB_GB):\s+(\d+)/\s*(\d+)", text):
            used[kind] = (int(a), int(b))
    lc, of = used["ICESTORM_LC"]
    report(lc <= 0.8 * of, f"logic cells: {lc} of {of} ({100 * lc / of:.0f} %), at most 80 % allowed (a design decision, to leave room)")
    print(f"        also used: {used['ICESTORM_DSP'][0]} of {used['ICESTORM_DSP'][1]} multipliers, {used['ICESTORM_RAM'][0]} of {used['ICESTORM_RAM'][1]} memory blocks, "
          f"{used['SB_IO'][0]} pins (the package has 39), {used['SB_GB'][0]} of {used['SB_GB'][1]} global wires")
    report(min(speeds) >= 1.1 * CLK / 1e6, f"fastest clock on four placements: {', '.join(f'{s:.1f}' for s in speeds)} MHz; all at least {1.1 * CLK / 1e6:.1f} MHz ({CLK / 1e6:.0f} MHz plus 10 %)")
    print("        48 MHz was the first target and was NOT met: the same design built for 48 MHz reached 41 to 47 MHz on eight placements (2026-11-28).")

print("All trial checks passed." if ok else "TRIAL CHECKS FAILED.")
sys.exit(0 if ok else 1)
