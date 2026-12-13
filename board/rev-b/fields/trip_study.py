"""Verify signed supervisory trips, pin levels and filtered open circuits.

Voltage mV, time µs, current A in the shunt and µA in sense networks.
Use the actual pad boundary voltages for the source, ladder and receiver.
"""
import argparse
from dataclasses import replace
from itertools import product
import math
import numpy as np
from branch import ORIGINAL,Filter,fitted,hcs_min
from metal import Cache,FOLDER,BASE,OUT,table
from loads import model
from guard_screen import actual,shifted,RT,RC
from rail_result import states
from metrology import limits
from permission import parse,extract,Unit,PWM
from buck import number


# Pair labels, number of open collectors, logic threshold receiver, pull up.
WIRED={
    'REG_OK':('LIMIT.DCOK',4,'MON1'),
    'LOGIC_OK':('LIMIT.LOK',2,'MON1'),
    'VOLT_OK':('LIMIT.VOK',2,'MON1'),
    'BRAKE_RAIL_OK':('LIMIT.BOK',2,'MON1'),
    'CURRENT_OK':('LIMIT.IOK',2,'MON2'),
    'HOT_OK':('T.PU',12,'MON2')}


def contract(c):
    """Check the actual fitted input pairs, input polarity and output receivers."""
    p=c.parts
    part=fitted().comparator
    assert part=='LM2901BIPWR'
    ref='REF_2V5'
    for tag,a,b,c0,d in [
        ('LIMIT.AMPS',('IMON','ILO'),('IHI','IMON'),('LIMIT_SL',ref),(ref,'LIMIT_SH')),
        ('LIMIT.LINK',('LIMIT_LL',ref),(ref,'LIMIT_LH'),('LIMIT_VL',ref),(ref,'LIMIT_VH')),
        ('LIMIT.DC',('LIMIT_DL',ref),(ref,'LIMIT_DH'),('LIMIT_FL',ref),(ref,'LIMIT_FH'))]:
        z=p[tag]
        assert z.mpn==part
        for (i,j),expected in zip([(5,4),(7,6),(9,8),(11,10)],[a,b,c0,d]):
            assert (z.net(i),z.net(j))==expected,(tag,i,j,z.net(i),z.net(j))
    out={}
    xml=parse(OUT/'electrical/netlist.xml')
    for net,(key,count,gate) in WIRED.items():
        assert p[key].net(1)=='3V3' and p[key].net(2)==net
        assert number(p[key].value)==2200.
        collectors=[]
        for component,n,port in c.nets()[net]:
            assert xml[component.key][1][int(n)]==net
            if component.mpn==part:
                assert xml[component.key][0]==part and port.mode=='c'
                assert component.net(12)=='GND' and component.net(3)=='SAFE12'
                collectors.append(component.key)
        assert len(collectors)==count
        receivers=['PERMIT'+x+'.'+gate for x in 'AB']
        for rx in receivers:
            assert p[rx].mpn=='SN74HCS21PWR' and net in [p[rx].net(k) for k in [9,10,12,13]]
        out[net]=(key,sorted(set(collectors)),receivers)
    return out,extract(xml)


def drive(m):
    """Recovering the signal cannot restore operation on either stuck permit."""
    results=[]
    for net in WIRED:
        for mask,stuck in [(None,0),('ALLOW_A',1),('BLOCK_B',0)]:
            u=Unit(m)
            u.run()
            u.step(**{p:1 for p in PWM if p.endswith('L')})
            assert len(u.gates())==6
            if mask:
                u.stuck[mask]=stuck
            u.step(**{net:0})
            u.off('current or window trip')
            u.step(**{net:1})
            u.off('recovered')
            u.step(ARM_REQ=0,A_HELD=1,B_HELD=1,A_REL_CMD=0,B_REL_CMD=0,**{k:0 for k in PWM})
            u.push()
            u.step(ARM_REQ=1)
            u.off('blind retry')
            results.append([net,mask or 'none','all off','all off','all off'])
    return results


def ladder(up,low,top=10.,mid=20.5,bottom=10.,il=0.,ih=0.):
    """Resistors in kΩ. Bias currents in µA flowing *into* each tap."""
    i=(up-low+ih*top+il*(top+mid))/(top+mid+bottom)
    a=low+i*bottom
    b=up-(i-il-ih)*top
    return a,b


def currents(op,choice,nominal=False):
    # Separate signs for the three ladder resistors, the sense bias
    # and two threshold input currents. Vary offset and gain separately.
    values=np.zeros((12,1)) if nominal else CORNERS
    rt,rm,rb,isig,ib,ih,vc,vs,vsh,rs,rp,k=values
    hot=limits(100.) if not nominal else limits()
    bias=.05 if choice.comparator=='LM2901BIPWR' else .02
    # LM2901B sources from its PNP inputs. Bracket either direction.
    pos=op.get('3V3','IN.CUR',7)
    neg=op.gnd('IN.CUR',6)
    low=op.gnd('LIMIT.LOW',2)
    up=op.get('3V3','LIMIT.UP')
    ground=op.gnd('LIMIT.FAIL',2)
    a,b=ladder(up,low,choice.top*(1+rt*RT),20.5*(1+rm*RT),10.*(1+rb*RT),ib*bias,ih*bias)
    mid=(pos+neg)*.5+vs*(hot.offset*20.+(pos-neg)*(.5*hot.half+.0001))
    gain=10.*(1+vsh*hot.shunt)*(1+k*hot.gain)
    series=choice.series*(1+rs*RC)
    pull=choice.shunt*(1+rp*RT)
    def axis(level):
        out=level+5.5*vc
        amp=out+series*((out-ground)/pull-2.*bias*isig)
        assert (amp>neg+50.).all() and (amp<pos-200.).all()
        return (amp-mid)/gain
    lo,hi=axis(a),axis(b)
    return float(min(lo)),float(max(lo)),float(min(hi)),float(max(hi)),float(min(a+5.5*vc-ground))


CORNERS=np.array(list(product((-1.,1.),repeat=12))).T

def pin_rows(op,pins,choice,label):
    # 3.3 V is between the HCS21 table points. In addition to linear
    # interpolation, use the smaller min(Vt- / Vcc) at 2, 4.5 and 6 V
    # and the larger max(Vt+ / Vcc) ratios. No guaranteed interpolation.
    rows=[]
    for net,(rp,send,receive) in pins.items():
        high=op.get('3V3',rp)
        drive=2.2*(1.-RC)
        weak=2.2*(1.+RC)
        # Positive output leakage into the board lowers the released level.
        # Stress 1 µA per collector and per receiver including diagnostics.
        drop=(WIRED[net][1]+3.)*weak
        for tx,rx in product(send,receive):
            low=op.gnd(tx,12)
            base=op.gnd(rx,7)
            supply=op.get('3V3',rx,14)-base
            m=(high-low)/drive*.001
            assert 0.<m<4.,m
            zero=choice.low+low-base
            one=high-base-drop
            rows.append([*label,choice.comparator,net,tx,rx,supply,m,zero,one,
                         hcs_min(supply)-zero,.26*supply-zero,one-.685*supply])
    return rows


def recalc(q,op):
    p=op.get('3V3','IN.CUR',7)
    n=op.gnd('IN.CUR',6)
    a,b=ladder(op.get('3V3','LIMIT.UP'),op.gnd('LIMIT.LOW',2),top=q.top)
    f=op.gnd('LIMIT.FAIL',2)
    return np.array([(q.required(level,g=f)-(p+n)*.5)/10. for level in (a,b)])


def run(h):
    from rail_result import asserts
    asserts()
    sha=Cache().header['sha256']
    base=FOLDER/'dc'/f'{h:g}'/'rails'
    pins,m=contract(model())
    off=drive(m)
    assert len(off)==18
    table(base/'wired-trip.csv','Net Fault Trip Signal_restored Retry',off)
    config=actual()
    q=fitted()
    assert q==Filter(.330,51.1,330.,'LM2901BIPWR',10.2)
    amps=[]
    logic=[]
    cuts=[]
    for op in states(base,sha,reverse=True):
        for edge in (0,-1,1):
            delta=shifted(op,config,'3V3',edge) if edge else 0.
            op.shift('3V3',delta)
            label=[sha,h,op.case,op.name,edge]
            for choice in (ORIGINAL,q):
                neg,pos=recalc(choice,op)
                a,b,c,d,lo=currents(op,choice)
                amps.append([*label,choice.comparator,op.amps,neg,pos,a,b,c,d,lo])
                logic.extend(pin_rows(op,pins,choice,label))
                if choice==q:
                    assert max(abs(op.protection()[0]-neg),abs(op.protection()[1]-pos))<1.e-9
                    assert np.allclose(currents(op,q,True)[:4],[neg,neg,pos,pos],atol=1.e-9,rtol=0.)
                    assert b<-60. and c>60.,'no margin for the nominal 60 A steady snapshot'
                    # Extra sensor-line and detector C. Open downstream
                    # of series resistor, amplifier pin lifted with route
                    # attached, and an additional stress point in each.
                    fault=replace(q,shunt=q.shunt*(1.+RT),cap=q.cap*1.053)
                    start=op.get('3V3','IN.CUR',7)-op.gnd('LIMIT.FAIL',2)
                    for mode,extra in [('series',30.),('amplifier',120.),('stress',500.)]:
                        for leakage in [0.,.1,1.,5.,10.,20.]:
                            # Total injected leakage includes comparator input
                            # bias, adjacent circuitry and surface contamination.
                            # Require 5 mV overdrive to compare with typical delay.
                            end=fault.shunt*leakage
                            t=fault.open_us(start,lo-5.,leakage,extra)
                            cuts.append([*label,mode,leakage,fault.cap+extra,start,lo,end,t])
            op.shift('3V3',-delta)
    assert len(amps)==228
    prefix='PCB Mesh Load Case Supply '
    table(base/'branch-trip.csv',prefix+'Comparator Current_A NomLow_A NomHigh_A NegMin_A NegMax_A '
          'PosMin_A PosMax_A MinLow_mV',amps)
    table(base/'trip-levels.csv',prefix+'Comparator Net From To Supply_mV Sink_mA '
          'Low_mV High_mV LinearLow_mV RatioLow_mV RatioHigh_mV',logic)
    table(base/'lost-signal.csv',prefix+'Disconnect Leakage_uA Cap_pF Start_mV Low_mV End_mV To5mV_us',cuts)
    top=[]
    print('Fitted filter',q,'time constant ns',q.cap/(1/q.series+1/q.shunt))
    for choice in (ORIGINAL,q):
        limits=np.array([r[-7:] for r in amps if r[5]==choice.comparator])
        values=np.array([r[-7:] for r in logic if r[5]==choice.comparator])
        top.append([*limits.min(axis=0),*limits.max(axis=0),*values.min(axis=0),*values.max(axis=0)])
        print(choice.comparator,'nominal low, high, extreme low, high, lowest mV tap')
        print(np.round(limits.min(axis=0),4),np.round(limits.max(axis=0),4))
        print('Min logic margin mV (linear low, ratio low and high)',values[:,-3:].min(axis=0),
              'max sink mA',max(values[:,1]))
        if choice==q:
            assert values[:,-3:].min()>0.
        else:
            assert values[:,-3:].min()<0.
    for kind in ('series','amplifier','stress'):
        print(kind,'maximum open-delay µs from positive rail to 5 mV beyond trip')
        for ua in (0.,.1,1.,5.,10.,20.):
            times=[r[-1] for r in cuts if r[5]==kind and r[6]==ua]
            if ua<=10.:
                assert all(math.isfinite(t) for t in times)
            if ua==20.:
                assert any(math.isinf(t) for t in times)
            print(ua,max(times))
    return np.array(top)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--h',nargs='+',type=float,default=[.07,.05])
    a=p.parse_args()
    prev=None
    for h in a.h:
        results=run(h)
        if prev is not None:
            dd=abs(prev-results)
            print('Max mesh change, current window A, logic mV',dd[:,:6].max(),dd[:,14:].max())
            assert dd[:,[0,1,2,3,4,5,7,8,9,10,11,12]].max()<.05
            assert dd[:,[6,13,14,16,17,18,19,20,21,23,24,25,26,27]].max()<.5
            assert dd[:,[15,22]].max()<.001
        prev=results
