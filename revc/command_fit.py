"""Can the torque-mode permission and the arm's local feedback coexist unchanged?"""
import argparse
import json
import subprocess as sp

from . import native,link_latency as link
from .held import HERE,ROOT,WORK,EVIDENCE,need,canonical,digest,data_hash
from .baseline import tab,save
from .reconcile import read,keyed,split
from .variants import unique


def build():
    # The same two extra fields as request_report.patch, only in scratch.
    dest=WORK/'command-fit-source'
    dest.mkdir(parents=True,exist_ok=True)
    text=(HERE/'m0/receive_pulse.h').read_text()
    text=unique(text,'    unsigned session;', '    unsigned session;\n    unsigned short upper[256];')
    text=unique(text,'} PulsePacket;', '    int authorized;\n} PulsePacket;')
    header=dest/'receive_pulse.h'
    header.write_text(text)
    source=dest/'request_stage.c'
    source.write_bytes((HERE/'m0/request_stage.c').read_bytes())
    exe,meta=native.compile_native('command_fit',HERE/'test/command_fit.cpp',
              [HERE/'m0/intention.c',HERE/'m4/share_request.h',source,header],
              ('-I../../command-fit-source',))
    return exe,meta


def compatible(first,second,cap=9830):
    # An intentionally generous test grants perfect knowledge of both requests.
    # For a fixed first report, all three possible starts are considered.
    # Membership of both ends of each monotone half proves its interior.
    for delta in range(-5,6):
        def at(t):
            return ((abs(delta)*t+10)//20)*(-1 if delta<0 else 1)
        lo=max(-cap,-cap-delta,first-1,first-1-at(9),second-1-at(10),second-1-at(19))
        hi=min(cap,cap-delta,first+1,first+1-at(9),second+1-at(10),second+1-at(19))
        if lo<=hi:return True
    return False


def collect(inputs):
    for name in ('routed-arm','approach','progress'):
        summaries=keyed(read(name+'-results',inputs),'case')
        for case,series in split(read(name+'-traces',inputs)).items():
            d=summaries[case]
            data=link.frames(series,d['frames'],d['latch'])
            for a in ('H','arm'):
                y=link.asks(data,a)
                # Include only intervals with evidence of enable through their
                # last frame. Omit any partial final interval.
                n=(1+max(k for k,x in data.items() if x[a+'_active']))//20
                need(n>0 and len(y)>=2*n,'No complete intervals')
                yield name,case,a,n,int(d['latch']),y


def assess(runs,profiles,text):
    lines=iter(text.splitlines())
    # Exhaustive translation-invariant decoder test through either ramp endpoint.
    largest,held,aligned,one=map(int,next(lines).split())
    need((largest,held,aligned,one)==(1311,6,5,1),'Recheck permission rate proof')
    counts=dict(endpoint_differences=52429,valid_transitions=52429*20,
                unconditioned_max=largest,ten_constant_max_ramp=held,
                ten_aligned_max_ramp=aligned,held_max=one,report_bound=one+2)
    table,events=[],[]
    for tag,case,axis,n,latch,values in runs:
        span=profiles[axis]['span']
        codes=[]
        failures=[]
        for v in values:
            q,bad=map(int,next(lines).split())
            need(abs(q-v*13107.2/(span*1e6))<=.504,'Sender quantization')
            prior=codes[-1] if codes else 0
            need(bad==(64 if abs(q-prior)>1 else 0),'Signed request decoder')
            codes.append(q)
            failures.append(bad)
        # The phase-specific test considers each full millisecond independently.
        # It intentionally ignores whether adjacent segments agree on the endpoint.
        valid=[compatible(x,y) for x,y in zip(codes[:2*n:2],codes[1:2*n:2])]
        changes=[abs(x-y) for x,y in zip(codes[:2*n-1],codes[1:2*n])]
        first=next((i for i,x in enumerate(valid) if not x),None)
        table.append(dict(study=tag,case=case,axis=axis,reports=len(values),full_ms=n,
              incompatible_ms=n-sum(valid),first_incompatible_ms='' if first is None else first,
              max_step=max(changes),over_three=sum(x>3 for x in changes),
              over_unconditioned=sum(x>largest+2 for x in changes),
              held_reference_rejections=sum(bool(v) for v in failures)))
        if latch<0:continue
        i=latch//10
        need(0<i<2*n,'No complete frame at trigger')
        gap=abs(codes[i]-codes[i-1])
        events.append(dict(study=tag,case=case,axis=axis,trigger_us=latch*50,
             prior_uA=values[i-1],requested_uA=values[i],previous_code=codes[i-1],
             new_code=codes[i],step=gap,max_held=one+2,max_unconditioned=largest+2,
             old_code_status=failures[i]))
    need(next(lines,None) is None,'Excess sender results')
    return counts,table,events


def verify(record=False):
    inputs={}
    path=ROOT/'revb/profiles.json'
    profiles=json.loads(path.read_text())
    need([(profiles[a]['span'],profiles[a]['peak']) for a in ('H','arm')]==[(80,60),(40,30)],
         'New profile scaling')
    runs=list(collect(inputs))
    exe,info=build()
    raw=''.join('0 0\n'+''.join(f"{profiles[a]['span']} {v}\n" for v in seq)
                for _,_,a,_,_,seq in runs)
    text=sp.check_output(['nice','-n','12',str(exe)],input=raw,cwd=WORK,text=True,timeout=30)
    counts,table,events=assess(runs,profiles,text)
    need(len(table)==82 and len(events)==46,'Missing command pair')
    need(all(r['incompatible_ms']>0 for r in table),'Reconsider arm incompatibility')
    design={s:digest(HERE/s) for s in (
        'command_fit.py','link_latency.py','reconcile.py','native.py','m0/request_stage.c',
        'm0/receive_pulse.h','network/permit.hpp','m4/live.cpp','m4/step.c','m4/arm_trial.cpp',
        'request_report.py','intention.py','dual_input.py')}
    meta=dict(inputs=inputs,profiles=digest(path),sources=design,native=info,bounds=counts,
              stimulus=data_hash(raw.encode()),result=data_hash(text.encode()),outputs={})
    for label,rows in [('cases',table),('events',events)]:
        body=tab(rows)
        meta['outputs'][label]=dict(rows=len(rows),sha256=data_hash(body.encode()))
        save(EVIDENCE/('command-fit-'+label+'.csv'),body,record)
    save(EVIDENCE/'command-fit.json',canonical(meta),record)
    print('Torque-mode compatibility audit.',sum(r['reports'] for r in table),
          'reports and',len(events),'axis changes at withdrawal. Separate interfaces remain incompatible.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
