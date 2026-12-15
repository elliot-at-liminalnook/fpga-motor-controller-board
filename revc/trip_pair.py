"""Evaluate both actual voltage thresholds on a bipolar phase-current output.

The screen is conditional on a bounded slew, settled sensing and a working
veto. Output delay under real interference, independence and the wire current
limits are not established. No restart, short-circuit or hardware credit.
"""
import argparse
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
import math
from . import feed_stop as f, trip
from .source_window import read
from .baseline import rounded, save, tab
from .held import HERE, ROOT, EVIDENCE, digest, need, data_hash, canonical

LARGE = (8.25,8.45,8.66,8.87,9.09,9.31,9.53,9.76,10.,10.2,10.5,10.7,11.,11.3,11.5,11.8,12.1)
SMALL = (1.65,1.69,1.74,1.78,1.82,1.87,1.91,1.96,2.,2.05,2.10,2.15,2.21,2.26,2.32,2.37,
         2.43,2.49,2.55,2.61,2.67,2.74,2.80,2.87,2.94,3.01,3.09,3.16,3.24,3.32,3.40,
         3.48,3.57,3.65,3.74,3.83,3.92,4.02,4.12,4.22,4.32,4.42,4.53,4.64,4.75,4.87)
# Provisional worst magnitudes. No assumption of matching between directions.
CENTER = 2500. # mV
GAIN = trip.HALL.mV_A
GAIN_ERR = trip.HALL.gain_error
ZERO = trip.HALL.zero+.05*.25 # A including the effect of a 5 V rail off by 5 percent
CMP = 6.+2.4+2.1+.2 # mV, offset, hysteresis, common mode, supply
OD = trip.HALL.overdrive
LIMIT = 72.
DEVICES = ('tmcs1133','tlv3202','ref34')


@dataclass(frozen=True)
class Case:
    cells:int=9
    gear:int=12
    normal:float=63.
    freq:int=60 # kHz
    sensor:float=500. # ns
    filt:float=100.
    veto:float=120.
    ref:float=.002
    leg:float=.003
    error:float=0. # persistent, mV
    amplitude:float=25.
    width:float=100. # total ns in any sliding carrier
    extra_V:float=5. # span beyond ideal supply
    path:float=.07 # ohm, both signs of slew
    L:float=8.8 # uH
    speed:float=12.

    def __post_init__(self):
        need((self.cells,self.gear) in f.b.SCOPE and 0.<self.normal<LIMIT and
             self.freq in (40,60,100) and min(self.sensor,self.filt,self.veto,self.width,
             self.ref,self.leg,self.error,self.amplitude,self.extra_V,self.path,self.speed)>=0. and
             max(self.ref,self.leg)<.1 and self.L>0. and self.width<=1.e6/self.freq,'Trip comparison')

    @property
    def rate(self):
        return slope(self.cells,self.gear,self.extra_V,self.path,self.L,self.speed)

    @property
    def pulse(self):
        if self.width==0.:return 0.
        if not self.filt:return self.amplitude
        return f.v.interference(self.amplitude,self.width,1.e6/self.freq,.85*self.filt)

    @property
    def delay(self):
        return .001*(self.sensor+1.15*self.filt+self.veto)+trip.HALL.propagation


@lru_cache(maxsize=256)
def slope(n,g,extra,ohms,inductance,speed):
    s = f.b.Robot(cells=n,gear=g)
    _,motor,budget = f.stage(s,'H',f.Exposure())
    return ((budget+extra+motor.K*g*speed)*2./3.+LIMIT*ohms)/inductance


@lru_cache(maxsize=4096)
def thresholds(a,b,ref,leg):
    """Worst absolute voltage excursions about the fixed zero on each side."""
    need(a>b>0. and 0.<=ref<.1 and 0.<=leg<.1,'Divider inputs')
    lo,hi = 1.-leg,1.+leg
    low,high = 5000.*(1.-ref),5000.*(1.+ref)
    bias = 5.e-3*a*b/(a+b)*hi # 5 nA times resistance in kohm, in mV
    first = low*a*lo/(a*lo+b*hi)-CENTER-bias
    late = high*a*hi/(a*hi+b*lo)-CENTER+bias
    other = CENTER-high*b*hi/(a*lo+b*hi)-bias
    opposite = CENTER-low*b*lo/(a*hi+b*lo)+bias
    return first,late,other,opposite


@lru_cache(maxsize=16)
def resistors(ref,leg):
    return [(a,b,*thresholds(a,b,ref,leg)) for a,b in product(LARGE,SMALL)
            if .75<=a/(a+b)<=.85]


def lag_room(c,grid,below,error,slow):
    allow = [(LIMIT-(max(q,w)+error+OD)/slow)/c.rate*1000.-
             (c.delay*1000.-c.sensor) for a,b,p,q,u,w in grid if min(p,u)>below]
    return max(allow) if allow else ''


def score(c):
    """Maximize symmetric residual interference tolerance at the sensor output."""
    slew = c.rate
    noise = c.error+c.pulse
    error = ZERO*GAIN+CMP+noise
    fast = (1.+GAIN_ERR)*GAIN
    slow = (1.-GAIN_ERR)*GAIN
    below = c.normal*fast+error
    above = (LIMIT-c.delay*slew)*slow-error-OD
    def room(t):
        _,_,p,q,u,w = t
        return min(p-below,u-below,above-q,above-w)
    grid = resistors(c.ref,c.leg)
    best = max(grid,key=room)
    a,b,p,q,u,w = best
    first = (min(p,u)-error)/fast
    last = (max(q,w)+error+OD)/slow+c.delay*slew
    limit = room(best)
    passed = sum(room(t)>0. for t in grid)
    full = CENTER+fast*LIMIT+ZERO*GAIN
    need((first>c.normal and last<LIMIT)==(limit>0.) and full<4550. and 5000.-full>100.,
         'Current window arithmetic or output span')
    return dict(cells=c.cells,gear=c.gear,normal_A=c.normal,kHz=c.freq,sensor_ns=c.sensor,
        filter_ns=c.filt,veto_ns=c.veto,ref_fraction=c.ref,leg_fraction=c.leg,steady_mV=c.error,
        pulse_mV=c.amplitude,width_ns=c.width,span_extra_V=c.extra_V,path_ohm=c.path,
        uH=c.L,speed_rad_s=c.speed,rate_A_us=slew,filtered_mV=c.pulse,lag_us=c.delay,
        large_k=a,small_k=b,nominal_A=(a/(a+b)*5000.-CENTER)/GAIN,
        positive_early_mV=p,positive_late_mV=q,negative_early_mV=u,negative_late_mV=w,
        positive_first_A=(p-error)/fast,negative_first_A=(u-error)/fast,
        positive_last_A=(q+error+OD)/slow+c.delay*slew,negative_last_A=(w+error+OD)/slow+c.delay*slew,
        first_A=first,last_A=last,extra_mV=limit,available_mV=limit+noise,
        sensor_room_ns=lag_room(c,grid,below,error,slow),trial_count=len(grid),inside=passed)


def references():
    watch = [t for t in read('watch.csv') if t['path']=='candidate' and t['job']=='charged' and t['demand_A']=='60.0']
    rows = []
    for hz in (40,60,100):
        x, = [t for t in watch if int(t['kHz'])==hz]
        rows.append(dict(source='watch',job='rotating',Hz=hz*1000,peak_A=float(x['healthy_peak_A']),
                         comparison_A=math.ceil(float(x['healthy_peak_A'])),faults=int(x['events'])))
    gear = read('gearbox-motion.csv')
    for a in (40,60):
        trials = [t for t in gear if int(t['actual'])==12 and t['fault']=='ok' and
                  float(t['drive_limit_A'])==a and t['live']=='1']
        peak = max(float(t['winding_peak_A']) for t in trials)
        rows.append(dict(source='gearbox',job='trajectory'+str(a),Hz='',peak_A=peak,
                         comparison_A=math.ceil(peak),faults=''))
    need([r['comparison_A'] for r in rows]==[65,63,62,41,50], 'Normal reference changed')
    return rows

def trials():
    # Reference peaks are carried between layouts to isolate the voltage sensitivity.
    for (n,g),(peak,hz),lag,filt in product(f.b.SCOPE,((65,40),(63,60),(62,100),(50,60),(41,60)),
                                            (150,500,1200),(0,50,100,200,400)):
        c = Case(n,g,peak,hz,lag,filt)
        yield 'comparison',c
        yield 'steady25',replace(c,error=25.,amplitude=0.)
        yield 'larger',replace(c,width=50.,amplitude=200.)
        yield 'two_edges',replace(c,width=200.)
        yield 'clean',replace(c,amplitude=0.)
        yield 'logic_supply',replace(c,ref=.05)
        yield 'closer',replace(c,leg=.001)
        yield 'ideal_span',replace(c,path=0.,extra_V=0.)
        yield 'higher_L',replace(c,L=16.)
        yield 'backdriven',replace(c,speed=48.)


def joined(rows):
    """Keep the original voltage setting fixed while testing current coverage."""
    fixed = {}
    for r in rows:
        n,g = r['cells'],r['gear']
        if r['study']!='comparison' or r['kHz']!=60 or r['filter_ns']!=100 or r['sensor_ns']>500:continue
        if (n,g) not in fixed:
            s = f.b.Robot(cells=n,gear=g)
            x = f.Exposure('fed')
            sel,_ = f.best(s,x)
            fixed[n,g] = s,x,sel
        s,x,sel = fixed[n,g]
        for scale in (1.,2.):
            v = f.screen(s,'H',replace(x,stress=scale),sel['upper_k'],sel['pF'],r['last_A'])
            supported = (r['inside']>0 and v['status']=='window')
            yield dict(cells=n,gear=g,normal_A=r['normal_A'],sensor_ns=r['sensor_ns'],
                threshold_A=r['nominal_A'],first_A=r['first_A'],last_A=r['last_A'],
                current_clear=int(r['inside']>0),scale=scale,wire_A=v['feed_A'],upper_k=sel['upper_k'],pF=sel['pF'],
                early_V=v['first_room_V'],late_V=v['late_room_V'],peak_V=v['after_V'],budget_V=v['budget_V'],
                combined='candidate' if supported else 'no current interval' if not r['inside'] else 'voltage conflict')


def verify(record=False,local=False):
    docs = {}
    for name in DEVICES:
        if name=='tmcs1133':
            import csv
            with trip.SOURCES.open() as fp:
                line, = [r for r in csv.DictReader(fp) if r['file']==name+'.pdf']
            sha,url,source = line['sha256'],line['source'],line['document']+' pp3,8–9,23–24'
        else:
            source,sha = f.v.PAPERS[name]
            url = f.v.TI+name+'.pdf'
        if local:
            p = ROOT/'docs/datasheets/revc'/(name+'.pdf')
            need(p.is_file() and digest(p)==sha,'Check local '+url)
        docs[name] = dict(sha256=sha,url=url,source=source)
    files = [HERE/(p+'.py') for p in ('trip_pair','trip','feed_stop','voltage_veto','robot_bill')]+[
             EVIDENCE/p for p in ('feed-stop.json','watch.csv','gearbox-motion.csv')]+[trip.SOURCES]
    meta = dict(inputs={str(p.relative_to(HERE)):digest(p) for p in files},
                documents=docs,tables={},exclusions=['sensor failure','fault without a winding',
                  'actual propagation and edge response','common-mode coupling','release and restart'])
    rows = [dict(study=name,**score(c)) for name,c in trials()]
    for name,lines in [('limits',rows),('current-voltage',list(joined(rows))),('peaks',references())]:
        body = tab([rounded(line) for line in lines])
        save(EVIDENCE/('trip-pair-'+name+'.csv'),body,record)
        meta['tables'][name] = dict(sha256=data_hash(body.encode()),rows=len(lines))
        print(name,len(lines))
    save(EVIDENCE/'trip-pair.json',canonical(meta),record)
    print('Checked 3 local sources' if local else 'SKIPPED local sheet hashes. Use --local.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    verify(**vars(parser.parse_args()))
