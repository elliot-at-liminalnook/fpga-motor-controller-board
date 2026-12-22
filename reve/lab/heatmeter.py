"""Extract per-switch current and charge from the running motor controllers."""
import ctypes as ct
from dataclasses import replace
import math
import numpy as np

from . import push as p,landing as l,load_line as line
from .push import j,d,c,sc,cc,check,DT,receipt,EVIDENCE
from .records import ROOT,OUT,digest
from .compile import build

HEADER='reve/lab/heatmeter.hpp'
KEYS=('rising falling up_at down_at opening closing low_start high_start '
      'high_2 low_2 steady_2 both_1 mid_A mid_A2 lo_V hi_V C_on_J C_off_J reverse_J clamped_C '
      'up_charge down_charge overlap_hi overlap_lo max_A high_1 low_1 chord_2').split()
INPUTS=[*line.INPUTS,*l.INPUTS,l.__file__,line.__file__,HEADER,__file__,
        'revc/stage.py','revc/reference/stage-prices.csv']
T=DT/3.


def library():
    src,base=sc.d.generate(high=True,early=True)
    folder=OUT/'heatmotion'
    folder.mkdir(exist_ok=True)
    for name,sha in base.items():
        path=src.parent/name
        check(digest(path)==sha,'carrier fixture')
        text=path.read_text()
        if name=='terminal.hpp':
            for old,new in [
                ('struct Three {','#include "../../lab/heatmeter.hpp"\nstruct Three {'),
                ('int edge=0,idx=0;',
                'auto *tap=junction_port.take();\n'
                '        for(int j=0;j<3;j++)tap[j].begin(amps[j]);\n'
                '        int edge=0,idx=0;'),
                ('Node &z=leg[e.k];','Node &z=leg[e.k];\n'
                '                tap[e.k].change(e,z,pole,amps[e.k],rail,now);'),
                ('double close=pole.clamp(raw);',
                'double close=pole.clamp(raw);\n'
                '                        tap[j].gap(pole,raw,close,rail,z.target);'),
                ('winding.step(width,mid,volts,stats);',
                'auto old_state=winding.state;\n'
                '                winding.step(width,mid,volts,stats);\n'
                '                auto middle=phase(.5*(winding.state+old_state)*C(mid.x,mid.y));'),
                ('if(filter.first>0.)filter.step(amps,after,width);',
                'for(int j=0;j<3;j++)tap[j].observe(leg[j],amps[j],after[j],middle[j],mean[j],rail,width);\n'
                '                if(filter.first>0.)filter.step(amps,after,width);')]:
                check(text.count(old)==1,'instrumentation '+old)
                text=text.replace(old,new)
        if name=='slots.cpp':
            text+='\n#include "../../lab/push_axis.hpp"\n#include "../../lab/leg_axis.hpp"\n'
        (folder/name).write_text(text)
    so,compiler=build('heatmotion',[folder/'slots.cpp'],shared=True)
    enc,info=sc.wire.library()
    return connect(so,enc),dict(compiler=compiler,encoder=info,original=base,
          instrument={name:digest(folder/name) for name in base})


def connect(so=None,enc=None):
    so=so or OUT/'bin/heatmotion.so'
    take=ct.CDLL(str(so)).heat_measured
    take.restype=ct.c_int
    take.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]
    return take,p.connect(so),l.connect(so),sc.wire.connect(enc)


def acquired(take,n,operation):
    log=np.zeros((n*3,3,len(KEYS)))
    check(take(log.ctypes.data,3*n,len(KEYS))==0,'probe not reset')
    try:answer=operation()
    finally:k=take(None,0,len(KEYS))
    check(0<=k<=3*n and np.isfinite(log[:k]).all(),'bad observation')
    return answer,dict(zip(KEYS,np.moveaxis(log[:k],-1,0),strict=True))


def check_history(samples,square,peak):
    q=samples
    check(len(q['up_at'])==3*len(square),'missing period')
    i2=np.sum(q['mid_A2'],axis=1).reshape(-1,3).sum(axis=1)/DT
    delta=abs(i2-square)
    chord=q['chord_2'].reshape(-1,9).sum(axis=1)/DT
    check(np.max(delta)<1.e-8,'midpoint energy')
    peak_A=q['max_A'].reshape(-1,9).max(axis=1)
    # The control log puts the boundary reading in the *previous*
    # interval. Include it here when comparing the two conventions.
    start=np.max(abs(q['opening'][::3]),axis=1)
    aligned=np.maximum(peak,start)
    check(np.all(abs(peak_A-aligned)<1.e-8),'peak at matched endpoints')
    check(np.max(abs(q['mid_A2']-q['low_2']-q['high_2']))<1.e-13,'switched partition')
    check(np.max(abs(q['mid_A']-q['low_1']-q['high_1']))<1.e-13,'signed partition')
    check(np.max(abs(q['mid_A'].sum(axis=1)))<1.e-13,'neutral')
    check(np.all(q['up_at']>0.) and np.all(q['up_at']<q['high_start']) and
        np.all(q['high_start']<q['down_at']) and np.all(q['down_at']<q['low_start']) and
        np.all(q['low_start']<T),'duty timing')
    check(np.min(q['C_on_J'])>=-1.e-13 and np.min(q['C_off_J'])>=-1.e-13 and
        np.min(q['reverse_J'])>=0.,'charge')
    # Only compare absolute or full scale normalized current error as
    # instantaneous relative error is undefined near zero.
    return dict(thermal_difference=max(delta),phase_comparison=max(abs(peak_A-aligned)),
            opening_delta_A=max(abs(peak_A-peak)),
            relative=max(abs(chord-square))/max(1.,float(max(square))))


def measure(binaries,x,z,inputs):
    take,run,_,_=binaries
    ((fault,w),log)=acquired(take,len(inputs),lambda:p.evaluate(run,x,z,inputs))
    check(not fault and len(w['peak'])==len(inputs),'pulse run stopped')
    return w,log,check_history(log,w['rms_sum'],w['peak'])


def move(binaries,pack):
    take,_,run,_=binaries
    out,log=acquired(take,l.N,lambda:l.simulate(run,*pack))
    w=out[3]
    n=len(w['square'])
    # A drive refusal can occur after a partial period. Keep completed
    # time slices only and explicitly report any missing episode.
    samples={k:v[:3*n]for k,v in log.items()}
    return out,samples,check_history(samples,w['square'],w['peak'])


def demo():
    programs,_=library()
    with j.extended():
        for m in ('H','M83','D63'):
            for name in ('G','S','I'):
                z=p.Load(stage=name,velocity=24.,motor=m,clean=m=='H',plateau=.020,factor_L=.55)
                x=p.configuration(programs[-1],'development',9700,z)
                _,input_data=p.command(z)
                block,log,terms=measure(programs,x,z,input_data)
                print(m,name,terms,round(max(block['peak']),3),round(max(log['rising'].ravel()),3),flush=True)


if __name__=='__main__':demo()
