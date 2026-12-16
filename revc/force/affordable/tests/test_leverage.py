"""Independent rotation capture and withheld-label tests for real arm logs."""
import unittest
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from .. import leverage as m
from ..effort import Signals,Label,protocol,features,paired


def matrix(ang,ax):
    return Rot.from_rotvec(np.eye(3)[ax]*ang).as_matrix()


def quat(*q):
    return Rot.from_quat(q,scalar_first=True).as_matrix()


def world(n,q):
    if n=="OMX":
        M=matrix(q[0],2)
        h=0.
        masses=0.
        for a,r,x,mass in zip(q[1:4],[[.024,0,.128],[.124,0,0],[.14,0,0]],
              [[.0103084,.000377434,.101702],[.0909096,.000389298,.000224133],
               [.0442068,.000000368,.00891422]],[.138509,.132746,.143276]):
            M=M@matrix(a,1)
            masses+=mass*(h+(M@x)[2])
            h+=(M@r)[2]
        masses+=.002*(h+(M@[-.0583,0,0])[2])
    else:
        A=quat(0,0,-1,0)@matrix(q[0],2)@quat(.5,-.5,-.5,-.5)@matrix(q[1],2)
        B=A@quat(1,0,0,1)@matrix(q[2],2)
        C=B@quat(1,0,0,-1)@matrix(q[3],2)
        D=C@quat(.0172091,-.0172091,.706897,.706897)@matrix(q[4],2)
        E=D@quat(1,1,0,0)
        b=A@[-.11257,-.028,0]
        c=b+B@[-.1349,.0052,0]
        d=c+C@[0,-.0611,.0181]
        e=d+D@[.0202,0,-.0234]
        h=(d+D@[-.0079,-.000218121,-.0981274])[2]
        masses=(.103*(A@[-.0898471,-.00838224,.0184089])+
                .104*(b+B@[-.0980701,.00324376,.0182831])+
                .079*(c+C@[-.000103312,-.0386143,.0281156])+
                .087*(d+D@[.000213627,.000245138,-.025187])+
                .012*(e+E@[-.00157495,-.0300244,.0192755]))[2]
    return np.array([h,9.80665*masses])


def dummy(k):
    return Signals(*(np.zeros((k,6)) for _ in range(6)))


class Check(unittest.TestCase):
    def test_gravity(self):
        rng=np.random.default_rng(17)
        for n in ["SO","OMX"]:
            q=rng.uniform(-1.55,1.55,(16,6))
            x,y=m.gravity(n,q)
            for i,u in enumerate(q):
                for k in range(1,4):
                    # d potential / d angle with one newton of external weight
                    du=1e-6*np.eye(6)[k]
                    want=(world(n,u-du)-world(n,u+du))/2e-6
                    np.testing.assert_allclose([x[i,k-1],y[i,k-1]],want,atol=1e-9,rtol=1e-8)

    def test_causality(self):
        x=dummy(34)
        fit=m.Fit("SO",np.ones((3,3)),np.full(3,.5))
        scores=[features(x,k) for k in ["command","neural","arm","thermometer"]]+[fit.evaluate(x)]
        for z in vars(x).values():
            z[17:]=1.5
        new=[features(x,k) for k in ["command","neural","arm","thermometer"]]+[fit.evaluate(x)]
        for first,second in zip(scores,new):
            np.testing.assert_array_equal(first[:17],second[:17])

    def test_no_labels_in_inference(self):
        # Known gain and a motionless payload, including an empty hold.
        x=dummy(40)
        fit=m.Fit("SO",np.array([[0,23.,1],[1,-10.,0],[-2,19,1]]),np.ones(3))
        a,b=m.gravity("SO",x.angle)
        for f in (0.,.4,2.,5.8):
            x.effort[:,1:4]=fit.coeff[:,0]+fit.coeff[:,1]*(b+a*f)
            np.testing.assert_allclose(fit.evaluate(x),f,atol=1e-7)

    def test_unavailable(self):
        y=Label("p","SO","place",300,False,"validation",None,None,None)
        self.assertFalse(protocol(y,"SO","repeat"))
        self.assertFalse(protocol(y,"SO","transfer"))

    def test_identical_commands_only(self):
        a=dummy(5)
        b=dummy(5)
        src="x/z/test/name"
        target=np.ones((5,3))
        rec=[(a,Label(src,"gauge","z",0,False,"test",np.arange(5),target,None)),
             (b,Label(src.replace("z","z_ref"),"gauge","z",0,True,"test",np.arange(5),target*0,None))]
        self.assertEqual(paired(rec)[0]["mae_floor_N"],.5)
        b.goal[3,0]=.01
        self.assertEqual(paired(rec)[0]["mae_floor_N"],"")
