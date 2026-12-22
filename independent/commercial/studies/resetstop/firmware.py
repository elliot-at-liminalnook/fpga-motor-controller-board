#!/usr/bin/env python3
"""Reset the real moteus firmware while it drives a simulated motor. SPDX-License-Identifier: MIT

    studies/resetstop/emu/cargo build --release --locked
    python3 -B -m studies.resetstop.firmware [trip] [board ...]      (from independent/commercial, about 12 min, one light job at a time)

Vendor code executed (firmware, unmodified image) in the vendor's processor and motor model. What the pins do while reset is
low, the 16 MHz start clock and saved flash are OURS. Every reset here is a complete one, whatever the pulse length, so 'glitch' and
'frozen' test what the firmware does AFTER a clean reset. They say nothing about weak or slow pulses on a real chip. Writes firmware.json.
"""
import json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]
EXE, ELF = TOP / 'build/resetstop/target/release/reset', TOP / 'build/firmware/moteus.elf'
SCENARIOS = {'silent': 'held 50 ms, then released, host says nothing', 'ask': 'held 50 ms, released, host only asks for status',
             'same': 'held 50 ms, released, host keeps sending the old position 3.2 turns', 'glitch': 'reset with no hold time, host keeps sending. Assumes the pulse was long enough',
             'frozen': 'program frozen 20 ms with the last voltages applied, then held 50 ms. Assumes a frozen chip resets like a running one'}

TRIP = {'c1': 260, 'n1': 200, 'x1': 200}      # mV, trip.json


def run(board, what):
    r = subprocess.run([str(TOP / 'bin/light'), str(EXE), str(ELF), board, what], capture_output=True, text=True, env=dict(os.environ, RTIMEOUT='280'))
    if r.returncode: raise RuntimeError(f'{board} {what}: {r.stderr[-800:]}')
    return [json.loads(l) for l in r.stdout.splitlines()]


def main():
    f = HERE / 'firmware.json'; out = json.loads(f.read_text()) if f.exists() else {}
    out['label'] = 'vendor code executed in the vendor emulator, from the first instruction after reset. ASSUMED by our reset model, not evidence: that any pulse resets everything, and that a frozen program makes no difference'
    out['scenarios'] = SCENARIOS
    todo = sys.argv[1:] or ['trip', 'c1', 'n1', 'x1']
    if 'trip' in todo: todo.remove('trip'); out['trip_setting'] = {b: run(b, f'trip{v}')[-1] for b, v in TRIP.items()}; f.write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out['trip_setting']), flush=True)
    for b in todo:
        for s in SCENARIOS: out.setdefault(b, {})[s] = run(b, s); f.write_text(json.dumps(out, indent=1) + '\n'); print(b, s, json.dumps(out[b][s][-1]), flush=True)


if __name__ == '__main__': main()
