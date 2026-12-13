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
