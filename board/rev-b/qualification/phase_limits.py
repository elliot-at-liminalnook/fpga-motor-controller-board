"""Estimate static phase trips with the as-built choice of parts.

The input is negative for current entering the motor. Derive the two
trip magnitudes independently. Output positive magnitudes in both cases.
None of these calculations times the shutdown path or bounds the peak
current during a short circuit. Trial resistor values are comparisons.
"""
import argparse
from collections import Counter
from pathlib import Path

from inventory import BOARD,DESIGN,ROOT,digest,rows,write,table,index
from part_evidence import HERE,LIVE,need,read,sets,verify_sha

MPN='CSS2H-2512R-L500F'
FITTED=300.
REFS=(FITTED,309.,316.,324.,332.)
DIRECTIONS=('into_motor','from_motor')
ERROR={'into_motor':3.,'from_motor':2.}
OFFSET={'into_motor':'Positive_A','from_motor':'Negative_A'}
# Trip away from zero. AMC23C12 SBASAB2B p8 gives errors at 20 and
# 250 mV. Apply these at intermediate levels as a sensitivity case.
LEGS=('AU','AV','AW','BU','BV','BW')
USES={'SH':MPN,'REF':'RT0603BRD07300RL','OC':'AMC23C12DWVR',
      'OCIN':'RC0603FR-0710RL','MOD':'AMC1306M05DWVR'}
SENSE=DESIGN/'out/fields/dc/0.07/sense.csv'


def trip(sign,copper_mV,added_uOhm,r=FITTED,delta_C=100.,edge=0,hyst=4.):
    """Combine magnitudes. edge -1 asks for earliest, +1 for latest.

    The reference current specification is already over temperature.
    The modeled hysteresis is nominal. The error of the outward trip
    already contains the measured departure from nominal hysteresis.
    Do not count this spread a second time. Max input bias for each
    polarity causes a tiny late shift across the series resistor.
    """
    if sign not in DIRECTIONS or edge not in (-1,0,1) or r<=0. or delta_C<0.:
        raise ValueError('Check comparator conditions')
    resistor=r*(1.+edge*.001)*(1.+edge*25.e-6*delta_C)
    iref=(100.+edge)
    ref=iref*resistor/1000.
    if not 20.<ref<250.:
        raise ValueError('Unsupported comparator reference')
    bias=(310. if sign=='into_motor' else 25.)*10.3e-6 if edge==1 else 0.
    level=ref+hyst+copper_mV+edge*ERROR[sign]+bias
    shunt=500.*(1.-edge*.01)*(1.-edge*100.e-6*delta_C)
    seen=shunt+added_uOhm
    if seen<=0. or level<=0.:
        raise ValueError('Nonpositive phase threshold')
    return 1000.*level/seen


def evaluate(leg,contacts,offsets,refs):
    need(leg in LEGS and all(t['key']==leg for t in contacts),'Wrong phase contacts')
    out=[]
    base=all(t['ref']==refs['SH'] and t['mpn']==MPN for t in contacts)
    need(base and contacts,'Wrong phase resistor')
    for t in [dict(trial='ideal',path='both',added_uOhm=0.,foil_C=100.),*contacts]:
        case=t['trial']
        group=('ideal' if case=='ideal' else 'damage' if case.startswith('lost_') else
               'cool' if case=='cold' else 'nominal_contact' if case=='reference' else 'alternate_contact')
        delta=0. if case=='cold' else 100.
        for direction in DIRECTIONS:
            ideal=abs(float(offsets[OFFSET[direction]]))
            gap=ideal*.5-34.
            add=float(t['added_uOhm'])
            for r in REFS:
                values=[trip(direction,gap,add,r,delta,edge) for edge in (-1,0,1)]
                lo,mid,hi=values
                need(lo<mid<hi and (r!=FITTED or abs(mid-ideal/(1.+add/500.))<1.e-8),
                     'Phase threshold does not match primary model')
                if case!='ideal' and r==FITTED:
                    key='positive_A' if direction=='into_motor' else 'negative_A'
                    need(abs(mid-abs(float(t[key])))<1.e-7,'Joint gain mismatch')
                out.append(dict(leg=leg,**refs,direction=direction,path=t['path'],trial=case,group=group,
                            r_ohm=r,fitted=r==FITTED,foil_C=t['foil_C'],assumed_rise_C=delta,
                            reference_mV=.10*r,return_shift_mV=gap,assumed_error_mV=ERROR[direction],
                            added_uOhm=add,earliest_A=lo,nominal_A=mid,latest_A=hi,
                            spare_above_60_A=lo-60.,above_72_A=hi-72.))
    return out


def envelope(dataset):
    rows=[]
    for r in REFS:
        for group in ('ideal','cool','nominal_contact','alternate_contact','damage'):
            for direction in DIRECTIONS:
                items=[v for v in dataset if v['r_ohm']==r and v['group']==group and v['direction']==direction]
                sets(LEGS,{v['leg'] for v in items},'Phase sweep '+group)
                low=min(items,key=lambda q:q['earliest_A'])
                high=max(items,key=lambda q:q['latest_A'])
                rows.append(dict(r_ohm=r,group=group,direction=direction,count=len(items),
                    earliest_A=low['earliest_A'],nominal_low_A=min(v['nominal_A'] for v in items),
                    nominal_high_A=max(v['nominal_A'] for v in items),latest_A=high['latest_A'],
                    early_site=low['leg'],early_path=low['path'],early_case=low['trial'],
                    late_site=high['leg'],late_path=high['path'],late_case=high['trial'],
                    below_60=sum(v['earliest_A']<=60. for v in items),
                    above_72=sum(v['latest_A']>72. for v in items)))
    return rows


def solve_reference(row,amperes,late,uniform_error=None):
    """Solve for the reference resistance that just reaches a given current.

    Recompute from the rating factors rather than interpolate between
    trial resistors. V = I R. Convert µΩ to mV and µA to mA here.
    """
    if amperes<=0. or row['direction'] not in DIRECTIONS:
        raise ValueError('Check desired operating point')
    heat=float(row['assumed_rise_C'])
    pickup=float(row['added_uOhm'])
    motoring=row['direction']=='into_motor'
    error=3. if motoring else 2.
    if uniform_error is not None:
        need(uniform_error>=0.,'Comparator error is a magnitude')
        error=uniform_error
    if late:
        factor=.101*1.001*(1.+.000025*heat)
        actual=495.*(1.-.0001*heat)+pickup
        threshold=4.+error+(310. if motoring else 25.)*.0000103
    else:
        factor=.099*.999*(1.-.000025*heat)
        actual=505.*(1.+.0001*heat)+pickup
        threshold=4.-error
    return (amperes*actual*.001-float(row['return_shift_mV'])-threshold)/factor


def feasibility(data,peak=60.,ceiling=72.):
    """Use the 72 A study boundary as a coverage question only."""
    if not 0.<peak<ceiling:
        raise ValueError('Expected current below the switching stress case')
    for v in data:
        for key,late in [('earliest_A',False),('latest_A',True)]:
            r=solve_reference(v,float(v[key]),late)
            need(abs(r-float(v['r_ohm']))<1.e-7,'Inverse threshold mismatch')
    for label,groups in [('ideal',['ideal']),('reference',['nominal_contact']),
                         ('all_intact',['nominal_contact','alternate_contact','cool'])]:
        subset=[v for v in data if v['group'] in groups and float(v['r_ohm'])==FITTED]
        for direction in (*DIRECTIONS,'both'):
            cases=[v for v in subset if direction in ('both',v['direction'])]
            sets(LEGS,{v['leg'] for v in cases},'No reference constraints')
            low=max(cases,key=lambda w:solve_reference(w,peak,False))
            high=min(cases,key=lambda w:solve_reference(w,ceiling,True))
            lower=solve_reference(low,peak,False)
            upper=solve_reference(high,ceiling,True)
            # If both detector errors were bounded by one different value,
            # what error would just leave one common nominal resistance?
            # Each required minimum increases and each upper bound decreases
            # linearly with that error. Enforce every pair of inequalities.
            def line(t,amps,late):
                intercept=solve_reference(t,amps,late,0.)
                return intercept,solve_reference(t,amps,late,1.)-intercept
            lo=[line(v,peak,False) for v in cases]
            hi=[line(v,ceiling,True) for v in cases]
            cap=min((b-a)/(u-w) for a,u in lo for b,w in hi)
            meeting=max(a+u*cap for a,u in lo)
            need(abs(meeting-min(a+u*cap for a,u in hi))<1.e-7,'Unmatched detector target')
            yield dict(assembly=label,direction=direction,points=len(cases),target_A=peak,stress_A=ceiling,
                       symmetric_error_mV=cap,crossing_ohm=meeting,
                       minimum_ohm=lower,maximum_ohm=upper,available_ohm=upper-lower,overlap=upper>=lower,
                       early_leg=low['leg'],early_case=low['trial'],early_path=low['path'],
                       late_leg=high['leg'],late_case=high['trial'],late_path=high['path'])


def run(folder=LIVE):
    rev=digest(BOARD)
    parts=read(LIVE/'board.json')
    funcs={q['function']:q for q in parts.values() if q['mpn'] in USES.values()}
    sources=[LIVE/'board.json',SENSE,LIVE/'chip-sources.json',HERE/'ti-sources.json',
             HERE/'maker-sources.json',HERE/'phase_limits.py',folder/'shunt.json',folder/'shunt-gain.csv']
    chips=read(LIVE/'chip-sources.json')
    ti=read(HERE/'ti-sources.json')
    registers=[ti['amc23c12'],read(HERE/'maker-sources.json')['bourns_css2h-2512'],
               chips[USES['REF']],chips[USES['OCIN']]]
    for s in registers:
        path=ROOT/s['path']
        verify_sha(path,s['sha256'])
        sources.append(path)
    digests={str(p.resolve().relative_to(ROOT)):digest(p) for p in sources}
    need(read(LIVE/'reconciliation.json')['board_sha256']==rev,'Stale inventory')
    shunts=read(folder/'shunt.json')
    need(shunts['board_sha256']==rev and shunts['refinement_ok'],'Check joint data')
    verify_sha(folder/'shunt-gain.csv',shunts['files']['shunt-gain.csv'])
    inputs=rows(folder/'shunt-gain.csv')
    cases={q['label'] for q in shunts['assumptions']}
    offsets=index([r for r in rows(SENSE) if r['Case']=='upper'],'Leg')
    sets(offsets,LEGS,'Offsets')
    out=[]
    for leg in LEGS:
        need(offsets[leg]['PCB']==rev,'Changed phase copper')
        refs={}
        for key,code in USES.items():
            q=funcs[leg+'.'+key]
            need(q['mpn']==code and not q['dnp'],'Wrong measurement circuit '+leg+'.'+key)
            refs[key]=q['ref']
        contacts=[v for v in inputs if v['key']==leg]
        need(Counter((v['trial'],v['path']) for v in contacts)==
             Counter((label,path) for label in cases for path in ('upper','lower')),'Missing current path')
        out.extend(evaluate(leg,contacts,offsets[leg],refs))
    summary=envelope(out)
    for item in summary:
        if item['r_ohm']==FITTED:
            print(item['group'],item['direction'],*(round(item[k],3) for k in
                 ('earliest_A','nominal_low_A','nominal_high_A','latest_A')))
    tables={'phase-limits.csv':out,'phase-options.csv':summary,'phase-reference.csv':list(feasibility(out))}
    for f,q in tables.items():
        table(folder/f,q)
    write(folder/'phase-limits.json',dict(board_sha256=rev,inputs=digests,uses=USES,
          files={f:digest(folder/f) for f in tables},trials=len(out),fitted_ohm=FITTED,steps=REFS,
          scope='Static outgoing thresholds. Use 4 mV hysteresis and 20/250 mV endpoint errors at intermediate references. No dynamic fault bound.'))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=LIVE)
    run(p.parse_args().folder)
