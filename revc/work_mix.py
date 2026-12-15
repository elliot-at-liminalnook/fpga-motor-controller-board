"""Compare the same dwell times at the terminals of two installed drive options.

Use piecewise constant jobs on the manufacturer discharge curves. No
regeneration credit. These are synthetic comparisons of usable charge while
the hub can still budget two requests, never a prediction of safe runtime.
"""
import argparse
from dataclasses import dataclass
from itertools import product
import json
import math
from . import installed_support as ins,source_window as sw
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import rounded,tab,save

ip=ins.ip
a=ins.dist.REFERENCE
JOBS=('idle','hold','run','exchange','help')
SHARES={k:dict(ip.DUTIES[k]) for k in ('stand','move')}
# Replace 200 ms of the moving share in each 10 s with two urgent demands.
SHARES['assist']=dict(SHARES['move'],run=SHARES['move']['run']-.02,help=.02)


@dataclass(frozen=True)
class Demand:
    """Interpolate hub current against voltage on a uniform grid."""
    va:float
    vb:float
    amps:tuple

    def __post_init__(self):
        need(0<self.va<self.vb and len(self.amps)>1 and self.amps[-1]>0 and
             all(math.isfinite(y) and y>=x for y,x in zip(self.amps,self.amps[1:])),
             'Need nonincreasing positive current')

    @property
    def step(self):
        return (self.vb-self.va)/(len(self.amps)-1)

    @property
    def slope(self):
        return max(x-y for x,y in zip(self.amps,self.amps[1:]))/self.step

    def at(self,v):
        need(self.va<=v<=self.vb,'Out of drive range')
        x=(v-self.va)/self.step
        j=min(len(self.amps)-2,int(x))
        return self.amps[j]+(x-j)*(self.amps[j+1]-self.amps[j])


def survey(s,event,floor,step=.5):
    """Reserve the urgent supply window throughout. Hold out all midpoints."""
    w=ip.sized(s,a)
    n=math.ceil((s.profile.full-floor)/step)
    def actual(i):
        v=floor+(s.profile.full-floor)*(i/n) if i<n else s.profile.full
        d=ip.solve(s,*w.paths(),event,v,a)[0]
        need(d['headroom_V']>=0 and d['max_drop_pct']<=w.setting.drop_target*100.+1.e-9,
             'Outside motor envelope')
        return v,d['source_A']
    model=Demand(floor,s.profile.full,tuple(actual(j)[1] for j in range(n+1)))
    checks=[actual(j+.5) for j in range(n)]
    maxerr=max(abs(model.at(v)-amps) for v,amps in checks)
    need(maxerr<.03,'Repeat with finer voltage grid')
    return model,rounded(dict(**ins.identify(s),event=event,
         floor_V=floor,full_V=s.profile.full,intervals=n,step_V=model.step,
         low_A=model.amps[0],high_A=model.amps[-1],max_mid_error_A=maxerr))


@dataclass(frozen=True)
class Line:
    # All points use total pack current and terminal volts AFTER source loss.
    points:tuple
    zero:float
    resistance:float

    def __post_init__(self):
        need(len(self.points)>=2 and self.points[0][0]>0 and self.resistance>=0.
             and self.points[0][1]<=self.zero and
             all(i<j and vid>=vjd>0. for (i,vid),(j,vjd) in zip(self.points,self.points[1:])),
             'Nonmonotone or incomplete supply')

    @property
    def slope(self):
        return max((u-v)/(j-i) for (i,u),(j,v) in zip(self.points,self.points[1:]))

    def dropped(self,i):
        if i<self.points[0][0]:
            j,v=self.points[0]
            return v+(j-i)*self.resistance
        value=sw.interp(self.points,i)
        need(value is not None,'Above last supported current')
        return value


def supply(series,e,curves,q):
    """Use contiguous currents with actual data at this charge."""
    pts=[]
    r=e.extra_mohm*.001
    for i,line in curves[e.cell].items():
        v=sw.interp(line,q)
        if v is None:break
        total=i*e.parallel
        pts.append((total,series*(v-e.allowance_V)-r*total))
    return Line(tuple(pts),series*4.2,r)


def root(model,source):
    """Solve V=source(I(V)). Caller checks the slope product first."""
    lo,hi=model.va,model.vb
    def residual(v):
        return v-source(model.at(v))
    a,b=residual(lo),residual(hi)
    need(a<=1.e-7 and b>=-1.e-7,'Supply does not cover requested window')
    if a>=0.:return lo
    if b<=0.:return hi
    # Safeguarded secant. Both maps are linear by sections, so a step on
    # the last pair often solves the fixed point exactly.
    for j in range(52):
        v=lo-(hi-lo)*a/(b-a) if j<8 else (lo+hi)/2.
        val=residual(v)
        if abs(val)<1.e-10:return v
        if val<0:lo,a=v,val
        else:hi,b=v,val
    raise ArithmeticError('No intersection')


def solve(model,line):
    """Return lower and upper voltage, bracketing unplotted low currents.

    At light load assume only that cell voltage stays between the
    first plotted curve and 4.2 V. A high-voltage branch at a lower
    current can be feasible even when the low solution is on a curve.
    """
    need(model.slope*max(line.slope,line.resistance)<1.,'Nonunique load line possible')
    need(model.amps[0]<=line.points[-1][0]+1.e-9,'Missing high current curve')
    v=root(model,line.dropped)
    if model.amps[-1]>=line.points[0][0]:
        return v,v
    hi=root(model,lambda i:line.zero-line.resistance*i)
    if model.at(hi)>=line.points[0][0]:
        return v,v
    need(hi>=v-1.e-8,'Light load bound')
    return v,max(hi,v)


def variants():
    for name,(cell,gear),pair in product(('region','buy'),product((8,9,10),(8,12)),('none','both')):
        yield ins.Installation(name,24,ins.rail.LIMITS[str(cell)],gear,extra=pair)


def floor_and_grant(s):
    w=ip.sized(s,a)
    available=142.5
    floor=ins.rail.first_floor(s,w,available)
    grant=min(available,ins.rail.booked(s,w,60.,s.profile.low))
    need(ins.rail.booked(s,w,60.,floor)<=grant,'Insufficient reserved amps')
    return floor,grant


def watts(model,l,h):
    """Extrema of V times interpolated I, including interior maxima."""
    if l==h:
        p=l*model.at(l)
        return p,p
    points=[(l,model.at(l))]
    points.extend((v,i) for n,i in enumerate(model.amps)
                  if l<(v:=model.va+n*model.step)<h)
    points.append((h,model.at(h)))
    bound=[v*i for v,i in points]
    for (u,i),(v,j) in zip(points,points[1:]):
        if i>j:
            peak=.5*(u+i*(v-u)/(i-j))
            if u<peak<v:
                bound.append(peak*model.at(peak))
    return min(bound),max(bound)


def budget(s,models,floor,grant,e,curves):
    """Stop at the last chart point that still meets the original permission."""
    pts=sw.combine(curves[e.cell],grant/e.parallel)
    trace=[(q,s.cells*(v-e.allowance_V)-grant*.001*e.extra_mohm) for q,v in pts]
    end,state=sw.first_crossing(trace,floor)
    need(max(m.amps[0] for m in models.values())<=grant,'Mode exceeds grant')
    return end,state


def weights(demand,profile):
    """Dwell average across a short interval. Count no battery charging."""
    need(all(w>=0 for w in profile.values()) and
         math.isclose(sum(profile.values()),1.),'Dwell fractions')
    def avg(i):
        return sum(w*demand[k][i] for k,w in profile.items() if k!='brake')
    lo,hi,wl,wh=(avg(j) for j in range(4))
    need(0.<lo<=hi and 0.<wl<=wh,'Invalid supply work')
    # Independent product bounds, not a claim the extremes coincide.
    return 1./hi,1./lo,wl/hi,wh/lo


def integrate(s,models,e,curves,last,max_step,trace=None):
    # Common charge grid for all duties. Separate electrical solutions for
    # each operating point. No open-circuit estimate or unplotted load curve.
    n=math.ceil((last-.1)/max_step)
    need(n>0,'No integration length')
    d=(last-.1)/n
    areas={k:[0.]*4 for k in SHARES}
    maxslope=0.
    for j in range(n+1):
        q=.1+j*d if j<n else last
        line=supply(s.cells,e,curves,q)
        share=d*e.parallel*(.5 if j in (0,n) else 1.)
        states={}
        for k,m in models.items():
            maxslope=max(maxslope,m.slope*line.slope)
            low,high=solve(m,line)
            states[k]=(m.at(high),m.at(low),*watts(m,low,high))
            if trace is not None and (j in (0,n) or j%20==0):
                ia,ib,wa,wb=states[k]
                trace.append(rounded(dict(**ins.identify(s),cell=e.cell,drawn_Ah=q,
                    event=k,low_V=low,high_V=high,low_A=ia,high_A=ib,
                    low_W=wa,high_W=wb,missing_light=int(high>low+1.e-7))))
        for k,profile in SHARES.items():
            for i,r in enumerate(weights(states,profile)):
                areas[k][i]+=r*share
    return areas,maxslope


def jobs(s,models,floor,grant,e,curves,trace):
    last,state=budget(s,models,floor,grant,e,curves)
    common=dict(**ins.identify(s),cell=e.cell,parallel=e.parallel,first_V=floor,
        reserved_A=grant,extra_mohm=e.extra_mohm,extra_loss_per_cell_V=e.allowance_V,
        reason=state,crossing_Ah=last if last else '')
    coarse=areas={}
    slope=''
    if last is not None:
        coarse,_=integrate(s,models,e,curves,last,.10)
        areas,slope=integrate(s,models,e,curves,last,.05,trace)
    for k in SHARES:
        lo=hi=wl=wh=change=''
        if k in areas:
            x,y,wl,wh=areas[k]
            lo,hi=x*60.,y*60.
            change=max(abs(v-u)/v for v,u in zip(areas[k],coarse[k]))*100.
            need(lo<=hi and wl<=wh and change<.3,'Integration sensitivity')
        yield rounded(dict(**common,duty=k,min_minutes=lo,max_minutes=hi,min_Wh=wl,max_Wh=wh,
                           grid_difference_pct=change,max_slope_product=slope))


def cases():
    curves=sw.load_curves()
    checks=[]
    rows=[]
    trace=[]
    for s in variants():
        f,c=floor_and_grant(s)
        models={}
        for k in JOBS:
            models[k],check=survey(s,k,f)
            checks.append(check)
        for name in curves:
            for r,loss in ((3.,0.),(6.,.1)):
                e=sw.Exposure(name,5,r,loss)
                rows.extend(jobs(s,models,f,c,e,curves,trace if loss==0 else None))
    return {'mesh':checks,'bounds':rows,'points':trace}


def verify(record=False):
    ref=EVIDENCE/'installed-support.json'
    need(ins.inputs()==json.loads(ref.read_text())['inputs'],'Recheck brake inputs')
    deps=['work_mix.py','source_window.py','installed_support.py','evidence/cell-curves.json',
          'evidence/cell-curves.csv','evidence/installed-support.json']
    doc=dict(inputs={k:digest(HERE/k) for k in deps},duties=SHARES,tables={})
    tables=cases()
    for name,rows in tables.items():
        body=tab(rows)
        save(EVIDENCE/('work-mix-'+name+'.csv'),body,record)
        doc['tables'][name]=data_hash(body.encode())
        print(name,len(rows))
    b=tables['bounds']
    need(len(b)==288 and len(tables['mesh'])==120,'Work mix counts')
    print(sum(t['min_minutes']=='' for t in b),'rows lack a usable interval')
    save(EVIDENCE/'work-mix.json',canonical(doc),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
