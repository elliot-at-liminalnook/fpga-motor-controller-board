"""Recover the serial clock tree from actual board track centers and junctions."""
import collections
import hashlib
import json
import math
from pathlib import Path
import sys


def project(point,a,b):
    diff=[y-x for x,y in zip(a,b)]
    length=sum(x*x for x in diff)
    t=max(0,min(1,sum((p-x)*d for p,x,d in zip(point,a,diff))/length))
    return tuple(round(x+t*d) for x,d in zip(a,diff))


def tree(board,name):
    import pcbnew as pcb
    pads={fp.GetReference()+'.'+pad.GetNumber():pad for fp in board.GetFootprints()
          for pad in fp.Pads() if pad.GetNetname()==name}
    tracks=[s for s in board.GetTracks() if s.GetNetname()==name]
    vias=[s for s in tracks if isinstance(s,pcb.PCB_VIA)]
    wires=[s for s in tracks if not isinstance(s,pcb.PCB_VIA)]
    assert all(s.GetLayer() in (pcb.F_Cu,pcb.B_Cu) and not isinstance(s,pcb.PCB_ARC) for s in wires)
    assert len(pads)==4 and all(p.GetLayer()==pcb.F_Cu for p in pads.values())
    points=[[tuple(s.GetStart()),tuple(s.GetEnd())] for s in wires]
    def node(pt,z):
        return (*pt,z)
    contacts={}
    for key,pad in pads.items():
        contacts[key]=[tuple(pad.GetPosition()),pcb.F_Cu,pad]
    for i,via in enumerate(vias):
        for layer in (pcb.F_Cu,pcb.B_Cu):
            contacts[f'v{i}_{layer}']=[tuple(via.GetPosition()),layer,via]
    def port(pt,z):
        hits=[key for key,(_,layer,pad) in contacts.items() if layer==z and pad.HitTest(pcb.VECTOR2I(*pt))]
        if len(hits)>1: raise ValueError(hits)
        return hits[0] if hits else node(pt,z)
    # Find endpoints meeting the interior of another segment. Merge
    # exact projections. For an off-center T use the nearest touching
    # centerline and keep the extra length as a geometric uncertainty.
    count=collections.Counter(port(p,s.GetLayer()) for s,pair in zip(wires,points) for p in pair)
    aliases={}
    joins=[]
    for i,s in enumerate(wires):
        z=s.GetLayer()
        for pt in points[i][:2]:
            k=port(pt,z)
            if isinstance(k,str) or count[k]>1:
                continue
            candidates=[]
            for j,other in enumerate(wires):
                if i==j or other.GetLayer()!=z:
                    continue
                near=project(pt,*points[j][:2])
                d=math.dist(pt,near)
                if d<=(s.GetWidth()+other.GetWidth())/2:
                    candidates.append((d,j,near))
            if not candidates:
                raise ValueError(('open',k))
            d,j,near=min(candidates)
            points[j].append(near)
            if d:
                aliases[k]=port(near,z)
            joins.append(d*1e-6)
    ids={}
    def label(key):
        key=aliases.get(key,key)
        if isinstance(key,str):
            return key
        return ids.setdefault(key,'j'+str(len(ids)))
    edges=[]
    collapsed=0.
    for s,seq in zip(wires,points):
        ordered=sorted(set(seq),key=lambda x:math.dist(seq[0],x))
        z=s.GetLayer()
        for a,b in zip(ordered,ordered[1:]):
            pair=[label(port(pt,z)) for pt in (a,b)]
            distance=math.dist(a,b)*1e-6
            if pair[0]==pair[1]:
                collapsed+=distance
                continue
            edges.append([*pair,board.GetLayerName(z),distance,s.GetWidth()*1e-6])
    total=sum(s.GetLength() for s in wires)*1e-6
    assert abs(sum(e[3] for e in edges)+collapsed-total)<.001
    for i in range(len(vias)):
        edges.append([f'v{i}_{pcb.F_Cu}',f'v{i}_{pcb.B_Cu}','via',1.6,None])
    neighbors=collections.defaultdict(list)
    for a,b,*_ in edges:
        neighbors[a].append(b)
        neighbors[b].append(a)
    source,=[key for key in pads if key.startswith('J')]
    pending=[source]
    reached=set()
    while pending:
        p=pending.pop()
        if p in reached:
            continue
        reached.add(p)
        pending.extend(neighbors[p])
    assert reached==set(neighbors)==set(ids.values())|set(contacts)
    assert len(reached)==len(edges)+1
    assert all(len(n)>1 or k in pads for k,n in neighbors.items())
    return dict(net=name,pads=sorted(pads),source=source,edges=edges,joins_mm=joins,
                total_mm=total,collapsed_mm=collapsed)


def extract(path):
    import pcbnew as pcb
    board=pcb.LoadBoard(str(path.resolve()))
    data=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),nets=[])
    for name in ('M1_SCLK','M2_SCLK'):
        result=tree(board,name)
        data['nets'].append(result)
        print(name,result['pads'],len(result['edges']),result['total_mm'],result['joins_mm'],result['collapsed_mm'])
    return data


if __name__=='__main__':
    data=extract(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(data,indent=1)+'\n')
