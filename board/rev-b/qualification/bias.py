"""Read differential capacitance from exact-code YAGEO/KEMET maker simulations.

The printed axes below were inspected independently of the board and the
earlier primary models. These quantities are illustrative, not life guarantees.
"""
from pathlib import Path
import json
import re
import subprocess
import tempfile
import numpy as np
from PIL import Image
from inventory import OUT,ROOT,digest,table,write

# p2 embedded image number, 0% y, final tick y, drop %, final x tick, tick V
# Native embedded 640 x 480 coordinates from the top left, origin x=79.5.
# The KEMET axis stops before nameplate voltage. Never extrapolate.
AXES={
 'C0805J104K1RACAUTO':(7,34,419,80,515,90),
 'C1210J155K1RACAUTO':(7,34,416,80,515,90),
 'C1206C102KGRACTU':(7,34,410,80,515,1800),
 'CC0603KRX7R8BB105':(7,35,407,80,559,25),
 'CC0603KRX7R9BB103':(6,41,410,30,559,50),
 'CC0603KRX7R9BB104':(7,39,402,60,559,50),
 'CC0603KRX7R9BB153':(6,64,413,20,559,50),
 'CC0603KRX7R9BB222':(6,137,394,5,559,50),
 'CC0603KRX7R9BB332':(6,43,426,25,559,50),
 'CC0603KRX7R9BB333':(6,36,419,60,559,50),
 'CC0603KRX7R9BB473':(6,34,366,50,559,50),
 'CC0805KKX7R6BB475':(7,52,422,70,559,10),
 'CC0805KKX7R7BB106':(7,34,405,80,559,16),
 'CC0805KKX7R8BB225':(7,34,405,70,559,25),
 'CC1210KKX7R0BB225':(7,34,406,80,559,100),
 'CC1210KKX7R8BB226':(7,46,413,80,559,25),
}


def graph(d):
    name=d['code']
    pdf=ROOT/d['path']
    if digest(pdf)!=d['sha256'] or d['coefficient']!='X7R':
        raise ValueError('Mismatched drawing '+name)
    with tempfile.TemporaryDirectory() as td:
        src=Path(td)/'fig'
        subprocess.run(['pdfimages','-f','2','-l','2','-png',pdf,src],check=True,capture_output=True)
        k=AXES[name][0]
        with Image.open(str(src)+f'-{k:03}.png') as im:
            rgb=np.asarray(im.convert('RGB'),int)
        return recover(rgb,AXES[name])


def recover(rgb,axes):
    _,zero,limit,drop,xlast,vlast=axes
    if rgb.shape!=(480,640,3):
        raise ValueError('Native axes changed')
    gray=(rgb[:,:,0]<200)&(rgb[:,:,0]==rgb[:,:,1])
    for y in [zero,limit]:
        if gray[y,79:560].sum()<280:
            raise ValueError(f'Missing grid row {y}')
    if gray[34:431,xlast].sum()<225 or not (limit>zero and drop>0 and vlast>0):
        raise ValueError('Missing tick or inverted scale')
    blue=(rgb[:,:,2]-rgb[:,:,0])>45
    # Right-hand frame x=559 obscures the last pixel on several sheets.
    # Exclude the boundary itself and reject requests beyond the last sample.
    cols=np.arange(80,min(559,xlast+1))
    pos=[]
    for x in cols:
        y=np.flatnonzero(blue[30:434,x])+30
        if not len(y) or y[-1]-y[0]>18:
            raise ValueError('Trace missing or ambiguous at '+str(x))
        pos.append((y[0]+y[-1])*.5)
    scale=.01*drop/(limit-zero)
    retention=1.-(np.array(pos)-zero)*scale
    voltage=(cols-79.5)*vlast/(xlast-79.5)
    if not (abs(retention[0]-1.)<.01 and min(retention)>0. and max(retention)<1.1):
        raise ValueError('Nonphysical curve')
    return dict(x_V=[0.,*voltage.tolist()],fraction=[1.,*retention.tolist()],pixel=scale)


def interpolate(curve,v):
    x,y=[curve[k] for k in ['x_V','fraction']]
    if not 0.<=v<=x[-1]:
        raise ValueError('Outside maker plot')
    nominal=float(np.interp(v,x,y))
    # Sensitivity to digitizing, separate from tolerance and temperature.
    step=(x[-1]-x[-2])*2
    delta=max(abs(nominal-np.interp(v+t,x,y)) for t in [-step,step])+3*curve['pixel']
    return nominal,float(delta)


def voltage(f):
    top,bot=(p['net'] for p in sorted(f['pads'],key=lambda q:q['pin']))
    top=re.sub('^[AB][UVW]_','X_',top)
    if top in ('LINK','X_DAMP'):
        return 50.4,60.3,'full pack and elevated link scenario'
    if top=='X_FLOAT':
        return 2.5*(1.+51.1/10.),16.5,'single output feedback divider, upper trial'
    if top=='DRV15':
        return 1.2*(1.+590./49.9),16.5,'feedback divider before ripple, upper trial'
    if top=='SAFE12':
        return 1.2*(1.+453./49.9),13.,'feedback divider before ripple, upper trial'
    if top=='X_VAUX':
        return 15.275,16.5,'ignore resistor drop to screen the local input'
    if top in ('5V','CAN_5V','X_V5ISO','A_SENSOR5','B_SENSOR5'):
        return 5.,5.25,'5 V rail and +5% trial'
    if top in ('3V3','PHY_3V3','MOD_3V3','JTAG_REF'):
        return 3.3,3.465,'logic feed and +5% trial'
    if top=='CHASSIS':
        return 0.,60.3,'unknown chassis voltage, common ground and link tests only'
    if top.endswith('_RIP'):
        return 0.,1.,'AC injection around output, low DC bias assumption'
    if top.endswith('_BST'):
        return 5.,8.,'bootstrap differential, check actual regulation and ripple'
    if top=='X_TRIP_REF':
        return 0.,.5,'trip reference range trial'
    if top.endswith('REF25'):
        return 2.5,2.525,'nominal reference and +1% trial'
    if re.fullmatch(r'X_TEMP|[AB]_(KEY|MOTOR_TEMP|TEST_RC|TIME_R)|DC_SS|TH_(HI|LO)|'
                   r'SENS[AB]_(CF[456]|TF[012]|DECAP|SENS5)|CT_[RT]',top):
        return 0.,3.465,'signal or internal node, zero and logic scale screen only'
    raise ValueError('New X7R use '+top+' / '+bot)


def solve(board,sheets,folder):
    keys={k for k,s in sheets.items() if s['coefficient']=='X7R'}
    if keys!=set(AXES):
        raise ValueError('Review changed curves '+str(keys^set(AXES)))
    curves={k:graph(sheets[k]) for k in sorted(keys)}
    write(folder/'bias-curves.json',curves)
    points=[]
    for ref,f in sorted(board.items()):
        code=f['mpn']
        if code not in keys:
            continue
        sheet=sheets[code]
        nominal=sheet['nominal']*1.e6
        main,upper,kind=voltage(f)
        a,t=interpolate(curves[code],main)
        b,u=interpolate(curves[code],upper)
        points.append(dict(ref=ref,use=f['function'],mpn=code,nominal_uF=round(nominal,6),
                           assumption=kind,reference_V=round(main,5),model_uF=round(a*nominal,7),
                           digitization_uF=round(t*nominal,7),reference_pct=round(a*100.,2),
                           trial_V=upper,trial_uF=round(b*nominal,7),trial_digitization_uF=round(u*nominal,7),
                           trial_pct=round(100.*b,2),p2_source_sha256=sheet['sha256']))
    table(folder/'bias.csv',points)
    print(len(keys),'exact part curves,',len(points),'X7R placements. Manufacturer simulations only.')
    return points


if __name__=='__main__':
    folder=OUT/'live'
    solve(json.loads((folder/'board.json').read_text()),json.loads((folder/'chip-sources.json').read_text()),folder)
