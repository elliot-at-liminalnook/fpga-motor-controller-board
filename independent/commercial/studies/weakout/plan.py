"""Print Revision E's own control profile for its motor D50 and compare it with plan_d50.h. SPDX-License-Identifier: MIT

    bin/light python3 -B studies/weakout/plan.py        from independent/commercial. Works in a throw-away copy of the committed files; one line that prints the bytes is added there.
"""
import os, re, subprocess as sp, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; PIN = 'af219cca010a524380d54a8a75b2994e36319a94'
RUN = '''from reve.lab import sidecar as sc, disagree as d
c = d.c; binary, _ = sc.library(); w, _ = sc.wire.library(); tool = sc.Instrument(binary, sc.wire.connect(w)); m = 'D50'
fit = c.s.setup(tool.sensor, m, 'core', 'confirmation', 5510); spec = c.Spec(motor=m, reader='core', case='rest', n=200, command=c.DUTY[m][3]); x = c.prepare(tool.sensor, 'confirmation', 5510, spec, fit)
tool.run(x, d.t.power('G', 'confirmation', 5510), 'separate', c.request(spec), 100)'''

AFTER = '        need(ep_plan(&plan,policy,mix),"invalid profile");'


def main(after):
    """`after`: the line of prepared_driver.hpp behind which the plan is complete"""
    with tempfile.TemporaryDirectory() as tmp:
        sp.run(['tar', '-x', '-C', tmp], input=sp.run(['git', '-C', str(ROOT), 'archive', PIN, 'reve', 'revc', 'revb', 'tools', 'docs/rev-e'], check=True, capture_output=True).stdout, check=True)
        p = Path(tmp) / 'reve/lab/prepared_driver.hpp'; t = p.read_text().splitlines(True); assert t[48].rstrip() == after, t[48]
        t.insert(49, 'std::printf("BYTES ");for(size_t z=0;z<sizeof(EPlan);z++)std::printf("%02x",((const unsigned char*)&plan)[z]);std::printf("\\n");std::fflush(stdout);\n'); p.write_text(''.join(t)); (Path(tmp) / 'reve/out').mkdir(exist_ok=True)
        out = sp.run([sys.executable, '-B', '-c', RUN], cwd=tmp, env={**os.environ, 'PYTHONPATH': tmp}, capture_output=True, text=True); assert out.returncode == 0, out.stderr[-2000:]
    got = bytes.fromhex(re.search(r'BYTES ([0-9a-f]+)', out.stdout)[1]); have = bytes(int(x, 16) for x in re.findall(r'0x([0-9a-f]{2})', (HERE / 'plan_d50.h').read_text())); print(len(got), 'bytes;', 'the same as plan_d50.h' if got == have else 'DIFFERENT from plan_d50.h'); return got == have


if __name__ == '__main__': sys.exit(not main(AFTER))
