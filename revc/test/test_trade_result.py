import unittest
from revc import trade_result as t
from revc.held import Mismatch


def raw():
    result={k:0. for k in (*t.EXTRA,*t.ec.LIMIT)}
    result.update(warnings='',quality='',over_1A=0.,drain_V=94.,pin_min_V=-.21,
                  half_ns_V_ns=24.,slope_V_ns=25.,snub_pf=470.,current=-2.,profile='hotRC')
    return result


def variants():
    return [dict(raw(),index=7,solver=s,step_ps=p,rail_eliminated=int(s=='ngspice')) for s,p in t.METHODS]


class GridComparison(unittest.TestCase):
    def test_altered_rail(self):
        v=variants()
        self.assertEqual(t.numerical(7,raw(),v,[],True)[0],'')
        v[0]['rail_eliminated']=0
        self.assertRaises(Mismatch,t.numerical,7,raw(),v,[],True)

    def test_missing_or_changed_solution(self):
        v=variants()
        self.assertIn('missing',t.numerical(7,raw(),v[:3],[],True)[0])
        self.assertIn('initial voltage',t.numerical(7,raw(),v,[],False)[0])
        v[1]['quality']='warning'
        self.assertIn('solver',t.numerical(7,raw(),v,[],True)[0])
        v=variants()
        v[2]['snub_uJ']=.07
        self.assertIn('snub_uJ',t.numerical(7,raw(),v,[],True)[0])

    def test_slope_does_not_clear_a_voltage(self):
        records=[dict(index=7,solver=s,up=d,max_ps=p,warnings=0,native_V_ns=25.,max_10_ps=25.)
          for s in ('ngspice','xyce') for p in (50.,25.,12.5) for d in (1,0)]
        a=dict(raw(),warnings='slope',slope_V_ns=800.)
        self.assertIn('slope study',t.numerical(7,a,variants(),records[:-1],True)[0])
        self.assertEqual(t.numerical(7,a,variants(),records,True)[0],'')
        a['warnings']='voltage slope'
        self.assertIn('limit crossing',t.numerical(7,a,variants(),records,True)[0])
