"""Branch metering, two autonomous dump channels, voltage and thermal windows."""
from catalog import PW8,PW14,SOT3,wire,shunt,bulk,fet
from design import P,V,G,A,F,LEGS
from supply import S

SO8='channel:TI_D0008A_SOIC-8_3.9x4.9mm_P1.27mm'
REF='REF_2V5'


def reference(b,net):
    b.ic('REF','LM4050AEM3-2.5/NOPB',SOT3,'SNOS455H pp3,7,15. Pin 3 to anode for noise',
         'Ka Aa STARa',[net,G,G])
    b.r('ZB','15K',S,net,prec=True)
    b.cap('CZ','1n',net,G)


def compare(b,tag,pairs):
    """LM2901B PW names the output at pin 1 as channel 1. Tuples are (positive, negative, OUT)."""
    (p1,n1,y1),(p2,n2,y2),(p3,n3,y3),(p4,n4,y4)=pairs
    b.ic(tag,'LM2901BIPWR',PW14,'SLCS006Z p4 PW table 5-1 and pp5,8,12. Pins 1 and 2 share each window',
         '1OUTc 2OUTc VCCp 2IN-i 2IN+i 1IN-i 1IN+i 3IN-i 3IN+i 4IN-i 4IN+i GNDp 4OUTc 3OUTc',
         [y2,y1,S,n1,p1,n2,p2,n3,p3,n4,p4,G,y4,y3])
    b.bypass(tag,S)


def entry(b):
    b.page('input','Branch input and signed current',
           'Connect the paired positive leads to the same protected branch after precharge and isolation. No bare pack input.',
           'Positive current means power into the board. ZH and ZL sample the zero level for A5. Measure pack current separately.')
    vin='FEED'
    for i in (1,2):
        wire(b,'PL'+str(i),vin)
        wire(b,'RT'+str(i),G)
        bulk(b,'CL'+str(i))
    b.power(G,'protected branch return and circuit ground')
    b.power(P,'external protected source through SH, reverse energy from motors possible')
    shunt(b,'SH',vin,P,'SH_IN','SH_LINK')
    b.ic('CUR','INA240A1PWR',PW8,'SBOS662C p3 table 6-1 PW and gain table, split reference',
         'NCx IN+i IN-i GNDp VSp REF2i REF1i OUTo',
         [None,'SH_IN','SH_LINK',G,V,G,V,'BR_I'])
    b.bypass('I')
    b.r('V1','10K',P,'LINK_MID',prec=True)
    b.r('V2','10K','LINK_MID','BR_V',prec=True)
    b.r('V3','1K','BR_V',G,prec=True)
    b.cap('VFLT','1n','BR_V',G)
    b.testpoint('TI','BR_I')
    b.testpoint('TV','BR_V')
    # Independently dissipate stored energy on an unloaded isolated branch.
    a=P
    for i in range(4):
        z='BLEED'+str(i) if i<3 else G
        b.r('BLEED'+str(i),'1K21',a,z,'1206',custom=('Panasonic','ERJ-P08F1211V','ERJP p2 dissipation, check hot derating'))
        a=z
    # The two inputs share the INA240 reference points. This extra
    # measurement cannot change the wired overcurrent thresholds.
    b.r('ZH','300R',V,'BR_ZERO',prec=True)
    b.r('ZL','300R','BR_ZERO',G,prec=True)


def dump(b,second):
    """Every bank has its own shunt reference, comparator and driver. Both depend on SAFE12."""
    l=b.local
    sense,call,sw,gate,ref,out,proof = l('DIV','CALL','SW','GATE','REF','OUT','CABLE')
    b.page('switch',b.name+'  /  Brake power path',
           'Both wires go to a dedicated external pulse resistor. The switched end must float. It is never a ground.',
           'Q clamp uses its body diode to recirculate lead current. Review diode storage, hot pulse energy and cable length.')
    wire(b,'RP',P)
    wire(b,'RN',sw)
    bulk(b,'CL')
    b.cap('CBUS','BUS2',P,G)
    b.cap('CHF','BUS100n',P,G)
    fet(b,'Q',gate,G,sw)
    fet(b,'CLAMP',sw,sw,P)
    b.r('GS','10K',gate,G)
    b.r('RG','39R',out,gate,'1206',custom=('Panasonic','ERJ-P08F39R0V','ERJP p2. Pulse train pending'))
    b.ic('DRV','2EDN8534FXTMA1','bh:Infineon_PG-DSO-8','2EDN8534F 1.0 pp5,15-16,26,28-29. Direct, 8 V lockout',
         'ENAi INAi GNDp INBi OUTBo VDDp OUTAo ENBi',[S,call,G,G,None,S,out,G],maker='Infineon')
    b.bypass('DRV',S)
    b.cap('CR','2u2',S,G)
    b.page('reg',b.name+'  /  Automatic brake',
           'The first comparator switches the power resistor when voltage rises. This function has no software control.',
           'The other comparator looks for a return through that load before arming. A driven switch will pull its return low.')
    reference(b,ref)
    b.ic('CMP','LM2903BIDR',SO8,'SLCS005AH p3 D package pin functions. Comparator 2 senses open cable at rest',
         '1OUTc 1IN-i 1IN+i GNDp 2IN+i 2IN-i 2OUTc VCCp',
         [call,ref,sense,G,proof,ref,l('PRESENT'),S])
    b.bypass('CMP',S)
    b.r('A','105K' if second else '100K',P,l('MID'),prec=True)
    b.r('B','105K',l('MID'),sense,prec=True)
    b.r('C','10K',sense,G,prec=True)
    b.r('HY','1M21',call,sense)
    b.r('PU','4K7',S,call)
    b.cap('FILTER','100p',sense,G)
    b.r('OPEN1','37K4',sw,l('OMID'))
    b.r('OPEN2','37K4',l('OMID'),proof)
    b.r('OPEN3','10K',proof,G)
    b.cap('OPEN','1n',proof,G)
    b.r('PULL','4K7',V,l('PRESENT'))
    b.testpoint('TEST',call)


def window(b,tag,rail,lower,upper,ok):
    """Two separate dividers to REF. Upper leg may be split for steady voltage stress."""
    result=[]
    for index,val in enumerate((lower,upper)):
        k=tag+('L' if index==0 else 'H')
        top=rail
        sample=b.local(k)
        for j,r in enumerate(val.split()):
            node=sample if j+1==len(val.split()) else b.local(k+'M')
            b.r(k+str(j),r,top,node,prec=True)
            top=node
        b.r(k+'R','10K',sample,G,prec=True)
        b.cap(k+'F','100p',sample,G)
        result.append((sample,REF,ok) if index==0 else (REF,sample,ok))
    return result


def rails(b):
    b.page('supply','Independent supply windows',
           'Each divider tests one boundary against 2.5 V. Any low comparator output withdraws the gate permission.',
           'The comparators and reference depend on SAFE12. Loss of that supply is also checked independently.')
    reference(b,REF)
    compare(b,'DC',window(b,'D',A,'44K2','56K2','REG_OK')+
            window(b,'F',F,'8K66','11K5','REG_OK'))
    b.r('DCOK','2K2',V,'REG_OK')
    b.page('limits','Link and logic windows',
           'The automatic braking thresholds are below the upper voltage trip. Tripping a bridge cannot stop regeneration.',
           'Both comparator outputs in a window must release. The discharge resistor is only a bleeder.')
    compare(b,'LINK',window(b,'L',P,'38K3 38K3','113K 113K','VOLT_OK')+
            window(b,'V',V,'2K32','3K83','LOGIC_OK'))
    b.r('VOK','2K2',V,'VOLT_OK')
    b.r('LOK','2K2',V,'LOGIC_OK')
    b.page('amps','Current window and power checks',
           'Independent of phase sensors. Branch limits use the measured current, in both directions, with a common zero.',
           'FAIL pulls IMON low on a lost amplifier output. It cannot detect every broken shunt input or replace a fuse.')
    b.r('UP','10K2',V,'IHI',prec=True)
    b.r('MID','20K5','IHI','ILO',prec=True)
    b.r('LOW','10K','ILO',G,prec=True)
    b.r('IS','330R','BR_I','IMON')
    b.cap('IF','330p','IMON',G)
    compare(b,'AMPS',[('IMON','ILO','CURRENT_OK'),('IHI','IMON','CURRENT_OK')]+
            window(b,'S',S,'30K1','45K3','BRAKE_RAIL_OK'))
    b.r('IOK','2K2',V,'CURRENT_OK')
    b.r('BOK','2K2',V,'BRAKE_RAIL_OK')
    b.r('FAIL','51K1','IMON',G,prec=True)


def thermal(b):
    # Static local trip remains operative without any ADC conversion.
    b.page('thermal','Switch temperature windows',
           'Each switch pair has one temperature sensor. A hot or shorted sensor pulls HOT_OK low. An open sensor does too.',
           'Actual junction temperatures and sensor time constants need separate measurements. Measure both axes loaded.')
    b.r('HOTUP','100K',V,'TH_LO',prec=True)
    b.r('HOTDN','9K76','TH_LO',G,prec=True)
    b.r('BADUP','3K32',V,'TH_HI',prec=True)
    b.r('BADDN','100K','TH_HI',G,prec=True)
    b.r('PU','2K2',V,'HOT_OK')
    b.cap('HI','10n','TH_HI',G)
    b.cap('LO','10n','TH_LO',G)
    for n in range(3):
        pairs=[]
        for leg in LEGS[n*2:n*2+2]:
            temp=leg+'_TEMP'
            b.r('P'+leg,'10K',V,temp,prec=True)
            b.cap('F'+leg,'100n',temp,G)
            pairs.extend([(temp,'TH_LO','HOT_OK'),('TH_HI',temp,'HOT_OK')])
        compare(b,'PAIR'+str(n),pairs)


def link(c):
    entry(c.block('IN',10))
    dump(c.block('D1',11),False)
    dump(c.block('D2',12),True)
    rails(c.block('LIMIT',13))
    thermal(c.block('T',14))
