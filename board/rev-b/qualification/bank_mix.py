"""Move one exceptional capacitor around the complete B link bank.

Answer whether the concentration is a placement effect or specific to
picking C1101 as the outlier. Do not promote a 100 kHz datum to a limit.
"""
from dataclasses import replace
from pathlib import Path
import numpy as np

from bank_spectrum import study,lifetime,settings,CAPS,N
from bank_ports import model,population
from inventory import BOARD,OUT,digest,write,table,rows
from part_evidence import read,need


def trials():
    for trial,amps in settings()+lifetime():
        if trial.label in ('mixed_esr','stacked','mixed_life','mixed_life_fast'):
            for current in amps:
                for site in CAPS:
                    yield replace(trial,corner=site),current


def validate(values,base):
    expected={(s.label,i,s.corner,k) for s,i in trials() for k in CAPS}
    need(len(expected)==len(values)==4*2*N*N,'Missing comparison')
    initial={(v['label'],float(v['regen_A']),v['port']):float(v['ac_A']) for v in base}
    for row in values:
        key=(row['label'],float(row['regen_A']),row['changed_port'],row['port'])
        need(key in expected,'Unexpected exceptional site')
        expected.remove(key)
        need(row['ref']==model().parts[key[-1]].ref and row['changed_ref']==model().parts[key[-2]].ref,
             'Wrong board position')
        if row['changed_port']=='D1.CL':
            np.testing.assert_allclose(float(row['ac_A']),initial[key[:2]+key[-1:]],atol=1.e-8,rtol=1.e-9)


def run(folder):
    rev=digest(BOARD)
    population(read(folder/'board.json'))
    source=read(folder/'bank-spectrum.json')
    need(source['board_sha256']==rev,'Different board')
    inputs=[Path(__file__),folder/'bank-spectrum.json',folder/'bank-spectrum.csv',folder/'board.json']
    for name,h in (source['inputs']|source['files']).items():
        path=Path(__file__).with_name(name) if name.endswith('.py') else folder/name
        need(digest(path)==h,'Wrong input '+name)
        inputs.append(path)
    verify={p.name:digest(p) for p in inputs}
    values=[]
    summary=[]
    for s,i in trials():
        changed=model().parts[s.corner].ref
        batch=study(s,i)
        values.extend(dict(changed_ref=changed,changed_port=s.corner,**q) for q in batch)
        selected,=[v for v in batch if v['ref']==changed]
        worst=max(batch,key=lambda q:q['ac_A'])
        summary.append(dict(label=s.label,regen_A=i,changed_ref=changed,changed_port=s.corner,
                       changed_A=selected['ac_A'],changed_power_W=selected['model_esr_W'],
                       changed_Hz=selected['dominant_Hz'],changed_low_share=selected['below10k_share'],
                       worst=worst['ref'],worst_A=worst['ac_A'],
                       sites_above=sum(int(v['ac_above_100k_point']) for v in batch)))
        print(s.label,i,changed,round(selected['ac_A'],5),'A. Highest',worst['ref'],round(worst['ac_A'],5))
    validate(values,rows(folder/'bank-spectrum.csv'))
    need(digest(BOARD)==rev and {p.name:digest(p) for p in inputs}==verify,'Changed during study')
    files={'bank-mix-sites.csv':values,'bank-mix.csv':summary}
    for k,v in files.items():
        table(folder/k,v)
    write(folder/'bank-mix.json',dict(board_sha256=rev,sites=len(values),comparisons=len(summary),
                                     inputs=verify,files={k:digest(folder/k) for k in files}))


if __name__=='__main__':
    run(OUT/'live')
