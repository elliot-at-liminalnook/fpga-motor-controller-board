"""Keep incomplete diagnostics visible and isolated from motion."""
from .test_hot import rows,match,unittest
from .test_feed import chosen
from ..lab import journal as t
from ..controller import journal as j


class Journal(unittest.TestCase):
    def test_diagnostics_have_no_reset_or_clear(self):
        for op in (0,5,8,0x31,9,255):
            with self.assertRaises(ValueError):j.ask(op)
        for req in (b'',bytes(8),bytes([6,0,1,0,0,0,0,0]),
                    bytes([5,0,1,0,0,0,0,0]),bytes([7,0,1,2,0,0,0,0])):
            with self.assertRaises(ValueError):j.serial(req,1)
        for i in range(199):
            self.assertEqual(j.serial(j.ask(j.READ,i,2,300,2),2),
                     tuple(t.r.command(j.READ,k,300,2,2)for k in (i,i+1)))
        with self.assertRaises(ValueError):j.ask(j.READ,199,2)

    def test_tag_order_bit_damage_and_backlog(self):
        word=t.r.response(j.READ,199)
        packet=j.frame(77,51,[word]*2)
        self.assertEqual(len(packet),88)
        for b in range(704):
            damage=bytearray(packet);damage[b//8]^=2**(b%8)
            with self.assertRaises(ValueError):j.unpack(bytes(damage),77,51)
        for session,seq in [(1,51),(77,52),(77,50)]:
            with self.assertRaises(ValueError):j.unpack(packet,session,seq)
        for case in ([word]*3,[word[:-1]],[word,bytes(36)]):
            with self.assertRaises(ValueError):j.frame(1,8,case)
        self.assertEqual(j.unpack(j.frame(1,9,[]),1,9),())

    def test_adjacent_rollovers_only(self):
        for n in (1,7,101):
            for a,b in ((9,-13),(-120,2100),(0,-1),(922,-1501)):
                anchor=j.RING*n+a
                self.assertEqual(j.date(b%j.RING,anchor),n*j.RING+b)
            with self.assertRaises(ValueError):j.date(j.RING//2+n,n)

    def test_read_frozen_trace_across_wrap(self):
        seq=chosen(rows('journal-frames'),stride=30,fault=1)
        def returned(n):
            return j.unpack(bytes.fromhex(seq[n]['answer']),t.TAG,n+1)
        def found(n):
            x,=[p for p in returned(n)if p[0]!=j.LIVE]
            return x
        x=j.Incident.begin(found(145),found(148),t.r.SESSION,2*j.RING+145*60)
        self.assertEqual(x.trigger,2*j.RING+6039)
        self.assertFalse(x.partial)
        data=[y for k in range(152,252)for y in returned(k)]
        trace=x.assemble(data,x)
        self.assertEqual(trace[149][0],x.trigger)
        self.assertEqual(len(trace),200)
        for altered in (data[:-1],data[:12]+data[11:199],data[::-1]):
            with self.assertRaises(ValueError):x.assemble(altered,x)
        for a,b in [(145,297),(297,294),(148,148)]:
            with self.assertRaises(ValueError):
                j.Incident.begin(found(a),found(b),t.r.SESSION,a*60)
        op,k,raw=found(148)
        with self.assertRaises(ValueError):
            j.Incident.begin(found(145),(op,k,raw[:-1]+bytes([raw[-1]&247])),
                             t.r.SESSION,145*60)

    def test_full_acquisition_does_not_imply_full_export(self):
        match('journal')
        a=rows('journal-runs')
        self.assertEqual(len(a),20)
        self.assertTrue(all(k['length']=='200'and k['high']=='2'for k in a))
        self.assertTrue(all(int(k['skipped'])>16000 for k in a if k['stride']=='1'))
        p=rows('journal-permission')
        self.assertEqual(len(p),30)
        for state in ('healthy','one','two','old','stop'):
            items=chosen(p,action=state)
            self.assertEqual(len(items),6)
            self.assertEqual(len({u['decisions']for u in items}),1)
            self.assertEqual(int(items[0]['first_stop']),-1 if state=='healthy' else
                             364 if state=='stop' else 366)
