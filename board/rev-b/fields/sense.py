"""DC bias of the two independent phase inputs on all six routed sensor returns.

Refer each voltage to its own resistor contact. A positive phase current
(out of the bridge) gives a negative comparator input in this design.
All potentials are mV. Only errors from the local copper are included.
"""
import argparse
import math
from pathlib import Path

import numpy as np
from metal import Cache,FOLDER,LEGS,table
from sheets import Network
from loads import ref


def contact(leg,label,n=1):
    return [ref(leg+'.'+label,n)]


def thresholds(neg,plus,oc,reference,common,*,s=0.5,level=30.,hysteresis=4.):
    """Nominal positive/negative phase limits and equivalent current bias.

    neg: shunt-side Kelvin return at ISON. plus: motor-side input at ISOP.
    common: input at OCIN. All are referred to the local contact on the
    corresponding side of the shunt. Include the reference resistor's
    potential relative to the comparator only once.
    """
    width=level+reference-oc+hysteresis
    sense=common-oc
    return (neg-plus)/s,(width+sense)/s,(-width+sense)/s


def hand():
    assert thresholds(0.,0.,0.,0.,0.)==(0.,68.,-68.)
    # Both reference and comparator move up 250 µV. Subtracting the
    # increased common potential changes both trip points by -0.5 A.
    assert thresholds(.125,0.,.25,.25,0.)==(.25,67.5,-68.5)
    # Moving only the reference increases both magnitudes.
    assert thresholds(0.,0.,0.,.25,0.)==(0.,68.5,-68.5)


def circuit(c,leg,h):
    def net(name,ports):
        labels={name:contact(leg,*v) for name,v in ports.items()}
        return Network(c.read(leg+'_'+name),labels,h).compile()
    return (
        net('GND_SENSE',dict(zero=('SH',3),mod=('MOD',4),ldo=('REG',3),oc=('OC',4),ref=('REF',2),neg=('ISON',))),
        net('SENSE_I',dict(zero=('SH',4),plus=('ISOP',),common=('OCIN',))),
        net('V5ISO',dict(zero=('REG',1),mod=('MOD',1),oc=('OC',1))))


def volt(mat,**ports):
    sol=mat.solve({**ports,'zero':-sum(ports.values())})
    sol.summary()
    return sol.port


def run(c,h):
    rows=[]
    cases=[('typical',7.2,3.2,2.,36.,100.),('upper',9.8,4.3,5.,48.5,101.)]
    for leg in LEGS:
        ground,feed,rail=circuit(c,leg,h)
        for case,mod,comp,reg,ib,ir in cases:
            # At zero signal use equal outward bias at the two modulator
            # terminals. Use negligible input current at OCIN. Count both
            # bias currents and the reference current as supply loads.
            g=volt(ground,mod=.001*mod-2e-6*ib,ldo=.001*reg,
                   oc=.001*comp-ir*1.e-6,ref=ir*1.e-6,neg=ib*1.e-6)
            p=volt(feed,plus=ib*1.e-6)
            supply=volt(rail,mod=-.001*mod,oc=-.001*comp)
            adc,up,down=thresholds(g['neg'],p['plus'],g['oc'],g['ref'],p['common'])
            r=[leg,case,adc,up,down,g['neg'],p['plus'],g['oc'],g['ref'],p['common'],
               g['mod']-supply['mod']-g['ldo'],g['oc']-supply['oc']-g['ldo']]
            rows.append(r)
            print(leg,case,np.round(r[2:],7))
    return rows


def main(args):
    hand()
    c=Cache()
    last=None
    for h in args.h:
        rows=run(c,h)
        table(FOLDER/'dc'/f'{h:g}'/'sense.csv',
              'Leg Case ADC_A Positive_A Negative_A INN_mV INP_mV Comparator_mV RefLow_mV Sense_mV AVDDdrop_mV VDD1drop_mV PCB Mesh',
              [r+[c.header['sha256'],h] for r in rows])
        curr=np.array([r[2:] for r in rows])
        if last is not None:
            diff=abs(curr-last).max(axis=0)
            print('max refinement change',diff)
            assert max(diff[:3])<.01 and max(diff[3:])<.01
        last=curr


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--h',type=float,nargs='+',default=[.14,.07])
    main(p.parse_args())
