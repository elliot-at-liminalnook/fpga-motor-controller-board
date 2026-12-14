"""Check the DF40 finger restrictions in plotted top copper.

Reconstruct only the window around the module. Keep closed Gerber flashes
before drilling. Insulation cannot depend on a hole through the annulus.
Use a separate parser and drawing representation from the KiCad check.
"""
from collections import defaultdict
from pathlib import Path

import shapely as s

from part_evidence import need
from socket_pattern import SITES,strips,inspection


def pad(location,aperture):
    x,y=location
    r=aperture.corner
    w,h=aperture.w/2-r,aperture.h/2-r
    if aperture.shape=='CIRCLE':
        a=s.Point(x,y)
    else:
        a=s.box(x-w,y-h,x+w,y+h)
    return a.buffer(r,quad_segs=96) if r else a


class Window:
    def __init__(self,bounds=(183.,110.,201.,132.)):
        self.traces=defaultdict(list)
        self.bounds=bounds
        self.rectangle=s.box(*bounds)

    def add(self,net,kind,a,points):
        x,y=zip(*points)
        limit=max(a.w,a.h)/2 if a else 0.
        left,top,right,bottom=self.bounds
        if max(x)+limit<left or min(x)-limit>right or max(y)+limit<top or min(y)-limit>bottom:
            return
        if kind=='draw':
            need(a.shape=='CIRCLE' and len(points)==2,'Unexpected track')
            g=s.LineString(points).buffer(a.w/2,quad_segs=96)
        elif kind=='flash':
            g=pad(points[0],a)
        else:
            need(kind=='region' and a is None,'Unexpected copper')
            g=s.Polygon(points)
            # KiCad cuts holes in filled zones with coincident return
            # paths. Polygonize the outline, dropping collapsed cut edges.
            if not g.is_valid:
                g=s.make_valid(g,method='structure',keep_collapsed=False)
            need(g.is_valid and g.area>0,'Top fill damaged')
        piece=g.intersection(self.rectangle)
        if not piece.is_empty:
            need(bool(net),'Unassigned copper in inspected region')
            self.traces[net].append(piece)

    def metals(self):
        for k,v in self.traces.items():
            yield k,s.union_all(v,grid_size=.000001)

    def check(self,board,source):
        old={(r['ref'],int(r['pin'])):r for r in source}
        new=list(inspection(strips(board),self.metals()))
        need(len(new)==len(old)==120 and {r['ref'] for r in new}==set(SITES),'DF40 coverage')
        for r in new:
            other=old.pop((r['ref'],int(r['pin'])))
            need(not r['conflict'] and str(other['conflict'])=='False' and r['net']==other['net'],
                 'Unrelated copper at a DF40 contact in source or plot')
            r['source_mm']=float(other['clearance_mm'])
            r['delta_um']=1000.*abs(r['clearance_mm']-r['source_mm'])
            # The source approximates arcs. Do not reuse the difference
            # tolerance to excuse an intrusion on either representation.
            need(r['delta_um']<6.,'Reread DF40 source/plot difference')
        return new
