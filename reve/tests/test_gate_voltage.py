"""Check voltage margin, signs, stop timing and interpolation independently."""
from .test_hot import rows, match, unittest, np
from .test_feed import chosen, number
from ..lab import volt_seconds as v, area_stop as stop, area_trim as trim


class GateVoltage(unittest.TestCase):
    def test_normal_reserve_erodes_and_the_slow_sink_still_fails(self):
        match('resistor','discharge','both_off')
        self.assertEqual(number(rows('resistor-costs'),target=1),8)
        self.assertEqual(number(rows('resistor-stress'),inside=1),326)
        view=rows('discharge-summary')
        self.assertEqual([(r['R'],r['lacking'])for r in view],
                         [('9.1','40'),('10.0','10'),('11.0','0'),('12.0','0')])
        self.assertEqual(number(view,n=390,missing=0,differences=0,failures=0),4)
        events=chosen(rows('both_off-events'),ps=50.)
        self.assertEqual(number(events,positive=1,previous=0,within=1),240)
        self.assertEqual(number(events,positive=0,previous=1,within=1),240)
        self.assertEqual(number(events,sink='slow',pins=0),16)
        self.assertEqual(number(events,pins=0),16)
        self.assertEqual(number(events,R=11.,pins=1),120)
        self.assertEqual(number(rows('both_off-compare'),issues=''),96)
        for x in events:
            sign=(float(x['A'])<0)==(x['lower']=='1')
            self.assertEqual(sign,x['positive']=='1')
            self.assertAlmostEqual(float(x['last_ns'])+70,float(x['total_ns']))
            self.assertLess(float(x['total_ns']),196.)
            self.assertAlmostEqual(float(x['remaining_A']),-abs(float(x['A'])),delta=.1)

    def test_signed_voltage_table_has_no_extrapolation(self):
        match('volt_seconds','area_drive')
        raw=rows('volt_seconds-edges')
        self.assertEqual(number(raw,purpose='build'),621)
        self.assertEqual(number(rows('volt_seconds-comparisons'),issue=''),108)
        grid=v.block(raw,'small')
        with self.assertRaises(ValueError):v.block(raw+chosen(raw,purpose='build',mode='small')[:1],'small')
        for volt,current in ((37.99,0.),(46.01,0.),(42.,-72.01),(42.,72.01),(np.nan,0)):
            with self.assertRaises(ValueError):v.bilinear(grid,volt,current)
        # One withheld point is the center of this rectangle.
        i=v.AMPS.index(28.)
        target=np.mean(grid[1:,i:i+2,:],axis=(0,1))
        np.testing.assert_allclose(v.bilinear(grid,44.,30.),target,atol=1e-10,rtol=0.)
        allruns=rows('area_drive-cases')
        self.assertEqual(len(allruns),344)
        for fresh in chosen(allruns,mesh=3):
            before,=chosen(allruns,mesh=1,**{k:fresh[k] for k in ('mode','device','fraction','speed')})
            self.assertAlmostEqual(float(fresh['peak']),float(before['peak']),delta=.020)
            self.assertAlmostEqual(float(fresh['toggle_W']),float(before['toggle_W']),delta=.00042)

    def test_holdout_disjoint_and_monotone_choice(self):
        match('area_trim')
        self.assertFalse(set(trim.PAST)&set(trim.NEW))
        allruns=rows('area_trim-trials')
        for unseen,group,num in [(0,trim.PAST,640),(1,trim.NEW,192)]:
            table=chosen(allruns,unseen=unseen)
            self.assertEqual(len(table),num)
            self.assertEqual(set(int(x['device'])for x in table),set(group))
        limits=rows('area_trim-limits')
        for l,limit in ((.55,46.),(1.,48.),(0.,46.)):
            data=chosen(limits,unseen=0,L=l)
            self.assertEqual(limit,max(float(q['A'])for q in data if q['meets']=='1'))
        self.assertEqual(number(limits,unseen=1,L=0.,A=49.9,early=15),1)
        new,=chosen(limits,unseen=1,L=0.,A=46.,ok=64)
        self.assertLess(float(new['peak']),56.884)
        self.assertAlmostEqual(float(new['retention']),.922,places=3)

    def test_interference_time_and_stop_delays_cannot_be_shared(self):
        match('area_stop')
        # Repeatedly changing delay exposes an incorrectly memoized threshold.
        for ns in (196,246,120,196):
            with stop.setup(ns):
                *_,x=stop.f.threshold('expected')
                self.assertEqual(x['delay_ns'],205+ns)
        exact=rows('area_stop-exact')
        self.assertEqual(len(exact),3840)
        for ns,delay,slow,thin,double in [(196,197,38,140,6),(246,210,57,162,29)]:
            for series,fail in [('expected',0),('twice',double),('lag',slow),('thin',thin),('common',384)]:
                test=chosen(exact,veto=ns,case=series)
                self.assertEqual(len(test),384)
                self.assertEqual(sum(float(r['crest'])>72. for r in test),fail)
            base=chosen(exact,veto=ns,case='expected')
            self.assertEqual(sum(float(r['edge_A'])>72. for r in base),0)
            self.assertEqual(sum(float(r['late_A'])>72. for r in base),delay)
