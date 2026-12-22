"""Called in a private study tree. Build and verify the empty arm history."""
from pathlib import Path
import json
import numpy as np
from revc.force import percussion as a
from revc.held import data_hash,digest,need

EMPTY='region_normal'


def cupboard():
    p=Path('results')
    need(str(p.resolve().parent)=='/study','use reve.lab.paired_arm')
    p.mkdir(exist_ok=True)
    return p


def check(calibration):
    spec=json.loads((a.EVIDENCE/'percussion.json').read_text())
    need(data_hash(calibration.tobytes())==spec['cases'][EMPTY]['array'],
         'different instrumentation history')


def run():
    out=cupboard()
    empty,study,ref=next(z for z in a.cases() if z[0].label==EMPTY)
    with a.p.fixture(a.instrument) as (wd,tool,build):
        (data,),audit=a.p.packet(wd,tool,[empty])
        rows=a.old.compare(study,empty,data,ref)
        initial=a.record_case(empty,data,np.loadtxt(wd/'impulse.log'))
        check(initial)
        path=out/(EMPTY+'.npy')
        np.save(path,initial,allow_pickle=False)
        result=dict(build=build,run=audit,source=digest(path),frames=empty.frames,reference=rows)
        (out/'origin.json').write_text(json.dumps(result))
        print('Unchanged',empty.label,empty.frames,rows)


if __name__=='__main__':run()
