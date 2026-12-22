"""Keep a physically separate authority path and the common-identity failures."""
import struct
import hashlib
from .test_hot import rows,match,unittest
from .test_feed import chosen,number
from ..lab import enrollment as e


class Renewal(unittest.TestCase):
    def test_slow_and_fast_paths_agree_over_rollover_and_each_bit(self):
        match('renewal','split','renewal_fit','split_fit','split_wire','renewal_proof',
              'endpoint','endpoint_budget','enrollment')
        ts=rows('split-trials')
        self.assertEqual(len(ts),426)
        self.assertEqual(ts,rows('renewal-trials'))
        self.assertEqual({int(t['bit']) for t in chosen(ts,name='bit',delay=47992,
                          grants=3,blocked=1)},set(range(384)))
        self.assertEqual(number(ts,name='increment',grants=264),1)
        self.assertEqual(number(ts,auth_gap=1,grants=6),2)
        self.assertEqual(number(ts,name='no_ack',active=0),1)
        self.assertEqual(number(ts,name='origin',grants=2,blocked=1),1)
        ends=[int(t['delay']) for t in ts if t['name']in ('marginal_expiry','phase_conflict')]
        self.assertEqual((min(ends),max(ends)),(47979,47992))
        self.assertLess(max(ends)/23.9976,2000.)
        slots=rows('split-dates')
        self.assertEqual(slots,rows('renewal-dates'))
        self.assertEqual(len(slots),3339)
        for t in slots:
            self.assertEqual(int(t['done'])-int(t['select']),4*384+1)
            self.assertIn(t['accepted'],('-1',t['start']))
            self.assertGreater(int(t['select'])/24.0024,799.)
            self.assertLess(int(t['done'])/23.9976,865.)

    def test_fabric_and_assumptions(self):
        self.assertTrue(all(float(t['achieved_MHz'])<24
                       for t in chosen(rows('renewal-fit'),chip='up5k')))
        self.assertEqual(number(rows('split-fit'),screen=1),6)
        self.assertEqual(number(rows('split-fit'),setup_proxy=0,chip='up5k'),2)
        self.assertEqual(number(rows('split-wire'),setup=1,verified_hold=0),12)
        self.assertEqual(number(rows('renewal-proof'),result='FAIL',expected='FAIL',
                                   witnesses=1),2)
        self.assertEqual(number(rows('renewal-proof'),result='PASS',expected='PASS'),2)

    def test_independent_record_and_first_serial_field(self):
        by_case=rows('enrollment-boot')
        self.assertEqual(len(by_case),3546)
        self.assertEqual(number(by_case,truth='exposed',error=0),12)
        self.assertEqual(number(by_case,truth='block',image=''),3528)
        self.assertEqual(number(by_case,test='near_wrap',image=''),3)
        for motor in e.WAYS:
            attempts=list(e.attacks(motor,e.binding(motor)))
            trials=chosen(by_case,motor=motor)
            for row,(name,truth,boot)in zip(trials,attempts,strict=True):
                self.assertEqual(row['test'],name)
                self.assertEqual(hashlib.sha256(boot.bytes()).hexdigest(),row['case'])
                if truth=='block':
                    self.assertNotEqual(row['error'],'0')
                    continue
                _,_,_,n,start,axis,profile,_=boot.host
                self.assertEqual(bytes.fromhex(row['image']),
                             struct.pack('<BBBBQIQ',49,axis,5,profile,n,1,start))
