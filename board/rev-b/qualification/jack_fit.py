"""Inspect the 16 J2401 holes and the panel tolerance budget.

The printed dimensions control. Compare separately to the vector linework.
Maximum metal and boss cross sections are not given. Compute the envelopes
that would fit rather than inferring a pin specification from artwork.
"""
import math
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import numpy as np

from inventory import BOARD,ROOT,digest,table,write
from part_evidence import HERE,LIVE,read,need,verify_sha


ORDER='7499010121A'
SOURCE='W7499010121A-drawing'
# Coordinates in the top view of Würth 003.001 p1. Positive vertical
# toward the opening. Origin halfway between the two locating bosses.
def holes():
    for n in range(1,9):
        yield str(n),(4.5-n)*1.27,(-8.89 if n%2 else -6.35),.90,'signal'
    for n,h in enumerate((10.93/2,5.85/2,-5.85/2,-10.93/2),9):
        yield str(n),h,-13.72,1.02,'LED'
    for side in (1,-1):
        yield 'SH',8.*side,-3.05,1.60,'shield'
        yield '',11.43/2*side,0.,3.25,'locator'


def vectors(doc):
    # Use the published 1:1 scale and the PDF transformation. Do not
    # fit a scale or infer a diameter from the board under test.
    with tempfile.TemporaryDirectory() as tmp:
        svg=Path(tmp)/'jack.svg'
        subprocess.run(['pdftocairo','-svg','-f','1','-l','1',str(doc),str(svg)],check=True)
        root=ET.parse(svg).getroot()
    chain=[]
    sites=[]
    for a in root.iter():
        if not a.tag.endswith('}path') or a.get('stroke-width')!='0.72':
            continue
        q=a.get('d').split()
        if len(q)!=6 or q[0]!='M' or q[3]!='L':
            continue
        m=np.array(list(map(float,a.get('transform')[7:-1].split(',')))).reshape((3,2))
        p=np.array([float(q[k]) for k in (1,2,4,5)]).reshape((2,2))@m[:2]+m[2]
        if not (510.<p[0,0]<691. and 35.<p[0,1]<186.):
            continue
        if chain and math.dist(p[0],chain[-1])<.002:
            chain.append(p[1])
        else:
            chain=list(p)
        if len(chain)>6 and math.dist(chain[0],chain[-1])<.002:
            t=np.array(chain[:-1])
            center=(t.min(0)+t.max(0))/2
            scale=math.sqrt(abs(np.linalg.det(m[:2])))*72./25.4
            sites.append((*center,*(np.ptp(t,axis=0)/scale),scale))
            chain=[]
    pegs=[s for s in sites if s[2]>3.]
    need(len(pegs)==2 and len(sites)==16,'Recheck page 1 hole vectors')
    x0,y0=np.mean(np.array(pegs)[:,:2],axis=0)
    return [((x-x0)/scale,(y-y0)/scale,w,h) for x,y,w,h,scale in sites]


def remaining(hole,offset):
    """Inscribed circular section at the minimum bore. No deformation."""
    need(offset>=0 and hole>.1,'Unsupported bore or offset')
    return max(0.,hole-.10-2*offset)


def lateral(yaw_deg,offset,aperture=16.60):
    """Bound intrusion of the outer nose corner from the boss midpoint.

    Allow the maximum 16.35 mm shell across the full 11.05 mm reach.
    The lateral offset is the TOTAL between those datums at assembly.
    """
    need(0<=yaw_deg<=3. and offset>=0,'Invalid panel case')
    t=math.radians(yaw_deg)
    span=16.35*math.cos(t)/2.+11.05*math.sin(t)+offset
    return dict(yaw_deg=yaw_deg,offset_mm=offset,cutout_mm=aperture,side_mm=(aperture-.10)/2.-span,
                required_width_mm=2.*span+.10)


def compare(part,linework):
    need(part['mpn']==ORDER and part['deg']==0. and not part['dnp'] and len(part['pads'])==16,'J2401 package changed')
    pads=list(part['pads'])
    vec=list(linework)
    result=[]
    # Take datum from pin 1. The drawing faces down, the product faces east.
    origin=part['x']+8.89,part['y']+8.89/2
    for pin,h,v,d,family in holes():
        x=origin[0]+v
        y=origin[1]-h
        i=min(range(len(pads)),key=lambda j:math.dist((x,y),(pads[j]['x'],pads[j]['y'])))
        p=pads.pop(i)
        need(p['pin']==pin and p['shape']==('RECT' if pin=='1' else 'CIRCLE') and
             math.dist((x,y),(p['x'],p['y']))<.00051 and max(abs(q-d) for q in p['drill'])<.00051,
             'Jack hole position, size or identity '+str(pin))
        j=min(range(len(vec)),key=lambda i:math.dist((h,v),vec[i][:2]))
        u,w,dx,dy=vec.pop(j)
        deviation=math.dist((h,v),(u,w))
        # A ten-segment circle can lose 4.9% across flats. Bound the
        # diameter by the larger of the two spans. The raster is unused.
        need(deviation<.10 and abs(max(dx,dy)-d)<.065,'Check jack pattern linework')
        values=dict(ref='J2401',pin=pin,group=family,h_mm=h,v_mm=v,x_mm=x,y_mm=y,nominal_mm=d,
                    min_mm=d-.10,sketch_h_mm=u,sketch_v_mm=w,sketch_w_mm=dx,sketch_d_mm=dy,
                    sketch_delta_mm=deviation,max_section_at50_mm=remaining(d,.050),
                    max_section_at100_mm=remaining(d,.10),max_section_at150_mm=remaining(d,.15))
        result.append(values)
    need(not pads and not vec,'Check all jack holes')
    return result


def run():
    rev=digest(BOARD)
    source=read(HERE/'maker-sources.json')[SOURCE]
    pdf=ROOT/source['path']
    verify_sha(pdf,source['sha256'])
    need(read(LIVE/'reconciliation.json')['board_sha256']==rev,'Stale jack inventory')
    part=read(LIVE/'board.json')['J2401']
    evidence=compare(part,vectors(pdf))
    # The second opening is an enclosure option. No enclosure selected.
    windows=[lateral(y,d,a) for a in (16.6,16.8) for y in (0.,.10,.25,.50,1.) for d in (0.,.025,.05,.10)]
    report=read(LIVE/'model-gaps.json')
    need(report['board_sha256']==rev and abs(windows[0]['side_mm']-report['jack']['side_at_max_body_mm'])<1.e-6,
         'Independent cutout check')
    files={}
    for key,items in [('jack-holes',evidence),('jack-panel',windows)]:
        f=LIVE/(key+'.csv')
        table(f,items)
        files[f.name]=digest(f)
    inputs=[HERE/'jack_fit.py',HERE/'maker-sources.json',pdf,LIVE/'board.json',LIVE/'model-gaps.json']
    need(digest(BOARD)==rev,'Jack changed during check')
    write(LIVE/'jack-fit.json',dict(board_sha256=rev,mpn=ORDER,sheet=source,files=files,
        inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},count=len(evidence),
        scope='Würth 003.001 p1 printed dimensions govern. No pin envelopes, hole capability, shield deformation or enclosure supplied.'))
    print('Jack holes',len(evidence),'art deviations mm by group',
          {k:round(max(p['sketch_delta_mm'] for p in evidence if p['group']==k),5)
           for k in ('LED','signal','shield','locator')})
    print('Panel side space at 0.25 degree, 0.05 mm',lateral(.25,.05))


if __name__=='__main__':
    run()
