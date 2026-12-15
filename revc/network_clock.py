"""Check clock and multiplexing compatibility before sizing the CAN segments."""
import argparse
from fractions import Fraction as F
import math
from . import alignment as al,capture_budget as cb,monitor_mux as pins
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import rounded,save,tab

DOCS=dict(pins.DOCUMENTS,rm0440='7f8c15bc667c46614e2c5ad0341b9eaa20e8d417f21b819b9f2dde7dfe1ae564',
          stg474err='b94cdbe0a62a214fc7078be8f8e5987ef4c9b26423eee1982074b30e3864790b',
          stm32g474re='b018e20dbe34b63a43e49365518b186ef0e0e8e899deeabc1c9f53a3a10c1add')


def points(clock,rate):
    # Timing arithmetic only. Use a common subset of the field widths,
    # at least two quanta before and after sampling plus the sync quantum.
    result=[]
    for prescale in range(1,33):
        q=F(clock,rate*prescale)
        if q.denominator!=1 or not 5<=q<=49:continue
        count=int(q)
        for after in range(2,min(16,count-3)+1):
            before=count-after-1
            if before>32:continue
            sample=F(1+before,count)
            if F(3,5)<=sample<=F(4,5):
                result.append((prescale,before,after,sample))
    return result


def same_point(clock,rate):
    choices=[(a,b) for a in points(clock,1) for b in points(clock,rate) if a[-1]==b[-1]]
    if not choices:return {}
    a,b=min(choices,key=lambda pair:(abs(pair[0][-1]-F(2,3)),pair[1][0],pair[0][0]))
    return dict(nominal=a[:3],data=b[:3],sample=str(a[-1]))


def clocks():
    table=[]
    for name,reference,divider,multiplier,doubled in (
          ('earlier',32,4,29,6),('external40',40,8,31,4),('external30',30,4,31,6)):
        loop=F(reference,divider)
        vco=loop*multiplier
        cpu=2*vco/doubled
        need(4<=loop<=48 and 80<=vco<=400 and cpu<80 and cpu/2<40,'Clock parameters')
        choices=[('pll/'+str(x),vco/x) for x in range(2,33,2)]
        if name!='earlier':choices.append(('external',F(reference)))
        for origin,clock in choices:
            if clock>cpu:continue
            for rate in (2,4,5):
                pair=same_point(clock,rate)
                table.append(rounded(dict(source=name,loop=float(loop),vco=float(vco),
                    monitor_MHz=float(cpu),can_input=origin,can_MHz=float(clock),fast_Mbps=rate,
                    integer_nominal=int((clock/1).denominator==1),
                    integer_data=int((clock/rate).denominator==1),
                    match=int(bool(pair)),sample=pair.get('sample',''))))
    return table


def allocation():
    options=pins.functions()
    options['HFCLK_IN']=(10,)
    profiles=[]
    for name,clock in (('crystal',['HFXIN','HFXOUT']),('input',['HFCLK_IN'])):
        for midpoint in ('A1_0','A1_1'):
            roles=[*pins.CORE,*clock,midpoint]
            for share in (False,True):
                avoid=pins.BOOT-({15} if share else set())
                variants=list(pins.resolve(options,roles,pins.RESERVED|avoid))
                profiles.append(dict(source=name,midpoint=midpoint,allow_uart_rx=share,
                        count=len(variants),examples=variants[:1]))
    return profiles


# Shared PA functions in TI SLASEX6C pp. 11-12. Translate 32-pin numbers
# into the 48-pin PT package. Only include five extra PB roles on p. 13.
# This tests a particular candidate, never the number of possible designs.
TO_PT=(None,1,2,4,6,7,8,9,10,11,12,13,16,17,18,19,27,28,29,30,31,32,33,34,35,39,40,43,44,45,46,47,48)
MORE=dict(TIMG8_C0=20,TIMG8_C1=21,TIMG8_IDX=24,SPI0_PICO=36,SPI0_SCK=37)
PT=dict(A0_0=47,A0_1=46,A1_0=30,SWDIO=34,SWCLK=35,CLK_OUT=40,
        CAN_RX=28,CAN_TX=27,HFXIN=11,HFXOUT=12,SPI0_CS0=8,
        TIMA0_C0=16,TIMA0_C2=9,TIMA1_C0=32,TIMG12_C0=29,**MORE,
        **{'VREF+':43,'VREF-':39})


def large(locked=None):
    roles=[*pins.CORE,'HFXIN','HFXOUT','A1_0']
    forbid={TO_PT[p] for p in pins.BOOT | pins.RESERVED}
    pt={k:[TO_PT[p] for p in v] for k,v in pins.functions().items()}
    for k,v in MORE.items():pt[k].append(v)
    used=PT if locked is None else locked
    need(set(roles)==set(used) and len(TO_PT)==len(set(TO_PT))==33,'Package translation')
    need(list(pins.resolve(pt,roles,forbid,used))==[used],'PT allocation conflict')
    return dict(assignment=used,excluded=sorted(forbid),
                unassigned=sorted(set(range(1,49))-forbid-set(used.values())))


def extend(sample,reference,age):
    """Use a separately validated recent absolute sample to unwrap a counter."""
    need(all(type(x)==int for x in (sample,reference,age)) and
         0<=sample<=65535 and reference>=0 and 0<=age<32768,'Ambiguous stamp epoch')
    delta=(sample-reference+32768)%65536-32768
    need(abs(delta)<=age and reference+delta>=0,'Out of range stamp')
    return reference+delta


def rollover():
    events=0
    for step in (100,4000,8000,12000,16000):
        last=65400
        for _ in range(1000):
            time=last+step
            need(extend(time%65536,last,step)==time,'Timestamp wrap')
            events+=1
            last=time
    return events


def replay():
    # Keep the existing sensor alignment settings and timing constants.
    # Only the clock ratio changes. Reuse the workload of the nearest
    # existing nominal trace instead of claiming new winding samples.
    costs=cb.measured('quick')
    records=[]
    for s,n,work in cb.w.traces():
        if s.relative!=0. or s.period!=74:continue
        for offset in (-100,0,100):
            a=77.5*(1.+offset*1.e-6)/al.NOMINAL-1.
            c=al.Sync(a,-offset*1.e-6,s.period,s.marker)
            row=cb.schedule(c,n,work,*costs,4.,64)
            low=math.floor(c.f*(50.-2*al.JITTER)-2)
            high=math.ceil(c.f*(50.+2*al.JITTER)+2)
            start,stop=cb.w.serial(c)
            row.update(external_error_ppm=offset,main_error_ppm=-offset,low=low,high=high,
                       first=start,last=stop,center=c.center(work[0][0]),sample_gap=c.gap())
            need(3733<=low<=high<=4001 and 800<=start<=stop<=872,'Clock proposal')
            need(all(v>0 for k,v in row.items() if k.endswith('_left')),'Queue margin')
            records.append(rounded(row))
    return records


def verify(record=False):
    matrix=clocks()
    need(not any(r['integer_data'] for r in matrix if r['source']=='earlier' and r['fast_Mbps']==5),
         'Original divide should fail')
    for hz in (30,40):
        need(same_point(hz,5),'Missing direct input')
    need(not same_point(84,5) and same_point(84,4),'Motor rate choices')
    # ST G474 40/5 x 42 /2 or 30/5 x 56 /2 produces the same core speed.
    need(F(40,5)*42==F(30,5)*56==336,'Motor clock')
    pins_available=allocation()
    need([x['count'] for x in pins_available]==[0,0,0,3,0,1,0,19],'Reference conflict')
    results=replay()
    need(len(results)==12,'Timing coverage')
    recordset=dict(pins=pins_available,pt48=large(),points={str(hz):{str(x):same_point(hz,x) for x in (2,4,5)}
        for hz in (30,40,84)},time_samples=rollover(),table=data_hash(tab(matrix).encode()),
        replay=data_hash(tab(results).encode()),documents=DOCS,
        sources={k:digest(HERE/k) for k in ('network_clock.py','capture_budget.py',
            'width_budget.py','monitor_mux.py','reference/monitor-mux.csv',
            'evidence/staged.json','evidence/quick.json','evidence/alignment.json')})
    save(EVIDENCE/'network-clock.csv',tab(matrix),record)
    save(EVIDENCE/'network-clock.json',canonical(recordset),record)
    save(EVIDENCE/'clock-change.csv',tab(results),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
