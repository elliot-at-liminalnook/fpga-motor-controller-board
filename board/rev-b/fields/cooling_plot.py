"""Show matched power-stage fields with the same spatial and temperature axes."""
import csv
import json
import numpy as np
from matplotlib.patches import Rectangle
from figures import page,view,scale,save,Normalize,TEAL,QUIET
from cooling_options import MODES,OUTPUT,digest,Grid,sha


def plot():
    seal=json.loads((OUTPUT/'record-0.5.json').read_text())
    if seal['pcb']!=digest() or not all(sha(OUTPUT/k)==h for k,h in seal['outputs'].items()):
        raise ValueError('Recompute the cooling options')
    with (OUTPUT/'options-0.5.csv').open() as f:
        heat={(r['case'],float(r['rth_K_W'])):r for r in csv.DictReader(f)}
    trials=[('as_drawn',1.,'Base heatsink'),('airflow',1.,'With airflow'),('combined',.25,'Stronger cooling')]
    watts=float(heat['as_drawn',1.]['load_W'])
    fig=page('Cooling  /  both motors at 30 A','The switch stays hot even when the sensor reads cool',
             f'45 °C ambient   ·   {watts:.1f} W fixed loss at 20 kHz   ·   steady top copper, 0.5 mm grid   ·   '
             'dashes mark underside contact',
             digest(),'Calculated at stationary A-W and B-U hold. The connector stress case routes all module heat through its supply contacts.',
             height=9.,width=15.)
    norm=Normalize(45.,150.)
    with np.load(OUTPUT/'front-0.5.npz') as fields:
        for i,(case,k,name) in enumerate(trials):
            data=fields[case+'_'+str(k)]
            row=heat[case,k]
            left=.061+i*.309
            ax=fig.add_axes([left,.492,.265,.28])
            im=view(ax,Grid(pitch=.5),data,name,norm,xlab='',ylab='y (mm)' if i==0 else '')
            for l,t,r,b in MODES[case][0]:
                ax.add_patch(Rectangle((l,t),r-l,b-t,fill=False,edgecolor='white',ls='--',lw=.9))
            ax.set_xticks([0,75,150,225,294])
            close=fig.add_axes([left,.258,.265,.168])
            view(close,Grid(pitch=.5),data,'',norm,xlab='',ylab='y (mm)' if i==0 else '')
            close.set_xlim(215.,281.)
            close.set_ylim(47.,22.)
            close.plot(233.25,30.,'o',mec='white',mfc='none',ms=9)
            close.plot(255.5,39.65,'s',mec='white',mfc='none',ms=10)
            for x,y,txt in ((233.25,26.8,'TH301'),(255.5,45.,'Q301')):
                close.text(x,y,txt,fontsize=9,ha='center',color='white',weight='bold')
            fig.text(left,.192,f"Q301    {float(row['Q301_C']):.1f} °C        TH301    {float(row['TH301_C']):.1f} °C",
                     fontsize=11,color=TEAL,weight='bold')
            fig.text(left,.158,f"{k:g} °C/W   ·   exposed faces {row['air_W_m2K']} W/(m²·K)",color=QUIET)
    scale(fig,im,[.693,.12,.256,.013],'',[45.,65.,85.,110.,130.,150.])
    fig.text(.581,.119,'Board temp. (°C)',fontsize=10,color=QUIET)
    fig.text(.061,.111,'Detail shows motor A, phase W. Values are land averages. Axes in mm.',color=QUIET)
    save(fig,OUTPUT/'cooling.png')


if __name__=='__main__':
    plot()
