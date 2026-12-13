"""Minimum detected-event width under the normalized trip extension assumptions."""
import csv,sys,math
from itertools import product
from cases import check

def drop(r1,r2,pf,threshold):
    return r1*r2/(r1+r2)*pf*1e-3*math.log(1/threshold)

def bounds(r,extra,width,skew):
    # The two release bounds start from full charge. A reduced initial charge
    # can only shorten the time to discharge. Nominal 100 ohm trip pull.
    ready=drop(1100,55,44+7,.4)
    run=drop(1100,110,16.5,.4)
    need=max(run,ready)
    # Delay in the memory path consumes a portion of the available pulse.
    # Ignore any hold gained from delayed deassertion.
    rise=1.1*r*(1.1+extra)*1e-3
    fall=45*(.9+extra)
    def duration(w):
        peak=-math.expm1(-max(0,w-skew)/rise)
        return w+(fall*math.log(peak/.6) if peak>.6 else 0)
    # Require the memory threshold to be crossed *before* the direct path
    # releases. Separate extrema of the RCs deliberately overbound variation.
    low,high=0.,need
    for _ in range(64):
        mid=(low+high)/2
        if duration(mid)<need:low=mid
        else:high=mid
    required=high
    # Independent inverse calculation for lag that still allows enough hold.
    if width<need:
        amplitude=.6*math.exp((need-width)/fall)
        allowed=width+rise*math.log1p(-amplitude)
        check((allowed>=skew)==(duration(width)>=need),'inverse width')
    else:allowed=None
    check(abs(duration(required)-need)<1e-9,'threshold')
    return (run,ready,rise,fall,required,allowed,duration(width),int(duration(width)>=need))

def run():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('charge_ohm stray_pF width_ns skew_ns run_ns ready_ns rise_ns fall_ns required_ns allowed_skew_ns hold_ns clears'.split())
    for args in product((100,250,500),(0,.5,1,2,5),(.4,.6,1.12,2.6),(0,.2)):
        w.writerow([*args,*bounds(*args)])


def corners():
    return product(('none','A_output','B_output'),(100,250,500),(.4,.6,1.12,2.6))

def predicted(r,width):
    # Actual combined high capacitance case. Check against conservative bound.
    rise=1.1*r*2.1e-3
    peak=-math.expm1(-(width-.2)/rise)
    total=width+max(0.,45*2.1*math.log(peak/.6))
    check(total+1.e-9>=bounds(r,1,width,.2)[-2],'lower envelope')
    if total<drop(1000,100,15,.5):state='missed'
    elif total<drop(1000,50,51,.5):
        run=math.exp(-total*11/15)
        ready=math.exp(-total*21/51)
        state='restarted' if 51*math.log(2*ready)>15*math.log(2*(1-run)) else 'inhibited'
    else:state='inhibited'
    return total,state

def experiment():
    from trip_hold import simulate
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('path ohms width_ns duration_ns expected coarse_ns coarse fine_ns fine'.split())
    for path,r,width in corners():
        row=[path,r,width,*predicted(r,width)]
        for step in (.04,.02):
            status,d=simulate(path,'rise',width,.0011*r,51,step,True,True)
            row.extend((d,status))
        w.writerow(row)
        sys.stdout.flush()

def verify(rows):
    for row,(path,r,width) in zip(rows,corners(),strict=True):
        check((row['path'],int(row['ohms']),float(row['width_ns']))==(path,r,width),'loaded memory trial')
        total,state=predicted(r,width)
        check(row['expected']==row['coarse']==row['fine']==state and
              all(abs(float(row[k])-total)<.18 for k in ('coarse_ns','fine_ns','duration_ns')),
              'loaded memory prediction')
if __name__=='__main__':experiment() if sys.argv[1:]==['--spice'] else run()
