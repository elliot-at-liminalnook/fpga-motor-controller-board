"""Observe the actual reset sense and pull-down returns without loading them."""
from pathlib import Path
from shutil import copyfile

from inventory import ROOT,DESIGN,OUT,BOARD,digest,write
from part_evidence import LIVE,need,observe,read
from supply_points import Cache,rails,states,extra_pins,pairs,NETS
from metal import CACHE

BASE=OUT/'startup'
GRIDS=(.07,.05)


def paths(h):
    return Path('dc')/f'{h:g}'/'rails'


def run():
    rev,_=observe(LIVE)
    board=read(LIVE/'board.json')
    probes=extra_pins(pairs(board))
    refs=probes['3V3']
    refs.add('R1501.1')
    pull_refs=([f'R{i}{j}' for i in range(1,7) for j in (24,26)]
               +[f'R{i}' for i in (*range(2404,2410),2414,2415,*range(2601,2607))])
    for ref in pull_refs:
        need(any(p['pin']=='2' and p['net']=='GND' for p in board[ref]['pads']),'Pull return '+ref)
        probes['GND'].add(ref+'.2')
    need('U1501.6' in refs,'Supervisor supply')
    for pin in (3,5,6):
        need(any(x['pin']==str(pin) and x['net']=='3V3' for x in board['U1501']['pads']),'U1501 pin')
        refs.add(f'U1501.{pin}')
    files=[Path(__file__),CACHE,BOARD,LIVE/'board.json',DESIGN/'qualification/supply_points.py']
    files.extend(DESIGN/'fields'/(key+'.py') for key in
                 ('metal','rails','rail_result','voltmeter','rail_budget','mesh','loads'))
    cache=Cache()
    for h in GRIDS:
        path=paths(h)
        root=OUT/'sample'/path
        dest=BASE/path
        dest.mkdir(exist_ok=True,parents=True)
        for net in NETS:
            for ext in ['csv','json']:
                f=root/(net+'.'+ext)
                files.append(f)
                if net not in ('3V3','GND'):
                    copyfile(f,dest/f.name)
        for name in ('3V3','GND'):
            rails.run(cache,name,h,BASE,observe=probes[name])
        files.extend(p for p in dest.iterdir() if p.suffix in ('.csv','.json'))
        old=list(states(root,rev,True))
        new=list(states(dest,rev,True))
        need(len(old)==len(new)==38,'Load cases')
        maximum=0.
        for a,b in zip(old,new,strict=True):
            need((a.case,a.name)==(b.case,b.name),'Case mapping')
            for net,readings in a.pin.items():
                maximum=max(maximum,max(abs(v-b.pin[net][key]) for key,v in readings.items()))
        print(h,'mm. Largest change at prior probes in mV',maximum)
        need(maximum<1.e-6,'Mismatch with primary rail solution')
    write(BASE/'probes.json',dict(board_sha256=rev,inputs={str(p.relative_to(ROOT)):digest(p)
                                                        for p in sorted(set(files))}))


if __name__=='__main__':
    run()
