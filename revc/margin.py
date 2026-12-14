"""Separate clearance on ordinary peaks from current reached after an upset."""
from collections import defaultdict
import argparse
import csv
from .held import HERE,EVIDENCE,canonical,digest,need
from .baseline import tab,rounded,save

DATA=EVIDENCE/'saturation.csv'
PROXIES={
    'smd':('IHLP8787MZER3R3M51',3,9.90),
    'tht':('7843763521033',3,13.26),
    'tht_low':('7843763521033',3,13.26),
    'double':('7843763521033',6,13.26),
}


def margins(records):
    table=defaultdict(dict)
    for r in records:
        if r['variant']=='m3' and r['path'].startswith('both'):
            k=r['job']
            threshold=float(r['threshold_A'])
            need(threshold not in table[k] and float(r['residual_mV'])==25. and
                 float(r['spike_mV'])==25. and int(r['missed'])==0,'Missing or repeated stress case')
            table[k][threshold]=r
    need(len(table)>=1,'No combined interference cases')
    for key,group in table.items():
        need(set(group)=={64.,64.5,65.,65.5,66.},'Incomplete threshold sweep')
        worst=0.
        readings=[]
        for value,r in sorted(group.items()):
            need(float(r['worst_A'])+1.e-5>=worst,'Non-monotone latest peak')
            worst=float(r['worst_A'])
            a=value-float(r['needed_A'])
            b=72.-worst
            readings.append((min(a,b),a,b,value))
        best,a,b,v=max(readings)
        trial=group[v]
        part,count,cost=PROXIES.get(key,('',0,0.))
        yield rounded(dict(case=key,bus_V=float(trial['V']),electrical_Hz=20000/int(trial['cycles']),
            min_radial_uH=float(trial['lowest_radial_uH']),best_tested_A=v,
            early_room_A=a,fault_room_A=b,smaller_room_A=best,
            clears_both=best>0.,beyond_025=best>.25,events_per_setting=int(trial['events']),
            part=part,count=count,series_uH=round(float(trial['L_uH'])-16.,6),
            extra_copper_W=float(trial['series_W']),parts_USD=count*cost if part else ''))


def verify(record=False):
    result=list(margins(csv.DictReader(DATA.read_text().splitlines())))
    need(len(result)==17,'Review the combined interference coverage')
    save(EVIDENCE/'margins.csv',tab(result),record)
    save(EVIDENCE/'margins.json',canonical(dict(input=digest(DATA),source=digest(HERE/'margin.py'),
                                               trials=digest(HERE/'saturation.py'))),record)
    print(tab(result))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
