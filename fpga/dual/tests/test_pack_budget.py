#!/usr/bin/env python3
"""Exercise full carrier counts on the shared pack allowance."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sim/14_closed_loop"))
import rig

HARNESS=r"""
#include "Vpack_budget.h"
#include <cstdio>
int main() {
    Vpack_budget t;
    t.rst=1;t.tick=1;t.active=0;t.current0=t.current1=0;
    long ticks=0;
    auto wait=[&](int n){
        for(int i=0;i<n;i++){t.clk=0;t.eval();t.clk=1;t.eval();ticks+=t.tick;}
    };
    #define check(c) if(!(c)){printf("FAIL tick %ld status %04x allowance %d: %s\n",ticks,t.report,t.allowance,#c);return 1;}
    wait(1); t.rst=0; t.active=1;
    wait(1159999);check(t.allowance==5957);
    t.active=3;t.current0=3000;t.current1=2960;
    wait(200);check(t.allowance==2978);
    t.current0=0;wait(1);check(t.allowance==5957);
    t.current0=2997;wait(50000);check((t.report>>14)==1);
    t.current0=2998;wait(1);check((t.report>>14)==2);
    t.tick=0;wait(1000);t.tick=1;
    t.active=0;wait(37998);t.active=2;wait(1);check(t.allowance==11914);
    wait(1);check(t.allowance==5957);
    printf("PASS pulse count, threshold, held demand, idle and handoff between channels\n");
    t.current0=32767;t.current1=0;wait(1160001);check(t.allowance==11914);
    t.active=3;t.current0=32767;t.current1=32767;wait(1);check((t.report>>14)==2);
    t.rst=1;wait(1);check(t.allowance==2978);
    t.rst=0;t.current0=0;t.current1=32768;wait(1160001);check((t.report>>14)==1);
    t.current0=6000;wait(1);check((t.report>>14)==2);
    printf("PASS reset, inactive estimate, unsigned sum, no credit for opposite motor\n");
}
"""
def main():
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "proof.cpp"
        src.write_text(HARNESS)
        p = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", "1",
                                  "--top-module", "pack_budget", "-Wno-fatal", "--Mdir", d,
                                  str(ROOT/"fpga/dual/rtl/dual_top.v"), str(src)],
                           env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        subprocess.run([str(Path(d)/"Vpack_budget")], check=True)


if __name__=="__main__":
    main()
