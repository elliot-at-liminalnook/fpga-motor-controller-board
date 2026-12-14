"""Independent top and back Gerber readback around the shield capacitor."""
import shapely as s

from part_evidence import need
from shield_contact import CLEAN,WINDOW
from socket_plot import Window


def measure(metal,mask,layer,grid):
    """Repeat local nominal gaps on two outer layers and exclude extra mask windows."""
    old,=[r for r in grid if r['layer']==layer and r['variant']=='board']
    expected=float(old['shield_to_GND_mm'])
    shield=metal['CHASSIS']
    gnd=metal['GND']
    gap=shield.distance(gnd)
    # KiCad's maximum shape approximation is 5 µm per boundary.
    need(abs(gap-expected)<=.01001,'Shield-to-ground distance mismatch')
    area=shield.intersection(CLEAN).area
    need(abs(area-float(old['shield_slot_mm2']))<1.e-6 and area>CLEAN.area-1.e-6,
         'Unexpected copper below capacitor')
    need(not mask.is_empty and not mask.intersects(CLEAN),'Unexpected wash opening at C2412')
    return dict(layer=layer,source_gap_mm=expected,plot_gap_mm=gap,change_um=(gap-expected)*1000.,
                shield_trial_mm2=area,mask_distance_mm=mask.distance(CLEAN))


class ShieldPlot:
    def __init__(self):
        self.metal={k:Window(WINDOW) for k in ('F','B')}
        self.mask={}

    def record(self,layer,contours):
        need(layer.endswith('_Mask'),'Expected solder mask')
        pieces=[]
        for c in contours:
            x,y=zip(*c)
            if max(x)<WINDOW[0] or max(y)<WINDOW[1] or min(x)>WINDOW[2] or min(y)>WINDOW[3]:
                continue
            pieces.append(s.Polygon(c))
        self.mask[layer[0]]=s.union_all(pieces)

    def verify(self,grid):
        return [measure(dict(self.metal[k].metals()),self.mask[k],k+'.Cu',grid) for k in ('F','B')]
