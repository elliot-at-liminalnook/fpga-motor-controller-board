"""Fit a Hall response to two plots and check the fit on two other plots."""
import argparse
import csv
import math
import re
import subprocess as sp
import tempfile
import xml.etree.ElementTree as ET
import numpy as np
from scipy.optimize import least_squares
from .held import HERE,ROOT,WORK,EVIDENCE,need,digest,canonical,data_hash
from .baseline import tab,rounded,save
from . import frontend

LOG=HERE/'reference/current-sources.csv'
SOURCE=ROOT/'docs/datasheets/revc/tmcs1133.pdf'
SOURCE_HASH=next(row['sha256'] for row in csv.DictReader(LOG.read_text().splitlines())
                 if row['file']==SOURCE.name)
PLOTS={'magnitude':(525,584),'phase':(586,645),'rise':(434,447,448),'fall':(467,480,481)}
FREQUENCIES=np.geomspace(20.,2.2e6,240)
MARKS=(100.,1000.,20000.,60000.,100000.,120000.,250000.,5.e5,1.e6,1.1e6,2.e6)


def paths():
    need(digest(SOURCE)==SOURCE_HASH,'Unexpected Hall data sheet')
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as work:
        cmd=['pdftocairo','-svg','-f','11','-l','11',str(SOURCE),'p.svg']
        sp.run(cmd,cwd=work,check=True)
        p=ET.parse(work+'/p.svg').findall('.//{*}path')
    def coordinate(i):
        d=p[i].get('d')
        need(not re.search(r'[CQAHV]',d),'Unexpected plot command')
        return np.array([list(map(float,y)) for y in
                re.findall(r'[ML] ([-.0-9]+) ([-.0-9]+)',d)]).T
    result={}
    for name,(border,*lines) in PLOTS.items():
        a,b=coordinate(border)
        need(len(a)==5 and np.ptp(a)>100 and np.ptp(b)>100,'Plot box')
        curves=[]
        for i in lines:
            x,y=coordinate(i)
            need(len(x)>600 and np.all(np.diff(x)>0) and
                 p[i].get('transform')==p[border].get('transform'),'Plot path')
            x=(x-a.min())/np.ptp(a)
            y=(y-b.min())/np.ptp(b)
            need(.0<=min(x)<.02 and .83<max(x)<=1. and
                 .0<=min(y)<max(y)<=1.,'Bounds')
            if len(lines)==1:
                # Six log decades, -12 to +6 dB or -120 to +60 degrees.
                curves.append((10**(1.+6*x),(18.*y-12.)*(10 if name=='phase' else 1)))
            else:
                # Eight divisions at 100 ns per division, with a current
                # input (black) and sensor output (red) on separate scales.
                need(('100%' in p[i].get('stroke'))==bool(curves),'Legend')
                levels=np.interp(np.arange(801),x*800.,y)
                before=np.median(levels[:60])
                after=np.median(levels[-200:])
                need((1 if name=='rise' else -1)*(after-before)>.25,'Step direction')
                curves.append((levels-before)/(after-before))
        result[name]=tuple(curves) if len(lines)>1 else curves[0]
    return result


def response(x,f):
    # Two isolated unity-gain poles plus an optional low-frequency shelf.
    # Neither model includes other signal paths or transport delay.
    a,b,g,h=x
    s=1.e-9j*math.tau*f
    return (1.+h*s/(s+g*math.tau*1.e-6))/((1.+a*s)*(1.+b*s))


def ramp(t,a,b):
    # Ramp response of two unity gain poles. The limit at equal poles
    # is evaluated directly to avoid division by a very small interval.
    if abs(a-b)<1.e-5:
        u=.5*(a+b)
        return t-2.*u+(t+2.*u)*np.exp(-t/u)
    return t+(a*a*np.expm1(-t/a)-b*b*np.expm1(-t/b))/(a-b)


def simulate(config,drive):
    # Exact response at a 1 ns grid to the plotted piecewise-linear
    # current. Evaluate the slower shelf at the output if requested.
    a,b,g,h=config
    t=np.arange(len(drive),dtype=float)
    u=drive-drive[0]
    # Segment j spans t=j to j+1. Its first effect is at j+1,
    # since the response to a unit ramp is zero at the origin.
    derivative=np.diff(u,append=u[-1])
    kernel=np.diff(ramp(t,a,b),prepend=0.)
    first=np.convolve(derivative,kernel)[:len(t)]
    if h:
        # Attenuate the high shelf at DC using the sampled low pass.
        # The 1 ns interval is much shorter than the fitted shelf pole.
        rate=math.tau*g*1.e-6
        smooth=np.convolve(first,-math.expm1(-rate)*np.exp(-t*rate))[:len(t)]
        first+=h*(first-smooth)
    return first+drive[0]


def crossing(x,value):
    ls=np.flatnonzero((x[:-1]<value)&(x[1:]>=value))
    need(len(ls)>0,'No crossing')
    t=ls[0]
    return float(t+(value-x[t])/(x[t+1]-x[t]))


def fit(raw):
    db,deg=[np.interp(FREQUENCIES,*raw[k]) for k in ('magnitude','phase')]
    def frequency(args):
        u=response(args,FREQUENCIES)
        return np.r_[np.angle(u,deg=True)-deg,(20.*np.log10(abs(u))-db)*10.]
    def step(args):
        return np.concatenate([simulate((*args,1.,0.),raw[k][0])-raw[k][1]
                               for k in ('rise','fall')])
    # Fit frequency and time domains independently. Express frequency
    # in kHz and time in ns so numerical variables have similar scales.
    tone=least_squares(frequency,[125.,60.,1.,.02],
            bounds=([1.,1.,.05,-.05],[400.,400.,50.,.12]))
    edge=least_squares(step,[58.,30.],bounds=([1.,1.],[400.,400.]))
    need(tone.success and edge.success,'Curve fit')
    return {'tone':tuple(tone.x),'step':(*edge.x,1.,0.),
            'one':(frontend.AMP,.001,1.,0.),'slow':(500.,.001,1.,0.)}


def compare(raw,fits):
    for name,cfg in fits.items():
        f=FREQUENCIES
        db,deg=[np.interp(f,*raw[k]) for k in ('magnitude','phase')]
        v=response(cfg,f)
        def rms(z):return float(np.sqrt(np.mean(z*z)))
        stats=dict(model=name,first_ns=cfg[0],second_ns=cfg[1],shelf_kHz=cfg[2],
                   lift=cfg[3],phase_rms_deg=rms(np.angle(v,deg=True)-deg),
                   gain_rms_dB=rms(20.*np.log10(abs(v))-db))
        fr=60000.
        item=response(cfg,fr)
        stats.update(delay_60k_ns=float(-np.angle(item)*1.e9/(math.tau*fr)),
                     gain_60k=float(abs(item)))
        for k in ('rise','fall'):
            a,b=raw[k]
            pred=simulate(cfg,a)
            stats[k+'_rms_pct']=100.*rms(pred[:500]-b[:500])
            for u in (.1,.5,.9):
                t=crossing(a,u)
                field=k+str(int(100*u))
                stats[field+'_plot_ns']=crossing(b,u)-t
                stats[field+'_model_ns']=crossing(pred,u)-t if max(pred)>=u else ''
        yield rounded(stats)


def verify(record=False,local=False):
    if not SOURCE.is_file():
        need(not record and not local,'Missing pinned source')
        print('SKIP Hall plots. Cached TI data sheet required.')
        return
    raw=paths()
    fits=fit(raw)
    results=list(compare(raw,fits))
    print(tab(results))
    table=[]
    for fr in MARKS:
        a,b=[np.interp(fr,*raw[k]) for k in ('magnitude','phase')]
        table.append(rounded(dict(Hz=fr,gain_dB=a,phase_deg=b,delay_ns=-b/360/fr*1.e9 if fr>=2.e4 else '')))
    print(tab(table))
    a,b=results[:2]
    need(a['gain_rms_dB']<.06 and a['phase_rms_deg']<.8 and a['rise_rms_pct']>15.
         and 184.<a['delay_60k_ns']<195.,'Frequency fit changed')
    need(b['gain_rms_dB']>.8 and b['phase_rms_deg']>10. and b['rise_rms_pct']<7.
         and b['fall_rms_pct']<7. and 75.<b['delay_60k_ns']<85.,'Step fit changed')
    need(abs(table[3]['delay_ns']-a['delay_60k_ns'])<5. and
         abs(a['rise90_model_ns']-a['rise90_plot_ns'])>185.,'Revisit plot disagreement')
    text={'hall-response':results,'hall-frequencies':table}
    pdf=sp.run(['pdftocairo','-v'],capture_output=True,text=True,check=True)
    details=dict(input=SOURCE_HASH,page=11,figures=['6-7','6-8','6-11','6-12'],paths=PLOTS,
        model=digest(HERE/'hall_response.py'),assumptions=digest(HERE/'frontend.py'),
        tool=(pdf.stdout+pdf.stderr).splitlines()[0],
        reports={k:data_hash(tab(rows).encode()) for k,rows in text.items()})
    for k,rows in text.items():
        save(EVIDENCE/(k+'.csv'),tab(rows),record)
    save(EVIDENCE/'hall-response.json',canonical(details),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    verify(args.record,args.local)
