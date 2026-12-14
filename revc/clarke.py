"""Exercise the current transform independently with full-scale sine inputs."""
import argparse
import shutil
from . import build
from .held import HERE,HDL,EVIDENCE,digest,need,canonical
from .baseline import save,tab
from .variants import unique,scratch

CORE=HDL[5]
FIELDS='A tests out_of_tolerance low_A high_A at_zero_A max_q_error_A max_d_error_A clocks'.split()


def exercise(label,core):
    t=build.Target('foc_core2',(core,HDL[6]),HERE/'test/clarke.cpp',('-Wno-WIDTH',),headers=(HDL[-1],))
    exe=build.compile_top('clarke_'+label,t)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    raw=build.run(exe)
    rows=[dict(variant=label,**dict(zip(FIELDS,map(float,r.split()),strict=True))) for r in raw.splitlines()]
    return rows,build.inputs(t)


def wide():
    # Carry the signed difference through the spare input bits of the
    # multiplier. Other pipeline operations still use saturated values.
    body=CORE.read_text()
    for old,new in (
        ('reg  signed [15:0] ma_n, mb_n;', '''reg signed [16:0] ma_n;
    reg signed [15:0] mb_n;
    reg signed [16:0] diff17;'''),
        ('{{11{ma_n[15]}}, ma_n}', '{{10{ma_n[16]}}, ma_n}'),
        ('s16 <= sat16(sum);', 's16 <= sat16(sum);\n        diff17 <= sum[16:0];'),
        ('ma_n = s16; mb_n = INV_SQRT3;', 'ma_n = diff17; mb_n = INV_SQRT3;')
    ):
        body=unique(body,old,new)
    return scratch(CORE,body)


def verify(record=False):
    old,inputs=exercise('s16',CORE)
    changed,diff=exercise('s17',wide())
    need(len(old)==len(changed)==8 and all(x['tests']==2048 and x['clocks']==66 for x in old+changed),
         'Missing signed test or timing change')
    need([x for x in old if x['A']<=46]==[dict(x,variant='s16') for x in changed if x['A']<=46],
         'Changed small-current arithmetic')
    bad=next(x for x in old if x['A']==60)
    need(bad['out_of_tolerance']==900 and abs(bad['at_zero_A']-80./3**.5)<.01,
         'The old saturation error must be reproduced')
    need(not any(x['out_of_tolerance'] for x in changed),'Unresolved clipping')
    save(EVIDENCE/'clarke.csv',tab(old+changed),record)
    save(EVIDENCE/'clarke.json',canonical(dict(inputs=inputs,changed=diff,
        tools=build.versions(),adapter=digest(HERE/'clarke.py'),tolerance_A=.015)),record)
    print('Two sets of 16,384 sine vectors. At 60 A outside 15 mA,',
          int(bad['out_of_tolerance']),'before, 0 after. Software arithmetic only.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
