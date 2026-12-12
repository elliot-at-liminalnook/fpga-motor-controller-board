"""Ensure an oversized dead time cannot wrap to zero in synthesis or simulation."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'sim/14_closed_loop'))
import rig


def main():
    yosys=shutil.which("yosys") or str(Path.home()/".local/opt/arch-yosys/usr/bin/yosys")
    verilator,env=rig.verilator()
    rtl=ROOT/"fpga/trial/rtl/pwm3.v"
    with tempfile.TemporaryDirectory() as folder:
        top=Path(folder)/"probe.v"
        for value in (0,104,255,256,512,-1):
            top.write_text(f"module probe; pwm3 #(.DEAD({value})) test(); endmodule\n")
            for cmd in ([yosys,"-q","-p",f'read_verilog -sv "{rtl}" "{top}"; hierarchy -check -top probe'],
                        verilator+["--lint-only","-Wno-fatal","--top-module","probe",str(rtl),str(top)]):
                proc=subprocess.run(cmd,cwd=folder,env={**os.environ,**env},capture_output=True,text=True)
                output=proc.stdout+proc.stderr
                if 0<=value<=255:
                    assert proc.returncode==0,output[-1000:]
                else:
                    assert proc.returncode and "DEAD_must_fit_8_unsigned_bits" in output,output[-1000:]
            print(f"PASS both elaborators DEAD={value}, valid={0<=value<=255}")


if __name__=="__main__":
    main()
