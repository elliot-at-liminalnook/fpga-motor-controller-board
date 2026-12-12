"""tang25k_top.v, the part of the FPGA design that waits for the clock generator: does it keep every pin safe while
the clock cannot be trusted, and does the design under it start clean each time the clock comes right?

WHAT IS BUILT. rtl/tang25k_top.v as it is, with the REAL dual_top.v and everything under it (both channels, the CAN
controller, the lot), compiled by Verilator with -DDUAL_TOP_HOLD. The one thing replaced is Gowin's PLLA (the PLL:
the FPGA's clock multiplier, which makes 36 MHz from the module's 50 MHz and raises a line called LOCK when its
output is steady). The stand-in, tang25k_top_plla.v, has no behaviour of its own: the test writes its two outputs,
the 36 MHz clock ("clk36") and LOCK, at any moment it likes, to the femtosecond. So the test can do what a real PLL
might: LOCK flickering before it settles, LOCK dropping for less than one clock, clk36 at the wrong frequency,
jittering wildly, or stopped.

WHAT ONE RUN (one seed) DOES. Every time and choice below is drawn from the seed.
  1. Power-up. clk36 is wrong (stopped; steady anywhere from 5 to 56 MHz; steady from 56 to 250 MHz; or every half
     period a different length), every input pin is random noise, and LOCK flickers up to three times (each false
     "locked" from 1 fs to 2.6 ms long) before it stays.
  2. On one seed in three: LOCK is taken away again in the middle of the first trip_reset pulse dual_top.v gives after
     its reset, the only moment that line is high.
  3. Three times over: every register is written over CAN with a value that is not its reset value, one or both
     channels are started and reach RUN (the converters answer "zero current", heartbeats keep coming, the gate
     commands switch), and after a random time LOCK is lost at a random moment: once with clk36 carrying on, once
     with it going wrong, once with it stopped. A loss lasts from 1 fs to 1 ms, one in four shorter than half a
     50 MHz clock. LOCK then flickers back. After each return only heartbeats are sent for 30 or 60 PWM periods.

THE CHECKS. After EVERY change of clk50, clk36, LOCK or an input, the harness looks at all the pins.
  P0  "go" (tang25k_top.v's own word for "the clock may be trusted") is never high while LOCK is low, and never
      before LOCK has been high without a break for 2^19 clocks of 50 MHz. BY HAND: 2^19 rising edges span at least
      (2^19 - 1) x 20 ns = 10,485,740 ns (tang25k_top.v section 3 rounds this to 10.49 ms; Gowin asks for 2 ms).
      And go comes when it should: the first rising edge of clk50 is up to 20 ns after LOCK, the 2^19th is
      524,287 x 20 ns later, and go is the second rising edge of clk36 after that, 27.78 to 55.56 ns more:
      10,485,767.8 to 10,485,815.6 ns after LOCK comes for good. The harness fails outside that.
  P1  While go is low: inh, inl (the 12 gate commands), fpga_en, trip_reset, wdt_kick, adc_sclk and adc_mosi are
      all low, and cs_drv_n, adc_cs_n and can_tx are not driven at all. After go, those five are driven.
  P2  No pin changes except at a rising edge of clk36. The one exception allowed: at the instant LOCK falls,
      every pin may go to its safe state (low, or undriven) at once. go itself rises only on a rising edge of clk36.
  P3  After LOCK returns the design starts again from reset: at go, dual_top.v's reset counter is at 0; the reset
      lasts 256 clocks, by hand (the counter is 9 bits and reset ends when bit 8 sets); during it every one of the 21
      lines is low; as it ends all 17 writable registers of both channels hold their reset values (0, except pole
      pairs 7 and the current limit 13,902: can_regs2.v's reset line), both channels are OFF, no heartbeat is
      remembered, no trip is held; trip_reset then pulses twice for 8 clocks each on each channel (channel_core.v: "clock
      the board's latch once after reset") and not again; and with heartbeats arriving but no run command, no gate
      command and no enable goes high. 24 periods would wake the gate driver if a run request had survived, so
      30 periods of looking is enough to see a stale one.
  P4  After LOCK falls, wdt_kick (the line the board's watchdog needs to see moving) does not change later than one
      PWM period, 50 us, after the fall, until go has properly returned.
  RIG The test's own plumbing: the register writes arrived, the channels reached RUN, the gates and the kick moved
      while running. A failure here means the test is not testing, not that the design is wrong.

PLANTED FAULTS. Each check is shown able to fail: the same runs are made on copies of the RTL with one line changed
(MUTANTS below, made in the temporary directory, never in rtl/), and the check named must fail on at least one seed.

NOT COVERED.
  - The real PLL. Nothing here says the PLLA locks, what its LOCK line really does, or what clk36 looks like before
    lock. The stand-in does whatever the seed says, which is wider than any real part, but it is not the part.
  - Timing inside the FPGA. Verilator has no gate delays: "changes only at a rising edge of clk36" means "caused by
    that edge", not "so many nanoseconds after it". Whether the asynchronous clears meet the part's recovery and
    removal times, and metastability (a flip-flop caught half-way) in the two-register crossing, are not simulated.
  - A LOCK pulse narrower than the real flip-flops' minimum clear pulse. Here a 1 fs pulse clears them.
  - The instant between the end of loading and the design taking over the pins (tang25k_top.v section 4, "NOT
    COVERED"), and the pins' pulls: the board's resistors are not in this simulation.
  - What the motor does. The converters always answer "zero current"; lessons 14 to 16 close the loop.
  - Registers other than the 17 writable ones and the few state bits named in P3 are not compared one by one.
    That nothing stale ACTS is covered by the pins being watched for 30 to 60 periods after each restart.

use: python3 test_tang25k_top.py [seeds, default 10]      exit 0 pass, 1 fail, 2 not run (no Verilator)
"""
import concurrent.futures
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
FPGA = HERE.parent.parent
RTL = [FPGA / "dual" / "rtl" / f for f in ("tang25k_top.v", "dual_top.v", "channel_core.v", "drv8353_cfg.v", "ads7038_link.v", "motion.v",
                                           "can_regs2.v", "identify.v", "foc_core2.v", "mul_dsp.v")] \
    + [FPGA / "trial" / "rtl" / f for f in ("pwm3.v", "quad_enc.v", "safety.v")] + [FPGA / "can" / "can_fd.v"]
OURS = [HERE / "tang25k_top_tb.v", HERE / "tang25k_top_plla.v"]
sys.path.insert(0, str(FPGA / "can"))

SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
MUTANT_SEEDS = 3                     # seeds 0, 1, 2: seed 0 is one that loses LOCK inside the trip_reset pulse

# (name, the check that must catch it, file, the text as it is, the text planted, what the fault is)
MUTANTS = [
    ("short_count", "P0", "tang25k_top.v", "else if (&seen) ok <= 1'b1;", "else if (&seen[16:0]) ok <= 1'b1;",
     "LOCK is believed after 2^17 clocks (2.62 ms) instead of 2^19"),
    ("clocked_clear", "P0", "tang25k_top.v", "always @(posedge clk50 or negedge lock)", "always @(posedge clk50)",
     "LOCK clears the counter only through the 50 MHz clock: a short low pulse is missed"),
    ("gate_inh", "P1", "tang25k_top.v", "assign inh        = d_inh        & {6{go}};", "assign inh        = d_inh;",
     "the high-side gate commands are not held low until go"),
    ("gate_inl", "P1", "tang25k_top.v", "assign inl        = d_inl        & {6{go}};", "assign inl        = d_inl;",
     "the low-side gate commands are not held low until go"),
    ("gate_en", "P1", "tang25k_top.v", "assign fpga_en    = d_fpga_en    & {2{go}};", "assign fpga_en    = d_fpga_en;",
     "fpga_en is not held low until go"),
    ("gate_trip_reset", "P1", "tang25k_top.v", "assign trip_reset = d_trip_reset & {2{go}};", "assign trip_reset = d_trip_reset;",
     "trip_reset is not held low until go"),
    ("gate_kick", "P1", "tang25k_top.v", "assign wdt_kick   = d_wdt_kick   & go;", "assign wdt_kick   = d_wdt_kick;",
     "wdt_kick is not held low until go"),
    ("drive_can_tx", "P1", "tang25k_top.v", "assign can_tx      = go ? d_can_tx      : 1'bz;", "assign can_tx      = d_can_tx;",
     "can_tx is driven before go"),
    ("go_from_clk50", "P2", "tang25k_top.v", "wire go = ok36[1];", "wire go = ok;",
     "go is taken straight from the 50 MHz side: the pins come alive on a clk50 edge"),
    ("no_hold", "P3", "tang25k_top.v", ".hold(!go),", ".hold(1'b0),",
     "dual_top.v is not held in reset until go: it is never reset when the clock comes right"),
    ("run_req_kept", "P3", "can_regs2.v", "step <= 0; run_req <= 1'b0; iq_cmd <= 0;", "step <= 0; iq_cmd <= 0;",
     "the run request is not cleared by reset: a channel would start again by itself"),
    ("kick_runs_on", "P4", "tang25k_top.v", None, None,          # two changes, made in mutate()
     "wdt_kick is neither gated nor is dual_top.v held: the kick carries on with LOCK lost"),
]


def mutate(name, fname, text, old, new):
    if name == "kick_runs_on":
        for o, n in (("assign wdt_kick   = d_wdt_kick   & go;", "assign wdt_kick   = d_wdt_kick;"), (".hold(!go),", ".hold(1'b0),")):
            assert text.count(o) == 1, f"{fname}: the line to change for {name} is not there exactly once: {o}"
            text = text.replace(o, n)
        return text
    assert text.count(old) == 1, f"{fname}: the line to change for {name} is not there exactly once: {old}"
    return text.replace(old, new)


def verilator():
    home = pathlib.Path.home() / ".local" / "opt" / "arch-verilator" / "usr"
    if (home / "bin" / "verilator").exists():
        return str(home / "bin" / "verilator"), {"VERILATOR_ROOT": str(home / "share" / "verilator")}
    found = shutil.which("verilator")
    return (found, {}) if found else (None, {})


def frames(path):
    """The CAN frames the harness plays: S = set a register, H = heartbeat, R = run. One 0 or 1 per clk36 clock."""
    import random
    import canfd_ref

    def fr(ch, addr, value):
        bits, _, _ = canfd_ref.frame_bits(0x100 + 16 * ch, 3, [0x80 | addr, (value >> 8) & 255, value & 255], brs=0, ack=1)
        return "".join(map(str, canfd_ref.samples(bits)))
    r = random.Random(1)
    out = []
    for ch in (0, 1):
        # every writable register but 0 (run), each with a value that is NOT its reset value. Torque mode (register
        # 6 bits 3:2 = 0) and small currents, so the channels run without tripping on a "motor" that reads zero.
        vals = {1: r.randint(1, 500), 2: r.randint(1, 300), 3: r.randint(1, 2000), 4: r.randint(1, 200), 6: r.randint(1, 3),
                7: r.randint(1, 65535), 12: r.randint(1, 65535), 13: r.randint(1, 65535), 17: r.randint(1, 65535),
                18: r.choice([x for x in range(1, 64) if x != 7]), 19: r.randint(1, 8191), 20: 1, 29: r.randint(1, 65535),
                30: r.randint(1000, 30000), 31: r.randint(1000, 30000), 32: r.randint(5000, 13000), 38: 900}
        out += [f"S {ch} {a} {v} {fr(ch, a, v)}" for a, v in vals.items()]
    out += [f"H {ch} 5 0 {fr(ch, 5, 0)}" for ch in (0, 1)]
    out += [f"C {ch} 0 2 {fr(ch, 0, 2)}" for ch in (0, 1)]
    out += [f"R {ch} 0 1 {fr(ch, 0, 1)}" for ch in (0, 1)]
    path.write_text("\n".join(out) + "\n")


def build(exe, env, tmp, name, changes):
    d = tmp / name
    d.mkdir()
    srcs = []
    for f in RTL:
        text = f.read_text()
        for (mname, fname, old, new) in changes:
            if fname == f.name:
                text = mutate(mname, fname, text, old, new)
        (d / f.name).write_text(text)
        srcs.append(str(d / f.name))
    b = subprocess.run([exe, "--cc", "--exe", "--build", "-j", "2", "-Wno-fatal", "-Wno-lint", "-Wno-style", "-O2", "-CFLAGS", "-O1",
                        "-DDUAL_TOP_HOLD", "--top-module", "tang25k_top_tb", "-Mdir", str(d / "obj"), str(HERE / "tang25k_top_public.vlt")]
                       + [str(f) for f in OURS] + srcs + [str(HERE / "tang25k_top_harness.cpp"), "-o", "t"],
                       env=dict(os.environ, **env), capture_output=True, text=True)
    if b.returncode:
        return name, None, (b.stdout[-3000:] + b.stderr[:8000])
    return name, d / "obj" / "t", ""


def run(binary, seed, frames_file):
    # run where sin1024.hex is: foc_core2.v reads its sine table by that bare name
    r = subprocess.run([str(binary), str(seed), str(frames_file)], capture_output=True, text=True, timeout=900, cwd=frames_file.parent)
    props, stats = {}, {}
    for line in r.stdout.splitlines():
        w = line.split(" ", 3)
        if w[0] == "PROP":
            props[w[1]] = (int(w[2]), w[3] if len(w) > 3 else "")
        elif w[0] == "STAT":
            stats[w[1]] = float(w[2])
    if r.returncode or not props or "$readmem" in r.stderr + r.stdout:
        props["RIG"] = (1, f"seed {seed}: the harness broke (exit {r.returncode}) {r.stderr[-300:]}")
    return props, stats


def main():
    exe, env = verilator()
    if not exe:
        print("not run: Verilator is not installed (`sudo pacman -S verilator`, or see sim/14_closed_loop/README.md)")
        return 2
    t0 = time.time()
    fails = 0

    def report(ok, text):
        nonlocal fails
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {text}")

    with tempfile.TemporaryDirectory(prefix="tang25k_top_") as tmp:
        tmp = pathlib.Path(tmp)
        frames(tmp / "frames.txt")
        shutil.copy(FPGA / "trial" / "rtl" / "sin1024.hex", tmp / "sin1024.hex")
        jobs = [("real", [])] + [(m[0], [(m[0], m[2], m[3], m[4])]) for m in MUTANTS]
        workers = max(1, (os.cpu_count() or 2) // 2)
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            built = {n: (b, err) for n, b, err in pool.map(lambda j: build(exe, env, tmp, j[0], j[1]), jobs)}
            for n, (b, err) in built.items():
                if b is None:
                    print(f"  FAIL  {n}: Verilator could not build it\n{err}")
                    return 1
            print(f"tang25k_top.v with the real dual_top.v under it and a stand-in PLL: built {len(jobs)} times "
                  f"(as it is, and {len(MUTANTS)} copies with a planted fault), {time.time() - t0:.0f} s")
            todo = [("real", s) for s in range(SEEDS)] + [(m[0], s) for m in MUTANTS for s in range(MUTANT_SEEDS)]
            with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as runs:
                results = dict(zip(todo, runs.map(lambda j: run(built[j[0]][0], j[1], tmp / "frames.txt"), todo)))

    # ---------------------------------------------------------------- the design as it is
    print(f"\n1. THE DESIGN AS IT IS, seeds 0 to {SEEDS - 1}")
    total = {}
    for s in range(SEEDS):
        for k, v in results[("real", s)][1].items():
            if k.endswith("_min"):
                total[k] = min(total.get(k, v), v)
            elif k.endswith("_max") or k.endswith("_us") or k in ("reset_clocks", "trip_reset_clocks"):
                total[k] = max(total.get(k, v), v)
            else:
                total[k] = total.get(k, 0) + v
    g = lambda k: total.get(k, 0)
    what = {"P0": "go only after LOCK has been high without a break for 2^19 clocks of 50 MHz (10,485,740 ns), never with LOCK low, and on time",
            "P1": "while go is low: gate commands, fpga_en, trip_reset, wdt_kick, adc_sclk, adc_mosi all low; cs_drv_n, adc_cs_n, can_tx undriven",
            "P2": "no pin changes except at a rising edge of clk36, or to its safe state at the instant LOCK falls",
            "P3": "after LOCK returns: 256 clocks of reset from a clean start, the registers at reset values, both channels OFF, nothing starts unasked",
            "P4": "wdt_kick does not change later than 50 us after LOCK falls",
            "RIG": "the test's own plumbing: registers written over CAN, RUN reached, gates and kick moving while running"}
    for p in ("P0", "P1", "P2", "P3", "P4", "RIG"):
        bad = [(s, results[("real", s)][0].get(p, (1, "no result"))) for s in range(SEEDS)]
        bad = [(s, r) for s, r in bad if r[0]]
        report(not bad, f"{p}  {what[p]}")
        for s, (n, first) in bad[:3]:
            print(f"          seed {s}: {n} times; the first: {first}")
    print(f"        looked at the pins {g('looks'):,.0f} times ({g('looks_go_low'):,.0f} with go low) over {g('sim_ms'):.1f} ms of simulated time, "
          f"{g('clk36_edges'):,.0f} clocks of clk36")
    print(f"        go rose {g('go_rises'):.0f} times, {g('lock_to_go_min'):,.1f} to {g('lock_to_go_max'):,.1f} ns after LOCK came for good "
          f"(by hand 10,485,767.8 to 10,485,815.6); the reset after it: {g('reset_clocks'):.0f} clocks (by hand 256); "
          f"trip_reset high {g('trip_reset_clocks'):.0f} clocks (two pulses of 8)")
    print(f"        {g('frames'):.0f} CAN frames played and acknowledged; the gate commands rose {g('gate_rises'):,.0f} times; "
          f"wdt_kick changed {g('kick_changes'):,.0f} times, at most {g('max_kick_gap_us'):.3f} us apart outside configuration")

    # is the test looking at anything? (each of these, were it zero, would make a pass above mean nothing)
    print("\n2. WHAT THE RUNS REACHED (a pass above means little if these are zero)")
    report(g("finished") == SEEDS, f"every seed ran to its end ({g('finished'):.0f} of {SEEDS})")
    report(g("reached_run") == 3 * SEEDS, f"a channel was in RUN before each of the three losses of LOCK ({g('reached_run'):.0f} of {3 * SEEDS})")
    report(g("falls") > 0 and g("cov_run") == 3 * SEEDS,
           f"LOCK fell {g('falls'):.0f} times in all (flickers included), {g('cov_run'):.0f} of them with a channel in RUN")
    for key, name in (("cov_gate", "a gate command high"), ("cov_en", "fpga_en high"), ("cov_kick", "wdt_kick high"),
                      ("cov_trip_reset", "trip_reset high"), ("cov_cs_low", "a converter's chip select driven low")):
        report(g(key) > 0, f"LOCK fell with {name}: {g(key):.0f} times")
    report(g("safe_at_fall") > 0, f"the pins went to their safe state at the very instant LOCK fell, not at a clock: {g('safe_at_fall'):.0f} times")
    report(g("narrow_falls") > 0, f"LOCK low for less than one clock of 50 MHz (20 ns): {g('narrow_falls'):.0f} times")
    report(all(g(f"clock_kind_{k}") > 0 for k in range(4)),
           "clk36 wrong before lock in each way: stopped %d, 5 to 56 MHz %d, 56 to 250 MHz %d, every half period different %d"
           % tuple(g(f"clock_kind_{k}") for k in range(4)))
    report(all(g(f"loss_kind_{k}") > 0 for k in range(3)),
           "LOCK lost with clk36 carrying on %d, going wrong %d, stopping %d" % tuple(g(f"loss_kind_{k}") for k in range(3)))
    report(g("fresh_checks") == g("go_rises") and g("go_rises") >= 4 * SEEDS, f"the restart was checked after every go ({g('fresh_checks'):.0f} of {g('go_rises'):.0f})")
    # The two SPI buses are independent. A driver takes 156 us of its ADC
    # link, followed by 19 us ADC setup and up to one more PWM period.
    # Separate a gap only when a driver select was physically asserted.
    report(0 < g("config_gap_us") <= 250., f"driver selected, longest watchdog gap {g('config_gap_us'):.3f} us (limit 250)")
    # by hand: the kick changes when channel 1's sum finishes, then when channel 2's does, in turn; each finishes once
    # in a PWM period of 50 us, so two changes are never further apart than one period
    report(0 < g("max_kick_gap_us") <= 50.0, f"outside driver configuration, wdt_kick never stood still longer than one PWM period: {g('max_kick_gap_us'):.3f} us (by hand at most 50)")

    # ---------------------------------------------------------------- planted faults
    print(f"\n3. PLANTED FAULTS: each check must fail on a copy with one fault (seeds 0 to {MUTANT_SEEDS - 1})")
    for name, prop, fname, old, new, why in MUTANTS:
        hits = [(s, results[(name, s)][0].get(prop, (0, ""))) for s in range(MUTANT_SEEDS)]
        hits = [(s, r) for s, r in hits if r[0]]
        also = sorted({p for s in range(MUTANT_SEEDS) for p, r in results[(name, s)][0].items() if r[0] and p != prop})
        report(bool(hits), f"{prop} catches \"{name}\" ({fname}: {why}) on {len(hits)} of {MUTANT_SEEDS} seeds"
               + (f"; also seen by {', '.join(also)}" if also else ""))
        if hits:
            print(f"          {hits[0][1][1][:330]}")
    print(f"\n{'FAIL' if fails else 'PASS'}: {fails} checks failed, {time.time() - t0:.0f} s")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
