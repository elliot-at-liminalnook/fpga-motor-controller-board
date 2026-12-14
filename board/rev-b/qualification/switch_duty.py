"""One finite switching pulse on each routed branch, including passive losses.

Use current integrals from ngspice, in A² µs. A repeated event is a
stress comparison only. It is not a periodic solution of the whole link.
"""
import csv
from collections import Counter,defaultdict
from dataclasses import dataclass
import json
import math
from inventory import BOARD,OUT,digest,table,write
from rail_caps import stages
from metal import LEGS
from drive_checks import fetch,WORK
from drive_cases import locations,brakes,coupling
from link_caps import components
from edge_deck import winding

FET='IPT067N20NM6ATMA1'
BULK='B40910A0107M100'
RES={
    'RC0805FR-0751RL':(51.,.125),
    'RC0805FR-073R3L':(3.3,.125),
    'ERJ-P08J2R0V':(2.,.66),
    'D1WEL1206MR330F-T5':(.33,1.),
    'ERJ-P08F39R0V':(39.,.66)}
CAP={
    'CC0603JRNPO9BN332':50.,
    'C1206C222JAGACTU':250.,
    'C0805J104K1RACAUTO':100.,
    'C1210J155K1RACAUTO':100.,
    'CC1210KKX7R0BB225':100.,
    BULK:80.}


@dataclass(frozen=True)
class Device:
    key:str
    code:str
    first:str
    second:str
    branch:str
    ohm:float=0.


def fitted(leg,p):
    """Verify the role and actual two-terminal endpoints before crediting it."""
    def n(s):
        return leg+'_'+s
    if leg in LEGS:
        for index in range(4):
            k='DC'+str(index)
            yield Device(k,'C1210J155K1RACAUTO','LINK','GND',k)
        for k in ('BK','BK2'):
            yield Device(k,BULK,'LINK','GND',k)
        yield Device('RDC','D1WEL1206MR330F-T5','LINK',n('DAMP'),'DAMP',p.damping)
        yield Device('CDC','C0805J104K1RACAUTO',n('DAMP'),'GND','DAMP')
        for side in 'HL':
            d,s=('LINK',n('SW')) if side=='H' else (n('SW'),'GND')
            gate=n('G'+side)
            for k,r,m in [('ON',p.on,'RC0805FR-0751RL'),('OFF',p.off,'RC0805FR-073R3L')]:
                yield Device(k+side,m,n(k+side),gate,k+side,r)
            yield Device('GX'+side,'CC0603JRNPO9BN332',gate,s,'GX'+side)
            yield Device('SN'+side,'ERJ-P08J2R0V',d,n('SN'+side),'SN'+side,p.snubber)
            yield Device('SC'+side,'C1206C222JAGACTU',n('SN'+side),s,'SN'+side)
            yield Device('Q'+side,FET,gate,s,side)
    else:
        assert leg in ('D1','D2')
        for k,m in [('CL',BULK),('CBUS','CC1210KKX7R0BB225'),('CHF','C0805J104K1RACAUTO')]:
            yield Device(k,m,'LINK','GND',k)
        yield Device('RG','ERJ-P08F39R0V',n('OUT'),n('GATE'),'RG',p.dump_drive)
        yield Device('Q',FET,n('GATE'),'GND','L')
        yield Device('CLAMP',FET,n('SW'),n('SW'),'H')


def verify(part,dev,leg):
    pins={x['pin']:x['net'] for x in part['pads'] if x['pin']}
    expect={'1':dev.first,'2':dev.second}
    if dev.code==FET:
        expect.update({str(i):dev.second for i in range(3,9)})
        expect['9']='LINK' if dev.branch=='H' else leg+'_SW'
    if (pins!=expect or part['mpn']!=dev.code or part['dnp'] or
            part['function']!=leg+'.'+dev.key):
        raise ValueError('Check ordering code, role and terminals of '+part['ref'])
    if dev.code in RES and abs(dev.ohm/RES[dev.code][0]-1.)>.011:
        raise ValueError('Wrong series resistance '+part['ref'])


def event(peak,integral,resistance,span_ns,hz):
    """Equivalent rectangle, peak watts and energy for one finite waveform."""
    if not all(math.isfinite(q) and q>=0. for q in (peak,integral,resistance,span_ns,hz)):
        raise ValueError('Invalid pulse')
    if span_ns*hz>1.e9:
        raise ValueError('Event duration exceeds repetition period')
    if integral*1000>span_ns*peak**2+1.e-6:
        raise ValueError('Impossible current integral')
    energy=resistance*integral
    return dict(peak_A=peak,I2_us=integral,rect_ns=1000.*integral/peak**2 if peak else 0.,
                rate_Hz=hz,rms_A=math.sqrt(integral*hz*1.e-6),effective_R=resistance,
                peak_W=resistance*peak**2,energy_uJ=energy,repeat_W=energy*hz*1.e-6)

def sources(p):
    cap_names=winding(p)['names'][:9 if p.phase else 3]
    c,r=components(p.leg,cap_names,p.bus,esr=p.loss,factor=p.ceramic,bulk=p.bulk,bulk_R=p.bulk_r,
                   damping_ohm=p.damping,snubber_ohm=p.snubber,snubber_nF=p.sncap)
    return {n:(float(cap),float(ohm)*.001) for n,cap,ohm in zip(cap_names,c,r,strict=True)}


def dose(dev,p,solved,branches,hz):
    """Separate resistor and capacitor loss. R and C can carry identical current."""
    tag=dev.branch
    transistor=dev.code==FET
    res=dev.code in RES
    key=tag+'fet' if transistor else tag
    r=dev.ohm
    nf=None
    if dev.code in CAP:
        if tag.startswith('GX'):
            nf,r=p.extra_nf,p.extra_ohm
        else:
            nf,combined=branches[tag]
            r=combined-(p.damping if tag=='DAMP' else p.snubber if tag.startswith('SN') else 0.)
            if abs(r)<1.e-10:
                r=0.
            if r<0 or not math.isclose(combined*solved[tag+'_I2us'],solved[tag+'_uJ'],rel_tol=1.e-7):
                raise ValueError('Inconsistent series loss')
    summary=event(solved[key+'_peakA'],solved[key+'_I2us'],r,p.stop,hz)
    gateLo=gateHi=drainMin=limitP=terminal=limitHz=ripple=body=ch=None
    warn=[]
    low=None
    if res:
        voltage=summary['peak_A']*r
        vmax=math.sqrt(RES[dev.code][1]*r)
        limitP=RES[dev.code][1]*55./85.
        limitHz=limitP*1.e6/summary['energy_uJ'] if summary['energy_uJ']>0. else None
        if summary['repeat_W']>limitP:
            warn.append('mean above 100 C ambient screen')
        if voltage>vmax:
            warn.append('pulse exceeds continuous voltage comparison')
        if tag=='RG' and not math.isclose(summary['energy_uJ'],solved['RG_uJ'],rel_tol=1.e-8):
            raise ValueError('Brake gate accounting')
        note='Check pulse train, peak voltage, pad and element temperature.'
    elif transistor:
        label='active' if tag==p.first else 'idle'
        body=solved[label+'Body_uJ']
        ch=solved[label+'Channel_uJ']
        voltage=solved['upperV' if tag=='H' else 'lowerV']
        vmax=200.
        gateLo,gateHi=solved[tag+'gate_minV'],solved[tag+'gate_maxV']
        low=solved[tag+'v_minV']
        if voltage>=vmax or gateLo<=-20. or gateHi>=20.:
            warn.append('outside transistor voltage limit')
        if label=='idle' and solved['peakIdleA']>1.:
            warn.append('idle switch above 1 A')
        # Total during this waveform, includes conduction. Do not add this
        # to the full-cycle estimate in heat_load.
        joules=body+ch+solved[label+'Gate_uJ']
        summary.update(effective_R=None,energy_uJ=joules,repeat_W=joules*hz*1.e-6,peak_W=None)
        note='Compare safe operating area, local junction temperature, turn-off energy and commutation.'
    else:
        voltage=solved[tag+('_vpk' if tag.startswith('GX') else '_peakV')]
        vmax=CAP[dev.code]
        if voltage>vmax:
            warn.append('over nominal voltage class')
        if not tag.startswith('GX'):
            low=solved[tag+'_minV']
        if r==0.:
            summary.update(effective_R=None,energy_uJ=None,repeat_W=None,peak_W=None)
        note='Check effective capacitance, dielectric loss and full-cycle ripple with all other legs.'
        if dev.code==BULK:
            ripple=3.2
            if low<0:
                warn.append('reversed polarity')
            if summary['rms_A']>ripple:
                warn.append('above 100 kHz ripple comparison')
            limitHz=1.e6*ripple**2/summary['I2_us'] if summary['I2_us']>0. else None
            note='Measure sharing, core temperature and frequency-adjusted ripple across the complete bank.'
    return dict(**summary,cap_nF=nf,peak_V=voltage,compare_V=vmax,min_V=low,
                gate_min_V=gateLo,gate_max_V=gateHi,body_uJ=body,channel_uJ=ch,
                ambient100_W=limitP,ripple100k_A=ripple,comparison_Hz=limitHz,
                flags=' / '.join(warn),next=note)

def matched(rows,drives):
    out=[]
    for key,case in drives.items():
        if case.board!='g_trial':
            continue
        other=key.removesuffix('_g_trial')+'_eddy'
        a,b=rows[key],rows[other]
        assert case.leg=='AU' and dict(vars(case),board='eddy')==vars(drives[other])
        raw,test=winding(case),winding(drives[other])
        for k in ('PCB','leg','h_mm','pitch_mm','margin_mm','package_height_mm','bulk_height_mm',
                  'wire_radius_mm','temp_C','gate_position','drive_bypass','gate_caps','names'):
            if raw[k]!=test[k]:
                raise ValueError('Unmatched loop '+k)
        out.append(dict(PCB=a['PCB'],case=key.removesuffix('_g_trial'),input_V=case.bus,
                        A=case.amp,fixed_peak_V=a['maxV'],induced_peak_V=b['maxV'],
                        fixed_idle_A=a['peakIdleA'],induced_idle_A=b['peakIdleA'],
                        fixed_idle_uJ=a['idleChannel_uJ'],induced_idle_uJ=b['idleChannel_uJ'],
                        fixed_active_uJ=a['stepExcess_uJ'],induced_active_uJ=b['stepExcess_uJ'],
                        fixed_on_ns=a['on10_ns'],induced_on_ns=b['on10_ns'],
                        fixed_off_ns=a['to1V_ns'],induced_off_ns=b['to1V_ns']))
    assert len(out)==10
    return out


def expected_cases(leg):
    """List the matrix separately so a missing stimulus fails coverage."""
    if leg in ('D1','D2'):
        # Aged and mismatched cases approach 9 kHz. Retain the original two rates.
        # The longest trace spans 105.1 µs, so 9.5 kHz still fits the entire event.
        return {(f'{leg}_{load}_{v}_{nh}',hz,'brakes')
                for load in ('base','low') for v in ('52.0','60.3')
                for nh in (50,500,2000,10000) for hz in (1000,5000,9500)}
    if leg not in ('AU','AV','AW','BU','BV','BW'):
        raise ValueError('Unexpected phase or brake')
    matrix=set()
    for sign in 'pn':
        for trial in ('15','30','60','_sharp','_loose'):
            name=f'{leg}_{sign}{trial}'
            for hz in (20000,40000):
                matrix.add((name,hz,'locations'))
                if leg=='AU':
                    matrix.update((name+'_'+k,hz,'coupling') for k in ('g_trial','eddy'))
    return matrix


def summarize(records):
    by_ref=defaultdict(list)
    for item in records:
        by_ref[item['ref']].append(item)
    summary=[]
    for key,group in sorted(by_ref.items()):
        one=group[0]
        expected=expected_cases(one['leg'])
        if len(group)!=len(expected):
            raise ValueError('Missing pulse or rate at '+key)
        if {(q['case'],q['rate_Hz'],q['batch']) for q in group}!=expected:
            raise ValueError('Unexpected or repeated event '+key)
        normal=[x for x in group if x['reference_trial']]
        def select(cases,name):
            data=[r for r in cases if r[name] is not None]
            if not data:
                return None,''
            row=max(data,key=lambda t:t[name])
            return row[name],row['case']+' '+str(row['rate_Hz'])+' Hz'
        result={k:one[k] for k in ('ref','mpn','role','ambient100_W','ripple100k_A','compare_V','next')}
        for items,label in [(normal,'reference'),(group,'all')]:
            result[label+'_count']=len(items)
            for tag in ('peak_A','rms_A','peak_V','peak_W','energy_uJ','repeat_W'):
                val,at=select(items,tag)
                result[label+'_'+tag]=val
                result[label+'_'+tag+'_case']=at
            result[label+'_flags']=' / '.join(sorted({f for t in items for f in t['flags'].split(' / ') if f}))
        summary.append(result)
    return summary


def inspect_gates(parts,rev):
    """Build a position list from verified terminals, independent of part numbering."""
    base=next(locations())[1]
    rows=[]
    for leg in LEGS:
        items={x.key:x for x in fitted(leg,base)}
        for side in 'HL':
            for role,concern in [('GX','Wrong value or open can increase voltage and turn on both transistors.'),
                                 ('OFF','Open can keep a transistor on. A short can speed up switching.'),
                                 ('ON','Wrong turn-on resistance can increase current and voltage peaks.')]:
                dev=items[role+side]
                part=parts[leg+'.'+dev.key]
                verify(part,dev,leg)
                record={k:part[k] for k in ('ref','maker','mpn','value','function','side','x','y','deg')}
                rows.append(dict(board_sha256=rev,**record,gate=leg+'_G'+side,
                          concern=concern,control='Check feeder code, value and both solder joints.',
                          scope='The site study opens each gate capacitor. Open resistors and shorts require separate validation.',
                          inspection='unverified'))
    if len(rows)!=36 or len({r['ref'] for r in rows})!=36:
        raise ValueError('Incomplete phase gate inspection list')
    return rows


def run(folder):
    board=json.loads((folder/'board.json').read_text())
    check=json.loads((folder/'reconciliation.json').read_text())
    sha=digest(BOARD)
    assert check['board_sha256']==sha and not check['mismatches']
    parts={v['function']:v for v in board.values() if v['function']}
    result=[]
    sources_used={}
    table(folder/'gate-inspection.csv',inspect_gates(parts,sha))
    for batch,make in [('locations',locations),('brakes',brakes),('coupling',coupling)]:
        rows=fetch(batch)
        inputs=dict(make())
        sources_used[batch]=digest(WORK/('fit_'+batch+'.csv'))
        if batch=='coupling':
            compare=matched(rows,inputs)
            table(folder/'switch-coupling.csv',compare)
        for key,p in inputs.items():
            solved=rows[key]
            branches=sources(p)
            assert solved['PCB']==sha
            reference=(p.bus==50.4 and abs(p.amp)<=30.) if p.phase else (p.bus==52. and p.dump==.90)
            for rate in ((20000,40000) if p.phase else (1000,5000,9500)):
                for t in fitted(p.leg,p):
                    role=p.leg+'.'+t.key
                    actual=parts[role]
                    verify(actual,t,p.leg)
                    source=dict(PCB=sha,ref=actual['ref'],mpn=t.code,leg=p.leg,role=role,
                           batch=batch,case=key,board=p.board,reference_trial=reference and rate in (20000,1000),
                           start_V=p.bus,phase_A=p.amp,series_load_ohm=None if p.phase else p.dump,
                           lead_nH=p.lead,load_nH=None if p.phase else p.load_nh,
                           duration_ns=p.stop,drive_ns=p.width)
                    result.append(dict(**source,**dose(t,p,solved,branches,rate)))
    summary=summarize(result)
    assert len(summary)==132
    assert len(result)==2*(60*20+20*20)+3*32*6
    flags=Counter(f for q in summary for f in q['all_flags'].split(' / ') if f)
    onset=Counter(f for q in summary for f in q['reference_flags'].split(' / ') if f)
    table(folder/'switch-cases.csv',result)
    table(folder/'switch-load.csv',summary)
    outputs=['gate-inspection','switch-coupling','switch-cases','switch-load']
    write(folder/'switch-duty.json',dict(board_sha256=sha,files=sources_used,refs=len(summary),
        evidence={k+'.csv':digest(folder/(k+'.csv')) for k in outputs},
        codes=len({q['mpn'] for q in summary}),uses=len(result),flags=flags,reference_flags=onset,
        scope='Finite pulses. Phase 20 kHz and 40 kHz, braking 1 kHz, 5 kHz and 9.5 kHz. No credit for the unsimulated interval.'))
    print(len(summary),'devices',len(result),'finite waveform comparisons')
    print('Reference flags by device',onset)
    print('All flags by device',flags)
    for k in sorted({q['mpn'] for q in summary}):
        group=[q for q in summary if q['mpn']==k]
        def maximum(field):
            f=[r[field] for r in group if r[field] is not None]
            return round(max(f),6) if f else None
        print(k,len(group),'reference rms A, W and all trials rms A, W',
              *(maximum(x+'_'+f) for x in ('reference','all') for f in ('rms_A','repeat_W')))
    return summary


if __name__=='__main__':
    run(OUT/'live')
