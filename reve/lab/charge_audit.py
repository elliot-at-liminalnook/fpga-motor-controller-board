"""Separate terminal work from charge storage when opposite edges carry unequal current."""
from dataclasses import replace
from functools import lru_cache
import argparse
import csv
import gzip
import numpy as np
from scipy.special import roots_legendre
from revc import edge_dc as dc,pack_edges as pe
from . import flux_loss as f
from .flux_loss import T,line,check
from .records import receipt

INPUTS=[*f.INPUTS,f.__file__,dc.__file__,__file__]
GRID=f.GRID
CHANNELS=('upper','lower')


@lru_cache(maxsize=None)
def nodes(n):
    x,w=roots_legendre(n)
    return .5*(x+1.),.5*w


def stored(model,gate,drain,source,n):
    # The three behavioral capacitances in the checked model are
    # two-terminal charges. Integrate V dQ, including the fixed element
    # on the same terminals exactly once, along a straight line in V.
    g,d=float(gate-source),float(drain-source)
    channels=('cgs','cgd','csd')
    u=np.array([g,g-d,-d])
    constant=np.array([model.passives[k] for k in channels])
    def charge(gain):
        s=model.values(float(gain*g),float(gain*d))
        return np.array([s['g'+k] for k in channels])
    q=charge(1.)
    x,w=nodes(n)
    total=.5*constant*u*u+u*(q-w@np.stack([charge(j) for j in x]))
    check(np.min(total)>-1.e-19,'unexpected storage')
    return 1.e6*sum(total)


def integration(current,n):
    task=pe.mode(42.).task(current)
    model=dc.drv.device(task.temp)
    ends={}
    for index,up in enumerate([True,False]):
        x,_,error=dc.solve(replace(task,up=up))
        ends[index]=[stored(model,x['i'+k+'g'],x['i'+k+'d'],x['i'+k+'s'],n) for k in 'hl']
    return np.array(ends[1])-np.array(ends[0])


def correction(row):
    current=float(row['current'])
    a=integration(current,36)
    b=integration(current,80)
    result=dict(A=current,delta_uJ=b.sum(),mesh_uJ=np.max(abs(a-b)))
    # Subtract the increase in stored electrostatic energy on turn-on.
    # The reciprocal change on the same-current falling edge cancels it.
    for j,name in enumerate(CHANNELS):
        delta=b[j]
        result[name+'_uJ']=delta
        result['rise_'+name]=float(row['rise_'+name+'_uJ'])-delta
        result['fall_'+name]=float(row['fall_'+name+'_uJ'])+delta
    return result


def pairs(sample):
    for k in ('upper_uJ','lower_uJ','delta_uJ'):
        values=np.array([a[k] for a in sample])
        amps=np.array([a['A'] for a in sample])
        # For a pair of currents the terminal-work excess is D(ir)-D(if).
        # This limits the size of the omitted storage correction when
        # evaluating D with a monotone interpolant, not the circuit error.
        dv=abs(values[:,None]-values)
        da=abs(amps[:,None]-amps)
        ratio=max(abs(np.diff(values)/np.diff(amps)))
        for span in (1.,5.,10.,20.,40.,80.,144.):
            grid=np.max(np.where(da<=span,dv,0.))
            yield dict(part=k,spread_A=span,grid_W=grid*1.e-6/T,
                       piecewise_limit_W=min(np.ptp(values),span*ratio)*1.e-6/T,
                       monotone_limit_W=np.ptp(values)*1.e-6/T)


def predictions(records):
    table=f.Map()
    for row in records:
        if row['solver']!='ngspice' or float(row['step_ps'])!=50.:continue
        i=float(row['current'])
        if i in line.GRID:continue
        out=dict(A=i)
        for side in ('rise','fall','hi','lo'):
            x=table.at(side,np.array([i]))
            diffs=[float(y[0])-float(row[k]) for k,y in x.items()]
            out[side+'_sum']=sum(diffs)
            out[side+'_max']=max(map(abs,diffs))
        yield out


def run(record=False):
    with gzip.open(GRID,'rt') as src: cases=list(csv.DictReader(src))
    values=[correction(x) for x in f.grid()]
    checks=list(predictions(cases))
    bounds=list(pairs(values))
    files=line.cc.write('storage',[('levels',values,False),('bounds',bounds,False),
                                   ('omitted',checks,False)],record)
    receipt('storage',INPUTS,dict(samples=len(values),checks=len(checks),
           largest_step=max(v['mesh_uJ'] for v in values)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
