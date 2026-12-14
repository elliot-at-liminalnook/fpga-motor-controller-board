"""Check the Ethernet shield path, capacitor wash access and adjacent copper.

The enclosure, shield connection, insulation category and external transient
spectrum remain open. Voltage ramps here are diagnostic stimuli only.
"""
import math
import sys

import shapely as s

from inventory import ROOT,DESIGN,HERE,BOARD,OUT,table,digest,write
from part_evidence import need,read,verify_sha

sys.path.insert(0,str(DESIGN/'fields'))
from metal import CACHE,LAYERS,Cache,polys

CAP='C1206C102KGRACTU'
JACK='7499010121A'
CHIP='C2412'
TERMINALS={'CHASSIS':[(CHIP,'1'),('J2401','8'),('J2401','SH'),('J2401','SH')]}
# Use the width suggested by KEMET C1010 p23. Length is our trial equal to
# maximum body width. Centered on the actual land axis. All values in mm.
CLEAN=s.box(283.,131.6,284.,133.4)
RELIEF=s.box(282.3,130.8,284.2,134.2)
WINDOW=(277.,109.,294.,136.)
NAMES=('shield-layers','shield-near','shield-steps')


def assignments(parts):
    a,b=parts[CHIP],parts['J2401']
    need((a['mpn'],a['dnp'],a['function'],a['x'],a['y'],a['deg'])==
         (CAP,False,'ETH.SH',283.5,132.5,180.),'Shield capacitor position')
    need(b['mpn']==JACK and not b['dnp'] and b['function']=='ETH.J','Wrong jack')
    need(sorted((k,q['pin']) for k,t in parts.items() for q in t['pads'] if q['net']=='CHASSIS')
         ==sorted(TERMINALS['CHASSIS']),'Unexpected chassis connection')
    # Land and gap expectations from KEMET C1010 Table 3, density B.
    for pin,net,x in [('1','CHASSIS',285.),('2','GND',282.)]:
        p,=[q for q in a['pads'] if q['pin']==pin]
        need(p['net']==net and p['x']==x and p['y']==132.5 and p['xywh'][2:]==[1.15,1.8]
             and p['shape']=='RECT' and p['mask_margin_mm']==.025,'Incorrect filter pad')
    need(len(a['pads'])==2,'Extra pad at shield capacitor')


def references(folder):
    chips=folder/'chip-sources.json'
    spec=read(chips)[CAP]
    maker=HERE/'maker-sources.json'
    jack=read(maker)['W7499010121A-drawing']
    need((spec['nominal'],spec['DC_limit_V'],spec['tolerance'],spec['coefficient'])==
         (1.e-9,2000,'10%','X7R'),'Check exact high voltage component')
    need(spec['dims_mm']==dict(L=[3.,3.4],W=[1.4,1.8],T=[1.05,1.35],B=[.25,.75]),'High voltage envelope')
    family=spec['land_source']
    need(family['revision']=='2026-03-03' and 'C1010' in family['url'] and
         jack['revision']=='Würth 003.001 2024-07-26','Wrong drawing revision')
    records=[]
    inputs=[chips,maker]
    for src,page in [(spec,'p1'),(family,'pp9 and 23'),(jack,'p2 schematic')]:
        pdf=ROOT/src['path']
        verify_sha(pdf,src['sha256'])
        inputs.append(pdf)
        records.append(dict(url=src['url'],revision=src['revision'],location=page,sha256=src['sha256']))
    return inputs,records


def ramp(external_nF,rise_ns,volts,bridge):
    """Linear capacitor currents for two explicit shield connections.

    The floating ideal divider assumes that the far side of the jack's
    internal capacitor is driven and ignores the internal resistance. It
    bounds neither contact transients nor the magnetics.
    """
    need(all(math.isfinite(a) and a>0. for a in (external_nF,rise_ns,volts)),'Invalid shield pulse')
    if bridge=='shield':
        pin=volts
    elif bridge=='isolated_plates':
        pin=volts*1./(external_nF+1.)  # nominal 1 nF internal
    else:
        raise ValueError('Unknown shield fixture')
    charge=external_nF*pin
    return dict(drive=bridge,source_V=volts,rise_ns=rise_ns,C_nF=external_nF,external_V=pin,
                internal_V=volts-pin if bridge!='shield' else None,
                end_charge_nC=charge,ideal_A=charge/rise_ns,stored_external_uJ=.0005*charge*pin)


def nearest(net,shape,other,layer):
    gap=shape.distance(other)
    a,b=s.shortest_line(shape,other).coords[0],s.shortest_line(shape,other).coords[-1]
    return dict(layer=layer,net=net,gap_mm=gap,shield_x=a[0],shield_y=a[1],other_x=b[0],other_y=b[1])


def separation(ch,ground,variant,layer):
    need(not ch.is_empty and not ground.is_empty,'Missing shield or ground')
    return dict(layer=layer,variant=variant,shield_slot_mm2=ch.intersection(CLEAN).area,
                slot_to_shield_mm=ch.distance(CLEAN),slot_to_GND_mm=ground.distance(CLEAN),
                shield_to_GND_mm=ch.distance(ground))


def copper(cache):
    island=cache.read('CHASSIS')
    ground=cache.read('GND')
    spot=cache.read('CHASSIS').pads[CHIP+'.1']
    back=ground.pads[CHIP+'.2']
    need(abs(spot.distance(back)-1.85)<1.e-6,'Shield pad gap')
    rows=[]
    near=[]
    key=[]
    for i,layer in enumerate(LAYERS):
        conductor=island.layers[i]
        cut=conductor.difference(RELIEF)
        need(len(list(polys(cut)))==len(list(polys(conductor))),'Trial splits shield island')
        if i==0:
            need(spot.difference(cut).area<1.e-8,'Trial clips shield pad')
        for name,foil in [('board',conductor),('cutback',cut)]:
            rows.append(dict(**separation(foil,ground.layers[i],name,layer),removed_mm2=conductor.area-foil.area))
        key.append((layer,conductor,cut))
    bbox=s.box(*WINDOW)
    for net in cache.many():
        if net.net=='CHASSIS':
            continue
        for (layer,copper,cut),other in zip(key,net.layers,strict=True):
            if other.is_empty or other.distance(bbox)>1.5:
                continue
            if other.intersection(RELIEF).area>1.e-9:
                # The trial pullback removes CHASSIS only. No omission from
                # the opposing GND pad, or from any other routed net.
                need(not other.intersects(CLEAN),'Other metal in cleaning window')
            if copper.distance(other)<=1.5:
                near.append(dict(**nearest(net.net,copper,other,layer),trial_mm=cut.distance(other)))
    for x,y,diameter,*_ in [*cache.header['holes'],*[b for n in cache.nets.values() for b in n['barrels']]]:
        need(s.Point(x,y).distance(CLEAN)>diameter/2.,'Unmodeled hole under or close to C2412')
    near.sort(key=lambda r:(r['gap_mm'],r['layer'],r['net']))
    return rows,near


def run(folder):
    source=folder/'board.json'
    assignments(read(source))
    inputs,refs=references(folder)
    c=Cache()
    grid,near=copper(c)
    studies=[ramp(cap,rise,60.3,name) for cap in (.9,1.,1.1) for rise in (10.,1000.,1.e6)
             for name in ('shield','isolated_plates')]
    files={}
    for label,trial in zip(NAMES,[grid,near,studies],strict=True):
        dst=folder/(label+'.csv')
        table(dst,trial)
        files[dst.name]=digest(dst)
    least=min(near,key=lambda n:n['trial_mm'])
    inputs.extend([source,BOARD,CACHE,DESIGN/'fields/metal.py',HERE/'shield_contact.py'])
    write(folder/'shield.json',dict(board_sha256=c.header['sha256'],files=files,references=refs,
              inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},first=near[0],
              proposal=least,window_mm=CLEAN.bounds,relief_mm=RELIEF.bounds,cap=CAP,jack=JACK,
              status='unverified installation',scope='Same-layer copper before drilling. No insulation, surge or process rating.'))
    print('Shield nearest',near[0],flush=True)
    print('After cutback',least['layer'],least['net'],least['trial_mm'],'mm')
    print('Area under 1 mm cleaning trial',[(r['layer'],round(r['shield_slot_mm2'],4))
                                            for r in grid if r['variant']=='board'])


if __name__=='__main__':
    run(OUT/'live')
