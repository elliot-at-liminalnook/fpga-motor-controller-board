"""Use the simulated DC bias curves from the specific Yageo order sheets.

Digitized p2 axes and ordinates are native image pixels, zero-based. The
result is local differential capacitance, not integrated stored charge.
"""
from dataclasses import dataclass
from pathlib import Path
import math
import subprocess
import tempfile
import numpy as np

from metal import FOLDER,table
from loads import model
from design import HERE


@dataclass(frozen=True)
class Ceramic:
    order:str
    nominal_nF:float
    voltage_ticks:tuple
    minus80:int
    curve_y:tuple
    # Approximate location of 10 MHz, 100 mΩ and one decade on p2.
    esr_axes:tuple
    esr_mohm:float

    def factor(self,v):
        if not 0<=v<=90:
            raise ValueError('voltage outside digitized range')
        y=np.interp(v,np.arange(10)*10.,self.curve_y)
        return 1.-.8*(y-34.)/(self.minus80-34.)

    def inspect(self):
        from PIL import Image
        from passive_check import read,PARTS
        read(self.order,(HERE/'passives.md').read_text())
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'p'
            subprocess.run(['pdfimages','-f','2','-l','2','-png',str(PARTS/(self.order+'.pdf')),str(f)],
                           check=True,capture_output=True)
            def data(k):
                with Image.open(str(f)+f'-{k:03}.png') as im:
                    return np.asarray(im.convert('RGB'),dtype=int)
            bend=data(7)
            assert bend.shape==(480,640,3)
            blue=bend[:,:,2]-bend[:,:,0]>45
            # The horizontal axis clips the first two pixels of the
            # stroke at zero bias. Set that endpoint to 0% by definition.
            for x,y in zip(self.voltage_ticks[1:],self.curve_y[1:]):
                assert abs(float(np.median(np.flatnonzero(blue[:,x])))-y)<=1.,(x,y)
            assert self.factor(0.)==1. and blue[34:37,self.voltage_ticks[0]].any()
            m=data(2)
            x,origin,scale=self.esr_axes
            select=np.max(abs(m[:,x]-[125,147,198]),axis=1)<12
            typ=100.*10**((origin-np.median(np.flatnonzero(select)))/scale)
            assert .9<typ/self.esr_mohm<1.1,typ
            return typ


K=(80,128,176,225,273,321,370,418,467,515)
Y=(80,127,175,223,271,319,367,415,463,511)
POWER=Ceramic('C1210J155K1RACAUTO',1500.,K,416,(34.,56.5,118.5,241.5,309.,349.,376.5,395.5,409.5,421.5),
              (379,324,72),5.)
DAMP=Ceramic('C0805J104K1RACAUTO',100.,K,419,(34.,54.,113.,233.,302.5,345.5,373.5,394.,409.5,421.),
             (379,385,67.25),22.)
BRAKE=Ceramic('CC1210KKX7R0BB225',2200.,Y,406,(34.,55.,121.,207.,273.,325.,361.5,387.5,406.,419.),
              (481,340,66.55),11.)


def components(leg,names,v,*,factor=1.,nominal=False,esr=1.,bulk=1.,bulk_R=22.,
               snubber_ohm=2.,snubber_nF=2.2,damping_ohm=.33):
    """Return capacitance nF and diagonal ESR plus series resistance mΩ."""
    assert min(factor,esr,bulk,bulk_R,snubber_nF)>0.
    assert min(snubber_ohm,damping_ohm)>=0.
    parts=model().parts
    def mpn(key):
        return parts[leg+'.'+key].mpn
    values=[]
    for tag in names:
        if tag in ('BK','BK2','CL'):
            assert mpn(tag)=='B40910A0107M100'
            values.append((100000.*bulk,bulk_R))
        elif tag in ('SNH','SNL'):
            assert mpn('SC'+tag[-1])=='C1206C222JAGACTU' and mpn(tag)=='ERJ-P08J2R0V'
            values.append((snubber_nF,1000.*snubber_ohm))
        else:
            cap=(DAMP if tag in ('DAMP','CHF') else BRAKE if tag=='CBUS' else POWER)
            assert mpn('CDC' if tag=='DAMP' else tag)==cap.order
            if tag=='DAMP':
                assert mpn('RDC')=='D1WEL1206MR330F-T5'
            multiplier=factor*(1. if nominal else cap.factor(v))
            values.append((cap.nominal_nF*multiplier,cap.esr_mohm*esr+(1000.*damping_ohm if tag=='DAMP' else 0.)))
    return np.array(values).T


if __name__=='__main__':
    rows=[]
    for p in (POWER,DAMP,BRAKE):
        r=p.inspect()
        for bus in (0.,24.,36.,48.,50.4,55.,60.3,70.,80.,90.):
            row=[p.order,bus,p.nominal_nF,100*(p.factor(bus)-1.),p.nominal_nF*p.factor(bus),r,p.esr_mohm]
            rows.append(row)
            if bus in (50.4,60.3):
                print(p.order,bus,'V, nF',round(row[4],2),'10 MHz ESR mΩ',round(r,2))
    table(FOLDER/'loops'/'cap-bias.csv','MPN Bus_V Nominal_nF Change_pct Local_nF Graph_mOhm Used_mOhm',rows)
