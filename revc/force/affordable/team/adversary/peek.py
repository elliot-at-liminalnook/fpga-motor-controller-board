import time
from revc.force.affordable.team import common as c
from revc.force.affordable import motors, prototype as p
d=motors.drives()['gm28']
print({k:getattr(d,k) for k in dir(d) if not k.startswith('_') and not callable(getattr(d,k))})
devs=c.devices('development',4)
import numpy as np
keys=set()
for a in devs[1:]:
    for k in a.world:
        if a.world.get(k)!=devs[0].world.get(k): keys.add(k)
print('world keys varying', sorted(keys))
print('controller vary', [k for k in devs[0].controller if any(a.controller[k]!=devs[0].controller[k] for a in devs)])
for a in devs: print(a.index,a.gap,a.material,{k:a.world.get(k) for k in sorted(keys)})
q=p.configuration(devs[0],'gm28'); print('world', q.world); print('law', q.law)
t=time.time(); out,rows=c.scorecard(lambda x:c.cheap(x),devs[:1]); print(out,time.time()-t)
