"""Lost reduction and delayed plant response. Analytical offline counterexample."""
from itertools import product
import csv,sys
from cases import check
from pack_grants import Branch,Manager,LEASE,SKEW

def swap(current,poll,fall,guard):
    # Worst-case instantaneous rise on the replacement branch. The earlier
    # branch sees no updates and takes a linear ramp to zero after withdrawal.
    m=Manager(2,1,60000,15000)
    start=1000
    end=start+LEASE
    offer=m.issue([current,0],start,start)[0]
    check(m.issue([0,current],end-1,end-1)[1].value==0,'reservation')
    new=m.issue([0,current],end,end)[1]
    check(new.value==current,'reissue')
    latest=0
    for offset in (-SKEW,0,SKEW):
        for phase in range(poll):
            b=Branch(1,0,response_us=guard)
            check(b.apply(offer,start+offset),'first')
            # Find the first check which removes permission. Use local times.
            t=start+phase
            while b.current(t+offset):t+=poll
            check(not b.apply(offer,t+offset),'replay during decay')
            latest=max(latest,t+fall)
    check(latest-end==poll-1+fall-guard,'phase and skew bound')
    late=max(0,latest-end)
    # Plateau followed by the remaining part of the triangle.
    ramp=min(late,fall)
    peak=abs(current)*.001*(1+ramp/fall)
    excess=abs(current)*1e-6*(late-ramp+.5*ramp**2/fall) # mA us to mC
    check((peak<=abs(current)/1000)==(guard>=poll-1+fall),'overlap')
    return latest-end,round(peak,6),round(excess,6)

def run():
    for bad in (None,True,-1,LEASE-SKEW,.25):
        try:Branch(1,0,response_us=bad)
        except ValueError:continue
        raise AssertionError('invalid response')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('offer_mA poll_us fall_us response_us latest_zero_rel_us peak_A excess_mC'.split())
    for current,poll,fall in product((60000,-15000),(50,500),(50,250,1000)):
        for guard in (0,fall,poll+fall):
            w.writerow([current,poll,fall,guard,*swap(current,poll,fall,guard)])

if __name__=='__main__':run()
