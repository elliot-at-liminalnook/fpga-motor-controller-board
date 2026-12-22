"""Contract tests for the independent observation and powered response."""
from .test_balance import rows,manifest,unittest,EVIDENCE,np,json
from ..lab import transfer as h
import ctypes as ct


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path,_=h.a.build('read_leg',['reve/lab/force_check.c','reve/lab/tandem.c'],c=True,shared=True)
        lib=ct.CDLL(str(path))
        cls.match=lib.et_match
        cls.call=lib.call_foot
        cls.call.argtypes=[ct.c_void_p]*3
        cls.match.argtypes=[ct.c_int,ct.c_void_p,ct.c_uint,ct.c_void_p]

    def test_cannot_extend_grant(self):
        # Positive contact with an initial velocity demands the peak.
        u=np.zeros(7,'i4')
        plan=np.array([8.,50.,.7,1.4,60.,30.,.0002,.025,0.],'f4')
        plan.view('i4')[-1]=400
        sample=np.array([0,500,1,1,0],'u4')
        sample.view('f4')[-1]=.060
        for i in range(402):
            sample[0]=i
            self.assertEqual(self.call(u.ctypes.data,plan.ctypes.data,sample.ctypes.data),0)
            self.assertEqual(u.view('f4')[-1],60. if i<400 else 30.)
        sample[0]+=1
        sample[3]=0
        self.assertEqual(self.call(u.ctypes.data,plan.ctypes.data,sample.ctypes.data),4)
        sample[3]=1
        self.assertEqual(self.call(u.ctypes.data,plan.ctypes.data,sample.ctypes.data),4)
        self.assertEqual(u.view('f4')[-1],0.)

    def test_inputs_can_only_remove_authority(self):
        plan=np.array([8.,50.,.7,3.,60.,30.,.0002,.025,0.],'f4')
        for bad in range(8):
            p=plan.copy()
            p[bad]=float('nan')
            u=np.zeros(7,'i4')
            packet=np.array([0,500,1,1,0],'i4')
            self.assertEqual(self.call(u.ctypes.data,p.ctypes.data,packet.ctypes.data),1)
        for k,z,v in [(0,1,2),(1,1001,2),(2,0,2),(3,2,4),(4,0x7fc00000,8)]:
            u=np.zeros(7,'i4')
            packet=np.array([0,500,1,1,0],'i4')
            packet[k]=z
            self.assertEqual(self.call(u.ctypes.data,plan.ctypes.data,packet.ctypes.data),v)

    def apply(self,samples,m=14492):
        result=np.empty((len(samples),4),'i4')
        code=self.match(m,samples.ctypes.data,len(samples),result.ctypes.data)
        self.assertEqual(code,result[-1,0])
        return result

    def test_unwrap_maintains_submicron_fraction(self):
        idx=np.arange(4000)
        ticks=np.rint(17000.*(.5-.5*np.cos(idx*.01)))
        raw=np.column_stack((idx,np.ones(len(idx)),(15060+ticks)%16384,
            np.full(len(idx),500),np.full(len(idx),525),np.rint(ticks*14492/4096))).astype('i4')
        result=self.apply(raw)
        self.assertTrue(np.all(result[:,0]==0))
        self.assertLess(np.max(np.abs(result[:,1]-ticks*14492/4096)),1.01)
        for i,val,code in [(0,1,2),(1,0,1),(2,16500,1),(2,6500,16),(3,1000,2),(4,570,2),(5,-5001,1)]:
            changed=raw.copy()
            changed[10,i]=val
            out=self.apply(changed)
            self.assertTrue(np.all(out[10:,0]==code))
        raw[1000:,5]=raw[999,5]
        out=self.apply(raw)
        self.assertEqual(out[-1,0],32)
        self.assertFalse(np.any(out[:1001,0]))
        raw[1000:,2]=raw[999,2]
        self.assertFalse(np.any(self.apply(raw)[:,0]))

    def test_rank_before_holdout(self):
        data=rows('transfer-groups')
        self.assertEqual(len(data),25)
        self.assertTrue(all(int(t['cases'])==48 for t in data))
        order=lambda r:(int(r['fail']),-int(r['arrests']),int(r['flags']),
                        float(r['worst_N']),float(r['max_mm']),int(r['option']))
        winner=min(data,key=order)
        self.assertEqual(float(winner['K']),4000.)
        self.assertEqual(float(winner['C']),300.)
        self.assertLess(65.-float(winner['max_mm']),.25)
