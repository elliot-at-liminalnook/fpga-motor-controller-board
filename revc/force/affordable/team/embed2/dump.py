from revc.force.affordable.team.final import candidates as C
from revc.force.affordable.team import common as c
from revc.force.affordable import jobs as j
case=c.devices("development",1)[0]
q,eng=C.P_priced(case)
L=q.law
for k in ("outer","dither","dither_hz","dither_start","dither_end","newton_A","max_I","relax","relax_max","mode","omega","kt","phase_R","mpr","max_speed","near_rate","spring","guide","tare"):
    print(k,L.get(k))
w=q.device.world|q.world
for k in ("r","kt","ratio","radius","dry","per_load","pre","hard_share","gap"):
    print("w",k,w.get(k))
print(type(j.POP["development"]), j.POP.keys())
