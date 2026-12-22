"""Reject wrong units, missing evidence and silent escalation of authority."""
from dataclasses import replace
from .test_hot import rows,match,unittest
from .test_feed import chosen,number
from ..controller import review as r
from ..lab import builder as b
import contextlib
import json
import io
import subprocess
import sys

p=r.p


class Builder(unittest.TestCase):
    def setUp(self):
        self.models=r.catalog()

    def test_every_port_and_removal_is_counted(self):
        match('builder','enrollment','observations')
        b.run()
        self.assertEqual(len(self.models),22)
        table=rows('builder-jobs')
        self.assertEqual(len(table),198)
        self.assertEqual(number(table,permission='none'),198)
        self.assertEqual(number(rows('builder-probes'),detected=1),682)
        self.assertEqual(sum(bool(z['ideal_dc_V'])for z in rows('builder-points')),42)
        for k in ('AK','XM'):
            self.assertEqual(number(table,key=k,port='data link only',loss='reject'),9)
            x=p.review(self.models[k],replace(b.complete('track'),port='three'))
            self.assertEqual(set(x['issues']),{'port','sealed'})
        for k in ('N20','N20Q','RE','S8','S17','GBM','X2','C80','C100','XM'):
            self.assertFalse(p.demand(self.models[k],b.POINTS['wheel']))
        for row in rows('builder-motors'):
            self.assertLessEqual(int(row['drafts']),int(row['plain']))
            self.assertEqual(int(row['wrong']),6*int(row['drafts']))

    def test_limits_are_not_energy_or_speed_approval(self):
        def plan(name,task):
            d=b.POINTS[task]
            return p.review(self.models[name],replace(b.complete('land'),duty=d))
        expected={'D50':154.8387,'D63':87.2727,'M83':57.8313}
        for k,n in expected.items():
            row=plan(k,'leg')
            self.assertAlmostEqual(row['comparison']['peak_phase_A'],n,delta=.0001)
            self.assertEqual('current'in row['issues'],k=='D50')
            self.assertIsNone(row['permission'])
        low=plan('M83','sag')
        self.assertEqual(set(low['issues']),{'voltage'})
        self.assertAlmostEqual(low['comparison']['ideal_dc_V'],29.45184,places=4)
        self.assertIn('speed',plan('BW','speed')['issues'])
        parked=plan('M83','hold')['comparison']
        self.assertGreater(parked['winding_W'],0.)
        self.assertEqual(parked['shaft_W'],0.)
        d=b.POINTS['wheel']
        self.assertEqual(p.demand(self.models['M83'],d),
                         p.demand(replace(self.models['M83'],name='independent'),d))

    def test_assumptions_cannot_supply_physical_authority(self):
        m=self.models['M83']
        for t in p.TASKS:
            full=b.complete(t)
            for v in (full,replace(full,carries_load=True)):
                data=p.review(m,v)
                self.assertIsNone(data['permission'])
                self.assertEqual(data['issues'],{})
                self.assertIn('shared',p.review(m,replace(v,readers=('A','a')))['issues'])
                self.assertIn('veto',p.review(m,replace(v,veto=False))['issues'])
                self.assertIn('clock',p.review(m,replace(v,clock=False))['issues'])
        stage=p.review(m,replace(b.complete('carry'),loss='release',unloaded_reference=False))
        self.assertEqual(set(stage['issues']),{'loss','zero'})
        self.assertIsNone(stage['loss'])
        for bad in [dict(task='unknown'),dict(loss='forever'),dict(sensors=('output','output')),
                    dict(support=1),dict(readers=('one',)),dict(duty=dict(Nm=10.))]:
            with self.assertRaises(ValueError):p.review(m,replace(b.complete('balance'),**bad))

    def test_custom_reader_strict_and_has_no_color_by_nickname(self):
        src=(b.ROOT/'reve/examples/unfamiliar.json').read_text()
        unknown=p.read_custom(src)
        self.assertFalse(p.demand(replace(unknown,name='M83'),b.POINTS['leg']))
        for extra in ['"unknown":1','"pairs":4','"drive":"network"','"phase":1',
                      '"Nm_A":true','"allow":true','"phase":true,"Nm_A":NaN',
                      '"phase":true,"R_mohm":-1','"peak_3s_A":1',
                      '"phase":true,"L_uH":1e777','"rated_rpm":[]']:
            with self.assertRaises(ValueError):p.read_custom(src.rstrip()[:-1]+','+extra+'}')
        for bad in [dict(rad_s=-1),dict(efficiency=90),dict(ratio=float('nan')),
                    dict(bus_V=0),dict(Nm=True)]:
            with self.assertRaises(ValueError):p.demand(self.models['D50'],replace(b.POINTS['leg'],**bad))

    def test_cli_import_without_any_lab_or_mechanism(self):
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):r.main(['--motor','N20','--task','touch','--json'])
        data=json.loads(buf.getvalue())
        self.assertTrue({'normal','zero','brush'}<=data['issues'].keys())
        self.assertIsNone(data['permission'])
        subprocess.run([sys.executable,'-BS','-c',
            'import sys;from reve.controller.review import catalog;assert len(catalog())==22;'
            'assert all(not m.startswith(("revc","revd","reve.examples","reve.lab","numpy")) for m in sys.modules)'],
             cwd=b.ROOT,check=True,timeout=10)
