"""A panel revision, mirror or mistaken nominal height must change the result."""
from copy import deepcopy
import math
import subprocess
import unittest

from header_fit import DOC,OUT,inspect,rows,read,read_figure,TRIALS


class Header(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.part=read(OUT/'live'/'board.json')['J1901']
        cls.model=next(q for q in rows(OUT/'live'/'body-clearance.csv') if q['id']=='J1901')

    def test_drawing_and_extraction_failure(self):
        svg=subprocess.check_output(['pdftocairo','-svg','-f','2','-l','2',str(DOC),'-'])
        values=read_figure(svg)
        self.assertAlmostEqual(values['body_depth_mm'],4.25,delta=.003)
        self.assertEqual(len(values['signal_width_mm']),5)
        self.assertAlmostEqual(max(values['anchor_depth_mm']),2.2,delta=.003)
        with self.assertRaises(ValueError):
            read_figure(svg.replace(b'stroke-dasharray',b'removed'))

    def test_bad_tail_pitch_body_orientation(self):
        for item in [dict(dz=7.9),dict(h=4.25),dict(w=18.),dict(y=float(self.model['y'])+.05)]:
            with self.assertRaises(ValueError):
                list(inspect(self.part,{**self.model,**item}))
        for what in ('rotate','mirror','pitch','tab'):
            t=deepcopy(self.part)
            if what=='rotate':
                t['deg']=180.
            if what=='mirror':
                for pad in t['pads']:
                    pad['xywh'][0]*=-1
            if what=='pitch':
                t['pads'][1]['xywh'][0]+=.01
            if what=='tab':
                t['pads'].pop()
            with self.assertRaises(ValueError):
                list(inspect(t,self.model))

    def test_independent_corner_rotation(self):
        import shapely as s
        from shapely.affinity import rotate,translate
        entries=[q for q in inspect(self.part,self.model) if q['case']=='half' and q['trial']=='loose']
        self.assertEqual(len(entries),14)
        t=TRIALS['loose']
        for item in entries:
            p=next(p for p in self.part['pads'] if p['pin']==item['pin'])
            x,y,w,h=p['xywh']
            r=p['corner_mm']
            cx=x
            cy=item['terminal_y_mm']-self.part['y']
            dx,dy=item['width_mm']/2,item['depth_mm']/2
            lead=s.box(cx-dx,cy-dy,cx+dx,cy+dy)
            pad=s.box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r-t.paste,quad_segs=48)
            self.assertGreater(item['printed_mm2'],0.)
            for a in (-1.,0.,1.):
                for k in range(16):
                    angle=math.pi*k/8.
                    body=rotate(lead,a,origin=(0.,0.))
                    shift=lambda q:q*t.radius+math.copysign(t.lead,q)
                    actual=translate(body,shift(math.cos(angle)),shift(math.sin(angle)))
                    self.assertGreaterEqual(pad.intersection(actual).area+1.e-10,item['printed_mm2'])


if __name__=='__main__':
    unittest.main()
