#!/usr/bin/env python3
"""Startup test under healthy, missing and contradictory feedback."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sim/14_closed_loop"))
import rig

HARNESS = r"""
#include "Vtrip_proof.h"
#include <cstdio>
#include <cstdlib>
enum Case {OK, INITIAL_LOW, LOW, HIGH, SHORT, BAD_MON, NO_PULL, STUCK_PULL,
           BAD_OV, BAD_HI, OPEN_MOTOR, OPEN_FET, PHASE_LOW, PHASE_HIGH,
           MISSING, MOTION, EARLY_RUN, LATE_RELEASE, BAD_RESTORE, BAD_RELEASE,
           STALE_RUN, TRIP_RUN, EARLY_CLEAR, START_MOVING, LIVE_MON, COUNT};
int main() {
    // Compress idle clocks between sample ticks. Preserve the eight-clock
    // latch pulse and all diagnostic periods.
    const int T=32;
    
    for (int mode=0; mode<COUNT; ++mode) {
        Vtrip_proof t;
        t.rst=1; t.bus=2409; t.position=0; t.request=0; t.running=0;
        t.stimulated=0; t.trip=mode!=INITIAL_LOW; t.clear_idle=0;
        int pulls=0, releases=0, pulses=0, high=0, next=0, first=-1;
        int pulled=-1, restored=-1, prior=0;
        bool saw=false, after=false;
        #define check(e) if(!(e)){std::fprintf(stderr,"case %d tick %d phase %04x: %s\n",mode,p,t.report,#e);return 1;}
        for (int p=0; p<650; p++) for(int k=0;k<T;k++) {
            t.rst=(p<3); t.tick=k==0;
            if (p==10 && mode==LOW) t.trip=0;
            if (k==3 && p>4) {
                if (t.stimulate && !t.stimulated && mode!=NO_PULL) {
                    pulled=p; t.stimulated=1; ++pulls;
                    if (mode!=LOW) t.trip=1;
                } else if (!t.stimulate && t.stimulated && mode!=STUCK_PULL &&
                           (mode!=LATE_RELEASE || p-pulled>75)) {
                    t.stimulated=0; restored=p; ++releases;
                }
            }
            if(t.reset_latch) {
                if(mode!=HIGH && !(mode==BAD_RELEASE && pulses==2)) t.trip=0;
            }
            if(mode==MOTION && p==100 && k==4) t.position++;
            if(mode==EARLY_RUN && p>=100) t.request=1;
            t.clear_idle=(p==(mode==EARLY_CLEAR ? 10 : 500) && k==4);
            if(p==520){
                if(mode==START_MOVING && k==0)t.position++;
                t.request=1;
            }
            if(p==521 && saw)t.running=1;
            if(mode==TRIP_RUN && p==540) t.trip=1;
            t.valid=k==16 && !(mode==MISSING && p>90) && !(mode==STALE_RUN && p>540);
            if(t.valid) {
                t.pair_index=next;
                switch(next) {
                case 0: t.a=mode==PHASE_LOW?0:410; t.b=mode==PHASE_HIGH?2100:408; break;
                case 1: t.a=407; t.b=mode==OPEN_MOTOR?4095:2050; break;
                case 2: t.a=mode==OPEN_FET?0:2040; t.b=t.trip?150:3600;
                        if((mode==BAD_MON && t.stimulated) || (mode==LIVE_MON && p>540))t.b=1500;
                        if(mode==SHORT)t.b=3700;
                        break;
                case 3: t.a=(mode==BAD_OV || (mode==BAD_RESTORE && restored>0))?2500:2880;
                        t.b=mode==BAD_HI?3600:3030; break;
                }
                next=(next+1)%4;
            }
            t.clk=0; t.eval(); t.clk=1; t.eval();
            check(!(t.reset_latch && (t.request || t.running || t.stimulated)));
            check(!(t.stimulate && (t.request || t.running)));
            if(t.reset_latch && !prior) {
                pulses++; check(pulses<=3);
                if(pulses==2 && p<500)check(restored>0 && p-restored>=260);
            }
            if(t.reset_latch)high++;
            prior=t.reset_latch;
            if(t.passed) {
                if(!saw)first=p;
                check(p>=500 && !t.trip && pulses==2 && high==16);
                check(pulls==1 && releases==1 && restored-pulled>=40);
                check(t.temp_board==2040 && t.temp_motor==2050);
                saw=true;
            }
            if(p>580 && t.passed)after=true;
        }
        int p=650;
        bool good=mode==OK || mode==INITIAL_LOW;
        bool valid_before=(mode==STALE_RUN || mode==TRIP_RUN || mode==START_MOVING || mode==LIVE_MON);
        check(saw==(good || valid_before));
        if(mode==STALE_RUN || mode==TRIP_RUN || mode==START_MOVING || mode==LIVE_MON)check(saw);
        check(after==good);
        std::printf("PASS case %2d first %d final %04x pulses %d pull %d release %d\n",
                    mode,first,t.report,pulses,pulled,restored);
    }
}
"""


def main():
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "proof.cpp"
        src.write_text(HARNESS)
        p = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", "1",
                                  "--top-module", "trip_proof", "-Wno-fatal", "--Mdir", d,
                                  str(ROOT/"fpga/dual/rtl/dual_top.v"), str(src)],
                           env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        subprocess.run([str(Path(d)/"Vtrip_proof")], check=True)


if __name__=="__main__":
    main()
