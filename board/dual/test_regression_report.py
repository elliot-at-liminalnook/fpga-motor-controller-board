"""Verify reporting of an interrupted, partial or corrupted regression."""
import json
import tempfile
import unittest
from pathlib import Path
from regression_report import digest, report


class Record(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = base = Path(tmp.name)
        (base/'Makefile').write_text('fixture')
        (base/'make.rc').write_text('0')
        (base/'make.txt').write_text('All checks passed.\n')
        self.rows = []
        rev = 'a'*40
        commands = []
        for i in (1, 2):
            name = f't{i}.py'
            commands.append(['python3', name])
            (base/name).touch()
            log = base/f'{i:03d}-{name}.txt'
            log.write_text(f'{rev} time make check python3 {name}\n')
            self.rows.append(dict(log=log.name, test=name, kind='make check',
                                  rc=0, seconds=1., sha256=digest(log)))
        (base/'plan.json').write_text(json.dumps(dict(commands=commands,
             revision=rev, makefile_sha256=digest(base/'Makefile'))))

    def run_report(self):
        (self.base/'results.jsonl').write_text('\n'.join(map(json.dumps,self.rows)))
        return report(self.base, self.base)

    def test_complete(self):
        self.assertIn('make check passed',self.run_report())
        (self.base/'make.txt').write_text('interrupted')
        self.assertRaises(ValueError,self.run_report)

    def test_integrity(self):
        (self.base/self.rows[0]['log']).write_text('changed')
        self.assertRaises(ValueError,self.run_report)

    def test_incomplete(self):
        self.rows.pop()
        self.assertRaises(ValueError,self.run_report)

    def test_independent(self):
        self.rows[0]['rc'] = 2
        last = self.rows[1]
        log = self.base/last['log']
        log.write_text(log.read_text().replace('make check','independent'))
        last.update(sha256=digest(log), kind='independent')
        self.assertRaises(ValueError,self.run_report)
        (self.base/'make.rc').write_text('2')
        self.assertIn('independent command count 1',self.run_report())
        self.assertNotIn('make check passed',self.run_report())


if __name__ == '__main__':
    unittest.main()
