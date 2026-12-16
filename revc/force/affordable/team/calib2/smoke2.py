import numpy as np
from revc.force.affordable import jobs as J
from revc.force.affordable.team.spread import arms as A
from revc.force.affordable.team.calib import station as S
from revc.force.affordable.team.calib2 import recipes as R
case=J.sample(J.POP["train"],0)
q0=A.nominal(case); w,r=A.draw(case,q0); q=q0.modify(world=w,rig=r)
print({k:q.law[k] for k in ("newton_A","coulomb","traction","max_I","mpr","guide")}, q.rig["resolution"], q.world["ratio"])
na,cn=q.law["newton_A"],q.law["coulomb"]
rec=S.stop_ramp(q,peak_A=(6+1.5*cn)/na,ramp_s=1.,rng=np.random.default_rng(0))
for j in range(0,len(rec["t"]),60):
    print(f'{rec["t"][j]:.2f} leg={rec["leg"][j]:+.0f} i={rec["i_set"][j]:.4f} F={rec["ref_N"][j]:.3f} pos={rec["pos"][j]:.4g} raw={rec["raw"][j]:.3f}')
