"""Place the independent recorder plus voter and check mapped signal dependencies."""
import argparse
from collections import Counter,defaultdict
import json
from . import monitor_route as m
from .monitor_route import EVIDENCE,f,compare,csv_text,receipt,check

SOURCES=[*m.SOURCES,'capture.sv','scope.sv']
INPUTS=[*m.INPUTS,m.__file__,__file__,*(f.RTL/s for s in SOURCES),
        'docs/rev-e/CAPTURE-TEST.md',EVIDENCE/'storage-sources.json',EVIDENCE/'monitor-fit.csv']
TOP='e_scope'
DEBUG=('identity','rx','idle','offer')
SAFETY=('permit','reason','eligible','ss_n','sclk','sample','trigger')


def cone(design):
    ports=design['ports']
    def wires(keys):
        return {v for k in keys for v in ports[k]['bits'] if isinstance(v,int)}
    graph=defaultdict(set)
    kinds=Counter()
    for cell in design['cells'].values():
        kinds[cell['type']]+=1
        dirs=cell['port_directions']
        pins=cell['connections']
        check(set(pins)<=set(dirs),'undeclared pin')
        # Treat each output as depending on *every* non-output port,
        # including clock, write enables and address inputs.
        source={b for k,v in pins.items() if dirs[k]!='output' for b in v if isinstance(b,int)}
        for k,val in pins.items():
            if dirs[k]=='input':continue
            for wire in val:
                if isinstance(wire,int):graph[wire].update(source)
    def closure(names):
        known=wires(names)
        boundary=list(known)
        while boundary:
            for p in graph[boundary.pop()]:
                if p not in known:
                    known.add(p)
                    boundary.append(p)
        return known
    a=closure(SAFETY)
    b=closure(('tx','valid'))
    check(all(wires([k])<=b for k in DEBUG),'diagnostic input eliminated')
    check(not a.intersection(wires(DEBUG)),'reader drives authorization')
    access=[name for name,x in ports.items() if x['direction']=='input' and wires([name])&a]
    check(set(access)==set(ports)-set(DEBUG)-set(SAFETY)-{'tx','valid'},'missing guard input')
    return dict(inputs=sorted(access),monitor_bits=len(a),diagnostic_bits=len(b),
                elements=dict(sorted(kinds.items())))


def fit(tag='scope',sources=SOURCES,devices=('up5k','25k'),extra=''):
    rows=[]
    details={}
    for part in devices:
        family=f.VARIANTS[part][0]
        flags='-DREVE_TEST '+extra+(' -DE_HUGE' if family=='ice40' else '')
        runs,info=f.place(tag,TOP,sources,[part],29,m.SEEDS,dict(ice40='-spram'),flags)
        loc=f.OUT/'route'/tag/family
        mapped=json.loads((loc/'map.json').read_text())['modules'][TOP]
        report=cone(mapped)
        details[part]=dict(settings=info,dependency=report)
        for r in runs:
            used=json.loads((loc/f"report-{part}-{r['seed']}.json").read_text())['utilization']
            ram=next((v for name,v in used.items() if 'SPRAM' in name),dict(available=0,used=0))
            if family=='ice40':check(ram['used']==1,'inspect memory map')
            rows.append(dict(**r,spram=ram['used'],spram_total=ram['available'],**m.budget(r,2)))
    return rows,details


def run(record=False):
    rows,data=fit()
    path=EVIDENCE/'scope-fit.csv'
    compare(path,csv_text(rows),record)
    receipt('scope_fit',INPUTS,data,record,[path])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
