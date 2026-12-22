"""No authority from reducing or restoring optional braking."""
import ctypes as ct
from itertools import product
from .test_hot import unittest,np,match,rows
from .test_feed import chosen,number
from ..lab import recover as a

U,I,L=ct.c_uint32,ct.c_int32,ct.c_uint64


class Plan(ct.Structure):
    _fields_=[('knee',U),('span',U),('kind',U),('direction',I)]


class Frame(ct.Structure):
    _fields_=([(k,U)for k in ('seq','live','coast','valid')]+
              [(k,L)for k in ('clock','end','observation')]+
              [('limit',I),('goal',I),('bus',U),('speed',I)])


class Log(ct.Structure):
    _fields_=[('seq',U),('keep',U),('report',U),('blocked',U),('at',L),('plan',Plan)]


class Memory(ct.Structure):
    _fields_=[('base',Log),('step',U),('predict',U),('previous',U)]


def packet(i,voltage=44500,current=-24000,sign=1,**args):
    now=i*50
    data=Frame(i,1,1,1,now,now+50,now-50,50000,current*sign,voltage,240*sign)
    for k,v in args.items():setattr(data,k,v)
    return data


class Coasting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lib,_=a.r.build('trial_braking',['reve/lab/coasting.c'],c=True,shared=True)
        cls.fn=ct.CDLL(str(lib)).e_trial_braking
        cls.fn.restype=U
        cls.fn.argtypes=[ct.POINTER(Memory),ct.POINTER(Plan),ct.POINTER(Frame),
                         U,U,ct.POINTER(I)]

    def invoke(self,m,f,p,step=0,predict=0,success=True):
        out=I(90000)
        result=self.fn(m,p,f,step,predict,out)
        self.assertEqual(bool(result),success)
        if not success:
            self.assertEqual(out.value,0)
            self.assertTrue(m.base.blocked)
        else:
            self.assertLessEqual(abs(out.value),abs(f.goal))
            self.assertGreaterEqual(out.value*f.goal,0)
        return out.value

    def test_reduction_and_recovery_at_both_signs(self):
        values=[44000,45000,45120,45300,46000,45000,42500,43500]
        for direction,step,predict in product((-1,1),(0,25,75,200,10000),(0,1)):
            if not step and predict:continue
            plan=Plan(45000,800,2,direction)
            m=Memory()
            old=0
            allowed=10000
            for i,v in enumerate(values,1):
                f=packet(i,v,sign=direction)
                out=self.invoke(m,f,plan,step,predict)
                projected=v+(min(1000,max(0,v-old)) if predict and i>1 else 0)
                limit=max(0,min(10000,((45800-projected)*10000)//800))
                allowed=min(limit,allowed+(step or 10000))
                self.assertEqual(out,-direction*(24000*allowed//10000))
                self.assertEqual(m.base.keep,allowed)
                old=v
            self.assertTrue(m.base.report)

    def test_unavailable_or_corrupt_cannot_arm_or_recover(self):
        bad={'seq':(1,3),'live':(0,2),'coast':(0,2),'valid':(0,2),'clock':(101,99,2**64-1),
             'end':(0,149),'observation':(51,101,0),'limit':(-1,0,15000,60001),
             'goal':(-50001,50001,-2**31,2**31-1),'speed':(-200,-1,4,3001,-2**31),
             'bus':(0,7999,58001,2**32-1)}
        for step in (0,75):
            for key,choices in bad.items():
                for wrong in choices:
                    m=Memory()
                    p=Plan(45000,800,2,1)
                    self.invoke(m,packet(1),p,step)
                    self.invoke(m,packet(2,**{key:wrong}),p,step,success=False)
                    self.invoke(m,packet(3,current=20000),p,step,success=False)

    def test_unchanged_configuration(self):
        for key,value in [('knee',45001),('span',600),('direction',-1),('kind',1)]:
            m=Memory()
            p=Plan(45000,800,2,1)
            self.invoke(m,packet(1),p,75)
            setattr(p,key,value)
            self.invoke(m,packet(2),p,75,success=False)
        for new,t in [(50,0),(75,1),(10001,0)]:
            m=Memory()
            p=Plan(45000,800,2,1)
            self.invoke(m,packet(1),p,75,0)
            self.invoke(m,packet(2),p,new,t,success=False)

    def test_latched_and_remembered_alternatives(self):
        for rule in [1,3]:
            m=Memory()
            p=Plan(45000,800,rule,1)
            self.invoke(m,packet(1,45200),p)
            value=self.invoke(m,packet(2,42000),p)
            self.assertEqual(value,0 if rule==1 else -18000)
            self.assertEqual(self.invoke(m,packet(3,46000,current=1800),p),1800)
            self.assertEqual(self.invoke(m,packet(4,42000),p),value)
            self.assertEqual(m.base.report,1)

    def test_recovery_misses_holdout_impulse_and_sensors_matter(self):
        match('shed','recover','brake_trials')
        self.assertEqual(len(rows('shed-cases')),176)
        self.assertEqual(len(rows('recover-cases')),200)
        sims=rows('brake_trials-cases')
        self.assertEqual(len(sims),336)
        fixed=chosen(sims,grid=100,lot='confirmation',step=25)
        self.assertEqual(number(fixed,electrical=1),32)
        self.assertEqual(number(fixed,event='intact',changed=0),8)
        self.assertEqual(sum(float(t['retained'])<.5 for t in chosen(fixed,event='missing')),2)
        self.assertTrue(all(float(t['total_motion'])<180 for t in fixed))
        rapid=chosen(sims,grid=100,lot='confirmation',step=0,event='missing')
        self.assertTrue(all(float(t['total_motion'])>2000 for t in rapid))
        self.assertEqual(number(sims,lag=1,stable=0),8)
        self.assertEqual(number(sims,fault=1,code=8058),12)
        self.assertEqual(number(sims,fault=5,code=8058),8)
        self.assertEqual(number(sims,code=8100),64)
        self.assertEqual(number(rows('brake_trials-grid'),consistent=1,stable=1),8)

    def test_first_branch_torque_band_in_time_domain(self):
        # Use an explicit projection away from the lower harmonics and
        # count the unique Nyquist bin exactly once in the second check.
        import csv,gzip
        samples={}
        with gzip.open(a.EVIDENCE/'brake_trials-traces.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                if 3000<=int(r['us'])<30000:
                    samples.setdefault(r['id'],[]).append(float(r['torque']))
        self.assertEqual(len(samples),8)
        for item in rows('brake_trials-cases'):
            if item['id'] not in samples:continue
            sample=np.array(samples[item['id']])
            self.assertEqual(len(sample),540)
            k=np.arange(540)
            base=np.exp(2j*np.pi*np.outer(k,np.arange(-26,27))/540)
            residue=sample-(base@((sample@base.conj())/540)).real
            nyquist=np.mean(sample*(-1)**k)
            energy=np.mean(residue**2)
            self.assertAlmostEqual(np.sqrt(energy+nyquist**2),float(item['high_band']),places=10)
            if item['event']=='missing':
                if item['step']=='25':self.assertLess(np.sqrt(energy),.45)
                else:self.assertGreater(np.sqrt(energy),5.)
