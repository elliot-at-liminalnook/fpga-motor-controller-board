"""Peripheral capacity experiment for one STM32G474VET6, without a board."""
import argparse
import csv
import re
import subprocess as sp
from .held import HERE,ROOT,need,canonical,digest,EVIDENCE
from .baseline import save
from .aperture import admissible

CACHE=ROOT/'docs/datasheets/revc'
ROLE=HERE/'reference/processor-roles.csv'
DS='b018e20dbe34b63a43e49365518b186ef0e0e8e899deeabc1c9f53a3a10c1add'
RM='7f8c15bc667c46614e2c5ad0341b9eaa20e8d417f21b819b9f2dde7dfe1ae564'
CHANNELS={'ADC1':5,'ADC2':36,'ADC3':37,'ADC4':38,'ADC5':39,
          'TIM2_CH1':56,'TIM3_CH3':63,'SPI1_RX':10,'SPI1_TX':11,
          'SPI4_RX':106,'SPI4_TX':107}


def roles():
    return list(csv.DictReader(ROLE.read_text().splitlines()))


def check(items,channels,timer=4):
    for field in ('role','signal','port','lead'):
        values=[r[field] for r in items]
        need(len(values)==len(set(values))==26,'Conflict '+field)
    need(all(1<=int(r['lead'])<=100 and r['port'] not in ('PA13','PA14') for r in items),
         'Package or debug conflict')
    signals={r['signal'] for r in items}
    for k in (1,2,3):
        need({f'TIM1_CH{k}',f'TIM1_CH{k}N'}<=signals,'Complementary timer')
    need({'FDCAN1_TX','FDCAN1_RX','TIM3_CH1','TIM3_CH2','TIM3_ETR',
          'TIM1_BKIN','TIM1_BKIN2'}<=signals,'Missing transfer')
    for k in (1,4):
        need(all(f'SPI{k}_{s}' in signals for s in ('NSS','SCK','MISO','MOSI')),'Serial resources')
    analog=[r['signal'] for r in items if r['mode']=='analog']
    need(len(analog)==5 and all(re.fullmatch(r'ADC[1-5]_IN[1-5]',s) for s in analog)
         and len({s[:4] for s in analog})==5 and admissible(timer=timer),'Five fast converters')
    need(channels.keys()==CHANNELS.keys() and len(set(channels.values()))==len(channels)<=16
         and all(0<v<128 for v in channels.values()),'Concurrent DMA allocation')


def pdf(path,lo,hi,expected):
    src=CACHE/path
    need(src.is_file() and digest(src)==expected,'Source unavailable or changed '+str(src))
    s=sp.check_output(['pdftotext','-layout','-f',str(lo),'-l',str(hi),str(src),'-'],text=True)
    return {i+lo:page.splitlines() for i,page in enumerate(s.split('\f'))}


def compare(items,channels):
    # The package table and alternate function table have different layouts.
    # Bound the extraction to the named document and recorded page.
    doc=pdf('stm32g474re.pdf',57,77,DS)
    for r in items:
        body=doc[int(r['table'])]
        port=r['port']
        indices=[j for j,row in enumerate(body) if re.search(r'\s'+port+r'\s+I/O\s',row)]
        need(len(indices)==1,'Missing package row '+port)
        i=indices[0]
        found=re.search(r'\s(\d+)\s+\S+\s+\S+\s+'+port+r'\s+I/O',body[i])
        need(found and found[1]==r['lead'],'Wrong package lead '+port)
        if r['mode']=='analog':
            # In this revision these five analog entries sit at the row
            # center or one to four lines above. Require a unique channel.
            hits=re.findall(r'\bADC(\d+)_IN(\d+)\b',' '.join(body[i-4:i+1]))
            need(len(hits)==1 and r['signal'] in [f'ADC{n}_IN{hits[0][1]}' for n in hits[0][0]],
                 'Analog function '+port+' '+str(hits))
            continue
        block=doc[int(r['alternate'])]
        markers=[a.start()+1 for a in re.finditer(r'AF\d+',next(t for t in block if 'AF0 ' in t))]
        rows=[j for j,line in enumerate(block) if re.match(r'\s*'+port+r' ',line)]
        need(len(markers)==16 and len(rows)==1,'Missing mode row '+port)
        words=[]
        for line in block[rows[0]-1:rows[0]+2]:
            for a in re.finditer(r'\S+',line):
                center=(a.start()+a.end())/2
                if min(range(16),key=lambda n:abs(markers[n]-center))==int(r['mode']):
                    words.append(a[0])
        need(r['signal'] in ''.join(words).split('/'),'Unexpected alternate '+port+' '+str(words))
    mapping=pdf('rm0440.pdf',420,421,RM)
    raw='\n'.join(line for page in mapping.values() for line in page)
    for name,number in channels.items():
        need(re.search(r'\b'+str(number)+r'\s+'+name+r'\b',raw),'Missing DMA request '+name)
    print('Matched 26 package signal roles and 11 request numbers to the pinned ST pages.')


def verify(record=False,local=False):
    items=roles()
    check(items,CHANNELS)
    if local or (CACHE/'stm32g474re.pdf').is_file() and (CACHE/'rm0440.pdf').is_file():
        compare(items,CHANNELS)
    else:
        need(not record,'Local PDFs required to record a comparison')
        print('Skipped publisher readback. Supply both PDFs and request --local to require it.')
    info=dict(variant='STM32G474VET6',pins=digest(ROLE),program=digest(HERE/'resource_fit.py'),
              clocks=digest(HERE/'aperture.py'),package=DS,manual=RM,requests=CHANNELS,
              checked='table capacity only',roles=len(items))
    save(EVIDENCE/'resource-fit.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    opts=ap.parse_args()
    verify(opts.record,opts.local)
