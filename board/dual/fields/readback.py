"""Independent connectivity screen for the specific Rev A KiCad X2 copper plots."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import numpy as np
import shapely as g
from shapely import Point,LineString,Polygon,box,STRtree


def check(ok,note):
    if not ok:
        raise ValueError(note)


def aperture(line):
    code,shape,s=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
    vals=list(map(float,s.split('X')))
    if shape=='C':
        d,=vals
        param=0.,0.,d/2
    elif shape=='R':
        w,h=vals
        param=w/2,h/2,0.
    else:
        check(shape=='RoundRect' and len(vals)==10 and vals[-1]==0,line)
        corners=np.array(vals[1:9]).reshape(4,2)
        a,b=abs(corners[0])
        check(set(map(tuple,corners))=={(a*i,b*j) for i in (-1,1) for j in (-1,1)},line)
        param=a,b,vals[0]
    return code,param


def polygons(shape):
    if shape.geom_type=='Polygon':
        yield shape
    elif shape.geom_type in ('MultiPolygon','GeometryCollection'):
        for child in shape.geoms:
            yield from polygons(child)


def flash(x,y,ap,q):
    a,b,r=ap
    if not a and not b:
        return Point(x,y).buffer(r,quad_segs=q)
    core=box(x-a,y-b,x+a,y+b)
    return core.buffer(r,quad_segs=q) if r else core


def read(text,layer,q):
    kind=['L1,Top','L2,Inr','L3,Inr','L4,Bot'][layer]
    for s in ['%FSLAX46Y46*%','%MOMM*%',f'%TF.FileFunction,Copper,{kind}*%',
              '%TF.FilePolarity,Positive*%','%LPD*%']:
        check(s in text,s)
    check(not re.search(r'%(?:LPC|SR|LM|LR|LS|AB|OF|MI|SF|IR|IP)',text),'unsupported polarity or transform')
    region=net=pin=tool=point=None
    tools={}
    stats=Counter()
    bynet=defaultdict(list)
    pads=[]
    for line in text.splitlines():
        if line.startswith('%ADD'):
            key,values=aperture(line)
            tools[key]=values
        elif line.startswith('%TO.N,'):
            net=line[6:-2]
        elif line.startswith('%TO.P,'):
            pin=line[6:-2].replace(',','.')
        elif line=='%TD*%':
            net=pin=None
        elif line.startswith('D'):
            tool=tools[line[1:-1]]
        elif line=='G36*':
            check(region is None and net,'region start')
            region=[]
        elif line=='G37*':
            check(len(region)>=4 and region[0]==region[-1],'region closure')
            poly=Polygon(region)
            if not poly.is_valid:
                stats['keyholes']+=1
                repaired=list(polygons(g.make_valid(poly)))
                check(abs(sum(v.area for v in repaired)-poly.area)<1e-5,'region winding')
                bynet[net].extend(repaired)
            else:
                bynet[net].append(poly)
            stats['regions']+=1
            region=None
        elif line.startswith('X'):
            sx,sy,d=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',line).groups()
            xy=int(sx)*1e-6,-int(sy)*1e-6
            if region is not None:
                check(d==('1' if region else '2'),'region move')
                region.append(xy)
            elif d=='1':
                check(point and net and tool[:2]==(0,0),line)
                bynet[net].append(LineString([point,xy]).buffer(tool[2],quad_segs=q))
                stats['strokes']+=1
            elif d=='3':
                check(net or (pin and pin.startswith('FID') and net==''),(net,pin,line))
                label=net or pin
                bynet[label].append(flash(*xy,tool,q))
                pads.append((label,pin,xy))
                stats['flashes']+=1
            point=xy
        elif not line.startswith(('%TF.','%TA.','%TO.C,','%TD.','%FS','%MO','%LPD','%AMRoundRect',
                                  '0 ','1,','4,','20,','G01*','G04 ','M02*')):
            raise ValueError(line)
    check(region is None and text.rstrip().endswith('M02*'),'end')
    check(stats['flashes']==text.count('D03*') and stats['regions']==text.count('G36*'),'counts')
    return bynet,pads,stats


def key(xy):
    return tuple(round(v*1000) for v in xy)


def expected(doc):
    vias={}
    pins=Counter()
    for net,data in doc['nets'].items():
        for x,y,d,ref in data['barrels']:
            k=key((x,y))
            check(k not in vias,k)
            vias[k]=(net,round(d,4),ref)
            if ref:
                pins[net,ref]+=1
        for ref,entries in data['pads'].items():
            pins[net,ref]+=len(entries)
    return vias,pins


def audit_pads(pads,z,vias,pins):
    hits={}
    found=Counter()
    for net,ref,xy in pads:
        k=key(xy)
        if k in vias and (z or not ref or vias[k][2]==ref):
            check(vias[k][0]==net,('wrong net at hole',net,xy,vias[k]))
            check(k not in hits,('duplicate bore',xy))
            hits[k]=net
        elif z:
            raise ValueError(('unexpected buried flash',xy))
        if ref and not ref.startswith('FID'):
            found[net,ref]+=1
    check(hits.keys()==vias.keys(),('missing plated barrel',len(vias)-len(hits)))
    if not z:
        check(found==pins,('extra pads',list((found-pins).items())[:5],'missing',list((pins-found).items())[:5]))


def load(cam,geometry):
    hashes={line[66:]:line[:64] for line in (cam/'SHA256SUMS').read_text().splitlines()}
    def file(name):
        p=cam/name
        check(hashlib.sha256(p.read_bytes()).hexdigest()==hashes[name],name)
        return p.read_text()
    doc=json.load(gzip.open(geometry))
    check(json.loads(file('audit.json'))['source_sha256']['dual.kicad_pcb']==doc['sha256'],'wrong revision')
    vias,pins=expected(doc)
    holes={}
    for r in csv.DictReader(file('fabrication/hole-treatment.csv').splitlines()):
        xy=float(r['X_mm_right']),float(r['Y_mm_down'])
        if r['treatment']!='NPTH':
            holes[key(xy)]=float(r['drill_mm'])
    check(holes=={k:v[1] for k,v in vias.items()},'plating coordinates')
    plots=[file('fabrication/dual-'+n+'_Cu.gbr') for n in ('F','In1','In2','B')]
    return doc,vias,pins,plots


def copper_parts(by_net):
    shapes=[]
    labels=[]
    for net,primitives in by_net.items():
        merged=g.union_all(primitives)
        for p in polygons(merged):
            shapes.append(p)
            labels.append(net)
    return shapes,labels


def kelvin(pads):
    # Only the intentional 50 um overlap between a current pad and its
    # own sense finger is allowed. Continue to check every other location.
    by_pin={ref:(net,xy) for net,ref,xy in pads if ref}
    ties={}
    for m in (1,2):
        for j,phase in enumerate('ABC'):
            ref=f'R{1+j+49*(m-1)}'
            for i,side,lead in [(1,'PH','P'),(2,'MOT','N')]:
                n,main=by_pin[ref+'.'+str(i)]
                s,tap=by_pin[ref+'.'+str(i+2)]
                check((n,s)==(f'M{m}_{side}_{phase}',f'M{m}_SNS_{lead}_{phase}'),ref)
                expected=flash(*main,(1.7,.9,0.),8)&flash(*tap,(.15,.5,0.),8)
                check(abs(expected.area-.015)<1e-6,ref)
                ties[frozenset((n,s))]=expected
    check(len(ties)==12,'shunt ties')
    return ties


def separation(shapes,labels,ties=None):
    tree=STRtree(shapes)
    i,j=tree.query(shapes,predicate='dwithin',distance=.5)
    names=np.array(labels)
    distinct=(i<j)&(names[i]!=names[j])
    a,b=i[distinct],j[distinct]
    if not len(a):
        return tree,None
    s=np.array(shapes)
    gaps=g.distance(s[a],s[b])
    expected=dict(ties or {})
    for m in np.flatnonzero(gaps==0):
        pair=frozenset((labels[a[m]],labels[b[m]]))
        if pair in expected:
            contact=shapes[a[m]] & shapes[b[m]]
            patch=expected.pop(pair)
            check(patch.buffer(.000002).covers(contact) and
                  abs(contact.area-patch.area)<1e-6,('unexpected Kelvin contact',pair,contact.bounds))
            gaps[m]=np.inf
    check(not expected,('missing Kelvin contact',list(expected)))
    k=gaps.argmin()
    result=dict(first=labels[a[k]],second=labels[b[k]],clearance_mm=float(gaps[k]))
    check(gaps[k]>0,('copper short',result))
    return tree,result


def graph(plots,vias,pins,q):
    parent={}
    metadata={}
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    terminals=defaultdict(list)
    report=[]
    for z,text in enumerate(plots):
        bynet,pads,stats=read(text,z,q)
        audit_pads(pads,z,vias,pins)
        shapes,labels=copper_parts(bynet)
        tree,gap=separation(shapes,labels,kelvin(pads) if z==0 else None)
        edges=[shape.boundary for shape in shapes]
        print('layer',z,len(shapes),'islands',gap,flush=True)
        for i in range(len(shapes)):
            parent[z,i]=(z,i)
            metadata[z,i]=dict(layer=z,net=labels[i],area_mm2=shapes[i].area,bounds=shapes[i].bounds)
        for net,ref,xy in pads:
            p=Point(xy)
            indices=tree.query(p,predicate='within')
            check(len(indices)==1 and labels[indices[0]]==net,('ambiguous pad',ref,xy,net))
            node=(z,int(indices[0]))
            k=key(xy)
            if k in vias:
                # Model through plating as joining all four surrounding lands.
                # Require copper around the complete nominal drilled opening.
                check(edges[node[1]].distance(p)>vias[k][1]/2,('annular breakout',xy))
                parent.setdefault(("via",k),("via",k))
                parent[find(node)]=find(("via",k))
            if ref:
                terminals[net].append((ref,node))
        report.append(dict(layer=z,counts=dict(stats),min_gap=gap,components=len(shapes),
                           copper_before_drill_mm2=sum(v.area for v in shapes)))
    groups=defaultdict(set)
    for net,contacts in terminals.items():
        for ref,node in contacts:
            groups[net].add(find(node))
    for k,(net,_,_) in vias.items():
        groups[net].add(find(("via",k)))
    split={net:len(roots) for net,roots in groups.items() if len(roots)!=1}
    islands={find(node) for node in parent}-set().union(*groups.values())
    orphans=[metadata[key] for key in sorted(islands)]
    print('isolated copper',orphans,flush=True)
    print('net count including fiducials',len(groups),'splits',split,'floating',len(islands),flush=True)
    return dict(quarter_segments=q,layers=report,nets_including_fiducials=len(groups),
                split=split,floating=len(islands),orphans=orphans)


def verify():
    # Dropping a signal link must separate its two end pads. An added
    # bridge to another net must fail even when plot labels are unchanged.
    a=Point(0,0).buffer(.25)
    b=Point(2,0).buffer(.25)
    link=LineString([(0,0),(2,0)]).buffer(.05)
    check(len(copper_parts({'A':[a,link,b]})[0])==1,'continuity')
    check(len(copper_parts({'A':[a,b]})[0])==2,'missing link')
    try:
        separation(*copper_parts({'A':[a,link],'B':[b]}))
    except ValueError as e:
        check('copper short' in str(e),str(e))
    else:
        raise ValueError('missed bridge')
    print('PASS synthetic open and bridge')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('manufacturing',type=Path)
    cli.add_argument('geometry',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--segments',type=int,nargs='+',default=[8,16])
    args=cli.parse_args()
    verify()
    doc,vias,pins,plots=load(args.manufacturing,args.geometry)
    results=[graph(plots,vias,pins,q) for q in args.segments]
    report=dict(sha256=doc['sha256'],plated=len(vias),pad_flashes=sum(pins.values()),
                nets=len(doc['nets']),shapely=g.__version__,geos=g.geos_capi_version_string,results=results)
    args.out.write_text(json.dumps(report,indent=2)+'\n')
    for run in results:
        check(run['nets_including_fiducials']==len(doc['nets'])+5,'net count')
        check(not run['split'] and not run['floating'],'unresolved islands')
    print('PASS independent nominal artwork graph, process and release HOLD remain')
