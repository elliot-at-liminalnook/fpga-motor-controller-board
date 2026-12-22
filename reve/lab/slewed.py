"""Compare instrumented timer changes against the original physical carrier simulation."""
from . import push as p
from .push import d,sc,ct,check,digest,OUT,ROOT,DT,cc,receipt,c,np,j,Load
from .pacing import change
INPUTS=[*p.INPUTS,p.__file__,__file__,'reve/lab/pacing.py','reve/lab/slewed.hpp',
        'docs/rev-e/PACING-TEST.md','reve/controller/rhythm.h','reve/controller/advance.h']


def library():
    src,inputs=sc.d.generate(high=True,early=True)
    dest=OUT/'cadence'
    dest.mkdir(exist_ok=True)
    hashes={}
    def altered(path,changes):
        dst=dest/path.name
        dst.write_text(change(path.read_text(),changes))
        hashes[dst.name]=digest(dst)
        return dst
    for name in ('terminal.cpp','carrier.h'):
        altered(src.parent/name,[])
    altered(src.parent/'terminal.hpp',[
        ('Transition switches[18];','''auto &pace=pacing::timing;
        double length=pace.interval(slot);
        double pitch=320.*pace.seconds;
        auto spot=[&](const Point *points,double t){return at(points,t*tick/pace.frame);};
        Transition switches[18];'''),
        ('''(1400.+(up?-1.:1.)*sent[j]/(prepared_clock ? 4000./1400.:double(divide_ticks)))*timer''',
          '''(.5*length+(up?-1.:1.)*sent[j]*pace.seconds)'''),
        ('double base=carrier*slot,now=0.;','double base=pace.base(slot),now=0.;'),
        ('while(now<carrier-1.e-15)', 'while(now<length-1.e-15)'),
        ('std::min(carrier,(idx+.5)*sample)', 'std::min(length,(idx+.5)*pitch)'),
        ('at(ref,base)', 'spot(ref,base)'),
        ('at(ref,base+(now+.5*width))','spot(ref,base+(now+.5*width))'),
        ('at(ref,base+now+width)','spot(ref,base+now+width)'),
        ('at(ref,base+now)','spot(ref,base+now)'),
        ('-.5*carrier)*width','-.5*length)*width'),
        ('std::abs(now-(idx+.5)*sample)','std::abs(now-(idx+.5)*pitch)'),
        ('std::abs(stats.time-carrier)','std::abs(stats.time-length)')])
    altered(ROOT/'reve/controller/prepared.h',[
        ('#include "dispatch.h"','#include "../../controller/dispatch.h"'),
        ('if(count>EP_CODES-EP_GUARD) {count=EP_CODES-EP_GUARD;',
         '''unsigned cap=EP_CODES-EP_GUARD-8u*unsigned(pacing::timing.guard);
        if(count>cap) {count=cap;''')])
    altered(ROOT/'reve/lab/prepared_driver.hpp',[
        ('#include "short_case.h"','#include "prepared.h"\n#include "../../lab/short_case.h"'),
        ('const double norm=1./tick;','const double norm=1./pacing::timing.frame;')])
    altered(ROOT/'reve/lab/rotary.hpp',[
        ('double t=(j-1)*tick/lattice;', 'double t=(j-1)*pacing::timing.frame/lattice;')])
    altered(ROOT/'reve/lab/push_axis.hpp',[
        ('auto v=imposed+width*i;', 'pacing::timing.set(i);auto v=imposed+width*i;'),
        ('rotary::Axis experiment(*inputs);','pacing::timing.set(0);rotary::Axis experiment(*inputs);'),
        ('rotor.initial+v[0]+rotation::tick*','rotor.initial+v[0]+pacing::timing.frame*'),
        ('(v[1]+.5*rotation::tick*v[2]),v[1]+rotation::tick*v[2]',
         '(v[1]+.5*pacing::timing.frame*v[2]),v[1]+pacing::timing.frame*v[2]')])
    program=altered(src,[
        ('#define EP_BOOK','#include "../../lab/slewed.hpp"\n#define EP_BOOK'),
        ('#include "../../lab/prepared_driver.hpp"','#include "prepared_driver.hpp"')])
    with program.open('a') as fp:fp.write('\n#include "push_axis.hpp"\n')
    hashes[program.name]=digest(program)
    path,compiled=d.build('cadence',[program],shared=True)
    fn=ct.CDLL(str(path)).set_slew
    fn.argtypes=[ct.c_int]*4
    fn.restype=ct.c_int
    return p.connect(path),fn,dict(original=inputs,instrumented=hashes,build=compiled)


def pattern(n,units,reverse,ppm):
    # Derive the 20-frame schedule separately by rounding cumulative change.
    count=np.arange(n)
    within=count%20
    used=np.isin(within,[2,3,4,5,6,7,12,13,14,15,16,17])
    csum=np.cumsum(used)
    def goal(k):return (k*abs(units)+6)//12
    step=(goal(csum)-goal(csum-used))*np.sign(units)
    if reverse:step*=1-2*((count//20)%2)
    return (24000.+step*16)/(480000000.*(1.+1.e-6*ppm))


def stretch(x,z,delta):
    inp=x.copy()
    times=np.r_[0.,np.cumsum(delta[:-1])]
    v=z.velocity*z.gear
    phi=np.pi*np.minimum(times/z.fast,1.)
    inp[:,0]=v*.5*(times-z.fast/np.pi*np.sin(phi)+np.maximum(times-z.fast,0.))
    inp[:,1]=v*.5*(1.-np.cos(phi))
    inp[:,2]=v*.5*np.pi/z.fast*np.sin(phi)
    inp[times>=z.fast,2]=0.
    return inp


def evaluate(fn,model,z,inp,delta):
    n=len(inp)
    data=p.setup(model,z,n)
    sample=np.full((n,len(c.TRACE)),np.nan)
    aux=np.full((n,len(p.COLS)),np.nan)
    fail=ct.c_int(-9)
    length=fn(ct.byref(data),n,inp,6,sample,len(c.TRACE),aux,len(p.COLS),ct.byref(fail))
    check(0<=length<=n and ((length<n)==bool(fail.value)),'frame counts')
    r=dict(zip(c.TRACE,sample[:length].T,strict=True))
    r.update(zip(p.COLS,aux[:length].T,strict=True))
    if length:
        check(np.isfinite(sample[:length]).all() and np.isfinite(aux[:length]).all() and
              max(abs(r['balance']))<1.e-9 and
              abs(np.dot(r['field_W'],delta[:length])-r['magnetic'][-1])<1.e-8,
              'time or storage mismatch')
    return fail.value,r
