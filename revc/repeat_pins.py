"""Check the optional 10.5 MHz clock output against the 100-lead converter allocation."""
import argparse
import re
import csv
from . import combined_fit as b
from .baseline import save,tab
from .held import HERE,EVIDENCE,digest,need,canonical,data_hash

o=b.original


def revised(items):
    b.map_check(items,b.TRANSFER)
    rows=[r.copy() for r in items]
    pos=next(r for r in rows if r['role']=='Hall V')
    need(pos['signal']=='ADC5_IN1' and pos['port']=='PA8','Old mapping')
    pos.update(signal='ADC5_IN2',port='PA9',lead='70',
              notes='Fast converter, check noise from clock and phase output')
    rows.append(dict(role='System clock copy',signal='MCO',port='PA8',lead='69',
                     mode='0',table='66',alternate='73',notes='SYSCLK divided by 16'))
    return rows


def check(rows):
    for field in ('role','signal','lead','port'):
        need(len({r[field] for r in rows})==len(rows)==38,'Role or package collision')
    analog=[r for r in rows if r['mode']=='analog']
    need(len(analog)==5 and {r['signal'][:4] for r in analog}=={f'ADC{k}' for k in range(1,6)}
         and all(1<=int(r['signal'].split('_IN')[-1])<=5 for r in analog),'Five fast channels')
    for key,signature in {'Hall V':('ADC5_IN2','PA9','70','analog'),
                          'System clock copy':('MCO','PA8','69','0')}.items():
        row=next((r for r in rows if r['role']==key),{})
        need(tuple(row.get(n) for n in ('signal','port','lead','mode'))==signature,'Clock interface')
    need(not {r['port'] for r in rows}.intersection(b.RESERVED|b.QUIET),'Reserved port')
    return rows


def vendor(rows):
    doc=o.pdf('stm32g474re.pdf',57,78,o.DS)
    b.compare_pins(rows[:-1],doc)
    # AF0 is adjacent to the port name. The other column extractor
    # combines both tokens there. Test the whole port row independently.
    line=next(r for r in doc[73] if re.match(r'\s*PA8 ',r))
    header=next(r for r in doc[73] if 'AF0 ' in r)
    need(line.split()[:2]==['PA8','MCO'] and line.index('MCO')==header.index('AF0') and
         any(re.search(r'\b69\s+E7\s+89\s+PA8\s+I/O',r) for r in doc[66]),'PA8 function')
    ref=o.pdf('rm0440.pdf',289,290,o.RM)
    for page,expected in [(289,'100: MCO is divided by 16'),(290,'0001: SYSCLK system clock selected')]:
        need(expected in ' '.join(' '.join(ref[page]).split()),'Clock source')
    power=o.pdf('rm0440.pdf',255,255,o.RM)
    need(any('UCPD1_DBDIS' in r for r in power[255]),'Dead battery default')


def verify(record=False,local=False):
    with (EVIDENCE/'combined-pins.csv').open() as f:rows=check(revised(list(csv.DictReader(f))))
    need(rows==check(revised([{k:str(v) for k,v in r.items()} for r in b.signals()])),
         'Unreproduced pin data')
    if local or record:vendor(rows)
    info=dict(sources={n:digest(HERE/n) for n in ('repeat_pins.py','resource_fit.py','combined_fit.py',
                  'evidence/combined-pins.csv','evidence/combined-fit.json')},
        reference=dict(device=o.DS,manual=o.RM),role_count=len(rows),timer_MHz=168,division=16,
        forwarded_MHz=10.5,table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'repeat-pins.csv',tab(rows),record)
    save(EVIDENCE/'repeat-pins.json',canonical(info),record)
    print('Checked 38 roles. Vendor comparison','included' if local or record else 'SKIPPED')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--local',action='store_true')
    a=p.parse_args()
    verify(a.record,a.local)
