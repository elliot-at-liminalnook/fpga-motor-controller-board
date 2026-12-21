"""Reserve the full prior budget before evaluating a diagnostic recording."""
from .identify import Refusal,require
from . import precheck as pc
from .service import budget
import numpy as np


def allocate(h,portion):
    a=h.approved
    a.check()
    for count in (32,16,8,4,1):
        try:
            plan=budget(h,count,portion=portion)
        except Refusal:
            if count==1:raise
            continue
        # One independent witness at every width, in every direction.
        # An approved evaluation path separately witnesses a quiet reset.
        extra=[]
        for n in (2,1):
            width=np.floor(plan.lengths[0]*168.e6/(2**n)+1.e-6)/168.e6
            if width>h.gap_s+200.e-9:extra.append(width)
        widths=(*extra,*plan.lengths)
        energy=6*a.bus_ceiling*a.current_ceiling*sum(x+h.release_s for x in widths)
        time=6*sum(max(plan.samples[-1,-1],x+12*h.slow_s,x+26.e-6) for x in widths)
        if time+plan.duration<=a.duration_s and energy+plan.energy<=a.energy_J:
            return plan,pc.Probe(widths,energy,time)
    raise Refusal('Insufficient time or energy for a complete diagnostic.')


def review(h,width,amp,step):
    """Reject a large first response immediately. Check wiring over 32 samples."""
    h.approved.check()
    require(np.isfinite([h.min_L,h.release_s,width,step,h.gap_s]).all() and
            min(h.min_L,h.release_s,step,h.gap_s)>0 and
            h.gap_s+200.e-9<width<.01 and amp.shape==(6,32,3) and
            np.isfinite(amp).all(),'Incomplete diagnostic evidence. Leave the test off.')
    cap=2./3.*h.approved.bus_ceiling*(width+h.release_s)/h.min_L
    require(cap<=h.approved.current_ceiling,'Check voltage and current bounds.')
    current=amp[:,:4,:].mean(axis=1)@pc.CLARKE
    if max(np.linalg.norm(current,axis=1))>1.01*cap+2*step:
        return 'Current rose too fast. Stop and check the motor identity and wiring.'
    average=amp.reshape(6,4,8,3).mean(axis=2)
    return pc.warning(h,width,average,step)
