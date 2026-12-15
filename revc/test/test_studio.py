"""Deliberately break the retained events, geometry and stop records in memory."""
import json
import math
import unittest
from unittest.mock import patch

from revc import studio as s
from revc.held import Mismatch


class Studio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows={}
        for group,(name,trials) in s.CLIPS.items():
            traces=s.read(name+'-traces',{})
            outcomes=s.read(name+'-results',{})
            for label,_ in trials:
                stats=next(v for v in outcomes if v.get('case',v.get('tag'))==label)
                cls.rows[label]=(group,stats,[v for v in traces if v['case']==label])

    def test_bridge(self):
        for key,(group,stats,samples) in self.rows.items():
            s.coherent(group,key,stats,samples)
            for missing in (samples[1:],samples[:-6],samples[:5]+samples[7:]):
                with self.assertRaises(Mismatch):s.coherent(group,key,stats,missing)
            names=s.SPEED if group=='speed' else s.ARMS
            for row in (samples[0],samples[-1]):
                compact=s.compact(row,group=='speed',stats.get('supply_V',26.1))
                self.assertEqual(len(compact),len(names))
                self.assertEqual(compact[0],row['ms'])
                if group!='speed':
                    packed=dict(zip(names,compact))
                    self.assertLess(abs(packed['hq']-1.e-6*row['H_request_uA']),.0001)
                    self.assertLess(abs(packed['power']-26.1*(row['H_dc']+row['arm_dc'])),.001)
                    self.assertEqual(packed['planX'] is None,group in ('impact','progress'))
                    self.assertLess(abs(packed['z']-s.xy(packed['h'],packed['e'])[1]),.0001)

    def test_result_substitution(self):
        for key,change in [
             ('slow_blind',dict(force_N=0.)),
             ('region_normal',dict(tip_peak_mm=0.)),
             ('local_fast',dict(H_stop=-1)),
             ('local_fast',dict(tip_end_mm=54.)),
             ('fast_24',dict(force_N=50.)),
             ('sweep_24',dict(contact=1)),
             ('base_broken',dict(h0_rad=0.)),
             ('base_lowering',dict(hand_motion_mm=0.)),
             ('base_lowering',dict(mainH_heat_J=-1.)),
             ('fixed_24_control',dict(first_stop=0)),
             ('fixed_24_four',dict(max_phase_A=.1)),
             ('step_24_late',dict(amp=55.))]:
            group,row,points=self.rows[key]
            with self.subTest(label=key,mutation=change),self.assertRaises(Mismatch):
                s.coherent(group,key,{**row,**change},points)
        group,r,points=self.rows['base_lowering']
        with self.assertRaises(Mismatch):
            s.coherent(group,'base_lowering',r,[*points[:-1],{**points[-1],'H_active':1}])
        with self.assertRaises(Mismatch):s.compact({**points[0],'z_mm':.1},False,26.1)

    def test_shutdown_grid(self):
        original=s.read
        def flawed(name,meta):
            rows=original(name,meta)
            if name.endswith('-grid'):rows[600]['at_ms']+=.05
            return rows
        with patch.object(s,'read',flawed),self.assertRaises(Mismatch):
            s.scan({})
        mesh=s.scan({})
        self.assertEqual(len(mesh),7)
        self.assertAlmostEqual(max(mesh['both'][0]),33.53,places=2)
        self.assertAlmostEqual(max(mesh['severed'][1]),40.82,places=2)

    def test_cost_pairs(self):
        quotes=s.orders({})
        self.assertEqual((len(quotes),sum(map(len,quotes.values()))),(18,1800))
        original=s.read
        for field,target in [('buy_USD',0),('robots',9),('axes',32)]:
            def damaged(name,meta):
                table=original(name,meta)
                table[0][field]=target
                return table
            with patch.object(s,'read',damaged),self.assertRaises(Mismatch):s.orders({})

    def test_contact_window(self):
        # The wall peak spans the last frame. The arm position and velocity
        # are snapshots at the end of it. They need distinct labels.
        _,wall,points=self.rows['fast_blind']
        q=next(v for v in points if v['ms']==92.3)
        self.assertLess(q['velocity'],0.)
        end=(q['z_mm']-wall['wall_mm'])*wall['stiffness_N_m']*.001
        self.assertAlmostEqual(q['force_N']-end,.755678,places=5)
        study=(s.ASSETS/'study.js').read_text()
        self.assertIn("trace('Frame peak','force')",study)
        self.assertIn("['Wall peak in 50 µs',",study)
        self.assertNotIn("['Actual wall force',",study)

    def test_self_contained(self):
        doc=s.DEST.read_text()
        receipt=json.loads(s.META.read_text())
        self.assertEqual(s.digest(s.DEST),receipt['sha256'])
        for name,entry in receipt['inputs'].items():
            self.assertEqual(entry['sha256'],s.digest(s.EVIDENCE/(name+'.csv')))
        for name,value in receipt['template'].items():
            self.assertEqual(value,s.digest(s.ASSETS/name))
        payload=doc.split('id="recordings">')[1].split('</script>')[0]
        trials=json.loads(payload)
        self.assertEqual(sum(len(u['points']) for group in trials['groups'].values()
                             for u in group),receipt['samples'])
        self.assertEqual(receipt['cut_trials'],14952)
        self.assertNotIn('https:',doc)
        self.assertNotIn('</script>',s.encode('</script><script>'))
        self.assertIn("default-src 'none'",doc)
        with self.assertRaises(ValueError):s.encode(math.nan)
