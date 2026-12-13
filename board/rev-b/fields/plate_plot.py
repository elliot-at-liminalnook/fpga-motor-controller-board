"""Plot matched full-board H thermal results. No per-panel color rescaling."""
import json
from pathlib import Path
import sys

import numpy as np
from matplotlib.patches import Rectangle
from figures import page, view, scale, save, INK, QUIET, TEAL, FIRE, Normalize
from mapping import Grid
from plate import RECTS, digest


def read(path):
    return json.loads(path.read_text())


def plot(base,aux):
    original=read(base/'main_30_0.5.json')
    observed=read(aux/'steady.json')
    assert original['board']==observed['board']==digest()
    result=original['steady']
    independent=next(d for d in observed['grid'] if d['pitch_mm']==.25)['cases']
    q=original['total_W']
    f=page('Cooling  /  dual 30 A',
           'The switches run hotter than the nearby sensors',
           f'Both motors holding  ·  {q:.1f} W modeled on the board  ·  45 °C air  ·  '
           'top copper at equilibrium  ·  same color scale',
           digest(),'PoeAlex, KiCad Thermal Sim 0.6.1, MIT  ·  7bea4ef  ·  '
           'github.com/PoeAlex/KiCad_Thermal_Sim  ·  Unmodified solver, supplied losses and contacts',
           height=10.7,width=14.6)
    norm=Normalize(45.,160.)
    for col,(path,title) in enumerate([('frame','Frame  ·  2 °C/W'),('sink','Heatsink  ·  1 °C/W')]):
        for row in range(2):
            if row==0:
                name='Primary'
                pitch=.5
                arr=np.load(base/f'main_30_0.5_{path}.npz')['celsius']
                peaks=result[path]['banks_C']
            else:
                name='KiCad Thermal Sim'
                pitch=.25
                arr=np.load(aux/f'30_0.25_native_{path}_0.npz')['T']
                peaks=independent[f'native_{path}_0']['banks_C']
            ax=f.add_axes([.072+.318*col,.514-.354*row,.264,.277])
            im=view(ax,Grid(pitch=pitch),arr[0],name+'   /   '+title,norm,FIRE,'','y (mm)' if not col else '')
            ax.title.set_fontsize(11.5)
            ax.set_title(name+'   /   '+title,loc='left',fontsize=11,pad=8)
            for (l,t,r,b),peak in zip(RECTS,peaks):
                ax.add_patch(Rectangle((l,t),r-l,b-t,facecolor='none',edgecolor='white',
                                       linewidth=.8,linestyle='--'))
                yy=18 if t<100 else 228
                ax.text(214,yy,f'{peak:.1f} °C',ha='center',va='center',color='white',fontsize=9.,
                        weight='bold',bbox=dict(boxstyle='round,pad=.23',facecolor=INK,edgecolor='none'))
            ax.set_xticks([0,100,200,294])
            ax.set_yticks([0,60,120,180,242])
            ax.tick_params(labelsize=8)
    scale(f,im,[.091,.111,.530,.013],'Top copper temperature (°C)',[45,65,85,105,125,145,160])
    f.text(.687,.768,'How to read the maps',fontsize=14,weight='bold')
    f.text(.687,.738,'Labels show the hottest copper on each\nmotor bank. Dashed outlines mark the\ninsulated rear contact strips. Both use the\nsame 1 mm interface and 200 g body.',
           va='top',linespacing=1.55,fontsize=11,color=QUIET)
    f.text(.687,.581,'Motor B  /  phase U',fontsize=14,weight='bold')
    f.text(.687,.548,'Primary calculation, mean land temperature',color=QUIET,fontsize=10.)
    for k,x in [('frame',.855),('sink',.939)]:
        f.text(x,.503, 'Frame' if k=='frame' else 'Sink',ha='right',weight='bold',color=TEAL)
    for row,(label,key) in enumerate([('Switch Q401','BU.QH'),('Sensor TH401','BU.TEMP')]):
        y=.466-.037*row
        f.text(.687,y,label)
        for k,x in [('frame',.855),('sink',.939)]:
            f.text(x,y,f"{result[k]['probes_C'][key]:.1f} °C",ha='right')
    f.text(.687,.358,'Why the hold remains',fontsize=14,weight='bold')
    f.text(.687,.327,'The sensor can remain cool while the\nswitch pad overheats. The die temperature\nneeds a package model and validation.\n\nThe module heat path is uncertain. The\nmodel applies its loss at the connectors.\nSee the full study for grid sensitivity.',
           va='top',linespacing=1.55,fontsize=11,color=QUIET)
    save(f,base/'cooling.png')


if __name__=='__main__':
    plot(*map(Path,sys.argv[1:]))
