"""Does the supervisor release and what does each receiver see during configuration?

Compare the fitted divider to uninstalled options on the same solved copper.
Voltage is mV, current µA, resistance kΩ. These are powered static cases.
A load imposed after arming cannot prevent the initial release of reset.
"""
from dataclasses import dataclass
from pathlib import Path

from inventory import ROOT,DESIGN,OUT,BOARD,digest,write,table
from startup_probes import BASE,paths,GRIDS
from part_evidence import LIVE,need,read,verify_sha,sets
from divider_choice import actual,shifted,stages,states,OPTIONS,predicted,study

SENSE=3070.
FALL=SENSE*1.015
RISE=FALL*1.025
ADDITIVE=FALL+.025*SENSE
RES_HIGH=1.01*1.01
RES_LOW=.99*.99
GOWIN={
 'ds1103e':'109265254224924a2a5d662933fbcfbb95f8248535af8f0e64c863c1a48d78f0',
 'ug987e':'68e729c821c35720d9bbb7cef4e05ad587dd66e2173b5a6b4703a47e873c6459',
 'ug985e':'b4a868383b3785ef67113a72cbae8285df808680136bfed7017787c284a00795'}
TI={'DP83825IRMQR','SN74LVC244APWR','SN74HCS27PWR','SN74HCS08PWR','SN74HCS21PWR',
    'SN74LVC1G123DCTR','TPS3808G33DBVR','TPS628303KRZER'}
PULLS={'user_none':0.,'weak':50.,'configuration':150.,'strong_error':400.}
GROUNDS={'SN74HCS27PWR':(7,),'SN74HCS08PWR':(7,),'DP83825IRMQR':(9,21,25),
         'SN74LVC244APWR':(10,)}
MARGIN={'strap':600.,'management':800.,'enable':800.,'PWM':550.}
# The PWM test uses the smallest listed VT- at 2 V for comparison only.
# Neither 3.3 V nor a fast transient is specified by this number.


@dataclass(frozen=True)
class Node:
    ref:str
    net:str
    family:str
    ohms:float
    receivers:tuple
    leak_uA:float
    int_pd:bool
    port:str


def ends(board,net):
    return {k+'.'+p['pin'] for k,r in board.items() for p in r['pads'] if p['pin'] and p['net']==net}


def inputs(board):
    def check(k,code,nets):
        p=board[k]
        actual=[next(t['net'] for t in p['pads'] if t['pin']==str(i+1)) for i in range(len(nets))]
        need(p['mpn']==code and not p['dnp'] and actual==nets,'Boot path '+k)
    check('R1501','RC0603FR-0710KL',['3V3','POR_OK'])
    check('R2618','RC0603FR-071KL',['POR_OK','READ_POR_OK'])
    check('U1501','TPS3808G33DBVR',['POR_OK','GND','3V3','unconnected-(U1501-CT-Pad4)','3V3','3V3'])
    check('R903','RT0603BRD0756K2L',['3V3','DC_FB33'])
    check('R904','RT0603BRD0710K2L',['DC_FB33','GND'])
    sets(ends(board,'POR_OK'),'U1501.1 R1501.2 U1503.3 U1504.3 U1604.1 U1704.1 U2401.5 R2618.1'.split(),'Reset loads')
    sets(ends(board,'READ_POR_OK'),['J2502.54','R2618.2'],'Reset readback')
    for ref,code in (('U1503','SN74LVC1G123DCTR'),('U1504','SN74LVC1G123DCTR'),
                     ('U1604','SN74HCS21PWR'),('U1704','SN74HCS21PWR'),('U902','TPS628303KRZER')):
        need(board[ref]['mpn']==code and not board[ref]['dnp'],'Reset path '+ref)
    nodes=[]
    def add(ref,net,family,value,receivers,series='',port=''):
        code={2490:'2K49',2200:'2K2',4700:'4K7'}[value]
        check(ref,'RC0603FR-07'+code+'L',[net,'GND'])
        expected=[ref+'.1',*receivers]
        if series:
            check(series,'RC0603FR-0733RL',[net+'_SRC',net])
            expected.append(series+'.2')
            sets(ends(board,net+'_SRC'),[port,series+'.1'],'Before series '+net)
        else:
            expected.append(port or 'TP2401.1')
        sets(ends(board,net),expected,'Pull-down loads '+net)
        if port:
            need(board[port.split('.')[0]]['mpn']=='DF40C-60DS-0.4V(51)','Missing module')
        codes=sorted(board[r.split('.')[0]]['mpn'] for r in receivers)
        need(codes=={'strap':['DP83825IRMQR'],'management':['DP83825IRMQR'],
                     'PWM':['SN74HCS08PWR','SN74HCS27PWR'],'enable':['SN74LVC244APWR']}[family],
             'Unexpected input family '+net)
        need(all(not board[r.split('.')[0]]['dnp'] for r in receivers),'Unpopulated input '+net)
        terminals=tuple(f'{r.split(".")[0]}.{pin}' for r in receivers
                       for pin in GROUNDS[board[r.split('.')[0]]['mpn']])
        leak={'strap':15.,'management':15.,'PWM':2.,'enable':20.}[family]
        nodes.append(Node(ref,net,family,value,terminals,leak,family in ('strap','management'),port))
    for i,(net,pin,j) in enumerate([('RX_D1',17,35),('RX_D0',18,37),('CRS_DV',20,39),
                                    ('RX_ER',22,41),('CLK50',2,51),('LINK_LED',4,None)]):
        add(f'R{2404+i}',net,'strap',2490,[f'U2401.{pin}'],port=f'J2502.{j}' if j else '')
    ports={}
    for k in ('J2501','J2502'):
        for p in board[k]['pads']:
            if p['pin'] and p['net'] not in ('GND','3V3','5V'):
                ports[p['net']]=k+'.'+p['pin']
    add('R2414','TX_EN','management',2200,['U2401.1'],'R2410',ports['TX_EN_SRC'])
    add('R2415','MDC','management',4700,['U2401.16'],'R2413','J2502.33')
    for i,(net,pin) in enumerate(zip(('A_LIVE','B_LIVE','ARM_REQ','A_REL_CMD','B_REL_CMD','SCAN_CLK_SRC'),
                                      (2,4,6,8,11,13),strict=True)):
        net='MOD_'+net
        add(f'R{2601+i}',net,'enable',2200,[f'U2601.{pin}'],port=ports[net])
    for i,leg in enumerate(('AU','AV','AW','BU','BV','BW')):
        for j,suffix in enumerate('HL'):
            net=leg+'_PWM'+suffix
            quiet=(1,2,13,3,4,5)[(2*i+j)%6]
            receivers=[f'U{i+1}07.{(1,9)[j]}',f'U{1505+i//3}.{quiet}']
            add(f'R{i+1}{24+2*j}',net,'PWM',2200,receivers,f'R{2623+2*i+j}',ports[net+'_SRC'])
    need(len({n.ref for n in nodes})==26 and len({n.port for n in nodes})==26,'Duplicate configuration path')
    return nodes


def voltages(op,rt,rb,config):
    st=stages['3V3']
    delta=op.get('3V3','PROOF.RST',5)-op.gnd('PROOF.RST',2)-op.get('3V3',st.top)
    g=op.gnd(st.control,st.ctl_pin)
    d=op.gnd(st.low,2)
    answer={}
    for side,label in ((-1,'low'),(0,'nominal'),(1,'high')):
        v=predicted(rt,rb,g,d,side)+delta
        if rt==config.feedback and abs(rt/rb-st.ratio)<1.e-9:
            expected=op.get('3V3','PROOF.RST',5)-op.gnd('PROOF.RST',2)
            if side:
                expected+=shifted(op,config,'3V3',side)
            need(abs(v-expected)<1.e-6,'Mismatch at supervisor sense input')
        answer[label+'_mV']=v
    return dict(load=op.case,case=op.name,upper_kohm=rt,lower_kohm=rb,**answer,
            rising_mV=answer['low_mV']-RISE,additive_mV=answer['low_mV']-ADDITIVE,
            falling_mV=answer['low_mV']-FALL)


def divider(db,h):
    options=[]
    voltage=[]
    config=actual()
    for p in OPTIONS+[(56.2,10.,'Reuse R903 with another common value')]:
        r=study(db,config,*p)
        obs=[dict(mesh=h,**voltages(op,p[0],p[1],config)) for op in db]
        voltage.extend(obs)
        lo=min(obs,key=lambda q:q['low_mV'])
        idle=min(q['rising_mV'] for q in obs if q['case']=='idle')
        margin=min(idle,lo['falling_mV'],r['smallest_margin_mV'])
        options.append(dict(mesh=h,**r,idle_release_mV=idle,running_hold_mV=lo['falling_mV'],
                    running_restart_mV=lo['rising_mV'],running_case=lo['case'],including_reset_mV=margin))
    need(sum(v['installed'] for v in options)==1,'Installed pair')
    return voltage,options

def level(ext,internal,offset_uA,delta_mV):
    """Ext bottom is delta_mV above the receiver return."""
    need(ext>0. and internal>=0.,'Bias resistor')
    return (offset_uA+delta_mV/ext)/(1./ext+(1./internal if internal else 0.))


def pulls(db,nodes,h):
    for n in nodes:
        ground=n.ref+'.2'
        for name,drive in PULLS.items():
            source=(drive+10. if n.port else 0.)+n.leak_uA
            for op in db:
                return_mV,contact=max((op.pin['GND'][ground]-op.pin['GND'][pin],pin) for pin in n.receivers)
                drop=n.ohms*.001*RES_HIGH
                high=level(drop,0.,source,return_mV)
                answer=level(drop,13. if n.int_pd else 0.,source,return_mV)
                need(high>=answer>0.,'Review return polarity or loading')
                threshold=MARGIN[n.family]
                yield dict(mesh=h,ref=n.ref,net=n.net,family=n.family,port=n.port,mode=name,
                           load=op.case,case=op.name,receiver=contact,return_mV=return_mV,source_uA=source,
                           external_kohm=drop,pin_mV=answer,external_only_mV=high,compare_mV=threshold,
                           margin_mV=threshold-answer,external_only_margin_mV=threshold-high,
                           max_external_kohm_at_limit=(threshold-return_mV)/source)


def reset_sink(pull,phy,vol,external=10.,internal=8.,module=160.):
    # Both resistors terminate at U1501's drain. The PHY pull-up supply
    # uses FB2401.1 before its DC loss, on the higher side. Endpoint leakage
    # bounds are study inputs, not guarantees between the specified points.
    return ((pull-vol)/(external*RES_LOW)+(phy-vol)/internal+module+15.+2.+2.)


def reset_levels(db,h):
    config=actual()
    for op in db:
        offset=shifted(op,config,'3V3',1)
        zero=op.gnd('PROOF.RST',2)
        pull=op.pin['3V3']['R1501.1']-zero+offset
        phy=op.pin['3V3']['FB2401.1']-zero+offset
        observed=max((zero-op.pin['GND'][k],k) for k in ('U1503.4','U1504.4','U1604.7',
                         'U1704.7','U2401.9','U2401.21','U2401.25'))
        for state,module in (('configuration',160.),('strong_error',410.),('driven_high_error',0.)):
            def total(v):
                into=max(0.,(3465.-v)/(1.*RES_LOW)) if state=='driven_high_error' else module
                return reset_sink(pull,phy,v,module=into)
            load=total(400.)
            yield dict(mesh=h,load=op.case,case=op.name,module=state,pull_mV=pull,bead_input_mV=phy,
                      at_400_uA=load,at_zero_uA=total(0.),sink_margin_uA=1000.-load,
                      absolute_margin_at_zero_uA=5000.-total(0.),worst_receiver=observed[1],
                      worst_receiver_mV=400.+observed[0],voltage_qualified=load<=1000.)


def timing(v,ramp_95_us):
    need(v>SENSE*.985 and 0.<ramp_95_us<50000.,'Reset not certain')
    full=ramp_95_us/.95
    at_clock=full*2970./v
    earliest=full*SENSE*.985/v+12000.
    latest=full*RISE/v+28000. if v>=RISE else None
    # Conservative access start measured from the beginning of the local
    # digital supply ramp. AVDD lag is a separate measured prerequisite.
    time=max(full+50000.,latest+2000.) if latest is not None else None
    return dict(supply_mV=v,ramp_to_95_us=ramp_95_us,linear_full_us=full,
                clock_start_by_us=at_clock+5000.,first_release_us=earliest,
                last_release_us=latest,clock_setup_margin_us=earliest-at_clock-5100.,
                reset_low_after_ramp_us=earliest-full,access_no_lag_us=time,
                linear_ramp_margin_us=full-500.)


def files_and_board():
    rev=digest(BOARD)
    rec=read(BASE/'probes.json')
    need(rec['board_sha256']==rev,'Refresh startup pins')
    inputs=[BASE/'probes.json',Path(__file__).resolve(),LIVE/'ti.json',LIVE/'devices.json',
            DESIGN/'qualification/divider_choice.py',DESIGN/'fields/guard_screen.py']
    for k,h in rec['inputs'].items():
        verify_sha(ROOT/k,h)
        inputs.append(ROOT/k)
    devices=read(LIVE/'ti.json')['devices']
    for k in sorted(TI):
        item=devices[k]['source']
        verify_sha(ROOT/item['path'],item['sha256'])
        inputs.append(ROOT/item['path'])
    book=read(LIVE/'devices.json')['files']
    for k,item in book.items():
        if k=='sit1602B':
            verify_sha(ROOT/item['path'],item['sha256'])
            inputs.append(ROOT/item['path'])
    need(any('sit1602' in str(k).lower() for k in inputs),'Oscillator timing source')
    for key,h in GOWIN.items():
        file=ROOT/('docs/datasheets/gowin_'+key+'.pdf')
        verify_sha(file,h)
        inputs.append(file)
    board=read(LIVE/'board.json')
    need(board['Y2401']['mpn']=='SIT1602BI-22-33E-25.000000D' and
         board['FB2401']['mpn']=='BLM21PG221SN1D','Reference clock and bead')
    return rev,board,{str(f.relative_to(ROOT)):digest(f) for f in set(inputs)}


def results(board,db,h):
    nodes=inputs(board)
    supply,trade=divider(db,h)
    selected=next(v for v in trade if v['installed'])
    idle=[r for r in supply if r['case']=='idle' and r['upper_kohm']==selected['upper_kohm'] and
                                          r['lower_kohm']==selected['lower_kohm']]
    need(len(idle)==2,'Idle load selection')
    ramp=[dict(mesh=h,load=r['load'],side=k,**timing(r[k+'_mV'],t)) for r in idle
          for k in ('low','nominal','high') for t in (530.,1300.)]
    return {'startup-voltages':supply,'startup-dividers':trade,'startup-ramp':ramp,
            'startup-pulls':list(pulls(db,nodes,h)),'startup-reset':list(reset_levels(db,h))}


def run():
    rev,board,src=files_and_board()
    cases=[results(board,list(states(BASE/paths(h),rev,True)),h) for h in GRIDS]
    files={}
    delta={}
    for key in cases[0]:
        rows=[]
        for a,b in zip(cases[0][key],cases[1][key],strict=True):
            for k,v in a.items():
                if k.endswith('_mV'):
                    delta[key]=max(delta.get(key,0.),abs(v-b[k]))
                elif k in ('case','load','mode','module','ref','upper_kohm','lower_kohm'):
                    need(v==b[k],'Wrong condition on repeat '+key)
            rows.extend((a,b))
        path=LIVE/(key+'.csv')
        table(path,rows)
        files[path.name]=digest(path)
    values=cases[-1]
    bias=values['startup-pulls']
    need(len(bias)==38*26*4 and len(values['startup-reset'])==114,'Startup coverage')
    report=dict(board_sha256=rev,inputs=src,files=files,grids=GRIDS,max_delta_mV=delta,
                falling_mV=FALL,rising_mV=RISE,rising_additive_mV=ADDITIVE,
                ramp_pull_1800_uA=reset_sink(1800.,1800.,300.),
                ramp_no_module_1800_uA=reset_sink(1800.,1800.,300.,module=0.),
                scope='Powered DC. Ramps and configuration strengths are conditional. No transient release credit.')
    print('Maximum voltage changes',delta,'1.8 V sink trial',report['ramp_pull_1800_uA'])
    for r in values['startup-dividers']:
        print(r['upper_kohm'],r['lower_kohm'],'idle release, run hold, worst alarm, with reset mV',
             *(round(r[k],4) for k in ('idle_release_mV','running_hold_mV','smallest_margin_mV','including_reset_mV')))
    for mode in PULLS:
        report[mode]={}
        for family in MARGIN:
            rows=[q for q in bias if q['mode']==mode and q['family']==family]
            row=min(rows,key=lambda q:q['margin_mV'])
            report[mode][family]=row
            print(mode,family,row['net'],'mV',round(row['pin_mV'],3),round(row['external_only_mV'],3))
    write(LIVE/'startup.json',report)


if __name__=='__main__':
    run()
