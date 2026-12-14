"""Expected terminal functions in increasing pin order.

Derive the pin roles from the maker documents in devices.py. Define project
nets by circuit purpose, independent of the KiCad symbol and PCB generator.
A dash is an intentional open circuit. J2501/2 use module_audit.py instead.
"""
from collections import Counter,defaultdict

FET='IPT067N20NM6ATMA1'
BULK='B40910A0107M100'
SHUNT='CSS2H-2512R-L500F'
TERM='ERJ-P08F1200V'
TFT='D1WEL1206MR330F-T5'
JACK='7499010121A'
SOCKET='DF40C-60DS-0.4V(51)'


def requirements(module_rows):
    plan={}
    def add(use,code,nets,roles=None,numbers=None):
        if use in plan:
            raise ValueError('Duplicate assignment '+use)
        if isinstance(nets,str):
            nets=nets.split()
        if numbers is None:
            numbers=list(map(str,range(1,len(nets)+1)))
        if roles is None:
            roles=numbers
        elif isinstance(roles,str):
            roles=roles.split()
        plan[use]=(code,list(zip(numbers,roles,nets,strict=True)))
    def switch(use,g,s,d):
        add(use,FET,[g]+[s]*7+[d],'G S2 S3 S4 S5 S6 S7 S8 D')
    def cap(use):
        add(use,BULK,'LINK GND','+ -')
    def header(use,nets):
        n=len(nets)
        pins=[str(i+1) for i in range(n)]
        add(use,f'BM{n:02d}B-GHS-TBT(LF)(SN)',nets+['-','-'],
            ['P'+p for p in pins]+['TAB1','TAB2'],pins+['M1','M2'])
    for axis in 'AB':
        for phase in 'UVW':
            cell=axis+phase
            block=cell+'.'
            n=cell+'_'
            sw=n+'SW'
            for polarity,drain,source in [('H','LINK',sw),('L',sw,'GND')]:
                node=n+'DA'+polarity
                switch(block+'Q'+polarity,n+'G'+polarity,source,drain)
                # Desaturation detector. Clamp the sensing node to its local
                # source, not to ground on the floating high side.
                add(block+'DS'+polarity,'BAV21WS-E3-08',[drain,node],'K A')
                add(block+'NEG'+polarity,'BAT54H,115',[node,source],'K A')
                add(block+'Z'+polarity,'BZX84C12LT1G',[source,'-',node],'A NC K')
                add(block+'SN'+polarity,'ERJ-P08J2R0V',[drain,n+'SN'+polarity])
            add(block+'SH',SHUNT,[sw,n+'MOTOR',n+'GND_SENSE',n+'SENSE_I'],'I1 I2 K1 K2')
            add(block+'TEMP','B57330V2103F260',[n+'TEMP','GND'])
            add(block+'RDC',TFT,['LINK',n+'DAMP'])
            cap(block+'BK')
            cap(block+'BK2')
        n=axis+'_'
        sen='SENS'+axis+'.'
        header('PERMIT'+axis+'.PORT',[n+a+'_'+b for a in ['STOP','EXTERNAL','HELD','KEY'] for b in ('SRC','RET')])
        header(sen+'ROTOR',[n+'SENSOR5','GND']+[n+'RX_'+s for s in ('AP','AN','BP','BN','ZP','ZN')]+
                    [n+'M_CKP',n+'M_CKN',n+'MOTOR_TEMP','GND'])
        header(sen+'OUTPUT',[n+'SENSOR5','GND',n+'J_CKP',n+'J_CKN',n+'RX_DP',n+'RX_DN',n+'LOAD_IN','GND'])
        for direction in 'ABZD':
            add(sen+'T'+direction,TERM,[n+'RX_'+direction+p for p in 'PN'])
        header('CAN.J'+axis,['CAN_5V','CAN_H','CAN_L','CAN_GND'])
    for j in ('D1','D2'):
        n=j+'_'
        switch(j+'.Q',n+'GATE','GND',n+'SW')
        switch(j+'.CLAMP',n+'SW',n+'SW','LINK')
        cap(j+'.CL')
        add(j+'.RG','ERJ-P08F39R0V',[n+'OUT',n+'GATE'])
        add(j+'.DRV','2EDN8534FXTMA1',['SAFE12',n+'CALL','GND','GND','-','SAFE12',n+'OUT','GND'],
            'ENA INA GND INB OUTB VDD OUTA ENB')
    add('IN.SH',SHUNT,'FEED LINK SH_IN SH_LINK','I1 I2 K1 K2')
    cap('IN.CL1')
    cap('IN.CL2')
    bleeder='LINK BLEED0 BLEED1 BLEED2 GND'.split()
    for n in range(4):
        add('IN.BLEED'+str(n),'ERJ-P08F1211V',bleeder[n:n+2])
    add('CAN.END',TERM,'CAN_H CAN_L')
    header('HOLD.PORT','A_REL_OUT GND B_REL_OUT GND EXT_GRANT GND EXT_OK GND'.split())
    header('JTAG.J','JTAG_REF GND JT_TCK JT_TDO JT_TDI JT_TMS'.split())
    add('DRV.D','V10P10-M3/86A','GND GND DRV_SW','A1 A2 K')
    add('DRV.L','SRP1265A-330M','DRV_SW DRV15')
    add('SAFE.L','SRR1208-680YL','SAFE_SW SAFE12')
    add('DC.L','SRP7028A-6R8M','DC_SW 5V')
    add('DC.L3','SRP4020TA-2R2M','DC_SW33 3V3')
    add('SENS.EE','25LC256-I/SN','CAL_N CAL_OUT 3V3 GND MON_DATA MON_CLK 3V3 3V3',
        'CSn SO WPn VSS SI SCK HOLDn VCC')
    add('ETH.XO','SIT1602BI-22-33E-25.000000D','XT_EN GND XT_OUT 3V3','OE GND OUT VDD')
    add('ETH.BEAD','BLM21PG221SN1D','3V3 PHY_3V3')
    # Jack pins 10 and 12 are LED anodes. No LED is wired. Each tab must
    # be present on CHASSIS. Pin 8 is the internal capacitor return.
    add('ETH.J',JACK,'MDI_TP CT_T MDI_TN MDI_RP CT_R MDI_RN - CHASSIS - - - - CHASSIS CHASSIS',
        'TD+ CTD TD- RD+ CRD RD- NC RET L9 L10 L11 L12 Shield Shield',
        [str(i) for i in range(1,13)]+['SH','SH'])
    for sock in ('J1','J2'):
        rows=sorted([r for r in module_rows if r['connector']==sock],key=lambda r:r['pin'])
        if [r['pin'] for r in rows]!=list(range(1,61)):
            raise ValueError('Need all manufacturer contact records')
        add('SOM.'+sock,SOCKET,['-' if r['required']=='NC' else r['required'] for r in rows],
            [r['schematic_alias'] for r in rows])
    return plan


def verify(f,plan):
    code,req=plan[f['function']]
    if code!=f['mpn']:
        raise ValueError(f['ref']+' wrong ordering code for use')
    observed=defaultdict(list)
    for p in f['pads']:
        if p['pin']:
            observed[p['pin']].append(p)
    if Counter(a[0] for a in req)!=Counter({n:len(v) for n,v in observed.items()}):
        raise ValueError(f['ref']+' wrong terminal set')
    checks=[]
    for n,role,net in req:
        pad=observed[n].pop()
        actual='-' if pad['net'].startswith('unconnected-') else pad['net']
        errors=[]
        if actual!=net or (net=='-')!=('no_connect' in pad['kind']):
            errors.append('net or open')
        # The two Sipeed rows are checked by module_audit, which compares
        # ball/bank rather than assuming a symbol label equals a SOM alias.
        if code!=SOCKET and role!=pad['signal']:
            errors.append('terminal function')
        note=role
        if code==SHUNT and n in ('3','4'):
            note='sense finger on force '+('1' if n=='3' else '2')
        elif code==JACK and n in ('9','10','11','12'):
            note=('green' if int(n)<11 else 'yellow')+(' cathode' if int(n)%2 else ' anode')
        elif code==JACK and n=='8':
            note='termination capacitor return'
        elif code==FET and n=='9':
            note='drain tab'
        elif n.startswith('M'):
            note='floating mechanical tab'
        checks.append(dict(ref=f['ref'],mpn=code,function=f['function'],pin=n,role=note,
                           observed_label=pad['signal'],expected=net,observed=actual,
                           x_mm=pad['x'],y_mm=pad['y'],error=', '.join(errors)))
    return checks
