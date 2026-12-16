"""Compare the far field of one magnet with two opposing half-length magnets."""
from dataclasses import dataclass
import numpy as np
from ..held import need
from . import ironless as q

DISC=q.Magnet("D63-N52",q.INCH*3/8,q.INCH*3/16,.00255,1.27)


@dataclass(frozen=True)
class Double(q.Winding):
    magnet:q.Magnet=DISC
    axial:int=11  # turns in each outer winding per layer
    space:float=.008  # gap between outer sections
    middle:int=20
    spacer:float=.001

    @property
    def pitch(self):return self.magnet.length+self.spacer

    @property
    def turns(self):return self.layers*(2*self.axial+self.middle)

    def coil(self):
        r,z,d=super().coil()
        need(self.middle>0 and self.space-self.wire.pitch*self.middle>=.0001 and
             self.spacer>=.0001,"centre winding and magnet clearance")
        a=r[:self.axial*self.layers:self.axial]
        t=(np.arange(self.middle)-.5*(self.middle-1))*self.wire.pitch
        return (np.r_[r,np.repeat(a,self.middle)],np.r_[z,np.tile(t,self.layers)],
                np.r_[-np.ones_like(d),np.ones(self.middle*self.layers)])

    def field(self,x,magnet=None):
        b=.5*self.pitch
        return super().field(np.asarray(x)-b,magnet)-super().field(np.asarray(x)+b,magnet)

    def info(self):
        row=super().info()
        for k in ("consumed_usd","entire_usd"):row[k]+=self.magnet.usd
        return row|dict(middle=self.middle,spacer_mm=self.spacer*1000.,
                        magnet_g=2000.*self.magnet.kg)

    def stray(self,gap):
        p=self.pitch
        return 2.*q.neighbor(self,gap)-q.neighbor(self,gap-p)-q.neighbor(self,gap+p)


def radial(w,x,**kw):
    a=q.poles
    if isinstance(w,Double):return a(w,x-w.pitch*.5,**kw)-a(w,x+w.pitch*.5,**kw)
    return a(w,x,**kw)


def flux(w,x):
    u=q.reference_flux
    if isinstance(w,Double):return u(w,x-w.pitch*.5)-u(w,x+w.pitch*.5)
    return u(w,x)


def separate(w,dist,weak=1.):
    # At both positions let the inverted half of each pair have
    # a slightly different magnetic strength. Maximise neither
    # misalignment nor angle. All axes are exactly coaxial here.
    m=w.magnet
    if isinstance(w,Double):
        h=w.pitch*.5
        field=m.axis(dist+h)-weak*m.axis(dist-h)
        pair=(1.+weak*weak)*q.neighbor(w,dist)-weak*(
                       q.neighbor(w,dist-w.pitch)+q.neighbor(w,dist+w.pitch))
        k=q.Winding.field(w,dist-h)-weak*q.Winding.field(w,dist+h)
    else:field,pair,k=m.axis(dist),q.neighbor(w,dist),w.field(dist)
    return field,pair,k
