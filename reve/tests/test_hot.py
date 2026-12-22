"""Distinguish terminal work, bridge heat, wiring heat and measured temperature."""
from .test_balance import rows,manifest,EVIDENCE,json,unittest,np
from ..lab import heat_sweep as h,charge_audit as audit,measured_cooling as c
from ..lab import flux_loss as f
from revc import event_pair
from collections import Counter


def match(*names):
    for key in names:
        log=json.loads((EVIDENCE/(key+'.json')).read_text())
        for part in ('inputs','outputs'):
            if log[part]!=manifest(log[part]):raise AssertionError((key,part))


class Hot(unittest.TestCase):
    def test_absent_grid_and_invalid_pulses_fail(self):
        table=f.Map()
        for amps in (np.nan,72.001,-72.001):
            with self.assertRaises(ValueError):table.at('rise',np.array([amps]))
        with self.assertRaises(ValueError):f.Map(f.grid()[:-1])
        with self.assertRaises(ValueError):
            table.calc(dict(down_at=np.array([.5]),up_at=np.array([.5])))

    def test_matches_constant_current_circuit_for_every_duty(self):
        model=f.Map()
        for r in f.grid():
            amps=float(r['current'])
            for duty in (.09,.37,.91):
                duration=f.T*duty
                q={k:np.full((2,3),v) for k,v in dict(up_at=.5*f.T*(1-duty),
                     down_at=.5*f.T*(1+duty),mid_A=f.T*amps,rising=amps,falling=amps,
                     high_2=amps**2*duration,low_2=amps**2*(f.T-duration),
                     low_1=amps*(f.T-duration),high_1=amps*duration,max_A=abs(amps)).items()}
                units={k:float(r[k])for k in ('gap','slew','before','after',*(
                          key+part for key in event_pair.PARTS for part in ('_W','_uJ')
                          if key+part in r),*(way+'_'+part+'_W' for part in event_pair.PARTS
                          for way in ('lo','hi')))}
                expected=event_pair.watts(units,f.RATE,duty)
                out=model.calc(q)
                for key,estimate in [('upper',out.high),('lower',out.low)]:
                    self.assertLess(abs(estimate[0,2]-expected[key]),1.e-7)
                self.assertAlmostEqual(out.panel('test')['test_W'],
                      3.*(sum(expected[j]for j in f.GROUP)+f.line.hm.IDLE),places=6)

    def test_split_balance_and_solver_thresholds(self):
        match('line','storage')
        self.assertEqual(len(rows('line-cases')),64)
        self.assertEqual(len(rows('line-replay')),37)
        for r in rows('line-replay'):self.assertEqual((r['quantity'],r['hashes']),('0','1'))
        for z in rows('line-cases'):
            self.assertFalse(z['quality'] or z['warnings'])
            self.assertLess(float(z['edge_error']),1.e-6)
        for d in rows('line-check'):
            self.assertFalse(d['disagreement'])
            for k,v in f.line.LIMIT.items():self.assertLess(float(d[k]),v)
        self.assertEqual(set(q['comparison']for q in rows('line-check')),{'solver','step'})
        origin=rows('storage-levels')
        self.assertEqual(len(origin),len(f.line.GRID))
        for q,r in zip(origin,f.grid(),strict=True):
            self.assertLess(abs(float(q['mesh_uJ'])),1.e-8)
            for leg in audit.CHANNELS:
                self.assertAlmostEqual(float(q['rise_'+leg])+float(q['fall_'+leg]),
                        float(r['rise_'+leg+'_uJ'])+float(r['fall_'+leg+'_uJ']),places=10)
        self.assertLess(max(float(x['monotone_limit_W'])for x in rows('storage-bounds')),.0062)

    def test_actual_controller_and_path_reconciliation(self):
        match('hot')
        meta=rows('hot-cases')
        self.assertEqual(len(meta),329)
        self.assertEqual(sum(int(x['edge_count'])for x in meta),56672568)
        self.assertEqual(sum(int(x['replayed']or 0)for x in meta),2592)
        self.assertEqual(Counter(x['status']for x in meta),{'ok':302,'travel':27})
        for row in meta:
            self.assertEqual(row['method']=='line',row['stage']=='G')
            self.assertEqual(row['outside'],'0')
            for k in ('balance','phase_comparison','thermal_difference'):
                self.assertLess(float(row[k]),1.e-8)
        for row in rows('hot-parts'):
            case=meta[int(row['id'])]
            self.assertAlmostEqual(float(row['drive_W']),sum(float(row[k+'_W'])
                           for k in ('bridge','trace','sense')),places=7)
            self.assertEqual(bool(row['circuit_W']),case['method']=='line')
            self.assertAlmostEqual(float(row['trace_W'])*1.2,float(row['sense_W']),places=8)
            if case['id']=='243' and row['part']=='small':
                self.assertGreater(float(row['shared_W'])-float(row['bridge_W']),1.)
                self.assertEqual(int(row['mismatch']),int(row['count'])*9)

    def test_component_path(self):
        for code in h.RATES:
            for motor in ('M83','D50','D63','H'):
                z=h.p.Load(motor=motor,stage=code,factor_R=1.3)
                x=h.explicit(z)
                self.assertAlmostEqual(h.rated(x)*x.factor_R+x.contact,
                   h.rated(z)*1.3+f.WIRING+h.HOT[code],places=13)


class External(unittest.TestCase):
    def test_calibration_is_separate_from_validation(self):
        match('benchmarks','cooling')
        dat=c.observations()
        self.assertEqual(len(dat),78)
        self.assertEqual(sum(a['experiment']=='steady'for a in dat),54)
        scored=[a for a in rows('cooling-values')if a['profile']=='eight'and a['method']=='bridge']
        self.assertEqual(len(scored),108)
        for a in scored:
            if a['phase']=='other':
                self.assertNotEqual(a['from_board'],a['to_board'])
            elif a['phase']=='fit':
                self.assertEqual(a['kHz'],'50')
            else:
                self.assertIn(a['kHz'],('20','100'))
        def misses(group):
            return [float(x['error_K'])for x in scored if x['phase']==group]
        self.assertEqual(sum(abs(y)<=5. for y in misses('frequency')),32)
        self.assertLess(min(misses('other')),-20.)
        self.assertGreater(max(misses('other')),38.)
        self.assertTrue(all(not r['bridge_W'] for r in rows('cooling-ten')if r['model']=='outside'))

    def test_labels_have_different_physical_meanings(self):
        for x in c.pulse():
            self.assertEqual(x['consistent'],x['minimum_A']<=x['maximum_A'])
            if x['label']=='caption':self.assertFalse(x['consistent'])
            if x['label']=='equivalent':self.assertTrue(x['consistent'])


class Floating(unittest.TestCase):
    def test_saved_charge(self):
        match('floating')
        grid=rows('floating-fixed')
        self.assertEqual(len(grid),189)
        for q in grid:
            self.assertLess(max(float(q[f])for f in ('from_high','from_low')),1.e-8)
        data=rows('floating-duties')
        self.assertEqual(len(data),4758)
        self.assertEqual({q['id'] for q in data if q['status']=='partial'},{'1023','1041'})
        for q in data:
            self.assertGreater(float(q['window_ns']),1200.)
            self.assertLess(abs(float(q['residual_nC'])),1.e-6)
        for condition,count in [('stress',29),('path',3),('low_drop',0)]:
            for mode in ('start','center','end'):
                subset=[q for q in data if q['test']==condition and q['method']==mode]
                self.assertEqual(len(subset),366)
                self.assertEqual(len({q['id'] for q in subset if int(q['low'])}),count)

    def test_changing_source_and_load(self):
        from ..lab import floating as v
        from scipy.integrate import solve_ivp
        fn=v.executable(v.build.build('recharge_test',[v.C],c=True,shared=True)[0])
        for part in (v.r.PMEG,v.r.BAT):
            cap=v.r.Pulse(v.HEAVY,part,float(part==v.r.PMEG))
            values=[[4.,6571.,4.4],[35.,1201.,4.9],[182.,1845.,4.85],[30.,2541.,5.1],[2.,450.,4.66]]
            result=v.apply(fn,cap,values,4.78)
            voltage=4.78
            for q,(charge,window,rail) in zip(result,values,strict=True):
                voltage-=charge/cap.nf
                def rate(_,y):
                    return [(cap.path.iv(rail-y[0])-cap.use.bias_mA*.001)/cap.nf]
                self.assertAlmostEqual(q[0],voltage,places=7)
                voltage=solve_ivp(rate,(0.,window),[voltage],rtol=1.e-11,atol=1.e-13,
                                  max_step=window/90.).y[0,-1]
                self.assertLess(abs(q[1]-voltage),5.e-8)
