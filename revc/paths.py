"""Static boundary between the logic, the archived connections and the plant.

Expected terminals are hand assigned, never copied from a simulation result.
Physical paths come from the sealed circuit, independent of simulated logic.
"""
from collections import Counter
from dataclasses import dataclass
from .held import HERE, EVIDENCE, LEGS, read, by_pin, need, digest, canonical

MAP = HERE/'reference/terminals.txt'
NOTES = ('A_CLOSED','B_CLOSED','WAITING','GRANTED','BOTH_OK','A_PUSH','B_PUSH','POR_OK')
BUFFER = ('A_LIVE','B_LIVE','ARM_REQ','A_REL_CMD','B_REL_CMD','SCAN_CLK_SRC')
DIRECTIONS = dict(i='input',o='output',p='power_in',v='power_out',a='passive',
                  b='bidirectional',x='no_connect',c='open_collector')
SCAN_NAMES = (
    'PWM_IDLE B_TOKEN A_TOKEN B_LIFE A_LIFE D2_PRESENT D1_PRESENT BRAKE_RAIL_OK '
    'CURRENT_OK HOT_OK VOLT_OK LOGIC_OK REG_OK AUX_OK PG33 PG12 '
    'SECURED CFG_READY BW_BIAS_BAD BV_BIAS_BAD BU_BIAS_BAD AW_BIAS_BAD AV_BIAS_BAD AU_BIAS_BAD '
    'B_RUN B_WD_OK B_EXTERNAL B_HELD B_AUX_PWR_OK B_PH_OK B_DRV_OK B_READY '
    'A_RUN A_WD_OK A_EXTERNAL A_HELD A_AUX_PWR_OK A_PH_OK A_DRV_OK A_READY').split()


@dataclass(frozen=True)
class Terminal:
    contact: str
    ball: str
    direction: str
    name: str
    role: str


def binding(text=None):
    if text is None:
        text = MAP.read_text()
    rows = [Terminal(*v.split()) for v in text.splitlines() if v and not v.startswith('#')]
    need(len(rows)==64 and all(len({getattr(row,k) for row in rows})==64
                               for k in ('name','contact','ball')), 'Terminal set')
    return {row.name:row for row in rows}


def physical_net(port):
    if port in NOTES:
        return 'READ_'+port
    if port in BUFFER:
        return 'MOD_'+port
    if port.endswith(('_PWMH','_PWML')):
        return port+'_SRC'
    return port


def compare_contacts(a, expected):
    module = by_pin(a.modules,('Baseboard','Pin'))
    keys = {(j,str(k)) for j in ('J2501','J2502') for k in range(1,61)}
    need(module.keys()==a.contacts.keys()==keys, 'Socket population')
    actual = {}
    for key in sorted(keys):
        q = module[key]
        record = a.contacts[key]
        port, ball = q['Port'],q['Ball']
        need(record['constraint']==port and q['Module']==record['connector'],
             f'Module drawing {key}')
        net = a.pin(*key)
        need(q['Net']==record['observed']==record['required']==net, f'Socket net {key}')
        need(DIRECTIONS[q['Direction']]==record['direction'],f'Socket direction {key}')
        if not port:
            continue
        need(port in expected and port not in actual, f'Unexpected port {port}')
        plan = expected[port]
        need(a.loc.get(port)==ball==plan.ball==record['ball'], f'FPGA pin {port}')
        need(plan.contact=='.'.join(key), f'Carrier contact {port}')
        need(plan.direction==q['Direction'], f'Port direction {port}')
        need(record['bank']==q['Bank'] and net==physical_net(port), f'Bank or function {port}')
        actual[port] = dict(ball=ball, bank=int(q['Bank']), pin=plan.contact, net=net,
                            direction=record['direction'], role=plan.role,
                            manufacturer_page=int(record['gowin_pdf_page']))
    need(actual.keys()==expected.keys()==a.loc.keys(), 'Top-level port coverage')
    return actual


R10 = 'RC0603FR-0710RL'
R1K = 'RC0603FR-071KL'
R33 = 'RC0603FR-0733RL'
C1N = 'CC0603JRNPO9BN102'
SWITCH = 'IPT067N20NM6ATMA1'


def check_path(a):
    """Require exact endpoint identities before using reduced models."""
    checked = set()
    def part(ref, code, *nets):
        need(a.mpn[ref] == code, f'Part changed {ref} {a.mpn[ref]} vs {code}')
        for n,net in enumerate(nets,1):
            if net is None:
                continue
            need(a.pin(ref,n)==net, f'Path {ref}.{n} was {a.pin(ref,n)} expected {net}')
            checked.add((ref,n))
    def two(ref, code, one, other):
        part(ref, code, one, other)

    for ix,leg in enumerate(LEGS):
        axis = leg[0]
        def ref(prefix,n):
            return prefix+str((ix+1)*100+n)
        def l(signal):
            return leg+'_'+signal
        def x(signal):
            return axis+'_'+signal
        part(ref('J',1),'WIRE_6MM2',l('MOTOR'))
        part(ref('R',1),'CSS2H-2512R-L500F',l('SW'),l('MOTOR'),l('GND_SENSE'),l('SENSE_I'))
        # Positive phase current leaves the bridge, so the shunt's
        # motor-side Kelvin pin is negative relative to the switch side.
        two(ref('R',19),R10,l('SENSE_I'),l('AINP'))
        two(ref('R',20),R10,l('GND_SENSE'),l('AINN'))
        two(ref('C',28),C1N,l('AINP'),l('AINN'))
        part(ref('U',5),'AMC1306M05DWVR',l('V5ISO'),l('AINP'),l('AINN'),l('GND_SENSE'),
             'GND',l('DOUT'),l('MCLK'),'3V3')
        two(ref('R',21),R33,l('DOUT'),l('SD'))
        two(ref('R',22),R10,l('SENSE_I'),l('WIN'))
        two(ref('C',31),'CC0603JRNPO9BN221',l('WIN'),l('GND_SENSE'))
        two(ref('R',23),'RT0603BRD07300RL',l('TRIP_REF'),l('GND_SENSE'))
        part(ref('U',6),'AMC23C12DWVR',l('V5ISO'),l('WIN'),l('TRIP_REF'),l('GND_SENSE'),
             'GND',x('PH_OK'),'GND','3V3')
        two('R'+str(2201+ix),'RC0603FR-0740R2L',l('CLK_DRV'),l('MCLK'))
        # The delayed copies of the raw commands gate both inputs to each driver.
        part(ref('U',7),'SN74HCS08PWR',l('PWMH'),'ALLOW_A',l('RAWH'),l('RAWH'),l('RCH'),
             l('CMDH'),'GND',l('RAWL'),l('PWML'),'ALLOW_A',l('CMDL'),l('RAWL'),l('RCL'),'3V3')
        part(ref('U',8),'SN74HCS32PWR',l('RAWH'),l('RCH'),l('HOLDH'),l('HOLDH'),'BLOCK_B',
             l('DISL'),'GND',l('HOLDL'),l('RAWL'),l('RCL'),l('DISH'),l('HOLDL'),'BLOCK_B','3V3')
        for side,s in enumerate('HL'):
            source,drain,volts = (('GND',l('SW'),'DRV15') if side else (l('SW'),'LINK',l('FLOAT')))
            pin = l('G'+s)
            part(ref('Q',1+side),SWITCH,pin,*[source]*7,drain)
            two('R'+str(2623+2*ix+side),R33,l('PWM'+s+'_SRC'),l('PWM'+s))
            two(ref('R',24+2*side),'RC0603FR-072K2L',l('PWM'+s),'GND')
            two(ref('R',25+2*side),R1K,l('RAW'+s),l('RC'+s))
            two(ref('C',35+side),C1N,l('RC'+s),'GND')
            part(ref('U',1+side),'UCC21750DWR',source,l('DES'+s),source,l('ON'+s),volts,
                 l('OFF'+s),pin,source,'GND',l('CMD'+s),l('DIS'+s),x('READY'),x('DRV_OK'),
                 'DRIVER_EN','3V3','NC')
            two(ref('R',7+3*side),'RC0805FR-0751RL',l('ON'+s),pin)
            two(ref('R',8+3*side),'RC0805FR-073R3L',l('OFF'+s),pin)
            two(ref('R',2+2*side),'RC0603FR-0710KL',pin,source)
            two(ref('C',1+2*side),'CC0603JRNPO9BN332',pin,source)
    part('U2201','SN74LVC244APWR','GND','SAMPLE_CLK','NC','SAMPLE_CLK','BW_CLK_DRV',
         'SAMPLE_CLK','BV_CLK_DRV','GND','BU_CLK_DRV','GND','SAMPLE_CLK','NC',
         'SAMPLE_CLK','AW_CLK_DRV','SAMPLE_CLK','AV_CLK_DRV','GND','AU_CLK_DRV','GND','3V3')

    part('U2101','AM26LV31EIPWR','A_SSI','A_J_CK_P','A_J_CK_N','3V3','A_M_CK_N',
         'A_M_CK_P','A_SSI','GND','B_SSI','B_J_CK_P','B_J_CK_N','GND','B_M_CK_N',
         'B_M_CK_P','B_SSI','3V3')
    for ix,axis in enumerate('AB'):
        def x(s):
            return axis+'_'+s
        def n(k):
            return str(1900+100*ix+k)
        def rx(c):
            return 'SENS'+axis+'_IN_'+c
        part('J'+n(1),'BM12B-GHS-TBT(LF)(SN)',x('SENSOR5'),'GND',x('RX_AP'),x('RX_AN'),
             x('RX_BP'),x('RX_BN'),x('RX_ZP'),x('RX_ZN'),x('M_CKP'),x('M_CKN'),x('MOTOR_TEMP'),'GND')
        part('J'+n(2),'BM08B-GHS-TBT(LF)(SN)',x('SENSOR5'),'GND',x('J_CKP'),x('J_CKN'),
             x('RX_DP'),x('RX_DN'),x('LOAD_IN'),'GND')
        part('U'+n(9),'AM26LV32EIPWR',x('RX_AN'),x('RX_AP'),rx('A'),'3V3',rx('B'),
             x('RX_BP'),x('RX_BN'),'GND',x('RX_ZN'),x('RX_ZP'),rx('Z'),'GND',
             rx('D'),x('RX_DP'),x('RX_DN'),'3V3')
        for k,c in enumerate('ABZD'):
            two('R'+n(7+2*k),'ERJ-P08F1200V',x('RX_'+c+'P'),x('RX_'+c+'N'))
            two('R'+n(8+2*k),'RC0603FR-0747RL',rx(c),x('ENC_'+c))
        for k,c in enumerate(('M_CK_P','M_CK_N','J_CK_P','J_CK_N')):
            two('R'+str(2101+5*ix+k),R10,x(c),x(c[:-2]+c[-1]))
    part('U2601','SN74LVC244APWR','GND','MOD_A_LIVE','MOD_DONE','MOD_B_LIVE','CFG_READY',
         'MOD_ARM_REQ','SCAN_CLK_SRC','MOD_A_REL_CMD','B_REL_CMD','GND','MOD_B_REL_CMD',
         'A_REL_CMD','MOD_SCAN_CLK_SRC','ARM_REQ','RAW_READY','B_LIVE','RAW_DONE','A_LIVE','GND','3V3')
    for k,n in enumerate(NOTES):
        two('R'+str(2611+k),R1K,n,'READ_'+n)
    two('R2619',R33,'SCAN_CLK_SRC','SCAN_CLK')
    two('R2620',R33,'SCAN_LOAD_SRC','SCAN_LOAD')
    two('R2622',R33,'SCAN_Q4','SCAN_IN')
    for ix in range(5):
        p = 'U'+str(2801+ix)
        bits = SCAN_NAMES[32-8*ix:40-8*ix]
        for k,r in enumerate(a.scan[32-8*ix:40-8*ix]):
            need((int(r['Bit']),r['Input'],r['Register'],r['Net']) ==
                 (32-8*ix+k,'HGFEDCBA'[k],p,bits[k]),f'Diagnostic scan {p}')
        part(p,'SN74HCS165PWR','SCAN_LOAD','SCAN_CLK',*bits[3::-1],'NC','GND',
             'SCAN_Q'+str(ix),'SCAN_Q'+str(ix-1) if ix else 'GND',*bits[:3:-1],'GND','3V3')
    need(len(a.scan)==40,'Status frame length')
    two('R1519','RC0805FR-0733RL','WAKE','DRIVER_EN')
    two('R1615','RC0805FR-0733RL','A_ALLOW','ALLOW_A')
    two('R1715','RC0805FR-0733RL','B_DENY','BLOCK_B')
    part('U1801','SN74HCS08PWR','A_ALLOW','B_ALLOW','GRANTED','A_BASE','B_BASE','BOTH_OK',
         'GND','A_REL_INT','GRANTED','A_REL_CMD','B_REL_INT','GRANTED','B_REL_CMD','3V3')
    for ix,x in enumerate('AB'):
        two('R'+str(1801+ix*2),'RC0603FR-07330RL',x+'_REL_INT',x+'_REL_OUT')
    part('J1801','BM08B-GHS-TBT(LF)(SN)','A_REL_OUT','GND','B_REL_OUT','GND',
         'EXT_GRANT','GND','EXT_OK','GND')
    return checked


def report():
    a = read()
    ports = compare_contacts(a,binding())
    seen = check_path(a)
    return dict(**a.revision, logic_map=digest(MAP), ports=ports,
                scan_bit_order=SCAN_NAMES, explicit_device_pins=len(seen),
                explicit_devices=len({k for k,_ in seen}))


if __name__ == '__main__':
    result = report()
    dest = EVIDENCE/'article.json'
    dest.write_text(canonical(result))
    print(result['contacts'],'contacts,',len(result['ports']),'physical ports,',
          result['explicit_device_pins'],'pins checked on',result['explicit_devices'],'devices and features')
