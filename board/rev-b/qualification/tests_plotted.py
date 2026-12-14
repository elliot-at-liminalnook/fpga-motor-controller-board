"""Break individual Gerber objects, masks and plating in disposable fixtures."""
import unittest

from cam_dimensions import (plot,drills,Size,ROUND_BODY,component_flashes,
                            component_holes,dimensions)
from mask_plot import compare


def file(layer,command,polarity='Positive'):
    return [f'%TF.FileFunction,{layer}*%',f'%TF.FilePolarity,{polarity}*%',
            '%FSLAX46Y46*%','%MOMM*%','%LPD*%','G01*',*command,'M02*']


def data(x=11.,kind='SMDPad',pin='1',net='V5',w='1'):
    return file('Copper,L1,Top',[f'%TA.AperFunction,{kind},CuDef*%',f'%ADD10R,{w}X2*%',
                '%TD*%','D10*',f'%TO.P,U1,{pin},A*%',f'%TO.N,{net}*%',f'X{round(x*1.e6)}Y-4000000D03*'])


def source():
    a=dict(x=11.,y=4.,xywh=[0.,1.,2.,1.],pin='1',net='V5',shape='RECT',corner_mm=0.,
           layers=['F.Cu','F.Paste','F.Mask'],mask_margin_mm=0.,paste_margin_mm=[0.,0.],drill=[0.,0.])
    return {'U1':dict(pads=[a],x=10.,y=4.,side='top',deg=90.,dnp=False,ref='U1')}


class PlotChecks(unittest.TestCase):
    def test_contact_readback(self):
        from socket_plot import Window
        from socket_pattern import inspection
        import shapely as s
        # A trace and a via round a rectangular inner extension in a
        # disposable plot. Include a filled zone without an aperture.
        def check(shift):
            group=['%TA.AperFunction,ViaPad*%','%ADD10C,0.4*%','%TD*%',
              '%TA.AperFunction,Conductor*%','%ADD11C,0.20*%','%TD*%',
              '%TO.N,RESERVED*%','D10*','X194000000Y-115000000D03*','%TD*%',
              '%TO.N,ENC*%','D11*',f'X{194250000+shift}Y-114000000D02*',
              f'X{194250000+shift}Y-116000000D01*','%TD*%',
              '%TO.N,GND*%','G36*','X193800000Y-115500000D02*',
              'X194200000Y-115500000D01*','X194200000Y-116000000D01*',
              'X193800000Y-116000000D01*','X193800000Y-115500000D01*','G37*','%TD*%']
            win=Window()
            plot(file('Copper,L1,Top',group),'F_Cu',record=win.add)
            one,=inspection([('J',1,'RESERVED',s.box(193.9,114.80,194.10,115.24))],win.metals())
            return one
        self.assertAlmostEqual(check(0)['clearance_mm'],.050)
        self.assertTrue(check(-50000)['conflict'])
        self.assertTrue(check(-60000)['conflict'])
        self.assertEqual(check(360000)['nearest_foreign'],'GND')

    def test_copper_drawing(self):
        a,b=plot(data(),'F_Cu')
        self.assertEqual(len(a),1)
        self.assertEqual(b,[])
        self.assertEqual(component_flashes(source(),'F_Cu',a)[0]['w_mm'],1.)
        for case in [dict(x=11.001),dict(net='GND'),dict(pin='2'),dict(w='1.001'),dict(kind='ComponentPad')]:
            with self.subTest(case=case),self.assertRaises(ValueError):
                component_flashes(source(),'F_Cu',plot(data(**case),'F_Cu')[0])
        for broken in [a+a,[]]:
            with self.assertRaises(ValueError):
                component_flashes(source(),'F_Cu',broken)

    def test_paste(self):
        burst=file('Paste,Top',['%ADD10R,1X2*%','D10*','%TO.C,U1*%','X11000000Y-4000000D03*'])
        a,b=plot(burst,'F_Paste')
        part=source()
        self.assertEqual(len(component_flashes(part,'F_Paste',a)),1)
        with self.assertRaises(ValueError):
            component_flashes(part,'F_Paste',[])
        for defect in ['dnp','turn','size']:
            bad=source()
            if defect=='dnp':
                bad['U1']['dnp']=True
            elif defect=='turn':
                bad['U1']['deg']=270.
            else:
                bad['U1']['pads'][0]['xywh'][3]=1.02
            with self.assertRaises(ValueError):
                component_flashes(bad,'F_Paste',a)
        with self.assertRaises(ValueError):
            plot(burst,'B_Paste')

    def test_injected_macro_primitive(self):
        signature='0.25X0.5X-1X0.5X1X-0.5X1X-0.5X-1X0'
        body=['%AMRoundRect*',*ROUND_BODY[:-1],ROUND_BODY[-1]+'%',
              '%ADD10RoundRect,'+signature+'*%','D10*','%TO.C,R1*%','X100000Y-2500000D03*']
        clean=file('Paste,Top',body)
        f=plot(clean,'F_Paste')[0][0]
        self.assertEqual(f.geometry,Size(1.5,2.5,.25,'ROUNDRECT',''))
        changed=[k.replace('1,$1+$1','1,$1') for k in clean]
        for defect in (changed,clean[:-2]+['%LPC*%']+clean[-2:]):
            with self.assertRaises(ValueError):
                plot(defect,'F_Paste')
        with self.assertRaises(ValueError):
            dimensions('RoundRect',signature.replace('0.5X1','0.65X1',1),'')

    def test_mask(self):
        base=[(10.5,3.),(11.5,3.),(11.5,5.),(10.5,5.),(10.5,3.)]
        rings=[base,[(x+3.,y) for x,y in base]]
        a=source()
        p=a['U1']['pads'][0]
        a['U2']={**a['U1'],'ref':'U2','x':13.,'pads':[{**p,'x':14.}]}
        result=compare(a,'F_Mask',rings)
        self.assertEqual([r['web_mm'] for r in result],[2.,2.])
        # Alter only an inside vertex, preserving the full bounding box.
        notch=base[:2]+[(11.5,3.8),(11.45,4.),(11.5,4.2)]+base[2:]
        for fixture in [rings[:1],[base,base],rings+[base],[notch,rings[1]]]:
            with self.assertRaises(ValueError):
                compare(a,'F_Mask',fixture)
        with self.assertRaises(ValueError):
            plot(file('Soldermask,Top',[]),'F_Mask')

    def test_drill_and_plating(self):
        tag=['M48','; #@! TF.FileFunction,Plated,1,6,PTH','FMAT,2','METRIC',
             '; #@! TA.AperFunction,Plated,PTH,ComponentDrill','T1C0.900','%','G90','G05',
             'T1','X11.0Y-4.0','M30']
        a=source()
        a['U1']['pads'][0]['drill']=[.90,.90]
        hits=drills(tag,True)
        self.assertEqual(component_holes(a,hits)[0]['hole_mm'],.90)
        for defect in [[],hits+hits,[(11.,4.,.9,False)],[(11.,4.,.925,True)],[(11.,4.05,.9,True)]]:
            with self.assertRaises(ValueError):
                component_holes(a,defect)
        with self.assertRaises(ValueError):
            drills(tag,False)


if __name__=='__main__':
    unittest.main()
