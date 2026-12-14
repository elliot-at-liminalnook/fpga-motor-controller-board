"""Plant defects in memory after building a genuine observation set with inventory.py."""
from copy import deepcopy
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest
import inventory as i


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        live=i.OUT/'live'
        cls.data=(
            json.loads((live/'board.json').read_text()),i.schematic(live/'fresh.xml'),
            i.bill(i.ELEC/'parts.csv'),i.rows(i.DESIGN/'out/physical/placement.csv'),
            i.rows(i.ELEC/'connections.csv'),i.rows(live/'RevB-H-all.csv'),i.rows(live/'RevB-H-fitted.csv'))
        cls.good,cls.pins=i.reconcile(*cls.data)
        if cls.good['mismatches']:
            raise ValueError('Refresh inventory.py first or fix the original discrepancy')

    def challenge(self,index,mutate,ref):
        d=list(self.data)
        d[index]=deepcopy(d[index])
        mutate(d[index])
        found=i.reconcile(*d)[0]['mismatches']
        self.assertIn(ref,found)

    def test_reconciled(self):
        self.assertEqual(self.good['optional'],['R2304'])
        self.assertEqual(self.good['counts']['symbol_pins'],len(self.pins))
        self.assertEqual([r['ref'] for r in self.pins if r['physical_pad_count']!=1],['J2401'])
        self.assertEqual(sum(r['intentional_open'] for r in self.pins),self.good['counts']['intentional_open'])

    def test_rotation_and_population(self):
        self.challenge(5,lambda d:next(r for r in d if r['Ref']=='U2401').update(Rot='12.5'),'U2401')
        self.challenge(6,lambda d:d.append(next(r for r in self.data[5] if r['Ref']=='R2304')),'R2304')
        self.challenge(3,lambda d:d[0].update(X_mm='0'),self.data[3][0]['Reference'])

    def test_lost_pad_and_short(self):
        self.challenge(0,lambda d:d['J2401']['pads'].remove(next(p for p in d['J2401']['pads']
                                                              if p['pin']=='SH')),'J2401')
        self.challenge(0,lambda d:d['Q101']['pads'][0].update(net='fabricated_net'),'Q101')
        self.challenge(0,lambda d:d.pop('C101'),'C101')
        self.challenge(4,lambda d:d.append(dict(d[0],Pin='999')),self.data[4][0]['Ref'])
        self.challenge(4,lambda d:d[0].update(Signal='UNKNOWN'),self.data[4][0]['Ref'])

    def test_suffix_and_dnp(self):
        self.challenge(2,lambda d:d['R2304'].update(dnp=False),'R2304')
        self.challenge(1,lambda d:d['C105'].update(mpn='C1210J155K1RAC'),'C105')
        self.challenge(0,lambda d:d['C105'].update(maker='Unknown'),'C105')
        self.challenge(2,lambda d:d.pop('J101'),'J101')

    def test_repeated_index(self):
        with self.assertRaises(ValueError):
            i.index([dict(ref='A'),dict(ref='A')],'ref')
        with self.assertRaises(ValueError):
            i.reconcile(*self.data[:4],self.data[4]+[self.data[4][0]],*self.data[5:])

    def test_quantity(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/'parts.csv'
            rows=i.rows(i.ELEC/'parts.csv')
            rows[0]['Quantity']='999'
            i.table(p,rows)
            with self.assertRaises(ValueError):
                i.bill(p)


if __name__=='__main__':
    unittest.main()
