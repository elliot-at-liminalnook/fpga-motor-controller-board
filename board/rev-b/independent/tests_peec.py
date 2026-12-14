"""Reject missing returns, mixed revisions, loss errors and unjustified agreement."""
from copy import deepcopy
import unittest
import numpy as np
from case_loop import TAGS,GRIDS,PORTS,compare,controls,validate
from peec_grid import laplace,loads,deposit


def setup():
    unit=dict(mohm=10.,nH=7.,power_mohm=10.,share=dict(zip(PORTS,[.25,.25,.20,.14,.08,.06,.02])))
    d=dict(pcb='x',frequency_MHz=10.,height=1.,radius=.5,window=[10.,20.,32.,55.],bulk_height=4.,
           capacitors_nF=[500.]*7,losses_mohm=[5.]*7,fixed=deepcopy(unit),induced=unit)
    p=[dict(deepcopy(d),tag=t,leg='AU',foil=.035,wall=.025,temp=100.,bus_V=50.4) for t in TAGS]
    q=[dict(deepcopy(d),h=h,shift=[x,y],notes=[],closure_Amm=1.e-9,vertical_error_nH=1.e-7,
           solver=dict(relative=1.e-5,max_div_A=1.e-11,circulation=20)) for h,x,y in GRIDS]
    return p,q


class Loop(unittest.TestCase):
    def test_cube_controls(self):
        c=dict(cube_nH=.1882312645,hand_nH=.1882312645,differential_nH=.1,aiding_nH=1.,
               direct_nH=.1,far_error=.0001)
        p,q=setup()
        match=compare('x',p,q)
        self.assertEqual(match['status'],'pass')
        result=dict(board_sha256='x',cases=[controls(c),match])
        validate(result)
        match['independent'][1]['induced']['nH']=5.
        with self.assertRaises(ValueError):
            validate(result)
        with self.assertRaises(ValueError):
            controls(dict(c,aiding_nH=.1))

    def test_disagreement(self):
        p,q=setup()
        q[1]['induced']['nH']=6.
        q[1]['induced']['share']['DC0']=.333
        q[1]['induced'].update(mohm=7.,power_mohm=7.)
        issue=compare('x',p,q)
        self.assertEqual(issue['status'],'disagreement')
        self.assertIn('cross_induced L_fraction',issue['issues'])
        self.assertIn('cross_induced R_fraction',issue['issues'])
        self.assertIn('grid_shift_induced max_share_A_per_A',issue['issues'])

    def test_missing_or_wrong_inputs(self):
        p,q=setup()
        for key,val in [('frequency_MHz',12.),('pcb','a'),('radius',.45),
                        ('capacitors_nF',[500.]*6),('closure_Amm',.001)]:
            bad=deepcopy(q)
            bad[0][key]=val
            with self.assertRaises(ValueError):
                compare('x',p,bad)
        with self.assertRaises(ValueError):
            compare('x',p,q[:-1])
        del q[-1]['fixed']['share']['BK2']
        with self.assertRaises(ValueError):
            compare('x',p,q)
        p,q=setup()
        q[1]['induced']['power_mohm']=9.
        with self.assertRaises(ValueError):
            compare('x',p,q)

    def test_seven_loops(self):
        j=loads()
        np.testing.assert_array_equal(j['Q101.9'],-np.ones(7))
        np.testing.assert_array_equal(j['Q102.2'],np.ones(7))
        np.testing.assert_array_equal([j[f'C{i}.1'] for i in range(105,112)],np.eye(7))
        np.testing.assert_array_equal(sum(j.values()),np.zeros(7))

    def test_two_strips(self):
        # Three equal 2 mΩ cells in series and a disjoint 1 mΩ strip.
        a=np.array([0,1,2,4])
        b=np.array([1,2,3,5])
        solve,count,_=laplace(6,a,b,np.array([.5,.5,.5,1.]))
        self.assertEqual(count,2)
        v=solve(np.array([1.,0.,0.,-1.,.5,-.5]))
        np.testing.assert_allclose(v[a]-v[b],[2.,2.,2.,.5])
        buf=np.zeros((2,5,6))
        deposit(buf,np.array([[1.23,2.38],[.51,1.32]]),np.array([[1.,2.],[-.5,1.]]))
        np.testing.assert_allclose(buf.sum(axis=(1,2)),[.5,3.])


if __name__=='__main__':
    unittest.main()
