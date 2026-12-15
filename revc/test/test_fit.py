"""Challenge the peripheral assignments with known conflicts."""
import unittest
from revc.held import Mismatch


class ProcessorFit(unittest.TestCase):
    def test_conflicts(self):
        from revc.resource_fit import check,roles,CHANNELS
        pins=roles()
        check(pins,CHANNELS)
        for invalid in [dict(port='PA8'),dict(lead='69'),dict(port='PA13'),dict(signal='ADC1_IN6'),
                        dict(signal='ADC3_IN2')]:
            with self.assertRaises(Mismatch):
                check([dict(pins[0],**invalid),*pins[1:]],CHANNELS)
        with self.assertRaises(Mismatch):check(pins,dict(CHANNELS,TIM2_CH1=63))
        with self.assertRaises(Mismatch):check(pins,CHANNELS,timer=2)

    def test_wrong_alternate(self):
        from revc.resource_fit import compare,roles,CHANNELS,CACHE
        if not all((CACHE/name).is_file() for name in ('rm0440.pdf','stm32g474re.pdf')):
            self.skipTest('ST documents unavailable')
        pins=roles()
        bad=[dict(x,mode='6') if x['port']=='PB15' else x for x in pins]
        with self.assertRaisesRegex(Mismatch,'alternate PB15'):compare(bad,CHANNELS)
        with self.assertRaisesRegex(Mismatch,'request TIM3_CH3'):compare(pins,dict(CHANNELS,TIM3_CH3=64))
