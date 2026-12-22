"""Print Revision E's own control profile for the motor of our joint, ODrive M8325s (their name: M83). SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B independent/commercial/studies/reveinjoint/plan.py          compares with plan_m83.h, or writes it when it is not there
Works in a throw-away copy of the committed files; one line that prints the bytes is added there. The method is studies/weakout/plan.py's, with their motor M83 in place of D50."""
import os, re, subprocess as sp, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; PIN = '00001f2e'; OUT = HERE.parents[1] / 'build/reveinjoint'; AFTER = '        need(ep_plan(&plan,policy,mix),"invalid profile");'
RUN = '''from reve.lab import sidecar as sc, disagree as d
c = d.c; binary, _ = sc.library(); w, _ = sc.wire.library(); tool = sc.Instrument(binary, sc.wire.connect(w)); m = 'M83'
fit = c.s.setup(tool.sensor, m, 'core', 'confirmation', 5510); spec = c.Spec(motor=m, reader='core', case='rest', n=200, command=c.DUTY[m][3]); x = c.prepare(tool.sensor, 'confirmation', 5510, spec, fit)
tool.run(x, d.t.power('G', 'confirmation', 5510), 'separate', c.request(spec), 100)'''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        sp.run(['tar', '-x', '-C', tmp], input=sp.run(['git', '-C', str(ROOT), 'archive', PIN, 'reve', 'revc', 'revb', 'tools', 'docs/rev-e'], check=True, capture_output=True).stdout, check=True)
        p = Path(tmp) / 'reve/lab/prepared_driver.hpp'; t = p.read_text(); assert t.count(AFTER) == 1
        p.write_text(t.replace(AFTER, AFTER + '\nstd::printf("BYTES ");for(size_t z=0;z<sizeof(EPlan);z++)std::printf("%02x",((const unsigned char*)&plan)[z]);std::printf("\\n");std::fflush(stdout);\n')); (Path(tmp) / 'reve/out').mkdir(exist_ok=True)
        out = sp.run([sys.executable, '-B', '-c', RUN], cwd=tmp, env={**os.environ, 'PYTHONPATH': tmp}, capture_output=True, text=True); assert out.returncode == 0, out.stderr[-3000:]
    got = bytes.fromhex(re.search(r'BYTES ([0-9a-f]+)', out.stdout)[1]); f = HERE / 'plan_m83.h'
    if not f.exists():
        f.write_text(f"/* The bytes of Revision E's own control profile (EPlan) for its motor M83, the ODrive M8325s, printed from its bench at commit {PIN} by plan.py.\n   adapter.py puts this machine's believed motor values, our converter and our encoder in. */\nstatic const unsigned char PLAN[] = {{\n" + ',\n'.join(','.join(f'0x{b:02x}' for b in got[i:i + 32]) for i in range(0, len(got), 32)) + '};\n')
    have = bytes(int(x, 16) for x in re.findall(r'0x([0-9a-f]{2})', f.read_text())); print(len(got), 'bytes;', 'the same as plan_m83.h' if got == have else 'DIFFERENT from plan_m83.h'); return got == have


if __name__ == '__main__': sys.exit(not main())
