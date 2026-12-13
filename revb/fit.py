"""Synthetic I/O count fixture. This pin assignment is incompatible with any actual board."""
import json,re,sys
from pathlib import Path
ports=json.loads(Path(sys.argv[1]).read_text())['modules']['fit']['ports']
names=['clk']
for port in sorted(ports):
    n=len(ports[port]['bits'])
    if port!='clk':names.extend([port] if n==1 else [f'{port}[{i}]' for i in range(n)])
pins=re.findall(r'^IO_LOC "[^"]+" (\w+);',(Path(__file__).resolve().parents[1]/'fpga/dual/tang25k.cst').read_text(),re.M)
assert len(names)<=len(set(pins)) and pins[0]=='E2'
for name,pin in zip(names,pins):
    print(f'IO_LOC "{name}" {pin};')
    print(f'IO_PORT "{name}" IO_TYPE=LVCMOS33 PULL_MODE=NONE;')
