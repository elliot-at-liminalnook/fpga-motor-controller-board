"""Challenge the analytical exclusions without sharing their maximizer or state model."""
import unittest
import cmath
import numpy as np

from .test_coupled_wheel import validate
from .test_balance import rows
from ..lab import authority_floor as a,joint_cases as cases
from ..lab.joint import Setting,TAU,schedule


class JointBound(unittest.TestCase):
    def test_request_matches_frozen_benchmark(self):
        prior=cases.historical()
        self.assertEqual(len(prior),22)
        for (motor,case,axis),row in prior.items():
            spec=Setting(motor,condition=case,sign=1-2*axis)
            legacy=cases.j.dyno.Exercise(motor,case,weight=0 if case=='play' else .5,
                                     amplitude=spec.tone/spec.nominal)
            signal=schedule(spec)
            t=np.array([legacy.reference(k,axis) for k in range(spec.n)])
            np.testing.assert_allclose(signal[:,0],t,rtol=1.e-12,atol=1.e-12)
            order=slice(1240,None)
            self.assertLess(abs(signal[order,2]+(TAU*50.)**2*(
                   signal[order,0]-spec.bias*spec.sign)).max(),1.e-8)
            self.assertAlmostEqual(float(row['target_Nm']),spec.sign*spec.bias)

    def test_eliminate_the_two_inertias_by_hand(self):
        for load in ('rigid','spring'):
            spec=Setting('H',condition=load)
            for rate in a.RATES:
                s=1j*TAU*rate
                coupling=.09*(TAU*175.)**2+.18*.12*TAU*175.*s
                wall=(TAU*25.)**2+.5*TAU*25.*s
                # Set the transmitted torque to one. First move the
                # output through its fixture, then add gear strain.
                x=0. if load=='rigid' else 1./(wall+.9*s*s)
                input_Nm=1.+.1*s*s*(x+1./coupling)
                result=(1. if load=='rigid' else wall*x)/input_Nm
                self.assertLess(abs(a.theory.response(spec,rate)-result),1.e-10)

    def test_exact_first_harmonic_against_dense_finite_set(self):
        # Separately checked from real-valued sums, no halfspace call.
        for task in ('H','arm','P'):
            s=Setting(task,condition='spring')
            G=a.theory.response(s,50.)
            p=TAU*(np.arange(65536)+.5)/65536
            r=s.bias/s.tone
            u=r+np.sin(p)
            mat=np.stack((np.full_like(p,np.sqrt(2.)),
                          2*(1j*G*np.exp(-1j*p)).real,2*(1j*G*np.exp(-1j*p)).imag))
            for low in (0.,s.eta):
                g=a.Grant(r,low,1./s.eta,G)
                direction,val,gap=g.certificate()
                self.assertLess(abs(np.linalg.norm(direction)-1.),1.e-10)
                projected=u*(direction@mat)
                closest=np.maximum(projected*low,projected/s.eta).mean()
                self.assertAlmostEqual(val,g.desired()@direction-closest,delta=3.e-8)
                self.assertGreaterEqual(val,g.disk()-1.e-9)
                self.assertLess(abs(gap),1.e-7)
                # The certified bound must hold against a non-sinusoidal
                # response clipped to the same varying interval.
                for lead in (0.,1.3,2.8,4.3):
                    switched=np.where(np.cos(p+lead)>.05,u*low,u/s.eta)
                    self.assertGreaterEqual(np.linalg.norm(g.desired()-mat@switched/len(p)),val-1.e-7)

    def test_finite_hold_by_direct_waveform_sum(self):
        s=Setting('H',condition='spring')
        r=s.bias/s.tone
        G=a.theory.response(s,50.)
        p=TAU*np.arange(40)/40
        delta=TAU*50.*.0001
        transfer=G*cmath.exp(-1j*(delta+np.pi/40))*np.sinc(1/40)
        for lower in (s.eta,0.):
            g=a.Grant(r,lower,1./s.eta,G)
            cert,upper=g.sampled(40,.0001,50.)
            self.assertAlmostEqual(cert,upper,delta=1.e-8)
            self.assertGreater(cert,g.certificate()[1])
            for shift in np.arange(40)*TAU/40:
                u=np.where(np.sin(p+shift)>0,lower,1./s.eta)*(r+np.sin(p))
                f=2j*np.fft.fft(u)[1]/40*transfer
                err=np.sqrt(abs(f-1.)**2+2.*(np.mean(u)-r)**2)
                self.assertGreaterEqual(err,cert-1.e-10)

    def test_solver_tolerances_and_numeric_ranges(self):
        validate(self,'joint_reference','effort_floor')
        data=rows('joint_reference-step')
        self.assertEqual(len(data),24)
        for stop,limit in [(1,.00016),(3,.000017),(6,.0000042),(12,.0000011)]:
            self.assertLess(max(float(x['reaction_error']) for x in data
                            if int(x['substeps'])==stop),limit)
        tests=rows('effort_floor-certificates')
        self.assertEqual(len(tests),204)
        for row in tests:
            self.assertGreaterEqual(float(row['certified_pct'])+1.e-7,float(row['disk_pct']))
            self.assertLess(abs(float(row['projection_gap_pct'])),.0001)
            if float(row['Hz'])==50. and row['task']=='H' and row['condition']=='spring':
                self.assertAlmostEqual(float(row['certified_pct']),
                         113.529 if row['kind']=='law' else 90.262,delta=.001)
