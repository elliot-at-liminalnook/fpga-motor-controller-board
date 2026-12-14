"""Validate a frequency-domain screen against the two executed current loops."""
from dataclasses import replace,asdict
from statistics import fmean,pstdev
import argparse
import cmath
import math
from . import excite,frequency,analog,model,tune
from .excite import START,N,BINS,RATE,Case
from .variants import ALIGNED,SHORT,FULL
from .held import HERE,EVIDENCE,digest,need,canonical
from .baseline import save,tab,rounded

BASE=(Case('nominal'),Case('low',25.),Case('high',50.4),Case('smaller_L',50.4,8.8))
CORNERS=(Case('hot',25.,19.2,.077),Case('fast',50.4,8.8,.027,delay_us=5),
         Case('delayed',33.6,16.,delay_us=120))
CASES=(('original',SHORT,BASE),('later',ALIGNED,BASE+CORNERS),
       ('average',FULL,(BASE[0],BASE[3])),('adjusted',ALIGNED,BASE+CORNERS))
STIMULUS=excite.program()
AFTER=START+2*N
BUMP=AFTER+120
REV=BUMP+160
LETGO=REV+160


def configure(c):
    kp,ki=tune.coefficients(c.volts,c.R)
    return replace(c,kp=kp,ki=ki)


def capture(tag,design,cases):
    vary=tag=='adjusted'
    batch=[(configure(c) if vary else c,STIMULUS) for c in cases]
    raw,meta=excite.execute(design,batch,tune=vary)
    meta.update(design=asdict(design),cases=[asdict(c) for c,_ in batch])
    return batch,raw,meta


def sweep(tag,design,case,z,a):
    # Reload the command word as committed. The q word is the preceding
    # completed result. At steady state use two independent cycle blocks.
    p=frequency.plant(design.average,design.sample,case.uH,case.R+frequency.EXTRA,case.delay_us)
    gains=frequency.gains(case.kp,case.ki,case.volts)
    rows=[]
    for k in BINS:
        f=k*RATE/N
        def read(base):
            def t(field,delay=0):
                return excite.tone([r[a+field] for r in z[base+delay:base+delay+N]],k)
            ref=t('ref')
            need(abs(abs(ref)-excite.AMPLITUDE)<.001,'Unexpected excitation')
            return t('mean')/ref,t('last',1)/ref,t('sensed')/ref
        first=read(START)
        second=read(START+N)
        T,Y,S=[(u+v)/2 for u,v in zip(first,second)]
        model_L,model_T=frequency.discrete(p,f,gains)
        model_Y=model_L/(1+model_L)
        need(abs(1-Y)>1.e-5,'Unresolved return estimate')
        L=Y/(1.-Y)
        def arg(value):return math.degrees(cmath.phase(value))
        rows.append(rounded(dict(variant=tag,case=case.name,axis=a,hz=f,physical=abs(T),
           phase_deg=arg(T),feedback=abs(Y),feedback_deg=arg(Y),return_gain=abs(L),
           return_phase_deg=arg(L),estimated_physical=abs(model_T),estimated_return=abs(model_L),
           physical_error=abs(T-model_T),observation_error=abs(Y-model_Y),arithmetic_error=abs(Y-S),
           repeat_gap=max(abs(u-v) for u,v in zip(first,second)))))
    return rows


def crossing(rows,k,cut,phase=None):
    pairs=[(a,b) for a,b in zip(rows,rows[1:]) if a[k]>=cut>b[k]]
    if not pairs: return '', '',0
    a,b=pairs[0]
    fraction=math.log(a[k]/cut)/math.log(a[k]/b[k])
    freq=a['hz']*(b['hz']/a['hz'])**fraction
    angle=''
    if phase:
        # Interpolate along the shortest arc.
        d=math.remainder(b[phase]-a[phase],360.)
        angle=180.+a[phase]+fraction*d
        if angle>180.:angle-=360.
    return freq,angle,len(pairs)


def score(tag,design,c,z,a,rows):
    need(all(r['live']==3 and r['grant']==1 and r['over']==0 and r['feedback']==3 for r in z[80:]),
         'Loop disabled or clipped')
    sign=1 if a=='a' else -1
    need(all(abs(r[a+'ref']-wave[a=='b'])<=80/65536. for r,wave in zip(z[80:],STIMULUS[80:])),
         'Command word or timestamp changed')
    mean=[sign*r[a+'mean'] for r in z]
    peak=max(r[a+'peak'] for r in z)
    def reach(start,horizon,value):
        return next(((j+.5)*50. for j,w in enumerate(mean[start:horizon]) if w>=value),'')
    bump=mean[BUMP:REV]
    settle=[j for j,w in enumerate(bump) if abs(w-16.)>.08]
    last=(max(settle)+1 if settle else 0)
    p=frequency.plant(design.average,design.sample,c.uH,c.R+frequency.EXTRA,c.delay_us)
    g=frequency.gains(c.kp,c.ki,c.volts)
    unity,pm,count=crossing(rows,'return_gain',1.,'return_phase_deg')
    bw,_,crossings=crossing(rows,'physical',math.sqrt(.5))
    projected=frequency.margins(p,g)
    need(projected is not None,'Unresolved model')
    u,margin,bandwidth=projected
    predicted=frequency.step(p,g)
    observed_os=100.*(max(bump)-16.)/4.
    est=100.*(max(predicted)-1.)
    candidates=[r for r in rows if 250<=r['hz']<=3000]
    max_error=max(max(r['physical_error'],r['observation_error']) for r in candidates)
    repeat=max(r['repeat_gap'] for r in candidates)
    one=next(r['physical'] for r in rows if r['hz']==1000.)
    return rounded(dict(variant=tag,case=c.name,axis=a,supply_V=c.volts,R_Ohm=c.R,L_uH=c.uH,
                delay_us=c.delay_us,kp=c.kp,ki=c.ki,bandwidth_Hz=bw,unity_Hz=unity,margin_deg=pm,
                bandwidth_crossings=crossings,unity_crossings=count,gain_1kHz=one,
                max_gain=max(r['physical'] for r in rows),max_phase_A=peak,
                startup_90_us=reach(100,START,10.8),bump_90_us=reach(BUMP,REV,15.6),
                bump_os_pct=observed_os,settle_2pct_us=last*50 if last<len(bump) else '',
                error_5ms_A=mean[LETGO+100],last_ms_A=fmean(mean[-20:]),sd_last_ms_A=pstdev(mean[-20:]),
                analytic_bandwidth_Hz=bandwidth,analytic_unity_Hz=u,analytic_margin_deg=margin,
                analytic_os_pct=est,max_complex_error=max_error,repeats=repeat,
                signal='three nominal thresholds met' if (count==crossings==1 and pm>=45. and bw>=1000.
                      and observed_os<=15.) else 'review needed'))


def analyze(tag,design,batch,raw):
    points=[]
    summary=[]
    traces=[]
    for case,_ in batch:
        z=raw[case.name]
        for a in 'ab':
            rows=sweep(tag,design,case,z,a)
            points.extend(rows)
            summary.append(score(tag,design,case,z,a,rows))
        if case.name in ('nominal','delayed') and tag in ('original','adjusted'):
            for j,r in enumerate(z):
                if 70<=j<240 or BUMP-20<=j<=LETGO+125 or (j>=LETGO and j%10==0):
                    traces.append(rounded(dict(variant=tag,case=case.name,period=j,ms=.05*j,
                                   q_A=r['amean'],ref_A=r['aref'],seen_A=r['asensed'],reported_A=z[j+1]['alast'],
                                   d_A=r['ad'],lo_A=r['alo'],hi_A=r['ahi'])))
    return points,summary,traces

def check(rows):
    lookup={(r['variant'],r['case'],r['axis']):r for r in rows}
    need(len(lookup)==len(rows)==40,'Missing channel or case')
    for row in rows:
        if row['case']!='delayed':
            need(row['max_complex_error']<.1 and row['repeats']<.1,
                 'Mismatch outside the documented comparison band')
        need(abs(row['analytic_margin_deg']-row['margin_deg'])<3.,'Crossover estimate changed')
    for a in 'ab':
        def result(tag,c):
            return lookup[tag,c,a]
        need(result('later','hot')['bandwidth_Hz']<320.,'Reference low-bandwidth case lost')
        need(result('later','fast')['bump_os_pct']>15.,'Reference overshoot lost')
        lag=result('adjusted','delayed')
        need(lag['margin_deg']<32. and lag['bump_os_pct']>50. and lag['max_gain']>2.5,
             'Injected late feedback should be rejected by independent scoring')
        for c in ('nominal','low','high','hot','fast','smaller_L'):
            row=result('adjusted',c)
            need(row['bandwidth_Hz']>=1000. and row['margin_deg']>=45. and row['bump_os_pct']<=15.,
                 'Candidate response no longer meets the three test criteria')
        need(abs(result('adjusted','nominal')['last_ms_A'])>.020,
             'Preserve the zero-return failure')


def run(record=False):
    analog.verify()
    model.check_sources()
    sources={s:digest(HERE/s) for s in ('tracking.py','excite.py','frequency.py','variants.py','tune.py')}
    info=dict(sources=sources,profiles={})
    metrics=[]
    points=[]
    trace=[]
    for tag,spec,cases in CASES:
        batch,z,info['profiles'][tag]=capture(tag,spec,cases)
        p,m,t=analyze(tag,spec,batch,z)
        metrics.extend(m)
        points.extend(p)
        trace.extend(t)
        print(tag,len(m),'axes measured',flush=True)
    check(metrics)
    for name,data in (('response.csv',tab(metrics)),('frequency.csv',tab(points)),
                      ('response-trace.csv',tab(trace)),('response.json',canonical(info))):
        save(EVIDENCE/name,data,record)
    print('Reproduced',len(points),'frequency responses. Delayed feedback remains uncontrolled.')


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--record',action='store_true')
    run(arg.parse_args().record)
