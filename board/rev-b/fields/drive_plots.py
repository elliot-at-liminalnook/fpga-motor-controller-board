"""Read the solved transistor terminals, avoiding resampling for the plots."""
import numpy as np

from figures import page,save,plt,INK,TEAL,QUIET
from drive_checks import fetch
from drive_cases import first
from desat import reference
from metal import FOLDER,digest

RUST='#b3371e'
AMBER='#b6780c'
NAVY='#214b88'


def decorate(ax,title,x,y):
    ax.set_title(title,loc='left',fontsize=12,pad=11)
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.grid(color='#dce4ed',linewidth=.6)
    ax.legend(frameon=True,facecolor='white',framealpha=.95,edgecolor='white',fontsize=9,loc='upper right')
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9)


def peak_pair(w,row):
    lower,upper=[int(np.argmax(w[s+'v'])) for s in ['L','H']]
    a=w['Lv'][lower]
    b=w['Hv'][upper]
    assert abs(a-row['lowerV'])<.0001 and abs(b-row['upperV'])<.0001
    assert abs(max(a,b)-row['maxV'])<.0001
    return lower,upper


def main():
    revision=digest()
    folder=FOLDER/'maps'
    folder.mkdir(exist_ok=True)
    data=fetch('first')
    inc=dict(first())
    f=page('Switching   /   Positive motor current',
        'The new gate network cuts the voltage spike',
        'One phase of motor A, +60 A at 60.3 V. Both cases return the diode charge abruptly. No avalanche model.',
        revision,'The red trace marks a potential failure. The model cannot predict the actual voltage once breakdown starts.')
    left=f.add_axes([.087,.541,.40,.232])
    right=f.add_axes([.565,.541,.39,.232])
    bottom=f.add_axes([.087,.151,.40,.235])
    last=f.add_axes([.565,.151,.39,.235])
    for key,lbl,col in [('old','15 Ω both ways',RUST),('sharp','51 Ω on, 3.3 Ω off, 3.3 nF',TEAL)]:
        tag='p_'+key+'_full'
        p=inc[tag]
        w=reference(tag,p)
        x,z=peak_pair(w,data[tag])
        t=w['t']-p.start
        peak=w['Lv'][x]
        zero=t[x]
        assert zero<p.width and t[z]>p.width
        left.plot(t,w['Lv'],c=col,lw=1.6,label=lbl)
        left.scatter(zero,peak,s=24,zorder=4,c=col)
        left.annotate(f'{peak:.1f} V',(zero,peak),xytext=(7,5),textcoords='offset points',fontsize=10,color=col)
        left.set_xlim(0.,660.)
        right.plot(t-p.width,w['Hv'],c=col,lw=1.6,label=lbl)
        right.set_xlim(0,420)
        peak=w['Hv'][z]
        right.scatter(t[z]-p.width,peak,s=24,zorder=4,c=col)
        right.annotate(f'{peak:.1f} V',(t[z]-p.width,peak),xytext=(6,8 if key=='sharp' else 4),
                       textcoords='offset points',fontsize=10,color=col)
    left.axhline(200.,color=QUIET,ls='--',lw=1)
    left.text(647.,193.,'200 V blocking limit',color=QUIET,va='top',ha='right',fontsize=9)
    left.set_ylim(-15,285)
    right.set_ylim(-5,122)
    decorate(left,'A   /   Idle switch during turn-on','Time from turn-on command (ns)','Drain to source (V)')
    decorate(right,'B   /   Active switch during turn-off','Time from turn-off command (ns)','Drain to source (V)')
    for key,label,c in [('sharp','Reference',TEAL),('tall','Stacked variations',NAVY),('loose','72 A and stronger clamp',RUST)]:
        tag='p_'+key+'_full'
        p=inc[tag]
        w=reference(tag,p)
        tt=w['t']-w['t'][np.argmax(w['Lv'])]
        bottom.plot(tt,w['Lgate'],color=c,lw=1.55,label=label)
        last.plot(tt,w['Lchannel'],color=c,lw=1.55,label=label)
    for a in [last,bottom]:
        a.set_xlim(-20,70)
    last.set_ylim(-.22,4.5)
    bottom.set_ylim(-2.,6.)
    decorate(bottom,'C   /   Gate voltage with revised parts','Time from idle switch voltage peak (ns)','Gate to source (V)')
    decorate(last,'D   /   Current through the idle channel','Time from idle switch voltage peak (ns)','Channel current (A)')
    save(f,folder/'gate-network.png')


if __name__=='__main__':
    main()
