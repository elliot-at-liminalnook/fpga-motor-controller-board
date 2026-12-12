#!/usr/bin/env python3
"""Exercise full carrier counts on the production thermal interlock."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sim/14_closed_loop"))
import rig

HARNESS=r"""
#include "Vthermal_guard.h"
#include <cstdio>
int main() {
    Vthermal_guard t;
    t.rst=1;t.temp_motor=t.temp_board=2048;t.tick=1;t.clear_idle=0;
    t.requested=30000;t.heavy=0;t.light=1;t.running=0;
    long ticks=0;
    auto wait=[&](int n){
        for(int i=0;i<n;i++){t.clk=0;t.eval();t.clk=1;t.eval();ticks+=t.tick;}
    };
    #define check(c) if(!(c)){printf("FAIL tick %ld budget %04x current %d: %s\n",ticks,t.budget,t.applied,#c);return 1;}
    constexpr int recovery=1160000;
    wait(1); t.rst=0;
    // A hot reset, and a falsely large positive and a negative setting.
    wait(recovery);check(t.applied==5958);
    wait(1);check(t.applied==11916);
    t.requested=32768;wait(1);check(t.applied==0);
    t.requested=175;wait(1);check(t.applied==175);
    t.requested=11916;t.running=1;t.heavy=1;t.light=0;wait(1);
    wait(7000);t.running=0;wait(5000);
    t.clear_idle=1;wait(1);t.clear_idle=0;t.running=1;
    wait(27798);check(t.applied==11916);
    wait(1);check(t.applied==5958);
    printf("PASS 39800 periods, intervening OFF and clear did not extend boost\n");
    wait(recovery+1000);check(t.applied==5958);
    t.heavy=0;t.light=1;wait(1);check(t.applied==11916);
    t.heavy=1;t.light=0;wait(100);
    t.rst=1;wait(1);t.rst=0;t.running=0;wait(recovery);
    check(t.applied==5958);wait(1);check(t.applied==11916);
    printf("PASS held demand cannot restore boost, reset costs 58 s\n");
    for(int i=0;i<2;i++){
        auto &sensor=i?t.temp_motor:t.temp_board;
        sensor=1024;wait(1);check(t.applied==11916);
        sensor=1023;wait(1);check(t.applied==5958);
        sensor=1151;wait(recovery+1);check(t.applied==5958);
        sensor=1152;wait(1);check(t.applied==11916);
        sensor=576;wait(1);check(t.applied==5958);
        sensor=575;wait(1);check(t.shutdown && t.applied==0);
        t.clear_idle=1;wait(1);check(t.shutdown);
        sensor=2048;t.clear_idle=0;wait(50);check(t.shutdown);
        t.clear_idle=1;t.running=1;wait(1);check(t.shutdown);
        t.running=0;wait(1);check(!t.shutdown && t.applied==5958);
        sensor=4050;wait(1);check(t.shutdown);
        sensor=2048;wait(1);t.clear_idle=0;wait(recovery+1);check(t.applied==11916);
    }
    printf("PASS independent hot, open, cool, disarmed clear and hysteresis checks\n");
}
"""
def main():
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "proof.cpp"
        src.write_text(HARNESS)
        p = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", "1",
                                  "--top-module", "thermal_guard", "-Wno-fatal", "--Mdir", d,
                                  str(ROOT/"fpga/dual/rtl/dual_top.v"), str(src)],
                           env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        subprocess.run([str(Path(d)/"Vthermal_guard")], check=True)


if __name__=="__main__":
    main()
