"""Resolve frequency and current sharing across every B40910 capacitor.

The 100 kHz maker point is a comparator, never a low-frequency rating.
The ageing cases explore independent extremes. All tests are simulations.
"""
from dataclasses import asdict,replace
from pathlib import Path
import numpy as np

from bank_cycle import Scenario, N, CAPS, evolve, OUT, model
from bank_ripple import observe,cycle,CAN,CURRENT,settings
from inventory import digest,BOARD,table,write,rows


def components(y,dt_us):
    """One-sided FFT in amperes RMS squared. Preserve DC and Nyquist."""
    if len(y)<4 or dt_us<=0. or y.ndim!=2 or not np.isfinite(y).all():
        raise ValueError('Bad spectrum input')
    n=len(y)
    bins=np.fft.rfftfreq(n,d=dt_us*1.e-6)
    power=abs(np.fft.rfft(y,axis=0)/n)**2
    power[1:(n+1)//2]*=2.
    np.testing.assert_allclose(power.sum(axis=0),np.mean(y**2,axis=0),rtol=1.e-11,atol=1.e-13)
    np.testing.assert_allclose(power[1:].sum(axis=0),np.var(y,axis=0),rtol=1.e-11,atol=1.e-13)
    return bins,power


def bands(f,p):
    if f[0]!=0 or np.any(np.diff(f)<=0.) or np.any(p<0.):
        raise ValueError('Invalid frequency or RMS power')
    b=[(f>0)&(f<1.e4),(f>=1.e4)&(f<1.e5),f>=1.e5]
    q=np.array([p[v].sum(axis=0) for v in b])
    np.testing.assert_allclose(q.sum(axis=0),p[1:].sum(axis=0))
    return q


def study(config,amps,dt=.1):
    power,states,logic,drive=evolve(config,.07,dt,amps,6000.)
    i,u,loss=observe(power,states,drive)
    switched=(np.column_stack([drive,drive])&np.array([1,2]))>0
    branch=states[:,N:N+2]
    np.testing.assert_allclose(i.sum(axis=1)+(switched*branch).sum(axis=1),amps,rtol=0.,atol=2.e-9)
    window,events=cycle(drive)
    y=i[window]
    cap,esr=config.caps()
    freq,density=components(y,dt)
    groups=bands(freq,density)
    out=[]
    for ix,k in enumerate(CAPS):
        v=groups[:,ix]
        mag=v.sum()
        # Compare with I_R² at the specified frequency. If f<10 kHz has
        # resistance alpha times R_100k and higher bins R_100k, how large
        # may alpha be before the two normalized losses are equal?
        ratio=(CURRENT**2-v[1:].sum())/v[0] if v[0]>1.e-10 else None
        meaningful=mag>1.e-4 and events>0
        p=model().parts[k]
        if p.mpn!=CAN:
            raise ValueError('Different series at '+p.ref)
        out.append(dict(label=config.label,regen_A=amps,dt_us=dt,ref=p.ref,mpn=p.mpn,port=k,
             capacitance_uF=cap[ix],esr_mOhm=esr[ix]*1.e3,cycles=events,window_us=len(y)*dt,
             branch_max_V=loss[:,0].max(),terminal_max_V=u[:,ix].max(),dc_A=y[:,ix].mean(),
             peak_A=np.max(abs(i[:,ix])),rms_A=np.sqrt(np.mean(y[:,ix]**2)),ac_A=np.sqrt(mag),
             dominant_Hz=freq[1+np.argmax(density[1:,ix])] if meaningful else None,
             below10k_A=np.sqrt(v[0]),from10k_to100k_A=np.sqrt(v[1]),at_or_above100k_A=np.sqrt(v[2]),
             below10k_share=v[0]/mag if meaningful else None,ratio_10k_break_even=ratio if meaningful else None,
             model_esr_W=mag*esr[ix],ac_above_100k_point=bool(mag>CURRENT**2)))
    return out


def lifetime():
    # Useful-life comparison envelope in B40910 p3 and p9. A 30% loss
    # from 80 µF gives 56 µF. Do not assert frequency-independent ESR.
    worst=Scenario(label='aged_matched',cap_uF=56.,esr=.044)
    spread=replace(worst,label='mixed_life',corner='D1.CL',corner_cap=120.,corner_esr=.022)
    near=replace(spread,label='mixed_life_low',corner_esr=.011)
    hard=replace(near,label='mixed_life_fast',loop_uH=.5,load=.81)
    return [(c,[30.,90.]) for c in (worst,spread,near,hard)]


def run(folder):
    original={(r['label'],float(r['regen_A']),r['ref']):float(r['ac_A']) for r in rows(folder/'bank-parts.csv')}
    emitted=[]
    bound={}
    seen=set()
    refinement=[]
    inputs=[folder/'bank-parts.csv',folder/'bank-study.json',Path(__file__)]
    inputs.extend(Path(__file__).with_name(name+'.py') for name in ('bank_ripple','bank_cycle','bank_ports'))
    inputs.extend(folder/f'bank-{k}-0.07.json' for k in ('LINK','GND'))
    start={p.name:digest(p) for p in inputs}
    board=digest(BOARD)
    for scenario,levels in settings()+lifetime():
        bound[scenario.label]=asdict(scenario)
        for amps in levels:
            active=study(scenario,amps)
            emitted.extend(active)
            top=max(active,key=lambda r:r['ac_A'])
            print(scenario.label,amps,top['ref'],'AC peak site A',round(top['ac_A'],5),
                  'dominant Hz',top['dominant_Hz'],flush=True)
            for r in active:
                key=(scenario.label,amps,r['ref'])
                if key in original:
                    np.testing.assert_allclose(r['ac_A'],original[key],atol=1.e-8,rtol=1.e-9)
                    seen.add(key)
                elif not scenario.label.startswith(('aged','mixed_life')):
                    raise ValueError('Unmatched base spectrum '+str(key))
            if scenario.label in ('base','stacked','mixed_life_fast','mixed_life') and amps in (30.,90.):
                fine=study(scenario,amps,.05)
                record=dict(label=scenario.label,regen_A=amps)
                for field in ['ac_A','below10k_A','from10k_to100k_A','at_or_above100k_A','branch_max_V']:
                    record[field]=max(abs(a[field]-b[field]) for a,b in zip(active,fine,strict=True))
                refinement.append(record)
    if original.keys()!=seen or {p.name:digest(p) for p in inputs}!=start or board!=digest(BOARD):
        raise ValueError('Unreconciled base waveform or changed inputs')
    paths={'bank-spectrum.csv':emitted,'bank-spectrum-refine.csv':refinement}
    for file,items in paths.items():
        table(folder/file,items)
    checks={k:max(r[k] for r in refinement) for k in refinement[0] if k not in ('label','regen_A')}
    # A bin near 10 kHz can cross the reporting boundary. Keep bin
    # movement separate from the comparison of total RMS and peak voltage.
    if max(checks['ac_A'],checks['branch_max_V'])>.010:
        raise ValueError('Check additional time refinement')
    write(folder/'bank-spectrum.json',dict(board_sha256=board,runs=len(emitted)//N,members=len(emitted),
         matched=len(seen),configurations=bound,inputs=start,refinement=checks,
         files={k:digest(folder/k) for k in paths}))


if __name__=='__main__':
    run(OUT/'live')
