"""Check the thermal model's contact lands against back copper and CAM openings."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from dc import raster
from spatial import FETS,pad_bounds


def clear(a,b):
    return float(np.linalg.norm(np.maximum(0,np.maximum(a[:2]-b[2:],b[:2]-a[2:]))))


def rect(x,y,w,h):
    return np.array([x-w/2,y-h/2,x+w/2,y+h/2])


def openings(cam):
    # Deliberately restricted to the Rev A mask, in positive Y downward
    # board coordinates. Enclose round and rounded apertures in rectangles.
    mask=(cam/'dual-B_Mask.gbr').read_text()
    for line in ('%FSLAX46Y46*%','%MOMM*%','%TF.FileFunction,Soldermask,Bot*%'):
        assert line in mask
    assert not re.search('G36|G37|%LPC|%SR|D01|D02',mask)
    apertures={}
    boxes=[]
    for line in mask.splitlines():
        if line.startswith('%ADD'):
            code,shape,values=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
            v=list(map(float,values.split('X')))
            if shape=='RoundRect':
                assert len(v)==10 and v[-1]==0
                w,h=np.ptp(np.array(v[1:9]).reshape(4,2),axis=0)+2*v[0]
            elif shape=='C':
                w=h=v[0]
            else:
                assert shape=='R'
                w,h=v
            apertures[code]=(w,h)
        if line.startswith('D') and line.endswith('*'):
            size=apertures[line[1:-1]]
        if line.startswith('%TO.C,'):
            name=line[6:-2]
        if line.startswith('X'):
            x,y=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line).groups()
            boxes.append((name,rect(int(x)*1e-6,-int(y)*1e-6,*size)))
    assert len(boxes)==mask.count('D03*')==68
    npth=(cam/'dual-NPTH.drl').read_text()
    assert 'METRIC' in npth and 'G90' in npth
    tools=dict(re.findall(r'^T(\d+)C([.\d]+)$',npth,re.M))
    for line in npth.splitlines():
        if re.fullmatch(r'T\d+',line):
            diam=float(tools[line[1:]])
        if line.startswith('X'):
            x,y=map(float,re.fullmatch(r'X([.\d]+)Y-([.\d]+)',line).groups())
            boxes.append(('NPTH',rect(x,y,diam,diam)))
    assert len(boxes)==78
    return boxes


def tiles(nets,h,lands):
    # Each land is rasterized in its own local coordinates at two pitches.
    shape=round(13.5/h),round(12/h)
    tile=np.zeros((len(lands),*shape),np.uint16)
    for k,(name,net) in enumerate(nets.items(),1):
        for z,paths in net['polys']:
            if z!=3:
                continue
            xy=np.array(paths[0])
            use=np.flatnonzero(((lands[:,:2]<xy.max(axis=0))&(lands[:,2:]>xy.min(axis=0))).all(axis=1))
            for i in use:
                hit=raster(paths,h,*(lands[i,:2]/h),shape)
                if hit is not None:
                    y,x,b=hit
                    view=tile[i,y,x]
                    assert not np.any(b & (view!=0) & (view!=k))
                    view[b]=k
    return tile


def copper(nets,h,lands,terminals):
    for ref,t in zip(terminals,tiles(nets,h,lands),strict=True):
        parts={name:round((t==k).sum()*h*h,5) for k,name in enumerate(nets,1) if k in t}
        yield sum(parts.values()),parts.get(terminals[ref],0),parts


def relieved(grid,nets,lands,terminals,openings_list,h=.05):
    """Area sensitivity with a 0.5 mm edge inset and 2 mm opening setback."""
    patches=np.zeros(grid.shape)
    for ref,t,box in zip(terminals,tiles(nets,h,lands),lands,strict=True):
        row,col=np.where(t==list(nets).index(terminals[ref])+1)
        x,y=box[0]+(col+.5)*h,box[1]+(row+.5)*h
        keep=(x>=box[0]+.5)&(x<box[2]-.5)&(y>=box[1]+.5)&(y<box[3]-.5)
        for _,b in openings_list:
            if clear(box,b)<=3:
                keep &= (x<b[0]-2)|(x>=b[2]+2)|(y<b[1]-2)|(y>=b[3]+2)
        np.add.at(patches,grid.point(x[keep],y[keep]),h*h)
    assert patches.max()<=grid.area+1e-8
    return patches


def patch_map(grid,nets,cam):
    pads=pad_bounds(nets)
    terminals={ref:next(name for name,n in nets.items() if ref+'.2' in n['pads']) for ref in FETS}
    lands=[]
    for ref in FETS:
        box=pads[ref+'.2']
        lands.append(rect(*((box[:2]+box[2:])/2),12,13.5))
    return relieved(grid,nets,np.array(lands),terminals,openings(cam/'fabrication'))


def study(geometry,manufacturing,folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    board=json.load(gzip.open(geometry))
    audit=json.loads((manufacturing/'audit.json').read_text())
    assert audit['source_sha256']['dual.kicad_pcb']==board['sha256']
    required={'fabrication/dual-NPTH.drl','fabrication/dual-B_Mask.gbr','audit.json'}
    for line in (manufacturing/'SHA256SUMS').read_text().splitlines():
        digest,filename=line.split('  ',1)
        if filename in required:
            required.remove(filename)
            assert hashlib.sha256((manufacturing/filename).read_bytes()).hexdigest()==digest
    assert not required,required
    openings_list=openings(manufacturing/'fabrication')
    nets=board['nets']
    pads=pad_bounds(nets)
    terminals={ref:next(name for name,n in nets.items() if ref+'.2' in n['pads']) for ref in FETS}
    lands=[]
    for ref in FETS:
        box=pads[ref+'.2']
        lands.append(rect(*((box[:2]+box[2:])/2),12,13.5))
    lands=np.array(lands)
    assert (lands[:,:2]>=0).all() and (lands[:,2:]<=[300,146]).all()
    coarse=list(copper(nets,.1,lands,terminals))
    fine=list(copper(nets,.05,lands,terminals))
    fig,ax=plt.subplots(figsize=(14,7.5))
    ax.set_aspect('equal')
    ax.set_xlim(-2,302)
    ax.set_ylim(148,-2)
    def patch(box,color,alpha=1.):
        ax.add_patch(Rectangle(box[:2],*(box[2:]-box[:2]),facecolor=color,alpha=alpha))
    patch(np.array([0,0,300,146]),'#eef2f2')
    for name,box in openings_list:
        patch(box,'#a7432a' if name!='NPTH' else '#344457')
    with (folder/'contacts.csv').open('w') as f:
        writer=None
        for i,(ref,box) in enumerate(zip(FETS,lands)):
            total,own,parts=fine[i]
            gap,closest=min((clear(box,b),name) for name,b in openings_list)
            neighbor=min(clear(box,b) for j,b in enumerate(lands) if i!=j)
            vias=sum(box[0]<=x<=box[2] and box[1]<=y<=box[3] and d<=.55
                     for x,y,d,_ in nets[terminals[ref]]['barrels'])
            row=dict(sha256=board['sha256'],ref=ref,drain=terminals[ref],center_x_mm=box[0]+6,
                center_y_mm=box[1]+6.75,width_mm=12,height_mm=13.5,nearest=closest,opening_gap_mm=gap,
                neighbor_mm=neighbor,tab_net_holes=vias,copper_mm2=total,drain_mm2=own,
                delta_mm2=abs(total-coarse[i][0]),drain_delta_mm2=abs(own-coarse[i][1]),
                nets_mm2=json.dumps(parts,sort_keys=True))
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            print(ref,round(gap,2),closest,round(neighbor,2),vias,round(total,1),round(own,1))
            patch(box,'#15676c' if min(gap,neighbor)>0 else '#ae4e19')
            ax.text(box[0]+6,box[1]+6.75,ref,color='white',fontsize=8,ha='center',va='center')
    ax.set_title('Rev A   /   Thermal contact study   •   HOLD   /   viewed through board from component side',loc='left')
    ax.set_xlabel('mm    •    thermal footprints 12 × 13.5 mm    /    red = rear mask openings    /    slate = mechanical holes')
    ax.set_ylabel('mm from top edge')
    fig.tight_layout()
    fig.savefig(folder/'contacts.png',dpi=150)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('geometry',type=Path)
    cli.add_argument('manufacturing',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    study(args.geometry,args.manufacturing,args.out)
