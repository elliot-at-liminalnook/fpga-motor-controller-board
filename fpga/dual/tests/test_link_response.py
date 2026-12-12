#!/usr/bin/env python3
"""Exercise the idle, hold and braking windows on the synthesizable module."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sim/14_closed_loop"))
import rig

HARNESS=r"""
#include "Vlink_response.h"
#include <cstdio>
int main() {
    Vlink_response t;
    auto wait=[&](int n){
        for(int i=0;i<n;i++){t.clk=0;t.eval();t.clk=1;t.eval();}
    };
    #define check(c) if(!(c)){printf("FAIL line %d: %s\n",__LINE__,#c);return 1;}
    auto run=[&](int policy,int speed){
        t.rst=1;t.tick=1;t.policy=policy;t.lost=0;t.state=0;t.speed=speed;
        t.at_target=t.request=t.healthy=1;wait(1);t.rst=0;t.state=1;
    };
    auto lose=[&](){t.lost=1;t.state=2;wait(1);};
    for(int dir: {-1,1}) {
        for(int p=0;p<4;p++){
            run(p,dir*4);wait(399);lose();wait(1000);check(!t.hold && !t.braking);
            run(p,dir*5);wait(450);lose();check(!t.hold && !t.braking);
            run(p,dir*4);wait(400);lose();wait(44000);check(t.hold==(p==2) && !t.braking);
            t.at_target=0;wait(1);t.at_target=1;wait(1);check(!t.hold);
            run(p,0);wait(400);lose();
            for(int v: {5,8,4}) {t.speed=dir*v;wait(20);check(t.hold==(p==2));}
            t.speed=dir*9;wait(1);check(!t.hold);
            t.speed=0;wait(500);check(!t.hold);
            run(p,dir*16);wait(5);lose();check(t.braking==(p==1) && !t.hold);
            t.speed=dir*15;wait(1);t.speed=dir*20;wait(1);check(!t.braking);
            for(int speed: {0,32}) for(int k=0;k<3;k++) {
                run(p,dir*speed);wait(500);lose();
                if(k==0)t.healthy=0;
                if(k==1)t.request=0;
                if(k==2)t.lost=0;
                wait(1);check(!t.hold && !t.braking);
            }
        }
    }
    printf("PASS both directions, 399/400 periods, sustained hold, loss of eligibility, speed bounds and STOP\n");
}
"""
def main():
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "proof.cpp"
        src.write_text(HARNESS)
        p = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", "1",
                                  "--top-module", "link_response", "-Wno-fatal", "--Mdir", d,
                                  str(ROOT/"fpga/dual/rtl/channel_core.v"), str(src)],
                           env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        subprocess.run([str(Path(d)/"Vlink_response")], check=True)


if __name__=="__main__":
    main()
