"""Compare two vendor impedance descriptions against the simple current-sharing case."""
import argparse
import io
import math
from zipfile import ZipFile

import numpy as np

from . import sharing, reservoir, bus_pulses as bp, link_filter as lf
from .held import HERE, ROOT, EVIDENCE, need, digest, data_hash, canonical
from .baseline import rounded, save, tab

# The V part page links to P data. These inputs are only a sensitivity test.
PART = 'EEHZS1J151P'
ZIP = ROOT/'docs/datasheets/revc'/(PART+'.zip')
EXPECTED='baa45d29e64fe471a6d78fc06e5d6ada7f8e505c409d1bca6d09479abb325374'
DATA={'_series.s2p':'31d6d949098ce1c375ace88faf7361c9a3a62237174915759ac82188ab9ec168',
      '.lib':'7d2983a6dc24a2ba3dbcfc9f3ce85dce5dfd841b9337a588398056100c7d0184'}

# Additional mounting path, mOhm / nH. Capacitor impedance includes internal lead effects.
LEADS={'equal':((.5,1.),(.5,1.)), 'unequal R':((.5,1.),(3.,1.)),
       'unequal L':((.5,1.),(.5,16.)), 'unequal both':((.5,1.),(3.,16.)),
       'balanced long':((3.,16.),(3.,16.))}
BYPASS={'none':None,'small':(1.,1.5,1.),'medium':(4.7,1.5,1.),
        'large':(22.,1.5,1.),'lossy':(4.7,30.,1.)}


def read_model(archive=ZIP):
    need(digest(archive)==EXPECTED,'Obtain pinned Panasonic public model locally. See SHARING.md.')
    files={}
    with ZipFile(archive) as z:
        for suffix,check in DATA.items():
            raw=z.read(f'{PART}/{PART}{suffix}')
            need(data_hash(raw)==check,'Changed input member')
            files[suffix]=raw.decode('ascii')
    return files


def terminal(source):
    """Solve only the data rows of a two-terminal, passive RLC netlist."""
    lines=[l.split() for l in source.splitlines() if l.strip() and not l.startswith(('*','.'))]
    values=[]
    for name,left,right,value in lines:
        p,q=int(left),int(right)
        need(name[0] in 'RCL' and 1<=p<=13 and 1<=q<=13 and p!=q and float(value)>0.,
             'Expected passive element')
        values.append((name[0],p,q,float(value)))
    # Excite terminal 1 with 1 A, reference terminal 2. The terminal
    # voltage then gives the complete impedance in ohms.
    nodes=sorted({k for _,p,q,_ in values for k in (p,q)}-{2})
    need(nodes and nodes[0]==1,'Missing test port')
    def measured(f):
        w=2j*np.pi*np.asarray(f)
        matrix=np.zeros((len(w),len(nodes),len(nodes)),complex)
        for k,p,q,v in values:
            branch={'R':1./v,'C':w*v,'L':1./(w*v)}[k]
            for a,b in ((p,q),(q,p)):
                if a==2:continue
                i=nodes.index(a)
                matrix[:,i,i]+=branch
                if b!=2:
                    matrix[:,i,nodes.index(b)]-=branch
        inj=np.zeros((len(w),len(nodes),1))
        inj[:,0,0]=1.
        out=np.linalg.solve(matrix,inj)[:,0,0]
        need(np.all(out.real>0),'Invalid fitted resistance')
        return out
    return measured


def series(source):
    """Convert matched series two-port S-parameters back to impedance."""
    need('# Hz S RI R 50' in source,'Port normalization')
    f,*cols=np.loadtxt(io.StringIO(source),comments=('!','#')).T
    need(len(cols)==8 and np.all(np.diff(f)>0.) and np.min(f)>0.,'Frequency data')
    s11,s21,s12,s22=[cols[i]+1j*cols[i+1] for i in range(0,8,2)]
    need(np.max(abs(s21-s12)+abs(s11-s22)+abs(1.-s11-s21))<1.e-9,'Not a simple series part')
    z=100.*s11/s21
    need(min(z.real)>0 and min(abs(s21))>0.,'Input data')
    def measured(grid):
        need(np.min(grid)>=f[0] and np.max(grid)<=f[-1],'Measured frequency range')
        return np.interp(np.log(grid),np.log(f),z)
    return f,z,measured


def paths(spec, z, leads, line, bypass, n, last, ramp_ns):
    """Account separately for lead heat and heat within each capacitor."""
    need(len(z)==len(spec.f) and 0<last<=len(z) and n>=2,'Spectrum')
    f=spec.f[:last]
    # Convolution by a boxcar replaces instantaneous transitions by ramps
    # and preserves charge, including where the ramps overlap.
    need(ramp_ns>=0.,'Input ramp')
    density=spec.density[:last]*np.sinc(f*ramp_ns*1.e-9)**2
    w=2j*np.pi*f
    links=[r*1.e-3+w*l*1.e-9 for r,l in leads]
    first=z[:last]+links[0]
    rest=z[:last]+links[1]
    feeder=line[1]*1.e-3+w*line[0]*1.e-9
    if bypass:
        c,r,l=bypass
        need(min(c,r,l)>0.,'Passive branch')
        bypass_y=1./(r*.001+w*l*1.e-9+1./(w*c*1.e-6))
    else:
        bypass_y=0.*w
    zin=1./(1./feeder+1./first+(n-1)/rest+bypass_y)
    a,b,y,h=zin/first,zin/rest,zin*bypass_y,zin/feeder
    need(max(abs(a+(n-1)*b+y+h-1.))<1.e-10,'Currents')
    def power(k):return np.abs(k)**2*density
    def rms(k):return math.sqrt(float(np.sum(power(k))))
    def refer(k):return math.sqrt(sharing.equivalent(f,power(k),reservoir.CANS['ZS']))
    first_w=float(np.dot(power(a),z[:last].real))
    rest_w=float(np.dot(power(b),z[:last].real))
    loss=float(np.dot(zin.real,density))
    lead_w=float(np.dot(links[0].real,power(a))+(n-1)*np.dot(links[1].real,power(b)))
    bypass_w=rms(y)**2*bypass[1]*.001 if bypass else 0.
    cable_w=feeder[0].real*rms(h)**2
    need(abs(loss-first_w-(n-1)*rest_w-lead_w-bypass_w-cable_w)<1.e-9,'Network heat')
    x=max(refer(a),refer(b))
    rating=reservoir.CANS['ZS'].rating
    status='borderline' if abs(x-rating)<=.003 else ('over' if x>rating else 'inside')
    return dict(unit_equiv_A=x,over=int(x>rating),screen=status,first_A=rms(a),
                each_peer_A=rms(b),can_bank_A=rms(a+(n-1)*b),bypass_A=rms(y),
                feed_A=rms(h),band_mVrms=1000.*rms(zin),bank_W=first_w+(n-1)*rest_w,
                hottest_can_W=max(first_w,rest_w),bypass_W=bypass_w,
                mounting_W=lead_w,feed_W=cable_w,ac_W=loss,
                highest_bank_gain=max(abs(a+(n-1)*b)),at_Hz=f[np.argmax(abs(a+(n-1)*b))])


def evaluate(models):
    for voltage in (22.04,23.2,33.6):
        point=bp.job('H',8,voltage,'continuous',1)
        s=lf.Spectrum(point,n=720,last=4096)
        for model,estimate in models.items():
            z=estimate(s.f)
            for case,paths_in in LEADS.items():
                for k,cable in sharing.WIRES.items():
                    for key,bypass in BYPASS.items():
                        for n,rise in ((5,0.),(6,0.),(5,5.),(6,5.),(5,20.),(6,20.)):
                            vals=paths(s,z,paths_in,cable,bypass,n,len(s.f),rise)
                            coarse=paths(s,z,paths_in,cable,bypass,n,len(s.f)//2,rise)
                            yield rounded(dict(model=model,voltage=voltage,layout=case,wire=k,
                                  bypass=key,cans=n,ramp_ns=rise,**vals,
                                  mesh_mV=abs(vals['band_mVrms']-coarse['band_mVrms']),
                                  mesh_A=abs(vals['unit_equiv_A']-coarse['unit_equiv_A']),
                                  omitted_input_A2=s.tail))


def verify(record=False):
    archive=read_model()
    grid,z,table=series(archive['_series.s2p'])
    fitted=terminal(archive['.lib'])
    need(len(grid)==401 and grid[0]==100. and grid[-1]==1.e9,'Frequency coverage')
    fit=fitted(grid)
    rel=abs(fit-z)/abs(z)
    samples=[]
    for f in (60000.,100000.,120000.,240000.,600000.,1.e6,10.e6,100.e6):
        a,b=[m(np.array([f]))[0] for m in (fitted,table)]
        samples.append(rounded(dict(frequency_Hz=f,fit_R_mOhm=a.real*1000.,fit_X_mOhm=a.imag*1000.,
            data_R_mOhm=b.real*1000.,data_X_mOhm=b.imag*1000.,delta_percent=100.*abs(a-b)/abs(b))))
    rows=list(evaluate({'impedance':table,'network':fitted}))
    need(len(rows)==3600,'Comparison set')
    second={tuple(r[k] for k in ('voltage','layout','wire','bypass','cans','ramp_ns')):r
            for r in rows if r['model']=='network'}
    joined=[(r,second[tuple(r[k] for k in ('voltage','layout','wire','bypass','cans','ramp_ns'))])
            for r in rows if r['model']=='impedance']
    need(len(joined)==len(second)==1800,'Pair comparison')
    error=max(abs(x['unit_equiv_A']-y['unit_equiv_A']) for x,y in joined)
    changed=sum(x['over']!=y['over'] for x,y in joined)
    need(error+max(r['mesh_A'] for r in rows)<.003,'Revisit comparison resolution')
    doc=dict(files={k:digest(HERE/k) for k in ('can_model.py','sharing.py','bus_pulses.py',
                  'link_filter.py','reservoir.py','reference/capacitors.csv')},
             max_delta_A=error,classification_changes=changed,
             vendor='Copyright (C) Panasonic Industry',model=PART,archive=EXPECTED,source=DATA,
             leads=LEADS,wire=sharing.WIRES,bypass=BYPASS,numpy=np.__version__,
             tables=[data_hash(tab(t).encode()) for t in (rows,samples)],
             largest_relative=float(np.max(rel)),at_Hz=float(grid[np.argmax(rel)]),
             worst_60k_to_1MHz=float(np.max(rel[(grid>=60000)&(grid<=1.e6)])))
    save(EVIDENCE/'can-model.csv',tab(rows),record)
    save(EVIDENCE/'can-curve.csv',tab(samples),record)
    save(EVIDENCE/'can-model.json',canonical(doc),record)
    print(len(rows),'cases,',sum(x['over'] for x in rows),'flags. Maximum impedance delta 60 kHz to 1 MHz',
          doc['worst_60k_to_1MHz'])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
