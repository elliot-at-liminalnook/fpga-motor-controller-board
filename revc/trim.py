"""Quantized authority for force compensation. Check signed boundaries."""
import argparse
import csv
from io import StringIO
import math
from . import build,ranges
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import tab,save,rounded


def nearest(num,den):
    """Round a signed rational to nearest, resolving exact ties to even."""
    q,r=divmod(num,den)
    return q+(2*r>den or (2*r==den and q%2==1))


def screen(m):
    p=ranges.PROF[m]
    eta=round(10*p['eff'])
    cap=round(32768*p['peak']/p['span'])
    count=0;largest=0;maximum=0;worst=0
    for raw in range(-cap,cap+1):
        basis=nearest(raw*eta,10)
        corrected=(1 if basis>=0 else -1)*min(abs(raw),10*abs(basis)//eta)
        need(corrected*basis>=0 and eta*abs(corrected)<=10*abs(basis),'Corrected limit')
        changed=abs(raw-corrected)
        count+=int(changed!=0)
        largest=max(largest,changed)
        maximum=max(maximum,abs(10*basis-eta*corrected))
        worst=max(worst,abs(raw*eta-10*basis))
    return dict(profile=eta-7,cap=cap,base_words=65536,upper_cases=2*cap+1,naive_stop=count,
                fixed_stop=0,maximum_cut=largest,maximum_error_numerator=maximum)


def verify(record=False):
    hw=build.Target('effort_check',(HERE/'rtl/effort_check.sv',),
                    HERE/'test/effort_check.cpp',headers=(HERE/'plant/trim.hpp',))
    output=build.run(build.compile_top('effort_check',hw))
    table,counts=output.rsplit('count ',1)
    values=[int(x) for x in counts.split()]
    need(values[0]==sum(values[1:]),'Command counts')
    rows=list(csv.DictReader(StringIO(table)))
    need(len(rows)==3,'Profiles')
    out=[]
    for m,row in zip(('P','arm','H'),rows,strict=True):
        result=screen(m)
        need({key:int(i) for key,i in row.items()}==result,'Signed reference comparison '+m)
        p=ranges.PROF[m]
        out.append(rounded(dict(motor=m,**result,step_mA=1.e3*p['span']/32768.,
                 torque_quantum_mNm=1.e3*p['kt']*p['gear']*p['span']/32768.)))
    text=tab(out)
    print(text,values,flush=True)
    info=dict(inputs=build.inputs(hw),tools=build.versions(),issuer=digest(HERE/'trim.py'),
              profiles=digest(ranges.stage.PROFILES),raw=data_hash(output.encode()),
              words=values[0],accepted=values[1],rejected=values[2],report=data_hash(text.encode()))
    save(EVIDENCE/'trim.csv',text,record)
    save(EVIDENCE/'trim.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
