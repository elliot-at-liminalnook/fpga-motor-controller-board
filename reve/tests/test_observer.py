"""Budget changes cannot silently extend permission or weaken the clock gate."""
from .test_hot import rows,match,unittest
from .test_feed import chosen,number
from ..lab import option,advance_mark
from ..lab.records import EVIDENCE
import json


class Scheduled(unittest.TestCase):
    def test_measured_clock_repairs_old_wheel_receiver(self):
        match('observer','observer_fit')
        current=rows('observer-dates')
        old=rows('split-dates')
        self.assertEqual(len(old),3339)
        self.assertEqual([{k:r[k]for k in old[0]}for r in current[:len(old)]],old)
        runs=rows('observer-tests')
        self.assertEqual(len(runs),473)
        self.assertEqual(number(runs[:426],legacy=519),14)
        self.assertEqual(number(runs[:426],failed=-1),426)
        self.assertEqual(number(runs,name='reversed',first=-1),1)
        self.assertEqual(number(runs,missed=1),1)
        self.assertEqual(number(runs,name='freeze_both',missed=1,off=-1),1)
        for row in runs[426:]:
            if row['name']in ('reversed','freeze_both'):continue
            self.assertTrue(0<int(row['failed'])<=int(row['off'])<=int(row['failed'])+2)
            if row['name']=='bit':self.assertLessEqual(int(row['after']),204)
        self.assertEqual(set(int(x['inject'])for x in chosen(runs[426:],name='bit')),set(range(40)))
        fitted=rows('observer-fit')
        self.assertEqual(number(fitted,chip='25k',screen=1,hold='unknown'),3)
        self.assertEqual(number(fitted,chip='up5k',screen=0,timing=1,resources=0),3)
        self.assertEqual(number(fitted,chip='up5k',setup_proxy=0),1)

    def test_scheduler_keeps_load_limits_and_network_bound(self):
        match('option','advance_mark')
        self.assertIn('u32(offset)+24000u',advance_mark.normalized())
        table=rows('option-summary')
        self.assertEqual(number(table,all=34),56)
        for name in [dict(level='busy'),dict(service='single'),dict(marker=100),dict(lead_us=65)]:
            self.assertEqual(number(table,all=34,**name),0)
        self.assertEqual(number(table,all=34,khz=8,service='relay',lead_us=80),6)
        rerun=option.latency(8,80,'relay','remote')
        self.assertEqual(rerun['ninety_over'],4)
        for r in rows('option-latency'):
            self.assertTrue(float(r['ninety'])<=float(r['continuous_bound'])<float(r['ninety'])+1.)
        for marker in (100,150):
            for n in range(-8,9):
                ticks=option.patterns(n)
                track=option.pipeline('table',ticks,1.2,16,24)
                case=option.schedule(track,ticks,'table',n,1.2,8,80,'relay',160,320,marker)
                self.assertEqual(case['passed'],int(marker==150))
                self.assertEqual(case['missed'],'' if marker==150 else 'timer')
        records=rows('advance_mark-units')
        failure=chosen(records,test='undetected',axes=48)
        self.assertEqual(sum(int(v['outside'])for v in failure),46488)
        self.assertGreaterEqual(min(int(v['ready_us'])for v in records),147)
        for r in rows('advance_mark-spread'):
            self.assertEqual(int(r['max_ps'])>5_000_000,r['test']=='undetected')
            if r['test']=='paced':self.assertEqual(int(r['epochs']),1_000_000)
        old=json.loads((EVIDENCE/'array.json').read_text())['results']['runs']
        new=json.loads((EVIDENCE/'advance_mark.json').read_text())['results']['runs']
        self.assertEqual(set(old),set(new))
        for k,r in old.items():self.assertEqual(r['in'],new[k]['in'])
