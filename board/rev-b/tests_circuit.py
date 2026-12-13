"""Small repeatable board regressions, isolated from the frozen A Makefile."""
import unittest
from design import Circuit, circuit, G, V, LEGS


class CircuitChecks(unittest.TestCase):
    def test_duplicate_timing_tag(self):
        # First integration accidentally gave a timing resistor and capacitor
        # the same placement key. Reject even if their physical refs differ.
        b=Circuit().block('PROOF',15)
        b.page('out','Timer')
        b.r('WTA','10K',V,'TIMING_R')
        with self.assertRaisesRegex(AssertionError,'PROOF.WTA'):
            b.cap('WTA','15n','TIMING_R','TIMING_C')

    def test_keys_and_analog_ground(self):
        c=circuit()
        self.assertEqual(len(c.byref),len(c.parts))
        # KiCad ground_pin_not_ground exposed ambiguous first-pass SENSE_G names.
        for leg in LEGS:
            self.assertEqual(c.parts[leg+'.MOD'].net(4),leg+'_GND_SENSE')
            self.assertEqual(c.parts[leg+'.OC'].net(4),leg+'_GND_SENSE')

    def test_guard_clocks(self):
        c=circuit()
        for name in 'AB':
            check=c.parts['PERMIT'+name+'.CHECK']
            self.assertEqual(check.net(3),name+'_TEST_RC')
            self.assertEqual(check.net(11),name+'_PUSH')
            self.assertEqual(c.parts['PERMIT'+name+'.RUN'].net(3),name+'_ARM_RC')


if __name__=='__main__':
    unittest.main()
