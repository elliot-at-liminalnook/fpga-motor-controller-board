"""Independent surface-metal check including fills and tented vias."""
import numpy as np
import shapely as s
from metal import Cache,FOLDER,table

MIN_RADIUS=3.6


def clearances(metals,holes):
    ids=[(ref[:-1],x,y) for x,y,d,ref in holes if d==3.2 and ref.startswith('H')]
    points=s.points([(x,y) for ref,x,y in ids])
    data=[]
    names=[]
    for m in metals:
        names.append(m.net)
        data.append([s.distance(points,m.layers[i]) for i in (0,5)])
    d=np.asarray(data)
    rows=[]
    for j,hole in enumerate(ids):
        for i,layer in enumerate(['F.Cu','B.Cu']):
            k=np.nanargmin(d[:,i,j])
            value=d[k,i,j]
            rows.append([*hole,layer,names[k],value,value+1.e-6>=MIN_RADIUS])
    return rows


def verify():
    c=Cache()
    rows=clearances(c.many(),c.header['holes'])
    assert len(rows)==32
    issues=[row for row in rows if not row[-1]]
    print('Lowest front and rear radii (mm)')
    for layer in ('F.Cu','B.Cu'):
        print(min((r for r in rows if r[3]==layer),key=lambda r:r[-2]))
    print('Contacts inside',MIN_RADIUS,'mm',len(issues))
    for r in issues:
        print(*r)
    table(FOLDER/'mount.csv','PCB Ref X Y Layer Nearest Radius_mm Clear',
          [[c.header['sha256'],*r] for r in rows])
    assert not issues


if __name__=='__main__':
    verify()
