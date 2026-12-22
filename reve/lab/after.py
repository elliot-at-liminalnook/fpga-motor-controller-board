"""Rigid motion after lock, solved independently at contact events."""
from dataclasses import dataclass
from math import atan2,cos,exp,sin,sqrt,pi
from multiprocessing import get_context
import csv,gzip
import argparse
import numpy as np

from . import holding_trials as v
from .holding_trials import b,h,l,a,t,check,cc,receipt,EVIDENCE,DT

SOURCE=EVIDENCE/'holding-results.csv.gz'
INPUTS=[*v.INPUTS,v.__file__,__file__,SOURCE,EVIDENCE/'holding.json','docs/rev-e/AFTER-TEST.md']
CUT=.36
HORIZONS=(.4,1.,2.,4.,8.)
G=l.G
WORK=None


@dataclass(frozen=True)
class Part:
    """Height increases downward. Force is positive upward."""
    t:float
    z:float
    u:float
    kg:float
    k:float
    c:float
    airborne:bool

    @property
    def constants(self):
        b=.5*self.c/self.kg
        w=sqrt(self.k/self.kg-b*b)
        A=self.z-G*self.kg/self.k
        B=(self.u+b*A)/w
        return b,w,A,B,-b*B-w*A

    def at(self,s):
        if self.airborne:return self.z+s*(self.u+.5*G*s),self.u+G*s,0.
        b,w,A,B,D=self.constants
        re,im=exp(-b*s)*cos(w*s),exp(-b*s)*sin(w*s)
        z=G*self.kg/self.k+A*re+B*im
        rate=self.u*re+D*im
        return z,rate,self.k*z+self.c*rate

    def next(self):
        if self.airborne:
            h=(-self.u+sqrt(self.u**2-2*G*self.z))/G
            return h,0.,self.u+G*h,'compress'
        b,w,A,B,D=self.constants
        # Velocity first crosses zero. Its starting direction selects
        # compression or rebound. Do not count the starting event twice.
        phi=atan2(-self.u,D)
        if phi<=0.:phi+=pi
        if self.u==0.:phi=pi
        h=phi/w
        z=self.at(h)[0]
        if z<0. and self.c==0.:
            lo=0.;hi=h
            for _ in range(48):
                mid=(lo+hi)*.5
                if self.at(mid)[0]>0.:lo=mid
                else:hi=mid
            return hi,0.,self.at(hi)[1],'flight'
        return h,z,0.,'release' if self.c>0. else 'compress'

    def bounds(self,lo,hi):
        # Critical points of a decaying sinusoid on one half-cycle.
        a,u,F=self.at(lo)
        z,q,f=self.at(hi)
        force=max(F,f)
        velocity=max(abs(u),abs(q))
        if self.airborne:return velocity,0.
        b,w,A,B,D=self.constants
        for k,(x,y) in enumerate(((self.u,D),(self.k*A+self.c*self.u,self.k*B+self.c*D))):
            # y*w - b*x times cos minus (w*x + b*y) times sin.
            phase=atan2(y*w-b*x,w*x+b*y)%pi
            if lo<phase/w<hi:
                _,speed,load=self.at(phase/w)
                if k==0:velocity=max(velocity,abs(speed))
                else:force=max(force,load)
        return velocity,force


def solve(r,z,u,scale=1.,horizon=HORIZONS):
    mass=r.mass+r.foot
    eq=mass*G/r.ground
    mode='flight' if z<0. or z==0. and u<0. else ('compress' if u>0. or u==0. and z<eq else 'release')
    time=CUT
    q=0.;hops=0
    scores=[];top=0.
    for j,end in enumerate(horizon):
        final=end-.04
        speed=0.;contact=True
        while time<end-1.e-13:
            book=Part(time,z,u,mass,r.ground,scale*r.compression if mode=='compress' else 0.,mode=='flight')
            duration,location,rate,following=book.next()
            check(0.<duration<3.,('event',time,book,duration))
            full=time+duration<=end+1.e-13
            h=duration if full else end-time
            if time+h>final:
                speed=max(speed,book.bounds(max(0.,final-time),h)[0])
                if mode=='flight' or z<=0. and time>=final-1.e-12 or full and following=='flight':
                    contact=False
            top=max(top,book.bounds(0.,h)[1])
            if full:
                z=location;u=rate;mode=following
                hops+=mode=='flight'
                q+=1
            else:z,u,_=book.at(h)
            time+=h
        scores.append(dict(deadline=end,rate=speed*1.e3,contact=int(contact),foot=z,end=u,cycles=int(q),
            airborne=hops,peak=top,lock_Nm=r.reach/r.gear*top*r.mass/mass,
            rest=int(contact and speed<.03)))
    return scores


def records():
    jobs=list(v.tasks())
    with gzip.open(SOURCE,'rt') as f:
        for row in csv.DictReader(f):
            if row['condition']!='normal' or row['case'] not in ('power','standing') or row['held']!='1':continue
            idx=int(row['id'])
            yield idx,jobs[idx//4],row


def task(job):
    idx,data,row=job
    drive,switch,watch,enc,off=WORK
    group,lot,i,m,g,v0,d=data
    event=row['case']
    pack=b.setup(enc,lot,i,m,g,v0,event,d,group=='new')
    ep=a.simulate(drive,pack)
    cut,method,_=b.cut_at(ep,watch)
    check(method=='power' and cut==int(row['cut']),'raw power loss')
    base=b.brake(off,ep,cut,d,'normal')
    stop,w,log=base
    detail=b.score({},ep,cut,d,'normal',base)
    check(all(float(val)==float(row[k]) for k,val in detail.items()
              if k!='condition' and val!=''),'same outcome')
    j=round(CUT/DT)-cut-1
    r=pack[2]
    relative=max(abs(w['up'][j:]-w['down'][j:]))
    check(not stop and j>=0 and relative<1.e-7 and max(w['tail'])<1.e-3,
          ('locked state',idx,relative))
    results=[]
    for scale in (1.,.5,2.,4.):
        points=solve(r,w['z'][j],w['down'][j],scale)
        for k,point in enumerate(points):
            matching=scale==1. and k==0
            dz=abs(point['foot']-w['z'][-1]) if matching else ''
            du=abs(point['end']-w['up'][-1]) if matching else ''
            viable=int(point['lock_Nm']<=d['nominal_Nm'])
            results.append(dict(id=idx,group=group,device=i,case=event,motor=m,gear=g,size=int(d['size']),
              damping=scale,nominal=d['nominal_Nm'],relative=relative,viable=viable,
              completed=int(viable and point['rest']),delta_z=dz,delta_v=du,**point))
    return results


def run(workers=1,record=False):
    global WORK
    check(1<=workers<=4,'workers')
    WORK,info=b.library()
    jobs=list(records())
    rows=[]
    with get_context('fork').Pool(workers) as pool:
        for n,out in enumerate(pool.imap(task,jobs)):
            rows.extend(out)
            if n%10==0:print(n,len(jobs),flush=True)
    groups=[]
    for tag,items in cc.group(rows,['case','damping','deadline']):
        groups.append(dict(**tag,count=len(items),locked=sum(r['viable'] for r in items),
          complete=sum(r['completed'] for r in items),peak_mm_s=max(r['rate'] for r in items),
          max_Nm=max(r['lock_Nm'] for r in items)))
    files=cc.write('after',[('solution',rows,True),('groups',groups,False)],record)
    receipt('after',INPUTS,dict(calculation=info,instances=len(jobs)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
