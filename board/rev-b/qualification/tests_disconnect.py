"""The old route loses the pull before the receiver. Restore it in memory only."""
from copy import deepcopy
import json
import unittest
from inventory import DESIGN,HERE,OUT
from disconnect import Cache,LINES,cuts,parse,replay
from layout import LAYERS,leg_cells


def restore(cell,metal,current,old):
    def piece(record):
        name,layer,w,x,y,*tail=record
        p=cell.coord(x,y)
        if layer=='via':
            return metal.barrels,[*p,tail[0],'',list(range(6))]
        return metal.tracks,[LAYERS.index(layer),w,*p,*cell.coord(*tail)]
    for record in current:
        if record[0]!=metal.net or record in old:
            continue
        seq,item=piece(record)
        coincident,=[p for p in seq if all(abs(a-b)<.00001 if isinstance(a,(float,int)) else a==b
                                     for a,b in zip(item,p,strict=True))]
        seq.remove(coincident)
    for record in old:
        if record[0]==metal.net and record not in current:
            seq,item=piece(record)
            seq.append(item)


class Permission(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=Cache()
        cls.board=json.loads((OUT/'live'/'board.json').read_text())
        cls.parts=parse(OUT/'live'/'fresh.xml')

    def test_fault_injection_is_local(self):
        a=self.c.read('ALLOW_A')
        t,v=deepcopy((a.tracks,a.barrels))
        a.barrels[0][-1].pop()
        a.tracks[0][1]=0.
        a.tracks.pop()
        b=self.c.read('ALLOW_A')
        self.assertEqual((b.tracks,b.barrels),(t,v))

    def test_single_cut(self):
        for n in LINES:
            all_cuts=list(cuts(n,self.board,self.c.read(n)))
            self.assertGreater(len(all_cuts),150)
            self.assertEqual([r['item'] for r in all_cuts if r['floating']],[])
            self.assertEqual(next(r['isolated'] for r in all_cuts if r['type']=='series part'),12)

    def test_out_of_order_pull(self):
        # PCB 7cf915dd. Reconstruct only the changed branch of the A-U cell.
        current=json.loads((DESIGN/'routes'/'leg.json').read_text())
        old=json.loads((HERE/'old-mask-routes.json').read_text())
        cell=next(leg_cells(None))
        for n,bad in [('ALLOW_A',8),('BLOCK_B',4)]:
            metal=self.c.read(n)
            restore(cell,metal,current,old)
            faults=list(cuts(n,self.board,metal))
            floating=[r for r in faults if r['floating']]
            self.assertEqual(len(floating),bad)
            self.assertEqual({r['floating'] for r in floating},{1,2})
            self.assertTrue(all(r['unbiased'].startswith('U10') for r in floating))

    def test_wrong_pull(self):
        test=deepcopy(self.board['R129'])
        sense=next(p for p in test['pads'] if p['pin']=='2')
        sense['net']='GND'
        with self.assertRaises(AssertionError):
            list(cuts('BLOCK_B',dict(self.board,R129=test),self.c.read('BLOCK_B')))

    def test_grant_can_remain_without_output(self):
        missing,checks=replay(self.parts,self.board,'DRIVER_EN',['U101.14'],[],{})
        self.assertEqual(missing,['AU.DRVH'])
        self.assertEqual(checks,14)
        for level in (0,1):
            missing,_=replay(self.parts,self.board,'ALLOW_A',['U107.10'],['U107.10'],{'U107.10':level})
            self.assertEqual(missing,[] if level else ['AU.DRVL'])


if __name__=='__main__':
    unittest.main()
