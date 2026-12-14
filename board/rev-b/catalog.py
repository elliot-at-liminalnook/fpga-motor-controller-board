"""Passive and package choices for RevB-H. No automatic part substitutions."""
from design import G, V, P

CAPS = {}
for key,mpn,val in [
        ('6p8','CC0603CRNPO9BN6R8','6p8 50V C0G'),
        ('56p','CC0603JRNPO9BN560','56p 50V C0G'),
        ('33n','CC0603KRX7R9BB333','33n 50V'),
        ('22p','CC0603JRNPO9BN220','22p 50V C0G'),
        ('33p','CC0603JRNPO9BN330','33p 50V C0G'),
        ('47p','CC0603JRNPO9BN470','47p 50V C0G'),
        ('130p','CC0603JRNPO9BN131','130p 50V C0G'),
        ('100p','CC0603JRNPO9BN101','100p 50V C0G'),
        ('220p','CC0603JRNPO9BN221','220p 50V C0G'),
        ('330p','CC0603JRNPO9BN331','330p 50V C0G'),
        ('470p','CC0603JRNPO9BN471','470p 50V C0G'),
        ('1n','CC0603JRNPO9BN102','1n 50V C0G'),
        ('2n2','CC0603KRX7R9BB222','2n2 50V'),
        ('3n3','CC0603KRX7R9BB332','3n3 50V'),
        ('GATE','CC0603JRNPO9BN332','3n3 50V C0G'),
        ('10n','CC0603KRX7R9BB103','10n 50V'),
        ('15n','CC0603KRX7R9BB153','15n 50V'),
        ('47n','CC0603KRX7R9BB473','47n 50V'),
        ('100n','CC0603KRX7R9BB104','100n 50V'),
        ('470n','CC0603KRX7R7BB474','470n 16V'),
        ('1u','CC0603KRX7R8BB105','1u 25V'),
        ('2u2','CC0805KKX7R8BB225','2u2 25V'),
        ('4u7','CC0805KKX7R6BB475','4u7 10V'),
        ('10u','CC0805KKX7R7BB106','10u 16V'),
        ('22u','CC1210KKX7R8BB226','22u 25V'),
        ('BUS2','CC1210KKX7R0BB225','2u2 100V')]:
    CAPS[key] = (mpn[2:6],val,'Yageo',mpn,'Yageo part sheet p1. Effective capacitance depends on applied voltage')
CAPS.update({
    'BUS':('1210','1u5 100V','KEMET','C1210J155K1RACAUTO','KEMET C1012 open mode and C1210J155K1RACAUTO p1'),
    'BUS100n':('0805','100n 100V','KEMET','C0805J104K1RACAUTO','KEMET C1012 open mode and C0805J104K1RACAUTO p1'),
    'SNUB':('1206','2n2 250V C0G','KEMET','C1206C222JAGACTU','KEMET C1206C222JAGACTU p1. Check pulse/dVdt'),
    'SHIELD':('1206','1n 2kV','KEMET','C1206C102KGRACTU','KEMET C1206C102KGRACTU p1. Check impulse withstand, no safety isolation'),
})

DW16 = 'channel:TI_DW0016B_SOIC-16W_7.5x10.3mm_P1.27mm'
DWV8 = 'bh:TI_DWV0008A'
SOT3 = 'channel:TI_DBZ0003A_SOT-23-3'
SOT5 = 'channel:TI_DBV0005A_SOT-23-5'
SOT6 = 'channel:TI_DBV0006A_SOT-23-6'
PW8 = 'channel:TI_PW0008A_TSSOP-8_4.4x3mm_P0.65mm'
PW14 = 'channel:TI_PW0014A_TSSOP-14_4.4x5mm_P0.65mm'
PW16 = 'channel:TI_PW0016A_TSSOP-16_4.4x5mm_P0.65mm'
DC = 'bh:Nexperia_BAT54H'
SHUNT = 'channel:Shunt_Bourns_CSS2H-2512_Kelvin'


def wire(b,tag,net):
    return b.add(tag,'J',net,'PCB','WIRE_6MM2',
                 'Connector_Wire:SolderWire-6sqmm_1x01_D3.5mm_OD7mm',
                 'Design selection. See Staubli Flexi-Cab 6 mm2, harness review required',
                 'Cu_a',[net])


def fet(b,tag,g,s,d):
    # 2 is a distinct thin gate-return trace to the source row, NOT an internal Kelvin pin.
    return b.add(tag,'Q','200V TOLL','Infineon','IPT067N20NM6ATMA1','bh:PG_HSOF8',
                 'IPT067N20NM6 rev 2.1 p1 pins and p10 drawing. 9 designates tab',
                 'Gi S2a S3a S4a S5a S6a S7a S8a Da',[g]+[s]*7+[d])


def shunt(b,tag,left,right,ls,rs):
    return b.add(tag,'R','0.5m 1%','Bourns','CSS2H-2512R-L500F',SHUNT,
                 'CSS2H-2512 rev 01/26 pp1-2. Sense pads overlap at inner edges, calibrate assembled',
                 'I1a I2a K1a K2a',[left,right,ls,rs])


def ntc(b,tag,net,ref=G):
    return b.add(tag,'TH','10K NTC','TDK','B57330V2103F260','Resistor_SMD:R_0603_1608Metric',
                 'TDK NTC SMD 0603 standard. Board temperature only','1a 2a',[net,ref])


def bulk(b,tag,high=P,low=G):
    return b.add(tag,'C','100u 80V','TDK','B40910A0107M100','dual:TDK_B40910_Vibration_10x12.8',
                 'TDK B40910 p9. Observe marked negative stripe','+a -a',[high,low])


def diode(b,tag,k,a,fast=False):
    if fast:
        return b.add(tag,'D','BAV21WS','Vishay','BAV21WS-E3-08','bh:D_SOD-323_Vishay',
                     'Vishay 86453 pp1,4 SOD-323 bar at pin 1','Ka Aa',[k,a])
    return b.add(tag,'D','BAT54H','Nexperia','BAT54H,115',DC,
                 'Nexperia BAT54H v4 pp1,4-5. SOD123F bar at pin 1. Check local mask and paste','Ka Aa',[k,a])


def zener(b,tag,k,a):
    return b.add(tag,'D','12V','onsemi','BZX84C12LT1G','bh:onsemi_CASE318',
                 'BZX84C series rev 24 pp1,3,9. CASE 318 AV. Pin 2 open','Aa NCx Ka',[a,None,k])


def quad(b,tag,part,units):
    """Texas Instruments SN74HCS08/32 four 2-input gates with Schmitt inputs."""
    assert len(units)==4 and part in ('08','32','02','86')
    (a,c,y),(d,e,f),(h,i,j),(k,l,m)=units
    pin = '1Ai 1Bi 1Yo 2Ai 2Bi 2Yo GNDp 3Yo 3Ai 3Bi 4Yo 4Ai 4Bi VCCp'
    nets = [a,c,y,d,e,f,G,j,h,i,m,k,l,V]
    if part=='02':
        pin = '1Yo 1Ai 1Bi 2Yo 2Ai 2Bi GNDp 3Ai 3Bi 3Yo 4Ai 4Bi 4Yo VCCp'
        nets = [y,a,c,f,d,e,G,h,i,j,k,l,m,V]
    mpn = 'SN74HCS'+part+'PWR'
    b.ic(tag,mpn,PW14,mpn+' p3 pin functions',pin,nets)
    b.bypass(tag)
