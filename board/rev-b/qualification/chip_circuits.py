"""Independent two-terminal design review by function. See STRESS.md.

Design targets come from circuit calculations and interface intent. They are
not second-source evidence of the order code. Read the as-built value and
limits separately from the order-specific maker PDFs via chips.py. No import
of catalog, generator or symbol libraries here. All calculations in SI.
"""
from dataclasses import dataclass
from collections import Counter
import json
import math
import re
from inventory import OUT,ROOT,BOARD,write,digest,table

FAMILIES={
    'rc':('7b6f0ae72708ca4b38126f84b5407a3e970a94cb60bc1a0afdaeb25a23d839bb',
          'https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L',
          'Yageo RC V14, 14 Nov 2025, pp5–7 fig 10-1'),
    'rt':('00a9148c2958122200e8a93292e389392a795adcfe40562d6ca4f690d1e5d7d1',
          'https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L',
          'Yageo RT V17, 12 Feb 2026, pp4–6 fig 6')}

# Numeric capacitance keys in pF. The special names denote different
# dielectric or voltage requirements at equal nominal capacitance.
CAP={ # target pF, minimum DC class V, dielectric, case
    **{x:(x,50,'C0G','0603') for x in (56,100,130,220,330,1000,3300)},
    **{x:(x,50,'X7R','0603') for x in (2200,10000,15000,33000,47000,100000)},
    'ripple':(3300,50,'X7R','0603'),'snub':(2200,250,'C0G','1206'),
    'shield':(1000,2000,'X7R','1206'),'fast':(100000,100,'X7R','0805'),
    'link':(1500000,100,'X7R','1210'),'hv':(2200000,100,'X7R','1210'),
    '1u':(1000000,25,'X7R','0603'),'2u2':(2200000,25,'X7R','0805'),
    '4u7':(4700000,10,'X7R','0805'),'10u':(10000000,16,'X7R','0805'),
    '22u':(22000000,25,'X7R','1210')}

# Stress cases (local voltage difference across the device). See STRESS.md.
LINK=(50.4,60.3)
DRIVE=(15.39,16.5)
FLOAT=(15.275,16.5)
SAFE=(12.,14.)
SENSE=(5.,5.5)
BANK=(.5*(1+56.2/10.2),3.6)
LOGIC=(3.3,3.6)
LEGS=('AU','AV','AW','BU','BV','BW')


@dataclass(frozen=True)
class Need:
    kind:str
    target:float
    case:str
    tol:str
    minimum:float
    grade:str
    nodes:tuple
    purpose:str
    stress:tuple
    model:str
    power:tuple
    open_item:str


def divider(supply,r,total):
    return tuple(v*r/total for v in supply)


class Section:
    def __init__(self,book,block):
        self.book=book
        self.block=block

    def save(self,key,rule):
        name=self.block+'.'+key
        if name in self.book:
            raise ValueError('Repeated rule '+name)
        self.book[name]=rule

    def c(self,key,target,a,b,stress,role='supply bypass',todo='Check heating from ripple and the effective value in circuit.'):
        pf,v,grade,case=CAP[target]
        self.save(key,Need('capacitor',pf*1.e-12,case,'5%' if grade=='C0G' else '10%',
                           v,grade,(a,b),role,stress,'terminal voltage',(None,None),todo))

    def bypass(self,keys,supply='3V3',stress=BANK,target=100000):
        for key in keys.split():
            self.c(key,target,supply,'GND',stress)

    def r(self,key,res,a,b,stress,role='logic bias',*,precision=False,case='0603',
          model='static drop',power=None,todo='Check leakage, temperature and fault duration.'):
        if power is None:
            power=tuple(v*v/res if v is not None else None for v in stress)
        self.save(key,Need('resistor',res,case,'0.1%' if precision else '1%',
                           {'0402':50,'0603':75,'0805':150}[case],
                           'RT' if precision else 'RC',(a,b),role,stress,model,power,todo))

    def ladder(self,keys,res,nodes,supply,role='measurement divider',precision=True):
        for key,r,a,b in zip(keys.split(),res,nodes[:-1],nodes[1:],strict=True):
            self.r(key,r,a,b,divider(supply,r,sum(res)),role,precision=precision,
                   model='nominal series ratio',
                   todo='Check loading, input clamps, ratio error and a broken lower leg.')

    def line(self,key,r,a,b,role='signal damping',*,case='0603',logic=LOGIC,rate=None,cap=30.e-12):
        # CV²f includes both transitions. Assign all the load charging loss
        # to this resistor under a trial load. Event is a forced output short.
        w=None if rate is None else cap*logic[0]**2*rate
        self.r(key,r,a,b,logic,role,case=case,model=(
            'edge only, load unknown' if rate is None else f'{cap*1e12:g} pF at {rate/1e6:g} MHz')+
            ', event output short',power=(w,logic[1]**2/r),
            todo='Verify line load, output current limit, short survival and pulse train.')

    def low(self,keys,r,names):
        for k,n in zip(keys.split(),names.split(),strict=True):
            self.r(k,r,n,'GND',LOGIC)

    def pull(self,keys,r,names):
        for k,n in zip(keys.split(),names.split(),strict=True):
            self.r(k,r,'3V3',n,BANK)


def phase(s,p):
    n=lambda k:p+'_'+k
    s.bypass('CAND CMD COD COR')
    s.bypass('BI0 CGL','DRV15',DRIVE)
    s.bypass('BI1 BI2 CBL','DRV15',DRIVE,'22u')
    s.bypass('CDH CDL',target='2u2')
    for i in range(4):
        s.c('DC'+str(i),'link','LINK','GND',LINK,'local switching reservoir',
            'Check edge voltage, dielectric heating and lost capacitance under bias.')
    s.c('CDC','fast',n('DAMP'),'GND',LINK,'damped link reservoir',
        'Check ripple and paired 0.33 Ω pulse dissipation.')
    for key in ('BO0','CGH','BO1','CBH'):
        s.c(key,100000 if key in ('BO0','CGH') else '22u',n('FLOAT'),n('SW'),FLOAT,
            'isolated driver supply','Check differential ripple and startup charge with bias.')
    s.ladder('FB1 FB2',[51100,10000],[n('FLOAT'),n('FB'),n('SW')],FLOAT,'isolated supply feedback')
    s.c('CFB',330,n('FB'),n('SW'),(2.5,16.5),'isolated rail feedback')
    s.r('PGB',4700,'3V3',n('BIAS_BAD'),BANK)
    s.r('PUB',47000,'BLOCK_B','3V3',BANK)
    s.low('PDA PDE',47000,'ALLOW_A DRIVER_EN')
    s.r('LIM',68,n('FLOAT'),n('VAUX'),(.0124*68,.0191*68),
        'isolated sensor feed',case='0805',model='12.4 / 19.1 mA',
        todo='Shorted regulator input could receive converter current. Check limit and startup pulse.')
    g=n('GND_SENSE')
    s.c('CRIN','1u',n('VAUX'),g,FLOAT)
    for key in ('CMA','COA','CROUT'):
        s.c(key,'1u' if key=='CROUT' else 100000,n('V5ISO'),g,SENSE)
    s.r('REF',300,n('TRIP_REF'),g,(.03,.0303),'current trip reference',precision=True,
        model='100 / 101 µA source',todo='Use actual trip current tolerance. Check common-mode upset.')
    s.c('CREF',47000,n('TRIP_REF'),g,(.03,5.5),'trip reference filter')
    s.c('CWIN',220,n('WIN'),g,(.036,5.5),'trip input filter')
    s.c('CIN',1000,n('AINP'),n('AINN'),(.036,5.5),'differential current filter')
    for key,a,b in [('ISOP','SENSE_I','AINP'),('ISON','GND_SENSE','AINN'),('OCIN','SENSE_I','WIN')]:
        s.r(key,10,n(a),n(b),(.036,.06),'shunt input damping',model='72 / 120 A × 0.5 mΩ full step',
            todo='Check input current and fault impulse if a sense lead or shunt opens.')
    s.line('SD',33,n('DOUT'),n('SD'),rate=20e6)
    for side,src,bias in [('H',n('SW'),FLOAT),('L','GND',DRIVE)]:
        x=lambda stem:n(stem+side)
        s.r('PD'+side,2200,x('PWM'),'GND',LOGIC)
        s.r('RDT'+side,1000,x('RAW'),x('RC'),LOGIC,'command filter',
            model='1 nF full swing at 20 / 40 kHz',power=(1e-9*3.3**2*2e4,1e-9*3.6**2*4e4),
            todo='Check edge delay and reset pulse.')
        s.c('CDT'+side,1000,x('RC'),'GND',LOGIC,'command filter')
        s.c('BLK'+side,330,x('DES'),src,(6.3,12.6),'switch fault blanking',
            'Check tolerance against trigger time, leakage, diode injection and unpowered clamps.')
        s.c('SC'+side,'snub',x('SN'),src,(50.4,100.),'switch snubber',
            'Check peak from switching model, ripple temperature and pulse resistor.')
        s.c('GX'+side,3300,x('G'),src,(bias[0],20.),'gate capacitor',
            'Verify peak gate voltage, propagation and current in the damping resistors.')
        s.r('GS'+side,10000,x('G'),src,bias,'gate discharge')
        s.r('AUX'+side,3900,x('ON'),x('DA'),(bias[0],17.),'detector charging aid',case='0805',
            model='held high with 0 / −0.5 V anode',
            todo='Check sustained on-time at actual local temperature and diode drop.')
        s.r('DES'+side,1000,x('DES'),x('DA'),(1.,12.6),'detector input',
            model='1 mA trial / fault step',todo='Integrate clamp pulses. Verify peak and timing.')
        for mode,r in [('ON',51),('OFF',3.3)]:
            s.r(mode+side,r,x(mode),x('G'),bias,'gate drive '+mode.lower(),case='0805',
                model='edge amplitude, loss from transient current required',power=(None,None),
                todo='Integrate current squared at both edges. Check peak pulse and stalled drive.')


def dump(s,p):
    n=lambda x:p+'_'+x
    s.bypass('CBUS','LINK',LINK,'hv')
    s.bypass('CHF','LINK',LINK,'fast')
    s.bypass('CCMP CDRV','SAFE12',SAFE)
    s.bypass('CR','SAFE12',SAFE,'2u2')
    s.r('ZB',15000,'SAFE12',n('REF'),(9.5,14.),'shunt reference feed',precision=True)
    s.c('CZ',1000,n('REF'),'GND',(2.5,14.),'brake reference filter')
    s.ladder('A B C',[100000 if p=='D1' else 105000,105000,10000],
             ['LINK',n('MID'),n('DIV'),'GND'],LINK,'brake set point before feedback')
    s.c('FILTER',100,n('DIV'),'GND',(2.6,3.),'brake response')
    s.r('HY',1210000,n('CALL'),n('DIV'),SAFE,'brake hysteresis')
    s.r('PU',4700,'SAFE12',n('CALL'),SAFE)
    s.r('GS',10000,n('GATE'),'GND',SAFE,'brake gate discharge')
    s.ladder('OPEN1 OPEN2 OPEN3',[37400,37400,10000],[n('SW'),n('OMID'),n('CABLE'),'GND'],
             LINK,'cable continuity when brake is off',False)
    s.c('OPEN',1000,n('CABLE'),'GND',(6.,8.),'continuity filter')
    s.pull('PULL',4700,n('PRESENT'))


def primary(s,p):
    drive=p=='DRV'
    rail,v=('DRV15',DRIVE) if drive else ('SAFE12',SAFE)
    n=lambda x:p+'_'+x
    s.bypass('HF','LINK',LINK,'fast')
    s.bypass('IN0 IN1 IN2'+(' IN3' if drive else ''),'LINK',LINK,'hv')
    s.bypass('OUT0 OUT1',rail,v,'22u')
    s.ladder('TOP BOT',[590000 if drive else 453000,49900],[rail,n('FB'),'GND'],v,'buck feedback')
    s.c('CP',56,n('RIP'),n('FB'),v,'ripple injection')
    s.c('RIP','ripple',n('RIP'),rail,v,'ripple shaping')
    s.c('BST',2200,n('BST'),n('SW'),(5.,8.),'floating driver supply')
    s.r('RON',130000 if drive else 100000,n('RON'),'GND',(5.5,5.5),
        'switching period',model='pin ceiling for both cases',
        todo='Check pickup, maximum pin voltage and parasitic capacitance.')
    s.r('INJ',316000,n('SW'),n('RIP'),LINK,'ripple injection',case='0805',
        model='full link drop trial',todo='Check actual switching excursions.')
    if drive:
        # The switcher can sink PG15 before the pull-up can enable the next rail.
        s.r('ENH',91000,rail,'PG15',v,'power-good pull-up')
        s.r('ENL',15000,'PG15','GND',divider(v,15,106),'5 V enable bias')
    else:
        s.pull('PG',10000,'PG12')


def logic(s):
    s.c('BST',100000,'DC_BST','DC_SW',(5.,8.),'bootstrap')
    s.c('SS',33000,'DC_SS','GND',(1.,5.5),'start timing')
    s.bypass('HF','DRV15',DRIVE)
    s.bypass('CIN','DRV15',DRIVE,'22u')
    s.ladder('TOP BOT',[53600,10200],['5V','DC_FB','GND'],SENSE,'5 V feedback')
    s.bypass('OUT0 OUT1','5V',SENSE,'22u')
    s.bypass('CIN3','5V',SENSE,'10u')
    s.bypass('HF3 CSEQ','5V',SENSE)
    s.bypass('COUT3',target='22u')
    s.ladder('FT FB',[56200,10200],['3V3','DC_FB33','GND'],BANK,'logic feedback')
    s.pull('PG',10000,'PG33')
    s.ladder('UT UB',[3830,10000],['5V','DC_ARM5','GND'],SENSE,'5 V start detector')
    s.r('PU',10000,'5V','DC_RAMP_OK',SENSE,'reset pull-up')
    s.ladder('ENH ENL',[10000,10000],['DC_RAMP_OK','DC_EN33','GND'],
             divider(SENSE,2,3),'logic startup',False)
    s.c('WAIT',130,'DC_TWAIT','GND',SENSE,'logic startup delay')


def monitoring(book):
    s=Section(book,'IN')
    s.bypass('CI')
    s.ladder('V1 V2 V3',[10000,10000,1000],['LINK','LINK_MID','BR_V','GND'],LINK,'branch voltage')
    s.c('VFLT',1000,'BR_V','GND',divider(LINK,1,21),'branch voltage filter')
    s.ladder('ZH ZL',[300,300],['3V3','BR_ZERO','GND'],BANK,'current zero')
    s=Section(book,'LIMIT')
    s.bypass('CAMPS CDC CLINK','SAFE12',SAFE)
    s.c('CZ',1000,'REF_2V5','GND',(2.5,14.),'threshold reference')
    s.r('ZB',15000,'SAFE12','REF_2V5',(9.5,14.),'shunt feed',precision=True)
    s.pull('BOK DCOK IOK LOK VOK',2200,'BRAKE_RAIL_OK REG_OK CURRENT_OK LOGIC_OK VOLT_OK')
    s.r('IS',330,'BR_I','IMON',(.025,3.6),'branch current trip',
        model='loaded monitor / forced ground')
    s.r('FAIL',51100,'IMON','GND',BANK,'input open detection',precision=True)
    s.c('IF',330,'IMON','GND',BANK,'input open detection')
    s.ladder('UP MID LOW',[10200,20500,10000],['3V3','IHI','ILO','GND'],BANK,'current trip limits')
    for rail,lo,hi,key,v in [('LINK',38300,113000,'L',LINK),('DRV15',44200,56200,'D',DRIVE),
                         ('SAFE12',30100,45300,'S',SAFE),('5V',8660,11500,'F',SENSE),
                         ('3V3',2320,3830,'V',BANK)]:
        for k,r in [('L',lo),('H',hi)]:
            x=key+k
            split=rail=='LINK'
            net='LIMIT_'+x
            top=[r,r] if split else [r]
            s.ladder(x+'0 '+(x+'1 ' if split else '')+x+'R',top+[10000],
                [rail]+([net+'M'] if split else [])+[net,'GND'],v,rail+' window '+k)
            s.c(x+'F',100,net,'GND',divider(v,10000,sum(top)+10000),'window filter')
    s=Section(book,'T')
    s.bypass('CPAIR0 CPAIR1 CPAIR2','SAFE12',SAFE)
    s.ladder('BADUP BADDN',[3320,100000],['3V3','TH_HI','GND'],BANK,'sensor open')
    s.ladder('HOTUP HOTDN',[100000,9760],['3V3','TH_LO','GND'],BANK,'overtemperature')
    s.c('HI',10000,'TH_HI','GND',BANK,'thermal reference')
    s.c('LO',10000,'TH_LO','GND',BANK,'thermal reference')
    s.pull('PU',2200,'HOT_OK')
    for leg in LEGS:
        s.r('P'+leg,10000,'3V3',leg+'_TEMP',BANK,'thermistor feed',precision=True)
        s.c('F'+leg,100000,leg+'_TEMP','GND',BANK,'thermistor filter')


def safety(book):
    proof=Section(book,'PROOF')
    proof.bypass('CCROSS CPRE CRST CWAKE CWDA CWDB CZA CZB')
    proof.pull('PU',10000,'POR_OK')
    proof.pull('AUX',4700,'AUX_OK')
    proof.low('GO RWDA RWDB',2200,'ARM_REQ A_LIVE B_LIVE')
    proof.line('EN',33,'WAKE','DRIVER_EN','drive permission',case='0805')
    for j,(r,k) in enumerate([(249000,'UV'),(332000,'OV')]):
        proof.ladder(f'T{j} B{j}',[r,10000],['SAFE12','AUX_'+k,'GND'],SAFE,'brake rail supervisor')
    hold=Section(book,'HOLD')
    hold.bypass('CRUN')
    hold.low('SAFEA SAFEB',2200,'A_REL_CMD B_REL_CMD')
    for j,(a,b) in enumerate([('A_REL_INT','A_REL_OUT'),('B_REL_INT','B_REL_OUT'),
                               ('GRANTED','EXT_GRANT'),('BOTH_OK','EXT_OK')]):
        hold.r('R'+str(j),330,a,b,(3.3*330/10330,3.6),'support interface',
               model='loaded / shorted')
        hold.low('PD'+str(j),10000,b)
    for a in ('A','B'):
        pre=a+'_'
        for k in ('AUX_PWR_OK','DRV_OK','PH_OK','READY'):
            proof.pull(a+k,2200,pre+k)
        proof.c('CWT'+a,15000,pre+'TIME_R',pre+'TIME_C',BANK,'watchdog timing')
        proof.pull('WT'+a,10000,pre+'TIME_R')
        s=Section(book,'PERMIT'+a)
        s.bypass('CCHECK CCLOCK CFILTER CMON1 CMON2 CMON3 CMON4 CMON5 COUT CPEER CRUN CSEQ CTEST')
        for key,tail,r,source,cap in [('ARM','ARM_RC',10000,'ARM_REQ',1000),
                                  ('TEST','TEST_RC',47000,pre+'PROVING',100000)]:
            s.r('R'+key,r,source,pre+tail,BANK,'permission delay')
            s.c('CARM' if key=='ARM' else 'DELAY_TEST',cap,pre+tail,'GND',BANK,
                'permission delay','Check minimum pulse, maximum delay and reset at voltage and temperature corners.')
        s.line('FAN',33,*(('A_ALLOW','ALLOW_A') if a=='A' else ('B_DENY','BLOCK_B')),
               'shared veto distribution',case='0805')
        for key in ('EXTERNAL','HELD','KEY','STOP'):
            sig=pre+key
            for tag,first,last in [('IN',sig+'_RET',sig),('OUT','3V3',sig+'_SRC')]:
                s.r(tag+key,330,first,last,(BANK[0]*330/5360,3.6),'permission contact',
                   model='closed contact / shorted end',
                   todo='Check connector faults and field wiring isolation.')
            s.low('DOWN'+key,4700,sig)
            s.c('F'+key,'1u' if key=='KEY' else 1000,sig,'GND',BANK,'contact filter')


def feedback(book):
    s=Section(book,'SENS')
    s.bypass('CAMP CEE CTX')
    s.bypass('CB CB2',target='1u')
    s.line('CK',33,'MON_CLK_SRC','MON_CLK',rate=20e6)
    s.line('DO',33,'MON_DATA_SRC','MON_DATA',rate=20e6)
    s.line('EEDATA',220,'CAL_OUT','A_MON_IN','shared memory read',rate=20e6)
    s.low('PDCK PDDO',10000,'MON_CLK MON_DATA')
    s.pull('EESEL IDLEA IDLEB',4700,'CAL_N A_SSI B_SSI')
    s.low('MISOA MISOB',47000,'A_MON_IN B_MON_IN')
    for axis in ('A','B'):
        pre=axis+'_'
        for end in ('J','M'):
            for sign in ('N','P'):
                out=pre+end+'_CK'
                s.r('R'+axis+end+sign,10,out+'_'+sign,out+sign,(.30,1.50),'differential encoder drive',
                    model='30 mA trial / 150 mA single output short',
                    todo='AM26LV31E p5 restricts the single short to 1 s. Check pulse survival and a sustained cable fault.')
        adc=Section(book,'SENS'+axis)
        n=lambda key:'SENS'+axis+'_'+key
        adc.bypass('CA CD',target='1u')
        adc.bypass('CPWR','5V',SENSE)
        adc.bypass('CRX')
        adc.c('CDP','1u',n('DECAP'),'GND',BANK,'converter internal supply')
        adc.pull('CS',4700,pre+'ADC_N')
        adc.r('LIM',47500,n('ILIM'),'GND',SENSE,'sensor power current limit')
        adc.ladder('LOAD1 LOAD2',[10000,15000],[pre+'LOAD_IN',pre+'LOAD_DIV','GND'],SENSE,'load input')
        adc.c('LOAD_C',1000,pre+'LOAD_DIV','GND',divider(SENSE,3,5),'load input')
        adc.r('NTC',10000,'3V3',pre+'MOTOR_TEMP',BANK,'motor temperature',precision=True)
        adc.c('NTC_C',100000,pre+'MOTOR_TEMP','GND',BANK,'motor temperature')
        adc.ladder('SENS1 SENS2',[10000,10000],[pre+'SENSOR5',n('SENS5'),'GND'],SENSE,'sensor power monitor')
        adc.c('SENS_C',100000,n('SENS5'),'GND',divider(SENSE,1,2),'sensor power monitor')
        adc.c('SPLY','10u',pre+'SENSOR5','GND',SENSE,'sensor cable supply')
        for channel in 'ABDZ':
            adc.line('LP'+channel,47,n('IN_'+channel),pre+'ENC_'+channel,'encoder receiver',rate=10e6)
        adc.line('RDO',47,n('SDO'),pre+'MON_IN','converter data',rate=20e6)
        for j,leg in enumerate('UVW'):
            adc.r(f'RT{j}',590000,axis+leg+'_TEMP',n(f'TF{j}'),BANK,'phase temperature filter',precision=True)
            adc.c(f'CT{j}',100000,n(f'TF{j}'),'GND',BANK,'phase temperature filter')
        if axis=='B':
            adc.bypass('CREFI',target='1u')
            adc.c('CREFO','1u',n('REF25'),'GND',(2.5,3.6),'monitor reference')
        sources=['A_LOAD_BUF','BR_ZERO','IB_BUF'] if axis=='A' else ['B_LOAD_BUF','VB_BUF',n('REF25')]
        for j,src in enumerate(sources,4):
            cap=47000 if src=='BR_ZERO' else 2200
            adc.line(f'DRV{j}',47,src,n(f'CF{j}'),'input filter',rate=20e3,cap=cap*1.e-12)
            adc.c(f'LP{j}',cap,n(f'CF{j}'),'GND',BANK,'input filter')
        for j,src in enumerate([n('TF0'),n('TF1'),n('TF2'),pre+'MOTOR_TEMP',n('CF4'),
                                 n('CF5'),n('CF6'),n('SENS5')]):
            adc.r(f'LIM{j}',470,src,n(f'ADC{j}'),(.047,3.6),'sampling input',case='0402',
                  model='100 µA example / shorted input',
                  todo='Check acquisition settling, input injection and permitted sensor fault voltage.')


def data_paths(book):
    s=Section(book,'CAN')
    s.bypass('CP')
    for k in ('C2','CT1','CT2'):
        s.c(k,'4u7' if k=='C2' else 100000,'CAN_5V','CAN_GND',SENSE,'isolated cable supply')
    s.line('TX',33,'CAN_TX','CTX',rate=5e6)
    s.line('RX',100,'CRX','CAN_RX',rate=5e6)
    s.pull('PULL',2200,'CTX')
    s=Section(book,'ETH')
    for key,rail in [('ANA','PHY_3V3'),('IO','3V3')]:
        for i,c in enumerate((10000,100000,'1u','10u')):
            s.c(f'{key}{i}',c,rail,'GND',BANK,'Ethernet bypass')
    s.bypass('CXT')
    s.r('BIAS',6490,'PHY_BIAS','GND',BANK,'PHY bias')
    for k in 'RT':
        s.c('C'+k,100000,'CT_'+k,'GND',BANK,'transformer center tap',
            'Check Ethernet common mode and isolation transients.')
    s.c('SH','shield','CHASSIS','GND',(None,None),'shield coupling',
        'Define surge and insulation test levels. A DC class alone cannot qualify isolation.')
    s.low('MC',4700,'MDC')
    s.low('IDLE',2200,'TX_EN')
    s.pull('PD',10000,'NPD')
    s.pull('XEN',4700,'XT_EN')
    s.pull('MGT',2200,'MDIO')
    s.line('XT',22,'XT_OUT','XT25',rate=25e6)
    for key in ('MDC','TX_D0','TX_D1','TX_EN'):
        s.line(key,33,key+'_SRC',key,rate=2.5e6 if key=='MDC' else 50.e6)
    for i,n in enumerate('RX_D1 RX_D0 CRS_DV RX_ER CLK50 LINK_LED'.split()):
        s.r('STR'+str(i),2490,n,'GND',BANK,'startup configuration')
    s=Section(book,'SOM')
    s.bypass('B01 B23 B67')
    s.bypass('B3','MOD_3V3',LOGIC)
    s.bypass('B5','5V',SENSE)
    s.bypass('B5B','5V',SENSE,'10u')
    s.bypass('BB',target='4u7')
    s=Section(book,'JTAG')
    s.bypass('CREF','JTAG_REF',LOGIC)
    s.r('REF',470,'MOD_3V3','JTAG_REF',LOGIC,'programmer reference')
    s.r('MODE',4700,'MOD_3V3','JTAG_TMS',LOGIC)
    s.low('CLK',4700,'JTAG_TCK')
    for k in ('TCK','TDI','TDO','TMS'):
        s.line(k,33,'JT_'+k,'JTAG_'+k,rate=10.e6)
    s=Section(book,'SCAN')
    s.bypass('C0 C1 C2 C3 C4')
    clk=Section(book,'CLK')
    clk.bypass('CCLK')
    clk.bypass('HF',target='1u')
    clk.low('ZERO',2200,'SAMPLE_CLK')
    s=Section(book,'IO')
    s.bypass('CU')
    for i,leg in enumerate(LEGS):
        clk.line('LINE'+str(i),40.2,leg+'_CLK_DRV',leg+'_MCLK',rate=20.e6)
        for k in ('H','L'):
            key=leg+'_PWM'+k
            s.line(key,33,key+'_SRC',key,rate=40.e3)
    for key in ('A_CLOSED','B_CLOSED','A_PUSH','B_PUSH','BOTH_OK','GRANTED','POR_OK','WAITING'):
        s.line(key,1000,key,'READ_'+key,'state readback',rate=1.e6)
    for key in ('ARM_REQ','A_LIVE','B_LIVE','A_REL_CMD','B_REL_CMD','SCAN_CLK_SRC'):
        s.low('DN'+key,2200,'MOD_'+key)
    for key in ('READY','DONE'):
        s.low('DN'+key,47000,'RAW_'+key)
        s.r('UP'+key,4700,'MOD_3V3','RAW_'+key,LOGIC)
    s.pull('SLP',4700,'SCAN_LOAD')
    s.line('SER',33,'SCAN_Q4','SCAN_IN',rate=20.e6)
    s.line('SC',33,'SCAN_CLK_SRC','SCAN_CLK',rate=20.e6)
    s.line('SL',33,'SCAN_LOAD_SRC','SCAN_LOAD',rate=20.e6)


def targets():
    book={}
    for leg in LEGS:
        phase(Section(book,leg),leg)
    for d in ('D1','D2'):
        dump(Section(book,d),d)
    for p in ('DRV','SAFE'):
        primary(Section(book,p),p)
    logic(Section(book,'DC'))
    for fn in (monitoring,safety,feedback,data_paths):
        fn(book)
    return book


def validate(rule,f,sheet):
    failures=[]
    if sheet['code']!=f['mpn'] or sheet['maker']!=f['maker']:
        failures.append('source identity')
    if f['dnp'] or f['no_bom'] or f['no_place']:
        failures.append('unexpected assembly exclusion')
    if sorted((p['pin'],p['net']) for p in f['pads'])!=[('1',rule.nodes[0]),('2',rule.nodes[1])]:
        failures.append('pin assignment')
    if sheet['case']!=rule.case or sheet['component']!=rule.kind:
        failures.append('package or technology')
    if not math.isclose(sheet['nominal'],rule.target,rel_tol=1.e-9):
        failures.append('nominal')
    if sheet['tolerance']!=rule.tol or sheet['DC_limit_V']<rule.minimum:
        failures.append('tolerance or DC class')
    if rule.kind=='capacitor':
        if sheet['coefficient']!=rule.grade:
            failures.append('dielectric')
    else:
        grade=re.fullmatch(r'-/\+(\d+) ppm/C',sheet['coefficient'])
        if not f['mpn'].startswith(rule.grade) or not grade or int(grade[1])>(25 if rule.grade=='RT' else 200):
            failures.append('resistor grade')
    return failures


def resistance_bounds(sheet):
    # Temperature test point 100 °C. Allow another 25 K in the element.
    tcr=int(re.fullmatch(r'-/\+(\d+) ppm/C',sheet['coefficient'])[1])
    error=float(sheet['tolerance'].rstrip('%'))*.01+100.*tcr*1.e-6
    return 1.-error,1.+error


def rating(sheet,ambient):
    if not sheet['W_at_70C'] or sheet['temperature_C']!=[-55,155] or ambient< -55:
        raise ValueError('No matching RC/RT derating curve')
    rated=min(sheet['W_at_70C'],{'0402':.0625,'0603':.1,'0805':.125}[sheet['case']])
    return rated*max(0.,min(1.,(155.-ambient)/85.))


def assess(rule,f,sheet):
    errors=validate(rule,f,sheet)
    normal,event=rule.stress
    watts,event_watts=rule.power
    v=sheet['DC_limit_V']
    hot=full=upper=crossover=ev_bound=None
    flags=[]
    if not errors and rule.kind=='resistor':
        full=rating(sheet,70.)
        hot=rating(sheet,100.)
        lo,hi=resistance_bounds(sheet)
        if watts is not None:
            # P=V²/R. For a divider the supply bound in the denominator
            # can conservatively be infinity. I²R uses Rmax.
            factor=((hi/lo)**2/lo if rule.model=='nominal series ratio' else
                    hi if 'mA' in rule.model or 'µA source' in rule.model else 1./lo)
            upper=watts*factor
            if upper>0:
                crossover=155.-85.*upper/full if upper<=full else None
            if upper>full:
                flags.append('study exceeds 70 C rating')
            elif upper>hot:
                flags.append('study exceeds 100 C rating')
            elif upper>.8*hot:
                flags.append('study uses over 80% at 100 C')
            if event_watts is not None:
                ev_bound=event_watts*factor
                if ev_bound>hot:
                    flags.append('check event duration')
        else:
            flags.append('repetitive loss unbounded')
    if normal is None or event is None:
        flags.append('missing stress')
    if normal is not None and normal>v:
        flags.append('study exceeds DC class')
    if event is not None and event>v:
        flags.append('event exceeds DC class')
    action=rule.open_item
    if errors:
        action='Resolve '+', '.join(errors)+' before using this estimate.'
    return dict(ref=f['ref'],function=f['function'],maker=f['maker'],code=f['mpn'],
                role=rule.purpose,expected1=rule.nodes[0],expected2=rule.nodes[1],
                expected_SI=rule.target,tolerance=rule.tol,grade=rule.grade,package=rule.case,
                configuration='discrepancy' if errors else 'verified within scope',
                errors=' / '.join(errors),model=rule.model,trial_V=normal,event_V=event,DC_class_V=v,
                trial_W=watts,event_W=event_watts,trial_bound_W=upper,event_bound_W=ev_bound,
                limit70_W=full,limit100_W=hot,trial_max_ambient_C=crossover,
                stress='unverified' if errors or normal is None else 'partial',
                flags=' / '.join(flags),next=action,source_sha256=sheet['sha256'])


def review(board,docs):
    targets_by_role=targets()
    devices=[v for v in board.values() if v['maker'] in ('KEMET','Yageo')]
    actual=Counter(r['function'] for r in devices)
    expected=Counter(targets_by_role.keys())
    if actual!=expected:
        raise ValueError(f'Unexpected power or signal paths, absent {expected-actual}, extra {actual-expected}')
    return [assess(targets_by_role[f['function']],f,docs[f['mpn']])
            for f in sorted(devices,key=lambda x:x['ref'])]


def run(folder):
    for family,(sha,_,_) in FAMILIES.items():
        if digest(ROOT/'docs'/'datasheets'/'revb'/('yageo-'+family+'.pdf'))!=sha:
            raise ValueError('Recheck resistor derating curves')
    board,sheets,rec=[json.loads((folder/(tag+'.json')).read_text())
                          for tag in ('board','chip-sources','reconciliation')]
    if rec['board_sha256']!=digest(BOARD) or rec['mismatches']:
        raise ValueError('Reconcile the current board first')
    results=review(board,sheets)
    table(folder/'chip-circuits.csv',results)
    issues=[r['ref']+' '+r['errors'] for r in results if r['errors']]
    flags=Counter(x for r in results if r['flags'] for x in r['flags'].split(' / '))
    for r in results:
        if 'rating' in r['flags'] or 'DC class' in r['flags']:
            print(r['ref'],r['function'],r['flags'])
    print(len(results),'uses,',len({r['code'] for r in results}),'distinct codes',dict(flags))
    write(folder/'chip-circuits.json',dict(board=rec['board_sha256'],families=FAMILIES,
        count=len(results),findings=flags,issues=issues,
        inputs={f:digest(folder/f) for f in ('board.json','chip-sources.json','chip-circuits.csv')}))
    if issues:
        raise ValueError(issues)
    return results


if __name__=='__main__':
    run(OUT/'live')
