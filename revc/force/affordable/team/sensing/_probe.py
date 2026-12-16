from revc.force.affordable.team import common as c
from revc.force.affordable import prototype as p
cs=c.devices("development",1)
q=c.cheap(cs[0])
w=cs[0].world
for k in sorted(w): 
    if any(s in k for s in ("beam","tip","face","sensor","spring","load","mass","pad")): print(k,w[k])
print("prof world",q.world)
print("rig",q.rig)
