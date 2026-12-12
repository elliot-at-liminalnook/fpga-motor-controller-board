#!/usr/bin/env python3
"""Measure both serial bus handoffs including aborted driver configuration."""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sim/14_closed_loop"))
import rig

HARNESS = r"""
#include "Vhandoff.h"
#include "driver_spi.hpp"
#include <algorithm>
#include <cstdio>
#include <cstdlib>

int main() {
    Vhandoff t;
    int to_drv=99999, to_adc[3]={99999,99999,99999}, overlap=0, coincident=0, full=0, returns=0;
    // Exercise go at each of 1800 offsets in a sampling period after ADC init.
    // Separately interrupt the 11 driver frames at every clock, with go or reset.
    constexpr int duration=512*11;
    for(int trial=-1800;trial<2*duration;++trial) {
        DriverSpi drv;
        int start=trial<0? 3600+trial : 1700;
        int stop=trial<0? start+duration+80 : start+trial%duration;
        int a=-1,d=-1;
        bool adc=true,driver=true,sclk=false;
        for(int i=0;i<stop+100;++i) {
            t.rst=i<2 || (i==stop && trial>=duration);
            t.drv_go=i>=start && i<stop;
            t.sample_late=(i%1800)==1100;
            t.adc_miso_a=drv.tick(true,driver,sclk,t.adc_mosi,adc,false);
            t.clk=0; t.eval(); t.clk=1; t.eval();
            if(!t.cs_drv_n && !t.adc_cs_n) ++overlap;
            if(!adc && t.adc_cs_n) a=i;
            if(!driver && t.cs_drv_n) {
                d=i;
                if(sclk && !t.adc_sclk) ++coincident;
            }
            if(driver && !t.cs_drv_n && a>=0) {
                to_drv=std::min(to_drv,i-a); a=-1;
            }
            if(adc && !t.adc_cs_n && d>=0) {
                int group=trial<0?0:trial<duration?1:2;
                to_adc[group]=std::min(to_adc[group],i-d); d=-1;
                ++returns;
            }
            driver=t.cs_drv_n; adc=t.adc_cs_n; sclk=t.adc_sclk;
            if(i==start+duration-1 && trial<0 && t.drv_ok) ++full;
        }
        if(trial<0 && !drv.checked) return 2;
    }
    std::printf("completed=%d returns=%d overlap=%d min ADC->DRV=%d DRV->ADC (normal/cancel/reset)=%d/%d/%d clocks; "
                "abort with SCLK falling at deselect=%d\n",full,returns,overlap,to_drv,to_adc[0],to_adc[1],to_adc[2],coincident);
    return !(full==1800 && !overlap && to_drv==223 && to_adc[0]==22 && to_adc[1]==21 && to_adc[2]==22 &&
             returns==1800+2*(duration-224) && coincident==2*11*16*8);
}
"""


def main():
    rtl = ROOT / "fpga/dual/rtl"
    channel = (rtl / "channel_core.v").read_text()
    # Take the actual port maps and mux from the channel, with external go and reset.
    wrapper = """module handoff(input wire clk,rst,drv_go,sample_late,adc_miso_a,
    output wire adc_sclk,adc_mosi,adc_cs_n,cs_drv_n,drv_ok);
    wire [11:0] d0,d1,d2,vbus,diag_a,diag_b;
    wire [1:0] diag_pair; wire [1:0] aux=2'b00;
    wire adc_miso_b=0, stimulate=0;
    wire drv_busy,drv_bad,drv_clk,link_clk,drv_data,link_data;
    wire adc_fresh,adc_done,adc_ready,stimulating,diag_valid;
    """
    for statement in ["drv8353_cfg cfg", "ads7038_link #", "assign adc_sclk =", "assign adc_mosi ="]:
        wrapper += re.search(re.escape(statement) + r"[^;]*;", channel)[0] + "\n"
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        top = Path(d) / "handoff.v"
        top.write_text(wrapper + "endmodule\n")
        harness = Path(d) / "handoff.cpp"
        harness.write_text(HARNESS)
        p = subprocess.run(cmd + ["--cc", "--exe", "--build", "-j", "1", "--top-module",
                                 "handoff", "-Wno-fatal", "--Mdir", d, "-CFLAGS",
                                 "-I" + str(Path(__file__).resolve().parent), str(top),
                                 str(rtl/"drv8353_cfg.v"), str(rtl/"ads7038_link.v"), str(harness)],
                           env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-2000:])
        subprocess.run([str(Path(d) / "Vhandoff")], check=True)


if __name__ == "__main__":
    main()
