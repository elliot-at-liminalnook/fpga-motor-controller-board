"""Protect the unpadded extension of each connector contact."""
import unittest
import shapely as sh

from socket_pattern import inspection,strips,OUT,read


class SocketClearance(unittest.TestCase):
    def test_full_contact_limits_and_bad_orientation(self):
        board=read(OUT/'live'/'board.json')
        zone=list(strips(board))
        self.assertEqual(len(zone),120)
        self.assertAlmostEqual(sum(a.area for _,_,_,a in zone),120*.2*.44,places=9)
        center=board['J2501']['y']
        self.assertAlmostEqual(zone[0][-1].bounds[-1],center-.750)
        self.assertAlmostEqual(zone[1][-1].bounds[1],center+.750)
        board['J2502']['deg']=180.
        with self.assertRaises(ValueError):
            list(strips(board))

    def test_same_net_touch_and_intrusion(self):
        area=sh.box(-.100,.750,.100,1.190)
        def check(x):
            row,=inspection([('J',1,'PWM',area)],[('PWM',area),('GND',sh.box(x,.9,x+.15,1.1))])
            return row
        self.assertFalse(check(.150)['conflict'])
        self.assertTrue(check(.100)['conflict'])
        self.assertTrue(check(.099)['conflict'])
        self.assertAlmostEqual(check(.080)['intersection_mm2'],.004,places=10)
        self.assertTrue(check(.120)['near_edge'])
        self.assertFalse(check(.130)['near_edge'])


if __name__=='__main__':
    unittest.main()
