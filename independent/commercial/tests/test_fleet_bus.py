"""Hand checks of the CAN FD, EtherCAT and CANopen timing behind docs/independent-commercial/FLEET.md."""
import json, unittest
import numpy as np
from independent.commercial.studies.fleet import ask, bus
from independent.commercial.studies.fleet.frames import payloads, time_us, arbitration_key, dlc
class Bus(unittest.TestCase):
    def test_arbitration_order(self):
        k=arbitration_key
        self.assertLess(k(0x001),k(0x100)); self.assertLess(k(0x8001),k(0x001)); self.assertLess(k(0x8001),k(0x100)); self.assertLess(k(0x7e),k(0x100))
        self.assertLess(k(0x0),k(0x8001))                   # same first 11 bits: the standard frame wins
    def test_one_drive_cycle_by_hand(self):
        h=bus.Host(45,45,jitter=0.); r=bus.simulate(1,1,100,'pipeline',h,cycles=400); d=bus.Drive('c1'); p=payloads('compact')
        mean=lambda k:(time_us(p[k],extended=k!='reply',stuff='min')*.75+time_us(p[k],extended=k!='reply')*.25)   # a quarter of the possible stuff bits on average
        frames=mean('command_query')+mean('reply')
        reply=np.trapezoid(d.reply,bus.Q); self.assertAlmostEqual(np.nanmean(r['back']),90+frames+reply,delta=12)
    def test_bus_never_carries_two_frames(self):
        r=bus.simulate(6,1,250,'pipeline','pcie',cycles=300); p=payloads('compact')
        least=6*(time_us(p['command_query'],stuff='min')+time_us(p['reply'],extended=False,stuff='min')); self.assertGreater(np.nanmax(r['back'],1).min(),least)
        self.assertAlmostEqual(r['load'],least*250/1e6,delta=.12*r['load'])
    def test_makers_published_rates(self):
        """Two of ten points were used to fit; the other eight must land within 10 %."""
        for n,m in zip(bus.MEASURED['devices'],bus.MEASURED['mjcanfd_new']): self.assertAlmostEqual(bus.flat_out_hz(n)/m,1,delta=.10,msg=n)
    def test_broadcast_snapshot_is_tighter_than_asking_in_turn(self):
        s={p:bus.summary(bus.simulate(6,4,200,p,'mjcanfd',cycles=300),p)['snapshot_skew_us'][0] for p in ('wait','sync')}; self.assertLess(s['sync'],s['wait']/5)
    def test_retries_match_bit_error_rate(self):
        ber=1e-4; r=bus.simulate(6,1,250,'sync','pcie',ber=ber,cycles=1500); p=payloads('compact')
        f=lambda n:1-(1-ber)**(8*dlc(n)+80); want=1500*(6*f(p['command'])+f(p['query'])+6*f(p['reply'])); self.assertAlmostEqual(r['retries']/want,1,delta=.12)
        self.assertEqual(bus.summary(r,'sync')['lost'],0)
    def test_pi3hat_spi_time(self): self.assertAlmostEqual(bus.spi_us(35),43.8,places=6)      # 5 holds x 3 us + 36 bytes x 0.8 us
    def test_ethercat_line(self):
        e=bus.ethercat(48,1000); self.assertAlmostEqual(e['cycle_us'],48*40*.08+48+2*56*.08+1.6,delta=.2); self.assertTrue(e['fits'])
    def test_card_asking_every_millisecond(self):
        """PROTECTION.md needs every drive's state each 1 ms. By hand, one x1: 5+5 us of card delay, a command, a question, the drive's slowest reply and a 20-byte answer."""
        p=payloads('compact'); d=bus.Drive('x1'); frame=lambda s:sum(time_us(p[k],extended=k=='query',stuff=s) for k in ('command','query','reply'))
        got=ask.done_us(1,'x1'); self.assertGreater(got,frame('min')+d.breply[-2]); self.assertLess(got,frame('max')+d.breply[-1]+60)        # 60: release jitter
        for n in (4,6): self.assertGreater(ask.done_us(n,'x1'),.85*ask.wire_us(n))
        saved=json.loads((ask.HERE/'results/ask.json').read_text()); r={x['board']:x for x in saved['rows']}
        self.assertEqual({b:(x['most_within_800_us'],x['most_within_1000_us']) for b,x in r.items()},dict(x1=(4,5),n1=(4,5),c1=(2,4)))
        self.assertAlmostEqual(got,r['x1']['slowest_us']['1'],delta=1); self.assertGreater(saved['through_usb_us']['1'],800)                    # agrees with FLEET.md: none fits through the USB adapter
        doc=' '.join((ask.HERE.parents[3]/'docs/independent-commercial/PROTECTION.md').read_text().split())
        self.assertIn('four x1 or n1 drives per bus, or two c1',doc)
    def test_canopen(self):
        one=135; sync=55; self.assertEqual(bus.canopen_capacity(500),int((2000-sync)//(2*one)))
    def test_report_numbers_are_recorded(self):
        a=json.loads((bus.HERE/'results/arch.json').read_text()); self.assertTrue({'validate','capacity','cases','errors','legs','costs','boards','bit_rate_8'}<=set(a))
        for r in a['cases']: self.assertLess(r['feel']['soft']['planetary']['with_link_rms_n']/r['feel']['soft']['planetary']['joints_only_rms_n'],1.05)
if __name__=='__main__': unittest.main()
