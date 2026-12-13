"""Sensitivity to shifts between the current monitor, ADC and returns.

Current and voltage estimates isolate the effects of the plane gradient.
The 3.3 V rail can move as a whole with its ground. Output drops can be
added separately. All nodal voltages are in mV relative to the branch lead.
"""
import argparse
import math
from pathlib import Path
import numpy as np
from metal import Cache,BOARD,FOLDER,LEGS,table
from sheets import Network
from loads import ref,links,loads
from branch import fitted


def probes():
    tags=dict(cur=('IN.CUR',6),zero=('IN.ZL',2),divider=('IN.V3',2),amp=('SENS.AMP',11),
              pull=('LIMIT.FAIL',2),ampLow=('LIMIT.LOW',2),linkLow=('LIMIT.LHR',2),ref=('LIMIT.REF',2),
              drive=('DRV.BOT',2),safe=('SAFE.BOT',2),five=('DC.BOT',2),logic=('DC.FB',2),
              A_adc=('SENSA.ADC',9),B_adc=('SENSB.ADC',9),clock=('CLK.CLK',10),
              A_socket=('SOM.J1',27),B_socket=('SOM.J2',35))
    for leg in LEGS:
        for k,p,n in [('temp','TEMP',2),('drv','DRVL',3),('logic','DRVL',9),('mod','MOD',5)]:
            tags[leg+'_'+k]=(leg+'.'+p,n)
    for d in ['D1','D2']:
        for k,p,n in [('ref','REF',2),('div','C',2),('drive','DRV',3)]:
            tags[d+'_'+k]=(d+'.'+p,n)
    return {name:[ref(*vals)] for name,vals in tags.items()}


def convert(current,link,gcur,gdiv,gadc,vc,va):
    """Ideal INA240A1 + resistive attenuator, unity buffer and ratiometric ADC."""
    sig_i=10.*current+.5*(vc+gcur)
    sig_v=(link+20.*gdiv)/21.
    vref=va-gadc
    assert vref>0.
    estimate_i=(3300.*(sig_i-gadc)/vref-1650.)/10.
    estimate_v=21.*3300.*(sig_v-gadc)/vref
    return estimate_i-current,estimate_v-link


def exercise():
    for shift in [-30.,0.,20.]:
        i,v=convert(-32.,48000.+shift,shift,shift,shift,3300.+shift,3300.+shift)
        assert abs(i)<1.e-9 and abs(v+shift)<1.e-9
    # With the reference terminal and ADC supply both ideal, raising the
    # reading end ground 20 mV and its supply 20 mV loses 2 A and 420 mV.
    i,v=convert(0.,48000.,0.,0.,20.,3300.,3320.)
    assert math.isclose(i,-2.,abs_tol=1.e-9) and math.isclose(v,-420.,abs_tol=1.e-9)


def run(db,h,out):
    exercise()
    probes_by_name=probes()
    model=Network(db.read('GND'),{**links('GND'),**probes_by_name},h,verbose=True)
    mat=model.compile()
    rows=[]
    raw=[]
    for name,amps in loads('GND').items():
        sol=mat.solve(amps)
        sol.summary()
        v=sol.port
        baseline=3300.+v['logic']
        raw.append([name,*v.values()])
        true=-amps.get('branch',0.)
        for axis in 'AB':
            adc=v[axis+'_adc']
            ierr,verr=convert(true,48000.,v['cur'],v['divider'],adc,baseline,baseline)
            # 10.2 kΩ / 20.5 kΩ / 10 kΩ divider. The allowed region
            # corresponds to the two center taps relative to the INA output.
            span=baseline-v['ampLow']
            midpoint=(v['cur']+baseline)*.5
            pair=fitted()
            ihi=(pair.required(baseline-pair.top/(30.5+pair.top)*span,g=v['pull'])-midpoint)*.1
            ilo=(pair.required(v['ampLow']+10./(30.5+pair.top)*span,g=v['pull'])-midpoint)*.1
            row=[name,axis,true,adc,v['cur'],adc-v['cur'],ierr,verr,ilo,ihi]
            rows.append(row)
            print(*row[:2],np.round(row[2:],4),flush=True)
    p=out/'dc'/f'{h:g}'
    table(p/'ground.csv','Case '+' '.join(k+'_mV' for k in v),raw)
    table(p/'offset.csv','Case Axis Actual_A G_adc_mV G_cur_mV Difference_mV Error_A Error_mV TripLow_A TripHigh_A',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=FOLDER)
    p.add_argument('--board',type=Path,default=BOARD)
    p.add_argument('--h',nargs='+',type=float,default=[.14,.07])
    a=p.parse_args()
    c=Cache(a.folder/'metal.zip',a.board)
    for h in a.h:
        run(c,h,a.folder)
