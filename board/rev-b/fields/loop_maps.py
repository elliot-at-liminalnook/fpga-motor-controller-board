"""Plot switching paths and the local capacitor response on a single frequency basis."""
import numpy as np
from matplotlib.patches import Polygon
import shapely as s

from loop_basis import Circuit,build,metal
from loops import ROOT,read_result,Cache
from division import response
from figures import page,view,scale,save,PowerNorm,INK,TEAL,QUIET,GREY,plt
from metal import Z,FOLDER

COLORS=('#006c68','#c24c2a','#5e52a5','#206ab3','#9a575b','#77889a','#bd8524')
FOLDER=FOLDER/'maps'


def lineplot(ax,x,y,names,colors):
    for label,c,v in zip(names,colors,y):
        ax.plot(x,v,color=c,lw=1.65,label=label)
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(color='#e2eaf1',linewidth=.65)
    ax.set_xlim(x.min(),x.max())
    ax.set_xlabel('Frequency (MHz)')
    ax.set_ylabel('Branch amplitude (A per A)')
    ax.legend(loc='upper right',frameon=True,facecolor='white',framealpha=1.,edgecolor='white',ncols=2,fontsize=9)


def pads(ax,b):
    x0,x1=ax.get_xlim()
    y1,y0=ax.get_ylim()
    for n,ports in b.circuit.ports.items():
        m=metal(n)
        for group in ports.values():
            for p in group:
                for g in s.get_parts(m.pads[p]):
                    ax.add_patch(Polygon(np.array(g.exterior.coords),facecolor='none',
                                         edgecolor='#9db6c5',lw=.6))
        for x,y,d,*_ in m.barrels:
            if x0<x<x1 and y0<y<y1:
                ax.add_patch(plt.Circle((x,y),d/2,fc=GREY,lw=.32,ec='none'))
    for j in range(4):
        ax.text(97.5,46.2+3.5*j,str(j+1),fontsize=7.8,color=INK,ha='center',va='center',weight='bold',
                bbox=dict(boxstyle='circle,pad=.14',fc='white',ec='none'))
    for x,y,label in ((91.5,34.35,'LOW'),(103.5,39.65,'HIGH')):
        ax.text(x,y,label,fontsize=8,weight='bold',color='white',ha='center',va='center',
                bbox=dict(boxstyle='round,pad=.22',fc=INK,ec='none',alpha=.83))


def draw():
    d=read_result(ROOT/'fine','AU')
    b=build(Circuit('AU',bulk=True),h=d['h_mm'],pitch=d['pitch_mm'],margin=d['margin_mm'])
    assert list(b.limits)==d['bound_mm']
    np.testing.assert_allclose(sum(b.resistances.values()),d['R_mOhm'],atol=1.e-7)
    grid=b.field.grid
    surf,=[p for (z,r),p in b.field.planes.items() if z==Z[0]]
    f=page('Switching   /   Phase A-U','The nearest capacitor carries most of the 10 MHz test current',
           'A one-ampere sinusoidal test separates local sharing from motor current. Both maps use the same scale.',
           d['PCB'],'Filled front copper at 100 °C. Pad currents spread from ideal contacts. The model holds the copper current shape fixed with frequency.',
           height=8.25,width=14.2)
    for x,ff in [(.052,5.),(.359,10.)]:
        names,z,j=response(d,ff,50.4)
        cur=np.zeros(len(d['names']),dtype=complex)
        for key,q in zip(names,j[0]):
            cur[d['names'].index(key)]=q
        strength=np.linalg.norm(np.tensordot(cur,surf,axes=1),axis=0)/grid.pitch**2
        ax=f.add_axes([x,.256,.255,.487])
        im=view(ax,grid,np.ma.masked_less(strength,1.e-6),f'{ff:g} MHz    /    front layer',
                PowerNorm(.42,vmin=0.,vmax=1.,clip=True))
        ax.set_xlim(80.,115.)
        ax.set_ylim(60.,26.)
        pads(ax,b)
    scale(f,im,[.090,.168,.492,.018],'Sheet current (A/mm)   ·   scale ends at 1 A/mm',[0,.025,.1,.25,.5,1])
    freq=np.linspace(2,16,1201)
    names,z,j=response(d,freq,50.4)
    ax=f.add_axes([.699,.295,.257,.423])
    ax.set_title('Four local capacitors',loc='left',color=INK,pad=12)
    lineplot(ax,freq,abs(j[:,:4]).T,['1  nearest','2','3','4  farthest'],COLORS)
    ax.axhline(1.,color=INK,ls='--',lw=.8)
    for ff in [5.,10.]:
        ax.axvline(ff,color=QUIET,ls=':',lw=.8)
    f.text(.67,.177,'At resonance, capacitors exchange current.',color=INK,weight='bold',fontsize=10.3)
    f.text(.67,.144,'An individual branch can exceed the test current.',color=QUIET,fontsize=10.)
    f.text(.67,.113,'Use the switched waveform to assess heating.',color=QUIET,fontsize=10.)
    FOLDER.mkdir(exist_ok=True)
    save(f,FOLDER/'loop-current.png')


if __name__=='__main__':
    draw()
