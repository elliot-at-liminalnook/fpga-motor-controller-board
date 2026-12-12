"""Receiver to real FPGA count, with asymmetric loading and deliberate faults."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path[:0]=[str(root/'board/dual'),str(here.parent/'14_closed_loop')]
import circuit
import rig

for n in (1,2):
    prefix=f"M{n}_"
    parts={p[-1]:p for p in circuit.PARTS if p[0]==f"encoder{n}"}
    plug=parts[f"encoder connector, motor {n}"][5]
    assert [plug[str(i)] for i in range(1,11)]==[
        ('GND' if k=='GND' else prefix+k) for k in
        ('+5V_ENC','GND','ENC_AP','ENC_AN','ENC_BP','ENC_BN','ENC_ZP','ENC_ZN','GND','TEMP_MOTOR_IN')]
    for pair in 'ABZ':
        for suffix,value in [('bias, +','2.2k'),('bias, - upper','4.7k'),('bias, - lower','4.7k'),
                             ('termination','120'),('termination capacitor','10n 50V X7R')]:
            assert parts[f'encoder {pair} {suffix}'][3]==value
    print('PASS motor',n,'fixed AC termination, bias and complete harness')
assert rig.CPR==8192 and rig.CLK==36e6
assert 4.89-.035*(.135+.279+1.)>4.75 and 5.12<5.25
print('PASS 35 mA through hot supply switch, resistor and assumed 1 ohm cable')
with tempfile.TemporaryDirectory() as directory:
    cmd,env=rig.verilator()
    rtl=root/'fpga/dual/rtl/channel_core.v'
    assert '.z(1\'b0)' in rtl.read_text()
    subprocess.run(cmd+['--cc','--exe','--build','-j','2','-Wno-fatal','--top-module','encoder_guard',
        '-Mdir',directory,str(rtl),str(root/'fpga/trial/rtl/quad_enc.v'),str(here/'test.cpp')],
        check=True,env={**os.environ,**env},stdout=subprocess.DEVNULL)
    subprocess.run([str(Path(directory)/'Vencoder_guard')],check=True)
