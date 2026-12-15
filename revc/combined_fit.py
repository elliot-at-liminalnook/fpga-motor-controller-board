"""Bind the new timer, communication, sensor and monitor roles in a single processor model."""
import argparse
import csv
from itertools import combinations
import re
from . import resource_fit as original
from .held import HERE,EVIDENCE,digest,need,canonical,data_hash
from .baseline import save,tab

ADD=HERE/'reference/combined-roles.csv'
ERR='b94cdbe0a62a214fc7078be8f8e5987ef4c9b26423eee1982074b30e3864790b'
CMSIS='e7e5851721452c415c627e233d0a617b72ba891718a4f12a495b20dee25d82b0'
HEADER='g474-1.2.6-stm32g474xx.h'
QUIET={'PB10','PB11','PB13','PB14','PD14'}
RESERVED={'PF0','PF1','PA13','PA14','PB8','PB4','PB6'}
RETAIN=('ADC','FDCAN1_','SPI1_','SPI4_')
TRANSFER=dict(ADC1=5,ADC2=36,ADC3=37,ADC4=38,ADC5=39,
    TIM2_CH1=56,TIM4_CH3=69,TIM2_CH3=58,TIM2_CH4=59,
    SPI1_TX=11,SPI1_RX=10,SPI2_TX=13,SPI3_RX=14,SPI3_TX=15,SPI4_RX=106,SPI4_TX=107)
ROTOR=('TIM4_CH1','TIM4_CH2','TIM4_ETR')
TRIGGER=1<<11


def signals():
    old=[x for x in original.roles() if x['signal'].startswith(RETAIN)]
    return old+list(csv.DictReader(ADD.read_text().splitlines()))


def map_check(rows,channels,encoder=4,network=3,source=TRIGGER,adiv=4):
    # Keep both bus options available. The CAN timer must advance with
    # time and cannot count encoder edges. Pause capture on clock loss.
    need(encoder!=network and (encoder,network)==(4,3),'Encoder overwrites network clock')
    for column in ('port','lead','role','signal'):
        need(len(set(x[column] for x in rows))==len(rows)==37,'Role conflict '+column)
    signals={r['signal'] for r in rows}
    ports={r['port'] for r in rows}
    need(not ports.intersection(RESERVED|QUIET),'Startup or reference conflict')
    need(all(0<int(row['lead'])<=100 for row in rows),'Wrong package')
    need({r['signal'] for r in original.roles() if r['signal'].startswith(RETAIN)}<=signals,
         'Sensor or field interface changed')
    for phase,timer in zip('UVW','BEF'):
        for side,id in (('high',1),('low',2)):
            need(any(r['role']==f'Phase {phase} {side}' and r['signal']==f'HRTIM1_CH{timer}{id}'
                     for r in rows),'Changed phase binding')
    need(set(ROTOR)|{'TIM2_CH3','TIM2_CH4','SPI2_NSS','SPI2_MOSI','SPI2_SCK',
        'HRTIM1_FLT1','HRTIM1_FLT5','HRTIM1_SCIN','HRTIM1_SCOUT'}|
        {'SPI3_'+r for r in ('MOSI','MISO','SCK','NSS')}<=signals,'Missing functions')
    actual={x['role']:x['signal'] for x in rows}
    for name,signal in zip(('Rotor A','Rotor B','Rotor Z','Gateway receive','Gateway reply',
                'Gateway clock capture','Local clock capture','Report transmit'),
              (*ROTOR,'SPI3_MOSI','SPI3_MISO','TIM2_CH3','TIM2_CH4','SPI2_MOSI'),strict=True):
        need(actual.get(name)==signal,'Swapped connection '+name)
    need(channels==TRANSFER and len(set(channels.values()))==len(channels)==16,'Request budget')
    need(source==TRIGGER and adiv==4 and original.admissible(timer=adiv),
         'Unsuitable trigger source or clock')


def compare_pins(rows,doc):
    for r in rows:
        port=r['port']
        block=doc[int(r['table'])]
        hits=[(j,k[1]) for j,line in enumerate(block)
              if (k:=re.search(r'\s(\d+)\s+\S+\s+\S+\s+'+port+r'\s+I/O',line))]
        need(len(hits)==1 and hits[0][1]==r['lead'],'Package lead '+port)
        j=hits[0][0]
        if r['mode']=='analog':
            pins=re.findall(r'\bADC(\d+)_IN(\d+)\b',' '.join(block[j-4:j+1]))
            need(len(pins)==1 and r['signal'] in {f'ADC{d}_IN{pins[0][1]}' for d in pins[0][0]},
                 'Analog pin '+port)
            continue
        # Page 61 wraps HRTIM1_SCOUT around the adjacent analog column.
        block_text=re.sub(r'H\s+(?:OPAMP6_VINM\s+)?RTIM1_', 'HRTIM1_', ' '.join(block[max(0,j-7):j+8]))
        need(re.search(r'\b'+r['signal']+r'\b',block_text),
             'Package function '+port+' '+r['signal'])
        af=doc[int(r['alternate'])]
        marks=[m.start()+1 for m in re.finditer(r'AF\d+',next(x for x in af if 'AF0 ' in x))]
        indices=[k for k,x in enumerate(af) if re.match(r'\s*'+port+r' ',x)]
        need(len(marks)==16 and len(indices)==1,'Function row '+port)
        mid=indices[0]
        tokens=[]
        for line in af[mid-1:mid+2]:
            for m in re.finditer(r'\S+',line):
                col=min(range(16),key=lambda i:abs(marks[i]-(m.start()+m.end())/2))
                if col==int(r['mode']):tokens.append(m[0])
        need(r['signal'] in ''.join(tokens).split('/'),'Alternative function '+port)


def pc(pages):
    return {p:' '.join(' '.join(body).split()) for p,body in pages.items()}


def timer_pins():
    # Check even the rejected alternatives against ST's pin tables.
    for letter,port,base,first,p1,p2,af,mode in (
            ('A','PA',8,69,66,66,73,13),('B','PA',10,71,66,66,73,13),
            ('C','PB',12,51,63,63,74,13),('D','PB',14,53,63,64,74,13),
            ('E','PC',8,67,65,65,75,3),('F','PC',6,65,64,65,75,13)):
        for j,p in enumerate((p1,p2)):
            yield dict(port=port+str(base+j),lead=str(first+j),table=p,alternate=af,
                       signal=f'HRTIM1_CH{letter}{j+1}',mode=mode)


def publishers(items):
    data=original.pdf('stm32g474re.pdf',57,78,original.DS)
    compare_pins(items,data)
    compare_pins(timer_pins(),data)
    device=pc(original.pdf('stm32g474re.pdf',1,2,original.DS))
    need('16-channel DMA controller' in device[1],'Part capacity changed')
    pages={}
    for lo,hi in ((379,382),(419,421),(890,890),(975,975),(1108,1108),(1352,1352),
                  (1382,1382),(1874,1874),(1990,1990)):
        pages.update(pc(original.pdf('rm0440.pdf',lo,hi,original.RM)))
    for name,channel in TRANSFER.items():
        need(re.search(r'\b'+str(channel)+r' '+name+r'\b',pages[420]+' '+pages[421]),
             'Request routing '+name)
    for page,tokens in {
        379:['timx_itr3 tim4_trgo tim4_trgo','timx_itr1 tim2_trgo - tim2_trgo tim2_trgo'],
        382:['21 hrtim_adc_trg1 hrtim_adc_trg5 hrtim_adc_trg1'],
        890:['111 128 170/4 MHz'],
        975:['timer A CMP2 events (HRTIM_ADC1R = 0x0000 0400)'],
        1108:['Bit 11 ADC1TAC3: ADC trigger 1 on timer A compare 3',
              'Bit 10 ADC1TFC2: ADC trigger 1 on timer F compare 2'],
        1352:['Encoder clock output','MMS[3:0] bitfield to 1000'],
        1382:['CC3 channel is configured as input, tim_ic3 is mapped on tim_trc'],
        1874:['Output enabled (transmit-only mode)'],
        1990:['External timestamp counter from TIM3 value']
    }.items():
        for token in tokens:need(token in pages[page],f'Manual {page}: {token}')
    errata=pc(original.pdf('stg474err.pdf',18,18,ERR))
    need('PB10, PB11, PB13, PB14, PD14' in errata[18] and
         'trigger source clock prescaler value equal to 4 or a multiple of 4' in errata[18],
         'Changed reference or clock errata')
    header=original.CACHE/HEADER
    need(digest(header)==CMSIS,'Changed external definition')
    for name,k in [('FC2',10),('AC3',11)]:
        need(re.search(r'#define HRTIM_ADC1R_AD1T'+name+r'_Pos\s+\('+str(k)+r'U\)',header.read_text()),
             'Device symbol disagreement')

def cadence(n,shift,lead):
    # Every time below is in 168 MHz clocks except the /4 timer counts.
    # The 60-clock example is an advance to investigate, not characterized
    # conversion latency. The physical timing must still be measured.
    need(n in (6,7) and shift%4==lead%4==0,'Update grid')
    tick=8400//n
    period=tick//4
    first=tick//2-shift
    hold=first%tick
    match=((hold-lead)%tick)//4
    legal=3<=match<period<=65533
    target=[first+j*tick for j in range(n)]
    if legal:
        need(all(((t-lead)//4)%period==match for t in target),'Uneven compare phase')
        need(3*2800==n*4*period==8400,'Carrier drift')
    # The first sample of the window belongs to the preceding physical
    # frame. Keep that bank while assembling the current update.
    return dict(groups=n,shift=shift,advance=lead,period=period,cmp3=match,usable=int(legal),
                first_hold=hold,first_window=target[0],last_window=target[-1],
                crossed=sum(1 for t in target if t<0))


def alternatives():
    # Within the accepted pin list only. Treat both pins of a phase as
    # a pair, using the fixed LQFP100 alternate functions from DS12288.
    outputs={key:[r['port'] for r in timer_pins() if r['signal'][-2]==key] for key in 'ABCDEF'}
    occupied={x['port'] for x in signals() if not x['role'].startswith('Phase ')}
    rows=[]
    for choice in combinations(outputs,3):
        used={p for key in choice for p in outputs[key]}
        collision=used&occupied
        reserved=used&QUIET
        rows.append(dict(units=''.join(choice),occupied=' '.join(sorted(collision)),
            reference=' '.join(sorted(reserved)),spare_A=int('A' not in choice),
            fits=int(not collision and not reserved and 'A' not in choice)))
    need([r['units'] for r in rows if r['fits']]==['BEF'],'Reconsider timer choices')
    return rows


def verify(record=False,local=False):
    rows=signals()
    map_check(rows,TRANSFER)
    required=('stm32g474re.pdf','rm0440.pdf','stg474err.pdf',HEADER)
    if local or record or all((original.CACHE/p).is_file() for p in required):
        publishers(rows)
    else:print('SKIPPED original document comparison. Use --local with the four files.')
    schedule=[cadence(n,s,k) for n,s in ((6,2068),(7,1680)) for k in range(0,129,4)]
    choices=alternatives()
    need(all(x['usable'] and x['crossed']==1 for x in schedule if x['advance']==60),
         'Trigger trial')
    basis=dict(reference=digest(original.ROLE),new=digest(ADD),code=digest(HERE/'combined_fit.py'),
        original=digest(HERE/'resource_fit.py'),ds=original.DS,rm=original.RM,errata=ERR,header=CMSIS)
    info=dict(sources=basis,variant='STM32G474VET6',pins=len(rows),transfers=TRANSFER,trigger=TRIGGER,
              quiet=sorted(QUIET),reserved=sorted(RESERVED),no_readback=15,with_readback=16,
              sample_source='HRTIM A compare 3, timer clock /4',
              tables=[data_hash(tab(q).encode()) for q in (rows,schedule,choices)])
    save(EVIDENCE/'combined-pins.csv',tab(rows),record)
    save(EVIDENCE/'combined-trigger.csv',tab(schedule),record)
    save(EVIDENCE/'combined-options.csv',tab(choices),record)
    save(EVIDENCE/'combined-fit.json',canonical(info),record)
    print('Combined allocation',len(rows),'roles',len(TRANSFER),'requests including marker feedback')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--local',action='store_true')
    a=p.parse_args()
    verify(a.record,a.local)
