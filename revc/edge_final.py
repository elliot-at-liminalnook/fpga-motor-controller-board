"""Report voltage and numerical exceptions beside the intended switching cases."""
import argparse
import json
from . import gate_result as gr,edge_map as em,edge_settle as es
from .held import HERE,EVIDENCE,need,data_hash,digest,canonical
from .baseline import save,tab,rounded


def read():
    s=json.loads((EVIDENCE/'edge-settle.json').read_text())
    need(s['inputs']==es.parent(),'Changed solver input metadata')
    for k,state in s['hashes'].items():
        need(digest(EVIDENCE/(k+'.csv'))==state,'Changed solver result')
    first=gr.read('edge-map')
    special=gr.read('edge-refined')
    if 'edge-retry' in s['hashes']:special+=gr.read('edge-retry')
    fine={int(t['index']):t for t in special if t['solver']=='ngspice' and t['step_ps']==12.5}
    decisions=gr.read('edge-recovery')
    need(len(decisions)==len(first),'Missing decision')
    result=[]
    for j,(old,d) in enumerate(zip(first,decisions)):
        need((j,old['profile'],old['current'])==(d['index'],d['profile'],d['amp']),'Incorrect case')
        # If a numerical conflict persists retain the original warning
        # and neither use nor erase it in the resolved comparison.
        x=old if d['review'] else fine.get(j,old)
        need((x['profile'],x['current'])==(old['profile'],old['current']),'Substituted point')
        need(d['review'] or (not x['quality'] and x['warnings']==d['new_stress'] and
              x['step_ps']==d['step_ps']),'Unreconciled point')
        result.append(dict(eligible=int(not d['review']),**x))
    return result


def summary(rows):
    for m in em.modes():
        all_rows=[x for x in rows if x['profile']==m.name]
        expected=em.GRID if m.name in em.THERMAL else em.STRESS
        need(tuple(r['current'] for r in all_rows)==expected,'Missing current')
        block=[x for x in all_rows if x['eligible']]
        def count(tag):return sum(tag in r['warnings'].split() for r in block)
        def high(k):return max(block,key=lambda r:r[k])
        def low(k):return min(block,key=lambda r:r[k])
        pressure=high('drain_V')
        limit=low('pin_min_V')
        longest=high('above100_ns')
        hb=high('hb_max_V')
        yield rounded(dict(profile=m.name,temperature=m.corner.temp,supply_V=m.corner.rail,
           tested=len(all_rows),resolved=len(block),pending=len(all_rows)-len(block),
           pin=count('pin'),gate=count('gate'),slope=count('slope'),above100=count('voltage'),
           above120=count('transient'),overlap=sum(int(t['over_1A']) for t in block),
           highest_V=pressure['drain_V'],highest_at_A=pressure['current'],
           longest_ns=longest['above100_ns'],longest_at_A=longest['current'],
           at60k_percent=.006*longest['above100_ns'],
           driver_V=limit['pin_min_V'],driver_at_A=limit['current'],
           upper_supply_V=hb['hb_max_V'],upper_at_A=hb['current'],
           minimum_V=low('hb_min_V')['hb_min_V'],max_gate_V=high('gmax_V')['gmax_V'],
           switch_peak_A=high('peak_channel_A')['peak_channel_A'],
           simultaneous_A=high('shared_peak_A')['shared_peak_A'],
           max_slope=high('slope_V_ns')['slope_V_ns'],rate500ps=high('half_ns_V_ns')['half_ns_V_ns']))


def verify(record=False):
    rows=read()
    means=list(summary(rows))
    print(tab(means))
    save(EVIDENCE/'edge-outcomes.csv',tab(means),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
