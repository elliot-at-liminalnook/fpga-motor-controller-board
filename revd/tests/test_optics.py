import unittest
import numpy as np
from revd import optics as o


class Cradle(unittest.TestCase):
    def test_in_plane(self):
        # Slanted camera with shear in the image. No distortion or noise.
        rng=np.random.default_rng(4913)
        n=20
        tilt,pitch=rng.uniform(-.6,.6,(2,n,1))
        def camera(p,z):
            return o.project(p,z,pitch,tilt,np.full((n,1),180.),1300.,np.zeros((n,1)))
        H=o.transform(camera(o.CORNERS[None,:,:],0.))
        pts=rng.uniform(-19.,19.,(n,8,2))
        np.testing.assert_allclose(o.rectify(H,camera(pts,0.)),pts[:,:,0],atol=1.e-10)
        distorted=o.rectify(H,camera(pts,2.))
        self.assertGreater(abs(distorted-pts[:,:,0]).max(),.5)

    def test_parallax(self):
        # An independent similar-triangle calculation for a centered camera.
        def camera(p,z):
            zz=np.zeros((1,1))
            return o.project(p,z,zz,zz,zz+200.,1500.,zz)
        q=o.rectify(o.transform(camera(o.CORNERS[None,:,:],0.)),
                    camera(np.array([[[6.,0.]]]),2.))
        self.assertAlmostEqual(q.item(),6.*200./198.)

    def test_marks(self):
        b=o.A.shop.Batch(9113,3)
        d=np.full((b.size,6),2.)
        flat=o.station(b,d,o.DECK)
        skew=o.station(b,d,o.FREE)
        self.assertLess(np.std(flat[:,2]),.03)
        self.assertGreater(np.std(skew[:,2]),.10)
        self.assertGreater(o.edge(blur=2.5)['rms_px'],o.edge(blur=.7)['rms_px'])
        self.assertLess(o.edge(blur=1.,noise=0.)['rms_px'],.04)

    def test_lost_reference(self):
        with self.assertRaises(np.linalg.LinAlgError):o.transform(np.zeros((2,4,2)))
