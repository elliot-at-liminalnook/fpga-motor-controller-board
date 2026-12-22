#!/usr/bin/env python3
"""Print the tables in README.md from emulator/results/ (no simulation)."""
import json
import pathlib

RESULTS = pathlib.Path(__file__).resolve().parent / "results"
HZ = 170e6


def load(name):
    return [json.loads(line) for line in (RESULTS / f"{name}.jsonl").read_text().splitlines()]


def pwm(r):
    return round(HZ / (2 * r["arr"]) / 1000)


def table(header, lines):
    print("| " + " | ".join(header) + " |")
    print("|" + "---|" * len(header))
    for line in lines:
        print("| " + " | ".join(str(x) for x in line) + " |")
    print()


def can_fd_us(payload, extended):
    """Bus time of one frame at 1 Mbit/s and 5 Mbit/s: (no stuffing, worst).

    ESTIMATE from the CAN FD frame layout as we understand it; not checked
    against ISO 11898-1. Slow bits: start, identifier, control up to the rate
    switch, then CRC delimiter, acknowledge, end of frame and 3 bit gap.
    """
    head = 36 if extended else 17
    slow = head + 1 + 2 + 7 + 3
    crc = 21 if payload > 16 else 17
    fast = 1 + 4 + 8 * payload
    tail = 4 + crc + (6 if crc == 21 else 5)
    return (slow + (fast + tail) / 5,
            slow + head // 4 + (fast + fast // 4 + tail) / 5)


def main():
    print("### Control interrupt\n")
    rows = [r for r in load("timing") if r["firmware"] == "pinned"]
    keys = []
    for r in rows:
        key = (r["board"], pwm(r), r["period_cycles"])
        if key not in keys:
            keys.append(key)
    names = list(dict.fromkeys(r["mode_name"] for r in rows))
    table(["mode"] + [f"{b[7:]} {p} kHz" for b, p, _ in keys], [
        [name] + [next((f"{int(r['isr_cycles']['p50'])} / {int(r['isr_cycles']['max'])}"
                        for r in rows if (r["board"], pwm(r), r["period_cycles"]) == key
                        and r["mode_name"] == name), "-") for key in keys]
        for name in names] + [
        ["**cycles available**"] + [p for _, _, p in keys],
        ["worst share used"] + [
            f"{max(r['isr_cycles']['max'] for r in rows if (r['board'], pwm(r)) == key[:2]) / key[2]:.0%}"
            for key in keys]])

    print("### Room for added work\n")
    lines = []
    groups = {}
    for r in load("margin"):
        groups.setdefault((r["board"], pwm(r), r["period_cycles"]), []).append(r)
    for (board, rate, period), steps in groups.items():
        good = [s for s in steps if not s["failed"]]
        served = []
        for s in steps:
            if s["failed"] or s["unanswered"]:
                break
            served.append(s)
        a, b = served[-1]["extra_cycles"], good[-1]["extra_cycles"]
        lines.append([board[7:], rate, period, f"{steps[0]['background_fraction']:.0%}",
                      f"{a} ({a / 170:.1f} us)", f"{b} ({b / 170:.1f} us)",
                      f"fault {steps[-1]['fault']}" if steps[-1]["fault"] else
                      f"no fault, control rate falls to {steps[-1]['rate_kept']:.0%}"])
    table(["board", "PWM kHz", "cycles per control step", "background time left",
           "added cycles, every 1 kHz query answered", "added cycles, control still on time", "100 more"], lines)

    print("### Command to duty\n")
    lines = []
    for r in load("latency"):
        us = lambda s, q: f"{s[q] / 170:.0f}"
        e, w = r["frame_to_duty_effect"], r["frame_to_reply"]
        lines.append([r["firmware"], r["board"][7:], pwm(r), us(e, "min"), us(e, "p50"), us(e, "p99"),
                      us(e, "max"), us(w, "p50"), us(w, "max"), r["missed"], r["compare_preload"]])
    table(["firmware", "board", "PWM kHz", "min us", "median us", "99% us", "max us",
           "reply median us", "reply max us", "missed", "preload"], lines)
    for label, payload in [("command and query, 32 bytes", 32), ("reply, 16 bytes", 16)]:
        low, high = can_fd_us(payload, True)
        print(f"bus time, {label}: {low:.0f} to {high:.0f} us (estimate)")
    print()

    print("### When the duty is written\n")
    lines = []
    for b, p, period in keys:
        mine = [r for r in rows if (r["board"], pwm(r), r["period_cycles"]) == (b, p, period)
                and r["mode"] == 10]
        half = mine[0]["arr"]
        first = min(r["duty_write_after_sample"]["min"] for r in mine)
        last = max(r["duty_write_after_sample"]["max"] for r in mine)
        if period > 3 * half:
            # One step per two PWM periods. The probe times the write from the
            # nearest top of count; it cannot come before the computation, so
            # the sample was one whole PWM period earlier.
            first, last = first + 2 * half, last + 2 * half
        # Compare values load at every top and bottom of the count.
        lines.append([b[7:], p, int(first), int(last), half,
                      " or ".join(sorted({str(int(-(-x // half))) for x in (first, last)}))])
    table(["board", "PWM kHz", "first write after sample, cycles", "last write", "half period",
           "half periods from sample to new duty"], lines)

    for kind in ["timeout", "encoder", "gate"]:
        print(f"### {kind}\n")
        table(["board", "case", "last mode, code", "at s", "bridge off s", "largest phase A", "same, at end",
               "peak rev/s", "end rev/s", "moved rev"], [
            [r["board"][7:], r["case"], tuple(r["events_s_mode_fault"][-1][1:]),
             round(r["events_s_mode_fault"][-1][0], 4),
             "-" if r["bridge_off_s"] is None else round(r["bridge_off_s"], 4),
             round(r["peak_phase_A"], 1), round(r["tail_peak_phase_A"], 1),
             round(r["peak_speed_rev_s"], 1), round(r["end_speed_rev_s"], 2), round(r["moved_rev"], 3)]
            for r in load(kind)])

    print("### Against published hardware (x1)\n")
    published = {"idle": "2183", "position hold": "3491/3495", "trajectory": "3665/3671",
                 "trajectory, field weakening enabled": "3907"}
    timing = load("timing")
    pick = lambda fw, mode: next(int(r["final_timer"]["p50"]) for r in timing if r["firmware"] == fw
                                 and r["board"] == "moteus-x1" and r["pwm_arg"] == 0
                                 and r["mode_name"] == mode)
    table(["mode", "hardware, vendor README", "release 1.2.1 emulated", "pinned commit emulated"],
          [[m, h, pick("release-1.2.1", m), pick("pinned", m)] for m, h in published.items()])


if __name__ == "__main__":
    main()
