"""Sourced motor constants, normalized only when the conventions are known.

Source observations never grant permission or populate controller limits.
The lab can request a named model or an ambiguous interpretation explicitly.
"""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from functools import lru_cache
from html import unescape
import json
from math import isfinite, pi, sqrt
import re

from . import magnetic_data, sources
from .records import check, receipt, digest, csv_text, compare, ROOT, EVIDENCE

RAW=sources.REFERENCE/'motors.psv'
CUBE=ROOT/'revc/reference/motors.csv'
C=ROOT/'docs/datasheets/revc'
POL=ROOT/'revd/market/goods.csv'
REF=EVIDENCE/'motor-levels.json'
OWN=[__file__,RAW,CUBE,POL,REF,'reve/lab/sources.py','docs/rev-c/datasheet-log.md',
     sources.REFERENCE/'motor_docs.tsv',sources.REFERENCE/'systems.tsv',
     EVIDENCE/'motor_docs-sources.json',EVIDENCE/'systems-sources.json']
OD={'M83':'m8325s','D63':'d6374','D50':'d5065','D53':'d5312','N34':'n34amt21','BW':'botwheel'}
AK='AK'
MPAT={'MJ':'mj5208','MAD':'mad8318','GBM':'gbm'}
PORTS={'network':'data link only','stepper':'two full bridges',
       'brushed':'one full bridge','three':'three half bridges'}
NUMERIC=set('pairs rpm_per_V Nm_A R_mohm L_uH cont_A fan_A peak_A mass_g price pack'.split())
TORQUE=60*sqrt(3)/(4*pi)  # per phase peak amp, when Kv uses line-line peak voltage


def read(path=RAW):
    src=set(sources.entries('motor_docs'))|{'odmotor','mpat','cube'}
    out={}
    with path.open() as f:
        for row in csv.DictReader(f,delimiter='|'):
            k=row['key']
            check(k and k not in out and None not in row and None not in row.values(), k)
            for name,val in row.items():
                if name in NUMERIC:
                    row[name]=float(val) if val else None
                    check(not val or (isfinite(row[name]) and row[name]>0), (k,name))
                else:
                    check(val,(k,name))
            check(row['drive'] in PORTS and row['currency'] in ('USD','EUR') and row['price']
                  and row['pack'].is_integer() and set(row['source'].split())<=src,k)
            check((row['terminals']=='enclosed')==(row['drive']=='network'), k)
            if row['drive']=='three':
                check(row['pairs'].is_integer() and row['rpm_per_V'], k)
            if row['amps']=='phase-peak 3s':
                check(k in OD and row['terminals']=='phase' and row['cont_A']<=row['peak_A']
                      and (not row['fan_A'] or row['cont_A']<=row['fan_A']<=row['peak_A']), k)
            out[k]=row
    return out


@lru_cache
def data():
    return read()


@lru_cache
def drawings():
    with CUBE.open() as f:
        return {x['model']:x for x in csv.DictReader(f)}


def check_reuse(rows,local=False):
    names=[]
    for r in rows.values():
        if 'cube' not in r['source'].split():
            continue
        name=r['order']
        old=drawings()[name]
        if local:
            check(digest(C/(name+'.pdf'))==old['sha256'],name)
        for old_field,new in [('weight_g','mass_g'),('R_mohm','R_mohm'),('L_uH','L_uH'),
                              ('poles','pairs')]:
            check(float(old[old_field])==r[new],(name,new))
        check(old['terminals']=={'lead':'between leads','enclosed':'integrated',
                                  'ambiguous':'phase unspecified'}[r['terminals']], name)
        names.append(name)
    check(set(names)==drawings().keys(),'CubeMars entries')
    with POL.open() as f:
        prior={x['mpn']:x for x in csv.DictReader(f) if x['maker']=='Pololu'}
    for name in ['N20','N20Q']:
        r=rows[name]
        check(prior[r['order']]['usd'].split()[0]==f"1:{r['price']:.2f}",name)


def odrive(src, rows):
    """Independent readback of the six phase, torque and current tables."""
    check(all(q in src for q in ('All current units are phase amplitude',
                                 'All voltage units are line-line amplitude')), 'ODrive units')
    for key,anchor in OD.items():
        segment=src.split(f'<span id="{anchor}"></span><h3>')[1].split('</table>')[0]
        table={}
        for tr in re.findall(r'<tr [^>]*>(.*?)</tr>',segment,re.S):
            cells=[' '.join(unescape(re.sub(r'<.*?>',' ',c)).split())
                   for c in re.findall(r'<td>(.*?)</td>',tr,re.S)]
            if cells:
                check(len(cells)==4 and cells[0] not in table,'column count')
                table[cells[0]]=cells[1:]
        r=rows[key]
        for item,name,unit,note in [
                ('Phase Resistance','R_mohm','mΩ','Phase-neutral'),
                ('Phase Inductance','L_uH','uH','Phase-neutral'),
                ('Peak Current','peak_A','A','3-second'),
                ('Speed Constant','rpm_per_V','RPM/V [1]',''),
                ('Torque Constant','Nm_A','Nm/A [2]',''),('Pole Pairs','pairs','','')]:
            value,units,notes=table[item]
            scale=1 if unit==units else {('mΩ','Ω'):1000,('uH','mH'):1000}.get((unit,units))
            check(scale and float(value)*scale==r[name] and note==notes,(key,name))
        current,units,air=table['Continuous Current']
        expected=[r['cont_A']]+([r['fan_A']] if r['fan_A'] else [])
        check(list(map(float,current.split()))==expected and units.split()==['A']*len(expected)
           and air==('Free Air Forced Air' if r['fan_A'] else 'Free Air'),(key,'continuous'))
        check(table['Thermistor'][0]==r['thermal'].replace(' B',' '), (key,'thermistor'))
        check(abs(r['rpm_per_V']*r['Nm_A']/TORQUE-1)<.016,key)


@dataclass(frozen=True)
class Winding:
    """One simulation hypothesis using SI units.

    Three-phase uses amplitude-invariant dq with factor 3/2 in terminal power.
    The torque constant is per q-axis ampere. Nothing here sets a current limit.
    """
    key:str
    kind:str
    evidence:str
    R:float | None
    Ld:float | None
    Lq:float | None
    K:float | None
    pairs:int | None
    J:float | None=None

    def __post_init__(self):
        for x in (self.R,self.Ld,self.Lq,self.K,self.pairs,self.J):
            check(x is None or (isfinite(x) and x>0),self.key)
        check(self.kind in PORTS and self.kind!='network','sealed drive')
        check(self.kind!='three' or type(self.pairs) is int,'pole pairs')

    @property
    def lambda_m(self):
        check(self.kind=='three' and self.K,'flux requires a torque convention')
        return self.K/(1.5*self.pairs)


def winding(key,hypothesis='published'):
    raw=data()[key]
    kind=raw['drive']
    check(kind!='network','sealed drive, do not connect to motor outputs')
    pairs=int(raw['pairs']) if kind=='three' else None
    J=None
    if key in MPAT and hypothesis=='MPAT':
        x=json.loads(REF.read_bytes())['results']['model'][MPAT[key]]
        check(pairs==x['pairs'],'model pole count')
        # The table constant 8.3 is approximate. Use an exact reciprocal
        # between the model back EMF in SI units and low-current torque.
        return Winding(key,kind,'MPAT hypothesis',x['R_ohm'],x['Ld_H'],x['Lq_H'],
                       TORQUE/x['Kv'],pairs,x['J_kgm2'])
    if 'cube' in raw['source'].split():
        J=float(drawings()[raw['order']]['rotor_g_cm2'])*1e-7
    divisor=1
    k=None
    label=raw['terminals']
    if label=='ambiguous':
        check(hypothesis in ('if lead','if phase'),'terminal convention unknown')
        divisor=2 if hypothesis=='if lead' else 1
        label=hypothesis
    else:
        check(hypothesis=='published' and label!='model','use an explicit winding model')
        divisor=2 if label=='lead' else 1
    if key in OD or kind=='brushed':
        k=raw['Nm_A']
    r=raw['R_mohm']/1000/divisor if raw['R_mohm'] else None
    L=raw['L_uH']/1e6/divisor if raw['L_uH'] else None
    return Winding(key,kind,label,r,L,L,k,pairs,J)


def normalize(row):
    name=row['key']
    kind=row['drive']
    if name in OD:
        use='electrical screen'
    elif kind=='network':
        use='host integration'
    elif row['terminals']=='ambiguous':
        use='resolve winding'
    elif name in MPAT:
        use='model only'
    elif name in ('N20','N20Q'):
        use='unknown L and current duty'
    elif name in ('S8','S17'):
        use='coil screen'
    elif name=='RE':
        use='armature screen'
    elif name=='X2':
        use='unknown L and current rating'
    else:
        use='resolve current convention'
    results={}
    if use not in ('host integration','resolve winding','model only'):
        m=winding(name)
        results=dict(R=m.R,L=m.Ld,K=m.K)
    R,L,K=results.get('R'),results.get('L'),results.get('K')
    tau=row['L_uH']/row['R_mohm'] if row['L_uH'] and row['R_mohm'] else None
    alt=drawings().get(row['order'])
    t_error=tau/float(alt['tau_ms']) if alt else None
    resistance=row['R_mohm'] if use=='resolve winding' else None
    flags=[]
    if t_error and abs(t_error-1)>.1:
        flags.append('time constant conflict')
    if name=='GBM':
        flags.append('speed constant conflict')
    if row['listing'] in ('legacy','sold out'):
        flags.append(row['listing'])
    return dict(key=name,part=row['order'],port=PORTS[kind],scope=use,
                circuit='per phase Y equivalent' if kind=='three' else row['terminals'],
                R_mohm=None if R is None else 1e3*R,L_uH=None if L is None else 1e6*L,
                K_Nm_A=K,if_lead_mohm=resistance and resistance/2,
                if_phase_mohm=resistance,L_R_ms=tau,computed_over_printed=t_error,
                ideal_at_cont_A_Nm=K*row['cont_A'] if K else None,
                burst3_Nm=K*row['peak_A'] if name in OD else None,
                price_each=row['price']/row['pack'],currency=row['currency'],
                flags=' / '.join(flags),permission='none')


def run(record=False,local=False):
    rows=data()
    check(set(OD)=={k for k,r in rows.items() if r['maker']=='ODrive'},'drive catalog')
    check_reuse(rows,local)
    sources.verify('motor_docs',local)
    if local:
        sources.verify('systems',True)
        odrive((sources.CACHED/'odmotor.html').read_text(),rows)
    items=[normalize(x) for x in rows.values()]
    check(len(items)==22 and sum(r['burst3_Nm'] is not None for r in items)==6,'catalog size')
    path=EVIDENCE/'motor-interface.csv'
    compare(path,csv_text([{k:round(x,9) if type(x) is float else x for k,x in m.items()}
                             for m in items]),record)
    receipt('catalog',OWN,dict(total=len(rows),wiring=dict(Counter(x['port'] for x in items)),
            status=dict(Counter(x['scope'] for x in items)),
            primary_readback='optional with --local on original inputs'),record,[path])
    print(len(rows),'motor records.', 'Read manufacturer tables and five PDF hashes.' if local
          else 'Local documents skipped.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    run(args.record,args.local)
