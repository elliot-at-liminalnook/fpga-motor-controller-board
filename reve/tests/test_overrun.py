"""Overspeed and involuntary rectification regression."""
from .test_hot import rows,match,EVIDENCE,unittest,np
from ..controller import rotor_room as v
from ..lab import overspeed as s,voltage_window as e
from dataclasses import replace
from collections import Counter


class Headroom(unittest.TestCase):
    def example(self):
        from ..controller.coast import Map
        return Map(20,1,0.,(0.,)*8,0.,.083,(0j,)*5,'detail')

    def test_exact_sine_and_angle_reserve(self):
        machine=self.example()
        spec=v.Rating(42.,40.,.029,9.9e-6,0.,0.)
        # Independent three-phase voltages, not the optimizer's
        # projection code or closed-form quadratic.
        cap=v.cap(machine,spec,'sine')
        theta=np.linspace(0.,2.*np.pi,36001)[:,None]-2.*np.pi*np.arange(3)/3.
        generator=.083/1.5*np.cos(theta)
        voltage=(.029*40.*np.cos(theta)+cap*(generator-20*9.9e-6*40.*np.sin(theta)))
        self.assertAlmostEqual(max(np.ptp(voltage,axis=1)),.84*42.,places=6)
        self.assertLess(v.cap(machine,spec),cap)
        self.assertGreater(v.cap(machine,spec),.98*cap)
        self.assertGreater(v.cap(machine,replace(spec,peak=0.)),cap)
        self.assertEqual(v.cap(machine,replace(spec,reserve=42.)),0.)

    def test_calibrated_harmonics_and_both_torque_signs(self):
        for direction in (1,-1):
            machine=replace(self.example(),m=20*direction,terms=(.001j,.04+.01j,-.02j,.002+0.j,.01j))
            spec=v.Rating(41.75,60.,.036,12.e-6,.5,.05)
            cap=v.cap(machine,spec)
            self.assertGreater(cap,v.cap(machine,spec,'sum'))
            t=np.arange(5001)[:,None]*(2.*np.pi/5001.)
            theta=t-2.*np.pi*np.arange(3)/3.
            force=(np.cos(theta)+.04*np.cos(-5*t-2.*np.pi*np.arange(3)/3.)
                  -.01*np.sin(-5*t-2.*np.pi*np.arange(3)/3.)
                  +.02*np.sin(7*t-2.*np.pi*np.arange(3)/3.)
                  +.002*np.cos(-11*t-2.*np.pi*np.arange(3)/3.)
                  -.01*np.sin(13*t-2.*np.pi*np.arange(3)/3.))
            for current in (-60.,60.):
                volts=spec.R*current*np.cos(theta)+cap*(
                    machine.K/1.5*force-current*direction*20*spec.L*np.sin(theta))
                self.assertLess(max(np.ptp(volts,axis=1))+1.732*.051*cap*.083/1.5,41.75*.84-.5)
        for bad in (np.nan,-1.,0.):
            with self.assertRaises(ValueError):v.cap(machine,replace(spec,L=bad))
        with self.assertRaises(ValueError):v.travel_counts(0.)

    def test_initial_panel_keeps_nuisance_calls_and_faults(self):
        match('overrun')
        drives=rows('overrun-runs')
        self.assertEqual(len(drives),510)
        group={a['id'] for a in drives if a['lot']=='confirmation'}
        count=sum(a['id'] in group and int(a['current'])>=0 for a in drives)
        self.assertEqual((len(group),count),(456,131))
        votes=[a for a in rows('overrun-veto') if a['id'] in group and
               a['setting']=='mapped' and a['copies']=='3']
        self.assertEqual(sum(int(a['before']) for a in votes),count)
        self.assertEqual(sum(int(a['unnecessary']) for a in votes),14)
        self.assertEqual({a['freeze'] for a in votes},{'-1'})
        self.assertEqual({a['word_loss'] for a in votes},{'7'})
        self.assertTrue(all(float(a['peak_through_cut'])<=72. for a in votes))
        tails=rows('overrun-stop')
        self.assertEqual(len(tails),1480)
        self.assertEqual(sum(float(a['terminal_V'])>65. and a['setting']=='late' and
                  a['id'] in group and float(a['dt_ns'])==250. for a in tails),12)
        self.assertLess(max(float(y['residual_J']) for y in tails),1.e-8)
        base={(r['id'],r['setting'],r['cap_uF']):r for r in tails if float(r['dt_ns'])==250.}
        for t in tails:
            ref=base[t['id'],t['setting'],t['cap_uF']]
            self.assertLess(abs(float(t['terminal_V'])-float(ref['terminal_V'])),.17)
            self.assertLess(abs(float(t['phase_A'])-float(ref['phase_A'])),.002)

    def test_separate_held_population(self):
        match('envelope')
        units=rows('envelope-units')
        self.assertEqual(len(units),632)
        self.assertEqual({int(a['device']) for a in units},set(range(9820,9828)))
        duty=rows('envelope-groups')
        for a in duty:
            self.assertEqual(int(a['offered'])-int(a['accepted_bad'])-int(a['unwanted']),
                             int(a['delivered']))
        main={a['mode']:a for a in duty if a['rule']=='mapped'and a['policy']=='joint'}
        self.assertEqual(int(main['dip']['above']),14)
        self.assertEqual(int(main['outside']['above']),2)
        self.assertEqual(int(main['warm']['accepted_bad']),2)
        self.assertEqual(sum(int(main[m]['unwanted'])for m in ('nominal','warm','strong')),0)
        self.assertEqual(sum(int(main[m]['above'])for m in ('nominal','warm','strong')),0)
