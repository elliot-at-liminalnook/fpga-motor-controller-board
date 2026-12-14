"""Measure U2402 from the exported copper, mask, drill and print files."""
import math

import shapely as s

from ethernet_art import read_art
from ethernet_lands import WINDOW,ORIGIN,validate,compare,physical,checks
from part_evidence import LIVE,read,rows,need
from socket_plot import Window,pad


def reconcile(current,reference):
    checks(current)
    checks(reference)
    for t,old in zip(current,reference,strict=True):
        need(t['origin']=='archive' and old['origin']=='source' and t['package']==old['package']
           and t['layer']==old['layer'],'Wrong DQA layer')
        for k in ('ground_mm2','signal_area_mm2','center_hole_mm','gap_mm','points_per_mm'):
            need(abs(float(t[k])-float(old[k]))<1.e-9,'Supplier drawing changed')
        # The radial copper polygonization error at the four 50 µm
        # corners per pad is at most 1 µm. The plotter may approximate
        # the mask by a further 5 µm. Evaluate the actual plot independently.
        for k in ('open_gap_mm','stencil_gap_mm','bridge_mm','nearest_drill_edge_mm'):
            tol=.01001 if k=='open_gap_mm' else .000002
            need(abs(float(t[k])-float(old[k]))<=tol,'DQA source/export gap '+k)
        for k in ('observed_mm2','common_mm2','missing_mm2','extra_mm2','printed_on_metal_mm2'):
            limit=.000005 if t['layer']=='paste' else .004
            need(abs(float(t[k])-float(old[k]))<limit,'DQA source/export area '+k)
        need(int(t['drills_within_2mm'])==int(old['drills_within_2mm']) and
             str(t['via_in_ground_land'])==str(old['via_in_ground_land'])=='False','U2402 drill placement')
    return current


class Plot:
    def __init__(self):
        self.top=Window(WINDOW)
        self.holes=[]
        self.mask=[]
        self.prints=[]

    def drill(self,x,y,d,plated,kind):
        if math.dist((x,y),ORIGIN)<2.:
            need(plated and kind=='ViaDrill','Unexpected local drill type')
            self.holes.append((x,y,d))

    def masks(self,contours):
        for c in contours:
            g=s.Polygon(c)
            if g.intersects(self.top.rectangle):
                self.mask.append(g)

    def print_layer(self,flashes):
        for f in flashes:
            g=pad((f.x,f.y),f.geometry)
            if g.intersects(self.top.rectangle):
                need(f.ref=='U2402','Intruding print')
                self.prints.append(g)

    def verify(self,board):
        validate(board['U2402'])
        need(len(self.mask)==len(self.prints)==10,'Wrong DQA mask or print count')
        geom=physical(dict(self.top.metals()),s.union_all(self.mask),s.union_all(self.prints),self.holes)
        datum,figures=read_art(read(LIVE/'ti.json')['devices'])
        need(datum==read(LIVE/'ethernet-lands.json')['datum'],'Corner leader readback')
        return reconcile(compare(geom,figures,'archive'),rows(LIVE/'ethernet-lands.csv'))
