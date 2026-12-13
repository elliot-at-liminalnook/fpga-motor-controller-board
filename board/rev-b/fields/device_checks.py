"""Test the 200 V transistor proxy against independent data and ngspice."""
from dataclasses import replace
from pathlib import Path
import hashlib
import subprocess
import tempfile

import numpy as np
from scipy.optimize import brentq

from device import Transistor,capacitance,charge,stored,GD,DS,CGS,lifetime,recovery
from winding_spice import run_spice
from metal import FOLDER,table

ROOT=FOLDER/'device'
SHEET=Path(__file__).resolve().parents[3]/'docs/datasheets/revb/IPT067N20NM6-cn.pdf'
DIGEST='fb019380fe572d78fba2638180e4484419ab31b6e0ee300da66f136fb4597560'


def image_test():
    """Read the log ordinate of each curve on diagram 11."""
    from PIL import Image
    assert hashlib.sha256(SHEET.read_bytes()).hexdigest()==DIGEST
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'i'
        subprocess.run(['pdfimages','-f','8','-l','8','-png',str(SHEET),str(path)],check=True)
        with Image.open(str(path)+'-002.png') as im:
            a=np.asarray(im.convert('L'))
    assert a.shape==(463,815)
    rows=[]
    for v in [.6,1.2,1.9,3.,5.,10.,15.,20.,25.,30.,40.,45.,50.,60.,70.,75.,80.,90.,95.,100.,105.,110.,115.,120.,130.,150.,195.]:
        x=round(62+324*v/200)
        y=np.flatnonzero(a[:,x]<72)
        y=y[(y>=52)&(y<383)]
        groups=np.split(y,np.nonzero(np.diff(y)>2)[0]+1)
        assert len(groups)==3 and all(len(g) for g in groups)
        typ=10**((399.-np.array([np.mean(g) for g in groups]))/120.33+1.)/1000.
        bus=(x-62.)*200./324.
        miller=capacitance(GD,bus)
        fit=np.array([CGS+miller,capacitance(DS,bus)+miller,miller])
        rows.append([x,bus,*typ,*fit,*((fit/typ-1.)*100.)])
    bound=np.max(np.abs(np.array(rows)[:,-3:]),axis=0)
    print('Worst graph mismatch, Ciss Coss Crss %',bound)
    assert np.all(bound<[3.,3.,5.])
    table(ROOT/'capacitance.csv','Column VDS_V Ciss_nF Coss_nF Crss_nF FitInput_nF FitOutput_nF FitReverse_nF ErrIn_pct ErrOut_pct ErrReverse_pct',rows)


def run(cards,analysis,vec,path,method='gear'):
    deck=[*cards,f'.options klu method={method} maxord=2 itl4=200 abstol=1e-10 vntol=1e-8 reltol=1e-6',
          analysis,'.control','set noaskquit','set wr_singlescale','set numdgt=15',
          'run','wrdata wave.dat '+vec,'quit','.endc','.end','']
    return run_spice('\n'.join(deck),ROOT/path).T


def transfer():
    ref={
        25.:[(5.,1.3),(5.5,7.5),(6.,20.),(6.5,40.),(7.,65.),(7.5,96.),(8.,126.),(9.,203.),
             (10.,279.),(11.,351.),(12.,414.),(15.,553.)],
        175.:[(4.,1.4),(4.5,3.),(5.,9.),(5.5,20.),(6.,34.6),(6.5,53.),(7.,73.4),(7.5,96.),
              (8.,122.),(9.,171.7),(10.,220.9),(11.,265.9),(12.,301.)]}
    rows=[]
    for temp in (25.,75.,100.,125.,150.,175.):
        d=Transistor(temp=temp)
        v=np.array([10.,15.])
        r=np.array([d.resistance(x,126.) for x in v])*1.e3
        rows.append([temp,d.threshold,d.sat(d.threshold)*1.e6,d.sat(6.6),*r,*d.diode])
        if temp not in ref:
            continue
        for gate,expected in ref[temp]:
            actual=d.sat(gate)
            assert abs(actual-expected)<2.+.04*expected,(gate,expected,actual)
        test=['Transfer at 20 V',*d.functions(),*d.cards('l','dr','gate','0'),'V1 dr 0 20','V2 gate 0 0']
        x,ch,gd,ds=run(test,'.dc V2 0 16 .05','i(Vchl) v(ylg) v(yls)',f'transfer-{int(temp)}')
        np.testing.assert_allclose(ch,d.current(x,20.),rtol=1.e-6,atol=1.e-8)
        np.testing.assert_allclose(gd,charge(GD,20.-x),atol=1.e-7)
        np.testing.assert_allclose(ds,charge(DS,20.),atol=1.e-7)
        print('Power at 60 A, 15 V,',temp,'C',3600*d.resistance(15.,60.),'W')
    table(ROOT/'transfer.csv','Tj_C Threshold_V Ith_uA Plateau_A R10_mOhm R15_mOhm Is_A N Series_ohm',rows)


def output_test():
    # Ramp the common drain from 0 to +100 V. Integrate the
    # displacement current through both branches and calculate energy.
    values=[]
    for step,method,scale in [(.5,'gear',1.),(.2,'gear',1.),(.1,'gear',1.),(.1,'trap',1.),(.1,'gear',100.)]:
        d=Transistor()
        name=f'output-{method}-{step}-{scale}'
        test=['Drain charge and energy',*d.functions(),*d.cards('l','dr','0','0',scale),
              'Vdrain dr 0 PWL(0 0 20n 0 420n 100 440n 100)']
        t,v,ig,ids=run(test,f'.tran {step}n 440n 0 {step}n','v(dr) i(Vqlg) i(Vqls)',name,method)
        q=np.trapezoid(ig+ids,t)*1.e9
        e=np.trapezoid(v*(ig+ids),t)*1.e9
        target=charge(GD,100.)+charge(DS,100.)
        energy=stored(GD,100.)+stored(DS,100.)
        np.testing.assert_allclose([q,e],[target,energy],rtol=.002)
        assert abs(q/226.-1.)<.01
        values.append([name,step,q,target,e,energy])
    table(ROOT/'integrator.csv','Run Step_ns Q_nC Integral_nC E_nJ Integral_nJ',values)
    print('100 V drain nC, nJ',values[-1][2:])


def diode(slope,target,step,method='gear'):
    tau=lifetime(slope,target)
    d=Transistor(transit=tau)
    end=100.+100./slope
    test=['Diode storage, no output capacitor',*d.functions(),
          f'Icmd 0 anode PWL(0 50 100n 50 {end:.12g}n -50)',
          'Vread anode a 0','Dtest a 0 db','Vrev rev 0 -100',
          'Bclamp rev anode I=max(v(rev,anode),0)*100','Ctest anode 0 1p']
    t,v,i=run(test,f'.tran {step}n {end+200.}n 0 {step}n','v(anode) i(Vread)',
              f'storage-{slope}-{target}-{step}-{method}',method)
    t*=1.e9
    assert abs(i[0]-50.)<.01 and abs(i[-1])<.01 and abs(v[-1]+100.5)<.01
    stop=t[np.flatnonzero(v<0)[0]]-100.-50./slope
    expected=(2.*target/slope)**.5
    assert abs(expected+tau*np.expm1(-(50./slope+expected)/tau))<1.e-8
    q=np.trapezoid(np.maximum(-i,0.),t)
    return [tau,expected,stop,q,-i.min()]


def diffuse(slope,target,trr,step,part=.25):
    tau,te,x,lam=recovery(slope,target,trr,part)
    d=Transistor(transit=tau,exchange=te)
    end=100.+100./slope
    test=['Diode storage with tail, no output capacitor',*d.functions(),
          f'Icmd 0 anode PWL(0 50 100n 50 {end:.12g}n -50)',
          *d.diode_cards('a','anode','0'),'Vrev rev 0 -100',
          'Bclamp rev anode I=max(v(rev,anode),0)*100','Ctest anode 0 .2p']
    t,v,i,state=run(test,f'.tran {step}n {end+600.}n 0 {step}n','v(anode) i(Vdioa) v(statea)',
                    f'tail-{slope}-{target}-{step}-{part}')
    t*=1.e9
    assert abs(i[0]-50.)<.01 and abs(i[-1])<.01 and abs(v[-1]+100.5)<.01
    start=100.+50./slope
    j=np.argmin(i)
    q=np.trapezoid(np.maximum(-i,0.),t)
    stop=t[j]-start
    time=t[j+np.flatnonzero(i[j:]>i[j]*part)[0]]-start
    assert abs(state[0]-50.)<.01
    return [tau,te,x,lam,stop,q,-i.min(),time]


def tails():
    rows=[]
    for slope,typ,time in [(.1,63.,56.),(1.,339.,36.)]:
        for part in (.25,.1):
            for factor in (1.,2.):
                q=typ*factor
                tr=time*np.sqrt(factor)
                a,b=[diffuse(slope,q,tr,step,part) for step in (.25,.1)]
                print('Tail A/ns, target nC and ns, tau, T, analytic x, lambda, peak time, nC, A, time',
                      slope,q,tr,part,np.round(b,4))
                assert abs(b[5]/q-1.)<.01 and abs(a[5]-b[5])/q<.005
                assert abs(b[2]-b[4])<.5 and abs(b[-1]-tr)<.5
                rows.append([slope,q,tr,part,*b,abs(a[5]-b[5])])
    table(ROOT/'tail.csv','Slope_A_ns Target_nC Target_ns EndFraction Lifetime_ns Exchange_ns Analytic_ns Decay_ns Peak_ns Sim_nC Peak_A Duration_ns Delta_nC',rows)


def reverse():
    rows=[]
    for slope,typ,time in [(.1,63.,56.),(1.,339.,36.)]:
        for factor in (1.,2.):
            q=typ*factor
            a,b=[diode(slope,q,k) for k in (.2,.1)]
            print('Diode A/ns, target nC, table time ns, model tau, zero time, simulated nC, peak A',
                  slope,q,time if factor==1 else '-',np.round(b,5))
            assert abs(b[3]/q-1.)<.01 and abs(a[3]-b[3])/q<.005
            assert abs(b[1]-b[2])<.4
            rows.append([slope,q,time if factor==1 else '',*b,abs(a[3]-b[3])])
    table(ROOT/'diode.csv','Slope_A_ns Target_nC Table_ns Lifetime_ns Analytic_ns ZeroV_ns Sim_nC Peak_A Delta_nC',rows)


if __name__=='__main__':
    ROOT.mkdir(parents=True,exist_ok=True)
    image_test()
    transfer()
    output_test()
    reverse()
    tails()
