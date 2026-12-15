"""Compare actuator update and snapshot times against a common independent time axis."""
from dataclasses import dataclass
from fractions import Fraction as F
import argparse
import csv
import math
import subprocess as sp
from . import native,messages
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save,rounded,tab

EVENTS='boundary application angle first centre last error correction'.split()
RESULTS='total_ns median_ns p99_ns p999_ns max_ns peak_epoch beyond'.split()
COUNT='updates commands applied wraps adjusted outside minimum_lead_us'.split()
SRCS=('network/epochs.cpp','network/discipline.hpp','network/route.hpp','network/message.hpp')
# Positive offsets denote a later physical event. Offsets for the light,
# arm and magnetic jobs use the same seven-sample timing.
PHASES={'boundary':(0,0),'application':(8400,8400),'first':(-9480,-9768),
        'centre':(-5880,-6268),'last':(-2280,-2768),'angle':(-5904,-6292)}
ZERO=4294962000
NS=F(125,21)
LIMIT=5000


def offsets(delay):
    return {key:max(0,abs(b-a+delay),8 if key=='angle' else 0) for key,(a,b) in PHASES.items()}


def phase_spread(delay):
    # Include the magnetic head's different sensing delay.
    spread=offsets(delay)
    a,b=PHASES['angle']
    spread['angle']=max(a,b+delay)-min(a-8,b+delay)
    return spread


def select():
    tried=[]
    for difference in range(-512,513,4):
        cost=phase_spread(difference)
        score=max(cost.values())
        tried.append(dict(difference=difference,maximum=score,**cost))
    best=min(tried,key=lambda r:r['maximum'])
    need(best['difference']==244,'Shift optimization')
    return best,tried


def bound(reference_ns=1200,difference=244):
    # Oscillators may change by 100 ppm either way in each millisecond.
    # Charge +/- two capture ticks, rounding to a clock, rounding the
    # correction to four clocks, and the local offset conversion.
    need(0<=reference_ns<=1200,'Out of profile clock uncertainty')
    high=NS*F(10001,10000)
    low=NS*F(9999,10000)
    drift=100
    quant=high*F(9,2)+NS*F(128,10000)
    correction=low*64
    reserve=128
    need(quant+drift<=reserve and correction>drift,'Insufficient correction')
    # If clipped, the endpoint lies between the ideal correction and a
    # state that moved >=64 low ticks toward the mark. The old bound
    # is invariant because that movement exceeds free drift.
    radius=reference_ns+reserve
    need((2*reference_ns+drift)/low+5<480,'Unbounded marker interval')
    need((2*reference_ns+reserve+NS*F(128,10000))/low+F(5,2)<500,'Unbounded phase')
    rows=[]
    for name,gap in phase_spread(difference).items():
        origin=max(map(abs,PHASES[name]))
        drift_term=2*NS*F(origin,10000)
        n=math.ceil(NS*gap+2*radius+drift_term)
        rows.append(rounded(dict(event=name,profile_ns=reference_ns,difference=difference,
                alignment_ns=float(NS*gap),envelope_ns=n,margin_ns=LIMIT-n,
                extra_per_axis_ns=(LIMIT-n)/2)))
    return rows


@dataclass(frozen=True)
class Trial:
    name:str
    axes:int=48
    epochs:int=20000
    stagger:int=1
    magnetic_only:int=0
    bias:int=750
    jitter:int=350
    cable:int=100
    mode:int=1
    seed:int=6452026

    def argv(self,table):
        first=table[self.axes,'isolated']
        last=table[self.axes,'occupied']
        return list(map(str,(self.axes,self.epochs,self.seed,self.stagger,self.magnetic_only,
                             self.bias,self.jitter,self.cable,self.mode,
                             first['first_command_ns'],last['command_bound_ns'])))


def trials():
    yield Trial('same_start',stagger=0)
    yield Trial('split_start')
    yield Trial('seven_groups',stagger=0,magnetic_only=1)
    yield Trial('moving_bound',mode=2)
    for axes in (24,48):
        yield Trial(f'fleet_{axes}',axes=axes,epochs=1_000_000,mode=0,seed=6452026+axes)
    yield Trial('both_edges',epochs=50000,bias=250,jitter=150,cable=100,mode=0)
    yield Trial('short_clock',epochs=50000,bias=50,jitter=50,cable=50,mode=0)


def traffic():
    with (EVIDENCE/'fleet-motion.csv').open() as stream:
        table={(int(r['axes']),r['stress']):r for r in csv.DictReader(stream)
              if r['topology']=='switched' and r['group']=='4' and r['Mbps']=='1000'
              and r['backend']=='serial' and r['stream_div']=='1' and
              r['stress'] in ('isolated','occupied') and r['window']=='fits'}
    need(len(table)==4,'Admitted traffic')
    return table


def parse(job,text):
    ranges=[]
    totals={}
    output=[]
    packets=[]
    for line in text.splitlines():
        key,*raw=line.split()
        if key=='message':
            command=messages.decode(bytes.fromhex(raw[0]))
            j=len(packets)//2
            i=len(packets)%2
            z=(j+(i+1)*37)%200
            wanted=0 if not j else 100*(min(z,200-z)-50)
            need(command==messages.Packet(1,i+1,1,i+1,0x5340261100000002,j+1,
                    ZERO+(j+2)*1000,(0,0,wanted,0,0)),'Packet structure')
            packets.append(raw[0])
        elif key=='epoch':
            need(len(raw)==2*len(EVENTS)+1,'Snapshot columns')
            for event,a,b in zip(EVENTS,raw[1::2],raw[2::2],strict=True):
                lo,hi=int(a),int(b)
                ranges.append(rounded(dict(test=job.name,epoch=int(raw[0]),event=event,
                      min_ns=lo/168000,max_ns=hi/168000,extent_ns=(hi-lo)/168000)))
        elif key=='total':
            totals.update(dict(zip(COUNT,map(int,raw),strict=True)))
        else:
            need(key in EVENTS,'Unknown metric')
            r=dict(zip(RESULTS,map(int,raw),strict=True))
            need(0<=r['median_ns']<=r['p99_ns']<=r['p999_ns']<=r['max_ns'] and
                 0<=r['peak_epoch']<job.epochs and (r['max_ns']<=LIMIT)==(not r['beyond']),'Histogram')
            output.append(dict(test=job.name,axes=job.axes,epochs=job.epochs,event=key,**r))
    need([r['event'] for r in output]==EVENTS and totals['outside']==0 and
         len(packets)==(0 if job.mode else 4),'Missing checks')
    if not job.mode:
        need(totals['commands']==job.epochs*job.axes and totals['updates']==20*totals['commands']
          and totals['applied']==job.axes*(job.epochs-2) and totals['minimum_lead_us']>=1050,
          'Receiver counts')
    if job.stagger:
        model={row['event']:row['envelope_ns'] for row in bound(job.bias+job.jitter+job.cable)}
        for r in output:
            if r['event'] in model:
                need(r['max_ns']<=model[r['event']]<=LIMIT,'Exceeded time envelope')
    return output,ranges,totals


def verify(record=False):
    binary,program=native.compile_native('epochs',HERE/SRCS[0],[HERE/f for f in SRCS[1:]],('-O3',))
    table=traffic()
    summaries=[]
    traces=[]
    results=[]
    for job in trials():
        args=job.argv(table)
        text=sp.check_output(['nice','-n','12',str(binary),*args],text=True,timeout=500)
        rows,points,totals=parse(job,text)
        print(job.name,totals['commands'],[r['max_ns'] for r in rows],flush=True)
        summaries+=rows
        traces+=points
        results.append(dict(test=job.name,args=args,hash=data_hash(text.encode()),**totals))
    need(any(r['test']=='same_start' and r['event']=='last' and r['beyond'] for r in summaries)
         and not any(r['test']!='same_start' and r['beyond'] for r in summaries),'Negative comparison')
    best,choices=select()
    guards=[x for profile in (150,500,1200) for delay in (0,244) for x in bound(profile,delay)]
    info=dict(program=program,trials=results,optimum=best,
             sources={p:digest(HERE/p) for p in ('synchrony.py','messages.py','evidence/fleet-motion.csv',
                 'evidence/combined-fit.json','evidence/combined-trigger.csv')},
             hashes=[data_hash(tab(q).encode()) for q in (summaries,traces,choices,guards)])
    save(EVIDENCE/'synchrony.csv',tab(summaries),record)
    save(EVIDENCE/'synchrony-points.csv',tab(traces),record)
    save(EVIDENCE/'synchrony-shifts.csv',tab(choices),record)
    save(EVIDENCE/'synchrony-bound.csv',tab(guards),record)
    save(EVIDENCE/'synchrony.json',canonical(info),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
