"""Estimate the supply at every directly powered IC, oscillator and FPGA socket.

Read the stated pin pairs from manufacturer pin maps. Probe individual lands
in the solved PCB, keeping the primary loads, paths and return currents.
Use no common-ground or package-short approximation between separate points.
"""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
import math

from inventory import OUT,BOARD,table,digest,write
import ti
from rail_caps import stages
from guard_screen import actual,shifted,window
from loads import ref
from metal import Cache,FOLDER
from rail_result import states
import rails


@dataclass(frozen=True)
class Range:
    """Supply pins, relevant ground pins, operating range and absolute ceiling, V."""
    power:tuple
    grounds:tuple
    low:float
    high:float
    ceiling:float
    source:str
    note:str=''


def spec(p,g,lo,hi,cap,source='',note=''):
    pins=lambda a:(a,) if isinstance(a,int) else tuple(a)
    return Range(pins(p),pins(g),lo,hi,cap,source,note)


def book():
    """TI electrical limits from the specified ratings pages in ti.SPECS.

    Include the exposed pad where the maker calls for connection to ground.
    Treat isolated outputs separately. Model input rail only on buck regulators.
    """
    d={}
    def add(m,*a):
        d.setdefault(m,[]).append(spec(*a))
    add('ADS7038IRTER',7,(9,17),2.35,5.5,5.5)
    add('ADS7038IRTER',10,(9,17),1.65,5.5,5.5)
    for m in ('AM26LV31EIPWR','AM26LV32EIPWR'):
        add(m,16,8,3.,3.6,6.)
    for m in ('AMC1306M05DWVR','AMC23C12DWVR'):
        add(m,8,5,2.7,5.5,6.5)
    add('DP83825IRMQR',19,(9,21,25),3.,3.6,4.)
    add('INA240A1PWR',5,4,2.7,5.5,6.)
    add('ISO1042DWR',1,(2,8),2.25,5.5,6.)
    add('LM2901BIPWR',3,12,2.,36.,38.)
    add('LM2903BIDR',8,4,2.,36.,38.)
    for m in ('LM5013DDAR','LM5164DDAR'):
        add(m,2,(1,9),6.,100.,100.)
    add('REF3425IDBVR',4,(1,2),3.,12.,13.,'ref34 pp5,7',
        '2.5 V plus 0.5 V maximum dropout at 10 mA. Check actual load and tolerance.')
    for number in ('08','11','14','21','27','32','74'):
        add('SN74HCS'+number+'PWR',14,7,2.,6.,7.)
    add('SN74HCS165PWR',16,8,2.,6.,7.)
    add('SN74LVC1G123DCTR',8,4,1.65,5.5,6.5)
    add('SN74LVC244APWR',20,10,1.65,3.6,6.5)
    add('TPS628303KRZER',1,2,2.25,5.5,6.)
    add('TLV9064IPWR',4,11,1.8,5.5,6.)
    add('TPS2553DBVR',1,2,2.5,6.5,7.)
    add('TPS3700DDCR',5,2,1.8,18.,20.)
    add('TPS3808G33DBVR',6,2,1.7,6.5,7.)
    add('TPS62933DRLR',3,4,3.8,30.,32.)
    add('UCC14141QDWNRQ1',(6,7),(1,2,5,*range(8,19)),8.,18.,32.,'ucc14141-q1 p6',
        'Steady state. Startup must also clear undervoltage lockout.')
    add('UCC21750DWR',15,9,3.,5.5,6.)
    add('UCC21750DWR',5,3,13.,33.,36.)
    add('2EDN8534FXTMA1',6,3,4.5,20.,22.,'2edn8534f-en pp13,15',
        'Apply 8.6 V rising start in addition to the family supply range.')
    add('25LC256-I/SN',8,4,2.5,5.5,6.5,'25lc256 pp1–2')
    add('SIT1602BI-22-33E-25.000000D',4,2,2.97,3.63,4.,'sit1602B pp1,3')
    pages={m:n+' pp'+','.join(str(i) for i in sorted({a,b}))
           for m,n,_,_,_,_,a,b,_ in ti.SPECS}
    return {m:[Range(r.power,r.grounds,r.low,r.high,r.ceiling,r.source or pages[m],r.note)
               for r in blocks] for m,blocks in d.items()}


SOCKET='DF40C-60DS-0.4V(51)'
IO=('gowin_ds1103e pp54–55,66','LVCMOS33 design target at socket. Internal module wiring drop excluded.')
FIVE=('5 V input scenario','Provisional ±5% target only. Confirm module input range and rail ownership.')
SOCKETS={
    'SOM.J1':[spec((24,26,29,31),(1,2,15,27,28,45,50,59,60),3.135,3.465,3.75,*IO)],
    'SOM.J2':[spec((2,4),(1,19,29,35,41,47,53,59),3.135,3.465,3.75,*IO),
              spec((52,54,56,58,60),(1,19,29,35,41,47,53,59),4.75,5.25,None,*FIVE)]
}
NETS=(*stages,'GND','LINK')


def pairs(data):
    book_by_code=book()
    for r,t in sorted(data.items()):
        m=t['mpn']
        k=t['function']
        contacts={int(p['pin']):p['net'] for p in t['pads'] if p['pin'].isdigit()}
        checks=SOCKETS[k] if m==SOCKET else book_by_code.get(m,[])
        if r[0] in 'UY' and not checks and (set(contacts.values())&set(NETS)-{'GND'}):
            raise ValueError(f'Missing rail specification for {r} {m}')
        for check in checks:
            for pin in check.power:
                net=contacts[pin]
                if m=='UCC21750DWR' and pin==5 and k.endswith('.DRVH'):
                    assert net==k[:2]+'_FLOAT' and contacts[3]==k[:2]+'_SW'
                    continue
                for g in check.grounds:
                    if net not in set(NETS)-{'GND'} or contacts[g]!='GND' or ref(k,pin)!=f'{r}.{pin}':
                        raise ValueError(f'Invalid supply map {r} {m} {pin} {g} {net}')
                    yield r,k,m,net,pin,g,check


def extra_pins(items):
    points=defaultdict(set)
    for r,k,m,net,pin,g,check in items:
        points[net].add(f'{r}.{pin}')
        points['GND'].add(f'{r}.{g}')
    return points


def shifts(op,config):
    """DC rail changes, mV. Assume fixed load currents around the 48 V solution.

    For the input rail, compare 24 and 50.4 V scenarios plus the 60.3 V
    stress point. Internal rails use latest possible low and high alarms.
    A motor power veto leaves these circuits connected.
    """
    out={'LINK':(-24000.,2400.,None,12300.)}
    for net,st in stages.items():
        off=[shifted(op,config,net,s) for s in (-1,1)]
        guard=[window(config,net,e,s,op)-op.get(net,st.top)
               for e,s in (('L',-1),('H',1))]
        out[net]=(*off,*guard)
    return out


def measurements(db,items):
    config=actual()
    rows={}
    for op in db:
        changes=shifts(op,config)
        for r,k,m,net,p,g,lim in items:
            v=op.get(net,k,p)-op.gnd(k,g)
            values=tuple(.001*(v+t) if t is not None else None for t in changes[net])
            if not all(x is None or math.isfinite(x) for x in values) or values[0]>values[1]:
                raise ValueError(f'Invalid solution at {r}.{p} to {g}')
            key=(r,p,g,op.case,op.name)
            assert key not in rows
            rows[key]=values
    return rows


def compare(previous,current):
    """Maximum change, mV, over every common pin, scenario and corner."""
    if not previous or not previous.keys()<=current.keys():
        raise ValueError('Lost probe coverage')
    result=[]
    for key,old in previous.items():
        new=current[key]
        if len(old)!=len(new) or any((x is None)!=(y is None) for x,y in zip(old,new)):
            raise ValueError('Changed scenario')
        result.append((1000.*max(abs(x-y) for x,y in zip(old,new) if x is not None),key))
    return max(result)


def results(rows,items):
    groups=defaultdict(list)
    for (r,p,g,load,event),values in rows.items():
        groups[r,p,g].append((values,load+' '+event))
    for r,k,m,net,p,g,lim in items:
        group=groups[r,p,g]
        def pick(field):
            result=[(v[field],label) for v,label in group if v[field] is not None]
            if not result:
                return None,''
            return (min if field%2==0 else max)(result)
        (lo,a),(hi,b),(fl,c),(fh,d)=map(pick,range(4))
        threshold=8.6 if m=='2EDN8534FXTMA1' else lim.low
        minimum=min(lo-threshold,lim.high-hi)
        abnormal=[]
        if fl is not None and fl<threshold:
            abnormal.append('below operating')
        if fh>lim.high:
            abnormal.append('above operating')
        if lim.ceiling is None:
            abnormal.append('absolute unknown')
        elif fh>lim.ceiling:
            abnormal.append('above absolute')
        yield dict(reference=r,mpn=m,function=k,rail=net,supply=p,ground=g,
                   normal_min_V=round(lo,7),low_case=a,normal_max_V=round(hi,7),high_case=b,
                   operating_min_V=lim.low,screen_min_V=threshold,operating_max_V=lim.high,
                   normal_margin_mV=round(minimum*1000.,5),normal_inside=minimum>=0.,
                   lower_alarm_V=None if fl is None else round(fl,7),low_fault_case=c,
                   upper_alarm_or_event_V=round(fh,7),high_fault_case=d,absolute_max_V=lim.ceiling,
                   fault_review=' / '.join(abnormal) or 'within DC comparison',
                   cases=len(group),source=lim.source,note=lim.note)


def cause(base,contact,case,stage):
    """Decompose the change in a converter's absolute output, in mV."""
    def select(source):
        row,=[op for op in source if (op.case,op.name)==case]
        return row
    s=stages[stage]
    one,two=select(base),select(contact)
    g=two.gnd(s.control,s.ctl_pin)-one.gnd(s.control,s.ctl_pin)
    b=two.gnd(s.low,2)-one.gnd(s.low,2)
    calc=g+(g-b)*s.ratio
    seen=two.get(stage,s.top)-one.get(stage,s.top)
    if abs(calc-seen)>1.e-7:
        raise ValueError('Feedback shift not explained')
    return dict(rail=stage,load=case,controller_mV=g,feedback_return_mV=b,
                ratio=s.ratio,calculated_mV=calc,observed_mV=seen)


def run(folder,solve=False,settings=(.07,.05),*,sense=False):
    c=Cache()
    sha=c.header['sha256']
    report=json.loads((folder/'reconciliation.json').read_text())
    assert sha==report['board_sha256'] and not report['mismatches']
    items=list(pairs(json.loads((folder/'board.json').read_text())))
    points=extra_pins(items)
    assert set(points)==set(NETS)
    test=OUT/'probe'
    sample=OUT/'sample'
    assert len({test,sample,FOLDER})==3
    prev=probe_prev=None
    meta=[]
    for h in settings:
        if solve:
            for net in NETS:
                rails.run(c,net,h,test,extra=points[net])
        if solve or sense:
            for net in NETS:
                rails.run(c,net,h,sample,observe=points[net])
        path=f'dc/{h:g}/rails'
        trial=list(states(test/path,sha,True))
        db=list(states(sample/path,sha,True))
        base=list(states(FOLDER/path,sha,True))
        common=[a for a in items if ref(a[1],a[4]) in base[0].pin[a[3]]
                and ref(a[1],a[5]) in base[0].pin['GND']]
        now=measurements(db,items)
        assert len(db)==len(base)==len(trial)==38
        flat=measurements(trial,items)
        original=measurements(base,common)
        same=compare(original,now)
        changed=compare(original,flat)
        contrast=compare(now,flat)
        sources=[cause(base,trial,changed[1][3:],stage) for stage in stages]
        numerical=compare(prev,now) if prev is not None else None
        contact_delta=compare(probe_prev,flat) if probe_prev is not None else None
        print('Extra contact change mV',changed,'observed vs contact',contrast,'mesh',contact_delta)
        print(h,'primary common probes',len(common),'largest mV change',same,'mesh change mV',numerical)
        meta.append(dict(h_mm=h,common=len(common),primary_delta_mV=same,refinement_delta_mV=numerical,
                         contact_vs_primary_mV=changed,contact_vs_readonly_mV=contrast,
                         contact_status='disagreement' if changed[0]>=.5 else 'within 0.5 mV',
                         contact_mesh_mV=contact_delta,contact_feedback=sources,
                         files={tag+'/'+p.name:digest(p) for tag,root in (('base',FOLDER),('probe',test),('sample',sample))
                                for p in sorted((root/path).glob('*')) if p.stem in NETS}))
        prev,probe_prev=now,flat
    result=list(results(now,items))
    alternate=list(results(flat,items))
    maxima=defaultdict(float)
    for key,data in now.items():
        d=max(abs(x-y)*1000. for x,y in zip(data,flat[key]) if x is not None)
        maxima[key[:3]]=max(maxima[key[:3]],d)
    for item,ideal in zip(result,alternate,strict=True):
        key=tuple(item[k] for k in ('reference','supply','ground'))
        assert key==tuple(ideal[k] for k in ('reference','supply','ground'))
        item.update(contact_margin_mV=ideal['normal_margin_mV'],contact_max_delta_mV=round(maxima[key],6),
                    contact_alarm=ideal['fault_review'],contact_agrees=maxima[key]<.5)
    table(folder/'local-rails.csv',result)
    table(folder/'contact-rails.csv',alternate)
    write(folder/'local-rails.json',dict(sha256=sha,settings=meta,states=len(db),
            interval_mV=.5,contact_disagreements=sum(not q['contact_agrees'] for q in result),
            probes=len(items),rows=len(now),covered=sorted({i[0] for i in items}),
            codes=sorted({i[2] for i in items})))
    for net in stages.keys()|{'LINK'}:
        portion=[v for v in result if v['rail']==net]
        worst=min(portion,key=lambda v:v['normal_margin_mV'])
        print(net,len(portion),'pairs, span V',min(v['normal_min_V'] for v in portion),
              max(v['normal_max_V'] for v in portion),'worst mV',worst['normal_margin_mV'],
              worst['reference'],worst['supply'],worst['ground'],
              'fault review',sorted({v['fault_review'] for v in portion}))
    assert all(v['normal_inside'] for v in result+alternate),'Investigate operating voltage'
    assert numerical is not None and numerical[0]<.5,'Resolve local mesh sensitivity'
    assert contact_delta is not None and contact_delta[0]<.5,'Resolve contact mesh sensitivity'
    assert same[0]<.5,'Read-only probe changed solution'
    if contrast[0]>=.5:
        print('DISAGREEMENT. The ideal metal and bare land models differ by more than 0.5 mV.')
        print('Compare both margins. Check solder coverage, package resistance and feedback returns.')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--solve',action='store_true')
    p.add_argument('--sense',action='store_true',help='reuse ideal contacts, recompute bare lands')
    args=p.parse_args()
    run(OUT/'live',args.solve,sense=args.sense)
