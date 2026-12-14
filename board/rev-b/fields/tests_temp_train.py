"""Known signal histories and geometry selection."""
import unittest
from temp_train import (alternatives,weights,extrema,pulse,edge,
                        COUNT,PERIOD,STEP,VDD,np)


class Train(unittest.TestCase):
    def test_history(self):
        code=pulse('0110',.5,10.)
        self.assertIn('11.00000000000n 0 11.50000000000n 3.3',code)
        self.assertNotIn('21.00000000000n',code)
        self.assertIn('31.00000000000n 3.3 31.50000000000n 0',code)
        with self.assertRaises(ValueError):
            pulse('1220',.1)
        with self.assertRaises(ValueError):
            pulse('1001',PERIOD)

    def test_memoryless_and_decay(self):
        t=np.arange(0.,STEP+PERIOD*COUNT+1.,.001)
        ofs=np.arange(.1,PERIOD,.5)
        step=np.where(t>=STEP,1.,0.)
        w=weights(t,step,ofs)
        np.testing.assert_array_equal(w[:-1],np.zeros_like(w[:-1]))
        np.testing.assert_array_equal(w[-1],np.ones_like(ofs))
        w=weights(t,np.exp(-(t-STEP)/PERIOD),ofs)
        a,i,y=extrema(w)
        self.assertEqual((a,i),('0001',0))
        self.assertAlmostEqual(y[i],np.exp(-ofs[0]/PERIOD),8)
        np.testing.assert_allclose(w.sum(0),np.exp(-3.-ofs/PERIOD),atol=1.e-8)
        with self.assertRaises(ValueError):
            weights(t[:200],step[:200],ofs)

    def test_previous_bits_can_increase_the_peak(self):
        a,k,y=extrema(np.array([[1.,1.],[1.,-1.],[-1.,-1.],[1.,-4.]]))
        self.assertEqual((a,k),('0111',1))
        self.assertAlmostEqual(y[k],-6.)
        t=np.linspace(0.,5.,71)
        self.assertAlmostEqual(edge(t,t*VDD/5.),4.)

    def test_only_intended_alternatives(self):
        changes=dict((t.name,(t,w)) for t,w in alternatives())
        self.assertEqual(len(changes),14)
        from dataclasses import replace
        for label in ('quick','cold_stack'):
            control,_=changes[label]
            trial,w=changes[label+'_spacing']
            self.assertTrue(w)
            self.assertEqual(replace(trial,name=label),control)
            for value in (47,68):
                r,w=changes[label+'_'+str(value)]
                self.assertFalse(w)
                self.assertEqual(r.series,float(value))
                self.assertEqual(replace(r,name=label,series=33.),control)


if __name__=='__main__':
    unittest.main()
