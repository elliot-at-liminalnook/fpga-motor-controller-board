"""Separate converter for autonomous dump and sense. Link powers all on-board functions."""
from design import V, F, G, A, P
from catalog import bulk

S = 'SAFE12'
DDA='Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm'
COILS = {
    A:('33u','SRP1265A-330M','bh:SRP1265A'),
    S:('68u','SRR1208-680YL','dual:L_Bourns_SRR1208_12.7x12.7mm'),
    F:('6u8','SRP7028A-6R8M','Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm'),
    V:('2u2','SRP4020TA-2R2M','channel:L_Bourns_SRP4020TA_4.45x4.06mm'),
}


def coil(b,sw,rail):
    val,pn,fp=COILS[rail]
    b.add('L','L',val,'Bourns',pn,fp,pn+' p1. Check hot saturation and loss','1a 2a',[sw,rail])
    b.power(rail,f'converter IC through {pn}')


def high(b,control):
    """LM5013 or LM5164. Separate DC-link feeds, clocks and feedback networks."""
    rail,pg = (A,'PG15') if control else (S,'PG12')
    b.page('reg',('Drive and logic supply' if control else 'Independent braking supply'),
           'Both buck converters start directly from LINK. Each has an independent timing resistor and feedback path.',
           'The drain tab of the freewheel diode is the switching node.' if control else
           'SAFE12 powers the automatic sinks and voltage monitors. No digital enable in the braking path.')
    ron,sw,fb,bst,inj = b.local('RON','SW','FB','BST','RIP')
    name,source = ('LM5013DDAR','SNVSCB3 p4, fig 9-1 pp17-20') if control else ('LM5164DDAR','SNVSAU4D p3 table 4-1, p16 example')
    b.ic('REG',name,DDA,source,'GNDp VINp ENi RONi FBi PGOODc BSTa SWo EPp',
         [G,P,P,ron,fb,pg,bst,sw,G])
    b.r('RON','130K' if control else '100K',ron,G)
    b.cap('BST','2n2',bst,sw)
    b.r('TOP','590K' if control else '453K',rail,fb,prec=True)
    b.r('BOT','49K9',fb,G,prec=True)
    # Select for 24 V low line, including coupling and tolerances. See buck.py.
    b.r('INJ','316K',sw,inj,'0805')
    b.cap('RIP','3n3',inj,rail)
    b.cap('CP','56p',inj,fb)
    coil(b,sw,rail)
    for i in range(4 if control else 3):
        b.cap(f'IN{i}','BUS2',P,G)
    b.cap('HF','BUS100n',P,G)
    for i in range(2):
        b.cap(f'OUT{i}','22u',rail,G)
    if control:
        b.add('D','D','V10P10','Vishay','V10P10-M3/86A','Package_TO_SOT_SMD:TO-277A',
              'Vishay V10P10 pp1,4. Tab K, both small pads A','A1a A2a Ka',[G,G,sw])
        # PGOOD off leaves the divider low. Do not let the secondary buck
        # draw full startup current before the upstream rail reaches regulation.
        b.r('ENH','91K',A,pg)
        b.r('ENL','15K',pg,G)
    else:
        b.r('PG','10K',V,pg)
    b.testpoint('TP',rail)


def logic(b):
    b.page('rails','Logic and sensor power',
           'The 5 V converter starts after DRV15. Its RT pin floats for 500 kHz. The next converter feeds the 3.3 V banks.',
           'Power-good indications are status inputs. Independent voltage windows also remove drive.')
    b.section='5 V'
    sw,fb,ss,bst=b.local('SW','FB','SS','BST')
    b.ic('U5','TPS62933DRLR','channel:TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm',
         'SLUSEA4D pp3-4, pp29-32. 500 kHz setting with RT open',
         'RTa ENi VINp GNDp SWo BSTa SSa FBi',[None,'PG15',A,G,sw,bst,ss,fb])
    b.cap('BST','100n',bst,sw)
    b.cap('SS','33n',ss,G)
    b.cap('HF','100n',A,G)
    b.cap('CIN','22u',A,G)
    b.r('TOP','53K6',F,fb,prec=True)
    b.r('BOT','10K2',fb,G,prec=True)
    coil(b,sw,F)
    for i in range(2):
        b.cap(f'OUT{i}','22u',F,G)
    b.testpoint('TP5',F)
    b.section='3.3 V'
    sw,fb=b.local('SW33','FB33')
    b.ic('U3','TLV62569PDDCR','channel:TI_DDC0006A_SOT-23-6_Thin',
         'SLVSDG1C p3 DDC column, application pp10-13',
         'ENi GNDp SWo VINp PGc FBi',[F,G,sw,F,'PG33',fb])
    b.cap('CIN3','4u7',F,G)
    b.r('FT','453K',V,fb,prec=True)
    b.r('FB','100K',fb,G,prec=True)
    b.cap('FF','6p8',V,fb)
    val,pn,fp=COILS[V]
    b.add('L3','L',val,'Bourns',pn,fp,pn+' p1. Check hot saturation and loss','1a 2a',[sw,V])
    b.power(V,'TLV62569P via L3')
    b.cap('COUT3','10u',V,G)
    b.r('PG','10K',V,'PG33')
    b.testpoint('TP3',V)
    b.testpoint('TG',G)


def supplies(c):
    high(c.block('DRV',7),True)
    high(c.block('SAFE',8),False)
    logic(c.block('DC',9))
