"""Re-run failed fast and late-detector groups with equivalent charge units."""
from contextlib import redirect_stdout
from pathlib import Path
import sys
from cases import ROOT,check
import fault_loop,fast_trip,sense_budget

def studies():
    yield 'fast',fast_trip.grid,None
    yield 'sense',sense_budget.grid,sense_budget.inputs

def run(out):
    out.mkdir(exist_ok=True,parents=True)
    check(out.resolve()!=(ROOT/'evidence').resolve(),'use separate scratch space')
    for name,grid,threshold in studies():
        source=ROOT/'evidence'/f'{name}.csv'
        retries=[]
        for scale in (2,10,5):
            target=out/f'{name}-q{scale}.csv'
            fault_loop.retry(source,target,scale,grid=grid,asymmetric=True,threshold=threshold)
            retries.append(target)
        with (out/f'{name}-combined.csv').open('w') as summary,redirect_stdout(summary):
            fault_loop.compare(source,retries,grid=grid,count=48)

if __name__=='__main__':run(Path(sys.argv[1]))
