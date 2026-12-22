"""What can the host computer see over the bus, with nothing bought? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.faults.host JOINT      -> host.json

The host polls at 1 kHz and reads each reply one period late. It sees only what the drive reports: measured currents (iq, id) and a fault code,
and whether replies arrive. Test values: 10 ms root-mean-square ripple of each reported current, over the largest in healthy runs on 8 development
units times 1.5. The threshold is checked on 8 selection units. OUR SIMULATION; moteus vendor code executed.
"""
import json, math, sys
from pathlib import Path
import numpy as np
from bench import bm
from studies.faults import joints as jt, nuisance as nu, defend as df, matrix as mx
HERE = Path(__file__).resolve().parent; RATE = 1000; N = 10; LATE = 2e-3


def seen(r):
    """The 1 kHz telemetry stream and its two ripple values, one row per host tick."""
    s = max(1, round(r['control_hz'] / RATE)); t = r.tr['t'][::s]; out = []
    for c in ('tele_iq', 'tele_id'):
        x = r.tr[c][::s]; d = np.abs(np.diff(x, prepend=x[:1])); out.append(np.sqrt(np.convolve(d * d, np.ones(N) / N, 'full')[:len(t)]))
    return t, np.array(out).T


def healthy(joint, stream):
    J = jt.JOINTS[joint]; cases = []
    for i in range(nu.COUNT[stream]):
        u, _ = nu.unit(stream, i, joint)
        for m in nu.MOTIONS:
            mv = 'fast' in m; sg = -1. if 'lower' in m else 1.; c = jt.case(joint, 'moteus set up', moving=mv, sign=sg, duration=.55, more=u)
            if not mv: c['faults'] = [{'t': .2, 'until': .3, 'type': 'ext_torque', 'value': .3 * J['i_max'] * J['kt'] * J['gear'] * (1 if 'up' in m else -1)}]
            if joint == 'finger' and mv: c['mech']['load']['wall']['pos_rad'] = .7 * J['amp']
            if joint == 'finger' and sg < 0: c['mech']['load'].pop('wall', None)
            cases.append(c)
    def red(r):
        t, x = seen(r); return x[t > .1].max(0)
    return np.array(bm.run_many(cases, trace=True, reduce=red))


FAULTS = {'encoder frozen': ({'type': 'enc_freeze'}, {}), 'current sensor stuck': ({'type': 'adc_zero', 'ch': 0}, {}), 'current sensor at half gain': ({'type': 'gain_step', 'ch': 0, 'value': .5}, {}),
          'phase open': ({'type': 'open_phase', 'ch': 0}, {}), 'encoder slipped half a turn': ({'type': 'enc_jump', 'value': None}, {})}


def main(joint):
    J = jt.JOINTS[joint]; dev = healthy(joint, 'development'); lim = 1.5 * dev.max(0); sel = healthy(joint, 'selection')
    out = dict(limit_a=lim.tolist(), development_units=8, selection_units=8, selection_runs=len(sel), selection_false_alarms=int((sel > lim).any(1).sum()), found={})
    for name, (f, ex) in FAULTS.items():
        for mv in (False, True):
            hits = []; code = 0
            for i in range(4):          # four development units each
                u, _ = nu.unit('development', i, joint); f2 = dict(f)
                if f2.get('value', 0) is None: f2['value'] = math.pi / J['pp']
                tf = jt.T0 + (J['dur'] / 2 if mv else 0); f2['t'] = tf
                r = bm.run(jt.case(joint, 'moteus set up', moving=mv, press=joint == 'finger' and not mv, duration=tf + .3, more=bm.merge(bm.merge(u, ex), {'faults': [f2]})), trace=True)
                t, x = seen(r); own = r['tele_fault_t'] if r['tele_fault'] else None; code += own is not None
                k = np.nonzero((t >= tf) & (x > lim).any(1))[0]; hits.append(None if not len(k) else float(t[k[0]] - tf + LATE)); hits[-1] = None if own is not None and hits[-1] and hits[-1] > own - tf else hits[-1]
            out['found'][f"{name} | {'moving' if mv else 'still'}"] = dict(units=4, drive_stopped_itself=code, host_first=sum(h is not None for h in hits), slowest_s=max((h for h in hits if h is not None), default=None))
    p = HERE / 'host.json'; d = json.loads(p.read_text()) if p.exists() else {'label': 'our simulation; moteus vendor code executed'}; d[joint] = out; p.write_text(json.dumps(d, indent=0) + '\n'); return out


if __name__ == '__main__':
    print(json.dumps(main(sys.argv[1]), indent=0))
