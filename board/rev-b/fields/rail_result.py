"""Recover converter feedback and branch errors on the measured pad potentials.

Units mV except where explicitly indicated. The board power and loads are
fixed near a 48 V operating point. A threshold result is a local
linearization, not a time-domain prediction of a braking event.
"""
import argparse
import csv
from itertools import product
import json
import math

import numpy as np
from metal import FOLDER,Cache,LEGS,table
from loads import ref,loads
from rail_budget import Demand,stages
from meter import calibrated
from branch import fitted


def read(root,rail,sha):
    detail=json.loads((root/(rail+'.json')).read_text())
    assert detail['sha256']==sha
    with (root/(rail+'.csv')).open() as f:
        results={r['Case']:{k:float(v) for k,v in r.items() if k!='Case'} for r in csv.DictReader(f)}
    return detail['port'],results


def superpose(data,case,name,aux,polarity=1.):
    """Combine linear solutions. In regeneration subtract board power
    from the dump current to avoid taking any current from a disconnected
    input. Retain the named phase currents.
    """
    out=dict(data[case])
    if name=='idle':
        return out
    def add(key,scale=1.):
        for pin in out:
            if pin not in ('Loss_W','Peak_A','Residual_A'):
                out[pin]+=data[key][pin]*scale
    assert polarity==1. or (polarity==-1. and 'branch' in loads('LINK')[name])
    add(name,polarity)
    if 'branch' not in loads('LINK')[name]:
        if name=='cross60':
            add('single60',-aux/60)
            add('cross60',-aux/60)
        else:
            add('far60',-aux/60)
            add('return120',-aux/120)
    return out


def converged(previous,fresh):
    d,m,s=[abs(x-y).max(axis=0) for x,y in zip(fresh,previous)]
    # Half a millivolt of rail drop and 5 mV at a brake trip.
    ok=max(d[:3])<.04 and max(d[4:6])<.01 and max(d[7:])<.5
    ok=ok and max(m[:2])<.05 and max(m[2:])<5. and max(s)<.5
    return bool(ok),(d,m,s)


def asserts():
    # Original 0.14 to 0.07 mm change on the 5 V module contacts.
    # Check the proposed limit with a known fail and a known pass.
    def frame(v):
        return (np.zeros((2,16)),np.zeros((2,7)),np.array([[v,5000.]]))
    assert not converged(frame(4951.60295),frame(4950.82733))[0]
    assert converged(frame(4951.30295),frame(4950.82733))[0]
    for rail in ('LINK','GND'):
        data=loads(rail)
        # Linear superposition must withdraw exactly the auxiliary power
        # on this source and never add a fictitious terminal current.
        keys=['branch','D1','D2',*LEGS]
        duty={k:{n:v.get(n,0.) for n in keys} for k,v in data.items()}
        s=1 if rail=='LINK' else -1
        duty['study']={k:(s*.5 if k=='branch' else 0.) for k in keys}
        for name in data:
            out=superpose(duty,'study',name,.5)
            assert abs(out['branch']-(data[name]['branch']+s*.5 if 'branch' in data[name] else 0.))<1.e-12
            assert all(abs(out[k]-duty[name][k])<1.e-12 for k in LEGS)
            assert abs(sum(out.values())-.5*s)<1.e-12
    # The nominal first threshold with the comparator output at 0 V
    # follows from 2500 mV × (1 + 205/10 + 205/1210).
    assert abs(threshold(0.,0.,0.,0.,205.)-54173.5537190083)<1.e-8


def threshold(ground,low,call,top,r,high=False):
    target=ground+2500.
    return target+r*((target-low)/10.+(target-call)/(1210.+4.7*high))-top


class Operating:
    """One load and switching state. Potentials relative to connector return."""
    def __init__(self,db,case,name,polarity=1.):
        aux=Demand(int(case=='high')).all_loads().totals['LINK'][0]
        self.pin={}
        self.case=case
        self.name=name if polarity==1. else name+"_regen"
        for rail,(lookup,data) in db.items():
            values=(superpose(data,case,name,aux,polarity) if rail in ('LINK','GND') else data[case])
            self.pin[rail]={k:values[port] for k,port in lookup.items()}
        self.amps=(aux if name=='idle' else polarity*loads('LINK')[name].get('branch',-aux)+aux)
        self.shift('LINK',48000.)
        for rail,st in stages.items():
            g=self.gnd(st.control,st.ctl_pin)
            b=self.gnd(st.low,2)
            raw=self.pin[rail][ref(st.top)]
            self.shift(rail,st.absolute(g,b)-raw)

    def shift(self,rail,v):
        for key in self.pin[rail]:
            self.pin[rail][key]+=v

    def get(self,rail,key,n=1):
        return self.pin[rail][ref(key,n)]

    def gnd(self,key,n):
        return self.get('GND',key,n)

    def readout(self,reference=True):
        v=lambda k,n=1:self.get('3V3',k,n)
        g=self.gnd
        pos,neg=v('IN.CUR',7),g('IN.CUR',6)
        zero=(v('IN.ZH')+g('IN.ZL',2))*.5
        cur=(pos+neg)*.5+10.*self.amps
        link=self.get('LINK','IN.V1')
        div=g('IN.V3',2)
        vb=(link+20.*div)/21.
        av,ag=v('SENSA.ADC',7),g('SENSA.ADC',9)
        bv,bg=v('SENSB.ADC',7),g('SENSB.ADC',9)
        b6=g('SENSB.REF',2)+2500. if reference else cur
        data=((zero-ag)/(av-ag),(cur-ag)/(av-ag),(vb-bg)/(bv-bg),(b6-bg)/(bv-bg))
        assert min(data)>0 and max(data)<1
        return data,(pos-neg,av-ag,bv-bg,ag-neg,bg-neg,av-pos,bv-pos,link-div,div-neg)

    def metering(self):
        vals,terms=self.readout()
        s=stages['3V3'].volts
        link=terms[7]*.001
        out,i,_=calibrated(*vals)
        rounding=[(int(a*4096)+.5)/4096. for a in vals]
        vq,iq,_=calibrated(*rounding)
        return [self.amps,(vals[1]-.5)*100.*s-self.amps,i-self.amps,iq-self.amps,
                21*s*vals[2]-link,out-link,vq-link,*terms]

    def protection(self):
        g=self.gnd
        low=g('LIMIT.LOW',2)
        up=self.get('3V3','LIMIT.UP')
        mid=(self.get('3V3','IN.CUR',7)+g('IN.CUR',6))*.5
        pair=fitted()
        lo,hi=[(pair.required(v,g=g('LIMIT.FAIL',2))-mid)*.1
               for v in (low+(up-low)*10./(30.5+pair.top),up-(up-low)*pair.top/(30.5+pair.top))]
        body=g('LIMIT.REF',2)+2500.
        hv=(body+(body-g('LIMIT.LHR',2))*22.6+48000.-self.get('LINK','LIMIT.LH0'))
        limits=[]
        for bank,r in [('D1',205.),('D2',210.)]:
            a=g(bank+'.REF',2)
            b=g(bank+'.C',2)
            top=self.get('LINK',bank+'.A')-48000.
            call=g(bank+'.CMP',4)
            high=self.get('SAFE12',bank+'.CMP',8)
            limits.extend([threshold(a,b,call,top,r),threshold(a,b,high,top,r,True)])
        return [lo,hi,hv,*limits]

    def rails(self):
        load=Demand(int(self.case=='high')).all_loads()
        results={}
        for rail,stage in stages.items():
            volt=[]
            for (k,n),a in load.ports[rail].items():
                if a<=0:continue
                candidates=[(x,m) for (x,m) in load.ports['GND'] if x==k]
                if k=='ETH.BEAD':candidates=[('ETH.PHY',25)]
                if k in ('DC.FT','DC.UT','DC.PU'):
                    candidates=[({'DC.FT':'DC.FB','DC.UT':'DC.UB','DC.PU':'DC.ENL'}[k],2)]
                if k=='LIMIT.UP':candidates=[('LIMIT.LOW',2)]
                if k=='IN.ZH':candidates=[('IN.ZL',2)]
                if k in ('T.HOTUP','T.BADUP'):candidates=[(k[:-2]+'DN',2)]
                if k in ['T.P'+loc for loc in LEGS]:candidates=[(k[3:]+'.TEMP',2)]
                if k.endswith('.PGB'):candidates=[(k[:2]+'.BIAS',1)]
                if k.endswith('.ZB'):candidates=[(k[:-2]+'REF',2)]
                if k.endswith('.PWR'):candidates=[(k[:-3]+v,2) for v in ('ROTOR','OUTPUT')]
                # Use the local ground pins for each side of the gate driver.
                if k.endswith('.DRVL'):candidates=[(k,3 if rail=='DRV15' else 9)]
                if k.endswith('.BIAS'):candidates=[(k,8)]
                if k=='ETH.PHY':candidates=[(k,21)]
                assert candidates,(k,n)
                for p in candidates:
                    volt.append((self.get(rail,k,n)-self.gnd(*p),k+'.'+str(n),p[0]+'.'+str(p[1])))
            results[rail]=(*min(volt),*max(volt))
        return results


def states(path,sha,reverse=False):
    db={k:read(path,k,sha) for k in ['GND','LINK',*stages]}
    for case,name in product(('study','high'),['idle',*loads('LINK')]):
        yield Operating(db,case,name)
        if reverse and name!='idle' and 'branch' in loads('LINK')[name]:
            yield Operating(db,case,name,-1.)


def study(h,sha):
    path=FOLDER/'dc'/f'{h:g}'/'rails'
    measurements=[]
    limits=[]
    rails=[]
    for op in states(path,sha):
        labels=[op.case,op.name]
        measurements.append([*labels,*op.metering()])
        limits.append([*labels,*op.protection()])
        for rail,v in op.rails().items():
            rails.append([*labels,rail,*v])
    table(path/'measurement.csv','Load Case Branch_A Raw_A Delta_A Round_A Raw_V Delta_V Round_V '
          'Supply_mV RefA_mV RefB_mV GroundA_mV GroundB_mV PosA_mV PosB_mV Link_mV Low_mV',measurements)
    table(path/'protection.csv','Load Case Neg_A Pos_A LinkHigh_mV D1rise_mV D1fall_mV D2rise_mV D2fall_mV',limits)
    table(path/'supply.csv','Load Case Net Lowest_mV Pin Ground Highest_mV PinHigh GroundHigh',rails)
    values=np.array([m[2:] for m in measurements])
    offsets=np.array([m[2:] for m in limits])
    extrema=np.array([[m[3],m[6]] for m in rails])
    for r in [values,offsets]:
        print(h,'range',np.round(r.min(axis=0),4),np.round(r.max(axis=0),4))
    for name in stages:
        pick=[r for r in rails if r[2]==name]
        print(h,name,min(pick,key=lambda r:r[3])[:6],max(pick,key=lambda r:r[6])[6:])
    return values,offsets,extrema


if __name__=='__main__':
    asserts()
    p=argparse.ArgumentParser()
    p.add_argument('--h',nargs='+',type=float,default=[.07,.05])
    a=p.parse_args()
    sha=Cache().header['sha256']
    prior=None
    for h in a.h:
        fresh=study(h,sha)
        if prior is not None:
            ok,(d,m,s)=converged(prior,fresh)
            print('Last change',d,m,s)
            assert ok
        prior=fresh
