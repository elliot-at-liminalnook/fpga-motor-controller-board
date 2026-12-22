"""The stop input of the copied board: how fast, how noisy, and what a wrong plug does to it. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.forkspec.stopin        (from independent/commercial; a few seconds; writes stopin.json)
OUR SIMULATION (ngspice). RUN comes in on the connector: series resistor, then a pull-down, capacitor and 5.1 V zener at a Schmitt buffer (a gate with two thresholds, so slow edges do not chatter).
Facts read: SN74LVC1G17 SCES351Y p. 6, at a 3 V supply: rising threshold 1.48 to 1.92 V, falling 0.89 to 1.2 V. Zener: onsemi BZX84C2V4LT1/D, BZX84C5V1, 4.8 to 5.4 V."""
import json, math, re, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE.parents[1] / 'build/forkspec/stopin'
R1, R2, C = 10e3, 10e3, 10e-9; UP, DOWN, ABS = (1.48, 1.92), (.89, 1.2), 5.5   # ABS: the buffer's highest recommended input, same page
WORST = dict(r1=10.1e3, r2=10.1e3, c=11e-9, up=5.25)            # slowest parts: 1 % resistors, 10 % capacitor, 5 % high supply. Without these the times are nominal, not limits
def starts_until(up=5., r1=R1, r2=R2): return up - UP[1] * (r1 + r2) / r2      # by hand: how far the stop board's ground may sit BELOW the drive's before a healthy RUN no longer counts as RUN
def net(case, r1=R1, r2=R2, c=C, up=5., shift=0., wire=100e-12, edge=38.):
    """drive RUN `up` volts until 100 us, then the named event. `wire` couples `edge` volts of a switching motor wire onto RUN when the wire is open."""
    src = {'low': f'V1 src 0 PWL(0 {up} 100u {up} 100.05u {shift})\nR0 src run 10', 'open': f'V1 src 0 {up}\nS1 src run ctl 0 sw\nVc ctl 0 PWL(0 1 100u 1 100.05u 0)',
           'open noisy': f'V1 src 0 {up}\nS1 src run ctl 0 sw\nVc ctl 0 PWL(0 1 100u 1 100.05u 0)\nVn n 0 PULSE(0 {edge} 5u 50n 50n 16.6u 33.3u)\nCn n run {wire}', 'wrong plug': 'V1 src 0 PWL(0 0 100u 0 100.05u 48)\nR0 src run 0.1'}[case]
    return f'''stop input
.model sw SW(VT=0.5 VH=0.1 RON=10 ROFF=1e9)
.model z D(IS=1e-14 BV=5.1 IBV=5m RS=5)
{src}
R1 run in {r1}
R2 in 0 {r2}
C1 in 0 {c}
Dz 0 in z
.options reltol=1e-4
.tran 0.1u 1200u 0 0.1u
.control
run
wrdata OUT v(in)
.endc
.end
'''
def run(case, **k):
    WORK.mkdir(parents=True, exist_ok=True); tag = re.sub(r'\W', '_', case + ''.join(f'_{a}_{b}' for a, b in sorted(k.items()))); out = WORK / f'{tag}.txt'
    (WORK / f'{tag}.cir').write_text(net(case, **k).replace('OUT', str(out)))
    r = subprocess.run(['ngspice', '-b', str(WORK / f'{tag}.cir')], capture_output=True, text=True, timeout=60)
    if not out.exists(): raise RuntimeError(r.stdout[-500:] + r.stderr[-500:])
    p = [tuple(map(float, l.split()[:2])) for l in out.read_text().splitlines()]; out.unlink()
    t0 = 100e-6; start = [v for t, v in p if t < t0][-1]; after = [(t - t0, v) for t, v in p if t >= t0]
    first = lambda level: next((round(t * 1e6, 2) for t, v in after if v < level), None)
    settled = [v for t, v in after if t > 700e-6]
    return dict(case=case, **k, high_V=round(start, 3), stop_us=[first(DOWN[1]), first(DOWN[0])], rest_max_V=round(max(settled), 3), rest_min_V=round(min(settled), 3), peak_V=round(max(v for _, v in after), 3))
def hand(case, r1=R1, r2=R2, c=C, up=5., shift=0., wire=100e-12, edge=38.):
    """Divider, one time constant, and a charge divider for the coupled noise."""
    hi = up * r2 / (r1 + r2); par = r1 * r2 / (r1 + r2); f = shift * r2 / (r1 + r2); tau = (par if case == 'low' else r2) * c
    t = lambda v: tau * math.log((hi - f) / (v - f)) * 1e6 if v > f else None
    return dict(high_V=hi, stop_us=[t(DOWN[1]), t(DOWN[0])], noise_V=edge * wire / (wire + c), wrong_plug_mA=(48 - 5.1) / r1 * 1e3, wrong_plug_W=(48 - 5.1) ** 2 / r1)
CASES = [('low', {}), ('low', dict(shift=1.)), ('low', dict(shift=1.7)), ('low', dict(shift=2.)), ('open', {}), ('open noisy', {}), ('open noisy', dict(c=1e-9)), ('wrong plug', {}), ('low', dict(up=3.3)), ('low', dict(shift=1.7, **WORST)), ('low', WORST), ('open', WORST)]
def main():
    rows = [dict(sim=run(c, **k), hand=hand(c, **k)) for c, k in CASES]
    (HERE / 'stopin.json').write_text(json.dumps(dict(label='our simulation', rows=rows), indent=1) + '\n')
    for r in rows: print(r['sim'], '\n     hand', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r['hand'].items()})
if __name__ == '__main__': main()
