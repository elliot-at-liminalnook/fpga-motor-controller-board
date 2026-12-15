import unittest

import numpy as np

from revc import drive_heat as heat
from revc import pack_edges as pe
from revc.held import Mismatch


class RailMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = heat.read()
        cls.grid = heat.Surfaces(cls.rows)

    def test_mixed_grid_and_stale_rail(self):
        for change in ({'rail':42}, {'case':7}, {'amp':13,'current':13},
                       {'quality':'warning'}, {'overlap_nC':1,'temp':0},
                       {'solver':'other'}, {'common':.13}, {'bridge_uJ':0}):
            first = {**self.rows[0], **change}
            with self.assertRaises(Mismatch):
                heat.verified([first]+self.rows[1:])
        with self.assertRaises(Mismatch):
            heat.verified(self.rows[:-1])
        with self.assertRaises(Mismatch):
            heat.Surfaces(self.rows[1:])

    def test_reject_extrapolated_high_loss(self):
        for v, a in [(23.2,60.01),(23.2,-60.01),(21.999,0),(46.001,0)]:
            with self.assertRaises(Mismatch):
                self.grid.at(v,a)

    def test_all_nodes_and_signed_values(self):
        for v in pe.VOLTS:
            rows = [z for z in self.rows if z['purpose']=='grid' and z['rail']==v]
            q = self.grid.at(v, np.array(pe.AMPS))
            self.assertEqual(len(q['upper_uJ']),len(rows))
            for f in heat.hm.FIELDS:
                np.testing.assert_allclose(q[f], [z[f] for z in rows], rtol=1.e-10, atol=1.e-10)
            self.assertNotAlmostEqual(q['upper_uJ'][0], q['upper_uJ'][-1])

    def test_constant_resistance_and_charge(self):
        class Known:
            def at(self, v, i, linear=False):
                table = {k:np.zeros_like(i) for k in heat.hm.FIELDS}
                table['lo_lower_W'] = i*i*.002
                table['hi_upper_W'] = i*i*.002
                table['driver_uJ'] = np.zeros_like(i)+3.
                return table
        for a in (0.,20.,60.):
            for w in (-12.,0.,12.):
                case = heat.bridge(Known(), 33.6, a, 8, w)
                self.assertAlmostEqual(case['steady_W'],1.5*a*a*.002)
                self.assertAlmostEqual(case['bridge_W'],1.5*a*a*.002+3.*(3.*.06+heat.hm.IDLE))
                self.assertAlmostEqual(case['min_duty']+case['max_duty'],1.)

    def test_prevent_clipped_power_claim(self):
        self.assertEqual(heat.bridge(self.grid,23.2,60.,8,12.)['voltage_clipped'],0)
        self.assertEqual(heat.bridge(self.grid,23.2,60.,12,24.)['voltage_clipped'],1)

    def test_solver_disagreement_and_mislabelled_refinement(self):
        data = [dict(x) for x in self.rows]
        point = next(z for z in data if z['purpose']=='compare' and z['solver']=='xyce')
        point['drain_V'] += 2.
        point['step_ps'] = 1.
        flag = next(z['review'] for z in heat.independent(data) if z['comparison']=='solver')
        self.assertIn('drain_V', flag)
        self.assertIn('time step', flag)
