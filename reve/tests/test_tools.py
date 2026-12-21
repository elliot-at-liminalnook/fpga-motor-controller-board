"""Negative tests for the two package signatures and isolated workspace."""
import unittest
from reve.lab.toolchain import FINGERPRINT, SPECS, signature_ok, wrapper
from reve.baseline import ROOT
from revc.arm_tools import LIBRARIES


class Dependencies(unittest.TestCase):
    def test_library_identity(self):
        self.assertEqual({s.library:s.lib_digest for s in SPECS}, LIBRARIES)
        for s in SPECS:
            self.assertTrue(s.url.startswith('https://archive.archlinux.org/packages/'))

    def test_signature(self):
        line = '[GNUPG:] VALIDSIG '+FINGERPRINT+' 2026-12-11\n'
        self.assertTrue(signature_ok(line))
        for status in ('', line+line, line.replace(FINGERPRINT, '123'),
                       '[GNUPG:] GOODSIG '+FINGERPRINT,
                       line+'[GNUPG:] EXPKEYSIG 1', line+'[GNUPG:] REVKEYSIG 1'):
            self.assertFalse(signature_ok(status))

    def test_held_worktree(self):
        for path in (ROOT, ROOT/'revb', ROOT/'revc', ROOT/'revd'):
            with self.assertRaises(ValueError):
                wrapper(path, {})
