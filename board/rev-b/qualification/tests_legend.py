"""Reject a reversed sign, a bad outline, missing lettering and bad connector marks."""
from collections import Counter
from copy import deepcopy
import unittest

from legend_plot import strokes,pin_marker,target_rows,terminals


def project():
    return {'C1':dict(mpn='B40910A0107M100',
            pads=[dict(x=x,y=45.,pin=n,net=s) for x,n,s in [(10.,'1','LINK'),(18.3,'2','GND')]])}


class Sign(unittest.TestCase):
    def test_minus(self):
        board=project()
        fixture=[]
        for i,(ref,n,text,x,y,reach) in enumerate(terminals(board)):
            fixture.append((text,x,y+(6.7 if n else 0.),Counter({i:1})))
        actual=Counter({0:1,1:1,2:1})
        self.assertEqual(len(target_rows(board,fixture,actual)),3)
        for a in [actual-Counter({1:1}),actual+Counter({0:1})]:
            with self.assertRaisesRegex(ValueError,'stroke'):
                target_rows(board,fixture,a)
        changed=[(('-' if word=='+' else '+' if word=='-' else word),x,y,c) for word,x,y,c in fixture]
        with self.assertRaisesRegex(ValueError,'legend'):
            target_rows(board,changed,actual)
        board['C1']['pads'][0]['net']='GND'
        with self.assertRaisesRegex(ValueError,'Reversed'):
            terminals(board)

    def test_lead(self):
        p=dict(mpn='WIRE_6MM2',x=3.,y=4.,pads=[dict(pin='1',net='D2_SW')])
        self.assertEqual(terminals({'J1202':p})[0][2],'BR2 SW')
        with self.assertRaisesRegex(ValueError,'Wrong lead'):
            terminals({'J1201':p})

    def test_diode(self):
        p=dict(ref='D1',mpn='BAT54H,115',x=5.,y=6.,
               pads=[dict(pin='1',x=3.6,y=6.),dict(pin='2',x=6.4,y=6.)])
        g=['%TF.FileFunction,Legend,Top*%','%FSLAX46Y46*%','%TF.FilePolarity,Positive*%',
           '%MOMM*%','%LPD*%','%ADD12C,0.160000*%','%TO.C,D1*%','D12*',
           'X3050000Y-5100000D02*','X4170000Y-5100000D01*','%TD*%','M02*']
        a,v=strokes(g)
        self.assertEqual(len(a),0)
        self.assertEqual(pin_marker(p,v['D1'])['mark'],'bar')
        bad=deepcopy(p)
        bad['pads'][1]['pin']='1'
        bad['pads'][0]['pin']='2'
        with self.assertRaisesRegex(ValueError,'Wrong end'):
            pin_marker(bad,v['D1'])
        with self.assertRaisesRegex(ValueError,'Unrecognized'):
            strokes(g+['%LPC*%'])


if __name__=='__main__':
    unittest.main()
