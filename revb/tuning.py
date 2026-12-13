"""Test-only H gain injection. Keep the synthesizable fixture and its timing intact."""
from pathlib import Path
import sys
from cases import check
from motor import run

def fixture(source):
    text=Path(source).read_text()
    for old,new in [
        (' input wire clk, rst, permit, clear, arm,',
         ' input wire signed [15:0] trial_p, trial_i,\n input wire clk, rst, permit, clear, arm,'),
        ("HEAVY ? 16'd1285 : 16'd15229","trial_p"),
        ("HEAVY ? 16'd1333 : 16'd2392","trial_i")]:
        check(text.count(old)==1,old)
        text=text.replace(old,new)
    return text

if __name__=='__main__':
    if sys.argv[1]=='--fixture':print(fixture(sys.argv[2]))
    else:run(sys.argv[1],tuned=True)
