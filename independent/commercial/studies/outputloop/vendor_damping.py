"""Does stock moteus firmware take a torque request and add motor damping by itself, at its own rate?
Vendor code executed (moteus dfd74db, through adapters/moteus) on the shared bench; motor and electronics are our simulation.
A free 5208 motor gets a torque step with position gain 0 and damping K. If the drive does the damping, speed settles at torque / K
with time constant J / K. bin/light python3 -m studies.outputloop.vendor_damping -> results/vendor_damping.json"""
import json, pathlib
import numpy as np
from bench import bm
RATE = dict(libmoteus=30000, libmoteus_n1=20000, libmoteus_x1=15000)
OUT = pathlib.Path(__file__).with_name('results')
def one(board, K, tau=.05, filt=None):
    J = bm.MOTORS['mj5208']['rotor_j']; T = J/K; off = {'t': 0, 'mode': 'impedance', 'pos_rad': 0, 'kp_nm_rad': 0., 'kd_nm_s_rad': K, 'ff_nm': 0.}
    r = bm.run(bm.case(board, 'mj5208', free=True, duration=.2, more={'commands': [off, dict(off, t=.1, ff_nm=tau)], 'duration_s': .1+max(.05, 10*T), 'options': {'motor_position.sources.0.pll_filter_hz': RATE[board]/10} if filt else {}}), trace=True)
    if not r.ok: return dict(board=board, K=K, error=str(r.err or r.get('init')))
    t, w = r.tr['t'], r.tr[next(k for k in ('w', 'omega', 'speed', 'wm') if k in r.tr)]; end = w[t > t[-1]-.02].mean(); k = np.argmax((t > .1) & (w > .632*end))
    return dict(board=board, K=K, speed_filter=filt or 'tool default at 200 Hz current bandwidth', torque=tau, final_speed=float(end), hand_final_speed=tau/K, rise_ms=float(1e3*(t[k]-.1)), hand_rise_ms=1e3*T, fault=r['tele_fault'])
if __name__ == '__main__':
    R = [one(b, K) for b in ('libmoteus', 'libmoteus_n1', 'libmoteus_x1') for K in (.001, .004)]+[one(b, .03, .1, o) for b in ('libmoteus', 'libmoteus_n1', 'libmoteus_x1') for o in (None, 'widest')]
    for r in R: print(r)
    (OUT/'vendor_damping.json').write_text(json.dumps(R, indent=1)+'\n')
