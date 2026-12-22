"""Service windows have real release times and a finite end, even with spare cycles."""
from .test_hot import rows,match,unittest
from .test_feed import number,chosen
from ..lab import free_slots as f
import collections


class Packed(unittest.TestCase):
    def test_faults_and_alias(self):
        match('strip','panel','bank','patterns','free_slots')
        names=('strip','panel','bank')
        older=None
        for name in names:
            t=rows(name+'-work')
            if name!='bank':
                checks=[(x['bank'],x['n'],x['event'],x['rejected'])for x in t]
                if older:self.assertEqual(older,checks)
                older=checks
        self.assertEqual(number(t,event='upper',error=1),150)
        self.assertEqual(number(t,event='rail',error=1),150)
        self.assertEqual(number(t,event='alias_50',error=0),6)
        self.assertEqual(number(t,event='stale',error=1),6)
        for t in rows('bank-streams'):
            self.assertEqual(int(t['pulses'])*3,int(t['sum_groups']))
        self.assertEqual(sum(int(x['pulses']) for x in rows('bank-streams')[1:]),857783)
        self.assertEqual(sum(int(x['bits'])for x in rows('patterns-bits')),32640)

    def test_ordered_charges(self):
        runs=rows('free_slots-timing')
        self.assertEqual(len(runs),14688)
        target=chosen(runs,level='table',guard=24,switch=160,transfer=16,success=1)
        self.assertEqual(number(target,mode='prior'),34)
        self.assertEqual(len(target),34)
        self.assertEqual(min(int(q['capacity']) for q in target),416)
        self.assertEqual(min(int(q['control'])for q in target),63)
        self.assertEqual(min(int(q['packet'])for q in target),388)
        self.assertEqual(number(runs,level='busy',success=1),0)
        self.assertEqual(number(runs,level='table',transfer=16,guard=48,success=1),0)
        self.assertEqual(number(rows('free_slots-read'),consistent=0),0)

    def test_idle_work_does_not_borrow_a_clock(self):
        slots=rows('free_slots-edge')
        jobs=rows('free_slots-jobs')
        windows=rows('free_slots-windows')
        for mask in range(-8,9):
            for factor in (1.,1.2):
                key=dict(plan=mask,factor=factor)
                pulses=chosen(slots,**key)
                self.assertEqual(len(pulses),60)
                tests=chosen(jobs,**key,mode='prior')
                parts=chosen(windows,**key,mode='prior')
                complete=collections.Counter()
                used=collections.Counter()
                cursor=0
                ends=[0]
                for v in pulses:ends.append(ends[-1]+int(v['length']))
                for win in parts:
                    start=int(win['begin'])
                    cursor_new=int(win['end'])
                    self.assertGreaterEqual(start,cursor)
                    self.assertGreaterEqual(start,int(win['first']))
                    self.assertLessEqual(cursor_new,int(win['deadline']))
                    slot=int(win['slot'])
                    self.assertGreaterEqual(start,ends[slot])
                    self.assertLessEqual(cursor_new,ends[slot+1])
                    conversion=next((a for a in (44,2284,6124) if ends[slot]+a>=cursor_new),None)
                    self.assertIsNotNone(conversion)
                    paid=cursor_new-start
                    complete[win['job']]+=paid-int(win['overhead'])
                    used[slot]+=paid
                    cursor=cursor_new
                for task in tests:
                    self.assertEqual(complete[task['job']],int(task['work']))
                for i,r in enumerate(pulses):
                    t=int(r['length'])+int(r['carry'])-int(r['before'])
                    # Round up at most one clock per foreground operation.
                    self.assertGreaterEqual(t-used[i]+1e-5,factor*int(r['work']))
                    self.assertEqual(int(pulses[(i+1)%60]['before']),int(r['carry']))
                self.assertEqual(ends[-1],480000+mask*16)

    def test_changing_page_phase(self):
        # Every transition is insensitive to starting page in the final
        # schedule since work carries into only the next two slots.
        options=list(range(-8,9))
        for factor in (1.,1.2):
            terminals=[]
            for option in options:
                plan,_,_,steady=f.pipeline('table',f.patterns(option),factor,16,24)
                self.assertTrue(steady)
                terminals.append(plan[-1]['carry'])
            self.assertEqual(len(set(terminals)),1)

    def test_early_and_expired_feedback(self):
        match('bank_motion')
        out=rows('bank_motion-loads')
        self.assertEqual(len(out),256)
        for stage in ('current','reduced'):
            cases=chosen(out,stage=stage)
            for offset in (0,50,500):
                self.assertEqual(number(cases,lead_us=offset,passed=1,approved_map=1),32)
            self.assertEqual(number(cases,lead_us=1500,status=2,cut=0),32)
        a,b=(chosen(out,stage='current',lead_us=x)for x in (0,50))
        for old,new in zip(a,b,strict=True):
            for k in ('index','push','tilt','motor_gain','grip'):
                self.assertEqual(old[k],new[k])
            self.assertLess(abs(float(old['peak_deg'])-float(new['peak_deg'])),.06)
