"""Render independent copper loss and voltage maps of the routed board."""
import argparse
import json
import math

import numpy as np
from matplotlib.patches import Polygon
from metal import Cache,FOLDER,LAYERS
from figures import page,scale,view,save,BLUE,INK,QUIET,Normalize,PowerNorm,plt
from mapping import Grid,project
from sheets import Network
from loads import links,loads


def stations(sol):
    m=sol.n.m
    return {k:np.mean([m.pads[p].centroid.coords[0] for p in ps],axis=0)
            for k,ps in sol.n.ports.items() if sol.rhs[sol.n.index[k]]}


def one(cache,name,case,h):
    m=cache.read(name)
    sol=Network(m,links(name),h).compile().solve(loads(name)[case])
    print(name,case,'W',round(sol.watts,5),flush=True)
    sol.summary()
    return sol


def record(cache,name,case,h,g,folder,full):
    sol=one(cache,name,case,h)
    field=project(sol,g,full)
    meta=dict(net=name,case=case,board=cache.header['sha256'],mesh=h,grid=g.__dict__,
              current=loads(name)[case],stations={k:v.tolist() for k,v in stations(sol).items()},
              port=sol.port,total_W=sol.watts,process=sol.mat.proc.__dict__)
    np.savez_compressed(folder/(name+'-'+case+'.npz'),meta=json.dumps(meta),**field)
    return meta,field


def read(name,case,folder,revision,h):
    with np.load(folder/(name+'-'+case+'.npz'),allow_pickle=False) as a:
        meta=json.loads(a['meta'].item())
        assert meta['board']==revision and meta['mesh']==h
        return meta,{k:a[k] for k in a if k!='meta'}


def voltage(revision,folder,h):
    feed=read('LINK','far60',folder,revision,h)
    ground=read('GND','far60',folder,revision,h)
    assert ground[0]['grid']==feed[0]['grid']
    g=Grid(**feed[0]['grid'])
    v=feed[0]['total_W']+ground[0]['total_W']
    sub='30 A to A-W and 30 A to B-U. Current returns through A-V and B-V. Both maps use the same voltage scale.'
    f=page('Copper   /   DC distribution',f'The outgoing link and return lose {v:.2f} W at 60 A',sub,
           revision,f'Modeled at 100 °C. Mesh {h:g} mm. Totals include all layers and hole walls. Excludes the battery leads, shunt and devices.')
    vlim=10*math.ceil(max(abs(v) for meta,map_ in [feed,ground] for v in meta['port'].values())/10.)
    for col,(title,layer,(meta,data)) in enumerate([('Positive feed',2,feed),('Return',1,ground)]):
        x=.07+col*.479
        ax=f.add_axes([x,.275,.392,.495])
        d=np.where(data['area'][layer]>g.pitch*g.pitch*.025,abs(data['drop_mV'][layer]),np.nan)
        im=view(ax,g,d,f"{title}   ·   {LAYERS[layer]}   ·   {meta['total_W']:.2f} W total",Normalize(0,vlim),BLUE)
        for label,(u,w) in meta['stations'].items():
            ax.scatter(u,w,s=32,color='white',edgecolor=INK,linewidths=1.3,zorder=10)
            dist=-12 if u>145 else 12
            txt='0 mV' if label=='branch' else f"{label[0]}-{label[1]}   {abs(meta['port'][label]):.1f} mV"
            ax.annotate(txt,(u,w),xytext=(dist,0),textcoords='offset points',
                        ha='right' if dist<0 else 'left',va='center',fontsize=9.1,weight='bold',
                        bbox=dict(boxstyle='round,pad=.36',fc='white',ec='none',alpha=.96))
        ax.set(xlim=(0,294),ylim=(242,0))
    scale(f,im,[.258,.179,.48,.017],'Magnitude of voltage change from the corresponding input terminal (mV)')
    save(f,folder/'link-drop.png')


def walls(ax,sol,fill=True):
    for ref in sol.n.pin:
        g=sol.n.m.pads[ref]
        for shape in ([g] if g.geom_type=='Polygon' else g.geoms):
            ax.add_patch(Polygon(np.array(shape.exterior.coords),closed=True,facecolor='white' if fill else 'none',
                                 edgecolor='#6c8097',lw=.8))
    for x,y,d,*_ in sol.n.m.barrels:
        l,r=ax.get_xlim()
        b,t=ax.get_ylim()
        if l<=x<=r and t<=y<=b and d<1.:
            ax.add_patch(plt.Circle((x,y),d/2,fc='#e6edf3',lw=.55,ec=INK))


def details(cache,folder,h,branch):
    if branch:
        g=Grid(17,115,36,127,.05)
        cases=[('FEED','branch60'),('LINK','far60')]
        title='Current crowds the ends of the battery shunt'
        sub='60 A through the shunt. Two battery leads share the feed. Each motor draws 30 A at the far end of its row.'
        tag='battery'
    else:
        g=Grid(81,19,111,38,.05)
        cases=[('AU_MOTOR','wire'),('AU_SW','lower')]
        title='The phase shunt carries the full winding current'
        sub='Current enters from the motor lead at left and flows through the lower switch. The upper switch is off.'
        tag='motor'
    # Positive flow from the motor terminal on the lower-switch case.
    # Reversing the entire wire solution preserves the heating exactly.
    f=page('Copper   /   Current sharing',title,sub,cache.header['sha256'],
           f'100 °C copper model. Mesh {h:g} mm. White pads are ideal contacts. Circles mark vias. No operating rating.')
    current=np.zeros(g.shape)
    heat=np.zeros(g.shape)
    areas=np.zeros(g.shape)
    used=np.zeros(g.shape)
    dots=[]
    for name,case in cases:
        sol=one(cache,name,case,h)
        field=project(sol,g,False)
        current+=field['J_Amm2'][0]**2
        heat+=field['loss_W'].sum(axis=0)/g.pitch**2*1000
        areas+=field['area'][0]
        used+=field['area'].sum(axis=0)
        dots.append(sol)
    for col,(values,exposed,ttl,desc,lim) in enumerate([
            (np.sqrt(current),areas,'Front surface current density','Root mean square over each 0.05 mm cell (A/mm²)',500.),
            (heat,used,'Combined heating of six foils','Local copper loss, excluding plated holes (mW/mm²)',150.)]):
        ax=f.add_axes([.07+col*.479,.30,.392,.47])
        data=np.where(exposed>.002*g.pitch**2,values,np.nan)
        norm=PowerNorm(.55,vmin=0,vmax=lim,clip=True)
        im=view(ax,g,data,ttl,norm)
        for sol in dots:
            walls(ax,sol,col==0)
        ax.set(xlim=(g.left,g.right),ylim=(g.bottom,g.top))
        bar=scale(f,im,[.074+col*.479,.21,.386,.017],desc,[0,.1*lim,.25*lim,.5*lim,lim])
        bar.ax.set_xticklabels(['0',f'{.1*lim:g}',f'{.25*lim:g}',f'{.5*lim:g}',f'≥{lim:g}'])
    f.text(.07,.107,'Use the hottest 1 mm square for comparisons. The value at a sharp corner changes with mesh size.',color=QUIET,fontsize=10.7)
    save(f,folder/(tag+'-foil.png'))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--h',type=float,default=.14)
    p.add_argument('--pitch',type=float,default=.5)
    p.add_argument('--jobs',nargs='+',default=['LINK','GND','voltage','battery','motor'])
    a=p.parse_args()
    c=Cache()
    out=FOLDER/'maps'
    out.mkdir(parents=True,exist_ok=True)
    for job in a.jobs:
        if job in ['LINK','GND']:
            record(c,job,'far60',a.h,Grid(pitch=a.pitch),out,True)
        elif job=='voltage':
            voltage(c.header['sha256'],out,a.h)
        elif job in ['motor','battery']:
            details(c,out,a.h,job=='battery')
        else:
            raise ValueError(job)
