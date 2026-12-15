import unittest
from dataclasses import asdict
from revc import edge_trade as et,edge_trade_check as ec,trade_restore as tr
from revc.held import Mismatch


def mock():
    for m,i in et.trials():
        yield {**asdict(m.task(i)),'profile':m.name,'after':700. if m.name.startswith('longer') else 395.,'solver':et.engine(m),'step_ps':50.,
              'warning_count':0,'input_check_nJ':0.,'residual_storage_nJ':0.,
              'span_last_A':0.,'span_last_V':0.,'quality':'','warnings':'','slope_V_ns':20.,
              'half_ns_V_ns':19.,'drain_V':80.,'pin_min_V':0.,'shared_peak_A':.1,
              'bridge_uJ':2.,'gmax_V':5.,'snub_peak_A':.02,'snub_uJ':.1,'hb_max_V':62.,'peak_channel_A':88.}


class Mitigation(unittest.TestCase):
    def test_keep_failed_first_attempt(self):
        x=list(mock())
        missed=x.pop(60)
        failure=[dict(case=60,profile=missed['profile'],amp=missed['current'])]
        index,lost=tr.partition(x,failure)
        self.assertEqual(lost,[60])
        self.assertEqual((index[59]['current'],index[61]['current']),(-70.,-60.))
        self.assertRaises(Mismatch,tr.partition,x,[])
        self.assertRaises(Mismatch,tr.partition,x,[{**failure[0],'case':59}])
        self.assertRaises(Mismatch,tr.partition,x,2*failure)

    def test_solver_and_topology(self):
        x=list(mock())
        ec.screen(x)
        self.assertEqual(len(x),525)
        self.assertEqual(sum(r['solver']=='xyce' for r in x),180)
        x[61]['solver']='ngspice'
        self.assertRaises(Mismatch,ec.screen,x)
        x[61]['solver']='xyce'
        x[61]['snub_pf']=2200.
        self.assertRaises(Mismatch,ec.screen,x)

    def test_trigger_additional_comparison(self):
        x=list(mock())
        x[60]['step_ps']=25.
        x[77]['slope_V_ns']=65535.
        x[200]['gmax_V']=6.004
        x[35]['drain_V']=99.9
        x[11]['quality']='warning'
        y=ec.rank(x)
        self.assertTrue(all(k in y for k in (11,35,60,77,200)))
        self.assertIn('retry',y[60])
        self.assertIn('solver',y[11])
        self.assertIn('boundary',y[35])
