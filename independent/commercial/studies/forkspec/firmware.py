"""Does the unchanged moteus image live with a stop circuit between processor and gate driver? SPDX-License-Identifier: MIT

    studies/forkspec/emu/cargo build --release --locked       (from independent/commercial)
    bin/light python3 -B -m studies.forkspec.firmware         (about 40 s, writes firmware.json)
VENDOR CODE EXECUTED (firmware image, unchanged) in the vendor's processor and motor model. The gates, the latch and the driver chip's sleep are OUR model (emu/stop.rs)."""
import json, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; EXE, ELF = TOP / 'build/forkspec/target/release/stop', TOP / 'build/firmware/moteus.elf'
RUNS = [(b, s, w, n) for b in ('c1', 'x1') for s, w, n in (('stop', 'latch', 'low'), ('stop', 'latch', 'quiet'), ('glitch', 'latch', 'low'), ('glitch', 'latch', 'quiet'), ('frozen', 'latch', 'low'), ('frozen', 'plain', 'low'),
                                                          ('lost', 'latch', 'low'), ('lost', 'hiz', 'low'), ('hasty', 'latch', 'low'), ('boot', 'latch', 'low'), ('boot', 'latch', 'quiet'))]
def run(board, what, wiring, nfault):
    r = subprocess.run([str(EXE), str(ELF), board, what, wiring, nfault], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return [json.loads(l) for l in r.stdout.splitlines()]
def main():
    out = [dict(board=b, scenario=s, wiring=w, nfault=n, steps=run(b, s, w, n)) for b, s, w, n in RUNS]
    (HERE / 'firmware.json').write_text(json.dumps(dict(label='vendor code executed, unchanged image; circuit and driver sleep are our model', rows=out), indent=1) + '\n')
    for r in out:
        print(r['board'], r['scenario'], r['wiring'], r['nfault'])
        for s in r['steps']: print('   ', s['step'].ljust(58), 'on' if s['outputs_on'] else '--', 'steps', s['on_steps'], 'danger', s['danger'], 'mode', s['mode'], 'fault', s['fault'], 'EN low', s['enable_low_us'], 'seen', s['fault_seen_us'], 'gap', s['gap_us'], 'edges', s['edges'])
if __name__ == '__main__': main()
