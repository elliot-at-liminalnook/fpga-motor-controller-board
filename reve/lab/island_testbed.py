"""Mate signed fault circuits with actuator branch limits. Serial solver queue."""
import argparse
from . import island as i
from .island import Trip,replace,check,receipt,k,cc,b,np
INPUTS=[*i.INPUTS,i.__file__,__file__]


def series():
    for ordinary in (False,True):
        if ordinary:
            yield Trip(case='ordinary',amps=38.),2,True
            yield Trip(case='ordinary',tag='long',amps=38.,nH=20.,bulk_nH=8.,temp=125.,slow=True),2,True
            continue
        for sign in (-1,1):
            a=Trip(case='local' if sign==1 else 'external',amps=sign*72.)
            yield a,2,True
            for name,reps,args in [
                ('resolution',2,dict(step=.125)),
                ('typical',1,dict(fall=10.)),('pull',1,dict(rg=12.)),
                ('strong',1,dict(rg=2.7)),
                ('charge',1,dict(aux=False)),('hot',2,dict(temp=125.)),
                ('gate',1,dict(gate_nH=8.)),('barrier',1,dict(sink=.52)),
                ('return',2,dict(common_nH=3.)),('cable',1,dict(nH=20.)),
                ('minimal',1,dict(nF=1.)),('large',1,dict(nF=470.)),
                ('weak',1,dict(supply=10.)),('late',1,dict(amps=sign*95.)),
                ('floor',2,dict(power='clamp',endpoint=2.5)),
                ('typ_floor',1,dict(power='clamp',endpoint=1.8,temp=125.)),
                ('open',2,dict(power='open')),
                ('charge_location',1,dict(storage='drain')),
                ('uncorrected',1,dict(storage='supplier')),
                ('corner',2,dict(common_nH=3.,temp=125.,slow=True,gate_nH=8.,nH=20.,
                        bulk_nH=8.,esl=3.,aux=False,sink=.52)),
                ('corner_early',1,dict(common_nH=3.,temp=125.,slow=True,gate_nH=8.,nH=20.,
                        bulk_nH=8.,esl=3.,aux=False,sink=.52,amps=sign*65.)),
                ('corner_late',2,dict(common_nH=3.,temp=125.,slow=True,gate_nH=8.,nH=20.,
                        bulk_nH=8.,esl=3.,aux=False,sink=.52,amps=sign*95.)),
            ]:
                yield replace(a,tag=name,**args),reps,name in ('corner','floor','open','strong','corner_late')
            if sign<0:
                yield replace(a,tag='loss',reverse='loss'),1,False
                yield replace(a,tag='missing',reverse='absent'),2,True


def pairs(data):
    for key,rows in cc.group(data,['tag','case']):
        done=[r for r in rows if r['completed']]
        diffs={}
        for k in ('peak_A','pull_A','gate_low','gate_high','block_V','die_V','busy_ns','work_mJ','pin_low','pin_high'):
            diffs[k]=abs(done[0][k]-done[1][k]) if len(done)==2 else ''
        status='incomplete'
        if len(done)==2:
            agree=(diffs['peak_A']<1 and diffs['pull_A']<.2 and diffs['block_V']<1
                   and diffs['die_V']<1 and diffs['busy_ns']<10 and diffs['work_mJ']<.005
                   and all(diffs[v]<.25 for v in ('pin_low','pin_high','gate_low','gate_high'))
                   and done[0]['bounds']==done[1]['bounds'])
            status='matched' if agree else 'disagree'
        elif len(done)==len(rows):status='single'
        yield dict(**key,attempts=len(rows),solved=len(done),compare=status,**diffs)


def simple():
    # A dead rail, ideal DC source and positive load side. From the
    # conservative 120%-of-high threshold until driver begins discharge.
    for L in (1.812,2.23,2.45):
        for logic in (200,400,1200):
            for chip,gate in [('UCC5350SB',100),('TPSI3050',3000),('TPSI3100_EN',3000)]:
                time=250+logic+gate
                yield dict(L_uH=L,logic_ns=logic,chip=chip,gate_ns=gate,total_ns=time,
                           high_A=52.8+42/L*time/1000,head_to_100ns=(100-52.8)*L*1000/42-time)


def run(record=False):
    attempts=[]
    logs=[]
    waves=[]
    with k.solvers() as programs:
        for a,n,keep in series():
            for xyce in (False,True)[:n]:
                row,signals,log=i.trial(a,xyce,keep)
                attempts.append(row)
                logs.append(log)
                waves+=signals
                print(len(attempts),a.tag,a.case,row['solver'],row.get('bounds'),row.get('block_V'),flush=True)
    table=list(pairs(attempts))
    files=cc.write('island',[('options',b.columns(attempts),False),('comparison',table,False),
        ('timing',list(simple()),False),('waves',waves,True)],record)
    receipt('island',INPUTS,dict(logs=logs,programs=programs,attempts=len(attempts),
         completed=sum(r['completed'] for r in attempts)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
