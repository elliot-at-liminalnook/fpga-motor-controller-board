"""Break the local review copy while preserving its own internally valid checksums."""
from copy import deepcopy
from pathlib import Path
import io
import zipfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import checkpoint as c
import read_sealed


class Review(unittest.TestCase):
    def setUp(self):
        tree=TemporaryDirectory()
        self.addCleanup(tree.cleanup)
        self.root=Path(tree.name)
        self.work=self.root/'contents'
        self.work.mkdir()

    def test_reject_changed_inner_zip_after_resealing(self):
        sample=self.work/'inner.zip'
        sample.write_bytes(b'original review')
        for i in range(2):
            c.cam.zip_tree(self.work,self.root/f'{i}.zip')
            (self.work/c.cam.LIST).unlink()
        self.assertEqual(c.cam.sha(self.root/'0.zip'),c.cam.sha(self.root/'1.zip'))
        self.assertEqual(c.compare(self.root/'0.zip',self.work,self.root/'read'),1)
        sample.write_bytes(b'other review')
        c.cam.zip_tree(self.work,self.root/'2.zip')
        sample.write_bytes(b'original review')
        with self.assertRaisesRegex(ValueError,'differs'):
            c.compare(self.root/'2.zip',self.work,self.root/'forged')

    def test_read_sealed_requires_its_entire_list(self):
        def pack(entries):
            data=io.BytesIO()
            with zipfile.ZipFile(data,'w') as z:
                for key,blob in entries.items():
                    z.writestr(key,blob)
            return data.getvalue()
        expected={'readme':b'local'}
        sealed={**expected,'SHA256SUMS':read_sealed.digest(expected['readme'])+'  readme\n'}
        self.assertEqual(read_sealed.tree(pack(sealed)),expected)
        for bad in (expected,dict(sealed,readme=b'edited'),dict(sealed,unlisted=b'local')):
            with self.assertRaises(ValueError):
                read_sealed.tree(pack(bad))

    def test_read_sealed_compares_embedded_artwork_with_physical_tables(self):
        lead=dict(ref='U1',mpn='AA',package='P',pin=1,net='X',trial='study',model='primary',
                  common_mm2=0.,print_gap_mm=.02,exposed_gap_mm=.01)
        sh=dict(pads=[['F_Cu','1','X',1.,2.,3.,4.,0.]],holes=[[2.,1.,.8]],mask=['front'])
        data=dict(shapes={'U1':sh},positions={'U1':{}},narrow={'U1':[dict(lead,polygons=list('ABCDE'))]},
                  encounters={},summary=dict(opposing_nets=dict(candidates=[])))
        tables=dict(pads=[dict(ref='U1',layer='F_Cu',pin='1',net='X',x_mm='1',y_mm='2',w_mm='3',
                               h_mm='4',radius_mm='0'),dict(layer='B_Cu')],
                    holes=[dict(ref='U1',x_mm='2',y_mm='1',hole_mm='0.8')],
                    mask=[dict(ref='U1',layer='F_Mask',outline_mm='front'),dict(layer='B_Mask')],
                    leads=[dict(lead,artwork='A|B|C|D|E')])
        read_sealed.artwork(data,tables)
        for name,key,value in [('pads','net','Y'),('pads','w_mm','3.1'),('holes','hole_mm','1.0'),
                               ('mask','outline_mm','back'),('leads','print_gap_mm','0.0'),
                               ('leads','artwork','A|B|C|D|X')]:
            with self.subTest(name=name,key=key):
                edit=deepcopy(tables)
                edit[name][0][key]=value
                with self.assertRaises(ValueError):
                    read_sealed.artwork(data,edit)

    def test_timing_reference_retains_incomplete_calibration(self):
        examples=c.read(c.ROOT/'revb/evidence/sensor-routes.json')
        note=c.timing_reference(examples)
        self.assertIn('6 of 7',note)
        self.assertIn('7 calibrated wire segments',note)
        with self.assertRaisesRegex(ValueError,'Missing timing fixture'):
            c.timing_reference({k:v for k,v in examples.items() if k!='correction'})
        examples['correction']['H']['result']='pass'
        with self.assertRaisesRegex(ValueError,'Invalid logic timing'):
            c.timing_reference(examples)

    def test_wrong_document_changed_after_audit(self):
        src=self.root/'data.csv'
        src.write_text('name,value\nU1201,10\n')
        expected=c.cam.sha(src)
        src.write_text('name,value\nU1201,11\n')
        with self.assertRaisesRegex(ValueError,'Stale'):
            c.copy(src,self.work/'data.csv',expected)

    def test_matching_vias_use_coordinates_and_drill(self):
        a=[[1,1,.3,4.],[1,2,.25,.5]]
        b=[[1,2,.25,.6],[1,1,.3,3.8]]
        report=c.share(a,b)
        self.assertEqual(report[0]['KiPI_A'],3.8)
        self.assertAlmostEqual(report[1]['absolute_difference_A'],.1)
        for wrong in (b[:1],b+b,[b[1],[1,2,.2,.6]]):
            with self.assertRaises(ValueError):
                c.share(a,wrong)

    def test_broken_owner_links(self):
        guide=self.work/'README.md'
        guide.write_text('[Upstream](https://example.com/x) and [view](index.html)')
        with self.assertRaisesRegex(ValueError,'Broken'):
            c.links(guide)
        (self.work/'index.html').touch()
        c.links(guide)
        guide.write_text('[Wrong](../contents/../private)')
        (self.root/'private').touch()
        with self.assertRaisesRegex(ValueError,'Broken'):
            c.links(guide)

    def test_missing_comparison_and_wrong_zip(self):
        valid=[dict(key=k,tool=v,cases=[dict(status='pass')],finished='t',inputs={'name':'hash'},
                    status='pass',archive_sha256='zip',board_sha256='pcb')
               for k,v in c.evidence.TOOLS.items()]
        valid[-1].update(cases=[dict(status='failed execution')],status='failed execution')
        self.assertEqual(c.review_records(valid,'pcb','zip')['failed execution'],1)
        with self.assertRaisesRegex(ValueError,'archive'):
            c.review_records(valid,'pcb','other')
        with self.assertRaisesRegex(ValueError,'Missing'):
            c.review_records(valid[:-1],'pcb','zip')
        with self.assertRaisesRegex(ValueError,'invalid'):
            c.review_records(valid,'other','zip')
        valid[0].update(finished=None)
        with self.assertRaisesRegex(ValueError,'incomplete'):
            c.review_records(valid,'pcb','zip')

    def test_unsolved_detector_is_blank_not_zero(self):
        def result(model):
            trials={str(i):dict(xyce={'peak_V':77},ngspice={'peak_V':77},lead_nH=4.)
                     for i in range(32)}
            trials['3']['ngspice']=None
            trials['4'].update(ngspice={'peak_V':99},errors=['peak_V'])
            return dict(name=model,rows=trials,missing=['3'],different=['4'])
        cases=[result(k) for k in ('Two-way detector loading','Diode junction loading')]
        with patch.object(c,'OUT',self.root):
            self.assertIn('skipped',c.solver_evidence(self.work,'pcb',{'cases':cases}))
            data=c.items(self.work/'solver-pairs.csv')
            self.assertEqual(len(data),64)
            self.assertEqual(data[3]['ngspice_peak_V'],'')
            self.assertEqual(data[3]['comparison_status'],'failed execution')
            self.assertEqual(data[36]['comparison_status'],'disagreement')
            cases[0]['different']=[]
            with self.assertRaisesRegex(ValueError,'Inconsistent'):
                c.solver_evidence(self.work,'pcb',{'cases':cases})

    def test_detector_missing_is_explicit(self):
        labels=['joint_p_study_'+str(i) for i in range(32)]
        data=[{'pulse':'p','case':'study','lead_nH':str(i),'peak_V':'70.5'} for i in range(20)]
        joint=dict(rows={k:{'ngspice':{'peak_V':70.5}} for k in labels[:20]},missing=labels[20:])
        joint['rows'].update({k:{} for k in labels[20:]})
        self.assertEqual([len(x) for x in c.joint_checks(data,joint)],[20,12])
        for wrong in (data[:-1],data+[data[0]],[dict(data[0],peak_V='135.0')]+data[1:]):
            with self.assertRaises(ValueError):
                c.joint_checks(wrong,joint)
        for missing in (labels[21:],labels[19:],labels[20:]+[labels[-1]]):
            with self.assertRaises(ValueError):
                c.joint_checks(data,dict(joint,missing=missing))


if __name__=='__main__':
    unittest.main()
