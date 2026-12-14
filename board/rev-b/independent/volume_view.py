"""Compare like-for-like front surface temperature rise with common color limits."""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle
import numpy as np


def view(where):
    base=where/'primary'
    lab=where/'lab'/'fine'
    spec=json.loads((base/'spec.json').read_text())
    case=json.loads((lab/'result.json').read_text())
    x0,y0,x1,y1=spec['region']
    bounds=x0,x1,y1,y0
    rows=[]
    for i,h in enumerate((1500,3000)):
        m=np.load(base/f'front-{h}.npy',allow_pickle=False)
        with np.load(lab/f'front-{h}.npz',allow_pickle=False) as f:
            x,y=f['xy_mm'].T
            z=f['K']
            tri=f['tri']
        if not (m.shape==((y1-y0)*4,(x1-x0)*4) and len(z)==len(x)==len(y)
                and len(tri)>0 and np.isfinite(z).all() and np.isfinite(m).all()
                and abs(case['results'][i]['peak_K']-z.max())<.001):
            raise ValueError('Check surface maps')
        rows.append((h,m,x,y,z,tri))
    peak=max(max(m.max(),z.max()) for _,m,x,y,z,tri in rows)
    norm=Normalize(0.,np.ceil(peak/10.)*10.)
    fig,axes=plt.subplots(2,2,figsize=(11.8,8.7),dpi=160)
    fig.subplots_adjust(left=.11,right=.89,top=.83,bottom=.115,wspace=.13,hspace=.23)
    blue='#18354a'
    fig.text(.064,.946,'Heat spreading at the B-U power switches',size=21,weight='bold',color=blue)
    summary='   •   '.join(f'{k}   {v:.2f} W' for k,v in sorted(spec['watts'].items()))
    fig.text(.065,.908,f"{summary}   •   30 A model   •   Board {spec['pcb'][:12]}   •   Temperatures above a fixed mount",size=11,color=blue)
    for j,title in enumerate(['Layered board model','3D finite elements  /  Elmer']):
        axes[0,j].set_title(title,pad=12,fontsize=13,fontweight='bold',color=blue)
    for i,(h,m,x,y,z,tri) in enumerate(rows):
        axes[i,0].imshow(m,extent=bounds,cmap='inferno',norm=norm,interpolation='nearest')
        art=axes[i,1].tripcolor(x,y,tri,z,shading='gouraud',cmap='inferno',norm=norm,rasterized=True)
        axes[i,0].set_ylabel(f'{h:,} W/(m²·K)\nY (mm)',labelpad=11,color=blue,fontsize=11)
        for j,ax in enumerate(axes[i]):
            ax.set_aspect('equal')
            ax.axis(bounds)
            ax.set_xticks(np.arange(x0,x1+1,4))
            ax.set_yticks(np.arange(y0,y1+1,3))
            ax.tick_params(labelsize=9,colors=blue,length=2)
            ax.axhline(spec['contact_limit_mm'],lw=.85,ls='--',color='white')
            if i==1:
                ax.set_xlabel('X (mm)',color=blue)
            for name,(l,t,r,b) in spec['land'].items():
                ax.add_patch(Rectangle((l,t),r-l,b-t,fill=False,ec='white',lw=.85))
                ax.text((l+r)/2,(t+b)/2,name,ha='center',va='center',size=9,color='white',
                        bbox=dict(boxstyle='round,pad=.23',ec='none',fc='#100e22cc'))
            ax.text(.98,.032,f"Peak {(z if j else m).max():.1f} K",transform=ax.transAxes,ha='right',
                    color='white',size=9,weight='bold',bbox=dict(boxstyle='round,pad=.23',fc='#100e22cc',ec='none'))
    fig.colorbar(art,cax=fig.add_axes([.914,.17,.012,.613]),label='Temperature rise (K)')
    fig.text(.065,.029,'Steady front surface, insulated cut edges. Mount contact ends at the dashed line. Junction and full motor drive temperatures remain open.',size=9,color=blue)
    fig.savefig(where/'BU-local.png',facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    view(Path(sys.argv[1]))
