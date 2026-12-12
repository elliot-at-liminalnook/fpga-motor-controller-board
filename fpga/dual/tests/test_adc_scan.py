#!/usr/bin/env python3
"""Third ADC transfer, AIN7 open drain, slot timing and stop during a write."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sim/14_closed_loop"))
import rig

HARNESS = r"""
#include "Vads7038_link.h"
#include <cstdio>
#include <cstdlib>
#define check(cond) do {if (!(cond)) {std::fprintf(stderr,"cycle %d: %s\n",n,#cond);return 1;}} while(0)
int main(){
    Vads7038_link t;
    t.rst=1; t.clk=0; t.eval(); t.clk=1; t.eval();
    unsigned mux=0, bits=0, rx=0, answer=0, pend=0, cfg[256]{};
    int done=0, diagnostics=0, periods=0, pulls=0, clears=0, idx=0;
    const unsigned scan[]={2,3,4,7};
    bool cs=true, clk=false;
    for(int n=0;n<1800*130;n++){
        int slot=n/1800, at=n%1800;
        // Revoke stimulus before the register transaction finishes. It must
        // complete as encoded then return to analog on the following request.
        t.rst=n<4 || (slot==91 && at<8);
        t.sample=at==1000;
        t.stimulate=(slot>=11 && slot<52) || (slot==62 && at<=1010) || (slot>=85 && slot<91);
        t.filt=(slot/11)%4;
        t.clk=0; t.eval();
        if(t.rst) idx=0;
        if(!t.cs_n && cs){bits=0;rx=0;answer=pend;}
        if(!t.cs_n && !clk && t.sclk) {rx=rx*2+t.mosi;bits++;}
        if(!t.cs_n && clk && !t.sclk) answer=(answer<<1)&4095;
        if(t.cs_n && !cs){
            if(bits==24){
                check((rx>>16)==8);
                unsigned a=(rx>>8)&255;
                cfg[a]=rx&255;
                if(a==5){if(rx&128) pulls++;else clears++;}
            }else{
                check(bits==12 && (rx>>11)==1);
                mux=(rx>>7)&15;
            }
            pend=(mux<<8)|(slot&255);
        }
        cs=t.cs_n;clk=t.sclk;
        t.miso_a=(answer>>11)&1;t.miso_b=!t.miso_a;
        t.clk=1;t.eval();
        check(!(cfg[9]&128) && !(cfg[11]&128));
        if(t.ready && !t.rst){
            check(cfg[7]==224 && cfg[9]==96 && cfg[16]==2);
            if(at==1400) check(t.stimulating==bool(cfg[5]&128));
        }
        if(t.period) {periods++;check(at==1142 || at==1190);}
        if(t.done){
            done++; check(t.period && at==1142);
            check(t.da==slot && t.db==4095-slot);
            check(t.dc==256+slot && t.vbus==4095-t.dc);
        }
        if(t.diag_valid){
            diagnostics++;
            check(at==1213 && idx==t.diag_pair && t.diag_a==scan[idx]*256+slot);
            check(t.diag_b==4095-t.diag_a);
            idx=(idx+1)%4;
        }
    }
    std::printf("%d periods, %d fresh, %d diagnostics, %d pulls, %d analog restores\n",
                periods,done,diagnostics,pulls,clears);
    return !(periods==130 && done==diagnostics && done>100 && pulls==3 && clears==4);
}
"""


def main():
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "scan.cpp"
        src.write_text(HARNESS)
        p = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", "1", "-GSCAN=1",
                                    "-Wno-fatal", "--Mdir", d, str(ROOT / "fpga/dual/rtl/ads7038_link.v"),
                                    str(src)], env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        subprocess.run([str(Path(d) / "Vads7038_link")], check=True)


if __name__ == "__main__":
    main()
