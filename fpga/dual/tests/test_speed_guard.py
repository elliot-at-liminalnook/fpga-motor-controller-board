#!/usr/bin/env python3
"""Electrical and mechanical guard thresholds, direction and history."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT / "sim/14_closed_loop"))
import rig

HARNESS=r"""
#include "Vspeed_guard.h"
#include <cstdio>
int main(){
    Vspeed_guard t;
    auto tick=[&](){t.clk=0;t.eval();t.clk=1;t.eval();};
    #define check(c) if(!(c)){printf("FAIL line %d: %s word %04x\n",__LINE__,#c,t.word);return 1;}
    for(int dir: {-1,1}) for(int k=0;k<4;k++) {
        t.rst=1;t.clear=0;t.maximum=1943;t.kff=k?1600:0;
        t.sample=1;t.speed=0;t.step=0;t.emf=0;t.before_limit=0;tick();t.rst=0;
        int cap=k?1943:409;
        for(int i=-1;i<=1;i++) {
            t.speed=dir*(k<2?cap+i:1500);
            t.step=dir*(k==2?8192+i:6000);
            t.emf=(dir*(k==3?35108+i:30000))&0x3ffffffffULL;
            t.before_limit=dir*5958;tick();tick();
            check((t.word&4095)==cap);
            check((int16_t)t.limited==(i<0?dir*5958:0));
            check(bool(t.word&32768)==(i>=0));
            t.before_limit=-dir*5958;tick();
            check((int16_t)t.limited==-dir*5958);
        }
        t.step=0;t.speed=0;t.emf=0;tick();check(t.word&32768);
        t.clear=1;tick();check(!(t.word&32768));
    }
    printf("PASS both signs and exact mechanical, commissioning, electrical and voltage thresholds, braking current and history\n");
}
"""
def main():
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "proof.cpp"
        src.write_text(HARNESS)
        p = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", "1",
                                  "--top-module", "speed_guard", "-Wno-fatal", "--Mdir", d,
                                  str(ROOT/"fpga/dual/rtl/channel_core.v"), str(src)],
                           env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        subprocess.run([str(Path(d)/"Vspeed_guard")], check=True)


if __name__=="__main__":
    main()
