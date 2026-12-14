"""External desaturation network driven by a transient at the MOSFET.

This is one-way coupling. The measured drain waveform is a source.
The original current path sees no loading from a few pF here. The return
of the diode circuit follows the assumed transistor source in this model.
"""
from dataclasses import dataclass,replace
from pathlib import Path
import argparse
import math
import numpy as np

from winding_spice import run_spice
from edge_measure import edges
from edge_sweep import write,records,reuse
from drive_cases import series,fitted
from edge_deck import WORK,model,build,run
from metal import FOLDER,LEGS,digest
from buck import number

ROOT=FOLDER/'desaturation'


@dataclass(frozen=True)
class Detector:
    external:float=22.
    zener:float=48.
    sense:float=1.
    bat:float=6.
    wiring:float=6.
    current:float=.50  # mA
    extra:float=0.     # extra current into the pin (mA)
    threshold:float=9.15
    charge_start:float=200.
    discharge:float=400.  # 6 V / 15 mA
    series:float=1000.
    negative:float=1.e-7
    transit:float=25.
    negative_r:float=1.4
    zvolts:float=11.90
    initial:float=0.
    assist:float=0.     # ohms from OUTH to drain diode anode. Zero omits the path.
    high:float=15.275  # OUTH for step tests
    remote:str=''  # N = negative and Z = positive at diode side of Riso

    @property
    def pf(self):
        return self.external+self.zener+self.bat+self.wiring-self.far

    @property
    def far(self):
        return (self.bat if 'N' in self.remote else 0.)+(self.zener if 'Z' in self.remote else 0.)

    @property
    def ma(self):
        return self.current+self.extra

    def flat(self):
        # The sense diode junction terminates on a stationary drain.
        # The 1k resistor adds an initial lag to this load. Ignore that
        # small lag in the independent integration (1 pF * 1 kΩ = 1 ns).
        v=self.threshold-self.initial
        return self.charge_start+(self.pf+self.far+self.sense)*v/self.ma if self.ma>0 else math.inf

    def split(self):
        # Average voltage ramps at I/(C1+C2). The fast difference
        # settles to I*R*C2/(C1+C2). Relative to a single capacitor the
        # local node crosses earlier by R*C2²/(C1+C2) in that limit.
        b=self.far+self.sense
        c=self.pf+b
        delay=.001*self.series*b**2/c
        tau=.001*self.series*b*self.pf/c
        dt=self.flat()-self.charge_start
        if dt-delay>20.*tau or not tau:
            return self.flat()-delay
        from scipy.optimize import brentq
        return self.charge_start+brentq(lambda x:x-delay*math.expm1(-x/tau)-dt,0.,dt)

    def reserve(self,time_ns):
        # Ignore external delay and credit no filter time.
        return max(0.,time_ns-self.charge_start)*self.ma/(self.threshold-self.initial)

    def cards(self,start,fall,drain0):
        assert self.external>0. and self.pf>0 and min(self.series,self.discharge,self.negative)>0.
        # Treat injected leakage as present during charging only. BAT54H
        # uses the pulse-voltage envelope near 0.1, 1 and 10 mA at 25 C.
        # The zener model is a positive overvoltage guard, not a precision
        # representation near its knee. Sense diode forward drop and transit
        # are estimates. Vary each junction charge explicitly.
        t=start+self.charge_start
        assert self.remote in ('','N','Z','NZ')
        n='sense' if 'N' in self.remote else 'des'
        z='sense' if 'Z' in self.remote else 'des'
        out=[f'Cblank des 0 {self.pf}p ic={self.initial}',
             f'Riso des sense {self.series}',
             f'Vsink 0 neg 0',
             f'Dneg neg {n} clamp',
             f'.model clamp D(is={self.negative} n=1.343 rs={self.negative_r} tnom=27)',
             f'Dzener 0 {z} positive',
             f'.model positive D(is=1e-14 n=1.5 rs=15 bv={self.zvolts} ibv=.001 tnom=27)',
             'Vtest sense da 0',
             'Dsense da drain fast',
             f'.model fast D(is=3.e-10 n=1.70 rs=1.0 tt={self.transit}n tnom=27)',
             f'Csense sense drain {max(.000001,self.sense)}p ic={self.initial-drain0:.11g}',
             f'Bcharge 0 des i={self.ma}m*v(active)',
             f'Breset des 0 i=(1-v(active))*v(des)/{self.discharge}']
        if self.far:
            out.append(f'Cfar sense 0 {self.far}p ic={self.initial}')
        # No reverse-injection current before or after the active interval.
        if t==0.:
            out.append('Vactive active 0 1')
        elif fall<=t:
            out.append('Vactive active 0 0')
        else:
            out.append(f'Vactive active 0 PWL(0 0 {t-.01}n 0 {t+.01}n 1 {fall-.01}n 1 {fall+.01}n 0)')
        return out


def check_parts():
    c=model()
    load=None
    for leg in LEGS:
        for side in 'HL':
            def item(key):
                return c.parts[leg+'.'+key+side]
            def pins(key,*numbers):
                return [item(key).net(i) for i in numbers]
            d,ref=pins('Q',9,2)
            pin,com=pins('DRV',2,3)
            assert com==ref==item('DRV').net(8)
            assert item('DRV').mpn=='UCC21750DWR'
            a=item('DES').net(2)
            assert len({d,ref,pin,a,item('DRV').net(4)})==5
            assert pins('DS',1,2)==[d,a] and item('DS').mpn=='BAV21WS-E3-08'
            assert pins('BLK',1,2)==[pin,ref] and pins('NEG',1,2)==pins('Z',3,1)==[a,ref]
            assert pins('AUX',1,2)==[item('DRV').net(4),a]
            assert item('DES').net(1)==pin and item('DES').value=='1K'
            assert item('Z').mpn=='BZX84C12LT1G' and item('NEG').mpn=='BAT54H,115'
            assert all(not item(k).dnp for k in ('DRV','DS','NEG','Z','BLK','DES','AUX'))
            actual=(number(item('AUX').value),round(number(item('BLK').value)*1.e12,5))
            assert load is None or actual==load
            load=actual
    assert load==(3900.,330.)
    return load


def corners():
    early=Detector(external=20.90,zener=24.,bat=2.,wiring=2.,sense=.30,
                   current=.57,threshold=8.5,series=990.,transit=0.)
    nominal=Detector()
    late=Detector(external=23.10,zener=130.,bat=10.,wiring=12.,sense=5.,
                  current=.43,threshold=9.8,series=1010.,transit=75.,
                  discharge=600.,extra=-.0021)
    return dict(only=replace(early,zener=0.,bat=0.,wiring=0.,sense=0.),
                early=early,leak=replace(early,extra=.1),
                start=replace(early,extra=.1,initial=1.),
                study=nominal,late=late,hot=replace(late,extra=-.10),
                coupling=replace(early,sense=5.,transit=75.,discharge=600.),
                cold=replace(early,sense=5.,transit=75.,negative=1.e-8))


def drain_trace(t,v,source='Vds drain 0'):
    # Preserve adaptive steps and extrema before the last step. Ngspice limits
    # line length. PWL uses continuation lines rather than external files.
    assert len(t)==len(v) and len(t)>=2
    if np.ptp(v)==0.:
        return [f'{source} {v[0]:.14g}']
    # Hold the last value beyond the analysis stop without an extra
    # break exactly at the boundary. The final interval is tiny.
    rows=[source+' PWL(']
    for k in range(0,len(t)-1,6):
        j=min(k+6,len(t)-1)
        rows.append('+ '+' '.join(f'{x:.15g}n {y:.13g}' for x,y in zip(t[k:j],v[k:j])))
    rows.append(f'+ {t[-1]+.00001:.15g}n {v[-1]:.13g}')
    rows.append('+ )')
    return rows


def auxiliary(case,t,start,fall,drive):
    """Resistor injected at the drain diode anode, behind the isolator."""
    if case.assist==0.:
        assert drive is None
        return []
    assert case.assist>0. and case.remote=='NZ'
    cards=[f'Raux outh sense {case.assist:.12g}']
    source='Vout outh 0'
    if drive is not None:
        return cards+drain_trace(t,drive,source)
    if start>=t[-1]:
        return cards+[source+' 0']
    assert start>0. and fall>start+.1
    return cards+[f'{source} PWL(0 0 {start-.01}n 0 {start+.01}n {case.high} '
                  f'{fall-.01}n {case.high} {fall+.01}n 0)']


def output(p,w,tag):
    # For pulses without the explicit output-pin model, reconstruct the
    # source drive across the external resistor from the recorded port.
    # The disabled high pin follows the gate through its series resistor.
    if p.pin_clips or p.pin_pf or not p.phase:
        raise ValueError('Use measured driver pin')
    u=w['outON'+tag]
    v=(15.275 if tag=='H' else 15.39)*p.bias
    g=w['cmd']**2*(3.-2.*w['cmd']) if tag==p.first else 0.
    return u+p.on*(g/(p.on+2.5*p.drive)+1.e-7)*(v-u)


def analyse(case,t,v,start,fall,path,*,step=.5,method='gear',steady=False,drive=None):
    # Relative reference is the driver command edge. The off-state input
    # remains clamped for the entire trace if start lies beyond the trace.
    end=float(t[-1])
    assert start>=0 and step>0.
    if case.initial:
        # The independent offset test starts at the end of blanking.
        assert steady and case.charge_start==0 and start==0
    # For fault tests the applied drain is constant.
    cards=['Driven DESAT, current in mA and charge in pC',
           *drain_trace(t,v),*case.cards(start,fall,v[0]),*auxiliary(case,t,start,fall,drive),
           f'.options klu method={method} maxord=2 itl4=150 reltol=1e-6 abstol=5e-12 vntol=1e-8',
           f'.tran {step}n {end:.13g}n 0 {step}n'+(' uic' if case.initial else ''),
           '.control','set noaskquit','set wr_singlescale','set numdgt=15','run',
           'wrdata wave.dat v(drain) v(des) v(sense) i(Vtest) i(Vsink) v(active)','quit','.endc','.end','']
    raw=run_spice('\n'.join(cards),path)
    ns,drain,pin,anode,sensor,negative,enabled=raw.T
    ns*=1.e9
    assert abs(ns[-1]-end)<.001
    active=(ns>=start)&(ns<=fall)
    hit=edges(pin,ns,case.threshold)
    peak=pin[active].max() if active.any() else 0.
    above=active&(pin>=case.threshold)
    changes=np.diff(np.r_[0,above.astype(int),0])
    left=np.flatnonzero(changes>0)
    right=np.flatnonzero(changes<0)-1
    width=max(ns[right]-ns[left],default=0.)
    # Before zener conduction the pin equation is charge on the local
    # capacitor. Use all sampled currents except that diode to test it.
    m=ns<=(hit[0] if len(hit) else end)
    assert m.sum()>1
    currents=[case.ma*enabled, -1000.*pin*(1.-enabled)/case.discharge,
              (0. if 'N' in case.remote else 1000.)*negative, 1000.*(anode-pin)/case.series]
    q=sum(np.trapezoid(i[m],ns[m]) for i in currents)
    scale=sum(np.trapezoid(abs(i[m]),ns[m]) for i in currents)
    err=q-case.pf*(pin[m][-1]-pin[0])
    return dict(local_pF=case.pf,series_pF=case.sense,net_mA=case.ma,trip_V=case.threshold,
                maxV=max(pin),minV=min(pin),anodeMaxV=max(anode),anodeMinV=min(anode),activeMaxV=peak,peakSense_mA=1000.*max(0.,max(sensor)),
                peakReverse_mA=-1000.*min(0.,min(sensor)),peakNeg_mA=1000.*max(0.,max(negative)),
                startV=np.interp(start+case.charge_start,ns,pin),finalV=pin[-1],
                crosses_ns=hit[0]-start if len(hit) else -1.,above_ns=width,
                balance_pC=err,balance_pct=abs(err)*100./max(1.,scale),samples=len(ns))


def fault_grid():
    """Historical local-clamp control on current copper. Hold the drain high."""
    check_parts()
    results=[]
    sha=digest()
    for name,case in corners().items():
        for pf in (0.,10.,22.,33.,47.,68.):
            # A no-blank sensitivity keeps the capacitor pad stray.
            # Skip the artificial no-adjunct case without any capacitance.
            if pf==0. and name=='only':
                continue
            p=replace(case,external=case.external*pf/22. if pf else .02)
            init=p.initial!=0.
            guard=p.charge_start if init else 0.
            c=replace(p,charge_start=0.) if init else p
            rise=0. if init else 100.
            end=rise+c.flat()+175.
            save=ROOT/'constant'/f'{name}-{pf}'
            d=analyse(c,[0.,end],[60.3,60.3],rise,end+30.,save,step=1.,steady=True)
            simulated=d['crosses_ns']+guard
            assert d['crosses_ns']>0.
            err=simulated-p.split()
            assert abs(err)<max(.5,p.split()*.001), (p,err)
            assert d['balance_pct']<.05,d
            results.append(dict(PCB=sha,case=name,external_nom_pF=pf,initial_V=c.initial,
                    singleCap_ns=p.flat(),predicted_ns=p.split(),detected_ns=simulated,error_ns=err,
                    to90_ns=simulated+300.,min_for875_pF=p.reserve(875.),**d))
    write(ROOT/'constant.csv',results)
    print('Control only, local clamps and original values')
    print('Threshold ns at 22pF',[(r['case'],round(r['detected_ns'],2))
                                   for r in results if r['external_nom_pF']==22.])
    print('Constant drain',len(results),'max ns and charge %',
          max(abs(r['error_ns']) for r in results),max(r['balance_pct'] for r in results))


def reference(name,p):
    """Use the archived switching samples only with identical source cards."""
    save=WORK/'fit_first'/name
    deck,items,c,r=build(p)
    if reuse(save,p,records(p)) is None:
        raise ValueError('Missing or stale drain waveform for '+name)
    wave=np.loadtxt(save/'wave.dat',ndmin=2)
    values=dict(zip(['t',*items],wave.T,strict=True))
    values['t']*=1.e9
    assert abs(values['t'][-1]-p.stop)<1.e-5
    return values


def swept(command,v,tag,cases,sha,*,alternate=False):
    name,p=command
    active=tag==p.first
    when=(p.start,p.fall) if active else (p.stop+500.,p.stop+1000.)
    for key,c in cases.items():
        if c.initial:
            continue
        path=ROOT/'edges'/name/tag/key
        a=analyse(c,v['t'],v[tag+'v'],*when,path/'base')
        row=dict(PCB=sha,name=name,device=tag,commanded=active,case=key,**a)
        if alternate:
            b=analyse(c,v['t'],v[tag+'v'],*when,path/'half',step=.25,method='trap')
            for k in ['minV','maxV','activeMaxV','above_ns','crosses_ns']:
                row['delta_'+k]=b[k]-a[k]
        yield row


def moving():
    print('Control only, local clamps and original values')
    from drive_cases import first
    check_parts()
    sha=digest()
    records=[]
    for name,p in first():
        if not name.endswith('_full') or 'old' in name:
            continue
        trace=reference(name,p)
        for side in (p.first,p.other):
            for row in swept((name,p),trace,side,corners(),sha,
                             alternate=name in ('p_tall_full','p_weak_full')):
                records.append(row)
            print(name,side,'active' if side==p.first else 'idle',
                  'lowest, highest',round(min(r['minV'] for r in records[-8:]),4),
                  round(max(r['maxV'] for r in records[-8:]),4),flush=True)
        write(ROOT/'moving.csv',records)
    assert len(records)==160
    print('charge balance %',max(r['balance_pct'] for r in records),
          'step differences',max(abs(r.get('delta_maxV',0.)) for r in records),
          max(abs(r.get('delta_minV',0.)) for r in records))
    print('below -0.3 V',sum(r['minV']<-.3 for r in records),
          'above trip 50 ns',sum(r['above_ns']>=50. for r in records))
    assert all(r['balance_pct']<.25 for r in records)
    assert all(max(abs(r.get('delta_'+k,0.)) for k in ['maxV','minV','activeMaxV'])<.02 for r in records)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--edges',action='store_true')
    args=cli.parse_args()
    if args.edges:
        moving()
    else:
        fault_grid()
