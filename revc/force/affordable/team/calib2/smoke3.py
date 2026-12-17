import numpy as np
from revc.force.affordable import jobs as J
from revc.force import finger
from revc.force.affordable.team.calib2 import recipes as R
case=J.sample(J.POP["train"],12)
arms,info=R.build(case,["e","e_tr0"])
p=arms["e"]
u=np.asarray(p.device.inputs(3,0)); names=list(finger.INPUT)
print(u.shape)
for j,n in enumerate(names):
    col=u[:,j]
    if np.ptp(col)>0 or col[0]!=finger.INPUT[n]: print(n, col[0], col.min(), col.max())
