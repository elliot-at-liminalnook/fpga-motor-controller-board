"""Require every order, site, purpose and machine-readable claim to reconcile."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import unittest
from unittest.mock import patch

from audit_scope import SCOPES,checked,voltage
from inventory import write
from part_evidence import (Evidence,PROBLEM,VERIFIED,MISSING,LIVE,combine,rows,
                           pin_review,terminal_expectations,verify_sha,socket_label)
from report import check_output,summarize,readback,compare_sources
from report_inputs import verify_groups,collect,placement,fab_record,verify_spectrum,verify_mix,verify_socket


class EvidenceCopies(unittest.TestCase):
    def test_agreeing_solvers_can_still_predict_shutdown(self):
        from pickup_review import unresolved
        ok=dict(status='agreement')
        self.assertFalse(unresolved(ok,ok,3.,2.,1.))
        for check in ((-.05,2.,1.),(3.,-.1,-.2),(3.,.0001,-.001)):
            self.assertTrue(unresolved(ok,ok,*check))
        self.assertTrue(unresolved(ok,dict(status='disagreement'),3.,2.,1.))

    def test_same_drive_and_step_in_capacitor_comparison(self):
        from application_review import unique_entries,paired_gate_trials
        events=unique_entries(rows(LIVE/'site-events.csv'),('leg','mesh','event'))
        legs=['AU','AV','AW','BU','BV','BW']
        self.assertEqual(paired_gate_trials(events,legs)[:3],
                         ('104.22–104.42','200.34–200.57','200.42–200.65'))
        self.assertAlmostEqual(paired_gate_trials(events,legs)[3],1.598,places=3)
        key='BV','fine','p_loose_drive_absent_step'
        for field,value in [('bus_V','50.4'),('drive','1.0'),('phase_A','60.'),('bias','1.'),
                            ('step_ns','0.125'),('omitted',''),('relative','5e-5')]:
            with self.subTest(field):
                changed={**events,key:{**events[key],field:value}}
                with self.assertRaises(ValueError):
                    paired_gate_trials(changed,legs)

    def test_reject_same_step_as_convergence(self):
        from application_review import check_resolution,unique_entries
        events=unique_entries(rows(LIVE/'site-events.csv'),('leg','mesh','event'))
        tested=[v for v in rows(LIVE/'site-comparisons.csv') if v['test']=='resolution']
        self.assertEqual(len(tested),72)
        for row in tested:
            check_resolution(row,events)
        r=next(v for v in tested if v['numerical_agreement']=='True')
        key=r['leg'],'fine',r['second']
        control={**events,key:dict(events[key],step_ns=r['first_step_ns'])}
        same=dict(r,second_step_ns=r['first_step_ns'])
        with self.assertRaisesRegex(ValueError,'refinement result'):
            check_resolution(same,control)
        self.assertFalse(check_resolution(dict(same,numerical_agreement='False'),control))
        with self.assertRaisesRegex(ValueError,'solved pulse'):
            check_resolution(same,events)

    def test_reject_rehashed_evidence_and_wrong_counts(self):
        from inventory import digest
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'test.csv'
            src.write_text('kW\n1.2\n')
            sample={'switches':[{}]}
            entries=dict.fromkeys(('summary.json','fabrication.json','SUMMARY.md','index.html','switches.csv'),'x')
            key='evidence/test.csv'
            entries[key]=digest(src)
            expected=dict(records={'switches':1},files=entries)
            compare_sources(expected,sample,[src])
            for changed in [dict(expected,records={'switches':0}),
                            dict(expected,files=dict(entries,unexpected='z')),
                            dict(expected,files={**entries,key:'0'*64})]:
                with self.assertRaises(ValueError):
                    compare_sources(changed,sample,[src])
            with self.assertRaisesRegex(ValueError,'Duplicate'):
                compare_sources(expected,sample,[src,src])
            src.write_text('kW\n1.3\n')
            with self.assertRaisesRegex(ValueError,'differs'):
                compare_sources(expected,sample,[src])


class Qualification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e=collect(Evidence(),None)
        cls.t=summarize(cls.e)
        cls.raw=rows(LIVE/'observed-pins.csv')
        cls.expected=terminal_expectations(LIVE)

    def bad(self,k,i,**fields):
        edited={**self.t,k:list(self.t[k])}
        edited[k][i]={**edited[k][i],**fields}
        with self.assertRaises(ValueError):
            check_output(edited,self.e)

    def test_frame_only_hotspots_stay_visible(self):
        all_rows=self.e.thermal
        for ref in ('J2502','Q102','Q202','Q502','Q602'):
            q=all_rows[ref]
            self.assertTrue(q['frame_above_screen'])
            self.assertFalse(q['sink_above_screen'])
            self.assertEqual(self.e.notes[ref]['temperature']['status'],PROBLEM)
        self.assertIn('free-air',self.e.notes['U2401']['temperature']['evidence'])
        self.assertIsNone(all_rows['U2401']['frame_above_screen'])
        idx=next(i for i,v in enumerate(self.t['thermal']) if v['ref']=='J2502')
        self.bad('thermal',idx,frame_above_screen=False)
        self.bad('thermal',idx,frame_mean_C=70.)

    def test_signed_temperature_pickup(self):
        from pickup_review import AFFECTED,DIR,compare
        for ref in AFFECTED:
            self.assertIn('U1401 pin 6',self.e.notes[ref]['model']['evidence'])
            self.assertEqual(self.e.notes[ref]['model']['status'],PROBLEM)
        a=rows(DIR/'cold-edges.csv')
        b=rows(DIR/'modes.csv')
        compare(a,b)
        with self.assertRaisesRegex(ValueError,'refinement'):
            compare(a,b[1:])
        swapped=[dict(v,minimum_margin_mV=float(v['cold_mV'])+float(v['max_positive_mV'])) for v in a]
        with self.assertRaisesRegex(ValueError,'signed'):
            compare(swapped,b)

    def test_reel_and_pocket_review(self):
        from audit_scope import carrier
        records=self.e.notes
        self.assertEqual(sum(d['packing']['status']==PROBLEM for d in records.values()),39)
        self.assertEqual(records['U2103']['packing']['status'],MISSING)
        self.assertIn('11,200',records['L801']['packing']['evidence'])
        self.assertIn('seated section',records['D102']['packing']['evidence'])
        self.assertIn('pitch',records['U1001']['packing']['evidence'])
        order='CC1210KKX7R8BB226'
        ref=next(r for r,t in self.e.parts.items() if t['mpn']==order)
        self.assertEqual(records[ref]['packing']['status'],PROBLEM)
        with patch.dict(self.e.packing[order],quantity_conflict='False'):
            self.assertRaisesRegex(ValueError,'Inconsistent reel',carrier,self.e,ref)

    def test_draft_never_passes_archive(self):
        self.assertTrue(check_output(self.t,self.e))
        self.assertEqual(self.e.fab['status'],'skipped')
        self.assertTrue(all(r['placement']==MISSING and not r['complete'] for r in self.t['parts']))
        self.assertEqual(len(self.t['checks']),len(self.e.parts)*len(SCOPES))
        for ref in ['U104','U204','U304','U404','U504','U604','U902','J2502']:
            self.assertEqual(self.e.notes[ref]['fault']['status'],PROBLEM)
        self.assertEqual(self.e.notes['Q301']['temperature']['status'],PROBLEM)
        self.assertEqual(self.e.notes['C2412']['service']['status'],MISSING)
        self.assertEqual(self.e.pins['J2401'][-1]['ref'],'J2401')
        self.assertEqual([q['pads'] for q in self.e.pins['J2401'] if q['pin']=='SH'],[2])
        self.assertEqual(combine([VERIFIED,MISSING,PROBLEM]),PROBLEM)
        with self.assertRaises(ValueError):
            combine(['pass'])

    def test_shunt_coverage(self):
        from report_inputs import verify_shunts
        data=rows(LIVE/'shunt-gain.csv')
        windows=rows(LIVE/'phase-limits.csv')
        def require_failure(a,b):
            with self.assertRaises(ValueError):
                verify_shunts(SimpleNamespace(folder=LIVE,parts=self.e.parts),a,b)
        require_failure(data[1:],windows)
        require_failure(data,windows[1:])
        require_failure([dict(data[0],apparent_at_60_A=0.),*data[1:]],windows)
        require_failure(data,[dict(windows[0],REF='R1001'),*windows[1:]])
        self.assertEqual(len(self.e.phase),30)
        self.assertEqual(self.e.notes['R101']['fault']['status'],PROBLEM)
        self.assertIn('mW',self.e.notes['R1001']['temperature']['evidence'])

    def test_cross_check_ac_current(self):
        items=self.e.spectrum
        draft=SimpleNamespace(spectrum=deepcopy(items),parts=self.e.parts,bank=self.e.bank)
        verify_spectrum(draft,set(items))
        self.assertIn('4.363 A',self.e.notes['C1101']['temperature']['evidence'])
        for key,val in [('port','D2.CL'),('ac_A','0'),('below10k_A','1e6'),('ac_above_100k_point','absent')]:
            with self.subTest(key):
                draft.spectrum['C1101'][0]={**items['C1101'][0],key:val}
                with self.assertRaises(ValueError):
                    verify_spectrum(draft,set(items))

    def test_socket_restrictions_and_missing_power_case(self):
        data=[rows(LIVE/(name+'.csv')) for name in ['socket-pattern','socket-power','socket-maxima','socket-pins']]
        e=SimpleNamespace(board=self.e.board,folder=LIVE,shapes={'J2501':{},'J2502':{}})
        verify_socket(e,*data)
        for ref in e.shapes:
            strips=e.shapes[ref]['restricted']
            self.assertEqual(len(strips),60)
            self.assertEqual({q[0] for q in strips},{r['pin'] for r in data[0] if r['ref']==ref})
            self.assertEqual(min(q[-1] for q in strips),round(e.sockets[ref]['min_um'],2))
        self.assertAlmostEqual(e.sockets['J2501']['min_um'],33.14,places=2)
        for r in ['J2501','J2502']:
            self.assertEqual(self.e.notes[r]['clearance']['status'],PROBLEM)
        for bad in ([{**data[0][0],'conflict':'True'},*data[0][1:]],
                    [{**data[0][0],'clearance_mm':'0'},*data[0][1:]],data[0][1:]):
            with self.assertRaises(ValueError):
                verify_socket(e,bad,*data[1:])
        with self.assertRaises(ValueError):
            verify_socket(e,data[0],data[1][:-1],*data[2:])

    def test_relocated_capacitor_is_not_an_extra_part(self):
        data=rows(LIVE/'bank-mix-sites.csv')
        e=SimpleNamespace(parts=self.e.parts)
        verify_mix(e,set(self.e.bank),data)
        self.assertEqual(len(e.mix),16)
        self.assertEqual(len(e.mix['C1001']),128)
        for bad in [data[1:],[{**data[0],'changed_port':'fake'},*data[1:]]]:
            with self.assertRaises(ValueError):
                verify_mix(e,set(self.e.bank),bad)

    def test_incomplete_records(self):
        for table in self.t:
            with self.subTest(table=table),self.assertRaises(ValueError):
                check_output({**self.t,table:self.t[table][1:]},self.e)
        self.bad('checks',0,source_ids='')
        self.bad('positions',2,degrees=720.)
        self.bad('pins',1,actual_net='fictitious')
        self.bad('sources',0,sha256='0'*64)
        self.bad('pads',1,local_w_mm=11.1)
        self.bad('pads',1,layers='F.Mask')
        self.bad('parts',0,complete=True)
        self.bad('thermal',0,sink_mean_C=0.)
        self.bad('uses',3,role='changed')
        self.bad('coverage',0,**{'positions partial':-1})

    def test_stale_pin_data(self):
        i=next(i for i,row in enumerate(self.raw) if (row['ref'],row['pin'])==('U104','1'))
        for change in [dict(net='X'),dict(mpn='TLV76050'),dict(physical_pad_count='2'),dict(intentional_open='True')]:
            observed=list(self.raw)
            observed[i]={**observed[i],**change}
            with self.assertRaises(ValueError):
                pin_review(self.e.board,observed,self.expected,self.e.counts)

    def test_wrong_connections_visible_even_when_source_and_board_agree(self):
        # Permute input and output on both copies. Independent roles and nets
        # must still catch it even when PCB and symbol exactly match.
        board=dict(self.e.board)
        part=deepcopy(board['U104'])
        board['U104']=part
        observed=list(self.raw)
        for pin,net in [('1','AU_VAUX'),('2','AU_V5ISO')]:
            next(q for q in part['pads'] if q['pin']==pin)['net']=net
            i=next(i for i,row in enumerate(self.raw) if (row['ref'],row['pin'])==('U104',pin))
            observed[i]={**observed[i],'net':net}
        pins=pin_review(board,observed,self.expected,self.e.counts)
        self.assertEqual(sum(r['status']==PROBLEM for r in pins['U104']),2)
        with patch.object(self.e,'pins',pins):
            for k in ('pins','polarity'):
                self.assertEqual(checked(self.e,'U104')[k]['status'],PROBLEM)

    def test_socket_mapping(self):
        assigned=dict(schematic_alias='IO',ball='B2',bank='5',direction='no_connect')
        self.assertEqual(socket_label(assigned),'B2_B5_RSV')
        self.assertEqual(socket_label({**assigned,'direction':'input','schematic_alias':'TMS'}),'B2_B5_TMS')
        self.assertEqual(socket_label({**assigned,'ball':'','schematic_alias':'VCC_5V'}),'VDD_5V0')
        self.assertEqual(socket_label({**assigned,'ball':'','schematic_alias':'M0_D0P'}),'MIPI_D0_P')

    def test_position(self):
        ref='Q301'
        p,row=self.e.parts[ref],self.e.placed[ref]
        placement(ref,p,{**row,'Rot':str(p['deg']+360)})
        for changed in [dict(Rot=0),dict(Side='bottom'),dict(Val='other'),dict(PosY=str(p['y'])),
                        dict(PosX=p['x']+.01),dict(Package='TOLL')]:
            with self.assertRaises(ValueError):
                placement(ref,p,{**row,**changed})

    def test_order_and_omission(self):
        parts={'R2304':self.e.parts['R2304']}
        p=parts['R2304']
        g=dict(References='R2304',Manufacturer=p['maker'],Manufacturer_PN=p['mpn'],Value=p['value'],
               Footprint=p['footprint'],Quantity='1',Fit='DNP')
        verify_groups([g],parts)
        for changed in [dict(Quantity=2),dict(Fit='Fit'),dict(Manufacturer_PN=p['mpn'][:-1]),
                        dict(References='R2305'),dict(Value='1'),dict(Manufacturer='unspecified')]:
            with self.assertRaises(ValueError):
                verify_groups([{**g,**changed}],parts)
        with self.assertRaises(ValueError):
            verify_groups([g,g],parts)

    def test_supply_recomputed(self):
        p=self.e.rails['U901'][0]
        self.assertEqual(voltage(self.e,'U901')[0],VERIFIED)
        for case in [dict(normal_max_V='50'),dict(normal_min_V='1'),dict(contact_margin_mV='-1'),
                     dict(normal_inside='False')]:
            with patch.dict(p,case):
                self.assertEqual(voltage(self.e,'U901')[0],PROBLEM)

    def test_wrong_archive_and_source(self):
        with tempfile.TemporaryDirectory() as folder:
            folder=Path(folder)
            a=folder/'a.zip'
            a.write_bytes(b'changed archive')
            with self.assertRaises(ValueError):
                verify_sha(a,'0'*64)
            write(folder/'manifest.json',dict(board_sha256=self.e.rev,archive_sha256='0'*64))
            with self.assertRaisesRegex(ValueError,'Wrong ZIP'):
                readback(folder,a)
            a.write_bytes(b'dummy file')
            for status in ['skipped','unsupported','failed execution','disagreement']:
                with patch.dict(sys.modules,{'evidence':SimpleNamespace(latest=lambda *a:dict(status=status,cases=[]))}):
                    self.assertEqual(fab_record(self.e,a)['status'],status)


if __name__=='__main__':
    unittest.main()
