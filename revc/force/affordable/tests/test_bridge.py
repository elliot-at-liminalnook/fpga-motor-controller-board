import unittest
import numpy as np
from .. import bridge as m


class Check(unittest.TestCase):
    def test_direct_common_mode(self):
        with self.assertRaisesRegex(ValueError,"illegal range"):
            m.check_range(3.3,3.3,128,1.)
        m.check_range(3.135,2.55,128,1.)
        m.check_range(3.135,3.135,1,m.FRONT,span=1.10)
        with self.assertRaisesRegex(ValueError,"illegal range"):
            m.check_range(3.3,3.3,1,401.)

    def test_covariance(self):
        # Verify the inferred covariance on the continuous limit for
        # three cascaded unit pulses. A one-sided spectral density, from
        # 0 to positive infinity, integrates |sinc|^6 to 11/40.
        a=list(m.stats(True))
        self.assertAlmostEqual(a[0]["bandwidth_Hz"],4000.*11/40,places=2)
        self.assertAlmostEqual(a[0]["rho1"],13/33,places=5)
        self.assertAlmostEqual(a[0]["rho2"],1/66,places=5)
        # Brute-force convolution of the raw filter and sampled average.
        q=m.weights(1024)
        z=np.zeros((8-1)*1024+1)
        z[::1024]=1./8.
        self.assertAlmostEqual(a[2]["averaged_rms_gf"]/a[0]["code_rms_gf"],
                                np.linalg.norm(np.convolve(z,q))/np.linalg.norm(q),places=7)
