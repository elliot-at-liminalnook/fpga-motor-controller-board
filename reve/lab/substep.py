"""Refine timer units in a disposable copy of the tested bridge, preserving dead time."""
import ctypes as ct
from pathlib import Path

from . import regulation as g
from .compile import build
from .records import ROOT,OUT,digest,check

HEADER='reve/controller/substep.h'
INPUTS=[*g.INPUTS,HEADER,__file__]
SCALES=(1,2,4,8,16)


def generate():
    # Keep the historical terminal fixture byte-exact. Only change the
    # actuator's timing precision. Require one occurrence for every edit.
    d=OUT/'substep'
    d.mkdir(exist_ok=True,parents=True)
    def copy(filename,changes):
        text=(ROOT/'reve'/filename).read_text()
        for needle,sub in changes:
            check(text.count(needle)==1,'timer adapter no longer matches '+needle)
            text=text.replace(needle,sub)
        path=d/Path(filename).name
        path.write_text(text)
        return path
    src=copy('lab/signal.cpp',[
        ('#include "terminal.cpp"', '''static thread_local unsigned subdivide=1u,resolution=1u;
extern "C" int substep(unsigned n,unsigned adc) {
    if(!n || n>16u || n&(n-1u) || !adc || adc>16u || adc&(adc-1u))return 0;
    resolution=adc;
    subdivide=n;
    return 1;
}
#include "terminal.cpp"'''),
        ('"../controller/regulate.h"','"regulate.h"'),
        ('if(!plan.prepare(choice,fields,q))','if(setting[4]!=0. || !plan.prepare(choice,fields,q))'),
    ])
    driver=copy('lab/terminal.hpp',[
        ('"rotation.hpp"','"../../lab/rotation.hpp"'),
        ('sent[j]>=112 && sent[j]<=1288','sent[j]>=112*subdivide && sent[j]<=1288*subdivide'),
        ('(up?-1.:1.)*sent[j]', '(up?-1.:1.)*sent[j]/subdivide'),
    ])
    runner=copy('lab/terminal.cpp',[
        ('"orient.cpp"','"../../lab/orient.cpp"'),
        ('"../controller/commutation.h"','"../../controller/substep.h"'),
        ('auto initial=bench::physical', '''need(local.cal.rail==2048,"expected 12-bit scale");
        local.cal.rail*=resolution;
        for(auto &a:local.cal.amperes)a/=resolution;
        need(e_cal_ok(&local.cal),"invalid precision");
        auto initial=bench::physical'''),
        ('e_anticipate(&guide','e_subpredict(subdivide,&guide'),
        ('e_adjust(&tuning','e_subtime(subdivide,&tuning'),
        ('double(wanted)/4200.', 'double(wanted)/(4200.*subdivide)'),
        ('double(sent[h])-wanted)', 'double(sent[h])-wanted)/subdivide'),
        # Readback stays at eighths. Its error from the coarse command is
        # diagnostic only and feedback from that measurement is forbidden.
        ('e_readback(&tuning,&e,sent[h],','e_readback(&tuning,&e,(sent[h]+subdivide/2)/subdivide,'),
        ('2*timer*pulse.width[j][h];','2*timer*pulse.width[j][h]/subdivide;'),
        ('2*timer*sent[h];','2*timer*sent[h]/subdivide;'),
        ('log.sent[j][h]=sent[h];','log.sent[j][h]=double(sent[h])/subdivide;'),
        ('t.counts[j][h]=wanted;', 't.counts[j][h]=double(wanted)/subdivide;'),
    ])
    algorithm=copy('controller/regulate.h',[
        ('"orient.h"','"../../controller/orient.h"'),
        ('e_widths(d,','e_subpulse(subdivide,d,'),
        ('e_issued(p,a,in->bus,','e_issued(p,a,in->bus/subdivide,'),
    ])
    return src,{path.name:digest(path) for path in (src,driver,runner,algorithm)}


def library():
    src,stamps=generate()
    name,info=build('fine',[src],shared=True)
    return name,dict(**info,files=stamps)


def connect(lib=None):
    lib=lib or OUT/'bin/fine.so'
    run=g.connect(lib)
    adjust=ct.CDLL(str(lib)).substep
    adjust.argtypes=[ct.c_uint,ct.c_uint]
    adjust.restype=ct.c_int
    def set_scale(k,bits=12):
        check(k in SCALES and bits in (12,13,14,15,16),'scale')
        def invoke(*args):
            check(adjust(k,1<<(bits-12))==1,'substep scale')
            return run(*args)
        return invoke
    return set_scale
