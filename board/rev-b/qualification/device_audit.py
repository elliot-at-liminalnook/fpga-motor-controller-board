"""Check every remaining order code against drawing and design obligations."""
from collections import Counter
import json
import math
import sys

from inventory import BOARD,DESIGN,ELEC,OUT,digest,table,write
from devices import DEVICES,sources
from device_connections import requirements,verify,FET,SOCKET,JACK,SHUNT,BULK
from ti_audit import compare_shapes,mismatch
import module_audit

sys.path.insert(0,str(DESIGN/'independent'))
from drawings import pattern

NTC='B57330V2103F260'
BAT='BAT54H,115'
RECTIFIER='V10P10-M3/86A'
LIMIT=.000501  # Half a micrometer for nominal local mounting dimensions.


def ntc(contacts):
    """TDK p18 gives upper limits. It does not specify a nominal land."""
    problems=[]
    overlaps=[]
    for n,d in [('1',-1),('2',1)]:
        x,y,w,h=contacts[n]['xywh']
        lo,hi=d*x-w/2,d*x+w/2
        if w>1.+LIMIT or h>1.+LIMIT or hi>1.5+LIMIT or lo<=0 or abs(y)>LIMIT:
            problems.append('NTC pad maximum or placement')
        # TDK 0603 p2. Minimum plated electrode 0.20. Worst of each
        # extreme while the component is centered over the pattern.
        overlaps.extend(min(hi,length/2)-max(lo,length/2-.2) for length in (1.45,1.75))
    if min(overlaps)<=0:
        problems.append('NTC no guaranteed centered overlap')
    if mismatch([abs(x) for x in contacts['1']['xywh']],contacts['2']['xywh']):
        problems.append('NTC unequal pads')
    return problems,round(min(overlaps),6)


def drill(v,holes):
    msgs=[]
    remaining=list(v['pads'])
    for n,x,y,d in holes:
        match=[p for p in remaining if p['pin']==n and not mismatch(p['xywh'][:2],[x,y])]
        if len(match)!=1:
            msgs.append(f'missing hole {n} at {x:.3f} {y:.3f}')
            continue
        p=match[0]
        remaining.remove(p)
        if mismatch([d,d],p['drill']):
            msgs.append('drill '+n)
        if n:
            # Annular copper is an assembly decision. Use the measured
            # outer rectangle, even for circles. 0.30 is a project target.
            if min(p['xywh'][2:])-d<.60-LIMIT:
                msgs.append('annulus '+n)
            if not {'F.Cu','B.Cu','F.Mask','B.Mask'}.issubset(p['layers']):
                msgs.append('plated span '+n)
        elif p['net'] or mismatch(p['xywh'][2:],[d,d]):
            msgs.append('locating hole')
    if remaining:
        msgs.append('unexpected jack feature')
    return msgs


def inspect(f,device):
    code=f['mpn']
    errors=[]
    mask=[]
    paste=[]
    pattern_code=device['pattern']
    req=pattern(pattern_code)
    if f['maker']!=device['maker'] or code!=device['mpn']:
        errors.append('manufacturer or full suffix')
    if f['value']!=(device['value'] or 'Primer 25K '+f['function'].split('.')[-1]):
        errors.append('value or tolerance')
    if f['dnp']!=(f['function']=='CAN.END'):
        errors.append('variant')
    if f['deg']%90 or f['side']!='top':
        errors.append('rotation or side')
    c,s=math.cos(math.radians(f['deg'])),math.sin(math.radians(f['deg']))
    for p in f['pads']:
        x,y=p['xywh'][:2]
        if mismatch((f['x']+x*c+y*s,f['y']-x*s+y*c),(p['x'],p['y'])):
            errors.append('mounted center '+p['pin'])
    pins={p['pin']:p for p in f['pads'] if p['pin']}
    pin1=pins['1']
    overlap=None
    if code==NTC:
        if set(pins)!={'1','2'}:
            raise ValueError('NTC terminals')
        problems,overlap=ntc(pins)
        errors+=problems
    elif code==JACK:
        errors+=drill(f,req['drill'])
    else:
        target=dict(req['pads'])
        if code==SHUNT:
            # The sense leads are board additions. Check attachment, pairing
            # and that neither prints. They are not extra device terminals.
            for n,m in [('3','1'),('4','2')]:
                x,y,w,h=pins[n]['xywh']
                u,v,b,t=target[m]
                if (abs(x-u)>w/2+b/2 or x*u<=0 or abs(y)>LIMIT or h>=t
                    or pins[n]['layers']!=['F.Cu']):
                    errors.append('sense pickup '+n)
                target[n]=pins[n]['xywh']
        if set(pins)!=set(target):
            errors.append('land count')
        for n,coords in target.items():
            if n not in pins or mismatch(pins[n]['xywh'],coords) or 'F.Cu' not in pins[n]['layers']:
                errors.append('land '+n)
    if code!=JACK and any(any(p['drill']) for p in f['pads']):
        errors.append('unexpected drill')
    for p in f['pads']:
        n=p['pin']
        if n:
            opened=code!=FET and not (code==SHUNT and n in ('3','4'))
            if ('F.Mask' in p['layers'])!=opened or (opened and p['mask_margin_mm']!=.025):
                mask.append('board opening '+n)
            prints=opened and code not in (SOCKET,JACK,BAT) and not f['dnp'] and (code,n)!=(RECTIFIER,'3')
            if ('F.Paste' in p['layers'])!=prints:
                paste.append('direct aperture '+n)
        elif 'F.Mask' in p['layers'] and code==FET and p['mask_margin_mm']!=0:
            mask.append('extra transistor expansion')
        if 'F.Paste' in p['layers'] and p['paste_margin_mm']!=[0.,0.]:
            paste.append('unexpected stencil adjustment')
    for layer,problems in [('mask',mask),('paste',paste)]:
        expected=list(req[layer]) if req is not None else []
        observed=[(*p['xywh'],p['shape'].lower()) for p in f['pads']
                if 'F.'+layer.title() in p['layers'] and not p['pin'] and not any(p['drill'])]
        if code==RECTIFIER and layer=='paste':
            # Vishay gives the terminal, not stencil segmentation. Check
            # symmetric columns, centering on the cathode and containment.
            if len(observed)!=9 or any(min(w,h)<=0 or abs(x)+w/2>2.4 or abs(y-1.04)+h/2>2.36
                                        for x,y,w,h,_ in observed):
                problems.append('V10P10 cathode deposit')
            if {round(x,3) for x,*rest in observed}!={-1.7,0,1.7}:
                problems.append('V10P10 column spacing')
        elif (compare_shapes([v[:4] for v in observed],[v[:4] for v in expected])
              or Counter(v[4] for v in observed)!=Counter(v[4] for v in expected)):
            problems.append('pattern or count')
    if code==FET:
        from transistor_pdf import evaluate
        extra=evaluate(f['pads'],device['vectors'])
        if extra['missing'] or extra['extra']:
            paste.append('PDF vector mismatch')
        if not extra['mask_covered']:
            mask.append('PDF vector mismatch')
    return dict(ref=f['ref'],function=f['function'],mpn=code,package=device['package'],value=f['value'],
                deg=f['deg'],pin1_x_mm=pin1['x'],pin1_y_mm=pin1['y'],
                contact_count=sum(bool(p['pin']) for p in f['pads']),
                mask_features=sum('F.Mask' in p['layers'] for p in f['pads']),
                paste_count=sum('F.Paste' in p['layers'] for p in f['pads']),
                holes=sum(any(p['drill']) for p in f['pads']),centered_overlap_mm=overlap,
                geometry_error=' | '.join(errors),mask_error=' | '.join(mask),paste_error=' | '.join(paste))


def run(folder,assembly=ELEC):
    from transistor_pdf import vectors
    info=json.loads((folder/'reconciliation.json').read_text())
    if info['mismatches'] or info['board_sha256']!=digest(BOARD):
        raise ValueError('Need current observed records')
    local,online=sources()
    diagram=vectors()
    plan=requirements(module_audit.run(folder,assembly))
    board=json.loads((folder/'board.json').read_text())
    group=sorted([f for f in board.values() if f['maker'] not in
        ('','PCB','Texas Instruments','Yageo','KEMET')],key=lambda f:f['ref'])
    if Counter(f['function'] for f in group)!=Counter(plan.keys()):
        raise ValueError('Missing or duplicated use')
    if set(DEVICES)!={f['mpn'] for f in group}:
        raise ValueError('Order code coverage')
    checks=[]
    connections=[]
    for f in group:
        device=DEVICES[f['mpn']]
        checks.append(inspect(f,{**device,'vectors':diagram}))
        connections.extend(verify(f,plan))
    issues=[r for r in checks if any(r.get(key) for key in ('geometry_error','mask_error','paste_error'))]
    wrong=[r for r in connections if r['error']]
    evidence=dict(board_sha256=info['board_sha256'],order_codes=len(DEVICES),positions=len(group),
        contacts=len(connections),intentional_open=sum(r['expected']=='-' for r in connections),
        violations=issues,wrong=wrong,devices=DEVICES,files=local,online=online)
    table(folder/'device-lands.csv',checks)
    table(folder/'device-connections.csv',connections)
    write(folder/'devices.json',evidence)
    print(len(DEVICES),'codes,',len(checks),'uses,',len(connections),'physical contacts,',
          len(issues),'geometry or print findings,',len(wrong),'connections disagree')
    if issues or wrong:
        print('First issue for each code',list({f['mpn']:f['ref'] for f in issues+wrong}.items()))
        raise ValueError('Check full report')


if __name__=='__main__':
    run(OUT/'live')
