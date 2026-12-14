"""Negative regression controls for the independent tool adapters."""
import io
import struct
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import base64

import case_xyce as xy
import evidence as core
import nix_runtime as nix
from provenance import sha,save


class Comparisons(unittest.TestCase):
    def refinement(self):
        import xyce_refine as x
        rows={}
        for target in x.TARGETS:
            for step in x.STEPS:
                r=dict(above_ns=0.,peak_V=99.,channel_uJ=64.)
                for t in 'HL':
                    r.update({t+k:v for k,v in dict(min_V=-.20,max_V=6.,reverse_V=100.,
                                  DS_mA=200.,terminal_mA=400.,NEG_mA=1.,forward_nC=7.,back_nC=1.,
                                  charge=dict(longest_ps=float(step))).items()})
                rows[x.name(target,step)]=dict(max_ps=step,bias=1.,ng_atol_A=target[-2],
                                              ng_vtol_V=target[-1],ngspice=r,xyce=r.copy())
        return dict(name=x.STUDY,rows=rows,**x.outcome(rows))

    def test_charge_refinement_catches_lost_runs_and_false_agreement(self):
        import xyce_refine as x
        case=self.refinement()
        rec=dict(cases=[case])
        rows=case['rows']
        self.assertEqual(case['status'],'pass')
        x.validate(rec)
        key=x.name(x.TARGETS[-1],x.STEPS[-1])
        r=rows[key]
        r['ngspice'].update(Hforward_nC=7.5,Hback_nC=1.5)
        with self.assertRaisesRegex(ValueError,'grid result'):
            x.validate(rec)
        self.assertEqual(x.outcome(rows)['status'],'disagreement')
        r['xyce']=None
        with self.assertRaisesRegex(ValueError,'Unexplained'):
            x.outcome(rows)
        r['xyce_failure']='truncated'
        self.assertEqual(x.outcome(rows)['status'],'failed execution')
        r['ngspice']['Hcharge']['longest_ps']=26.
        with self.assertRaisesRegex(ValueError,'exceeded'):
            x.outcome(rows)
        del rows[key]
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            x.outcome(rows)

    def test_linear_reversal_charge(self):
        from xyce_refine import integrated
        import numpy as np
        d=integrated(np.array([0.,1.e-9,2.e-9]),np.array([-1.,1.,-1.]))
        self.assertEqual(d['reversals'],2)
        self.assertAlmostEqual(d['rectified_nC'],1.)
        self.assertAlmostEqual(d['signed_nC'],0.)
        self.assertAlmostEqual(d['overcount_nC'],.5)

    def test_full_detector_sweep(self):
        from xyce_joint import case_keys,limits
        keys=list(case_keys())
        self.assertEqual(len(keys),32)
        self.assertEqual(len(set(keys)),32)
        self.assertEqual(sum(i[2]==12 for i in keys),10)
        self.assertEqual(sum(i[0].endswith('_full') for i in keys),2)
        baseline=dict(above_ns=49.99,peak_V=160.)
        for t in 'HL':
            baseline.update({t+k:v for k,v in dict(min_V=-.30,max_V=15.,reverse_V=200.,
                                                    DS_mA=625.,terminal_mA=625.,NEG_mA=300.).items()})
        self.assertEqual(limits(baseline,1.),[])
        bad=dict(baseline,above_ns=50.,Lmin_V=-.301,HDS_mA=625.1,peak_V=160.1)
        self.assertCountEqual(limits(bad,1.),['filter','L negative','H DS_mA','switching'])

        self.assertEqual(limits(dict(baseline,Lterminal_mA=640.),1.),['L terminal_mA'])

    def test_missing_case_cannot_pass(self):
        from xyce_joint import case_keys,MODELS
        cases=[]
        for model,study,leads in MODELS:
            rows={f'{model}_{a}_{b}_{c}':dict(ngspice={}) for a,b,c in case_keys()}
            cases.extend([dict(name=study,status='pass',rows=rows,missing=[],different=[]),
                          dict(name=leads,status='pass',flags=[])])
        cases.append(dict(name='Capacitance placement',status='pass',flags=[],difference=list(range(32))))
        cases.append(self.refinement())
        record=dict(cases=cases)
        xy.validate_matrix(record)
        k=next(iter(rows))
        rows[k]['ngspice']=None
        with self.assertRaisesRegex(ValueError,'Missing detector'):
            xy.validate_matrix(record)
        cases[2].update(missing=[k],status='failed execution')
        xy.validate_matrix(record)
        del rows[k]
        with self.assertRaisesRegex(ValueError,'Incomplete detector'):
            xy.validate_matrix(record)

    def test_unsafe_voltage_disagreement(self):
        a=dict(upperV=200.5,lowerV=60.,turnOnV=200.5,turnOffV=60.,on10_ns=410.,off90_ns=45.,
               idleGateV=2.,peakIdleA=0.,peakChannelA=70.,activeEdge_uJ=64.)
        self.assertEqual(xy.edge_errors(a,a),[])
        self.assertIn('voltage classification',xy.edge_errors(a,dict(a,upperV=199.8)))
        for key in a:
            self.assertIn(key,xy.edge_errors(a,dict(a,**{key:3.+2.*a[key]})))

    def test_transit_hidden_and_capacitor_loop(self):
        text="""Control
.model d1 D(is=1e-10 tt=22n)
.model d2 D(is=1e-10 tt=22n cjo=2p)
Cfirst a 0 1p ic=0.0
Csecond a d 3p ic=-10
Vdc d 0 10
Bcontrol test 0 V=v(a)
.options method=gear
.tran .1n 1n 0 .1n
.control
"""
        deck=xy.translate(text,['v(a)'],1.e-5,1.e-8)
        self.assertEqual(deck.count('cjo='),2)
        self.assertEqual(deck.count('cjo=1e-21'),1)
        self.assertIn('cjo=2p',deck)
        self.assertIn('V={v(a)}',deck)
        self.assertNotIn(' ic=',deck)
        self.assertRaises(ValueError,xy.translate,text.replace('0 .1n','0 .1n uic'),['v(a)'],1.e-5,1.e-8)

    def test_partial_solver_result(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            path=folder/'xyce.cir.csv'
            path.write_text('TIME,V(A)\n0,0\n1e-7,2\n')
            self.assertRaises(ValueError,xy.load_csv,folder,['v(a)'],1.e-6)
            self.assertRaises(ValueError,xy.load_csv,folder,['v(b)'],1.e-7)
            path.write_text('TIME,V(A)\n0,0\n1e-7,nan\n')
            self.assertRaises(ValueError,xy.load_csv,folder,['v(a)'],1.e-7)

    def test_wrong_zip_retired(self):
        with tempfile.TemporaryDirectory() as d,patch.object(core,'RESULTS',Path(d)):
            p=Path(d)/'out.zip'
            p.write_bytes(b'sealed')
            row=dict(key='fab',archive_sha256=sha(p),board_sha256=sha(core.PCB),
                     tool=core.TOOLS['fab'],cases=[dict(status='unsupported')],status='unsupported')
            save(Path(d)/'fab.json',{**row,'record_sha256':core.fingerprint(row)})
            self.assertEqual(core.latest('fab',p)['status'],'unsupported')
            p.write_bytes(b'another package')
            self.assertEqual(core.latest('fab',p)['status'],'skipped')


class Integrity(unittest.TestCase):
    def test_wrong_signature(self):
        meta=dict(StorePath=nix.PREFIX+nix.XYCE,NarHash='sha256:'+'0'*52,NarSize='6',
                  References='',Sig='cache.nixos.org-1:'+base64.b64encode(bytes(64)).decode())
        self.assertRaisesRegex(ValueError,'signature mismatch',nix.verify_signature,meta)

    def test_nar_link(self):
        def pack(s):
            return struct.pack('<Q',len(s))+s.encode()+bytes(-len(s)%8)
        raw=b''.join(map(pack,['nix-archive-1','(','type','symlink','target','/etc/passwd',')']))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertRaisesRegex(ValueError,'Foreign target',nix.parse_archive,
                                   io.BytesIO(raw),Path(tmp)/'root')

    def test_tree_manifest_detects_executable_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            x=root/'tool'
            x.write_text('input')
            x.chmod(0o644)
            h=nix.nar_hash(root)
            x.chmod(0o755)
            self.assertNotEqual(h,nix.nar_hash(root))
            x.chmod(0o644)
            self.assertEqual(h,nix.nar_hash(root))
            x.write_text('other')
            self.assertNotEqual(h,nix.nar_hash(root))


if __name__=='__main__':
    unittest.main()
