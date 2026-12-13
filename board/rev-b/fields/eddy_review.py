"""Compare the DC-shaped paths, induced current, local capacitance and geometry.

Frequencies of the AC probe are independent of the bridge switching rate.
"""
import argparse

import numpy as np

from induction import ROOT,read_result,delta,effective,table
from division import response,scenarios,Cache
from loops import LEGS


STUDIES=('eddy','eddy_medium','eddy_fine','eddy_low','eddy_tall')
FREQ=(.25,1.,2.,3.6,5.,10.,20.,22.,25.,40.,80.)
GRID=np.unique(np.r_[np.geomspace(.25,40.,1201),FREQ[:-1]])


def checked(path,leg,sha):
    d=read_result(path,leg,sha)
    ed=d['eddy']
    t=np.array(ed['time_us'])
    m=np.array(ed['mutual'])
    assert t.min()>0. and m.shape==(len(t),len(d['names']))
    # The stored energy is positive for arbitrary winding and eddy currents.
    # Test the Schur complement, including the limit at infinite frequency.
    l=d['L_nH']-m.T@(m/t[:,None])
    assert min(np.linalg.eigvalsh(l))>0.
    assert ed['max_cross_mOhm']<1.e-8
    hist=[v for v in ed['history'] if v[2]==ed['steps']]
    for row in hist:
        f=row[4]
        e=effective(d,f)
        r,l=e['R_mOhm'],e['L_nH']
        np.testing.assert_allclose([r[0,0],l[0,0],l[0,-1],l[-1,-1]],row[6:],rtol=1.e-9,atol=1.e-8)
    return d


def peak(j,names,fmin=2.):
    ix=np.flatnonzero(GRID>=fmin)
    k,c=np.unravel_index(abs(j[ix]).argmax(),j[ix].shape)
    return [GRID[ix[k]],names[c],abs(j[ix[k],c])]


def scan(tag,d,stress):
    ed=d['eddy']
    offset=delta(d,GRID)
    cases=[]
    traces=[]
    checks=[]
    leg=d['leg']
    i=np.searchsorted(GRID,10.)
    params=[('fixed',50.4,dict(induced=False)),('bias',50.4,{}),('high',60.3,{})]
    if stress:
        params+=[x for x in scenarios(leg) if x[0]!='bias']
    sweep=[]
    for label,bus,kwargs in params:
        correction=None if label=='fixed' else offset
        n,z,j=response(d,GRID,bus,offset=correction,**kwargs)
        pf,kf,jf=peak(j,n)
        pg,kg,jg=peak(j,n,.25)
        cases.append([d['PCB'],leg,tag,label,bus,kwargs.get('factor',1.),kwargs.get('esr',1.),
                      kwargs.get('bulk',1.),kwargs.get('bulk_R',22.),z[i].real,z[i].imag/(20*np.pi),
                      n[0],abs(j[i,0]),pf,kf,jf,pg,kg,jg])
        if label.startswith('sweep'):
            sweep.append([z[i].real,z[i].imag/(20*np.pi),abs(j[i,0]),jf,jg])
        if label in ('fixed','bias','high'):
            for ff,u,amps in zip(GRID,z,j):
                q=dict(zip(n,amps))
                traces.append([d['PCB'],leg,tag,label,bus,ff,u.real,u.imag,u.imag/(2*np.pi*ff),*
                               [abs(q[k]) if k in q else '' for k in
                                ('DC0','DC1','DC2','DC3','BK','BK2','DAMP','CBUS','CHF','CL')]])
            print(leg,tag,label,'10 MHz mΩ, nH and A/A',
                  np.round([z[i].real,z[i].imag/(20*np.pi),abs(j[i,0])],5),
                  '2–40 MHz peak',kf,np.round([pf,jf],5),flush=True)
    if sweep:
        print(leg,tag,'range mΩ, nH, share and peaks',np.round([np.min(sweep,axis=0),np.max(sweep,axis=0)],5))
    a=[v for v in ed['history'] if v[2]==ed['steps']]
    for f in FREQ:
        z=effective(d,f)
        l,r=z['L_nH'],z['R_mOhm']
        residual=next((v[5] for v in a if v[4]==f),'')
        for k,key in enumerate(d['names']):
            checks.append([d['PCB'],leg,tag,ed['nodes'],len(ed['time_us']),f,residual,key,
                           d['R_mOhm'][k,k],r[k,k],d['L_nH'][k,k],l[k,k],r[0,k],l[0,k],r[-1,k],l[-1,k]])
    return cases,traces,checks


def comparison(tag,x,y):
    assert x['names']==y['names'] and x['leg']==y['leg']
    for f in FREQ:
        values=[]
        p,q=effective(x,f),effective(y,f)
        for k in ('R_mOhm','L_nH'):
            a,b=p[k],q[k]
            den=np.sqrt(np.outer(b.diagonal(),b.diagonal()))
            values.extend([np.max(abs(a-b)),100*np.max(abs(a-b)/den),100.*(a[0,0]/b[0,0]-1)])
        a,b=[response(d,f,50.4)[1:] for d in (p,q)]
        values.extend([abs(a[0][0].real-b[0][0].real),abs(a[0][0].imag-b[0][0].imag)/(2*np.pi*f),
                       np.max(abs(a[1]-b[1]))])
        if f in (10.,40.):
            print(x['leg'],tag,f,'MHz R and L absolute, normalized and first %, aggregate',np.round(values,5))
        yield [x['PCB'],x['leg'],tag,f,*values]


def main(tags):
    sha=Cache().header['sha256']
    outputs=[[],[],[]]
    diff=[]
    for leg in ['AU','D1']:
        data={}
        for tag in tags:
            d=checked(ROOT/tag,leg,sha)
            data[tag]=d
            for target,rows in zip(outputs,scan(tag,d,tag=='eddy_fine')):
                target.extend(rows)
        for a,b in zip(tags,tags[1:]):
            if a in ('eddy','eddy_medium'):
                diff.extend(comparison(a+'__'+b,data[a],data[b]))
    if 'eddy_fine' in tags:
        a=read_result(ROOT/'eddy_fine','D1',sha)
        b=checked(ROOT/'eddy_extra','D1',sha)
        for target,rows in zip(outputs,scan('eddy_extra',b,False)):
            target.extend(rows)
        diff.extend(comparison('eddy_fine__eddy_extra',a,b))
    table(ROOT/'ac-division.csv','PCB Leg Model Option Bus_V CeramicFactor ESRFactor BulkFactor Bulk_mOhm Real10MHz_mOhm '
          'Imag10MHz_nH First First10MHz_AperA Peak2MHz_MHz Part2MHz Peak2MHz_AperA Peak_MHz Part Peak_AperA',outputs[0])
    table(ROOT/'ac-frequency.csv','PCB Leg Model Option Bus_V MHz Real_mOhm Imag_mOhm Equivalent_nH DC0 DC1 DC2 DC3 BK BK2 DAMP CBUS CHF CL',outputs[1])
    table(ROOT/'ac-loops.csv','PCB Leg Model Nodes Modes MHz WorstResidual Path Fixed_mOhm Own_mOhm Fixed_nH Own_nH '
          'First_mOhm First_nH Off_mOhm Off_nH',outputs[2])
    table(ROOT/'ac-convergence.csv','PCB Leg Models MHz Max_mOhm MaxR_pct FirstR_pct Max_nH MaxL_pct FirstL_pct '
          'Real_mOhm Equivalent_nH Max_AperA',diff)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tags',nargs='+',default=STUDIES)
    main(parser.parse_args().tags)
