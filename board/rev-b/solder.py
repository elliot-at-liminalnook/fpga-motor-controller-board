"""Hole-to-SMD check including same-net via barrels. KiCad clearance alone misses solder wicking."""
import argparse
import sys
import numpy as np
from design import CAD,BASE,OUT
from layout import k,xy,mm

LAND_GAP=.15


def check(board,threshold=LAND_GAP):
    plugs=[t for t in board.GetTracks() if isinstance(t,k.PCB_VIA)]
    if not plugs:
        return []
    pos=np.asarray([xy(t.GetPosition()) for t in plugs])
    radii=np.asarray([t.GetDrillValue()/2e6 for t in plugs])
    results=[]
    for f in board.GetFootprints():
        for a in f.Pads():
            # Some packages open the mask using a separate unnumbered pad.
            # A copper-only thermal pad just beneath it has no mask layer.
            if a.GetAttribute()!=k.PAD_ATTRIB_SMD or not a.GetLayerSet().Contains(k.F_Mask):
                continue
            box=a.GetBoundingBox()
            dx=np.maximum(np.maximum(box.GetLeft()/1e6-pos[:,0],pos[:,0]-box.GetRight()/1e6),0)
            dy=np.maximum(np.maximum(box.GetTop()/1e6-pos[:,1],pos[:,1]-box.GetBottom()/1e6),0)
            expansion=max(.025,a.GetSolderMaskExpansion(k.F_Mask)/1e6)
            candidates=np.flatnonzero((dx*dx+dy*dy)<(threshold+radii+expansion+1e-6)**2)
            if not len(candidates):
                continue
            # KiCad 10 GetEffectiveShape(...).Distance() can measure to
            # the *axis* of a rounded-rectangle stroke, missing its radius.
            # Polygonize the outer boundary (100 nm tolerance). Expansion
            # stays explicit since copper and mask-only openings both occur.
            shape=k.SHAPE_POLY_SET()
            layer=k.F_Cu if a.IsOnLayer(k.F_Cu) else k.F_Mask
            a.TransformShapeToPolygon(shape,layer,0,100,k.ERROR_OUTSIDE)
            if not shape.OutlineCount():
                raise ValueError('Empty opening at '+f.GetReference()+'.'+a.GetNumber())
            for i in candidates:
                via=plugs[i]
                gap=shape.Distance(via.GetPosition())/1e6-radii[i]-expansion
                if gap+1.e-6<threshold:
                    results.append((round(gap,6),f.GetReference(),a.GetNumber(),
                                    a.GetNetname(),via.GetNetname(),*xy(via.GetPosition())))
    return sorted(results)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('name',nargs='?',default='physical')
    cli.add_argument('--threshold',type=float,default=LAND_GAP)
    opts=cli.parse_args()
    file=(CAD if opts.name=='physical' else OUT/opts.name)/(BASE+'.kicad_pcb')
    vios=check(k.LoadBoard(str(file)),opts.threshold)
    print(f'{len(vios)} via holes within {opts.threshold} mm of a solder-mask opening on {opts.name}')
    for r in vios:
        print(*r)
    sys.exit(1 if vios else 0)
