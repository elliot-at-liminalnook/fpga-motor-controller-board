import unittest
from revc import flight as f


class RecorderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.points={name:{r[0]:dict(zip(f.FIELDS[1:-1],r,strict=True))
                         for r in f.reference(name,n,step,pre,post)
                         if r[0] in (2000,3270,3400,3488,3490,6227,n-1)}
                    for name,n,step,pre,post in f.scenarios() if name in ('blocked','failed','ready','gaps')}

    def test_pinned_payload_survives_second_cause_and_backpressure(self):
        source=list(f.sequence('ready',3271))
        snap=[word for i in range(1280,3271,10) for word in source[i][:4]]
        self.assertEqual(len(snap),800)
        digest=f.folded(snap,2166136261)
        for case in ('blocked','failed','ready'):
            for n in (3270,3400,3488):
                r=self.points[case][n]
                self.assertEqual((r['pinned'],r['partial'],r['saved']),(digest,0,200))
            p=self.points[case][3488]
            self.assertEqual((p['flags'],p['fault'],p['all_codes'],p['serial']),(2,64,96,2))
            p=self.points[case][3490]
            self.assertEqual((p['flags'],p['fault'],p['state'],p['all_codes']),(4,0,0,0))

    def test_forced_seal_wrap_and_gaps(self):
        self.assertEqual(self.points['ready'][2000]['missing'],0)
        self.assertEqual(self.points['gaps'][3270]['partial'],1)
        self.assertEqual(self.points['gaps'][7199]['missing'],51)
        for case in ('blocked','failed','ready'):
            r=self.points[case][6227]
            self.assertEqual((r['saved'],r['partial'],r['state']),(171,1,2))

    def test_account_all_records(self):
        for case,queued,lost in (('ready',1,0),('blocked',32,788),('failed',0,820)):
            r=self.points[case][8199]
            self.assertEqual((r['level'],r['drops']),(queued,lost))
            sent=sum(item[f.FIELDS.index('sent')-1] for item in f.reference(case,8200,10,150,50))
            self.assertEqual(sent+queued+lost,820)
