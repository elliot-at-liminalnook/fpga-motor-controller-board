"""Compare gain policies under uncertainty. These are numerical experiments."""
import argparse
from itertools import product
from .frequency import plant,step,gains,margins,discrete,EXTRA
from .tune import coefficients
from .baseline import rounded,save,tab
from .held import HERE,EVIDENCE,canonical,digest,need

# Bounds span the replay tests and three mismatches in measured resistance.
VOLTAGES=(25.,33.6,50.4)
R_EST=(.027,.039,.059,.077)
L_ACT=(8.8,16.,19.2)
DELAY=(0,5)
R_ERROR=(.9,1.,1.1)
POLICIES=('fixed','volts','r24','r28','r31','r34','r36')


def settings(name,v,r):
    if name=='fixed':
        return 1285,1333
    return coefficients(v,.039 if name=='volts' else r,
                      strength=.31 if name=='volts' else int(name[1:])/100.)


def sweep():
    for policy in POLICIES:
        for v,r,L,d,mismatch in product(VOLTAGES,R_EST,L_ACT,DELAY,R_ERROR):
            kp,ki=settings(policy,v,r)
            resist=(r+EXTRA)*mismatch
            p=plant(True,1680,L,resist,d)
            g=gains(kp,ki,v)
            unity,pm,bw=margins(p,g)
            curve=step(p,g)
            os=100.*max(0.,max(curve)-1.)
            settle=50*max((j+1 for j,x in enumerate(curve) if abs(x-1.)>.02),default=0)
            peak=max(abs(discrete(p,f,g)[1]) for f in range(100,10000,100))
            yield rounded(dict(policy=policy,V=v,estimated_winding_Ohm=r,actual_total_Ohm=resist,
                         L_uH=L,extra_us=d,kp=kp,ki=ki,pm_deg=pm,bw_Hz=bw,unity_Hz=unity,
                         peak_gain=peak,settle_us=settle,step_os_pct=os,
                         missed=int(bw<1000. or pm<45. or os>15.)))


def summarize(rows):
    def small(field):return min(r[field] for r in rows)
    def large(field):return max(r[field] for r in rows)
    return dict(policy=rows[0]['policy'],count=len(rows),missed=sum(r['missed'] for r in rows),
                bandwidth_low=small('bw_Hz'),bandwidth_high=large('bw_Hz'),slow_settle_us=large('settle_us'),
                worst_phase=small('pm_deg'),overshoot=large('step_os_pct'),peak=large('peak_gain'))


def run(record=False):
    rows=list(sweep())
    overview=[summarize([r for r in rows if r['policy']==name]) for name in POLICIES]
    need(len(rows)==len(POLICIES)*216,'Grid size')
    fails={r['policy']:r['missed'] for r in overview}
    need(fails['fixed'] and fails['volts'] and fails['r24'] and not fails['r31'],'Sensitivity lost')
    meta={f:digest(HERE/f) for f in ('frequency.py','tune.py','schedule.py')}
    for file,body in (('gain-screen.csv',tab(rows)),('gain-options.csv',tab(overview)),
                      ('gain-screen.json',canonical(meta))):
        save(EVIDENCE/file,body,record)
    print(tab(overview))


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--record',action='store_true')
    run(arg.parse_args().record)
