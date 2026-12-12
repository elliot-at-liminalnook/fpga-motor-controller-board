"""Four foils, insulating interface and distributed aluminum plate.
Length inside the thermal system is mm, power W, conductance W/K.
Compare a frame, passive sink and forced cooler on common contact areas.
"""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve, cg, LinearOperator
from dc import FOIL, Z, raster, ring_area
from maps import Field

# Material assumptions. The nominal stack and via convention match dc.py.
CU=.390
FR=.0003
AL=.175
BOARD=1.6
FR_CAP=.0016
CU_CAP=.00345
AL_CAP=.00243
PLATE=5.
BODY_CAP=10.06*8.98*4.44*.0016
RJC=.6
TA=40.
SLICES=np.diff(np.r_[0,(Z[1:]+Z[:-1])/2,BOARD])
FETS=['Q'+str(i) for i in range(1,17)]


CANS=[7,8,9,10,11,12,14]


def pad_bounds(netdata):
    pads={}
    for net in netdata.values():
        for key,entries in net['pads'].items():
            for z,index in entries:
                if z==0:
                    xy=np.asarray(net['polys'][index][1][0])
                    pads[key]=np.r_[xy.min(axis=0),xy.max(axis=0)]
    return pads


class Grid:
    def __init__(self,h,width=300,height=146):
        self.h=h
        self.shape=(int(round(height/h)),int(round(width/h)))
        assert np.allclose(np.array(self.shape)*h,[height,width])
        self.n=np.prod(self.shape)
        self.ids=np.arange(self.n*5,dtype=np.int32).reshape((5,*self.shape))
        self.area=h*h
        self.size=self.n*5

    def empty(self):
        return np.zeros((5,*self.shape))

    def point(self,x,y):
        return (np.asarray(y/self.h,dtype=int).clip(0,self.shape[0]-1),
                np.asarray(x/self.h,dtype=int).clip(0,self.shape[1]-1))

    def plate_holes(self,xy,values):
        """Spread extensive quantities over the plated circumference.

        Each sub-cell drill is represented by its centre. For larger
        holes sample the rim, not the electrically empty centre.
        """
        result=np.zeros(self.shape)
        if not len(xy):
            return result
        x,y,d=np.asarray(xy).T
        small=d<=self.h
        np.add.at(result,self.point(x[small],y[small]),values[small])
        for k in np.where(~small)[0]:
            count=8*math.ceil(4*math.pi*d[k]/self.h)
            phi=(np.arange(count)+.5)*(2*math.pi/count)
            cells=self.point(x[k]+.5*d[k]*np.cos(phi),y[k]+.5*d[k]*np.sin(phi))
            np.add.at(result,cells,values[k]/count)
        assert math.isclose(result.sum(),values.sum(),rel_tol=1e-10,abs_tol=1e-12)
        return result

    def weights(self,box):
        # Exact overlap with a rectangle avoiding grid-dependent heat input.
        w=[]
        for n,a,b in zip(self.shape[::-1],box[:2],box[2:]):
            l=np.arange(n)*self.h
            w.append((np.minimum(b,l+self.h)-np.maximum(a,l)).clip(min=0))
        return np.outer(w[1],w[0])

    def build(self,foils,barrels,contact,sink,interface=.5/3,air=6.):
        # contact in square mm per cell, interface in mm / (W/m/K)
        h=self.h
        die=SLICES-FOIL
        self.cap=self.empty()
        self.cap[:4]=self.area*(FR_CAP*die[:,None,None]+CU_CAP*foils*FOIL[:,None,None])
        self.cap[4]=self.area*AL_CAP*PLATE
        self.cap=self.cap.ravel()
        sheet=self.empty()
        sheet[:4]=FR*die[:,None,None]+CU*FOIL[:,None,None]*foils
        sheet[4]=PLATE*AL
        via=self.plate_holes([v[:3] for v in barrels],
                             np.array([ring_area(v[2]) for v in barrels]))
        self.sink=np.zeros(self.size)
        self.sink[self.ids[4]]=1/(sink*self.n)
        self.sink[self.ids[0]]=air*1e-6*h*h
        diag=self.sink.copy()
        values=[]
        def join(i,j,w):
            values.append((i.ravel(),j.ravel(),np.broadcast_to(w,i.shape).ravel()))
        for axis in [1,2]:
            a,b=[tuple(slice(offset,offset+self.shape[axis-1]-1) if k==axis else slice(None)
                       for k in range(3)) for offset in (0,1)]
            join(self.ids[a],self.ids[b],2*sheet[a]*sheet[b]/(sheet[a]+sheet[b]))
        # Model unbroken barrel paths directly between outer layers.
        # Do not grant every barrel full contact on the internal planes.
        for k,dz in enumerate(np.diff(Z)):
            join(self.ids[k],self.ids[k+1],FR*self.area/dz)
        join(self.ids[0],self.ids[3],CU*via/BOARD)
        join(self.ids[3],self.ids[4],contact*.001/interface)
        i,j,w=(np.concatenate(v) for v in zip(*values))
        diag+=np.bincount(i,w,minlength=self.size)+np.bincount(j,w,minlength=self.size)
        m=sparse.csr_matrix((-w,(i,j)),(self.size,self.size))
        self.K=m+m.T+sparse.diags(diag,format='csr')
        self.K.eliminate_zeros()
        self.cache={}

    def solve(self,p,t=None,dt=None):
        # Temperatures are rises relative to the ambient.
        rhs=p.ravel()
        if dt is None:
            a=self.K
        else:
            c=self.cap/dt
            a=self.K+sparse.diags(c,format='csr')
            rhs=rhs+c*t
        if self.size<6000:
            x=spsolve(a,rhs)
        else:
            if dt not in self.cache:
                import pyamg
                self.cache[dt]=pyamg.smoothed_aggregation_solver(a,symmetry='symmetric',
                    presmoother=('gauss_seidel',{'sweep':'symmetric'}),
                    postsmoother=('gauss_seidel',{'sweep':'symmetric'})).aspreconditioner()
            x,info=cg(a,rhs,M=self.cache[dt],rtol=1e-11,atol=1e-11,maxiter=250,x0=t)
            if info:
                raise ArithmeticError(f'CG failed {info}')
        error=x@self.sink-rhs.sum() if dt is None else x@self.sink+(x-t)@c-p.sum()
        assert abs(error)<1e-4, error
        return x


def rasterize(data,h,sub):
    # Average coverage within each coarse thermal cell, independently
    # on each foil. Include isolated nets for thermal spreading.
    ny,nx=Grid(h).shape
    fine=np.zeros((4,ny*sub,nx*sub),dtype=bool)
    holes=[]
    for net in data.values():
        for z,paths in net['polys']:
            mask=raster(paths,h/sub,0,0,fine.shape[1:])
            if mask is not None:
                y,x,b=mask
                fine[z,y,x]|=b
        holes.extend(net['barrels'])
    for x,y,d,_ in holes:
        scale=sub/h
        ix,iy=int(x*scale),int(y*scale)
        r=math.ceil(d*scale/2)
        ys=slice(max(iy-r,0),iy+r+1)
        xs=slice(max(ix-r,0),ix+r+1)
        a=fine[:,ys,xs]
        rows,cols=np.indices(a.shape[1:])
        inside=((rows+ys.start+.5)/scale-y)**2+((cols+xs.start+.5)/scale-x)**2<(d/2)**2
        a[:,inside]=False
    return fine.reshape(4,ny,sub,nx,sub).mean(axis=(2,4)),holes


def copper(grid,folder,name):
    field=Field(folder,name)
    out=grid.empty()
    ny,nx=field.label[0].shape
    y,x=grid.point((field.x0+np.arange(nx)+.5)*field.h,
                   (field.y0+np.arange(ny)+.5)*field.h)
    bins=(y[:,None]*grid.shape[1]+x[None,:]).ravel()
    for k in range(4):
        out[k]=np.bincount(bins,field.deposit(k).ravel(),minlength=grid.n).reshape(grid.shape)
    if len(field.xy):
        for k,w in enumerate(field.barrel_losses().T):
            surface=grid.plate_holes(field.xy,w/2)
            for z in (k,k+1):
                out[z]+=surface
    assert abs(out.sum()-float(field.row['W']))<1e-6
    return out/float(field.row['amps'])**2


class Assembly:
    def __init__(self,grid,geometry,folder,sub):
        self.grid=g=grid
        self.digest=geometry['sha256']
        assert (folder/'revision.txt').read_text().strip()==self.digest
        self.pads=pad_bounds(geometry['nets'])
        self.foil,self.holes=rasterize(geometry['nets'],g.h,sub)
        self.patches=np.zeros(g.shape)
        self.tabs={}
        for ref in FETS:
            box=self.pads[ref+'.2']
            self.tabs[ref]=g.weights(box)
            center=(box[:2]+box[2:])/2
            rect=np.tile(center,2)+[-6,-6.75,6,6.75]
            self.patches+=g.weights(rect)
        self.patches=self.patches.clip(0,g.area)
        self.cache={}
        self.folder=folder

    def setup(self,sink,interface):
        g=self.grid
        g.build(self.foil,self.holes,self.patches,sink,interface)
        for tab in self.tabs.values():
            g.cap[:g.n]+=BODY_CAP*tab.ravel()/tab.sum()

    def trace(self,name):
        if name not in self.cache:
            result=copper(self.grid,self.folder,name).ravel()
            self.cache[name]=sparse.csr_matrix(result)
        return self.cache[name]

    def load(self,amps,kind,source=.55,sink=.10,clocks=104,active=2,sector=0,bus=50.4):
        g=self.grid
        power=g.empty()
        parts={}
        def add(ref,watts,pads=None):
            parts[ref]=parts.get(ref,0)+watts
            if pads is None:
                pads=[key for key in self.pads if key.split('.')[0]==ref]
            weights=sum(g.weights(self.pads[key]) for key in pads)
            assert weights.sum()>0, ref
            power[0]+=watts*weights/weights.sum()
        def wire(key,irms2):
            x=self.trace(key)
            power.ravel()[x.indices]+=irms2*x.data
        # Fixed background budget. Localize the 12/5/3.3 regulator and
        # miscellaneous heat rather than distributing it over the board.
        for ref,w in [('U51',1.1),('U52',.6),('U53',.35),('U54',.1),('U60',.15),
                      ('U16',.13),('U37',.13),('U2',.135),('U23',.135)]:
            add(ref,w)
        for index in range(2):
            driver=['U1','U22'][index]
            add(driver,2.16,[driver+'.49'])
        if kind=='brake':
            # Sim25 73 A injection. Conservative on-state branch RMS,
            # peak-turnoff overlap allowance. External resistors omitted.
            for k,ch in enumerate('AB'):
                add('Q'+str(13+2*k),16.4+60**2*.004455,[f'Q{13+2*k}.2'])
                add('Q'+str(14+2*k),2.,[f'Q{14+2*k}.2'])
                wire('DUMP_SW_'+ch+'-brake',60**2)
            wire('VBUS-regen',120**2)
            wire('GND-regen',120**2)
            # Retain simultaneous motor heating and capacitor losses.
            # The regen field above replaces the motoring battery path.
            kind="regen"
        assert kind in ('stall','run','regen')
        # 40 A shared ceiling as a load case. The 60 A number is
        # winding amplitude. The steady battery current is lower.
        battery=40 if kind=='run' else 5
        for net in ['VBUS','GND']:
            if kind!='regen':
                wire(net+'-battery',battery**2)
        d=clocks/36e6*2*20e3
        sw=.5*bus*(47e-9/source+47e-9/sink)*20e3
        charge=bus*521e-9*20e3
        r=.0027*1.65
        share=.5+.75*amps*(.039+.0005+r)/bus
        for k in range(active):
            for j,ch in enumerate('ABC'):
                key=f'M{k+1}_PH_{ch}'
                if kind=='stall':
                    positive=(j==sector%3) != (sector>=3)
                    a=amps if j==sector%3 else amps*.5
                    hot=a*a*r*share+sw*a+charge
                    other=a*a*r*(1-share-d)+1.2*a*d
                    hi,lo=(hot,other) if positive else (other,hot)
                    rms2=a*a
                    upper=share if positive else 1-share
                else:
                    rms2=amps**2/2
                    avg=2*amps/math.pi
                    hi=lo=.5*(rms2*r*(1-d)+sw*avg+charge+1.2*avg*d)
                    upper=.5
                for i,w in enumerate((hi,lo)):
                    ref='Q'+str(1+k*6+j*2+i)
                    add(ref,w,[ref+'.2'])
                add('R'+str(1+49*k+j),.0005*rms2,
                    [f'R{1+49*k+j}.{pin}' for pin in (1,2)])
                wire(key+'-upper',rms2*upper)
                wire(key+'-lower',rms2*(1-upper))
                wire(f'M{k+1}_MOT_{ch}-wire',rms2)
            if kind!='stall':
                for i in CANS:
                    add('C'+str(59*k+i),.022*(amps*2.54/30)**2)
        return power,parts

    def report(self,t,parts):
        front=t.reshape(self.grid.ids.shape)[0]+TA
        def hottest(ref):
            # Maximum under either land, or under the named exposed pad.
            boxes=[v for k,v in self.pads.items() if k.split('.')[0]==ref]
            return max(front[self.grid.weights(box)>0].max() for box in boxes)
        tabs={ref:float((front*tab).sum()/tab.sum()) for ref,tab in self.tabs.items()}
        ju={ref:tabs[ref]+RJC*parts.get(ref,0) for ref in FETS}
        hot=max(ju,key=ju.get)
        iy,ix=np.unravel_index(front.argmax(),front.shape)
        return dict(hottest=hot,peak_C=ju[hot],M1_C=max(ju[f'Q{n}'] for n in range(1,7)),
                    M2_C=max(ju[f'Q{n}'] for n in range(7,13)),
                    brake_C=max(ju[f'Q{n}'] for n in range(13,17)),
                    front_C=front.max(),front_x_mm=(ix+.5)*self.grid.h,
                    front_y_mm=(iy+.5)*self.grid.h,front_fill=self.foil[0,iy,ix],plate_C=TA+t[-self.grid.n:].max(),
                    driver_board_C=max(map(hottest,['U1','U22'])),
                    shunt_C=max(hottest('R'+str(i)) for i in [1,2,3,50,51,52]),
                    can_C=max(hottest('C'+str(i)) for i in CANS+[n+59 for n in CANS]),
                    buck_C=hottest('U51'),TH1_C=hottest('TH1'),TH2_C=hottest('TH2'))


def plot(board,t,p,filename,title):
    from matplotlib import pyplot as plt
    g=board.grid
    fig,axes=plt.subplots(2,1,figsize=(11,10.5),constrained_layout=True)
    field=t.reshape(g.ids.shape)[0]+TA
    for ax,image,label,cmap in zip(axes,(p.sum(axis=0)/g.area,field),
                          ('Loss density • W/mm²','Front surface • °C'),('magma','inferno')):
        im=ax.imshow(image,extent=(0,300,146,0),interpolation='nearest',cmap=cmap)
        fig.colorbar(im,ax=ax,shrink=.72,label=label)
        ax.set(xlabel='Board x (mm)',ylabel='Board y (mm)')
        for ref in FETS+['TH1','TH2','U1','U22','U51']:
            box=board.pads[ref+('.2' if ref.startswith('Q') else '.1')]
            ax.text(*((box[:2]+box[2:])/2),ref,color='white',ha='center',size=7,
                    bbox={'facecolor':'black','alpha':.66,'lw':0,'pad':1})
    fig.suptitle(f'{title}    •    {g.h:g} mm    •    {board.digest[:12]}')
    fig.savefig(filename,dpi=150)
    plt.close(fig)


def study(board,sink,interface,duration,args,emit):
    g=board.grid
    board.setup(sink,interface)
    print(f'contact {board.patches.sum():.1f} mm², sink {sink} K/W',flush=True)
    def result(name,t,p,parts):
        row=dict(sha256=board.digest,h_mm=g.h,sub=args.sub,case=name,sink_K_W=sink,
                 interface=interface,step_s=args.step,load_W=p.sum(),**board.report(t,parts))
        emit(row)
        print(f"{name} {p.sum():.2f} W {row['hottest']} {row['peak_C']:.2f} C, "
              f"TH1 {row['TH1_C']:.1f} C, can {row['can_C']:.1f} C, "
              f"plate {row['plate_C']:.1f} C, front {row['front_C']:.1f} C at "
              f"{row['front_x_mm']},{row['front_y_mm']} fill {row['front_fill']:.2f}",flush=True)
        if args.plots and name in ['turn','stall','boost2','brake']:
            plot(board,t,p,args.out/f'{name}-{sink:g}-{g.h:g}.png',f'{name}   {sink:g} K/W')
    pars=dict(source=args.source,sink=args.off,clocks=args.clocks,sector=args.sector,bus=args.bus)
    p,parts=board.load(30,'stall',**pars)
    base=g.solve(p)
    result('stall',base,p,parts)
    hi,hparts=board.load(60,'stall',**pars)
    # Use cycle-average steady state to include residual heat when
    # estimating the next burst, then apply the entire hot interval.
    t=(g.solve(p+(hi-p)*(duration/60)) if args.start is None else
       np.full(g.size,args.start-TA,dtype=float))
    steps=round(duration/args.step)
    assert math.isclose(steps*args.step,duration)
    for i in range(1,steps+1):
        t=g.solve(hi,t,args.step)
        if i==steps or i*args.step in (.25,.5,1.,2.):
            result(f'boost{i*args.step:g}',t,hi,hparts)
    if args.quick:
        return
    g.cache.pop(args.step,None)
    p,parts=board.load(30,'run',**pars)
    t=g.solve(p)
    result('turn',t,p,parts)
    pb,bparts=board.load(60,'brake',**pars)
    for i in range(13):
        t=g.solve(pb,t,.01)
    result('brake',t,pb,bparts)
    g.cache.pop(.01,None)
    p,parts=board.load(30,'stall',active=1,**pars)
    result('one_motor',g.solve(p),p,parts)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('geometry',type=Path)
    parser.add_argument('fields',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--pitch',type=float,default=2.)
    parser.add_argument('--sub',type=int,default=10)
    parser.add_argument('--sink',type=float,nargs='+',default=[.1,.25,1.])
    parser.add_argument('--step',type=float,default=.25)
    parser.add_argument('--duration',type=float,default=2.)
    parser.add_argument('--interface',type=float,default=.5/3)
    parser.add_argument('--source',type=float,default=.55)
    parser.add_argument('--off',type=float,default=.1)
    parser.add_argument('--clocks',type=int,default=104)
    parser.add_argument('--sector',type=int,default=0,choices=range(6))
    parser.add_argument('--start',type=float,help='uniform initial temperature for boost only (C)')
    parser.add_argument('--bus',type=float,default=50.4)
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--relieved',type=Path,metavar='MANUFACTURING')
    parser.add_argument('--plots',action='store_true')
    args=parser.parse_args()
    np.random.seed(101)
    args.out.mkdir(exist_ok=True,parents=True)
    geometry=json.load(gzip.open(args.geometry))
    board=Assembly(Grid(args.pitch),geometry,args.fields,args.sub)
    if args.relieved:
        from contact import patch_map
        audit=json.loads((args.relieved/'audit.json').read_text())
        assert audit['source_sha256']['dual.kicad_pcb']==board.digest
        board.patches=patch_map(board.grid,geometry['nets'],args.relieved)
    print('Foil cover',board.foil.mean(axis=(1,2)),flush=True)
    with (args.out/'results.csv').open('w') as f:
        writer=None
        def emit(row):
            nonlocal writer
            row.update(source_A=args.source,off_A=args.off,dead_clocks=args.clocks,
                       initial_C=args.start,duty_s=args.duration,sector=args.sector,bus=args.bus)
            if args.relieved:
                row.update(contact='relieved',contact_mm2=board.patches.sum())
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            f.flush()
        for sink in args.sink:
            study(board,sink,args.interface,args.duration,args,emit)


if __name__=='__main__':
    main()
