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

    def test_phase_gates(self):
        c=circuit()
        for leg in LEGS:
            for side in 'HL':
                def part(stem):
                    return c.parts[leg+'.'+stem+side]
                gate=part('Q').net(1)
                source=part('Q').net(2)
                for tag,pin,r in [('ON',4,'51R'),('OFF',6,'3R3')]:
                    self.assertEqual(part(tag).value,r)
                    self.assertEqual(part(tag).net(1),part('DRV').net(pin))
                    self.assertEqual(part(tag).net(2),gate)
                self.assertEqual(part('DRV').net(7),gate)
                for tag in ['GS','GX']:
                    self.assertEqual(part(tag).net(1),gate)
                    self.assertEqual(part(tag).net(2),source)
                self.assertEqual(part('GX').mpn,'CC0603JRNPO9BN332')
                self.assertEqual(part('GS').value,'10K')

    def test_clamps_behind_detector_resistor(self):
        c=circuit()
        for leg in LEGS:
            for side in 'HL':
                def item(stem):
                    return c.parts[leg+'.'+stem+side]
                def pair(stem,a=1,b=2):
                    return [item(stem).net(a),item(stem).net(b)]
                drv=item('DRV')
                pin,source=pair('DRV',2,3)
                drain=item('Q').net(9)
                anode=item('DS').net(2)
                self.assertEqual(len(set([drain,anode,pin,source])),4)
                self.assertEqual(pair('DS'),[drain,anode])
                self.assertEqual(pair('BLK'),[pin,source])
                self.assertEqual(pair('DES'),[pin,anode])
                self.assertEqual(pair('NEG'),[anode,source])
                self.assertEqual(pair('Z',3,1),[anode,source])
                self.assertEqual(pair('AUX'),[drv.net(4),anode])
                for k,pn in [('DS','BAV21WS-E3-08'),('AUX','RC0805FR-073K9L'),
                             ('BLK','CC0603JRNPO9BN331'),('DES','RC0603FR-071KL')]:
                    self.assertEqual(item(k).mpn,pn)
                    self.assertFalse(item(k).dnp)

    def test_guard_clocks(self):
        c=circuit()
        for name in 'AB':
            check=c.parts['PERMIT'+name+'.CHECK']
            self.assertEqual(check.net(3),name+'_TEST_RC')
            self.assertEqual(check.net(11),name+'_PUSH')
            self.assertEqual(c.parts['PERMIT'+name+'.RUN'].net(3),name+'_ARM_RC')

    def test_module(self):
        import module
        c=circuit()
        self.assertTrue(all(len(r)>1 for r in c.nets().values()))
        assignments=module.assignment()
        self.assertEqual(len(assignments),64)
        self.assertEqual(assignments['J1',51],'CLK50')
        self.assertEqual(module.io['J1',51][0],'C11')
        self.assertEqual([assignments['J1',i] for i in (33,35,37,39,41,43,47,49,51)],
                         ['MDC_SRC','RX_D1','RX_D0','CRS_DV','RX_ER','TX_D0_SRC',
                          'TX_D1_SRC','TX_EN_SRC','CLK50'])
        for n in (3,5,13,15,17):
            self.assertIsNone(c.parts['SOM.J2'].net(n))
        for n,name in [(21,'TCK'),(23,'TMS'),(25,'TDO'),(27,'TDI')]:
            self.assertEqual(c.parts['SOM.J2'].net(n),'JTAG_'+name)
        for sock,pin in assignments:
            port=assignments[sock,pin]
            phys=c.parts['SOM.'+sock].net(pin)
            if port in module.safe:
                self.assertEqual(phys,'MOD_'+port)
                self.assertEqual(c.parts['IO.DN'+port].net(2),G)
            elif port in module.sense:
                self.assertEqual(phys,'READ_'+port)
                self.assertEqual(c.parts['IO.'+port].net(1),port)
            elif port in module.commands:
                self.assertEqual(phys,port+'_SRC')
                self.assertEqual(c.parts['IO.'+port].net(2),port)
            else:
                self.assertEqual(phys,port)

    def test_encoder_clock_order(self):
        c=circuit()
        tx=c.parts['SENS.TX']
        for key,order in [('AJ',(1,2,3)),('AM',(7,6,5)),('BJ',(9,10,11)),('BM',(15,14,13))]:
            axis,kind=key
            self.assertEqual(tx.net(order[0]),axis+'_SSI')
            for leg,pin in zip('PN',order[1:]):
                r=c.parts['SENS.R'+key+leg]
                self.assertEqual(tx.net(pin),r.net(1))
                self.assertEqual(r.net(2),axis+'_'+kind+'_CK'+leg)
                con=c.parts['SENS'+axis+'.'+('OUTPUT' if kind=='J' else 'ROTOR')]
                self.assertEqual(r.net(2),con.net((3 if kind=='J' else 9)+(leg=='N')))

    def test_scan(self):
        import module
        c=circuit()
        full=[]
        prev=G
        for j in range(5):
            reg=c.parts['SCAN.SR'+str(j)]
            self.assertEqual(reg.net(10),prev)
            self.assertEqual(reg.net(1),'SCAN_LOAD')
            self.assertEqual(reg.net(2),'SCAN_CLK')
            full+=[reg.net(p) for p in (11,12,13,14,3,4,5,6)]
            prev=reg.net(9)
        self.assertEqual(full,[s for group in module.scan for s in group])
        self.assertEqual(len(set(full)),40)
        self.assertEqual(prev,c.parts['IO.SER'].net(1))

    def test_dry_contact_order(self):
        c=circuit()
        for name in 'AB':
            stem='PERMIT'+name+'.'
            port=c.parts[stem+'PORT']
            for j,tag in enumerate(['STOP','EXTERNAL','HELD','KEY']):
                es=c.parts[stem+'ES'+str(1+j//2)]
                self.assertEqual(es.net(2),G)
                for i,pin in enumerate([(1,3),(6,4)][j%2]):
                    self.assertEqual(es.net(pin),port.net(1+j*2+i))
                    self.assertEqual(es.net(pin),name+'_'+tag+['_SRC','_RET'][i])
                    self.assertEqual(es.net(pin),c.parts[stem+['OUT','IN'][i]+tag].net(2-i))

    def test_support_order(self):
        c=circuit()
        for j,(net,n) in enumerate(zip(['A_REL_OUT','B_REL_OUT','EXT_GRANT','EXT_OK'],[1,3,6,4])):
            self.assertEqual(c.parts['HOLD.PORT'].net(2*j+1),net)
            self.assertEqual(c.parts['HOLD.PORT'].net(2*j+2),G)
            self.assertEqual(c.parts['HOLD.ES'].net(n),net)
            self.assertEqual(c.parts['HOLD.R'+str(j)].net(2),net)
            self.assertEqual(c.parts['HOLD.PD'+str(j)].net(1),net)


if __name__=='__main__':
    unittest.main()
