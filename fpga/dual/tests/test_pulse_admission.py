"""Exercise the production 24-clock start guard independently of the FOC."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sim/14_closed_loop'))
import rig

MODEL=r"""
#include "Vpwm3.h"
#include <array>
#include <cstdio>
#include <random>

struct Reference {
    int on=0, dead=104, width=0, compare=0, wanted=0;
    bool eligible=false;
    int finished=0, skipped=0, stopped=0;

    int advance(int phase,int cmd,bool run) {
        // Count from the prior sample, matching the input flop.
        if (on && on!=wanted) {
            if (!wanted) stopped++;
            else {
                if (width<24) return -1;
                finished++;
            }
            on=width=0; dead=104;
        } else if (dead) dead--;
        else if (wanted && !on) {
            if (eligible) on=wanted;
            else skipped++;
        }
        if (on) width++;
        auto leg=[&](int k){ return (k<900?k:1800-k)<compare ? 1:2; };
        wanted=run ? leg(phase):0;
        eligible=phase+23<1800;
        for(int k=1;k<24 && eligible;k++) eligible=leg(phase+k)==wanted;
        if(phase==1799) compare=cmd;
        return on;
    }
};
int main() {
    Vpwm3 dut;
    auto tick=[&](){ dut.clk=0; dut.eval(); dut.clk=1; dut.eval(); };
    dut.rst=1; dut.run=0; tick(); tick();
    dut.rst=0;
    std::mt19937 random(0x5352);
    std::array<Reference,3> ref;
    for(int period=0;period<4400;period++) {
        int a=period<1802 ? period/2 : random()%901;
        int b=period<1802 ? 900-a : random()%901;
        int c=random()%901;
        for(int phase=0;phase<1800;phase++) {
            dut.run=period<2800 || random()%500;
            dut.cmp_a=a; dut.cmp_b=b; dut.cmp_c=c;
            tick();
            for(int j=0;j<3;j++) {
                int got=((dut.inh>>j)&1) + 2*((dut.inl>>j)&1);
                int wanted=ref[j].advance(phase,j==0?a:j==1?b:c,dut.run);
                if(got!=wanted) {
                    printf("mismatch period %d phase %d leg %d got %d expected %d\n",
                           period,phase,j,got,wanted);
                    return 1;
                }
            }
        }
    }
    for(auto &r:ref) {
        printf("completed %d withheld samples %d interrupted %d\n",r.finished,r.skipped,r.stopped);
        if(r.finished<4000 || !r.skipped || !r.stopped) return 2;
    }
    return 0;
}
"""


def main():
    rtl=ROOT/'fpga/trial/rtl/pwm3.v'
    production=ROOT/'fpga/dual/rtl/channel_core.v'
    assert '.MIN_CMD(24)) pwm (' in production.read_text()
    cmd,env=rig.verilator()
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,'monitor.cpp').write_text(MODEL)
        for mutate in (False,True):
            text=rtl.read_text()
            if mutate:
                bad=text.replace('MIN_CMD - 1;', 'MIN_CMD - 2;')
                assert text!=bad
                text=bad
            Path(tmp,'pwm3.v').write_text(text)
            result=subprocess.run(cmd+['--cc','--exe','--build','-j',os.environ.get('PYTHON_CPU_COUNT','2'),
                    '-Wno-fatal','--top-module','pwm3','-GMIN_CMD=24','-GDEAD=104','pwm3.v','monitor.cpp'],
                    cwd=tmp,env={**os.environ,**env},capture_output=True,text=True,timeout=180)
            assert not result.returncode,(result.stdout+result.stderr)[-1800:]
            run=subprocess.run(['obj_dir/Vpwm3'],cwd=tmp,capture_output=True,text=True,timeout=90)
            if mutate:
                assert run.returncode==1 and 'mismatch' in run.stdout
                print('PASS one-clock-short admission detected',run.stdout.strip())
            else:
                assert run.returncode==0,run.stdout+run.stderr
                print('PASS independent 24-sample lookahead on all three legs',run.stdout.strip())


if __name__=='__main__':
    main()
