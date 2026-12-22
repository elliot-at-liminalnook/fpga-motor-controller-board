import unittest

from .test_coupled_wheel import validate
from .test_balance import rows
from ..lab import wheel_closed as x


class Rolling(unittest.TestCase):
    def test_all_conditions_and_placement(self):
        validate(self,'wheel_counters')
        data=rows('wheel_counters-cases')
        self.assertEqual(len(data),224)
        self.assertEqual({int(r['index']) for r in data},set(x.LOCKED))
        for i in x.LOCKED:
            device=[r for r in data if int(r['index'])==i]
            keys=[(r['mount'],r['mode'],r['source'],r['fault']) for r in device]
            self.assertEqual(keys,list(x.cases()))
            for r in device:
                f=r['fault']
                if f=='clean':
                    bad=r['mount']=='tall' and r['mode']=='height'
                    self.assertEqual(int(r['passed']),int(not bad))
                    if r['mode']=='tuned' and r['source']=='refine':
                        self.assertLess(float(r['after_deg']),2.14)
                elif f=='both':
                    self.assertEqual(r['issue'],'0')
                    self.assertGreater(float(r['peak_deg_error']),90.)
                    self.assertGreater(int(r['reverse_deg']),x.h.EVENT)
                    self.assertGreater(int(r['cut'])*10,int(r['reverse_deg']))
                elif f in ('count','hall'):
                    flag=32 if f=='count' else 64
                    self.assertEqual(int(r['issue']),0x1000000+flag)
                    self.assertGreater(float(r['denied_ms']),630.)
                    self.assertEqual(r['passed'],'0')
                else:
                    self.assertEqual(f,'drift')
                    self.assertEqual(r['passed'],'1')

    def test_reversals_occur_after_shared_failure(self):
        traces=rows('wheel_counters-signals')
        severe=[r for r in traces if r['fault']=='both' and int(r['slot'])>=x.h.EVENT and
              abs(float(r['command_A']))>1 and abs(float(r['torque_Nm']))>.1 and
              float(r['command_A'])*float(r['torque_Nm'])<0.]
        self.assertEqual({int(v['index']) for v in severe},set(x.LOCKED))
        self.assertGreater(max(abs(float(r['torque_Nm'])) for r in severe),2.6)
        for i in x.LOCKED:
            hit=[r for r in severe if int(r['index'])==i]
            self.assertEqual(len(set(v['count'] for v in hit)),1)
            self.assertEqual(len(set(v['word'] for v in hit)),1)
