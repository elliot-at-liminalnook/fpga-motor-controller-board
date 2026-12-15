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

    def test_warning_when_largest_displacement_is_last(self):
        flags={}
        grid=s.scan({},flags)
        self.assertEqual(set(flags),set(grid))
        for name,counts in [('both',(0,0)),('slow',(925,259)),('failed',(266,33)),
                            ('severed',(121,21)),('severed_late',(69,4))]:
            self.assertEqual(tuple(row.count('1') for row in flags[name]),counts)
        for k,peak in enumerate((161.19,135.90)):
            a=grid['slow'][k]
            self.assertAlmostEqual(max(a),peak,places=2)
            self.assertEqual(flags['slow'][k][a.index(max(a))],'1')
        before=s.read
        def truncated(name,meta):
            values=before(name,meta)
            if name=='cut-scan-grid':values[0]['window_ms']=60
            return values
        with patch.object(s,'read',truncated),self.assertRaises(Mismatch):s.scan({})

    def test_longer_window_has_same_cuts(self):
        quick=s.scan({})
        full,ends=s.extended_scan({},quick)
        self.assertEqual(set(quick),set(full))
        self.assertGreater(max(full['slow'][0]),max(quick['slow'][0])+60.)
        self.assertEqual(len(ends['slow'][0]),1068)
        quick['slow'][0][0]+=1.
        with self.assertRaises(Mismatch):s.extended_scan({},quick)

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

    def test_best_permission_ramp(self):
        # Compare the optimized search with all 121 endpoint pairs at small scale.
        def score(a,b,u,v):
            d=v-u
            return max(abs((a if i<10 else b)-(u+(1 if d>=0 else -1)*
                       ((abs(d)*i+10)//20))) for i in range(20))
        for a in range(-5,6):
            for b in range(-5,6):
                best=s.best_ramp(a,b,cap=5,change=10)
                error=min(score(a,b,u,v) for u in range(-5,6) for v in range(-5,6))
                self.assertEqual(best['worst'],error,(a,b))
                self.assertEqual(score(a,b,best['authorized'][0],best['end']),error)
        for args in ((9831,0),(0,-9831),(0,0,3,7)):
            with self.assertRaises(Mismatch):s.best_ramp(*args)

    def test_permission_examples(self):
        rows=s.permission({})
        by={r['id']:r for r in rows}
        self.assertEqual(len(by),8)
        self.assertEqual([by[k]['worst'] for k in ('start_shoulder','wall_shoulder','step3','step4')],
                         [45,2091,1,2])
        for row in rows:
            self.assertEqual(row['trigger']%1,.5)
            q=row['authorized']
            delta=row['end']-q[0]
            self.assertLessEqual(abs(delta),2400)
            self.assertEqual(len(q),20)
            self.assertEqual(max(abs(x-(row['a'] if j<10 else row['b'])) for j,x in enumerate(q)),
                             row['worst'])
        before=s.read
        def mismatch(name,meta):
            data=before(name,meta)
            if name=='command-fit-events':
                next(q for q in data if q['case']=='region_touch')['step']-=1
            return data
        with patch.object(s,'read',mismatch),self.assertRaises(Mismatch):s.permission({})

    def test_torque_comparison(self):
        trials=s.joints({})
        self.assertEqual(len(trials),10)
        self.assertEqual(sum(len(x['points']) for x in trials),4000)
        before=s.read
        for column,delta in [('ms',.05),('goal_Nm',-.01),('fpga_Nm',-.02),('arm_Nm',.05)]:
            def mismatch(name,meta):
                data=before(name,meta)
                if name=='shortlist-cycles':
                    next(row for row in data if row['case']=='P_small')[column]+=delta
                return data
            with patch.object(s,'read',mismatch),self.assertRaises(Mismatch):s.joints({})

    def test_wrong_torque_summary(self):
        before=s.read
        for key in ('arm_mean_offset_Nm','fpga_tone_error_pct','arm_tracking_error_pct'):
            def mismatch(name,meta):
                data=before(name,meta)
                if name=='shortlist-force':
                    next(row for row in data if row['case']=='H_preloaded')[key]+=.1
                return data
            with patch.object(s,'read',mismatch),self.assertRaises(Mismatch):s.joints({})

    def test_trial_destinations(self):
        data=dict(groups={'pick':[{'id':'one'}]},hardware=[],permission=[],joint=[])
        self.assertIn('id="pick/one"',s.destinations(data))
        data['groups']['pick'].append({'id':'one'})
        with self.assertRaises(Mismatch):s.destinations(data)
        data['groups']['pick'][1]['id']='"><script>'
        with self.assertRaises(Mismatch):s.destinations(data)
