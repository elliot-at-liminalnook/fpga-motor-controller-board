"""Independent connection requirements, expressed by function.

Inputs to requirements() are the manufacturer's terminal descriptions and
the architecture. No CAD, cached observation or design generator is read.
A minus alone means an intentionally open pin. Collections assigned to a
repeated role run in increasing pin order. Other names are case sensitive.
The net names identify the intended functional endpoints. Verify physical
polarity at the connector separately. See permission.py for state sequences.
"""
from collections import Counter
import re


def requirements():
    plan={}

    def put(use,device,*groups,**kw):
        if use in plan:
            raise ValueError('Repeated assignment '+use)
        m=dict(kw)
        for labels,nets in groups:
            for port,net in zip(labels.split(),nets.split(),strict=True):
                if port in m:
                    raise ValueError('Repeated role '+port)
                m[port]=net
        plan[use]=device,m

    def logic(tag,suffix,sections):
        # Gates are defined by the output and all function inputs.
        # Physical order comes only from the maker pin maps in ti.py.
        items={'GND':'GND','VCC':'3V3'}
        if suffix=='21':
            items.update(NC='-')
        for index,gate in enumerate(sections,1):
            out,*ins=gate.split()
            k=str(index)
            items[k+'Y']=out
            for letter,name in zip('ABCD'[:len(ins)],ins,strict=True):
                items[k+letter]=name
        put(tag,'sn74hcs'+suffix,**items)

    def flop(tag,d1,d2):
        args=[]
        for i,signal in enumerate((d1,d2),1):
            names=f'{i}D {i}CLK !{i}CLR {i}Q !{i}Q !{i}PRE'
            args.append((names,signal+' 3V3'))
        put(tag,'sn74hcs74',*args,GND='GND',VCC='3V3')

    legs=[a+s for a in 'AB' for s in 'UVW']
    # High-side supply rides on its own switching point. Every floating
    # ground returns there. A low PG means healthy. Figure 9-9 connects
    # both feedback pins for a single output, with no RLIM resistor.
    for leg in legs:
        a=leg[0]+'_'
        w=leg+'_'
        s=leg+'.'
        put(s+'BIAS','ucc14141-q1',('!PG ENA',w+'BIAS_BAD 3V3'),GNDP='GND',VIN='DRV15',
            VEE=w+'SW',VEEA=w+'SW',VDD=w+'FLOAT',RLIM='-',FBVEE=w+'FB',FBVDD=w+'FB')
        for sense,ref,power in [('H',w+'SW',w+'FLOAT'),('L','GND','DRV15')]:
            put(s+'DRV'+sense,'ucc21750',
                ('IN+ IN- !RST/EN',w+'CMD'+sense+' '+w+'DIS'+sense+' DRIVER_EN'),
                ('RDY !FLT',a+'READY '+a+'DRV_OK'),
                AIN=ref,APWM='-',VDD=power,COM=ref,VEE=ref,VCC='3V3',GND='GND',
                CLMPI=w+'G'+sense,OUTH=w+'ON'+sense,OUTL=w+'OFF'+sense,DESAT=w+'DES'+sense)
        # Inline phase current measurement is isolated from logic. The
        # regulator, modulator and fast cutoff share the sense reference.
        put(s+'REG','tlv760',IN=w+'VAUX',OUT=w+'V5ISO',GND=w+'GND_SENSE')
        put(s+'MOD','amc1306m05',AVDD=w+'V5ISO',AGND=w+'GND_SENSE',DVDD='3V3',DGND='GND',
            AINP=w+'AINP',AINN=w+'AINN',CLKIN=w+'MCLK',DOUT=w+'DOUT')
        put(s+'OC','amc23c12',VDD1=w+'V5ISO',GND1=w+'GND_SENSE',VDD2='3V3',GND2='GND',
            LATCH='GND',OUT=a+'PH_OK',IN=w+'WIN',REF=w+'TRIP_REF')
        # Both permission chains must approve every output. Inhibit a
        # gate while its opposite command or release delay is active.
        logic(s+'AND','08',[f'{w}RAWH {w}PWMH ALLOW_A',f'{w}CMDH {w}RAWH {w}RCH',
                            f'{w}RAWL {w}PWML ALLOW_A',f'{w}CMDL {w}RAWL {w}RCL'])
        logic(s+'OR','32',[f'{w}HOLDH {w}RAWH {w}RCH',f'{w}DISL {w}HOLDH BLOCK_B',
                           f'{w}HOLDL {w}RAWL {w}RCL',f'{w}DISH {w}HOLDL BLOCK_B'])

    # Every rail has its own switching, timing and feedback node.
    for name,device,good in [('SAFE','lm5164','PG12'),('DRV','lm5013','PG15')]:
        put(name+'.REG',device,('EN/UVLO VIN','LINK LINK'),PGOOD=good,GND='GND',EP='GND',
            **{r:name+'_'+r for r in ('RON','BST','SW','FB')})
    put('DC.U5','tps62933',VIN='DRV15',EN='PG15',GND='GND',RT='-',
        SW='DC_SW',BST='DC_BST',SS='DC_SS',FB='DC_FB')
    put('DC.U3','tps628302',VIN='5V',GND='GND',MODE='GND',VOS='3V3',
        PG='PG33',EN='DC_EN33',SW='DC_SW33',FB='DC_FB33')
    put('DC.SEQ','tps3808',('!RESET !MR','DC_RAMP_OK 5V'),CT='DC_TWAIT',SENSE='DC_ARM5',
        VDD='5V',GND='GND')
    put('IN.CUR','ina240',('IN+ IN- REF1 REF2','SH_IN SH_LINK 3V3 GND'),
        VS='3V3',GND='GND',NC='-',OUT='BR_I')
    for d in ['D1','D2']:
        w=d+'_'
        put(d+'.REF','lm4050-n',K=w+'REF',A='GND',NC='GND')
        put(d+'.CMP','lm2903b',('1IN+ 1IN- 1OUT',w+'DIV '+w+'REF '+w+'CALL'),
            ('2IN+ 2IN- 2OUT',w+'CABLE '+w+'REF '+w+'PRESENT'),VCC='SAFE12',GND='GND')
    put('LIMIT.REF','lm4050-n',K='REF_2V5',A='GND',NC='GND')

    # Open collector pairs. The upper trip uses the signal on minus,
    # the lower trip on plus. Both pull the same approval low on fault.
    def pairs(tag,first,second):
        args=[]
        for i,line in enumerate([*first,*second],1):
            args.append((f'IN{i}+ IN{i}- OUT{i}',line))
        put(tag,'lm2901b',*args,VCC='SAFE12',GND='GND')
    def divider(key,good,rev=False):
        two=[f'REF_2V5 LIMIT_{key}H {good}',f'LIMIT_{key}L REF_2V5 {good}']
        return two[::-1] if rev else two
    pairs('LIMIT.DC',divider('D','REG_OK'),divider('F','REG_OK',True))
    pairs('LIMIT.LINK',divider('L','VOLT_OK'),divider('V','LOGIC_OK',True))
    pairs('LIMIT.AMPS',['IHI IMON CURRENT_OK','IMON ILO CURRENT_OK'],divider('S','BRAKE_RAIL_OK',True))
    def temp(w,rev=False):
        two=[f'TH_HI {w}_TEMP HOT_OK',f'{w}_TEMP TH_LO HOT_OK']
        return two[::-1] if rev else two
    for i in range(3):
        pairs(f'T.PAIR{i}',temp(legs[2*i]),temp(legs[2*i+1],True))

    put('PROOF.RST','tps3808',('!RESET !MR','POR_OK 3V3'),GND='GND',CT='-',SENSE='3V3',VDD='3V3')
    put('PROOF.CROSS','tps3700',('INA+ INB-','AUX_UV AUX_OV'),GND='GND',VDD='3V3',
        OUTA='AUX_OK',OUTB='AUX_OK')
    logic('PROOF.PRE','21',['PWM_IDLE A_QUIET1 A_QUIET2 B_QUIET1 B_QUIET2',
                            'SECURED A_HELD B_HELD D1_PRESENT D2_PRESENT'])
    logic('PROOF.WAKE','21',['WAKE A_CLOSED B_CLOSED A_LIFE B_LIFE',
                             'WAITING A_TOKEN B_TOKEN A_RELEASED B_RELEASED'])
    logic('HOLD.RUN','08',['GRANTED A_ALLOW B_ALLOW','BOTH_OK A_BASE B_BASE',
        'A_REL_INT GRANTED A_REL_CMD','B_REL_INT GRANTED B_REL_CMD'])
    for x in 'AB':
        m=x+'_'
        t='PERMIT'+x+'.'
        put('PROOF.WD'+x,'sn74lvc1g123',('!CLR Rext/Cext','POR_OK '+m+'TIME_R'),
            A='GND',B=m+'LIVE',VCC='3V3',GND='GND',Q=m+'WD_OK',Cext=m+'TIME_C')
        logic('PROOF.Z'+x,'27',[f'{m}QUIET1 {x}U_PWMH {x}U_PWML {x}V_PWMH',
            f'{m}QUIET2 {x}V_PWML {x}W_PWMH {x}W_PWML',
            f'{m}BIAS_OK {x}U_BIAS_BAD {x}V_BIAS_BAD {x}W_BIAS_BAD'])
        logic(t+'FILTER','14',[f'{m}OPEN {m}STOP',f'{m}CLOSED {m}OPEN',f'{m}RELEASED {m}KEY',
             f'{m}PUSH {m}RELEASED',f'{m}UNSAFE {m}EXTERNAL',f'{m}SYS_OK {m}UNSAFE'])
        # Chain A must go high through its resistor. Only B uses the
        # second inverter to hold the opposite disable input low.
        deny='B_DENY B_ALLOW' if x=='B' else '- GND'
        logic(t+'CLOCK','14',[m+'NO_GO ARM_REQ',deny]+['- GND']*4)
        for gate,one,two in [
            ('MON1',m+'RESET_OK POR_OK PG33 AUX_OK PG12',m+'V_OK REG_OK LOGIC_OK BRAKE_RAIL_OK VOLT_OK'),
            ('MON2',m+'OUTPUT_OK A_BIAS_OK B_BIAS_OK A_AUX_PWR_OK B_AUX_PWR_OK',
                 m+'LOAD_OK A_PH_OK B_PH_OK CURRENT_OK HOT_OK'),
            ('MON3',f'{m}POWER_OK {m}RESET_OK {m}V_OK {m}OUTPUT_OK {m}LOAD_OK',
                 m+'GATE_OK A_READY B_READY A_DRV_OK B_DRV_OK'),
            ('PEER',m+'PEERS_OK A_WD_OK B_WD_OK A_SYS_OK B_SYS_OK',
                 m+'SUPPORT_OK A_HELD B_HELD D1_PRESENT D2_PRESENT'),
            ('MON4',f'{m}LIFE {m}POWER_OK {m}PEERS_OK MOD_DONE 3V3',
                 f'{m}BASE {m}LIFE {m}GATE_OK A_CLOSED B_CLOSED'),
            ('MON5',f'{m}CAN_WAIT {m}SUPPORT_OK PWM_IDLE {m}BASE {m}STOPPED',
                 f'{m}PROVING A_OPEN B_OPEN {m}LIFE {m}TESTABLE'),
            ('TEST',f'{m}TESTABLE {m}SUPPORT_OK PWM_IDLE {m}NO_GO {m}RELEASED',
                 f'{m}KEEP_TEST {m}LIFE {m}UNUSED {m}STOPPED 3V3'),
            ('OUT',f'{m}ALLOW {m}RUN {m}UNUSED {m}BASE ARM_REQ','- GND GND GND GND')]:
            logic(t+gate,'21',[one,two])
        logic(t+'SEQ','11',[f'{m}QUALIFIED {m}PROVED {m}NO_GO PWM_IDLE',
            f'{m}GO_DATA {m}TOKEN {m}RELEASED {m}SUPPORT_OK',f'{m}KEEP_RUN {m}BASE ARM_REQ 3V3'])
        flop(t+'CHECK',f'{m}PROVING {m}TEST_RC {m}KEEP_TEST {m}PROVED -',
            f'{m}QUALIFIED {m}PUSH {m}CAN_WAIT {m}TOKEN {m}UNUSED')
        flop(t+'RUN',f'{m}GO_DATA {m}ARM_RC {m}KEEP_RUN {m}RUN {m}STOPPED','GND GND GND - -')

    def esd(use,pair1,pair2):
        put(use,'tpd4e1u06',('D1+ D1-',pair1),('D2+ D2-',pair2),GND='GND',NC='-')
    esd('HOLD.ES','A_REL_OUT EXT_GRANT','B_REL_OUT EXT_OK')
    esd('JTAG.ES','JT_TCK JT_TDO','JT_TDI JT_TMS')
    send={'G':'3V3','!G':'GND','VCC':'3V3','GND':'GND'}
    for i,x in enumerate('AB'):
        m=x+'_'
        t='PERMIT'+x+'.'
        s='SENS'+x+'.'
        w='SENS'+x+'_'
        esd(t+'ES1',m+'STOP_SRC '+m+'EXTERNAL_SRC',m+'STOP_RET '+m+'EXTERNAL_RET')
        esd(t+'ES2',m+'HELD_SRC '+m+'KEY_SRC',m+'HELD_RET '+m+'KEY_RET')
        esd(s+'TVS',m+'SENSOR5 '+m+'MOTOR_TEMP',m+'LOAD_IN -')
        put(s+'PWR','tps2553',('!FAULT',m+'AUX_PWR_OK'),IN='5V',GND='GND',EN='5V',
            OUT=m+'SENSOR5',ILIM=w+'ILIM')
        adc={f'AIN{u}/GPIO{u}':w+'ADC'+str(u) for u in range(8)}
        put(s+'ADC','ads7038',('!CS',m+'ADC_N'),SDO=w+'SDO',SDI='MON_DATA',SCLK='MON_CLK',
            AVDD='3V3',DVDD='3V3',EP='GND',GND='GND',DECAP=w+'DECAP',**adc)
        rx={}
        for j,key in enumerate('ABZD',1):
            pair=m+'RX_'+key
            put(s+'ES'+key,'tpd2e007',IO1=pair+'P',IO2=pair+'N',GND='GND')
            rx.update({str(j)+'A':pair+'P',str(j)+'B':pair+'N',str(j)+'Y':w+'IN_'+key})
        put(s+'RX','am26lv32e',('!G G','GND 3V3'),GND='GND',VCC='3V3',**rx)
        for k,sensor in enumerate('JM',1):
            port=str(2*i+k)
            ck=m+sensor+'_CK'
            put(s+'ES'+sensor,'tpd2e007',IO1=ck+'P',IO2=ck+'N',GND='GND')
            send.update({port+'A':m+'SSI',port+'Y':ck+'_P',port+'Z':ck+'_N'})
    put('SENS.TX','am26lv31e',**send)
    amps={'V+':'3V3','V-':'GND'}
    for j,(pos,out) in enumerate([('A_LOAD_DIV','A_LOAD_BUF'),('BR_V','VB_BUF'),
                                  ('BR_I','IB_BUF'),('B_LOAD_DIV','B_LOAD_BUF')],1):
        amps.update({f'IN{j}+':pos,f'IN{j}-':out,f'OUT{j}':out})
    put('SENS.AMP','tlv9064',**amps)
    put('SENSB.REF','ref34',IN='3V3',EN='3V3',GND_F='GND',GND_S='GND',
        OUT_F='SENSB_REF25',OUT_S='SENSB_REF25')

    def buffer(tag,connections):
        channels={'!1OE':'GND','!2OE':'GND','VCC':'3V3','GND':'GND'}
        for i,(src,dest) in enumerate(connections):
            bank=str(i//4+1)
            ch=str(i%4+1)
            channels[bank+'A'+ch]=src
            channels[bank+'Y'+ch]=dest
        put(tag,'sn74lvc244a',**channels)
    buffer('CLK.CLK',[(('SAMPLE_CLK',leg+'_CLK_DRV') if leg else ('GND','-'))
                     for leg in [*legs[:3],None,*legs[3:],None]])
    buffer('IO.BUF',[(('MOD_'+p),p) for p in ('A_LIVE','B_LIVE','ARM_REQ','A_REL_CMD',
          'B_REL_CMD','SCAN_CLK_SRC')]+[('RAW_READY','CFG_READY'),('RAW_DONE','MOD_DONE')])
    put('CAN.CAN','iso1042',VCC1='3V3',GND1='GND',TXD='CTX',RXD='CRX',NC='-',
         VCC2='CAN_5V',GND2='CAN_GND',CANL='CAN_L',CANH='CAN_H')
    put('CAN.ESD','esd2can24-q1',IO=['CAN_H','CAN_L'],GND='CAN_GND')
    common='MDIO MDC RX_D0 RX_D1 RX_ER CRS_DV TX_EN TX_D0 TX_D1'
    put('ETH.PHY','dp83825i',(common,common),('50MHzOut/LED2 !INTR/!PWRDN !RST XI/50MHzIn',
        'CLK50 NPD POR_OK XT25'),VDDA3V3='PHY_3V3',VDDIO='3V3',GND='GND',EP='GND',
        LED0='LINK_LED',RBIAS='PHY_BIAS',XO='-',RD_P='MDI_RP',RD_M='MDI_RN',TD_P='MDI_TP',TD_M='MDI_TN')
    # TI p4 permits use of the four NC contacts for straight-through routing.
    mdi=['MDI_TP','MDI_TN','MDI_RP','MDI_RN']
    put('ETH.ES','tpd4e05u06',('D1+ D1- D2+ D2-',' '.join(mdi)),GND='GND',NC=mdi[::-1])
    # Shift parallel data H first, accepting the previous register at A.
    status=[' '.join(x+'_'+port for port in ('READY','DRV_OK','PH_OK','AUX_PWR_OK','HELD',
            'EXTERNAL','WD_OK','RUN')) for x in 'AB']
    status+=[' '.join(leg+'_BIAS_BAD' for leg in legs)+' CFG_READY SECURED',
        'PG12 PG33 AUX_OK REG_OK LOGIC_OK VOLT_OK HOT_OK CURRENT_OK',
        'BRAKE_RAIL_OK D1_PRESENT D2_PRESENT A_LIFE B_LIFE A_TOKEN B_TOKEN PWM_IDLE']
    for i,word in enumerate(status):
        put(f'SCAN.SR{i}','sn74hcs165',('A B C D E F G H',word),('SH/!LD !QH','SCAN_LOAD -'),
            SER='GND' if i==0 else f'SCAN_Q{i-1}',QH=f'SCAN_Q{i}',CLK='SCAN_CLK',
            CLK_INH='GND',VCC='3V3',GND='GND')
    return plan


def endpoints(plan,use,record):
    device,m=plan[use]
    roles=record['roles']
    if device!=record['sheet'] or set(roles)!=set(m):
        raise ValueError(f'{use} wants {device}, found {record["sheet"]}, roles differ by {set(roles)^set(m)}')
    i=Counter()
    for role,count in Counter(roles).items():
        if isinstance(m[role],list) and len(m[role])!=count:
            raise ValueError(f'Incomplete repeated function {use} {role}')
    result={}
    for pin,role in enumerate(roles,1):
        net=m[role]
        if isinstance(net,list):
            net=net[i[role]]
            i[role]+=1
        result[str(pin)]=role,net
    return result


def label(device,role,pin):
    # Exact symbol conventions allowed for each TI function.
    if device=='esd2can24-q1' and role=='IO':
        return role+pin
    if role=='NC':
        if device in ('iso1042','tpd4e05u06'):
            return 'NC'+pin
        if device=='sn74hcs21':
            return 'NC'+{'3':'1','11':'2'}[pin]
        if device=='lm4050-n':
            return 'STAR'
    if device=='lm2901b':
        role=re.sub('^(IN|OUT)([1-4])',r'\2\1',role)
    if device=='ucc14141-q1':
        if role in ('GNDP','VEE'):
            return ('GND' if role=='GNDP' else role)+pin
        if role=='VIN':
            return {'6':'VINA','7':'VINP'}[pin]
    special={'dp83825i':{'50MHzOut/LED2':'CLK50','!INTR/!PWRDN':'PWRDN','!RST':'RST_N',
                'VDDA3V3':'VDDA','EP':'DAP'},'sn74hcs165':{'SH/!LD':'LOADn'},
             'sn74lvc1g123':{'Cext':'CEXT','Rext/Cext':'RCEXT'},
             'tlv9064':{'V+':'VCC','V-':'VEE'},'tps2553':{'!FAULT':'FAULT'},
             'ucc14141-q1':{'!PG':'PG'},'ucc21750':{'!FLT':'FLT','!RST/EN':'RST_EN'}}
    key=role.split('/')[0]
    return special.get(device,{}).get(role,key[1:]+'n' if key.startswith('!') else key)


def verify(part,record,plan):
    expectations=endpoints(plan,part['function'],record)
    terminals=[p for p in part['pads'] if p['pin']]
    if Counter(p['pin'] for p in terminals)!=Counter(expectations.keys()):
        raise ValueError(f'{part["ref"]} missing pin, extra pin or duplicate')
    results=[]
    for p in sorted(terminals,key=lambda p:int(p['pin'])):
        pin=p['pin']
        role,want=expectations[pin]
        printed=label(record['sheet'],role,pin)
        opened='no_connect' in p['kind'] and p['net'].startswith('unconnected-')
        actual='-' if opened else p['net']
        results.append(dict(ref=part['ref'],mpn=part['mpn'],use=part['function'],pin=pin,
            manufacturer_role=role,accepted_label=printed,observed=p['signal'],expected_net=want,
            observed_net=actual,label_ok=p['signal']==printed,connection_ok=(actual==want and
              (want=='-' or 'no_connect' not in p['kind']))))
    return results


def polarity_paths(data):
    """Cross the two 33-ohm damping resistors and check each fail-off bias."""
    checks=[
        ('PERMITA.FAN','33R','A_ALLOW','ALLOW_A'),
        ('PERMITB.FAN','33R','B_DENY','BLOCK_B')]
    for leg in [a+t for a in 'AB' for t in 'UVW']:
        checks+= [(leg+'.PDA','47K','ALLOW_A','GND'),(leg+'.PUB','47K','BLOCK_B','3V3')]
    uses={item['function']:item for item in data.values() if item['function']}
    results=[]
    for key,value,src,dst in checks:
        f=uses[key]
        nets=sorted(p['net'] for p in f['pads'] if p['pin'])
        results.append(dict(ref=f['ref'],use=key,value=value,actual=f['value'],
                            expected=sorted([src,dst]),observed=nets,
                            accepted=(nets==sorted([src,dst]) and value==f['value'])))
    return results
