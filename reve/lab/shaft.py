"""Real voltage and optical pulse data from Grzybowski and Baratieri (2019).

Zenodo 3235668, CC BY 4.0. Read only. Derive timing, cycle counts, and
normalized moments. Never promote a loaded generator to a motor calibration.
"""
import argparse
from hashlib import file_digest
import json
import numpy as np

from .records import EVIDENCE,receipt,compare,check,csv_text
from . import sources
from ..controller import identify,coast

INPUTS=[__file__,coast.__file__,identify.__file__,sources.__file__,
        EVIDENCE/'shaft-sources.json','reve/reference/shaft.tsv']
PATH=sources.CACHED


def verified(meta,local,published):
    file=PATH/(local+'.txt')
    with file.open('rb') as f:
        digest=file_digest(f,'md5').hexdigest()
    check(meta[published]['size']==file.stat().st_size and
          meta[published]['checksum']=='md5:'+digest,'published inventory')
    return file


def recover(frame,raw):
    spacing=(raw[-1,0]-raw[0,0])/(len(raw)-1)
    # Infer the displayed record interval to a tenth of a microsecond.
    step=round(spacing,7)
    check(step>0 and np.all(np.diff(raw[:,0])>0) and len(raw)==125000 and
          np.max(abs((raw[:,0]-raw[0,0])-step*np.arange(len(raw))))<=5.1e-7,
          'raw time scale')
    stride=round((len(raw)-1)/(len(frame)-1))
    loc=np.arange(0,len(raw),stride)
    if loc[-1]!=len(raw)-1:loc=np.r_[loc,len(raw)-1]
    check(len(frame)==len(loc),'decimation count')
    residual=np.max(abs(raw[loc][:,[0,1,3,5,7]]-frame[:,:5]),axis=0)
    check(residual[0]<=5.1e-6 and max(residual[1:])<=5.e-6,'scope-to-summary error')
    return step,stride,loc,float(residual[0]),float(max(residual[1:]))


def marks(axis,level=.055):
    pulses=np.flatnonzero(np.convolve(axis>level,np.ones(5),'same')>=4)
    groups=np.split(pulses,np.flatnonzero(np.diff(pulses)>4)+1)
    centers=np.asarray([int(round(q.mean())) for q in groups if len(q)>=4])
    check(len(centers)>1 and np.min(np.diff(centers))>250,'optical marks')
    return centers


def analyse(frame,dt,reference,file_id):
    events=marks(frame[:,4],reference)
    out=[]
    for turn,(a,b) in enumerate(zip(events,events[1:])):
        volts=frame[a:b+1,1:4]
        currents=frame[a:b+1,5:8]
        # Only one optical reference per turn is available. Assign a linear
        # interpolant *within* each revolution. Angular error is not scored.
        x=np.arange(b-a+1)*coast.TAU/(b-a)
        # Use just the angle-domain frequency and moment routines. The
        # published data have no quiet reference, verified direction or
        # measured within-turn angle, so no calibration Turn is admissible.
        # Direct complex projection of the *three* phase voltage readings.
        flow=(volts@np.exp(1j*np.arange(3)*coast.TAU/3.))*dt/coast.TAU
        flow[[0,-1]]*=.5
        r=coast.Trace(len(x),1,x,np.full_like(x,coast.TAU/(dt*(b-a))),
                      flow,np.nan,np.nan,1.,1)
        z=coast.spectrum(r)
        alternatives=np.r_[-32:0,1:33]
        main=int(alternatives[np.argmax(abs(z[alternatives]))])
        c=coast.simple(r,main)
        # Independent cycle count from increasing zero crossings of a
        # filtered lead voltage. Use both hysteresis sides to suppress noise.
        y=volts[:,0]-volts[:,1]
        pad=7
        smoothed=np.convolve(np.pad(y[:-1],pad,mode='wrap'),np.ones(2*pad+1)/(2*pad+1),'valid')
        above=smoothed[abs(smoothed)>.13*np.max(abs(smoothed))]>0
        cycles=int(sum(~np.roll(above,1)&above))
        # A second cross-check directly walks the plane, with no bins or
        # time integrals and no interpolation of the encoder phase.
        a1,b1,c1=volts.T
        vector=(2*a1-b1-c1)+1j*np.sqrt(3)*(b1-c1)
        rotation=np.unwrap(np.angle(vector))
        measured=(rotation[-1]-rotation[0])/coast.TAU
        out.append(dict(file=file_id,rev=turn+1,samples=b-a,period_ms=(b-a)*dt*1000.,
                  inferred_rpm=60./((b-a)*dt),frequency=main,crossings=cycles,
                  raw_phase_cycles=float(measured),scaled_moment=float(abs(c)),
                  phase_current_rms=float(np.sqrt(np.mean(currents**2))),
                  verified_count=int(abs(main)==cycles==2 and abs(measured-main)<.1)))
    return out


def run(record=False):
    sources.verify('shaft',local=True)
    release=json.loads((PATH/'escope_record.data').read_text())
    check(release['metadata']['license']['id']=='cc-by-4.0' and
          release['metadata']['doi']=='10.5281/zenodo.3235668','asset ID')
    files={f['key']:f for f in release['files']}
    rows=[]
    stats=[]
    observed=coast.Context('measured',100.,200.,.0001,False,True,False,False)
    try:
        observed.check()
    except identify.Refusal:
        pass
    else:raise ValueError('must not infer a PM calibration on this fixture')
    for n in (1,2,3):
        x=verified(files,'esync'+str(n),f'data000{n}.csv')
        y=verified(files,'escope'+str(n),f'T000{n}A.txt')
        data=np.loadtxt(x,delimiter=',')
        raw=np.loadtxt(y,skiprows=1)
        check(raw.shape==(125000,11) and data.shape[1]==9,'column count')
        interval,stride,_,time_error,volts_error=recover(data,raw)
        t=interval*stride
        cycles=analyse(data,t,.055,n)
        low=analyse(data,t,.045,n)
        high=analyse(data,t,.065,n)
        key=lambda a:[(r['frequency'],r['crossings']) for r in a]
        row=dict(file=n,rows=len(data),scope_us=interval*1.e6,every=stride,
             dt_us=t*1.e6,rate_Hz=1./t,summary_time_us=time_error*1.e6,largest_difference=volts_error,
             bias_if_10k_pct=100*(.0001/t-1.),turns=len(cycles),low_turns=len(low),high_turns=len(high),
             stable=int(key(cycles)==key(low)==key(high)),correct=sum(q['verified_count'] for q in cycles),
             min_rpm=min(q['inferred_rpm'] for q in cycles),max_rpm=max(q['inferred_rpm'] for q in cycles),
             moment_median=float(np.median([q['scaled_moment'] for q in cycles])),
             phase_current_rms=float(np.sqrt(np.mean(data[:,5:8]**2))))
        print(row)
        stats.append(row)
        rows+=cycles
    paths=[]
    for name,data in [('shaft-turns',rows),('shaft-summary',stats)]:
        path=EVIDENCE/(name+'.csv')
        compare(path,csv_text(data),record)
        paths.append(path)
    receipt('shaft',INPUTS,dict(license='CC BY 4.0',turns=len(rows),generator_permitted=False,
            doi='10.5281/zenodo.3235668',reference='Grzybowski and Baratieri, 2019',
            eligible_physical_calibrations=0),record,paths)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
