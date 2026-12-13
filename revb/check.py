"""Offline engineering checks. Run from a repository root with python3 -B revb/check.py."""
import hashlib,json,sys
from pathlib import Path
from cases import ROOT,comparison,check
import energy,feedback,integration,measurement,system,epochs,service,cross,protection

def report():
    evidence=dict(protection=protection.run(),epochs=epochs.run(),service=service.run(),cross=cross.run(),scenarios=comparison(),energy=energy.run(),encoder=feedback.run(),
                  communications=integration.run(),measurement=measurement.run(),motion=system.run())
    for key,m in evidence['measurement'].items():
        check(m['adc']['16']['failures']==0 and m['adc']['14']['failures']>0,key+' ADC regression')
        check(m['adc']['16']['pair_fail']==0 and m['id'],key+' precision')
        check([x['pass_model'] for x in m['delays']]==[True,True,False],key+' delay')
    check(evidence['energy']['thermal']['H_fan_loss']['max_continuous_C']>110,'fan failure')
    return json.dumps(evidence,indent=2,sort_keys=True,allow_nan=False)+'\n'

if __name__=='__main__':
    s=report()
    path=ROOT/'evidence'/'model.json'
    if sys.argv[1:]==['--record']:
        path.parent.mkdir(exist_ok=True)
        path.write_text(s)
    else:
        def compare(x,y):
            if isinstance(x,dict):
                check(x.keys()==y.keys(),'fields')
                for key in x:compare(x[key],y[key])
            elif isinstance(x,list):
                check(len(x)==len(y),'length')
                for a,b in zip(x,y):compare(a,b)
            elif isinstance(x,float):
                check(abs(x-y)<1e-8*max(1,abs(y)),(x,y))
            else:check(type(x)==type(y) and x==y,(x,y))
        compare(json.loads(s),json.loads(path.read_text()))
    print('Verified synthetic cases and expected failures. Hardware on hold.')
