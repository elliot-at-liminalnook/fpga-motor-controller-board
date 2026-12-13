"""Contrast the loaded current distribution with and without induced current."""
import numpy as np
from mapping import Grid
from induction import ROOT,read_result
from division import response
from figures import page,view,scale,save,PowerNorm,INK,TEAL,QUIET,GREY,plt
from metal import FOLDER,Z


def curve(ax,data,name,title,lo,hi):
    f=np.linspace(lo,hi,701)
    ax.set_title(title,loc='left',color=INK,pad=10,fontsize=11)
    for enabled,color,style,lbl in [(False,'#b84e2b','--','Fixed paths'),(True,TEAL,'-','Induced currents')]:
        names,z,j=response(data,f,50.4,induced=enabled)
        ax.plot(f,abs(j[:,names.index(name)]),linestyle=style,color=color,label=lbl,lw=1.8)
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(color='#e2eaf1',linewidth=.65)
    ax.set_xlim(lo,hi)
    ax.set_xlabel('Frequency (MHz)',fontsize=9)
    ax.set_ylabel('A per A',fontsize=9)
    ax.legend(loc='upper right',fontsize=8.5,edgecolor='white',facecolor='white',framealpha=1.)
    ax.axhline(1.,color=INK,ls=':',lw=.8)
    ax.set_ylim(0.,max(3.5,ax.get_ylim()[1]))


def draw():
    folder=ROOT/'eddy_fine'
    d=read_result(folder,'AU')
    brake=read_result(folder,'D1')
    with np.load(folder/'AU-10.0MHz.npz') as snapshot:
        assert str(snapshot['PCB'])==d['PCB'] and np.allclose(snapshot['levels'][:,0],Z)
        a,b,bot,top=snapshot['extent']
        grid=Grid(a,top,b,bot,float(snapshot['pitch']))
        z=snapshot['total']
        t=snapshot['weights'][0]
        assert abs(t-response(d,10.,50.4)[2][0,0])<1.e-7
    f=page('Alternating current   /   Filled copper','The return layers change how the capacitors share current',
           'Each test injects 1 A into the local power loop at 50.4 V. The maps show two layers of motor A, phase U, at 10 MHz.',
           d['PCB'],'Copper at 100 °C. The model holds the via currents fixed. Curves omit the external harness, gate drives and transistor damping branches.',
           height=8.75,width=14.5)
    for x,i,label in [(.05,0,'1   /   Component side'),(.377,1,'2   /   First inner layer')]:
        ax=f.add_axes([x,.252,.264,.503])
        im=view(ax,grid,np.ma.masked_less(z[i],1.e-6),label,PowerNorm(.42,0.,.75,clip=True))
        ax.set_xlim(80.,115.)
        ax.set_ylim(60.,26.)
    scale(f,im,[.088,.173,.515,.018],'Sheet current (A/mm)   ·   scale ends at 0.75 A/mm',[0,.025,.1,.25,.5,.75])
    curve(f.add_axes([.710,.535,.246,.213]),d,'DC3','Farthest 1.5 µF capacitor   /   Motor A-U',2.,14.)
    curve(f.add_axes([.710,.152,.246,.213]),brake,'CHF','100 nF capacitor   /   First brake',10.,35.)
    (FOLDER/'maps').mkdir(exist_ok=True)
    save(f,FOLDER/'maps/induced.png')


if __name__=='__main__':
    draw()
