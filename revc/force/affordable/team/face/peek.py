from revc.force.affordable.team import common as c
from revc.force.affordable.team.final import candidates as C
from revc.force.affordable import jobs as j
import revc.force.finger as f
cs=c.devices("development",3)
for cs_ in cs:
    q,_=C.P_priced(cs_)
    w=q.device.world|q.world
    print(cs_.index, cs_.material, {k:v for k,v in w.items() if k.startswith(("face","pad","power","dissip","g1","g2","g3","t1","t2","t3","sense","tip","series","contact","film","elast","indent","beam","skin","under","common","guide","output"))})
    print(" law", {k:v for k,v in q.law.items()})
print(list(j.POP))
