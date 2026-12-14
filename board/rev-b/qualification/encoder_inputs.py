"""Trace terminated RS-422 inputs through two receivers into the module.

V5 cannot rely on an ideal voltmeter upstream of a one-bit receiver. Drive
possible digital outcomes at its output and keep an independent shaft record.
"""
from collections import defaultdict
from itertools import product
from pathlib import Path
import sys

from inventory import ROOT,ELEC,BOARD,digest,index,table,write,rows
from part_evidence import HERE,LIVE,need,observe,read,sets,verify_sha

# The board generator also defines a module named feedback.
sys.path[:0]=[str(ROOT),str(ROOT/'revb')]
try:
    from revb.feedback import Encoder,absolute
finally:
    del sys.path[:2]

RX='AM26LV32EIPWR'
END='ERJ-P08F1200V'
SERIES='RC0603FR-0747RL'
ESD='TPD2E007DCKR'
SOCKET='DF40C-60DS-0.4V(51)'
# TI SLLS849E p3, channels ordered A, B, index, independent serial data.
# Design assignment on the cable is positive contact first for each pair.
INPUTS={'A':(3,2,1,3),'B':(5,6,7,5),'Z':(7,10,9,11),'D':(5,14,15,13)}
# Independently reviewed module contact map. See module-check.csv for origin.
MAP={'A':('J2501',((24,'L3'),(26,'J1'),(28,'J2'),(30,'G4'))),
     'B':('J2502',((12,'H8'),(13,'F6'),(14,'H7'),(16,'G7')))}
CPR=4096
POLES=7
STEP=50  # microseconds. Synthetic reference frames in the V5 study.
START=1024


def routes(board,pins,connectors,locations):
    actual={(p['ref'],int(p['pin'])):p for p in pins if p['pin'].isdigit()}
    pads={(p['ref'],int(q['pin'])):q for p in board.values() for q in p['pads'] if q['pin'].isdigit()}
    ends=defaultdict(list)
    for row in pins:
        if '_RX_' in row['net'] or '_ENC_' in row['net'] or row['net'].startswith(('SENSA_IN_','SENSB_IN_')):
            ends[row['net']].append((row['ref'],row['pin']))
    sockets={(x['ref'],int(x['pin'])):x for x in connectors}
    need(len(sockets)==len(connectors)==120,'Socket population')
    def pin(ref,p,net,code):
        want=board[ref]
        contact=actual[ref,p]
        need(want['mpn']==contact['mpn']==code and not want['dnp'] and
             contact['net']==pads[ref,p]['net']==net and not net.startswith('unconnected-'),
             f'Wrong endpoint {ref}.{p}, expected {net} on {code}')
        return contact['observed']
    hold=[]
    for motor,start in [('A',1900),('B',2000)]:
        receiver='U'+str(start+9)
        for n,net in ((4,'3V3'),(8,'GND'),(12,'GND'),(16,'3V3')):
            pin(receiver,n,net,RX)
        socket,layout=MAP[motor]
        for i,(name,(positive,plus,minus,out)) in enumerate(INPUTS.items()):
            serial=name=='D'
            cable='J'+str(start+(2 if serial else 1))
            cable_order='BM'+('08' if serial else '12')+'B-GHS-TBT(LF)(SN)'
            guard='U'+str(start+3+i)
            term='R'+str(start+7+2*i)
            tail='R'+str(start+8+2*i)
            pin(guard,3,'GND',ESD)
            for j,letter in enumerate('PN'):
                net=motor+'_RX_'+name+letter
                pin(cable,positive+j,net,cable_order)
                role=pin(receiver,(plus,minus)[j],net,RX)
                need(role==str(i+1)+'AB'[j],'Reversed receiver')
                pin(guard,j+1,net,ESD)
                pin(term,j+1,net,END)
                need(len(ends[net])==4,'Additional input path on '+net)
            inner='SENS'+motor+'_IN_'+name
            need(pin(receiver,out,inner,RX)==str(i+1)+'Y','Wrong output')
            pin(tail,1,inner,SERIES)
            net=motor+'_ENC_'+name
            pin(tail,2,net,SERIES)
            need(len(ends[inner])==len(ends[net])==2,'Unexpected digital branch')
            n,ball=layout[i]
            contact=sockets[socket,n]
            need(pin(socket,n,net,SOCKET)==ball+'_B'+contact['bank'] and contact['ball']==ball and
                 contact['direction']=='input' and contact['constraint']==contact['required']==contact['observed']==net,
                 'Module contact mismatch '+net)
            assigned=[s for s in locations.splitlines() if '"'+net+'"' in s]
            need(assigned==[f'IO_LOC "{net}" {ball};'],'Wrong FPGA location '+net)
            hold.append(dict(axis=motor,channel=name,header=cable,positive=positive,negative=positive+1,
                   termination=term,termination_ohm=120,clamp=guard,receiver=receiver,positive_pin=plus,
                   negative_pin=minus,output_pin=out,series=tail,series_ohm=47,net=net,
                   socket=socket,contact=n,ball=ball,bank=contact['bank'],constraint=assigned[0],
                   voltage_validity_pin=False))
    return hold


def binary(n):
    # Independent phase functions. For increasing count, B rises first.
    return int(n%4 in (2,3)),int(n%4 in (1,2)),int(n%CPR==0)


def ready():
    e=Encoder(CPR)
    for n in range(START+1):
        e.pins(*binary(n))
    need(e.count==START and e.verify(absolute(0,START*16),0,0),'Synthetic stationary origin')
    return e


def exercise(kind,direction):
    e=ready()
    history=[]
    for i in range(1,17):
        now=i*STEP
        real=START
        seen=START
        if kind in ('moving','reverse_wires','silent_AB','short_A'):
            real+=i*direction
            seen=real
        if kind=='idle_open':
            # An unplugged cable is permitted to produce exactly the previous bits.
            # Set this outcome directly. No analog validity signal reaches this pin.
            seen=START
        if kind=='silent_AB':
            seen=START
        if kind in ('false_count','one_count','eight_counts','loss_both'):
            seen+=direction*(i if kind in ('false_count','loss_both') else min(i,1 if kind=='one_count' else 8))
        a,b,z=binary(seen)
        if kind=='reverse_wires':
            a,b=b,a
        if kind=='short_A':
            a=0
        if kind=='two_edges':
            a=b=1
        if kind=='false_index':
            z=1
        e.pins(a,b,z)
        packet=absolute(now,(real%CPR)*16)
        if kind=='crc':
            packet=packet[:-1]+bytes([packet[-1]^1])
        if kind=='replay':
            packet=absolute(0,START*16)
        if kind not in ('silent_D','loss_both'):
            e.verify(packet,now,0)
        allowed=e.reference_ready(now)
        history.append(dict(case=kind,direction=direction,time_us=now,true_count=real,pin_A=a,pin_B=b,pin_Z=z,
              estimate=e.count,error_counts=e.count-real,error_electrical_deg=(e.count-real)*360*POLES/CPR,
              reference_received=kind not in ('silent_D','loss_both'),ready=allowed,fault=e.error or ''))
        if e.error:break
    return history


def idle(low_supply=3.2,high_supply=3.3):
    """Proposed bias only. Lump receiver as 4 kΩ across the pair for sensitivity.

    4 kΩ is TI's one-input test with the other grounded, not a guarantee of
    differential behavior. External drive estimates require a real transmitter.
    """
    values=[]
    for bias in (0,1000,820,750,680,620,560,510,470):
        for supply,rt,rb,rin in product((low_supply,high_supply),(118.8,121.2),(.99,1.01),(4000,17000)):
            shunt=1/(1/rt+1/rin)
            if bias:
                series=2*bias*rb
                voltage=supply*shunt/(series+shunt)
                dc=supply/(series+shunt)
                worst=(supply+2.)/series
            else:
                voltage=dc=worst=0.
            values.append(dict(bias_each_ohm=bias,supply_V=supply,termination_ohm=rt,bias_factor=rb,
                  equivalent_input_ohm=rin,estimated_idle_mV=voltage*1e3,above_200mV=voltage>=.2,
                  imbalance_to_200mV_mA=max(0.,(voltage-.2)*(1/shunt+(1/series if bias else 0.)))*1e3,
                  assumed_sink_mA_2V=1e3*(2/shunt+worst),eight_pairs_mW=8e3*dc*supply))
    return values


def run(folder=LIVE):
    rev,_=observe(folder)
    files=[Path(__file__),HERE/'changes.json',ELEC/'module-locations.cst',ROOT/'revb/feedback.py',
           ROOT/'revb/control.py',ROOT/'revb/rtl/pair.sv',HERE/'module_audit.py']
    files.extend(folder/k for k in ['module-check.json','module-check.csv','board.json',
                                    'observed-pins.csv','ti.json','devices.json','chip-sources.json'])
    board=read(folder/'board.json')
    sub=read(folder/'module-check.json')
    need(sub['board_sha256']==rev and sub['constraints_sha256']==digest(ELEC/'module-locations.cst'),
         'Stale module map')
    route=routes(board,rows(folder/'observed-pins.csv'),rows(folder/'module-check.csv'),
                 (ELEC/'module-locations.cst').read_text())
    tex=read(folder/'ti.json')['devices']
    other=read(folder/'devices.json')
    for doc in [tex[RX]['source'],tex[ESD]['source'],read(folder/'chip-sources.json')[SERIES],
                other['files'][other['devices'][END]['sources'][0]],read(HERE/'changes.json')['20210112002']]:
        f=ROOT/doc['path']
        verify_sha(f,doc['sha256'])
        files.append(f)
    verdict=[]
    trace=[]
    cases=('hold','idle_open','moving','false_count','one_count','eight_counts','silent_AB','reverse_wires',
           'short_A','two_edges','false_index','silent_D','loss_both','replay','crc')
    for case,direction in product(cases,(-1,1)):
        history=exercise(case,direction)
        trace.extend(history)
        final=history[-1]
        passed=[abs(x['error_counts']) for x in history if x['ready']]
        fault=final['fault']
        verdict.append(dict(case=case,direction=direction,samples=len(history),
                     largest_accepted_error_counts=max(passed,default=0),
                     first_fault=fault,first_fault_us=final['time_us'] if fault else '',
                     valid_at_end=final['ready'],independent_reference='same shaft, synthetic'))
    need(len(route)==8 and len(verdict)==30,'Incomplete encoder study')
    for case,at in {'hold':'','idle_open':'','moving':'','one_count':'','eight_counts':'','false_count':450,'reverse_wires':250,
                    'silent_AB':450,'silent_D':150,'loss_both':150,'two_edges':50,'crc':50,'replay':50}.items():
        need([v['first_fault_us'] for v in verdict if v['case']==case]==[at,at],'Unexpected V5 response '+case)
    dc=idle()
    need(all(v['largest_accepted_error_counts']==8 for v in verdict if v['case']=='eight_counts'),
         'Review the disagreement limit')
    need(not any(v['above_200mV'] for v in dc if v['bias_each_ohm']==1000) and
         all(v['above_200mV'] for v in dc if v['bias_each_ohm']==680),'Review bias corners')
    hashes={}
    for key,data in [('input-paths',route),('receiver-trace',trace),('receiver-cases',verdict),('input-bias',dc)]:
        p=folder/(key+'.csv')
        table(p,data)
        hashes[p.name]=digest(p)
    summary=dict(routes=len(route),cases=len(verdict),faults=sum(bool(v['first_fault']) for v in verdict),
                 counts_per_rev=CPR,pole_pairs=POLES,sample_period_us=STEP,
                 maximum_accepted_error_counts=max(v['largest_accepted_error_counts'] for v in verdict))
    write(folder/'receiver.json',dict(board_sha256=rev,inputs={str(p.relative_to(ROOT)):digest(p) for p in files},
        files=hashes,provisional=summary,fpga_decoder_connected=False))
    print(summary)


if __name__=='__main__':
    run()
