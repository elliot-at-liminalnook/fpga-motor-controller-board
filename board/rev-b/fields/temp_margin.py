"""Can AU_SD imitate a broken temperature sensor at the cold corner?

Apply the signed transfer to the local driver supply in each solved state.
Separate voltage crossings from unmodeled comparator and latch responses.
"""
from itertools import product
import math
from pathlib import Path

import temp_train as train
from temp_noise import (VDD,RESULT,ROOT,BOARD,LIVE,FOLDER,read,need,rows,digest,write,table,solve,np)
from thermistor import states,shifted,actual
from part_evidence import verify_sha


def ramp(t,rise,tau):
    def f(s):
        return 0. if s<=0. else s+tau*math.expm1(-s/tau)
    return (f(t)-f(t-rise))/rise


def edge(drive,rise,cap=15.):
    tau=drive*cap*.001
    def cross(q):
        lo,hi=0.,rise+10.*tau
        for _ in range(55):
            mid=.5*(lo+hi)
            if ramp(mid,rise,tau)<q:
                lo=mid
            else:
                hi=mid
        return hi
    return cross(.9)-cross(.1)


def fixture(t):
    # SBAS734D p12. 15 pF directly on DOUT. No series resistor or long trace.
    parts=[f'vsource input 0 pulse(0 {VDD} 1n {t.rise}n {t.rise}n 20n 40n)',
           f'rdriver input out {t.drive}','cinput out 0 15p']
    exact=edge(t.drive,t.rise)
    ns,v=solve(parts,['out'],2.,'trap',stop=12.)
    spice=float(train.edge(ns,v['out']))
    need(abs(spice-exact)<.0002,'Loaded edge calculation')
    return dict(drive_ohm=t.drive,source_ramp_ns=t.rise,rise_15pF_ns=exact,spice_ns=spice,
                typical_ns=.8,maximum_ns=3.5,within_maximum=spice<=3.5)


def dc(rev,folder):
    config=actual()
    potentials={}
    for op in states(folder,rev,reverse=True):
        for side in (-1,0,1):
            offset=shifted(op,config,'3V3',side) if side else 0.
            potentials[op.case,op.name,side]=op.get('3V3','AU.MOD',8)-op.gnd('AU.MOD',5)+offset
    values=[]
    for row in rows(folder/'thermal-input.csv'):
        if row['Leg']!='AU' or row['Option']!='fitted':
            continue
        need(row['PCB']==rev and float(row['Mesh'])==.05,'Stale cold corner')
        key=row['Load'],row['Case'],int(row['Supply'])
        supply=potentials.pop(key)
        values.append(dict(load=key[0],case=key[1],supply=key[2],driver_mV=supply,
                      cold_mV=float(row['Cold_mV']),open_mV=float(row['Open_mV'])))
    need(not potentials and len(values)==114,'Incomplete supply grid')
    return values


def bound(x,signal,margin):
    # Last-bit waveform for each of the sixteen preceding bit histories.
    applied=np.array(list(product((0,1),repeat=train.COUNT)))
    output=applied@signal
    r,k=np.unravel_index(np.argmax(output),output.shape)
    need(abs(float(np.maximum(signal,0).sum(axis=0)[k]-output[r,k]))<1.e-8,'History sign')
    peak=float(output[r,k])
    counts=(output>margin).sum(axis=1)
    return dict(max_positive_mV=peak,minimum_margin_mV=margin-peak,
          peak_history=''.join(map(str,applied[r])),max_time_above_ns=float(max(counts)*train.SPACING),
          histories_above=int(np.sum(counts>0)),time_of_peak_ns=float(x[k]))


def run():
    train_file=RESULT/'train.json'
    rec=read(train_file)
    rev=digest(BOARD)
    need(rec['board_sha256']==rev,'New board')
    for k,h in rec['files'].items():
        verify_sha(RESULT/k,h)
    for k,h in rec['inputs'].items():
        verify_sha(ROOT/k,h)
    folder=FOLDER/'dc/0.05/rails'
    supply=dc(rev,folder)
    docs=[train_file,Path(__file__).resolve(),Path(__file__).with_name('thermistor.py'),
          *[folder/(k+'.'+e) for k in ('LINK','DRV15','3V3','5V','GND','SAFE12') for e in ('csv','json')],
          folder/'thermal-input.csv',LIVE/'ti.json']
    sheet=read(LIVE/'ti.json')['devices']['AMC1306M05DWVR']['source']
    verify_sha(ROOT/sheet['path'],sheet['sha256'])
    docs.append(ROOT/sheet['path'])
    paths=train.Paths()
    _,profiles=train.line_model(paths)
    sections,pairs=profiles[-1]
    raw=rows(RESULT/'trains.csv')
    output=[]
    fixtures={}
    for t,wider in train.alternatives():
        fixtures.setdefault((t.drive,t.rise),t)
        if t.temp!=-40.:
            continue
        pair=pairs
        if wider:
            widened,=[k for k in pairs if abs(k-.54)<1.e-6]
            pair={k:(pairs[widened] if k<.54-1.e-6 else v) for k,v in pairs.items()}
        ns,v=train.response(paths,(sections,pair),t,'1'*train.COUNT)
        x=np.arange(0.,train.PERIOD,train.SPACING)
        impulse=train.weights(ns,v['openwire']/VDD,x)
        older,=[z for z in raw if z['pin_id']=='openwire' and z['name']==t.name]
        _,_,y=train.extrema(impulse*3300.)
        need(abs(float(max(abs(y)))-float(older['worst_mV']))<.01,'Repeated response')
        samples=[]
        for state in supply:
            trial=bound(x,impulse*state['driver_mV'],state['cold_mV'])
            samples.append(dict(name=t.name,series_ohm=t.series,pin_pF=t.pin,local_pF=t.extra_pf,
                         spacing_trial=wider,**state,**trial))
        output.extend(samples)
        print(t.name,'smallest signed margin mV',round(min(v['minimum_margin_mV'] for v in samples),4),
              'longest time above threshold ns',max(v['max_time_above_ns'] for v in samples),flush=True)
    references=[fixture(t) for t in fixtures.values()]
    need(len(references)==2 and len(output)==7*114,'Incomplete cold cases')
    files={}
    for key,data in [('ramp-fixtures',references),('cold-edges',output)]:
        p=RESULT/(key+'.csv')
        table(p,data)
        files[p.name]=digest(p)
    write(RESULT/'cold-edges.json',dict(board_sha256=rev,inputs={str(f.relative_to(ROOT)):digest(f) for f in docs},
          files=files,points=len(output),states=len(supply),warnings=sum(r['histories_above']>0 for r in output),
          scope='Positive transient at U1401.6 on top of the static cold corner. No comparator timing model.'))


if __name__=='__main__':
    run()
