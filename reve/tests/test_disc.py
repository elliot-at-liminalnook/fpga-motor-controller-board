"""A low-cost witness cannot self-certify polarity, travel or edge order."""
from dataclasses import replace
from collections import Counter
from .test_hot import match,rows,np,unittest
from ..lab import edge_guard as e
from ..controller import axis_proof as ax,disc_map as m


class Disc(unittest.TestCase):
    def test_ray_and_ruler(self):
        r=e.r
        self.assertEqual(len(e.stress.geometry()),18)
        edge=r.intervals(.5,.5,0.)
        # Centers just after the A rise fall in count 0.
        for cycles in (204,408):
            first=-np.pi/2/cycles
            ticks=np.arange(-8*cycles,8*cycles)
            angle=first+(ticks+.25)*r.T/(4*cycles)
            np.testing.assert_array_equal(r.count(angle,cycles,edge),ticks)
        self.assertLess(r.tolerances(204)['thick_um'],8.1)
        with self.assertRaises(ValueError):r.intervals(105/360,255/360,-1/6)

    def test_measured_phase_reverses(self):
        n=816
        # Use half-open sampling to give every counter state exactly five votes.
        angle=np.arange(0,n*5)*(e.r.T/n/5)
        raw=np.floor(angle*n/e.r.T+1.e-9).astype(int)
        for sign in (-1,1):
            phi=.4+sign*20*angle
            v=np.cos(phi[:,None]-np.arange(3)*e.r.T/3)
            line=v-np.roll(v,-1,axis=1)
            data=(n,raw,line,np.zeros((48,3)))
            fit=m.estimate(*data,20)
            self.assertEqual(fit.register.hand,sign)
            self.assertLess(fit.size_rad,1.e-9)
            err=e.p.delta(fit.angle(raw),sign*phi)
            self.assertLess(max(abs(err)),np.pi*20/n+1.e-3)
            with self.assertRaises(ValueError):m.estimate(*data,19)
            with self.assertRaises(ValueError):m.estimate(n,raw[::-1],line,data[3],20)
            line[126]=np.nan
            with self.assertRaises(ValueError):m.estimate(*data,20)

    def test_different_evidence_required(self):
        first=ax.Evidence('a','witnessed_direction','abc',12,-1,.001,True)
        other=replace(first,origin='b',method='voltage_counter')
        self.assertFalse(ax.mismatch('abc',first,other))
        for changes in (dict(verified=False),dict(pairs=18),dict(sequence=1),
                        dict(sequence=False),dict(turn_error=float('nan')),dict(origin='a'),
                        dict(revision='c'),dict(method='witnessed_direction')):
            self.assertTrue(ax.mismatch('abc',first,replace(other,**changes)))

    def test_controlled_reference(self):
        match('disc','disc_held','disc_stress')
        data=rows('disc_held-options')
        self.assertEqual(len(data),22)
        for x in data:
            self.assertEqual(int(x['n']),2064)
            self.assertEqual(int(x['hazards']),int(x['unsupported'])+int(x['eligible'])+int(x['early_hazards']))
            if x['backup']=='capacitive' and x['rule']=='same':
                self.assertEqual((x['eligible'],x['late'],x['min_lead']),('557','0','3'))
            if x['backup']=='K' and x['rule']=='mapped':
                self.assertEqual((x['early_hazards'],x['min_lead']),('1','0'))
            if x['backup']=='PP' and x['rule']=='mapped':
                self.assertEqual((x['refused'],x['eligible']),('2064','0'))
        lag=Counter(x['lag_us'] for x in rows('disc_stress-lag') if x['veto']=='1')
        self.assertEqual((lag['250'],lag['500'],lag['2000']),(0,49,96))

    def test_two_edge_escape_and_stale_records(self):
        match('edge_guard')
        groups={r['rule']:r for r in rows('edge_guard-options')}
        self.assertEqual((groups['mapped']['min_lead'],groups['two']['min_lead']),('0','3'))
        self.assertEqual((groups['two']['early_hazards'],groups['same']['early_hazards']),('8','0'))
        t=[r for r in rows('edge_guard-noisy') if r['step']=='2']
        self.assertEqual(len(t),8960)
        self.assertTrue(all(r['healthy']==r['three']=='-1' for r in t))
        self.assertEqual(sum(r['freeze']!='-1' for r in t),7036)
        self.assertEqual({r['test'] for r in rows('edge_guard-direction') if r['refused']=='1'},
            {'copied','swap_leads','wrong_revision'})

    def test_fast_primary_replays_failed_lot(self):
        match('disc_speed')
        records=rows('disc_speed-trial')
        self.assertEqual(len(records),3*34*43*2)
        for reader,early in [('poll',8),('light',0),('fast14',0)]:
            devices=[r for r in records if r['rule']=='two' and r['comparison']==reader]
            old=[r for r in devices if r['test']=='old' and r['raw_hazard']==r['inside']=='1']
            self.assertEqual(sum(int(r['premature']) for r in old),early)
            if reader=='light':
                fresh=[r for r in devices if r['test']=='fresh']
                hits=[r for r in fresh if r['raw_hazard']=='1']
                self.assertEqual(len(hits),392)
                self.assertTrue(all(r['eligible']=='1' and int(r['lead'])>=3 for r in hits))
                self.assertEqual(sum(int(r['premature']) for r in fresh if r['grade']=='ordinary'),0)
                self.assertEqual(sum(int(r['hidden']) for r in fresh),95)
