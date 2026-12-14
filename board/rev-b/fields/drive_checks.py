"""Check data provenance, charge balance and losses in each phase leg."""
from collections import Counter
import csv
from pathlib import Path
import argparse
import numpy as np

from metal import digest,FOLDER,LEGS
from drive_cases import first,driver,brakes,accuracy,assembly,locations,coupling
from edge_sweep import WORK,records,reuse


def fetch(batch):
    expected=dict(globals()[batch]())
    source=WORK/('fit_'+batch+'.csv')
    rows=list(csv.DictReader(source.read_text().splitlines()))
    assert [r['name'] for r in rows]==list(expected)
    rev=digest()
    data={}
    for row in rows:
        label=row['name']
        assert row['PCB']==rev and row['status']=='computed',label
        p=expected[label]
        prompt=records(p)
        evidence=reuse(WORK/('fit_'+batch)/label,p,prompt)
        if evidence is None:
            raise ValueError('Missing or stale switching evidence for '+label)
        if any(row.get(key)!=str(value) for key,value in evidence.items()):
            raise ValueError('Batch disagrees with the original waveform result for '+label)
        for key,value in prompt.items():
            # Backend is the solver that completed, not the auto request.
            if key!='backend':
                assert row[key]==str(value),(label,key,value,row[key])
        def value(text):
            try:
                return float(text)
            except ValueError:
                return text
        data[label]={k:value(v) for k,v in row.items() if v}
    return data


def check(batch):
    data=fetch(batch)
    def high(*keys):
        return max(r[k] for k in keys for r in data.values() if k in r)
    def low(*keys):
        return min(r[k] for k in keys for r in data.values() if k in r)
    energy=high('activeEnergyError_pct','idleEnergyError_pct')
    charge=high('capError_pct')
    kcl=high('maxKCLA')
    print(batch,len(data),Counter(r['backend'] for r in data.values()),
          'energy and charge %, KCL A',energy,charge,kcl)
    print('voltage range, highest idle current, slowest fall to 1 V',
          low('maxV'),high('maxV'),high('peakIdleA'),high('to1V_ns'))
    assert kcl<.001
    assert energy<.5 and charge<.5
    if batch=='assembly':
        for label,q in data.items():
            # Deliberate open discharge resistor must leave the gate high.
            if label.endswith('_openOff'):
                assert q['to1V_ns']==-1. and q['width50_ns']==-1.,label
            else:
                assert min(q['on10_ns'],q['off90_ns'],q['width50_ns'])>0.,label
    else:
        assert low('on10_ns','off90_ns','width50_ns')>0
    if batch=='brakes':
        print('worst brake',high('cableError_pct'),high('linearLoadError_pct'),
              high('remain_uJ'),high('loadI'),high('maxV'))
        assert high('linearLoadError_pct')<4.
        assert high('cableError_pct')<.25
    else:
        print('gate voltage',low('minGateV'),high('onGateV','idleGateV'))
        for r in data.values():
            if r['extra_nf']:
                for side in 'HL':
                    scale=max(1.,r['GX'+side+'_vpk']*r['extra_nf'])
                    assert r['GX'+side+'_chargeError_nC']<.01*scale,(r['name'],side)
    return data


def pins(row):
    # Absolute limits from SLUSD78C p4 for outputs and the external
    # clamp. Treat any departure from the DC range as a transient.
    # The duration uses successive samples, so also retain maxima.
    result={}
    for tag,volts in [('H',15.275),('L',15.39)]:
        hi=row['bias']*volts
        for output in ('ON','OFF','CL'):
            prefix=output+tag+'_'
            low=row[prefix+'outMinV']
            high=row[prefix+'outMaxV']
            ns=row[prefix+'outer_ns']
            result[prefix[:-1]]=(low,high,ns,low>=-5. and high<=hi+5. and ns<100.)
    return result


def classify(data,batch):
    from edge_sweep import write
    report=[]
    for name,r in data.items():
        driver=pins(r)
        fails=[tag for tag,test in driver.items() if not test[-1]]
        lim=(r['maxV']>=200. or r['onGateV']>=20. or r['idleGateV']>=20. or r['minGateV']<=-20.)
        report.append(dict(PCB=r['PCB'],name=name,failedPins=' '.join(fails),beyondFET=lim,
             lowV=min(x[0] for x in driver.values()),highV=max(x[1] for x in driver.values()),
             longest_ns=max(x[2] for x in driver.values()),
             peakClamp_A=r['clampA'],maxV=r['maxV'],minGateV=r['minGateV'],
             maxGateV=max(r['onGateV'],r['idleGateV']),idleA=r['peakIdleA'],
             idleEnergy_uJ=r['idleChannel_uJ'],idleOver1A_ns=r['idleAbove1A_ns'],
             gateOff_ns=r['to1V_ns'],on_ns=r['on10_ns']))
    print(batch,'pin flags',[r['name'] for r in report if r['failedPins']])
    print(batch,'transistor flags',[r['name'] for r in report if r['beyondFET']])
    write(WORK/(batch+'_voltage.csv'),report)
    return {r['name']:r for r in report}


def comparison(data):
    from edge_sweep import write
    comp=[]
    for side in 'pn':
        assert data[side+'_old_full']['maxV']>200.
        assert data[side+'_sharp_full']['maxV']<100.
        for key in ['normal','sharp','tall','old','loose','weak']:
            tag=side+'_'+key
            a,b=data[tag],data[tag+'_full']
            err=['maxV','stepExcess_uJ','on10_ns','to1V_ns']
            comp.append(dict(PCB=b['PCB'],name=tag,absoluteIdleA=abs(a['peakIdleA']-b['peakIdleA']),
                             **{k+'_pct':abs(100.*(a[k]/b[k]-1.)) for k in err}))
    write(WORK/'frequency-comparison.csv',comp)
    print('Max deviation from full model %',[(k,max(r[k+'_pct'] for r in comp)) for k in err])
    print('Peak idle A deviation',max(r['absoluteIdleA'] for r in comp))
    assert all(max(r[k+'_pct'] for k in err)<3. for r in comp)


def numerical(data):
    from edge_sweep import write
    comp=[]
    for key in ['normal','sharp','tall','weak']:
        ref=data[key+'_fine']
        for method in ('nom','trap','scaled','low','mid','high'):
            tag=key+'_'+method
            m=data[tag]
            diff={j+'_pct':abs(100.*(m[j]/ref[j]-1.))
                  for j in ['maxV','stepExcess_uJ','to1V_ns','on10_ns','peakChannelA']}
            idle=abs(m['peakIdleA']-ref['peakIdleA'])
            comp.append(dict(PCB=m['PCB'],name=tag,absoluteIdleA=idle,**diff))
    write(WORK/'solver-comparison.csv',comp)
    changed=[r for r in comp if r['name'].split('_')[-1] in ['nom','trap','scaled']]
    for k in diff:
        print('Max numerical change',k,max(r[k] for r in changed))
    print('idle current change A',max(r['absoluteIdleA'] for r in changed))
    assert all(max(r[k] for k in diff)<1. and r['absoluteIdleA']<.15 for r in changed)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('studies',nargs='*',default=['first','accuracy','driver','brakes','assembly'])
    for tag in cli.parse_args().studies:
        result=check(tag)
        if tag!='brakes':
            classify(result,tag)
        if tag=='first':
            comparison(result)
        if tag=='accuracy':
            numerical(result)


if __name__=='__main__':
    main()
