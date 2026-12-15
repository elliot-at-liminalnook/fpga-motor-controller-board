"""Challenge an executed BiSS receiver with stale, noisy and credible wrong frames."""
import argparse
import csv
import itertools
import json
import math
from contextlib import contextmanager
from dataclasses import dataclass
from . import curve_bound as cb,guarded as g,gate_result as gr
from .held import HERE,WORK,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

FIELDS=(*g.FIELDS,*'readings age reported transmitted status first middle last failure position warning'.split())
MORE=(*g.WITH,'m4/curvature.h','m4/readhead.c','m4/readhead.h','m4/biss.h')


def checksum(n,width):
    need(1<=width<=53 and 0<=n<(1<<width),'Message length')
    reg=0
    for k in reversed(range(width)):
        carry=(reg>>5)^((n>>k)&1)
        reg=(reg*2&63)^(3 if carry else 0)
    return reg^63


def frame(position,status=3):
    need(0<=position<262144 and 0<=status<=3,'Packet field')
    code=position*4+status
    return (0xc001<<32)|(code<<11)|(checksum(code,20)<<5)


def fields(x):
    need(0<=x<2**48,'48 clock frame')
    if x>>31!=0x18002:return 1,0,0
    if x%32:return 8,0,0
    message=(x>>11)%2**20
    received=(x>>5)%64
    if received!=checksum(message,20):return 2,0,0
    if not message&2:return 4,0,0
    return 0,message>>2,1-(message&1)


def round_phase(count):
    return ((7*count+2)//4)%65536


def published():
    # RLS E201D02_03 examples 1, 3 and 4. Their position lengths
    # differ from the proposed head. Use the documented status and CRC.
    result=[]
    for page,width,count,reply in [(3,32,1579271,0xc0040030320ffac0),
                         (5,35,2**19+275096,0xc0010000c3298dc0),
                         (6,19,275087,0xc0014328ff300000)]:
        bits=f'{reply:064b}'
        start=bits.index('1',2)
        need(bits[:2]=='11' and bits[start:start+2]=='10','RLS header')
        location=start+2
        message=int(bits[location:location+width+2],2)
        actual=int(bits[location+width+2:location+width+8],2)
        expected=checksum(message,width+2)
        need(message==4*count+3 and actual==expected,'RLS example')
        result.append(dict(page=page,width=width,position=count,crc=actual))
    return result


def slips(count=132873):
    raw=frame(count)
    for bits in itertools.combinations(range(48),3):
        mask=sum(1<<k for k in bits)
        failure,position,warning=fields(raw^mask)
        if not failure:
            change=g.signed(round_phase(position)-round_phase(count))
            yield dict(mask=mask,bits=' '.join(map(str,bits)),position=position,change=change,
                        mechanical_counts=min((position-count)%262144,(count-position)%262144),
                        warning=warning)


@dataclass(frozen=True)
class Test:
    name:str
    head:int=2
    speed:float=6.
    offset:float=.0
    residue:float=0.
    harmonic:float=0.
    demand:float=0.
    fault:str='ok'
    mask:int=0
    channels:int=6

    @property
    def trial(self):
        return g.Trial(self.name,bits=18,speed=self.speed,demand=self.demand,n=self.channels,
                       harmonic=self.harmonic)

    def line(self):
        need(self.head in range(4) and 0<=self.offset<1 and 0<=self.residue<=10 and
             self.fault in ('bits','freeze','error','warn','reverse','both','buffer','time','ready','ok')
             and 0<=self.mask<2**48 and bool(self.mask)==(self.fault=='bits'),'Unknown injection')
        return self.trial.job.code().replace(self.trial.job.run.line().rstrip(),
            self.trial.run.line().rstrip(),1).rstrip()+' '+ ' '.join(map(str,(
                self.head,self.offset,self.residue,self.fault,self.mask)))+'\n'


@contextmanager
def compiled():
    with g.m4run.test_program('read_fixture.cpp',MORE) as (wd,tool,info):
        info['capture']=g.acquired.compile_collector(wd,tool)
        (wd/'m4/angle_guard.c').write_bytes((wd/'m4/readhead.c').read_bytes())
        info['decoder']=g.compile_check(wd,tool)
        yield wd,tool,info


def block(wd,tool,header,jobs):
    text=''.join(x.line() for x in jobs)
    (wd/'points').write_text(header+text)
    response=tool('bash','-ec','exec ./simulation <points')
    return response,text


def read(rows,job):
    ans=[]
    for i in range(3200):
        name,*data=next(rows).split()
        z=dict(zip(FIELDS,map(float,data),strict=True))
        need(name==job.trial.run.name and z['frame']==i and
             all(math.isfinite(q) for q in z.values()),'Bad frame or quantity')
        ans.append(z)
    return ans


def check_frame(y,j,index):
    count=int(y['transmitted'])
    status=1 if j.fault=='error' and index>=1200 else 2 if j.fault=='warn' and index>=1200 else 3
    wire=frame(count,status)^(j.mask if index==1200 else 0)
    raw=int(y['first'])*65536**2+int(y['middle'])*65536+int(y['last'])
    need(wire==raw and status==y['status'],'Encoder serializer')
    failure,position,warning=fields(wire)
    need((failure,position,warning)==(y['failure'],y['position'],y['warning']) and
         round_phase(position)==y['angle'],'Decoder or electrical phase')
    expected=0 if failure or (index>=1200 and j.fault=='ready') else 3
    need(y['good']==expected and (not y['veto'] or (y['stop'] and not y['enabled'])),'Invalid angle used')
    if j.fault in ('reverse','both'):
        original=((count+131072) if j.fault=='both' else (-count if index>=1200 else count))
        need(original%262144==y['reported'],'Injection polarity')
    elif j.fault!='freeze' or index<1200:need(count==y['reported'],'Unexpected frozen reading')
    return g.signed(y['angle']-y['input'])


def evaluate(j,data):
    fn=j.trial.run
    offset=(4200.-fn.shift)/168.e6-fn.lag*1.e-9
    deviations=[]
    gaps=0
    primary=0
    for i,(y,expected) in enumerate(zip(data,cb.checked(data,3),strict=True)):
        number=math.floor((offset+i*50.e-6)*18000.-j.offset)+1
        age=offset+i*50.e-6-(number-1+j.offset)/18000.
        need(y['readings']==number and abs(y['age']-age)<1.e-12,'Head clock')
        if i and data[i-1]['readings']==y['readings']:gaps+=1
        if i and i>=1200 and j.fault=='freeze':
            need(y['transmitted']==data[1199]['transmitted'],'Freeze reference')
        need(tuple(y[k] for k in ('veto','movement','change','separate'))==expected,'Motion check')
        need(abs(y['request']-j.demand*1.e6*min(1.,max(0.,(i-8.)/55.)))<=.50001,'Request')
        deviations.append(check_frame(y,j,i))
        primary=max(primary,abs(g.signed(y['reported']*7./4.-y['input'])))
    if j.head==0 and not j.harmonic:need(primary<=.876,'Direct read accuracy')
    need(319<=gaps<=320,'Mechanical update count')
    first=lambda k:next((i for i,q in enumerate(data) if q[k]),-1)
    stop,veto,trip=map(first,('stop','veto','trip'))
    if veto>=0:need(stop==veto and not any(q['active'] for q in data[stop+1:]),'Pulse after stop')
    enabled=[q for q in data if q['active']]
    stats=g.ac.rv.observation([q['q']-q['request']*1.e-6 for q in data[1200:2800]],.020+.005*abs(j.demand))
    clean=stop<0 and trip<0
    y=data[1200]
    if j.fault in ('ok','warn'):
        action='ran' if clean else 'early inhibit'
    elif not clean and (stop<1200 or (trip>=0 and trip<1200)):
        action='prior stop'
    elif y['failure']:action='wire veto'
    elif veto>=0:action='motion or time veto'
    else:action='undetected'
    rec=dict(label=j.name,model=j.head,offset=j.offset,residue_us=j.residue,
       harmonic_rad=j.harmonic,speed=j.speed,samples=j.channels,demand=j.demand,fault=j.fault,mask=j.mask,
       action=action,stop=stop,veto=veto,code=data[-1]['veto'],trip=trip,warning=sum(z['warning'] for z in data),
       at_fault=y['failure'],error_counts=deviations[1200],peak_source_error=primary,
       repeats=gaps,disable_us=(stop-1199)*50 if stop>=1200 else '',
       max_checked=max(z['g_busy'] for z in enabled),max_current=max(z['c_busy'] for z in enabled),
       final_A=math.fsum(q['q'] for q in data[-200:])/200.,
       phase_A=max(q['high'] for q in data),peak_after_A=max(abs(q['q']) for q in data[1200:1300]),
       peak_A=stats['peak_A'] if clean else '',rms_A=stats['rms_A'] if clean else '',
       highest_average_A=stats['highest_average_A'] if clean else '',
       missed_windows=stats['missed_windows'] if clean else '')
    for prescale in (32,64,128):
        delay=(48*prescale)/168.
        rec[f'margin_{prescale}']=min(g.deadline(fn,q,delay) for q in enabled)
    rec['margin_idle']=min(g.deadline(fn,q,0) for q in enabled)
    return rounded(rec)


def jobs():
    for model in range(4):
        for speed in (.4,6.,-6.,24.):
            for offset in (.0,.55):
                label=f'm{model}_v{int(speed*10)}_t{int(offset*100)}'
                yield Test(label,model,speed,offset)
    for model in (2,3):
        for delay in (0.,5.,10.):
            for speed in (6.,24.):
                yield Test(f'm{model}_delay{int(delay)}_s{int(speed)}',model,speed,.23,delay,.0004)
        for n in (6,7):
            for num,demand in enumerate((.05,30.,-30.)):
                yield Test(f'm{model}_load{num}_n{n}',model,demand=demand,channels=n)
    for fault in ('error','warn','freeze','buffer','time','ready','reverse'):
        yield Test('fault_'+fault,fault=fault)
    yield Test('slow_frozen',speed=.4,fault='freeze')
    yield Test('sign_at_start',speed=0.,fault='both',demand=15.)
    for k,mask in enumerate((1,1<<39,1<<15,1<<30,(1<<17)|(1<<16))):
        yield Test(f'broken{k}',fault='bits',mask=mask)
    for j,obs in enumerate(slips()):
        yield Test(f'alias{j}',fault='bits',mask=obs['mask'])


def run(tests,name):
    results=[]
    header=g.ar.grids(g.ar.hm.read_checked(),{'warm'})
    trace=WORK/(name+'-trace.txt')
    text=''
    with compiled() as (wd,tool,meta),trace.open('w') as f:
        for k in range(0,len(tests),5):
            group=tests[k:k+5]
            raw,stimulus=block(wd,tool,header,group)
            f.write(raw)
            text+=stimulus
            seq=iter(raw.splitlines())
            for j in group:
                y=evaluate(j,read(seq,j))
                print(j.name,y['action'],y['stop'],y['peak_A'],y['margin_64'],flush=True)
                results.append(y)
            need(next(seq,None) is None,'Excess frames')
            (WORK/(name+'.csv')).write_text(tab(results))
    meta.update(stimulus=data_hash(text.encode()),curve=data_hash(header.encode()),trace=digest(trace))
    return results,meta


def verify(record=False):
    tests=list(jobs())
    examples=published()
    bad=list(slips())
    prior=json.loads((EVIDENCE/'curve-guard.json').read_text())
    native=json.loads((EVIDENCE/'biss-test.json').read_text())
    need(native['sources']['revc/m4/biss.h']==digest(HERE/'m4/biss.h') and
         len(bad)==35==native['result']['missed_three_bit'] and
         len({j.trial.run.name for j in tests})==105,'Receiver comparisons')
    records,info=run(tests,'readhead')
    need(info['code_hash']==prior['code_hash'],'Changed controller')
    lookup={z['label']:z for z in records}
    for j,y in enumerate(bad):
        z=lookup[f'alias{j}']
        need(z['mask']==y['mask'] and z['action'] in ('motion or time veto','undetected')
             and z['warning']==y['warning'],'Mismatch in undetected wire pattern')
        y.update(observed_error=z['error_counts'],reaction=z['action'],stopped=z['stop'],
                 peak_after_A=z['peak_after_A'])
    need(all(lookup[f'broken{k}']['action']=='wire veto' for k in range(5)) and
         lookup['sign_at_start']['final_A']< -14. and lookup['fault_warn']['warning']==2000,
         'Missing challenge')
    need(all(lookup['fault_'+k]['stop']==1200 for k in ('error','buffer','time','ready','reverse')),
         'Invalid capture passed')
    info.update(verified=examples,files={k:digest(HERE/k) for k in (
        'readhead.py','guarded.py','curve_bound.py','reversal.py','evidence/biss-test.json',
        'evidence/curve-guard.json')},samples=data_hash(tab(records).encode()),faults=data_hash(tab(bad).encode()))
    save(EVIDENCE/'readhead.csv',tab(records),record)
    save(EVIDENCE/'biss-faults.csv',tab(bad),record)
    save(EVIDENCE/'readhead.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
