"""One complete inline-sensed H half bridge. Instantiated three times on each axis."""
from design import G, V, P, A
from catalog import (DW16, DWV8, SOT3, wire, fet, shunt, ntc, bulk, diode, zener, quad)


def phase(b):
    l = b.local
    axis = b.name[0]
    sw,mot,sk,mk,hi = l('SW','MOTOR','GND_SENSE','SENSE_I','FLOAT')
    b.page('bridge',f'{b.name}  /  Current path and damping',
           'Power flows from LINK through the upper switch to SW. The shunt is in series with the motor lead.',
           'No load rating. The frame under the switches must be electrically insulated. Keep the phase wire restrained.')
    wire(b,'MOTOR',mot)
    shunt(b,'SH',sw,mot,sk,mk)
    b.power(sw,'bridge switch node. Local reference at upper source')
    b.power(sk,'CSS2H inner sense finger tied to SW at shunt pad 1')
    for s,drain,src in [('H',P,sw),('L',sw,G)]:
        gate = l('G'+s)
        fet(b,'Q'+s,gate,src,drain)
        b.r('GS'+s,'10K',gate,src)
        b.cap('GX'+s,'GATE',gate,src)
        # Drain to R to C to source, span the actual commutating terminals.
        b.r('SN'+s,'2R',drain,l('SN'+s),'1206',
            custom=('Panasonic','ERJ-P08J2R0V','ERJP p2 5%, 0.66 W at 70 C. Pulse train unresolved'))
        b.cap('SC'+s,'SNUB',l('SN'+s),src)
    for k in range(4):
        b.cap('DC'+str(k),'BUS',P,G)
    bulk(b,'BK')
    bulk(b,'BK2')
    b.add('RDC','R','0R33','Thin Film Technology','D1WEL1206MR330F-T5','bh:TFT_WEL1206',
          'TFT-DMS-614-2 pp2-3,6. Short side, 1 W. Pulse train unresolved','1a 2a',[P,l('DAMP')])
    b.cap('CDC','BUS100n',l('DAMP'),G)
    ntc(b,'TEMP',l('TEMP'))
    b.page('drive',f'{b.name}  /  Switch drivers',
           'Each switch has its own driver, gate clamp and drain fault detector. Fault and ready are wired per axis.',
           'EN resets a latched driver trip. A separate mask must remain active throughout the reset and proof sequence.')
    for s,src,vdd,drain in [('H',sw,hi,P),('L',G,A,sw)]:
        p = lambda stem: l(stem+s)
        b.ic('DRV'+s,'UCC21750DWR',DW16,'SLUSD78C p3 table 5-1, pp24-30,38',
             'AINi DESATi COMp OUTHo VDDp OUTLo CLMPIi VEEp GNDp IN+i IN-i RDYc FLTc RST_ENi VCCp APWMo',
             [src,p('DES'),src,p('ON'),vdd,p('OFF'),p('G'),src,
              G,p('CMD'),p('DIS'),axis+'_READY',axis+'_DRV_OK','DRIVER_EN',V,None])
        b.r('ON'+s,'51R',p('ON'),p('G'),'0805')
        b.r('OFF'+s,'3R3',p('OFF'),p('G'),'0805')
        b.cap('CG'+s,'100n',vdd,src)
        b.cap('CB'+s,'22u',vdd,src)
        b.cap('CD'+s,'2u2',V,G)
        b.r('DES'+s,'1K',p('DES'),p('DA'))
        diode(b,'DS'+s,drain,p('DA'),fast=True)
        diode(b,'NEG'+s,p('DA'),src)
        zener(b,'Z'+s,p('DA'),src)
        b.cap('BLK'+s,'330p',p('DES'),src)
    # Additional charge starts at the driver output, before the gate resistor.
    for s in 'HL':
        b.r('AUX'+s,'3K9',l('ON'+s),l('DA'+s),'0805')
    b.page('bias',f'{b.name}  /  Floating gate supply',
           'The high switch has a continuously powered local supply, including at zero speed. The lower switch uses DRV15.',
           'PG sinks when healthy. Any missing converter must prevent arming. The barrier only serves circuit operation.')
    fb,pg = l('FB'),l('BIAS_BAD')
    b.ic('BIAS','UCC14141QDWNRQ1','bh:TI_DWN0036A','SLUSF10B pp4-5 table 6-1 and p30 fig 9-2',
         'GND1p GND2p PGc ENAi GND5p VINAp VINPp '+' '.join(f'GND{i}p' for i in range(8,19))+' '+
         ' '.join(f'VEE{i}p' for i in range(19,28))+' VDDv VDDp VEE30p VEE31p RLIMa FBVEEi FBVDDi VEEAp VEE36p',
         [G,G,pg,V,G,A,A]+[G]*11+[sw]*9+[hi,hi,sw,sw,None,fb,fb,sw,sw])
    b.r('PGB','4K7',V,pg)
    b.r('FB1','51K1',hi,fb,prec=True)
    b.r('FB2','10K',fb,sw,prec=True)
    b.cap('CFB','330p',fb,sw)
    for k,cap in enumerate(('100n','22u','22u')):
        b.cap('BI'+str(k),cap,A,G)
    for k,cap in enumerate(('100n','22u')):
        b.cap('BO'+str(k),cap,hi,sw)
    b.page('measure',f'{b.name}  /  Phase measurement and trip',
           'Positive current out to the motor gives negative sensor input. Invert sign once in acquisition.',
           'The modulator and window comparator see the same shunt. A shunt connection fault can affect both.')
    vf,vin,vp,vn,oc,ref = l('V5ISO','VAUX','AINP','AINN','WIN','TRIP_REF')
    b.r('LIM','68R',hi,vin,'0805')
    b.power(vin,'resistor LIM feeds the local regulator')
    b.ic('REG','TLV76050DBZR',SOT3,'SNVSAV1A p3 pin functions, pp11-14',
         'OUTv INp GNDp',[vf,vin,sk])
    b.cap('CRIN','1u',vin,sk)
    b.cap('CROUT','1u',vf,sk)
    b.ic('MOD','AMC1306M05DWVR',DWV8,'SBAS734D p3 table 5-1 and pp22,27,33',
         'AVDDp AINPi AINNi AGNDp DGNDp DOUTo CLKINi DVDDp',
         [vf,vp,vn,sk,G,l('DOUT'),l('MCLK'),V])
    b.r('ISOP','10R',mk,vp)
    b.r('ISON','10R',sk,vn)
    b.cap('CIN','1n',vp,vn)
    b.bypass('MA',vf,sk)
    b.bypass('MD')
    b.r('SD','33R',l('DOUT'),l('SD'))
    b.ic('OC','AMC23C12DWVR',DWV8,'SBASAB2B p3 table 5-1, pp5,8, fig 6-1',
         'VDD1p INi REFi GND1p GND2p OUTc LATCHi VDD2p',
         [vf,oc,ref,sk,G,axis+'_PH_OK',G,V])
    b.r('OCIN','10R',mk,oc)
    b.cap('CWIN','220p',oc,sk)
    b.r('REF','300R',ref,sk,prec=True)
    b.cap('CREF','47n',ref,sk)
    b.bypass('OA',vf,sk)
    b.bypass('OD')
    b.page('mask',f'{b.name}  /  Hardware command masks',
           'Path A gates each command. Path B blocks both driver inputs even if a masked command is stuck high.',
           'Schmitt gates delay turn-on and extend the opposite inhibit. Test short pulses and command overlap.')
    on,off=[],[]
    for s,other in [('H','L'),('L','H')]:
        cmd,raw,slow,hold = l('PWM'+s,'RAW'+s,'RC'+s,'HOLD'+s)
        b.r('PD'+s,'2K2',cmd,G)
        b.r('RDT'+s,'1K',raw,slow)
        b.cap('CDT'+s,'1n',slow,G)
        on.extend([(cmd,'ALLOW_A',raw),(raw,slow,l('CMD'+s))])
        off.extend([(raw,slow,hold),(hold,'BLOCK_B',l('DIS'+other))])
    quad(b,'AND','08',on)
    quad(b,'OR','32',off)
    # Route the two inputs before this pull on each mask. See qualification/PERMISSION.md.
    # An isolated input must keep its default. The grant signal cannot detect a cut.
    b.r('PDA','47K','ALLOW_A',G)
    b.r('PUB','47K','BLOCK_B',V)
    b.r('PDE','47K','DRIVER_EN',G)
