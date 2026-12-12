#!/usr/bin/env python3
"""Test actual dual_top timing twice, including reset while the carriers run."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sim/14_closed_loop"))
import rig

BENCH = r"""
module interleave;
  bit clk, hold;
  wire kick;
  dual_top dut(.clk(clk), .hold(hold), .can_rx(1'b1), .sys_ok(1'b0),
               .nfault(2'b11), .trip(2'b0), .enc_a(2'b0), .enc_b(2'b0), .enc_z(2'b0),
               .adc_miso_a(2'b0), .adc_miso_b(2'b0), .wdt_kick(kick));
  always #1 clk = !clk;
  int i, last, edges;
  bit prev;
  initial begin
    repeat (2) begin
      hold = 1;
      repeat (4) @(negedge clk);
      hold = 0;
      wait (!dut.rst);
      @(negedge clk); // last reset edge left both counters at their initial values
      last = 0;
      edges = 0;
      prev = 0;
      for (i=1; i<=36333; i=i+1) begin
        @(negedge clk);
        if (dut.ch[0].core.sample != (i%1800==900) || dut.ch[1].core.sample != (i%1800==450)
            || dut.ch[0].core.valley != (i%1800==0) || dut.ch[1].core.valley != (i%1800==1350))
          $fatal(1, "carrier mismatch at %0d, counters %0d %0d", i, dut.ch[0].core.pwm.cnt, dut.ch[1].core.pwm.cnt);
        if (kick && !prev) begin
          if (edges>0 && i-last!=1800) $fatal(1, "watchdog interval %0d", i-last);
          last=i;
          edges=edges+1;
        end
        prev=kick;
        if ((|dut.inh) || (|dut.inl) || (|dut.fpga_en)) $fatal(1, "output active at rest");
      end
      if (edges<17) $fatal(1, "only %0d watchdog rising edges", edges);
      $display("PASS 20 periods, 450 clock motor 2 lead, %0d watchdog rises at 1800 clocks", edges);
    end
    $finish;
  end
endmodule
"""


def main():
    cmd, env = rig.verilator()
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "interleave.sv"
        src.write_text(BENCH)
        p = subprocess.run(cmd + ["--binary", "-j", "1", "--top-module", "interleave",
                                   "--Mdir", d, "-Wno-fatal", str(src), *map(str, rig.RTL)],
                           env={**os.environ, **env}, capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr[-3000:])
        subprocess.run([str(Path(d) / "Vinterleave")], cwd=ROOT / "fpga/trial/rtl", check=True)


if __name__ == "__main__":
    main()
