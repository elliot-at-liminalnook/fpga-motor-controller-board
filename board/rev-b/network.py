"""Wired transports. The Ether interface has a PHY only. Packet logic resides in the FPGA."""
from design import V,G
from catalog import DW16,SOT3
from gates import gh


def can(b):
    supply,ret,h,l='CAN_5V','CAN_GND','CAN_H','CAN_L'
    b.page('bus','Isolated CAN data port',
           'Bus side power is provided by the remote harness. Both ports pass all four contacts through.',
           'The 120 ohm resistor is not populated. Select two physical ends of the installed bus. No safety isolation claim.')
    for x in ['A','B']:
        gh(b,'J'+x,[supply,h,l,ret])
    b.power(supply,'external regulated 5 V CAN trunk')
    b.power(ret,'external bus return')
    b.ic('CAN','ISO1042DWR',DW16,'SLLSF09F pp2-3 DW, power supply recommendations',
         'VCC1p GND1p TXDi NC4x RXDo NC6x NC7x GND1p GND2p GND2p VCC2p CANLb CANHb NC14x GND2p VCC2p',
         [V,G,'CTX',None,'CRX',None,None,G,ret,ret,supply,l,h,None,ret,supply])
    b.bypass('P')
    b.bypass('T1',supply,ret)
    b.bypass('T2',supply,ret)
    b.cap('C2','4u7',supply,ret)
    b.r('PULL','2K2',V,'CTX')
    b.r('TX','33R','CAN_TX','CTX')
    b.r('RX','100R','CRX','CAN_RX')
    b.ic('ESD','ESD2CAN24DBZRQ1',SOT3,'SLVSFW5D p3 DBZ','IO1a IO2a GNDp',[h,l,ret])
    b.r('END','120R',h,l,'1206',dnp=True,custom=('Panasonic','ERJ-P08F1200V','ERJP p2 termination'))


def ethernet(b):
    b.page('rmii','Ethernet physical layer',
           'RMII leader, address zero, auto-negotiation and automatic crossover. TX, RX and control use 3.3 V.',
           'The supervisor holds reset during power-up. Observe the specified post-reset delay before management access.')
    av='PHY_3V3'
    signals=['TX_EN','CLK50','NPD','LINK_LED','POR_OK',av,'MDI_RN','MDI_RP',G,
             'MDI_TN','MDI_TP',None,'XT25','PHY_BIAS','MDIO','MDC','RX_D1','RX_D0',V,
             'CRS_DV',G,'RX_ER','TX_D0','TX_D1',G]
    b.ic('PHY','DP83825IRMQR','Package_DFN_QFN:Texas_RMQ0024A_WQFN-24-1EP_3x3mm_P0.4mm_EP1.9x1.9mm',
         'SNLS638C pp3-4 table 4-1, p36 strap tables, pp82-86 supply and signal network',
         'TX_ENi CLK50o PWRDNb LED0o RST_Ni VDDAp RD_Ma RD_Pa GNDp TD_Ma TD_Pa XOa XIi RBIASa MDIOb MDCi RX_D1o RX_D0o VDDIOp CRS_DVo GNDp RX_ERo TX_D0i TX_D1i DAPp',
         signals)
    b.r('BIAS','6K49','PHY_BIAS',G)
    b.r('MGT','2K2',V,'MDIO')
    b.r('PD','10K',V,'NPD')
    for i,strap in enumerate(['RX_D1','RX_D0','CRS_DV','RX_ER','CLK50','LINK_LED']):
        b.r('STR'+str(i),'2K49',strap,G)
    for k in ['TX_EN','TX_D0','TX_D1','MDC']:
        b.r(k,'33R',k+'_SRC',k)
    b.r('IDLE','2K2','TX_EN',G)
    b.r('MC','4K7','MDC',G)
    b.testpoint('LED','LINK_LED')
    b.page('clock','Ethernet clock and supply',
           'The 25 MHz oscillator runs continuously. PHY pin 2 clocks the FPGA network interface at 50 MHz.',
           'Two local bypass networks isolate high frequency currents. Check ramp rate and strapping on assembled units.')
    b.add('XO','Y','25MHz','SiTime','SIT1602BI-22-33E-25.000000D',
          'Oscillator:Oscillator_SMD_SiT_PQFN-4Pin_3.2x2.5mm',
          'SiT1602B rev 1.08 fig1, pp2-3,11-12. Verify phase noise at actual load',
          'OEi GNDp OUTo VDDp',['XT_EN',G,'XT_OUT',V])
    b.r('XEN','4K7',V,'XT_EN')
    b.r('XT','22R','XT_OUT','XT25')
    b.bypass('XT')
    b.add('BEAD','FB','220R at 100MHz','Murata','BLM21PG221SN1D','Resistor_SMD:R_0805_2012Metric',
          'SNLS638C fig 8-4. Ferrite ordering and impedance selection provisional','1a 2a',[V,av])
    b.power(av,'3V3 via Ethernet ferrite')
    for prefix,net in [('ANA',av),('IO',V)]:
        for i,cap in enumerate(['10n','100n','1u','10u']):
            b.cap(prefix+str(i),cap,net,G)
    b.page('jack','Ethernet magnetics',
           'Route the two shield contacts and the internal termination capacitor to the chassis island.',
           'Keep both center taps separate. Do not connect a power-over-Ethernet supply. The jack LEDs are unused.')
    earth='CHASSIS'
    b.add('J','J','RJ45 100BASE-TX','Wurth Elektronik','7499010121A',
          'Connector_RJ:RJ45_Wuerth_7499010121A_Horizontal',
          'WE-RJ45LAN 7499010121A rev 003.001 pp1-2. Terminal 8 returns internal capacitor',
          'TD+a CTDa TD-a RD+a CRDa RD-a NCx RETa L9a L10a L11a L12a SH:Shielda',
          ['MDI_TP','CT_T','MDI_TN','MDI_RP','CT_R','MDI_RN',None,earth,None,None,None,None,earth])
    for m in 'TR':
        b.cap('C'+m,'100n','CT_'+m,G)
    b.cap('SH','SHIELD',earth,G)
    b.ic('ES','TPD4E05U06DQAR','bh:TI_DQA0010A',
         'SLVSBO7O p4 table 4-2. NC pads are straight-through copper lands only, no internal path',
         'D1+a D1-a GNDp D2+a D2-a NC6a NC7a GNDp NC9a NC10a',
         ['MDI_TP','MDI_TN',G,'MDI_RP','MDI_RN','MDI_RN','MDI_RP',G,'MDI_TN','MDI_TP'])


def network(c):
    can(c.block('CAN',23))
    ethernet(c.block('ETH',24))
