"""Independent lossless LC step screen for interpreting the single-edge peaks."""
import argparse
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from charge_curve import q,V,OSS
from extracted import read_cases


def energy(v,c):
    """Stored energy in nJ. Integrate x*C(x) exactly on each linear segment."""
    assert v>0
    knots=np.r_[V[V<v],v]
    x,y=knots[:-1],knots[1:]
    return np.sum((y-x)*((2*x+y)*np.interp(x,V,c)+(x+2*y)*np.interp(y,V,c))/6.)


def step(bus,L,c,limit):
    def field(x):
        return bus*q(x,c)-energy(x,c)
    peak=brentq(field,bus,5*bus)
    assert abs(field(peak))<1.e-6
    # Inductor current reaches a maximum at the supply voltage.
    current=np.sqrt(2*field(bus)/L)
    return dict(peak_V=peak,charging_A=current,field_at_rating_uJ=max(0.,field(limit))/1000,
                critical_step_V=energy(limit,c)/q(limit,c))


def run(folder):
    for cap in (1.21,2.84):
        c=np.full_like(V,cap)
        for bus in (25.,50.4,60.3):
            s=step(bus,28.82,c,100)
            assert abs(s['peak_V']-2*bus)<1.e-8
            assert abs(s['charging_A']-bus*np.sqrt(cap/28.82))<1.e-8
    print('PASS fixed capacitance closed form')
    digest,rows=read_cases([folder/'full-set.csv'])
    key=max(rows,key=lambda k:rows[k][-1])
    L=rows[key][-1]
    # Compare a fixed Coss, differential Coss and two sensitivities at
    # the last digitized point and above. Tail variation is a sensitivity only.
    with (folder/'step-energy.csv').open('w') as f:
        writer=None
        for name,c in [('fixed',np.full_like(V,1.21)),('diagram',OSS),
                       ('lower',np.r_[OSS[:-1],.70]),('upper',np.r_[OSS[:-1],1.10])]:
            for bus in (25.,40.,50.4,55.,60.3):
                row=dict(sha256=digest,loop=key[0],model=name,L_nH=L,bus_V=bus,**step(bus,L,c,100))
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                print(name,bus,*[round(x,3) for x in list(row.values())[-4:]])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    run(cli.parse_args().folder)
