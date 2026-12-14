"""Summarize the original triangular mesh solves without supplying their fields to PyPEEC."""
from pathlib import Path
import sys
import numpy as np
from provenance import DESIGN, PCB, sha, save

sys.path.insert(0,str(DESIGN/'fields'))
from division import ROOT, point, components
from eddy_review import checked


def sample(key):
    import math
    d=checked(ROOT/key,'AU',sha(PCB))
    names=d['names'][:7]
    c,r=components('AU',names,50.4)
    def value(eddy):
        a,b,*i=point(d,10.,50.4,induced=eddy)
        if not (a>0 and b>0 and len(i)==len(names) and math.isfinite(max(i))):
            raise ValueError('Invalid primary results')
        return dict(mohm=a,nH=b,share=dict(zip(names,i)))
    return dict(pcb=d['PCB'],leg=d['leg'],height=d['package_height_mm'],
                bulk_height=d['bulk_height_mm'],radius=d['wire_radius_mm'],window=d['bound_mm'],
                foil=d['foil_mm'],wall=d['wall_mm'],temp=d['temp_C'],tag=key,
                h=d['h_mm'],pitch=d['pitch_mm'],frequency_MHz=10.,bus_V=50.4,
                dc0_nH=d['L_nH'][0,0],dc0_mohm=d['R_mOhm'][0,0],
                capacitors_nF=c.tolist(),losses_mohm=r.tolist(),
                fixed=value(False),induced=value(True))


if __name__=='__main__':
    save(Path(sys.argv[1]),[sample(key) for key in sys.argv[2:]])
