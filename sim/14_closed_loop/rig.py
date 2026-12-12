"""Builds the closed-loop simulation and writes what the 'host computer' sends it. Used by run.py.

build()      netlist.py writes the board, Verilator turns the FPGA design into C++, and both are compiled with sim.cpp.
Scenario     a list of CAN FD frames (made by fpga/can/canfd_ref.py, the encoder that reproduces a commercial
             interface's frames bit for bit) and of things that happen to the rig: a load, a short, a stop.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent     # resolved: reached as ../14_closed_loop, the parents below were wrong
ROOT = HERE.parent.parent
BUILD = HERE / "build"
sys.path.insert(0, str(ROOT / "fpga" / "can"))
import canfd_ref  # noqa: E402

def workers(limit):
    """Respect CPU affinity and an explicit smaller job budget."""
    cpus = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count() or 1
    return max(1, min(limit, cpus, int(os.environ.get('PYTHON_CPU_COUNT', cpus))))


CLK = 36e6
HALF = 900
T_PWM = 2 * HALF / CLK
# Unsaturated duty. pwm3 drops one side, counts DEAD, then turns on
# the other one cycle later. The gate model adds 3 on and 29 off.
# channel_core offsets the compare by 39 clocks on both pulse edges.
def timing_fraction(compensate=True):
    rtl = ROOT / 'fpga/dual/rtl'
    dead = int(re.search(r'parameter DEAD = (\d+)', (rtl / 'dual_top.v').read_text())[1])
    change = int(re.search(r'drive>(\d+)', (rtl / 'channel_core.v').read_text())[1])
    return (dead + 1 + 3 - 29 - 2 * (change if compensate else 0)) / (2 * HALF)

FS_I = 165.0                      # A at the converter's full scale: 1.65 V / (gain 20 x 0.5 mohm)
CPR = 8192
RTL = [ROOT / "fpga" / "dual" / "rtl" / f for f in ("dual_top.v", "channel_core.v", "drv8353_cfg.v", "ads7038_link.v", "motion.v", "can_regs2.v", "identify.v", "foc_core2.v", "mul_dsp.v")] + \
      [ROOT / "fpga" / "trial" / "rtl" / f for f in ("pwm3.v", "quad_enc.v", "safety.v")] + [ROOT / "fpga" / "can" / "can_fd.v"]


def verilator():
    """Verilator, from the PATH or from the copy of Arch's package unpacked under the home folder (README.md says how)."""
    found = shutil.which("verilator")
    if found:
        return [found], {}
    home = pathlib.Path.home() / ".local" / "opt" / "arch-verilator" / "usr"
    if (home / "bin" / "verilator").exists():
        return [str(home / "bin" / "verilator")], {"VERILATOR_ROOT": str(home / "share" / "verilator")}
    raise SystemExit("Verilator is not installed: `sudo pacman -S verilator`, or see sim/14_closed_loop/README.md")


def build(quiet=True, *, trip_fixture=False):
    import netlist
    BUILD.mkdir(exist_ok=True)
    text, counts, digital = netlist.build()
    gen = BUILD / "board_gen.hpp"
    if not gen.exists() or gen.read_text() != text:
        gen.write_text(text)
    shutil.copy(ROOT / "fpga" / "trial" / "rtl" / "sin1024.hex", BUILD / "sin1024.hex")
    made = subprocess.run([sys.executable, str(ROOT / 'fpga' / 'dual' / 'make_foc_core2.py'), '--check'], capture_output=True, text=True)
    if made.returncode != 0:
        raise SystemExit(made.stderr)
    rtl = list(RTL)
    extra = ""
    if trip_fixture:
        # Test hardware trips beyond the operational software limit only
        # in an instrumented, simulation-only copy. Never edit RTL in place.
        src = rtl[0].read_text()
        assert src.count(".applied(i_max)")==1 and src.count("input  wire clk, hold,")==1
        src = src.replace("input  wire clk, hold,", "input wire bench_fault, bench_envelope, input wire clk, hold,")
        src = src.replace("        thermal_guard heat", """        wire signed [15:0] guarded;
        assign i_max = bench_fault ? winding_request : guarded;
        thermal_guard heat""").replace(".applied(i_max)",".applied(guarded)")
        assert src.count(".max_step(speed_ceiling)") == 1
        src = src.replace(".max_step(speed_ceiling)", ".max_step(bench_envelope ? 12'd0 : speed_ceiling)")
        assert src.count(".pack_limited(1'b1)")==1
        src = src.replace(".pack_limited(1'b1)", ".pack_limited(!bench_envelope)")
        src = src.replace(".batt_max(draw_limit)", ".batt_max(bench_envelope ? batt_max : draw_limit)")
        src = src.replace(".regen_max(return_limit)", ".regen_max(bench_envelope ? regen_max : return_limit)")
        rtl[0] = BUILD/"fault_fixture.v"
        rtl[0].write_text("`ifdef VERILATOR\n"+src+"\n`endif\n")
        extra = " -DTRIP_FIXTURE"
    cmd, env = verilator()
    run = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", os.environ.get("PYTHON_CPU_COUNT", "8"), "-O3", "--public-flat-rw", "-Wno-fatal", "--top-module", "dual_top",
                                "-Mdir", str(BUILD / "obj"), "-CFLAGS", f"-O3 -march=native -std=c++17 -I{BUILD}{extra}", "-o", str(BUILD / "sim")]
                         + [str(f) for f in rtl] + [str(HERE / "sim.cpp")], capture_output=True, text=True, env={**os.environ, **env})
    if run.returncode != 0:
        raise SystemExit("the build failed:\n" + (run.stdout + run.stderr)[-3000:])
    return counts


class Scenario:
    FRAME = 4000                  # clocks kept for one frame: a 3-byte frame is about 2500 clocks, then the gap

    def __init__(self, seconds, *, test_stop=True):
        self.total = int(seconds * CLK)
        self.frames, self.events, self.next_free = [], [], 400      # the design holds itself in reset for 256 clocks
        if test_stop:
            # Host exercises the actual RUN net after watchdog startup, before either clear.
            self.event(0.5e-3, "run", 0)
            self.event(1.0e-3, "run", 1)
        self.setup = []                                              # the motors and the battery of this run

    def write(self, t, channel, address, value):
        """A register write to channel 1 or 2 (can_regs2.v), sent at t or as soon after as the bus is free."""
        start = max(int(t * CLK), self.next_free)
        value &= 0xFFFF
        bits, _, _ = canfd_ref.frame_bits(0x100 + 16 * (channel - 1), 3, [0x80 | address, value >> 8, value & 0xFF], brs=0, ack=1)
        levels = canfd_ref.samples(bits)
        self.frames.append((start, (len(bits) - 9) * 36 + 20, "".join(map(str, levels))))
        self.next_free = start + self.FRAME
        return start / CLK

    def heartbeats(self, until, every=2e-3):
        """Fill the gaps with heartbeats to both channels, so neither sees the link as lost before `until`."""
        taken = sorted(f[0] for f in self.frames)
        t = 2e-4                  # not before the design is out of its own reset
        while t < until:
            for ch in (1, 2):
                start = int(t * CLK) + (ch - 1) * self.FRAME
                while any(abs(start - s) < self.FRAME for s in taken):
                    start += self.FRAME
                bits, _, _ = canfd_ref.frame_bits(0x100 + 16 * (ch - 1), 3, [0x85, 0, 0], brs=0, ack=1)
                self.frames.append((start, (len(bits) - 9) * 36 + 20, "".join(map(str, canfd_ref.samples(bits)))))
                taken.append(start)
            t += every

    def motor(self, channel, **figures):
        """This channel's motor: R (ohm), L (H), flux (V s), pairs, J, B, theta (rad at the start), sensor (+1 or -1), drag (N m)."""
        self.setup += [f"M {channel} {k} {v!r}" for k, v in figures.items()]

    def rig(self, **figures):
        """battery (V), supply_r (ohm)."""
        self.setup += [f"G {k} {v!r}" for k, v in figures.items()]

    def event(self, t, key, value):
        self.events.append((int(t * CLK), key, value))

    def scenario_file(self, name):
        path = BUILD / f"{name}.scenario"
        lines = self.setup + [f"T {self.total}", f"LOG {getattr(self, 'log_every', 1800)}"]
        lines += [f"F {s} {a} {b}" for s, a, b in sorted(self.frames)]
        lines += [f"P {at} {k} {v!r}" for at, k, v in sorted(self.events)]
        path.write_text("\n".join(lines) + "\n")
        return path

    def run(self, name):
        path = self.scenario_file(name)
        done = subprocess.run([str(BUILD / "sim"), str(path), str(BUILD / name)], cwd=BUILD, capture_output=True, text=True)
        if done.returncode != 0:
            raise SystemExit(f"the simulation failed: {done.stderr[-2000:]}")
        return load(name)


def load(name):
    import numpy as np
    data = np.genfromtxt(BUILD / f"{name}.csv", delimiter=",", names=True)
    summary = {}
    for line in (BUILD / f"{name}.summary").read_text().splitlines():
        parts = line.split()
        if parts[0] == "ident":
            summary.setdefault("ident", {})[int(parts[1])] = dict(zip(parts[2::2], map(float, parts[3::2])))
        elif parts[0] == "adc":
            summary.setdefault("adc", {})[parts[1]] = dict(zip(parts[2::2], map(int, parts[3::2])))
        else:
            summary[parts[0]] = float(parts[1])
    events = [(float(a), b, float(c)) for a, b, c in (line.split() for line in (BUILD / f"{name}.events").read_text().splitlines())]
    return data, summary, events


def amps(a):
    """A current in amperes as the FPGA's Q15 number."""
    return int(round(a / FS_I * 32768))


# ---------------------------------------------------------------------------------------------------------------------
# PARTS THAT ARE NOT PERFECT (lesson 22, sim/22_tolerances). Nothing above uses any of this: a scenario with no error
# given runs exactly as it did before.
def board_parts():
    """Where the parts whose errors matter are, read from board/dual/circuit.py: for each channel (1, 2) the shunts, the
    amplifiers' numbers in sim.cpp, the two converters, the dividers' resistors and the comparators, by reference."""
    import netlist
    found = {}
    for group, ref, lib_id, val, fp, nets, ds, note in netlist.circuit.PARTS:
        tail = group[-1]
        if not tail.isdigit() or group[:-1] not in ("power", "sense", "trip"):
            continue
        ch = found.setdefault(int(tail), {"shunt": {}, "amp": {}, "filter": {}, "adc": {}, "bus": {}, "oc": {}, "ov": {}, "ov_bus": {}, "cmp": {}})
        nets_here = {n for n in nets.values() if n}
        if note.startswith("shunt "):
            ch["shunt"][note[6]] = ref
            ch["shunt_text"] = val
        elif note.startswith("current amplifier "):
            ch["amp"][note[18]] = 3 * (int(tail) - 1) + "ABC".index(note[18])      # sim.cpp keeps them in this order
        elif note == "current filter":
            ch["filter"][[n for n in nets_here if "_CURR_" in n][0][-1]] = ref
        elif note.startswith("converter 1,") or note.startswith("converter 2,"):
            ch["adc"][int(note[10])] = ref
        elif note.startswith("bus voltage divider, "):
            ch["bus"][note.split(", ")[1]] = ref
        elif note.startswith("over-voltage divider, "):
            ch["ov_bus"][note.split(", ")[1]] = ref
        elif note.startswith("trip thresholds, "):
            ch["oc"][note.split(", ")[1]] = ref
        elif note.startswith("over-voltage trip level, "):
            ch["ov"][note.split(", ")[1]] = ref
        elif note.startswith("trip comparators 1") and lib_id.endswith("LM339LV"):
            ch["cmp"].update({"A_hi": ref + ".1", "A_lo": ref + ".2", "B_hi": ref + ".3", "B_lo": ref + ".4"})
        elif note.startswith("trip comparators 2") and lib_id.endswith("LM339LV"):
            ch["cmp"].update({"C_hi": ref + ".1", "C_lo": ref + ".2", "ov": ref + ".3"})
    for n, ch in found.items():
        assert len(ch["shunt"]) == 3 and len(ch["amp"]) == 3 and len(ch["adc"]) == 2 and len(ch["bus"]) == 3 and len(ch["oc"]) == 3 and len(ch["ov"]) == 2 and len(ch["ov_bus"]) == 7 and len(ch["cmp"]) == 7, (n, ch)
    return found


def imperfect(scenario, lines):
    """Give this run's parts their errors: each line is one "X" line of sim.cpp without the X (see its main())."""
    scenario.setup += [f"X {line}" for line in lines]


def sense(name):
    """What the three-currents check saw, once a PWM period: time, channel, what was left over (Q15 of 165 A), how many
    periods in a row it has been over the limit, and the FPGA's three currents. Only written when parts have errors."""
    import numpy as np
    return np.loadtxt(BUILD / f"{name}.sense", ndmin=2)
