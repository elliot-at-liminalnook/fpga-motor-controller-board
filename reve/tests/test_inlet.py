"""A request ramp cannot grant movement on an expired standing order."""
import ctypes as ct
from .test_feed import chosen,number
from .test_hot import rows,match,np,unittest
from ..lab import inlet as u


class State(ct.Structure):
    _fields_=[('step',ct.c_uint32),('fault',ct.c_uint32),
               ('current',ct.c_int32),('time',ct.c_uint64)]


class Request(ct.Structure):
    _fields_=([('time',ct.c_uint64),('end',ct.c_uint64)]+
        [(n,ct.c_uint32)for n in ('step','permit','increment')]+
        [(n,ct.c_int32)for n in ('floor','ceiling','goal')])


class Change(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lib,meta=u.r.build('request_test',[u.r.FORM],c=True,shared=True)
        cls.fn=ct.CDLL(str(lib)).request_tick
        cls.fn.restype=ct.c_uint
        cls.fn.argtypes=[ct.POINTER(State),ct.POINTER(Request),ct.POINTER(ct.c_int32)]

    def test_increment_crossing(self):
        state=State()
        current=0
        for i,goal in enumerate([50,60000,60000]*6+[-30000]*20+[50]*4,1):
            q=Request(50*i,50*i+50,i,1,8000,-60000,60000,goal)
            out=ct.c_int32()
            self.assertEqual(self.fn(state,q,out),1)
            current=max(current-8000,min(current+8000,goal))
            self.assertEqual(current,out.value)

    def test_authority_precedes_reversal(self):
        for k,n in [('step',0),('step',1),('step',3),('time',1049),('time',1051),
                 ('time',2**64-1),('end',1099),('permit',0),('permit',2),
                 ('ceiling',7999),('ceiling',60001),('floor',-29999),('floor',-60001),
                 ('goal',-60001),('increment',0),('increment',120001),('null',0)]:
            s=State(1,0,8000,1000)
            q=Request(1050,1100,2,1,8000,-60000,60000,-30000)
            out=ct.c_int32(9876)
            if k!='null':setattr(q,k,n)
            self.assertFalse(self.fn(s,q if k!='null' else None,out))
            self.assertEqual((out.value,s.fault,s.current),(0,1,8000))
            good=Request(1050,1100,2,1,8000,-60000,60000,-30000)
            self.assertEqual(self.fn(s,good,out),0)

    def test_preselected_limits(self):
        match('choke','rush','inlet')
        trials=rows('choke-candidates')
        self.assertEqual(len(trials),56)
        self.assertFalse(number(trials,pass_all=1))
        r,s=chosen(trials,name='ser')[:2]
        self.assertEqual((int(r['normal']),int(r['fault'])),(30,96))
        self.assertEqual((int(s['normal']),int(s['fault'])),(36,88))
        winner=u.r.score(self._selection())[1]
        self.assertEqual(winner,dict(name='ser',speed=8,setting=40.))
        policy=u.PART.profile('short','low',8)
        self.assertAlmostEqual(policy.L,1.812e-6,places=12)
        self.assertAlmostEqual(policy.cap,704.e-6)

    @staticmethod
    def _selection():
        return [{k:(s if k in ['name','line','motor','corner'] else float(s))
                 for k,s in row.items()} for row in rows('rush-loads')]

    def test_retained_fresh_failures(self):
        lines=rows('inlet-motion')
        self.assertEqual(len(lines),216)
        self.assertEqual(number(lines,ok=1,main=1),108)
        self.assertEqual(number(lines,early_uv=0,main=1),31)
        self.assertEqual(number(lines,ok=0),11)
        self.assertEqual(number(lines,ok=0,motor='M83',gear=8,admitted=1),11)
        events=rows('inlet-events')
        self.assertEqual(len(events),784)
        direct=chosen(events,mesh=1,policy='late',corner='low')
        self.assertEqual(number(direct,ok=1),144)
        self.assertTrue(99.2<max(abs(float(q['cut_A']))for q in direct)<99.3)
        for opt in ('thin','bypass'):
            self.assertEqual(number(events,corner=opt,ok=0),48)
        for opt in ('slow','none','voltage'):
            self.assertEqual(number(events,policy=opt,ok=0),48)
        for q in chosen(events,mesh=4):
            base,=chosen(direct,**{k:q[k]for k in ('motor','gear','device','line','phase')})
            self.assertLess(abs(float(base['cut_A'])-float(q['cut_A'])),.91)
