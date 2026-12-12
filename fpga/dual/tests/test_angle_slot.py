#!/usr/bin/env python3
"""Compare the shared DSP angle with a direct product at every clock."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"sim/14_closed_loop"))
import rig

BENCH=r"""
module angle_slot;
  bit clk,rst,backwards,override_on;
  bit [5:0] poles;
  bit [12:0] zero;
  bit [15:0] forced;
  bit [1:0] phase;
  wire [15:0] result;
  wire [12:0] count;
  channel_core c(.clk(clk),.rst(rst),.nfault(1'b1),.pairs(poles),
    .offset(zero),.dir(backwards),.angle(result),.ident_count(count),
    .ident_angle(forced),.ident_force(override_on),.ident_mul_ok(1'b1),
    .enc_a(phase[1]),.enc_b(^phase),.enc_z(1'b0));
  always #1 clk=!clk;
  bit [15:0] first,second,expected;
  bit ready1,ready2;
  bit [9:0] trig;
  bit cos_pending;
  int n,samples,held,overrides,cosines,ticks;
  initial begin
    for(n=0;n<180000;n++) begin
      rst = n%45131 < 4;
      poles = 1 + (n/2301)%63;
      backwards = (n/3013)%2;
      if (n%14==0) phase=phase+1;
      zero = $urandom;
      forced = $urandom;
      override_on = n%103<5;
      // Model at the edge, before nonblocking assignments take effect.
      @(posedge clk);
      if (rst) begin
        ready1=0; ready2=0; expected=0; cos_pending=0;
      end else begin
        if (c.mul_checked && (c.sample_late || c.adc_done)) begin
          if (!ready2) $fatal(1,"sample in busy slot");
          if (c.sample_late) samples++;
          if (c.adc_done) ticks++;
        end
        if (override_on) begin expected=forced; overrides++; end
        else if (ready2) expected=backwards ? -second : second;
        else if (c.mul_checked) held++;
        second=first;
        first=((count-zero)*poles)<<3;
        ready2=ready1;
        ready1=c.mul_checked && !(c.mstep inside {1,2,3,4,6});
        if (cos_pending) begin
          if (c.foc.rom_addr!=(trig+10'd256)) $fatal(1,"incoherent trigonometric pair");
          cosines++;
        end
        cos_pending=c.foc.oh[11];
        trig=c.foc.rom_addr;
      end
      @(negedge clk);
      if (result!=expected) $fatal(1,"bad angle %0d expected %0d clock %0d",result,expected,n);
    end
    $display("samples %0d ticks %0d held %0d overrides %0d pairs %0d",samples,ticks,held,overrides,cosines);
    if (samples<80 || ticks<80 || held<350 || overrides<500 || cosines<80) $fatal(1,"coverage");
    $display("PASS encoder angle and coherent sine/cosine addresses");
    $finish;
  end
endmodule
"""


def main():
    cmd,env=rig.verilator()
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/"angle_slot.sv"
        src.write_text(BENCH)
        build=subprocess.run(cmd+["--binary","-j","1","--top-module","angle_slot","--Mdir",tmp,
                                  "-Wno-fatal",str(src),*map(str,rig.RTL)],
                             capture_output=True,text=True,env={**os.environ,**env})
        if build.returncode:
            raise SystemExit(build.stderr[-2400:])
        subprocess.run([str(Path(tmp)/"Vangle_slot")],cwd=ROOT/"fpga/trial/rtl",check=True)


if __name__=="__main__":
    main()
