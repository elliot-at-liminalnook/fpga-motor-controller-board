import unittest

import numpy as np

from ..admittance import ANCHOR, SOFT
from ..campaign import world
from ..finger import run
from ..placement import restrict, at
from ..routing import ROUTES, summary
from ..unseen import spectrum, stimulus, trial


class PlacementTest(unittest.TestCase):
    def test_intersection_with_or_without_solutions(self):
        self.assertEqual(restrict([0.,1.],[1.,0.],.25),(.25,.75))
        self.assertEqual(restrict([.5,1.],[.5,0.],.5),(0.,.5))
        self.assertEqual(restrict([0.,1.],[1.,0.],.6),(None,None))
        self.assertEqual(restrict([.1,.3],[.1,.3],.11),(None,None))

    def test_force_across_a_mass(self):
        # With no output friction or disturbance the only load on this
        # mass is the difference between series force and pad force.
        w=trial(5,True)|ROUTES["small"]|SOFT
        u=stimulus("gentle")
        tab=spectrum(5,True)
        sensor=run(u,at(w,1.),ANCHOR,tab)
        link=run(u,w|dict(sense_link=1.),ANCHOR,tab)
        direct=run(u,at(w,0.),ANCHOR,tab)
        np.testing.assert_allclose(sensor.actual,link.actual,rtol=0.,atol=1.e-8)
        self.assertGreater(max(abs(sensor.actual-direct.actual)),.003)
        self.assertEqual(summary(sensor)["both"],1)

    def test_unloading_through_friction_invalidates_link_measurement(self):
        w=trial(5,True)|ROUTES["small"]|SOFT|dict(output_dry=.015)
        u=stimulus("gentle")
        tab=spectrum(5,True)
        sensor=run(u,at(w,1.),ANCHOR,tab)
        link=run(u,w|dict(sense_link=1.),ANCHOR,tab)
        self.assertGreater(max(abs(sensor.actual-link.actual)),.005)

    def test_shared_physical_inputs_and_nuisance_error(self):
        a=world(13)
        b=world(13,"drift")
        c=world(13,"wide")
        self.assertEqual(set(k for k in b if a.get(k)!=b[k]),{"gain","zero"})
        self.assertEqual(set(k for k in c if b.get(k)!=c[k]),{"signal_uV","range_N","zero"})
        self.assertTrue(.7<=a["tip_mass"]/a["load_mass"]<=.95)
