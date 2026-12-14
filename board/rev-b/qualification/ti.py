"""Order and pin transcriptions from TI documents. No CAD inputs.

Use the package column for the stated ordering option, reading the top
view. In these transcriptions / denotes a second function, a leading !
means active low and EP is the exposed pad. Page numbers use the PDF index.
Verify the printed order row and addendum against pinned source bytes.
"""
from pathlib import Path
import json
import re
import subprocess
from inventory import ROOT,digest

TI='Texas Instruments'
DOC=ROOT/'docs'/'datasheets'
QUAD2='1A 1B 1Y 2A 2B 2Y GND 3Y 3A 3B 4Y 4A 4B VCC'
TRIPLE3='1A 1B 2A 2B 2C 2Y GND 3Y 3A 3B 3C 1Y 1C VCC'
ON_TIME='GND VIN EN/UVLO RON FB PGOOD BST SW EP'
# Device, order sheet, package drawing, order page, outline page,
# pin page(s), absolute rating page, operating page, pin order.
SPECS=[
 ('ADS7038IRTER','ads7038','RTE0016C',78,83,'3',4,4,
  'AIN2/GPIO2 AIN3/GPIO3 AIN4/GPIO4 AIN5/GPIO5 AIN6/GPIO6 AIN7/GPIO7 AVDD DECAP GND DVDD !CS SDO SCLK SDI AIN0/GPIO0 AIN1/GPIO1 EP'),
 ('AM26LV31EIPWR','am26lv31e','PW0016A',17,28,'3',4,4,'1A 1Y 1Z G 2Z 2Y 2A GND 3A 3Y 3Z !G 4Z 4Y 4A VCC'),
 ('AM26LV32EIPWR','am26lv32e','PW0016A',14,25,'3',4,4,'1B 1A 1Y G 2Y 2A 2B GND 3B 3A 3Y !G 4Y 4A 4B VCC'),
 ('AMC1306M05DWVR','amc1306m05','DWV0008A',36,41,'3',4,4,'AVDD AINP AINN AGND DGND DOUT CLKIN DVDD'),
 ('AMC23C12DWVR','amc23c12','DWV0008A',36,41,'3',4,5,'VDD1 IN REF GND1 GND2 OUT LATCH VDD2'),
 ('DP83825IRMQR','dp83825i','RMQ0024A',92,96,'3–4',5,5,
  'TX_EN 50MHzOut/LED2 !INTR/!PWRDN LED0 !RST VDDA3V3 RD_M RD_P GND TD_M TD_P XO XI/50MHzIn RBIAS MDIO MDC RX_D1 RX_D0 VDDIO CRS_DV GND RX_ER TX_D0 TX_D1 EP'),
 ('ESD2CAN24DBZRQ1','esd2can24-q1','DBZ0003A',16,23,'3',4,5,'IO IO GND'),
 ('INA240A1PWR','ina240','PW0008A',27,36,'3',4,4,'NC IN+ IN- GND VS REF2 REF1 OUT'),
 ('ISO1042DWR','iso1042','DW0016B',36,45,'2–3',5,5,
  'VCC1 GND1 TXD NC RXD NC NC GND1 GND2 GND2 VCC2 CANL CANH NC GND2 VCC2'),
 ('LM2901BIPWR','lm2901b','PW0014A',28,51,'4',5,6,
  'OUT1 OUT2 VCC IN2- IN2+ IN1- IN1+ IN3- IN3+ IN4- IN4+ GND OUT4 OUT3'),
 ('LM2903BIDR','lm2903b','D0008A',23,43,'3',4,4,'1OUT 1IN- 1IN+ GND 2IN+ 2IN- 2OUT VCC'),
 ('LM4050AEM3-2.5/NOPB','lm4050-n','DBZ0003A',25,43,'3',4,5,'K A NC'),
 ('LM5013DDAR','lm5013','DDA0008B',30,35,'4',5,6,ON_TIME),
 ('LM5164DDAR','lm5164','DDA0008B',34,28,'3',4,4,ON_TIME),
 ('REF3425IDBVR','ref34','DBV0006A',24,26,'4',5,5,'GND_F GND_S EN IN OUT_S OUT_F'),
 ('SN74HCS08PWR','sn74hcs08','PW0014A',16,30,'3',4,4,QUAD2),
 ('SN74HCS11PWR','sn74hcs11','PW0014A',16,23,'3',4,4,TRIPLE3),
 ('SN74HCS14PWR','sn74hcs14','PW0014A',18,22,'3',4,4,'1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC'),
 ('SN74HCS165PWR','sn74hcs165','PW0016A',20,32,'3',4,4,'SH/!LD CLK E F G H !QH GND QH SER A B C D CLK_INH VCC'),
 ('SN74HCS21PWR','sn74hcs21','PW0014A',15,22,'3',4,4,'1A 1B NC 1C 1D 1Y GND 2Y 2A 2B NC 2C 2D VCC'),
 ('SN74HCS27PWR','sn74hcs27','PW0014A',15,22,'3',4,4,TRIPLE3),
 ('SN74HCS32PWR','sn74hcs32','PW0014A',17,31,'3',4,4,QUAD2),
 ('SN74HCS74PWR','sn74hcs74','PW0014A',17,28,'3',4,4,'!1CLR 1D 1CLK !1PRE 1Q !1Q GND !2Q 2Q !2PRE 2CLK 2D !2CLR VCC'),
 ('SN74LVC1G123DCTR','sn74lvc1g123','DCT0008A',19,23,'3',4,5,'A B !CLR GND Q Cext Rext/Cext VCC'),
 ('SN74LVC244APWR','sn74lvc244a','PW0020A',20,30,'3–4',5,6,
  '!1OE 1A1 2Y4 1A2 2Y3 1A3 2Y2 1A4 2Y1 GND 2A1 1Y4 2A2 1Y3 2A3 1Y2 2A4 1Y1 !2OE VCC'),
 ('TPS628303KRZER','tps628302','RZE0008A',30,38,'4',5,5,'VIN GND MODE FB VOS PG SW EN'),
 ('TLV76050DBZR','tlv760','DBZ0003A',17,21,'3',4,4,'OUT IN GND'),
 ('TLV9064IPWR','tlv9064','PW0014A',37,89,'8',10,10,
  'OUT1 IN1- IN1+ V+ IN2+ IN2- OUT2 OUT3 IN3- IN3+ V- IN4+ IN4- OUT4'),
 ('TPD2E007DCKR','tpd2e007','DCK0003A',10,13,'3',4,4,'IO1 IO2 GND'),
 ('TPD4E05U06DQAR','tpd4e05u06','DQA0010A',37,28,'4',6,6,'D1+ D1- GND D2+ D2- NC NC GND NC NC'),
 ('TPD4E1U06DBVR','tpd4e1u06','DBV0006A',14,18,'3',4,4,'D1+ GND D2+ D2- NC D1-'),
 ('TPS2553DBVR','tps2553','DBV0006A',29,36,'4',5,5,'IN GND EN !FAULT ILIM OUT'),
 # No DDC mechanical pages in this revision. Use TI TLV62569 p24–26 drawing.
 ('TPS3700DDCR','tps3700','DDC0006A',23,None,'4',5,5,'OUTA GND INA+ INB- VDD OUTB'),
 ('TPS3808G33DBVR','tps3808','DBV0006A',22,36,'4',5,5,'!RESET GND !MR CT SENSE VDD'),
 ('TPS62933DRLR','tps62933','DRL0008A',44,48,'3–4',5,5,'RT EN VIN GND SW BST SS FB'),
 ('UCC14141QDWNRQ1','ucc14141-q1','DWN0036A',49,53,'4–5',6,6,
  'GNDP GNDP !PG ENA GNDP VIN VIN '+'GNDP '*11+'VEE '*9+'VDD VDD VEE VEE RLIM FBVEE FBVDD VEEA VEE'),
 ('UCC21750DWR','ucc21750','DW0016B',47,52,'3',4,4,'AIN DESAT COM OUTH VDD OUTL CLMPI VEE GND IN+ IN- RDY !FLT !RST/EN VCC APWM')
]

# Mechanical outlines from the named TI drawings in SPECS. All sizes in mm.
# Horizontal lead span, body X, body Y, maximum Z, lead pitch (on the
# two-lead side for 3-pin parts), terminal width and lead contact length.
# For leadless parts span is body width. The 3x3 RMQ has special corners.
OUTLINES={
 'RZE0008A':((.9,1.1),(.9,1.1),(1.9,2.1),.8,.5,(.20,.30),(.325,.425)),
 'RTE0016C':((2.9,3.1),(2.9,3.1),(2.9,3.1),.8,.5,(.18,.30),(.30,.50)),
 'PW0016A':((6.2,6.6),(4.3,4.5),(4.9,5.1),1.2,.65,(.17,.30),(.50,.75)),
 'DWV0008A':((11.25,11.75),(7.4,7.6),(5.75,5.95),2.8,1.27,(.31,.51),(.5,1.0)),
 'RMQ0024A':((2.9,3.1),(2.9,3.1),(2.9,3.1),.8,(.4,.5),(.15,.25),(.15,.30)),
 'DBZ0003A':((2.10,2.64),(1.2,1.4),(2.80,3.04),1.12,1.9,(.30,.50),(.2,.6)),
 'PW0008A':((6.2,6.6),(4.3,4.5),(2.9,3.1),1.2,.65,(.19,.30),(.50,.75)),
 'DW0016B':((9.97,10.63),(7.4,7.6),(10.1,10.5),2.65,1.27,(.31,.51),(.4,1.27)),
 'PW0014A':((6.2,6.6),(4.3,4.5),(4.9,5.1),1.2,.65,(.17,.30),(.50,.75)),
 # 4214825/C note 1. Controlling inches times exactly 25.4.
 'D0008A':((5.7912,6.1976),(3.81,3.9878),(4.8006,5.0038),1.7526,1.27,(.3048,.508),(.4064,1.27)),
 'DDA0008B':((5.8,6.2),(3.8,4.0),(4.8,5.),1.7,1.27,(.31,.51),(.4,1.27)),
 'DBV0006A':((2.6,3.),(1.45,1.75),(2.75,3.05),1.45,.95,(.25,.5),(.3,.6)),
 'DCT0008A':((3.95,4.25),(2.9,3.1),(2.9,3.1),1.3,.65,(.15,.30),(.2,.6)),
 'PW0020A':((6.2,6.6),(4.3,4.5),(6.4,6.6),1.2,.65,(.19,.30),(.50,.75)),
 'DDC0006A':((2.55,3.05),(1.45,1.75),(2.75,3.05),1.1,.95,(.3,.5),(.3,.6)),
 'DCK0003A':((1.8,2.4),(1.1,1.4),(1.85,2.15),1.1,1.3,(.15,.3),(.26,.46)),
 'DQA0010A':((.9,1.1),(.9,1.1),(2.4,2.6),.55,.5,(.15,.25),(.30,.43)),
 'DRL0008A':((1.5,1.7),(1.1,1.3),(2.,2.2),.6,.5,(.17,.27),(.2,.4)),
 'DWN0036A':((9.97,10.63),(7.4,7.6),(12.73,12.93),3.55,.65,(.24,.39),(.65,.95)),
}
THERMAL={
 'RTE0016C':((1.61,1.75),(1.61,1.75)),
 'RMQ0024A':((1.8,2.),(1.8,2.)),
 'DDA0008B':((2.11,2.71),(2.8,3.4)),
}
FEATURES={
 'DQA0010A':'3 and 8 are 0.35–0.45 mm wide. Also assess DQA0010B on PDF pp. 31–33.',
 'RMQ0024A':'Four central pins 0.35–0.45 mm wide. Check corner contacts and 0.4/0.5 mm pitch.',
 'D0008A':'Metric equivalents rounded by TI. Inch dimensions control.',
}
DESCRIPTORS=('lead_span_x_mm','body_x_mm','body_y_mm','max_height_mm','pitch_mm',
             'terminal_width_mm','terminal_length_mm')


def clean(text):
    return ' '.join(text.split())


def order_row(text,mpn,pkg,count):
    """Match full suffix, never the next device when a package wraps."""
    hit=re.search(r'(?m)^[ \t]*'+re.escape(mpn)+
                  r'[ \t]+Active[ \t]+Production[ \t]+(.+)(?:\n(.*))?',text)
    if not hit:
        raise ValueError(f'No active production row for {mpn}')
    tail=clean(hit[1])
    m=re.search(r'Level-(\d)-(\d+)C-(UNLIM|168 HR|1 YEAR) (-?\d+) to (\d+) (.*)',tail)
    if not m:
        raise ValueError(f'Assembly conditions missing for {mpn}')
    cont=clean(hit[2] or '')
    if re.fullmatch(r'(?:THIN )?\([A-Z]+\) \| \d+',cont):
        tail+=' '+cont
    if mpn=='REF3425IDBVR' and 'null (null)' in tail:
        if not cont.startswith(mpn+'.B Active Production ') or m[0] not in cont:
            raise ValueError('Conflicting REF34 package record')
        tail=cont
    if f'({pkg}) | {count} ' not in tail+' ':
        raise ValueError(f'Package mismatch for {mpn}: {tail}')
    return dict(msl=int(m[1]),reflow_peak_C=int(m[2]),floor_life=m[3],
                order_table_C=[int(m[4]),int(m[5])],marking=m[6])


def checked_file(doc):
    path=ROOT/doc['path']
    if digest(path)!=doc['sha256']:
        raise ValueError(f'Different source bytes at {path}')
    return path


def sources():
    register=json.loads(Path(__file__).with_name('ti-sources.json').read_text())
    records={}
    for mpn,n,code,order,mechanical,func,absp,op,r in SPECS:
        doc=register[n]
        path=checked_file(doc)
        pages=subprocess.check_output(['pdftotext','-layout',path,'-'],text=True).split('\f')
        if doc['revision'] not in clean(pages[0]):
            raise ValueError(f'Check revision of {n}')
        body=pages[order-1]
        if 'www.ti.com '+doc['addendum'] not in clean(body):
            raise ValueError(f'Check addendum of {n}')
        pkg,number=re.fullmatch(r'([A-Z]+)(\d+)[A-Z]',code).groups()
        count=int(number)
        roles=r.split()
        if len(roles)!=count+(code in THERMAL):
            raise ValueError(f'Check exposed pad or pin count for {n}')
        aux=[]
        if mpn in ('REF3425IDBVR','TPD4E05U06DQAR'):
            shop=register[mpn]
            html=checked_file(shop).read_text()
            if not all(t in html for t in (f'| {pkg} | {count} | -40 to 125',
                       f'Same as: {mpn}.B<','This part number is identical')):
                raise ValueError(f'Check TI equivalence for {mpn}')
            aux.append(shop)
        # DWN vector sheets carry no searchable text. Their exact source
        # hash plus manual drawing record must remain unchanged.
        if mechanical is not None and n!='ucc14141-q1':
            if any(code not in pages[mechanical-1+i] or key not in pages[mechanical-1+i]
                   for i,key in enumerate(('PACKAGE OUTLINE','BOARD LAYOUT','STENCIL'))):
                raise ValueError(f'Missing drawing {code} for {n}')
        if mechanical is None:
            aux.append(dict(register['tlv62569'],pages='DDC0006A pp. 24–26'))
        dims=dict(zip(DESCRIPTORS,OUTLINES[code],strict=True))
        cite=f'Order p. {order}, pins pp. {func}, absolute p. {absp}, recommended p. {op}'
        if mechanical is not None:
            cite+=f', drawing {code} pp. {mechanical}–{mechanical+2}'
        records[mpn]=dict(sheet=n,source=dict(doc,pages=cite),extra=aux,
            package=code,dimensions=dims,thermal_pad_xy_mm=THERMAL.get(code),
            notes=FEATURES.get(code,''),roles=roles,
            **order_row(body,mpn,pkg,count))
    if len(records)!=len(SPECS) or set(OUTLINES)!={r['package'] for r in records.values()}:
        raise ValueError('Duplicate device or missing TI outline')
    return records
