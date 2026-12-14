"""Run unmodified KiCad Chirality on the embedded footprints in a private namespace."""
import copy
import json
import re
from collections import Counter
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0,'/tool')
sys.path.insert(0,'/adapter')
import kicad_chirality as kc
from drawings import pattern


def save(name,data):
    Path('/work',name).write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')


def field(fp,n):
    return next((p[2] for p in kc.children(fp.node,'property') if p[1]==n),'')


def entries(fp):
    for p in kc.children(fp.node,'pad'):
        x,y,*angle=map(float,kc.first_child(p,'at')[1:])
        w,h=map(float,kc.first_child(p,'size')[1:])
        rotation=((angle or [0])[0]-fp.rot)%180
        if rotation==90:
            w,h=h,w
        elif rotation:
            raise ValueError(f'{fp.reference} pad at unexpected angle {rotation}')
        yield dict(number=str(p[1]),xywh=(x,y,w,h),shape=p[3],
                   layers=kc.first_child(p,'layers')[1:],
                   drill=float((kc.first_child(p,'drill') or [None,0])[1]),
                   func=(kc.first_child(p,'pinfunction') or [None,''])[1],
                   net=(kc.first_child(p,'net') or [None,''])[1])


def row(fp,seq,direction):
    # check_row takes a row of distinct reference points. Preserve the
    # actual pad positions in the footprint-local mounting view.
    pts={n:(x,y) for n,x,y in fp.pads}
    return kc.check_row([SimpleNamespace(reference=n,at=pts[n],layer=fp.layer) for n in seq],seq,direction)


def orientation(fp,requirements):
    kind=requirements['orientation']
    if kind in ('cw','ccw'):
        return kc.check_winding(fp,kind,requirements['pin1'])
    if kind=='hole':
        return True
    if kind=='double':
        return all(row(fp,[str(i) for i in range(a,61,2)],'left-to-right') for a in (1,2))
    if kind=='rj':
        return all(row(fp,[str(i) for i in idx],'top-to-bottom')
                   for idx in ((1,3,5,7),(2,4,6,8),(9,10,11,12)))
    n=len([i for i in requirements['pads'] if i.isdigit()]) or 2
    return row(fp,[str(i) for i in range(1,n+1)],'left-to-right')


def apertures(pads,layer):
    return sorted((round(x,6),round(y,6),w,h,p['shape']) for p in pads for x,y,w,h in [p['xywh']]
                  if layer in p['layers'] and not p['number'])


def difference(x,y):
    return max((abs(u-v) for u,v in zip(x,y,strict=True)),default=0.)


def compare(fp,req):
    pads=list(entries(fp))
    actual={p['number']:p for p in pads if p['number']}
    miss=[]
    if fp.layer!='F.Cu' or fp.rot%90:
        miss.append('mounting side or angle')
    if req['pads']:
        keys=sorted(req['pads'])
        if fp.lib_id.endswith('Kelvin'):
            keys+=['3','4']
            ties=kc.first_child(fp.node,'net_tie_pad_groups')
            if ties!=['net_tie_pad_groups','1, 3','2, 4']:
                miss.append('Kelvin groups')
        if sorted(p['number'] for p in pads if p['number'])!=keys:
            miss.append('pad numbers')
    for key,expected in req['pads'].items():
        p=actual.get(key)
        if p is None or 'F.Cu' not in p['layers'] or difference(expected,p['xywh'])>.000501:
            miss.append('copper '+key)
    if req['drill']:
        d=sorted((p['number'],*p['xywh'][:2],p['drill']) for p in pads if p['drill'])
        if len(d)!=len(req['drill']):
            miss.append('drill count')
        else:
            for a,b in zip(d,sorted(req['drill']),strict=True):
                if a[0]!=b[0] or difference(a[1:],b[1:])>.000501:
                    miss.append('drill '+a[0])
    for layer,key in [('F.Paste','paste'),('F.Mask','mask')]:
        expected=req[key]
        if expected:
            found=apertures(pads,layer)
            if sorted(expected)!=found:
                miss.append(key+' openings')
            if fp.lib_id.endswith('PG_HSOF8') and any(layer in p['layers'] for p in pads if p['number']):
                miss.append('redundant lead '+key)
    name=fp.lib_id.split(':')[-1]
    if name=='TI_DQA0010A' and any('F.Paste' in actual[n]['layers'] for n in ('3','8')):
        miss.append('duplicate ground aperture')
    if name in ('TI_DQA0010A','TI_RMQ0024A') and any(p['shape']!='roundrect' for p in pads):
        miss.append('sharp corner')
    def pins(*keys):
        return [actual[str(n)]['func'] for n in keys]
    def nets(*keys):
        return [actual[str(n)]['net'] for n in keys]
    if name.startswith('PG_HSOF8'):
        role=field(fp,'Function')
        clamped=role in ('D1.CLAMP','D2.CLAMP')
        # Only the passive brake return devices use a deliberate gate-source short.
        topology=(nets(1,2,9)==[role[:2]+'_SW']*2+['LINK'] if clamped else
                  len(set(nets(1,2,9)))==3)
        if pins(1,9)!=['G','D'] or len(set(nets(*range(2,9))))!=1 or not topology:
            miss.append('gate source or tab')
    if name.startswith(('TI_RTE','TI_RMQ','TI_DDA','Texas_HSOP','Texas_RMQ')):
        ep=max(map(int,actual))
        if nets(ep)!=['GND']:
            miss.append('exposed ground')
    if name.startswith('TDK_') and (pins(1,2)!=['+','-'] or nets(1,2)!=['LINK','GND']):
        miss.append('electrolytic polarity')
    if name=='TO-277A' and (pins(1,2,3)!=['A1','A2','K'] or nets(1,2)!=['GND','GND']):
        miss.append('cathode tab')
    if name=='D_SOD-323_Vishay':
        # A-U high device faces the link, low faces its own phase.
        key=field(fp,'Function')
        if not re.fullmatch('[AB][UVW]\\.DS[HL]',key):
            miss.append('unknown sense diode')
        elif nets(1,2)!=['LINK' if key[-1]=='H' else key[:2]+'_SW',key[:2]+'_DA'+key[-1]]:
            miss.append('drain diode reversed')
        if field(fp,'MPN')!='BAV21WS-E3-08':
            miss.append('wrong diode variant')
    if name in ('Nexperia_BAT54H','D_SOD-323_Vishay') and pins(1,2)!=['K','A']:
        miss.append('cathode band')
    if name=='onsemi_CASE318' and pins(1,3)!=['A','K']:
        miss.append('Zener polarity')
    if name.startswith('Panasonic_ERJP08'):
        manual=fp.reference=='R2304'
        if manual!=name.endswith('_manual') or any(('F.Paste' in p['layers'])==manual for p in pads):
            miss.append('optional termination paste')
    if name in ('Nexperia_BAT54H','onsemi_CASE318'):
        key=field(fp,'Function')
        leg,side=key[:2],key[-1]
        source=leg+'_SW' if side=='H' else 'GND'
        sense=leg+'_DA'+side
        if name=='Nexperia_BAT54H':
            if nets(1,2)!=[sense,source] or any('F.Paste' in actual[n]['layers'] for n in ('1','2')):
                miss.append('clamp polarity or redundant paste')
        elif nets(1,3)!=[source,sense] or not nets(2)[0].startswith('unconnected-'):
            miss.append('Zener polarity or NC')
    return dict(errors=miss,local_pads=pads)


def planted(fps):
    # Transform the real mounting view, keeping pin identifiers.
    def fixture(name,transform):
        fp=copy.deepcopy(next(f for f in fps if name in f.lib_id))
        for pad in kc.children(fp.node,'pad'):
            pos=kc.first_child(pad,'at')
            pos[1:3]=transform(float(pos[1]),float(pos[2]))
        return kc.Footprint(fp.node)
    result={}
    for key,name,transform in [('mirror','TI_DW0016',lambda x,y:(-x,y)),
                               ('rotated','TI_DW0016',lambda x,y:(-x,-y)),
                               ('backwards','JST_GH',lambda x,y:(-x,y))]:
        fp=fixture(name,transform)
        req=pattern(fp.lib_id.split(':')[-1])
        result[key]=not orientation(fp,req) and bool(compare(fp,req)['errors'])
    fp=fixture('D_SOD-323_Vishay',lambda x,y:(x,y))
    pads=sorted(kc.children(fp.node,'pad'),key=lambda p:str(p[1]))
    a,b=[kc.first_child(p,'net') for p in pads]
    a[1],b[1]=b[1],a[1]
    errs=compare(fp,pattern('D_SOD-323_Vishay'))['errors']
    result['drain diode reversed']='drain diode reversed' in errs
    fp=fixture('RTE0016',lambda x,y:(x,y))
    ep=next(p for p in kc.children(fp.node,'pad') if str(p[1])=='17')
    kc.first_child(ep,'size')[1]=1.30
    kc.first_child(ep,'net')[1]='3V3'
    errs=compare(fp,pattern(fp.lib_id.split(':')[-1]))['errors']
    result['wrong exposed pad']='copper 17' in errs and 'exposed ground' in errs
    fp=fixture('PG_HSOF8',lambda x,y:(x,y))
    if field(fp,'Function') in ('D1.CLAMP','D2.CLAMP'):
        fp=copy.deepcopy(next(o for o in fps if 'PG_HSOF8' in o.lib_id and not field(o,'Function').endswith('.CLAMP')))
    terminals={str(p[1]):p for p in kc.children(fp.node,'pad')}
    kc.first_child(terminals['1'],'net')[1]=kc.first_child(terminals['2'],'net')[1]
    result['gate short']='gate source or tab' in compare(fp,pattern('PG_HSOF8'))['errors']
    fp=fixture('TI_DQA0010A',lambda x,y:(x,y))
    aperture=next(p for p in kc.children(fp.node,'pad') if not p[1])
    kc.first_child(aperture,'size')[2]=.40
    result['excess ground paste']='paste openings' in compare(fp,pattern('TI_DQA0010A'))['errors']
    fp=fixture('TI_RMQ0024A',lambda x,y:(x,y))
    corner=next(p for p in kc.children(fp.node,'pad') if str(p[1])=='6')
    corner[3]='rect'
    result['square corner']='sharp corner' in compare(fp,pattern('TI_RMQ0024A'))['errors']
    return result


def main():
    fps=kc.board_footprints(kc.load_board('/input/RevB-H.kicad_pcb'))
    if len({f.reference for f in fps})!=len(fps) or not fps:
        raise ValueError('Footprints missing or duplicate identifiers')
    checks=[]
    excluded=Counter()
    controls=planted(fps)
    for fp in sorted(fps,key=lambda o:o.reference):
        name=fp.lib_id.split(':')[-1]
        req=pattern(name)
        if not req:
            if fp.lib_id.split(':')[0] not in ('Resistor_SMD','Capacitor_SMD','MountingHole','Connector_Wire','TestPoint'):
                raise ValueError('No drawing check for '+fp.lib_id)
            excluded[fp.lib_id]+=1
            continue
        res=compare(fp,req)
        res.update(ref=fp.reference,mpn=field(fp,'MPN'),function=field(fp,'Function'),
                   land=fp.lib_id,xy=fp.at,degrees=fp.rot,reference=req['reference'],
                   notes=req['notes'],method=req['orientation'])
        res['orientation']=orientation(fp,req) if req['orientation']!='hole' else None
        checks.append(res)
    mos={f.reference:list(entries(f)) for f in fps if field(f,'MPN')=='IPT067N20NM6ATMA1'}
    save('board-check.json',dict(total=len(fps),checks=checks,other=excluded,controls=controls,transistors=mos))


if __name__=='__main__':
    main()
