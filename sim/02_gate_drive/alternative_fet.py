"""Voltage-class sensitivity only. Reuse the short-circuit rig unchanged."""
import argparse
import csv
import math
from pathlib import Path
from types import SimpleNamespace
import numpy as np

import dual as d
from extracted import read_cases
from short import sensing, simulate


def models():
    yield 'IPB027N10N5',100,d
    # Infineon IPB029N15NM6 rev 2.0 pp 4-5, Tables 4-7.
    # Fit a square law to the plateau at 50 A. This is the gate-charge
    # test current, different from the 100 A diode operating point.
    for name,ciss,coss,crss,rg in [('typ',7600,2300,25,1.04),
                                   ('max_table',9900,3000,38,1.56),
                                   ('low_C_assumed',5700,1725,18.75,1.04)]:
        m=SimpleNamespace(M_CGS=(ciss-crss)*1e-12,HI_CGD=crss*1e-12,
            HI_CDS=(coss-crss)*1e-12,RG_TYP=rg,VTH_TYP=3.5,
            M_KP=2*50/(5.4-3.5)**2,M_IS=100/math.exp(.89/.025852))
        assert np.isclose(m.M_KP*(5.4-m.VTH_TYP)**2/2,50)
        assert np.isclose(m.M_IS*math.exp(.89/.025852),100)
        yield 'IPB029N15NM6_'+name,150,m


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    cli.add_argument('table',type=Path)
    args=cli.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    digest,rows=read_cases([args.table])
    key=max(rows,key=lambda k:rows[k][-1])
    rl=rows[key]
    threshold=sensing()
    with (args.out/'comparison.csv').open('w') as out:
        writer=None
        for label,rating,device in models():
            for delay in (.8e-6,1.4e-6):
                for sink in (.08,.10,.12):
                    settings=(rl,d.V_TRIP,0,2e-6,1e-6,delay,sink)
                    filename=f'{label}_{delay*1e6:g}us_{sink:g}A.cir'
                    coarse=simulate(*settings,.2e-9,threshold,device=device)
                    r=simulate(*settings,.1e-9,threshold,args.out/filename,device=device)
                    dv=abs(coarse['peak_V']-r['peak_V'])
                    di=abs(coarse['peak_A']-r['peak_A'])
                    if dv>.2 or di>.1:
                        raise ArithmeticError((filename,dv,di))
                    r.update(sha256=digest,loop=key[0],model=label,rated_V=rating,
                             L_nH=rl[2],R_mOhm=rl[1],delta_V=dv,delta_A=di)
                    if writer is None:
                        writer=csv.DictWriter(out,fieldnames=list(r))
                        writer.writeheader()
                    writer.writerow(r)
                    out.flush()
                    print(filename,round(r['peak_A'],2),'A',round(r['peak_V'],2),
                          'V',round(r['switch_uJ']),'uJ',flush=True)
    print('HOLD: unqualified models. Check VDS, driver pin stress, SOA and thermal limits independently.')


if __name__=='__main__':
    main()
