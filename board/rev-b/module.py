"""Pin assignment for the H hardware. The module's own oscillator is on E2."""
import ast
from design import G,V,F,HERE,LEGS,table
from gates import protect,gh

# Read only the source-checked manufacturer facts, never execute A constructors.
RECORDS=('MODULE_IO','MODULE_OTHER','SECOND_JOBS_KEPT_CLEAR','JTAG_PINS','STARTUP_PINS')
m={n.targets[0].id:ast.literal_eval(n.value)
   for n in ast.parse((HERE.parent/'dual/circuit.py').read_text()).body
   if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
   and n.targets[0].id in RECORDS}
assert set(m)==set(RECORDS)
io=m['MODULE_IO']
fixed={(key[0],n):key[1] for key,pins in m['MODULE_OTHER'].items() for n in pins}
supply='MOD_3V3'
safe=['A_LIVE','B_LIVE','ARM_REQ','A_REL_CMD','B_REL_CMD','SCAN_CLK_SRC']
sense=['A_CLOSED','B_CLOSED','WAITING','GRANTED','BOTH_OK','A_PUSH','B_PUSH','POR_OK']
commands=[leg+'_PWM'+s for leg in LEGS for s in 'HL']
scan=[tuple(x+'_'+s for s in ['READY','DRV_OK','PH_OK','AUX_PWR_OK','HELD','EXTERNAL','WD_OK','RUN'])
      for x in 'AB']+[
    tuple(leg+'_BIAS_BAD' for leg in LEGS)+('CFG_READY','SECURED'),
    ('PG12','PG33','AUX_OK','REG_OK','LOGIC_OK','VOLT_OK','HOT_OK','CURRENT_OK'),
    ('BRAKE_RAIL_OK','D1_PRESENT','D2_PRESENT','A_LIFE','B_LIFE','A_TOKEN','B_TOKEN','PWM_IDLE')]


def assignment():
    pins={}
    def put(conn,ns,labels):
        for n,port in zip(ns,labels,strict=True):
            key=(conn,n)
            assert key not in pins and key in io,key
            pins[key]=port
    for a,conn,positions,order,extra in [
            ('A','J2',range(6,38,2),'UVW',['SAMPLE_CLK','A_MON_IN']),
            ('B','J1',[3,4,5,6,7,8,9,10,11,12,13,14,16,18,20,22],
             'WVU',['MON_CLK_SRC','MON_DATA_SRC'])]:
        put(conn,positions,[a+p+'_'+z for p in order for z in ['PWMH','PWML','SD']]+
            [a+'_ENC_'+z for z in 'ABZD']+[a+'_SSI']+extra)
    put('J2',[7,9,11],safe[:3])
    put('J1',[19,21,23],safe[3:])
    # Leave the RMII data, control and clock pins in PHY order on the
    # north row of J1. CLK50 stays on the clock-capable C11 input.
    put('J1',[33,35,37,39,41,43,47,49,51],['MDC_SRC','RX_D1','RX_D0','CRS_DV','RX_ER',
                                          'TX_D0_SRC','TX_D1_SRC','TX_EN_SRC','CLK50'])
    put('J1',[38,40,42,44,46,48,52,54],sense)
    put('J1',[30,32,34,36,53,55,56,57,58],
        ['A_ADC_N','B_ADC_N','CAL_N','CAN_RX','SCAN_IN','B_MON_IN','SCAN_LOAD_SRC','MDIO','CAN_TX'])
    assert len(set(pins.values()))==len(pins)==64
    eligible={k for k,(_,_,ext) in io.items() if not any(w in ext for w in m['SECOND_JOBS_KEPT_CLEAR'])}
    assert pins.keys()==eligible,(pins.keys()^eligible)
    return pins


def pad(key,assign):
    if key in fixed:
        detail=fixed[key]
        name=detail.split(' ')[0]
        if name=='GND':
            return name,'p',G
        if name.startswith('VCCIO'):
            return name,'p',V
        if name=='VDD_5V0':
            return name,'p',F
        if name=='VDD_3V3':
            return name,'v' if key[1]==46 else 'a',supply
        return name,'x',None
    ball,bank,aliases=io[key]
    label=f'{ball}_B{bank}'
    if key in m['JTAG_PINS']:
        sig=m['JTAG_PINS'][key]
        return label+'_'+sig[-3:],'o' if sig.endswith('TDO') else 'i',sig
    if key in m['STARTUP_PINS']:
        sig=m['STARTUP_PINS'][key][4:]
        return label+'_'+sig,'c','RAW_'+sig
    if key not in assign:
        return label+'_RSV','x',None
    sig=assign[key]
    if sig in safe:
        assert bank in (4,5)
        return label,'o','MOD_'+sig
    if sig in sense:
        return label,'i','READ_'+sig
    if sig in commands:
        return label,'o',sig+'_SRC'
    mode='i' if sig.endswith(('_SD','_MON_IN')) or '_ENC_' in sig or sig in (
            'CAN_RX','SCAN_IN','RX_ER','CLK50','RX_D0','RX_D1','CRS_DV') else 'b' if sig=='MDIO' else 'o'
    return label,mode,sig


def sockets(b):
    assign=assignment()
    for conn in ['J2','J1']:
        b.page(conn,'FPGA module  /  '+conn,
               'Both sockets face the same direction. The north socket is J2. Match the module marks before seating.',
               'The module generates its own 3.3 V for banks 4, 5 and 10. All external VCCIO inputs use the board supply.')
        data=[pad((conn,n),assign) for n in range(1,61)]
        b.add(conn,'J','Primer 25K '+conn,'Hirose','DF40C-60DS-0.4V(51)',
              'dual:Hirose_DF40C-60DS-0.4V_51',
              'Sipeed 52300 schematic pp2,3,5. Hirose DF40 p8. See module-pins.csv',
              [name+mode for name,mode,net in data],[net for name,mode,net in data])
        if conn=='J2':
            for tag,k,net in [('23','100n',V),('5','100n',F),('5B','10u',F),('3','100n',supply)]:
                b.cap('B'+tag,k,net,G)
        else:
            for tag,k in [('01','100n'),('67','100n'),('B','4u7')]:
                b.cap('B'+tag,k,V,G)


def status(b):
    b.page('buffer','Module power boundary',
           'Six outputs cross from banks powered by the module to board logic. Each input defaults low.',
           'Two open-drain configuration indicators are biased from the module. DONE alone never grants a start.')
    inputs=[]
    for sig in safe:
        b.r('DN'+sig,'2K2','MOD_'+sig,G)
        inputs.append('MOD_'+sig)
    for sig in ('READY','DONE'):
        b.r('UP'+sig,'4K7',supply,'RAW_'+sig)
        b.r('DN'+sig,'47K','RAW_'+sig,G)
        inputs.append('RAW_'+sig)
    a,b1,c,d,e,f,g,h=inputs
    p,q,r,s,t,u,v,w=safe+['CFG_READY','MOD_DONE']
    b.ic('BUF','SN74LVC244APWR','bh:TI_PW0020A','SCAS414AG p3 PW pin configuration',
         '1OEni 1A1i 2Y4t 1A2i 2Y3t 1A3i 2Y2t 1A4i 2Y1t GNDp 2A1i 1Y4t 2A2i 1Y3t 2A3i 1Y2t 2A4i 1Y1t 2OEni VCCp',
         [G,a,w,b1,v,c,u,d,t,G,e,s,f,r,g,q,h,p,G,V])
    b.bypass('U')
    b.page('observe','Direct hardware feedback',
           'Series resistors limit current if a status input is misconfigured as an output.',
           'Feedback is advisory. The FPGA cannot bypass the dedicated hardware gates by changing these inputs.')
    for sig in sense:
        b.r(sig,'1K',sig,'READ_'+sig)
    b.r('SC','33R','SCAN_CLK_SRC','SCAN_CLK')
    b.r('SL','33R','SCAN_LOAD_SRC','SCAN_LOAD')
    b.r('SLP','4K7',V,'SCAN_LOAD')
    b.r('SER','33R','SCAN_Q4','SCAN_IN')
    b.page('command','Command line damping',
           'Each long command line has a series resistor at the FPGA. Monitor the driven side at the pre-arm gates.',
           'The pull-down is at the receiving end. The local masks still govern both inputs on each driver.')
    for sig in commands:
        b.r(sig,'33R',sig+'_SRC',sig)


def service(b):
    b.page('service','JTAG service connection',
           'The service header shares the traction ground. Pin 1 senses the module voltage. Do not supply power here.',
           'Pin sequence is reference, ground, clock, data out, data in and mode. No hardware access is authorized.')
    pins=['TCK','TDO','TDI','TMS']
    gh(b,'J',['JTAG_REF',G]+['JT_'+k for k in pins])
    protect(b,'ES',*['JT_'+k for k in pins])
    b.r('REF','470R',supply,'JTAG_REF')
    b.bypass('REF','JTAG_REF')
    b.r('MODE','4K7',supply,'JTAG_TMS')
    b.r('CLK','4K7','JTAG_TCK',G)
    for x in pins:
        b.r(x,'33R','JT_'+x,'JTAG_'+x)


def diagnostics(b):
    b.page('scan','Fault history inputs',
           'Capture the 40 status bits with a low pulse on SCAN_LOAD, then sample Q before each rising edge.',
           'The first bit is H of the final register. The inputs are snapshots and may miss short transients.')
    for j,group in enumerate(scan):
        a,b1,c,d,e,f,g,h=group
        b.ic('SR'+str(j),'SN74HCS165PWR','channel:TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm',
             'SCLS828A p3 PW pin functions',
             'LOADni CLKi Ei Fi Gi Hi QHno GNDp QHo SERi Ai Bi Ci Di CLK_INHi VCCp',
             ['SCAN_LOAD','SCAN_CLK',e,f,g,h,None,G,'SCAN_Q'+str(j),
              'SCAN_Q'+str(j-1) if j else G,a,b1,c,d,G,V])
        b.bypass(str(j))


def export(c,out):
    assign=assignment()
    rows=[]
    for conn in ['J1','J2']:
        p=c.parts['SOM.'+conn]
        for n in range(1,61):
            key=conn,n
            ball,bank,alt=io.get(key,('','',fixed.get(key,'')))
            pin=p.pins[str(n)]
            rows.append([conn,p.ref,n,ball,bank,alt,pin.mode,pin.net or 'NC',assign.get(key,'')])
    table(out/'module-pins.csv','Module Baseboard Pin Ball Bank Aliases Direction Net Port',rows)
    table(out/'scan-order.csv','Bit Register Input Net',
          [(k,c.parts[f'SCAN.SR{4-k//8}'].ref,'HGFEDCBA'[k%8],s) for k,s in
           enumerate(reversed([s for reg in scan for s in reg]))])
    # Pin locations only, no drive settings, timing exceptions, or bitstream.
    lines=['// RevB-H review map. Engineering hold. See module-pins.csv.',
           'IO_LOC "CLK_SOM" E2;']
    lines += [f'IO_LOC "{port}" {io[key][0]};' for key,port in sorted(assign.items())]
    (out/'module-locations.cst').write_text('\n'.join(lines)+'\n')


def module(c):
    sockets(c.block('SOM',25))
    status(c.block('IO',26))
    service(c.block('JTAG',27))
    diagnostics(c.block('SCAN',28))
