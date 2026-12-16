import numpy as np
from .. import common as c
from ... import lab, prototype as p
from .... import finger
d=c.devices('development',1)[0]
for name in ('micro','gm28'):
    q=p.configuration(d,name).modify(law={'mode':-1.})
    print(name, 'dry',q.world['dry'],'gap',d.gap, 'R',q.world['r'],'bus',q.world['bus'])
    for prof in ([.3],[.6,.3],[.15,.3]):
        u=np.concatenate([finger.schedule(.3,current=v,surface=d.gap) for v in prof])
        y=lab.run(q,u)
        print(prof,'F=%.4f N amps=%.4f q=%.4f x=%.6f finger=%.6f carrier=%.6f v=%.2e'%(y.actual[-1],y.amps[-1],y.q[-1],y.x[-1],y.finger[-1],y.carrier[-1],y.v[-1]))
