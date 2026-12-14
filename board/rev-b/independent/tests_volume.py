"""Challenge source identity, refinement, energy balance and comparison by perturbation."""
from copy import deepcopy
import unittest
from case_volume import analytical,compare


def fixture():
    def row(h):
        return dict(film=h,mean_K={'Q401':63.,'Q402':53.},peak_K=70.,air_W=.2,flux_W=9.8,balance_fraction=0.)
    def study(tag,n,h,grid,chord,split):
        settings=dict(mesh=dict(fine_mm=h,coarse_mm=h,overlay_grid_mm=grid))
        spec=dict(pcb='sample',region=[236,194,264,212],contact_limit_mm=210.,
                  air=7.,film=1500.,foil_k=390.,core_k=.30,holes=76,watts={'Q401':6.,'Q402':4.},
                  split=split,chord_mm=chord,land={'Q401':[1,2,3,4],'Q402':[6,2,8,4]},area_mm2=[100.]*6)
        return dict(tag=tag,nodes=n,spec=spec,settings=settings,gmsh_version='4.15.2',
                    results=[row(1500.),row(3000.)])
    primary=[[dict(row(h),cell_mm=v) for h in (1500.,3000.)] for v in [1.,.5,.25]]
    return primary,[study('coarse',100,1.,.005,.012,1),study('fine',200,.60,.002,.006,2)]


class Volume(unittest.TestCase):
    def test_slab(self):
        v=dict(tag='slab',nodes=580,gmsh_version='4.15.2',results=[
            dict(peak_K=60.,min_K=20./3.,mean_K={'coupon':60.},flux_W=1.)])
        self.assertEqual(analytical(v)['status'],'pass')
        v['results'][0]['min_K']=60.
        with self.assertRaises(ValueError):
            analytical(v)

    def test_false_match(self):
        p,s=fixture()
        self.assertEqual([r['status'] for r in compare('sample',p,s)],['pass','pass'])
        for k,value in [('pcb','previous'),('air',0.),('holes',75),('split',1),('chord_mm',.012),
                        ('watts',{'Q401':4.,'Q402':6.}),('area_mm2',[100.]*5),('contact_limit_mm',211.)]:
            wrong=deepcopy(s)
            wrong[1]['spec'][k]=value
            with self.assertRaises(ValueError,msg=k):
                compare('sample',p,wrong)

    def test_lost_heat(self):
        p,s=fixture()
        for q in (p[1][0],s[1]['results'][1]):
            q['air_W']=.01
            with self.assertRaises(ValueError):
                compare('sample',p,s)
            q['air_W']=.2
        s[0]['results'].pop()
        with self.assertRaises(ValueError):
            compare('sample',p,s)

    def test_real_difference(self):
        p,s=fixture()
        s[1]['results'][0]['peak_K']=91.
        a,b=compare('sample',p,s)
        self.assertEqual(a['issues'],['cross peak','lab_mesh peak'])
        self.assertEqual(a['status'],'disagreement')
        self.assertEqual(b['status'],'pass')


if __name__=='__main__':
    unittest.main()
