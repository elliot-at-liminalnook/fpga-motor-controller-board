"""Signal routing on a scratch board. Replaying selected paths never recompiles the search."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
import pcbnew as k

from design import ROOT,HERE,OUT,G,V,A,P,BASE
from layout import TOP,G1,P2,MID,G4,BOT,LAYERS,xy
from spacing import HOT,GAP

CACHE=HERE/'routes'


def read_tracks(board,skip=()):
    """A flat, sorted list of copper primitives, with no volatile object identifiers."""
    pieces=[]
    for t in board.GetTracks():
        if t.m_Uuid.AsString() in skip:
            continue
        n=t.GetNetname()
        if isinstance(t,k.PCB_VIA):
            pieces.append([n,'via',t.GetWidth(k.F_Cu)/1e6,*xy(t.GetPosition()),t.GetDrillValue()/1e6])
        else:
            assert isinstance(t,k.PCB_TRACK) and t.GetClass()=='PCB_TRACK'
            pieces.append([n,k.LayerName(t.GetLayer()),t.GetWidth()/1e6,*xy(t.GetStart()),*xy(t.GetEnd())])
    return sorted(pieces)


def store(file,pieces):
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text('[\n'+',\n'.join('  '+json.dumps(p,separators=(',',':')) for p in sorted(pieces))+'\n]\n')


def replay(cell,pieces,rename=lambda n:n):
    for n,layer,width,x,y,*other in pieces:
        net=rename(n)
        if layer=='via':
            cell.via(net,x,y,width,other[0])
        else:
            cell.track(net,[(x,y),tuple(other)],width,layer)


def engine(board,name,*,layers=(TOP,BOT),blocks=(),free=(V,),pitch=.1,track=.18,via=.55,
           drill=.25,via_cost=12,min_width=.15,clearance=.15,slack=.024,costs=None,window=None,mapmaker=None):
    # Read-only reuse. The first-party router defaults to four layers. Its
    # copper-layer inventory is scoped to this separate B generation process.
    router_path=ROOT/'tools/router'
    if str(router_path) not in sys.path:
        sys.path.insert(0,str(router_path))
    import negotiate as routing
    routing.USE_GPU=False
    routing.bl.COPPER=LAYERS.copy()
    assert routing.FAST is not None,'local gcc A* engine unavailable'
    log=OUT/(name+'-router.log')
    def message(s):
        with log.open('a') as f:
            f.write(str(s)+'\n')
    log.write_text(f'{name} {layers} grid {pitch} mm, track {track} via {via}/{drill}, copper {LAYERS}\n')
    class NoViaInPad(routing.Negotiator):
        def _maps_numpy(self,net):
            return super()._maps_numpy(net) if mapmaker is None else mapmaker(self,net)

        def _raw_maps(self,n):
            paths,holes=super()._raw_maps(n)
            # Reserve solder-mask openings even on the via's own net. The via
            # barrel edge must be at least 0.15 mm from an ordinary SMD pad.
            if not hasattr(self,'hole_mask'):
                mask=np.ones_like(holes)
                # The island finder can temporarily hide unrelated pads
                # and tracks. Derive physical exclusions from the full board.
                for fp in board.GetFootprints():
                    for a in fp.Pads():
                        if a.GetAttribute()!=k.PAD_ATTRIB_SMD or not a.GetLayerSet().Contains(k.F_Mask):
                            continue
                        r=a.GetBoundingBox()
                        extra=drill/2+.15+max(.025,a.GetSolderMaskExpansion(k.F_Mask)/1e6)+1.e-6
                        x0,x1=r.GetLeft()/1e6-extra,r.GetRight()/1e6+extra
                        y0,y1=r.GetTop()/1e6-extra,r.GetBottom()/1e6+extra
                        ia,ib=np.searchsorted(self.g.xs,[x0,x1])
                        ja,jb=np.searchsorted(self.g.ys,[y0,y1])
                        mask[ja:jb,ia:ib]=False
                # Existing via barrels are not legal new drill locations,
                # even when the copper belongs to the same net. Openings
                # may lie between grid points at the SOM escape vias.
                for via in board.GetTracks():
                    if not isinstance(via,k.PCB_VIA):
                        continue
                    x,y=xy(via.GetPosition())
                    limit=via.GetDrillValue()/2e6+drill/2+self.hole_gap+self.slack
                    i,j=np.searchsorted(self.g.xs,[x-limit,x+limit])
                    p,q=np.searchsorted(self.g.ys,[y-limit,y+limit])
                    d2=(self.g.xs[None,i:j]-x)**2+(self.g.ys[p:q,None]-y)**2
                    mask[p:q,i:j]&=d2>=limit**2
                self.hole_mask=mask
            holes&=self.hole_mask
            return paths,holes
    original=routing.bl.Grid
    try:
        if window is not None:
            def limited(board,unused,pitch,**options):
                return original(board,window,pitch,**options)
            routing.bl.Grid=limited
        neg=NoViaInPad(board,layers,width=track,clearance=clearance,via=via,drill=drill,pitch=pitch,
                       via_cost=via_cost,layer_cost=costs or {MID:1.18,BOT:1.05},free_nets=free,
                       plane_layers=(P2,G1,G4),blocks=blocks,slack=slack,edge_clearance=.5,
                       hole_clearance=.25,hole_gap=.35,min_width=min_width,log=message,
                       pair_rule=(sorted(HOT),['unconnected-*'],GAP))
    finally:
        routing.bl.Grid=original
    neg.full_board=board
    return neg


def anchor(neg,x,y,layer=TOP):
    i,j=neg.g.cell(x,y)
    assert neg.g.inside(i,j)
    assert max(abs(neg.g.xs[i]-x),abs(neg.g.ys[j]-y))<1e-6,(x,y,neg.g.xs[i],neg.g.ys[j])
    return frozenset([(neg.layers.index(layer),j*neg.nx+i)])


def solve(neg,todo,rounds=80,timeout=600,pack=True,partial=False):
    before={t.m_Uuid.AsString() for t in neg.board.GetTracks()}
    start=time.monotonic()
    print('Solving',len(todo),'signals,',sum(len(v) for v in todo.values()),'terminals',flush=True)
    result=neg.run(todo,rounds=rounds,patience=24,time_limit=timeout,pack=pack)
    print(f"{time.monotonic()-start:.1f} s, {result['rounds']} passes. "
          f"Conflicts {len(result['in_conflict'])}, omitted {sorted(result['clashing'])}, "
          f"unreachable {result['no_path']}",flush=True)
    if not partial and (result['no_path'] or result['clashing']):
        raise RuntimeError('routing incomplete')
    neg.lay(skip=result['clashing'])
    pieces=read_tracks(neg.board,before)
    print(f"{len(pieces)} new primitives with {sum(p[1]=='via' for p in pieces)} vias",flush=True)
    return pieces
