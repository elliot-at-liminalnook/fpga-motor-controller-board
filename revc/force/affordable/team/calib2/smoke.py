import time, json
from revc.force.affordable import jobs as J
from revc.force.affordable.team.calib2 import recipes as R
from revc.force.affordable.team.final import evaluate as E, bench as B
t=time.time(); case=J.sample(J.POP["train"],0)
arms,info=R.build(case); print("build",time.time()-t); print(json.dumps(info,default=float))
for k,q in arms.items():
    t=time.time(); r=E._result(q,3,B.engine); print(k, r.get("success"), round(time.time()-t,2))
