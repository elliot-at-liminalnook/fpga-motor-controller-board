"""Inspect actual TDK mounting and compare complete banks, no substitutions.

Leave the installed BOM and the installed-part spectrum calculations intact.
Use the same capacitance and resistance ratios for each candidate bank.
"""
from dataclasses import replace
import math
from pathlib import Path
import subprocess

from bank_spectrum import study
from bank_cycle import Scenario
from bank_ports import CAN,CAPS,population
from inventory import digest,BOARD,ROOT,table,write,rows
from part_evidence import HERE,LIVE,need,sets,verify_sha,read,observe

# TDK B40910 01/2025, pp. 5, 9, 10. Dimensions and ratings appear in
# separate tables. Check ordering suffix for the vibration-resistant foot.
TALL='B40910A0117M100'
CANDIDATES={CAN:(100.,.022,3.2,12.8,1.7,13.8,400),TALL:(110.,.016,4.1,16.8,2.2,17.6,250)}


def documents(path):
    def page(n):
        v=subprocess.check_output(['pdftotext','-f',str(n),'-l',str(n),'-layout',path,'-'],text=True)
        return [' '.join(row.split()) for row in v.splitlines()]
    outline,order,reel=map(page,[5,9,10])
    need('100 = for vibration resistant design' in order and
         any('80 V DC' in r for r in order),'Wrong B40910 suffix or voltage')
    # The June 2026 page has an explicit empty 135 °C column for
    # 80 V. The earlier copy leaves a blank cell. Neither specifies
    # a 135 °C rating on this part.
    missing=' –' if any(s.endswith('9 6/26') for s in order) else ''
    if missing:
        need(any('125 °C1) 135 °C1)' in s for s in order),'Temperature columns')
    for code,(cap,esr,rated,h,g,pocket,count) in CANDIDATES.items():
        matched=f'{cap:g} 10 x {h-.3:.1f} | 10 x {h:.1f} {esr:.3f} {rated:.1f}{missing} {code[:-3]}***'
        need(matched in order and f'10 {h} {g}' in outline,'Different TDK characteristics '+code)
        need(any(f'{pocket} {count} ' in s for s in reel),'Check carrier '+code)


def orientation(p):
    need(p['mpn']==CAN and p['side']=='top' and not p['dnp'] and len(p['pads'])==2,
         'Unexpected capacitor '+p['ref'])
    theta=math.radians(p['deg'])
    sites={}
    for a in p['pads']:
        sign={'1':-1,'2':1}[a['pin']]
        # The vibration base uses two 4.40 by 4.70 lands with a 3.90 gap.
        x=sign*(3.90+4.40)/2.
        expected=p['x']+x*math.cos(theta),p['y']-x*math.sin(theta)
        need(a['net']==('LINK' if sign<0 else 'GND') and a['shape']=='RECT' and
             a['xywh']==[x,0.,4.40,4.70] and math.dist(expected,(a['x'],a['y']))<1.e-6,
             'Confirm polarity or land '+p['ref'])
        sites[a['pin']]=a
    neg=sites['2']
    pos=sites['1']
    dx,dy=neg['x']-pos['x'],neg['y']-pos['y']
    # The p10 signs sit at the left of the illustration. The minus is ABOVE
    # the plus, toward the sprocket holes. Rotate that vector to the right
    # (270 degrees counterclockwise) for the unrotated board footprint.
    sign='right' if dx>0 else 'left'
    need(abs(dy)<1.e-6 and abs(abs(dx)-8.3)<1.e-6,'Check unhandled placement angle')
    return dict(ref=p['ref'],mpn=CAN,voltage_mark='K',negative_mark=sign,
                positive_x_mm=pos['x'],positive_y_mm=pos['y'],negative_x_mm=neg['x'],
                negative_y_mm=neg['y'],drawing_ccw_deg=(270.+p['deg'])%360)


def specs(code):
    cap,esr,ref,h,m,pocket,count=CANDIDATES[code]
    n=len(CAPS)
    return dict(mpn=code,installed=code==CAN,sites=n,max_height_mm=round(h+.3,2),
                approximate_mass_g=round(n*m,3),nominal_bank_uF=n*cap,
                at_50V4_J=.5*n*cap*1.e-6*50.4**2,headroom_to_58V05_J=.5*n*cap*1.e-6*(58.05**2-50.4**2),
                ripple_A_100k_125C=ref,max_esr_mOhm_100k_20C=esr*1000.,reel_count=count)


def trials(code):
    c,r,*_=CANDIDATES[code]
    base=Scenario(cap_uF=c,esr=r,corner_cap=c*1.2,corner_esr=r*.5)
    low=replace(base,label='stacked',load=.81,loop_uH=.5,cap_uF=c*.8,corner='D1.CL')
    age=replace(base,label='mixed_life',corner='D1.CL',cap_uF=c*.56,esr=r*2.,corner_esr=r)
    fast=replace(low,label='mixed_life_fast',cap_uF=c*.56,esr=r*2.)
    return [base,low,age,fast]


def run():
    board,_=observe(LIVE)
    path=ROOT/read(HERE/'maker-sources.json')['tdk_b40910']['path']
    verify_sha(path,'8823bcdeaf30bc9437b85aa94916347ce8de74d6332075a94296057146174e3c')
    documents(path)
    latest=read(HERE/'maker-online.json')['b40910-current']
    current=ROOT/latest['path']
    verify_sha(current,latest['source_sha256'])
    documents(current)
    population(read(LIVE/'board.json'))
    mounted=[orientation(p) for ref,p in sorted(read(LIVE/'board.json').items()) if p['mpn']==CAN]
    inputs=[LIVE/'board.json',path,current,HERE/'maker-online.json',HERE/'maker-sources.json',Path(__file__).resolve(),LIVE/'bank-spectrum.json']
    for key,sha in read(LIVE/'bank-spectrum.json')['inputs'].items():
        source=(HERE if key.endswith('.py') else LIVE)/key
        verify_sha(source,sha)
        inputs.append(source)
    history={(x['label'],float(x['regen_A']),x['ref']):float(x['ac_A']) for x in rows(LIVE/'bank-spectrum.csv')}
    inputs.append(LIVE/'bank-spectrum.csv')
    results=[]
    for k in CANDIDATES:
        for q in trials(k):
            for i in (30.,90.):
                batch=study(q,i)
                sets([v['ref'] for v in mounted],[x['ref'] for x in batch],'Bulk locations')
                if k==CAN:
                    for x in batch:
                        need(abs(history[q.label,i,x['ref']]-x['ac_A'])<1.e-7,'Installed comparison differs')
                peak=max(batch,key=lambda a:a['ac_A'])
                fine=study(q,i,.05)
                delta=max(abs(a['ac_A']-b['ac_A']) for a,b in zip(batch,fine,strict=True))
                need(delta<=.01,'A time step changes a capacitor by more than 10 mA')
                rec=dict(**specs(k),trial=q.label,regen_A=i,ESR_loss_W=sum(d['model_esr_W'] for d in batch),
                         highest_ripple=peak['ref'],ac_A=peak['ac_A'],Hz=peak['dominant_Hz'],
                         below10k_share=peak['below10k_share'],volts=peak['branch_max_V'],refinement_A=delta)
                results.append(rec)
                print(k,q.label,i,peak['ref'],round(peak['ac_A'],5),'A',round(rec['ESR_loss_W'],5),'W')
    output={'bank-choices.csv':results,'bank-polarity.csv':mounted}
    for f,row in output.items():
        table(LIVE/f,row)
    need(board==digest(BOARD),'Board changed')
    write(LIVE/'bank-choices.json',dict(board_sha256=board,inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},
          files={f:digest(LIVE/f) for f in output},ratings=CANDIDATES,source='TDK B40910 Jan 2025 and June 2026 pp. 5, 9, 10',
          scope='Separate unfitted whole-bank comparison. Excludes switching frequency ripple, fit and pulse qualification.'))


if __name__=='__main__':
    run()
