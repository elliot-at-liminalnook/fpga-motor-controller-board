"""How much of a phase error could assembled-board calibration remove?

Measured values are unavailable. Use independent intermediate-temperature
solutions and currents not used by the ideal reference fixtures. Isolate
electrode effects, part spread, sensor temperature error and drift curvature.
Never change the separate analog comparator or FPGA behavior here.
"""
from collections import defaultdict
from dataclasses import dataclass
import math

from inventory import BOARD,ROOT,digest,table,write,rows,index
from part_evidence import LIVE,HERE,need,sets,verify_sha,read
from phase_limits import MPN,SENSE
from trim_data import PHASES,TEMP,PATHS,geometries

AMPS=(-60.,-30.,-1.,-.05,0.,.05,1.,30.,60.)
COMPONENTS={'SH':MPN,'MOD':'AMC1306M05DWVR','ISOP':'RC0603FR-0710RL',
            'ISON':'RC0603FR-0710RL','CIN':'CC0603JRNPO9BN102'}
TRIALS=('contact','high_linear','low_linear','curved')
STRATEGIES=('untrimmed','cold','endpoints','paths','sensor_low','sensor_high','zero_at_test')


@dataclass(frozen=True)
class Transfer:
    gain:float      # µV per ampere
    zero:float      # µV

    def voltage(self,current):
        return self.gain*current+self.zero

    def decode(self,uV):
        need(self.gain>0.,'Reversed scale or gain')
        return (uV-self.zero)/self.gain


def response(uOhm,T,trial,bias=0.):
    # Positive convention: report AINN minus AINP. Each input bias
    # flows out of its pin. Both input resistors add in differential mode.
    need(trial in TRIALS and TEMP[0]<=T<=TEMP[-1] and math.isfinite(uOhm) and uOhm>=0.,'Phase inputs')
    d=T-25.
    s={'high_linear':1.,'low_linear':-1.}.get(trial,0.)
    shunt=500.*(1.+s*.01)*(1.+s*100.e-6*d)
    r_p=10.*(1.-s*.01)*(1.-s*200.e-6*d)
    r_n=10.*(1.+s*.01)*(1.+s*200.e-6*d)
    atten=4900./(4900.+r_p+r_n)
    offset=36.*(r_n-r_p)+bias
    # TI drift figures use a box across -40 to 125 °C. Linear and
    # bowed examples below are test functions, never derivative bounds.
    curve=1.-((T-60.)/40.)**2 if trial=='curved' else 0.
    delta=s*(50.+d)+60.*curve
    gain=1.+s*(.002+40.e-6*d)+.0016*curve
    return Transfer(gain*atten*(shunt+uOhm),gain*(atten*offset+delta))


def fixture(transfers):
    """Infer slope and intercept with a synthetic ±10 A external reference."""
    need(transfers,'Empty calibration fixture')
    low,high=[sum(t.voltage(i) for t in transfers)/len(transfers) for i in (-10.,10.)]
    return Transfer((high-low)/20.,.5*(low+high))


def model(cases,path,temperature,strategy):
    need(path in PATHS and strategy in STRATEGIES,'Unknown stored scale')
    if strategy=='untrimmed':
        return Transfer(500.,0.)
    chosen=[path] if strategy=='paths' else PATHS
    a=fixture([cases[TEMP[0],p] for p in chosen])
    if strategy=='cold':
        return a
    b=fixture([cases[TEMP[-1],p] for p in chosen])
    measured_T=temperature+{'sensor_low':-10.,'sensor_high':10.}.get(strategy,0.)
    frac=max(0.,min(1.,(measured_T-TEMP[0])/(TEMP[-1]-TEMP[0])))
    offset=a.zero+(b.zero-a.zero)*frac
    if strategy=='zero_at_test':
        # Diagnostic best case only. Taking a fresh zero would require a
        # known zero-current and independently supported load.
        offset=cases[temperature,path].voltage(0.)
    return Transfer(a.gain+(b.gain-a.gain)*frac,offset)


def score(leg,geometry,trial,path,T,transfers):
    actual=transfers[T,path]
    for name in STRATEGIES:
        scale=model(transfers,path,T,name)
        errors={a:scale.decode(actual.voltage(a))-a for a in AMPS}
        ratio={a:abs(v)/(.020+.005*abs(a)) for a,v in errors.items()}
        need(max(abs(actual.voltage(a)) for a in AMPS)<=50000.,'ADC input exceeds nominal linear span')
        worst=max(ratio,key=ratio.get)
        yield dict(leg=leg,geometry=geometry,scenario=trial,path=path,T_C=T,
            held_out=T==60.,strategy=name,scale_uV_per_A=scale.gain,intercept_uV=scale.zero,
            actual_uV_per_A=actual.gain,actual_zero_uV=actual.zero,
            error_neg60_A=errors[-60.],error_pos60_A=errors[60.],
            abs60_A=max(abs(errors[a]) for a in (-60.,60.)),
            abs30_A=max(abs(errors[a]) for a in (-30.,30.)),
            zero_mA=1.e3*errors[0.],abs50_mA=1000.*max(abs(errors[a]) for a in (-.05,.05)),
            worst_current_A=worst,max_ratio=ratio[worst],exceeds=sum(v>1. for v in ratio.values()),
            passes_static=ratio[worst]<=1.)


def evaluate(raw,bias):
    grouped=defaultdict(dict)
    for row in raw:
        key=row['leg'],row['geometry']
        coord=float(row['temperature_C']),row['path']
        need(coord not in grouped[key] and 0.<=float(row['difference_uOhm'])<=1.,'Duplicate or unconverged transfer')
        grouped[key][coord]=float(row['fine_uOhm'])
    sets(grouped,{(p,g.label) for p in PHASES for g in geometries()},'Trim placements')
    for (leg,geometry),data in grouped.items():
        sets(data,{(v,p) for v in TEMP for p in PATHS},'Trim temperature or feed')
        for trial in TRIALS:
            gains={coord:response(value,coord[0],trial,bias[leg]) for coord,value in data.items()}
            for t,p in sorted(data):
                yield from score(leg,geometry,trial,p,t,gains)


def summary(scored):
    for trial in TRIALS:
        for name in STRATEGIES:
            for scope in ('midpoint','all'):
                group=[k for k in scored if k['scenario']==trial and k['strategy']==name and
                       (k['held_out'] or scope=='all')]
                need(len(group)==(108 if scope=='midpoint' else 324),'Unmatched trim cases')
                bad=max(group,key=lambda x:x['max_ratio'])
                yield dict(scenario=trial,strategy=name,scope=scope,paths=len(group),
                   comparisons=len(AMPS)*len(group),exceeds=sum(k['exceeds'] for k in group),
                   passes=sum(k['passes_static'] for k in group),max_ratio=bad['max_ratio'],
                   max_abs60_A=max(k['abs60_A'] for k in group),max_abs30_A=max(k['abs30_A'] for k in group),
                   max_zero_mA=max(abs(k['zero_mA']) for k in group),max_abs50_mA=max(k['abs50_mA'] for k in group),
                   worst_leg=bad['leg'],worst_feed=bad['path'],worst_geometry=bad['geometry'],
                   worst_temperature_C=bad['T_C'],worst_current_A=bad['worst_current_A'])


def connections(leg,parts):
    expected={'ISOP':['SENSE_I','AINP'],'ISON':['GND_SENSE','AINN'],'CIN':['AINP','AINN'],
              'SH':['SW','MOTOR','GND_SENSE','SENSE_I'],
              'MOD':['V5ISO','AINP','AINN','GND_SENSE','GND','DOUT','MCLK','3V3']}
    found={}
    for role,mpn in COMPONENTS.items():
        part,=[q for q in parts.values() if q['function']==leg+'.'+role]
        pins=index([q for q in part['pads'] if q['pin']],'pin')
        signals=expected[role]
        nets=[s if s in ('GND','3V3') else leg+'_'+s for s in signals]
        need(not part['dnp'] and part['mpn']==mpn and len(nets)==len(pins) and
             all(pins[str(i)]['net']==net for i,net in enumerate(nets,1)),'Input mapping '+part['ref'])
        found[role]=part['ref']
    return found


def run():
    rev=digest(BOARD)
    meta=read(LIVE/'trim-temperature.json')
    need(meta['board_sha256']==rev and meta['max_change_uOhm']<=1.,'Wrong temperature sweep')
    file=LIVE/'trim-temperature.csv'
    verify_sha(file,meta['files'][file.name])
    parts=read(LIVE/'board.json')
    mapping={k:connections(k,parts) for k in PHASES}
    sense=index([r for r in rows(SENSE) if r['Case']=='upper'],'Leg')
    sets(sense,PHASES,'Return errors')
    need(all(q['PCB']==rev for q in sense.values()),'Stale return copper')
    bias={k:500.*float(s['ADC_A']) for k,s in sense.items()}
    docs=[LIVE/'board.json',SENSE,HERE/'phase_trim.py',LIVE/'trim-temperature.json',file,
          LIVE/'chip-sources.json',HERE/'ti-sources.json',HERE/'maker-sources.json']
    partsheets=read(LIVE/'chip-sources.json')
    records=[partsheets[COMPONENTS[x]] for x in ('ISOP','CIN')]+[
        read(HERE/'ti-sources.json')['amc1306m05'],read(HERE/'maker-sources.json')['bourns_css2h-2512']]
    need(records[0]['coefficient']=='-/+200 ppm/C' and records[0]['nominal']==10. and
         records[0]['tolerance']=='1%' and abs(records[1]['nominal']-1.e-9)<1.e-18,'Recheck input network')
    for v in records:
        verify_sha(ROOT/v['path'],v['sha256'])
        docs.append(ROOT/v['path'])
    samples=list(evaluate(rows(file),bias))
    report=list(summary(samples))
    files={}
    for slug,data in [('trim-scores',samples),('trim-summary',report)]:
        dest=LIVE/(slug+'.csv')
        table(dest,data)
        files[dest.name]=digest(dest)
    need(digest(BOARD)==rev,'Changed PCB')
    write(LIVE/'phase-trim.json',dict(board_sha256=rev,mapping=mapping,inputs={str(f.relative_to(ROOT)):digest(f) for f in docs},
         files=files,amperes=AMPS,scenarios=TRIALS,strategies=STRATEGIES,scope='Static synthetic calibration. No measured transfer, noise, ripple, timing, drift guarantee or automatic software correction.'))
    for q in report:
        if q['scope']=='midpoint':
            print(q['scenario'],q['strategy'],'pass',q['passes'],'of',q['paths'],'worst mA and A',
                  round(q['max_zero_mA'],3),round(q['max_abs60_A'],4))


if __name__=='__main__':
    run()
