"""Full UART pin comparison, timing challenges and deliberately malformed frames."""
import argparse
import csv
from io import StringIO
from . import listener_fit as fit,coast_compare as cc
from .listener_fit import f,EVIDENCE,receipt
from .records import check,digest

HEADER='reve/lab/tap_pins.hpp'
CPP='tap_trial.cpp'
INPUTS=[*fit.INPUTS,fit.__file__,HEADER,'reve/lab/'+CPP]


def model():
    return f.compile_model('e_travel',['travel.sv'],CPP,['-DE_POSITION_TRACE'],[HEADER])


def parse(text):return list(csv.DictReader(StringIO(text)))


def run(record=False):
    binary=model()
    table=parse(f.simulate(binary))
    summary=[]
    for key,rows in cc.group(table,['reader','category']):
        n=sum(int(x['status'])!=0 for x in rows)
        summary.append(dict(**key,n=len(rows),denied=n,undetected=len(rows)-n))
        print(summary[-1])
    check(len(table)==3*(12+8+9*7*8)+2*136+820,'pin tests missing')
    files=cc.write('tap',[('checks',table,True),('modes',summary,False)],record)
    receipt('tap',INPUTS,dict(count=len(table),version=f.version(),bench=digest(binary)),record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
