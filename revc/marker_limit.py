"""Quantized marker bounds, pattern aliasing and a clipped-voltage regression."""
from fractions import Fraction as F
from pathlib import Path
import argparse
import tempfile
from . import pulse_marker as mark
from .baseline import rounded,save,tab
from .held import HERE,EVIDENCE,WORK,need,digest,data_hash,canonical
from .upstream import isolate


def bound(kind,edge_ns,epoch_ns=0,periods=1):
    """Worst absolute error in monitor ticks with a constant relative rate.

    epoch_ns bounds one endpoint. The epoch estimate can average over
    several periods, with the two end times each independently uncertain.
    No oscillator slewing within that window is included.
    """
    need(kind in ('marker','direct') and min(edge_ns,epoch_ns)>=0 and periods>=1,'Capture case')
    pair=kind=='marker'
    m=2 if pair else 1
    lim=F(9,2) if pair else F(11,4)
    high=F(4002,50000)
    # At most one subclock of residual in the sum of two issued
    # half-widths, checked before every injection in the switched plant.
    # A reported single width instead rounds t16/8 to the nearest integer.
    residual=F(2,16) if pair else F(1,2)
    duty=residual*4002/8400
    ref=F(2816 if pair else 2566,8400)*(1+2*epoch_ns*high)/periods
    skew=2*m*edge_ns*high
    total=m+duty+ref+skew
    return dict(kind=kind,edge_ns=edge_ns,epoch_ns=epoch_ns,periods=periods,
                endpoint=m,rounding=duty,period=ref,skew=skew,total=total,limit=lim,
                reserve=lim-total,within=int(total<=lim))


def slips(lag):
    word=mark.PATTERN
    n=len(word)
    need(0<lag<=n,'Word offset')
    return tuple(next((j+1 for j in range(n) if word[(i+j)%n]!=word[(i+j-lag)%n]),0)
                 for i in range(n))


def fragment(early):
    raw=mark.emitted((HERE/'m4/step.c').read_text(),early)
    section=raw[raw.index('    float hi=x>y'):raw.rindex('}')]
    need(section.count('*s->half+.5f')==3,'Timer units')
    body=section.replace('*s->half+.5f','*(s->half*s->division)+.5f')
    return 'void '+('before' if early else 'after')+'''(float x,float y,float z,unsigned index,Result* out) {
    struct {unsigned half,division;} params{1400,16};
    struct {unsigned sequence;} frame{index};
    struct {float d_i,q_i;} history{};
    auto s=&params;
    auto in=&frame;
    auto h=&history;
    float accu_d=0,accu_q=0;
'''+body+'}\n'


def clipped():
    # Execute the exact arithmetic in a host harness with the same
    # quantizer. Moving the marker before scaling must break the sum.
    program='''#include <algorithm>
#include <cstdio>
#include <cstdlib>
struct Result {float vu,vv,vw;unsigned pulse[3];};
'''+fragment(True)+fragment(False)+r'''
int main() {
    const int code[]={-9,-3,3,-9,-3,9,-9,3,-3,9,3,-9,9,-3,3,9};
    const float spans[]={0,.42f,.80f,1158.f/1400.f,.84f,1.f,1.4f,2316.f/1400.f,3.3f,6.6f};
    for(auto emit : {before,after})for(float delta:spans) {
        int total=0,missed=0,worst=0,low=30000,high=0;
        for(int j=0;j<16;j++)for(int i=0;i<=256;i++)for(int k=0;k<3;k++) {
            float b=delta*i/256.f,lo=-(delta+b)/3.f;
            float phase[3]={lo,lo+b,lo+delta};
            Result result{};
            emit(phase[k],phase[(k+1)%3],phase[(k+2)%3],unsigned(j),&result);
            auto pair=std::minmax_element(result.pulse,result.pulse+3);
            int smallest=int(*pair.first),largest=int(*pair.second);
            int error=std::abs(smallest+largest-16*(1400+2*code[j]));
            low=std::min(low,smallest);
            high=std::max(high,largest);
            worst=std::max(worst,error);
            missed+=(error>1);
            total++;
        }
        printf("%d %.9g %d %d %d %d %d\n",int(emit==before),double(delta),total,missed,worst,low,high);
    }
}
'''
    flags=['g++','-B/usr/bin/','-std=c++17','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror']
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        wd=Path(tmp)
        (wd/'limit.cpp').write_text(program)
        tool=isolate(['g++','--version'],wd,{}).stdout.splitlines()[0]
        build=isolate([*flags,'limit.cpp','-o','test'],wd,{})
        need(not build.stderr,'Clipping build diagnostic')
        data=isolate(['./test'],wd,{}).stdout
    rows=[]
    for line in data.splitlines():
        original,delta,*numbers=line.split()
        total,missed,worst,low,high=map(int,numbers)
        need(total==16*257*3 and 1792<=low<=high<=20608,'Duty outside reserve')
        need(bool(missed)==(original=='1' and float(delta)>.83),'Wrong order sensitivity')
        rows.append(dict(order='before' if original=='1' else 'after',span=float(delta),
                  tested=total,wrong_sum=missed,max_subticks=worst,low=low,high=high))
    need(len(rows)==20,'Missing span trials')
    return dict(flags=flags,tool=tool,source=data_hash(program.encode()),grid=rows)


def verify(record=False):
    keys=tuple(range(1792,20609))
    error=max(abs(((x+4)//8)*8-x) for x in keys)
    need(error==4 and min(keys)//8==224 and max(keys)//8==2576,'Compression')
    need(all(mark.PATTERN.count(q)==4 for q in range(4)),'Unbalanced code')
    spacing=F(24*3733,8400)
    need(spacing>9,'Overlapping codes')
    aliases=[]
    for lag in range(1,17):
        delays=slips(lag)
        if lag<16:need(1<=min(delays)<=max(delays)<=(1 if lag<=2 else 3),'Code slip')
        else:need(not any(delays),'Lost word alias')
        aliases.append(dict(delay=lag,frames_to_mismatch=delays))
    rows=[]
    for kind in ('marker','direct'):
        for skew in (0,3,6,8,15):
            for epoch,periods in ((0,1),(3,1),(100,1),(100,8),(100,32),(100,64)):
                r=bound(kind,skew,epoch,periods)
                rows.append(rounded({k:float(x) if isinstance(x,F) else x for k,x in r.items()}))
    for mode in ('marker','direct'):
        need(bound(mode,6)['within'] and not bound(mode,6,100)['within'],'Reference conditions')
    info=dict(clip=clipped(),word=mark.PATTERN,spacing=float(spacing),slips=aliases,
              compressed=len(keys),max_error_subticks=error,table=data_hash(tab(rows).encode()),
              sources={p:digest(HERE/p) for p in ('marker_limit.py','pulse_marker.py','subpulse.py',
                'm4/step.c','m0/verify_pulse.c','m0/edge_clock.hpp')})
    save(EVIDENCE/'marker-limit.csv',tab(rows),record)
    save(EVIDENCE/'marker-limit.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
