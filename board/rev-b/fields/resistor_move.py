"""Measure how far the R1333 assembly correction affects the filled board.

This is a comparison to one historical layout only. The full B verifications
still run on the actual new board. No reuse of solver output across digests.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

import shapely as s

from metal import Cache,LAYERS,FOLDER,BOARD,digest

PRIOR='741df1133e7f577c87cf4b777e89aa6c614deb6d1db007c5f99534ed1c9955b6'
# Both positions plus a margin of more than the local trace clearance.
REGION=(63.75,118.3,67.6,121.35)


def compare(old,new):
    if old.header['sha256']!=PRIOR or new.header['sha256']==PRIOR:
        raise ValueError('Use the previous layout and the actual new one')
    if old.nets.keys()!=new.nets.keys() or any(new.header[k]!=old.header[k] for k in ('holes','stack','layers')):
        raise ValueError('Changed stacks, holes or nets')
    area=s.box(*REGION)
    changed=[]
    pads=[]
    routes=[]
    barrels=tracks=elements=0
    # GEOS handles the occasional zero-area difference on coincident
    # polygon edges. Record any residual above one square nanometer.
    names=sorted(old.nets)
    for a,b in zip(old.many(names),new.many(names),strict=True):
        if a.barrels!=b.barrels or a.pads.keys()!=b.pads.keys():
            raise ValueError('Differing drill list, via positions or contacts on '+a.net)
        barrels+=len(a.barrels)
        elements+=len(a.pads)
        tracks+=len(b.tracks)
        for name,shape in a.pads.items():
            q=shape.symmetric_difference(b.pads[name])
            if q.area>1.e-12:
                pads.append((a.net,name,q.area))
        def seg(record):
            return Counter((i,w,*sorted(((x,y),(u,v)))) for i,w,x,y,u,v in record)
        x,y=seg(a.tracks),seg(b.tracks)
        routes.extend((a.net,tag,t) for tag,d in [('lost',x-y),('new',y-x)] for t in d.elements())
        for layer,p,q in zip(LAYERS,a.layers,b.layers,strict=True):
            if s.equals_exact(p,q,0.):
                continue
            delta=p.symmetric_difference(q)
            if delta.area>1.e-12:
                changed.append(dict(net=a.net,layer=layer,added_mm2=q.difference(p).area,
                    removed_mm2=p.difference(q).area,box=delta.bounds,outside_mm2=delta.difference(area).area))
    return dict(source=old.header['sha256'],target=new.header['sha256'],nets=len(names),barrels=barrels,
                pads=elements,tracks=tracks,region=REGION,pad_changes=pads,track_changes=routes,
                filled_changes=changed,outside_mm2=sum(c['outside_mm2'] for c in changed))


def raw_input(nets,net,layer):
    return Counter(s.to_wkb(s.normalize(p),byte_order=1) for p in nets[net].layers[layer])


def unmerged(path,target=BOARD):
    """Compare the individual shapes before any order-dependent union.

    This operates directly on saved fill polygons, track outlines, pad
    outlines and via flashes. Canonicalize polygon orientation but never
    snap the two versions together or discard small differences.
    """
    import pcbnew as k
    from metal import collect,consolidate
    a,h=collect(k.LoadBoard(str(path.resolve())))
    b,j=collect(k.LoadBoard(str(target.resolve())))
    if set(a)!=set(b) or sorted(h)!=sorted(j):
        raise ValueError('Net or hole change')
    total=0
    different=[]
    encoding=[]
    for name in sorted(a):
        for i,layer in enumerate(LAYERS):
            before=raw_input(a,name,i)
            after=raw_input(b,name,i)
            total+=sum(before.values())
            lost=before-after
            added=after-before
            if lost.total()==added.total()==1:
                x=s.from_wkb(next(iter(lost)))
                y=s.from_wkb(next(iter(added)))
                xor=x.symmetric_difference(y)
                if x.equals(y) and xor.is_empty:
                    encoding.append(dict(net=name,layer=layer,area_mm2=x.area,
                                         before=int(s.get_num_coordinates(x)),
                                         after=int(s.get_num_coordinates(y))))
                    continue
                if name=='5V':
                    print('5V changed area mm²',xor.area,'bounds',xor.bounds,
                          'vertices',s.get_num_coordinates(x),s.get_num_coordinates(y))
            for mode,delta in [('lost',lost),('new',added)]:
                for p in delta.elements():
                    shape=s.from_wkb(p)
                    different.append(dict(net=name,layer=layer,action=mode,
                                          bounds=shape.bounds,area_mm2=shape.area,
                                          remote_mm2=shape.difference(s.box(*REGION)).area))
    # Repeat with identical polygons, changing their order only. No PCB
    # input is modified. The control is particularly sensitive to a long
    # diagonal track that touches a straight section.
    from copy import deepcopy
    original=b['A_ADC_N']
    b_raw=deepcopy(original)
    reversed_copy=deepcopy(original)
    for q in reversed_copy.layers:
        q.reverse()
    source=consolidate(original)
    reverse=consolidate(reversed_copy)
    repeat=sum(l.symmetric_difference(r).area for l,r in zip(source.layers,reverse.layers,strict=True))
    def canonical(source,align):
        # Reconstruct the first PCB using ONLY geometries on the second,
        # changing the order, ring start points and winding independently.
        from collections import defaultdict
        result=deepcopy(source)
        for i,items in enumerate(align.layers):
            q=defaultdict(list)
            for geom in source.layers[i]:
                q[s.to_wkb(s.normalize(geom))].append(geom)
            matching=[q[s.to_wkb(s.normalize(geom))].pop() for geom in items]
            result.layers[i]=matching
        return consolidate(result)
    match_old=canonical(b_raw,a['A_ADC_N'])
    norm_old=deepcopy(a['A_ADC_N'])
    norm_new=deepcopy(b_raw)
    for m in (norm_old,norm_new):
        m.layers=[sorted((s.normalize(g) for g in row),key=s.to_wkb) for row in m.layers]
    replay=consolidate(a['A_ADC_N'])
    old=Cache(path.parent/'metal.zip',path).read('A_ADC_N')
    actual=Cache().read('A_ADC_N')
    def diff(v,w):
        return sum(p.symmetric_difference(q).area for p,q in zip(v.layers,w.layers,strict=True))
    controls=dict(reverse=repeat,replay_both=diff(replay,source),old_to_replay=diff(old,replay),
                  new_to_replay=diff(actual,source),archived=diff(old,actual),
                  old_to_reordered=diff(old,match_old),new_to_reordered=diff(actual,match_old),
                  canonical=diff(consolidate(norm_old),consolidate(norm_new)))
    print('Identical A_ADC_N source multiset. Control areas in mm²',controls)
    return dict(before=total,changes=different,equivalent=encoding,
                remote_mm2=sum(v['remote_mm2'] for v in different),A_ADC_N_mm2=controls)


def check_unmerged(detail):
    items=detail['changes']
    if detail['A_ADC_N_mm2']['canonical']!=0.:
        raise ValueError('Different canonical copper on an untouched sensor')
    if detail['remote_mm2']!=0. or len(items)!=7:
        raise ValueError('Change beyond the seven expected old/new shapes '+str(len(items)))
    if Counter((v['net'],v['layer'],v['action']) for v in items)!=Counter({
        ('GND','F.Cu','new'):2,('GND','F.Cu','lost'):1,
        ('IMON','F.Cu','new'):2,('IMON','F.Cu','lost'):2}):
        raise ValueError('Unexpected pre-union difference')


def check_cache(result):
    # Report the initial remote-area screen independently of the
    # pre-union comparison. The tolerance remains one square micrometer.
    return result['outside_mm2']<=1.e-6 and all(c['layer']=='F.Cu' or
             c['added_mm2']+c['removed_mm2']<=1.e-6 for c in result['filled_changes'])


def check(result):
    pads={key for _,key,_ in result['pad_changes']}
    if pads!={'R1333.1','R1333.2'}:
        raise ValueError('Other land changes '+str(pads))
    routes=result['track_changes']
    if not routes or any(net not in ('GND','IMON') or t[0]!=0 for net,_,t in routes):
        raise ValueError('Unexpected track change')
    if len(routes)!=3:
        raise ValueError('Wrong number of routed edits')
    check_unmerged(result['source_shapes'])


def run(path):
    prev=Cache(path/'metal.zip',path/BOARD.name)
    cur=Cache()
    result=compare(prev,cur)
    result['cache_area_ok']=check_cache(result)
    result['source_shapes']=unmerged(path/BOARD.name)
    if digest()!=result['target'] or digest(path/BOARD.name)!=PRIOR:
        raise ValueError('Board changed during comparison')
    dest=FOLDER/'resistor-move.json'
    dest.write_text(json.dumps(result,indent=1)+'\n')
    print('Land changes',result['pad_changes'])
    print('Trace changes',len(result['track_changes']))
    print('Filled differences',len(result['filled_changes']),result['filled_changes'][:4])
    print('Outside region mm²',result['outside_mm2'])
    print('Pre-union shapes',result['source_shapes']['before'],'remote area',result['source_shapes']['remote_mm2'])
    check(result)
    if not result['cache_area_ok']:
        print('DISAGREEMENT in merged copper. Read the pre-union control. Recompute all board studies.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--previous',type=Path,default=FOLDER.parent/'ref741')
    run(parser.parse_args().previous)
