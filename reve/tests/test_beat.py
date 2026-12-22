"""Independent harmonic, profile and acceptance checks for the rotating inlet."""
import ctypes as ct
from .test_feed import chosen,number
from .test_hot import rows,match,np,unittest
from ..lab import beat as b


class Supply(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lib,_=b.r.build('tamecheck',['reve/lab/tame.c'],c=True,shared=True)
        cls.table=ct.CDLL(str(lib)).table_test
        cls.table.argtypes=[ct.c_void_p]+[ct.c_float]*7+[ct.c_void_p,ct.c_uint]
        cls.table.restype=ct.c_uint
        cls.h=np.array([1+3j,2-4j,-2+1j,1+1j],dtype='c8')*.019

    def profile(self,h=None,mode=7,**options):
        target=np.full(129,np.nan,dtype='f4')
        src=self.h if h is None else h
        self.assertEqual(src.dtype,'c8')
        args=dict(blend=.25,I=45.,angle=.192,bound=49.9,R=.029,back=55.3333,L=.198)
        args.update(options)
        n=self.table(target.ctypes.data,*args.values(),src.ctypes.data,mode)
        return target[:n]

    def test_table_against_fourier(self):
        angle=.192
        back=55.3333
        L=.198
        R=.029
        E=back*angle
        turn=np.linspace(0.,np.pi/3,129)
        for amp in (.1,20.,45.):
            for blend in np.linspace(0.,1.,15):
                goal=self.profile(I=amp,blend=blend)
                self.assertEqual(len(goal),129)
                self.assertEqual(goal[0],goal[-1])
                wave=np.zeros(len(turn))
                for n,h in zip((-6,6,-12,12),self.h,strict=True):
                    k=(1.-blend)+blend*E/(E+amp*(2.*R+1j*n*angle*L))
                    wave+=(h*k*np.exp(1j*n*turn)).real
                test=np.clip(1./(1.+wave),.8,1.2)
                np.testing.assert_allclose(goal,test,atol=3.e-6,rtol=0.)

    def test_table_fails_closed_on_bad_unit_inputs(self):
        for entry in [dict(mode=1),dict(blend=-.1),dict(blend=1.1),dict(I=50.1),
                     dict(bound=50.1),dict(angle=-.4),dict(L=-.2),dict(back=-3.),
                     dict(blend=np.nan),dict(h=np.full(4,.21,dtype='c8'))]:
            self.assertEqual(len(self.profile(**entry)),0)

    def test_independent_complex_filter(self):
        match('beat')
        trial=rows('beat-tests')
        self.assertEqual(number(trial,mode='shaped',code=128),98)
        valid=[u for u in trial if u['pole_bridge']]
        self.assertEqual(len(valid),192)
        for q in valid:
            R,C,L,Z,F=map(float,[q[n]for n in ('R','cap','L','esr','frequency')])
            w=2.*np.pi*F
            ratio=np.hypot(1.,w*C*Z)/np.hypot(1.-w*w*L*C,w*C*(Z+R))
            self.assertAlmostEqual(float(q['gain']),ratio)
            self.assertLess(float(q['vector_error']),.006)
            self.assertLess(abs(ratio*float(q['pole_bridge'])-float(q['pole_line'])),.006)
        orig=chosen(trial,device=10064,velocity=24.)
        for mode in ('gentle','original'):
            r,=chosen(orig,mode=mode)
            self.assertGreater(float(r['largest']),45.)
            self.assertGreater(float(r['at']),.005)
        self.assertLess(float(chosen(orig,mode='sine')[0]['largest']),29.)

    def test_leave_stress_failures_visible(self):
        match('trade','weight')
        choices=rows('trade-cards')
        rows0,=chosen(choices,mode=0)
        prior,=chosen(choices,mode=-1)
        self.assertEqual({**rows0,'mode':'-1'},prior)
        self.assertEqual(min(int(v['mode'])for v in choices if v['both']=='60'),25)
        jobs=rows('weight-jobs')
        same=chosen(jobs,fresh=1)
        self.assertEqual(number(same,mode=25,combined=1),264)
        self.assertEqual(number(same,mode=25,combined=1,permitted=1),262)
        self.assertEqual(number(same,mode=-2,combined=1),170)
        self.assertEqual(number(same,mode=-1,power_ok=0),4)
        base=chosen(same,mode=-2)
        for first,second in zip(base,chosen(same,mode=25),strict=True):
            for field in ['device','plan','speed','corner','line','scale','amps']:
                self.assertEqual(first[field],second[field])
            self.assertLess(float(second['drive_variation']),float(first['drive_variation']))
            self.assertGreater(float(second['drive_losses']),float(first['drive_losses']))
        self.assertEqual(number(jobs,mode=-1,combined=0,fresh=0),1)
        stops=rows('weight-stops')
        self.assertEqual(number(stops,code=8001,early=0),48)
        self.assertGreater(max(abs(float(s['cut_A']))for s in stops),98.)
