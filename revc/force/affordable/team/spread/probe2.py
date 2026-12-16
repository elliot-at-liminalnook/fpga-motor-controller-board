import numpy as np
from . import arms as A
from ... import jobs as J, lab
from .... import finger
from ..calib import station as S
import sys
seed = J.POP[sys.argv[1]]
for i in range(int(sys.argv[2])):
    a = J.sample(seed, i)
    q0 = A.nominal(a); w, r = A.draw(a, q0); q = q0.modify(world=w, rig=r)
    na = q.law['newton_A']; ww = q.device.world | q.world
    n = int(.4*J.HZ); up = np.linspace(0, .234, n)
    cur = np.r_[np.zeros(400), up, np.zeros(2000)]
    u = finger.schedule(len(cur)/J.HZ, surface=.05); u[:, list(finger.INPUT).index('current')] = cur
    y = lab.run(q.modify(law=S.INERT), u); pos = np.asarray(y.encoder)
    step = q.rig['resolution']*q.world['ratio']*q.law['mpr']
    out = []
    for cnt in (100, 200, 300, 500, 1000, 3000):
        k = np.flatnonzero(pos - pos[400] > cnt*step)
        out.append(round(na*cur[k[0]]/ww['dry'], 3) if len(k) else None)
    print(i, 'pre', ww.get('pre'), 'hs', ww.get('hard_share'), 'kt', round(ww['kt']/0.0015626,3), 'offsetN', round(ww['offset']*na,3), 'ratios', out, 'travel mm', round(np.ptp(pos)*1e3,2))
