"""Two encoder paths per motor, analog load inputs, branch V/I and synchronized current clocks."""
from catalog import PW14,PW16,SOT6
from gates import gh,protect
from design import V,F,G,LEGS
from link import SO8


def esd_pair(b,tag,plus,minus):
    b.ic(tag,'TPD2E007DCKR','bh:TI_DCK0003A','SLVS796I p3 DCK and DCK0003A land drawing',
         'IO1a IO2a GNDp',[plus,minus,G])


def axis(b,x):
    n=lambda s:x+'_'+s
    l=b.local
    v=n('SENSOR5')
    b.page('ports',x+'  /  Encoder and load ports',
           'Motor port supports A, B and index or clocked absolute data on A. The joint port returns separate absolute data.',
           'The torque input expects a conditioned 0.5 to 4.5 V signal. Return the sensor ground on the adjacent pin.')
    b.ic('PWR','TPS2553DBVR',SOT6,'SLVS841G p4 DBV active-high enable and current setting',
         'INp GNDp ENi FAULTc ILIMa OUTv',[F,G,F,n('AUX_PWR_OK'),l('ILIM'),v])
    b.r('LIM','47K5',l('ILIM'),G)
    b.bypass('PWR',F)
    b.cap('SPLY','10u',v,G)
    # Driver outputs originate on the clock fanout page. Pair order is P, N on all headers.
    a,c,e,o=[n('RX_'+s) for s in 'ABZD']
    mclk,jclk=[n(s+'_CK') for s in 'MJ']
    def pair(s):
        return s+'P',s+'N'
    gh(b,'ROTOR',[v,G,*pair(a),*pair(c),*pair(e),*pair(mclk),n('MOTOR_TEMP'),G])
    gh(b,'OUTPUT',[v,G,*pair(jclk),*pair(o),n('LOAD_IN'),G])
    protect(b,'TVS',v,n('MOTOR_TEMP'),n('LOAD_IN'),None)
    b.r('NTC','10K',V,n('MOTOR_TEMP'),prec=True)
    b.cap('NTC_C','100n',n('MOTOR_TEMP'),G)
    b.r('LOAD1','10K',n('LOAD_IN'),n('LOAD_DIV'),prec=True)
    b.r('LOAD2','15K',n('LOAD_DIV'),G,prec=True)
    b.cap('LOAD_C','1n',n('LOAD_DIV'),G)
    b.r('SENS1','10K',v,l('SENS5'),prec=True)
    b.r('SENS2','10K',l('SENS5'),G,prec=True)
    b.cap('SENS_C','100n',l('SENS5'),G)
    b.page('receive',x+'  /  Differential receivers',
           'Each receiver terminates one cable pair. The line driver at the far end must support the termination.',
           'An idle high value does not prove a sensor is present. Firmware must validate position and signal age.')
    for suffix,stem in zip('ABZDMJ',[a,c,e,o,mclk,jclk]):
        plus,minus=pair(stem)
        esd_pair(b,'ES'+suffix,plus,minus)
        if suffix in 'ABZD':
            b.r('T'+suffix,'120R',plus,minus,'1206',custom=('Panasonic','ERJ-P08F1200V','ERJP p2, 120 ohm line end'))
            b.r('LP'+suffix,'47R',l('IN_'+suffix),n('ENC_'+suffix))
    b.ic('RX','AM26LV32EIPWR',PW16,'SLLS849E p3 PW, A noninverting, B inverting',
         '1Bi 1Ai 1Yo Gi 2Yo 2Ai 2Bi GNDp 3Bi 3Ai 3Yo Gni 4Yo 4Ai 4Bi VCCp',
         [a+'N',a+'P',l('IN_A'),V,l('IN_B'),c+'P',c+'N',G,e+'N',e+'P',l('IN_Z'),G,l('IN_D'),o+'P',o+'N',V])
    b.bypass('RX')
    b.page('adc',x+'  /  Monitoring converter',
           'Channels 0 to 2 read the three switch temperatures. Channels 3 and 4 read motor temperature and load.',
           ('Channel 5 samples the branch zero level. Channel 6 reads signed current. Channel 7 checks the sensor supply.'
            if x=='A' else
            'Channel 5 reads link voltage. Channel 6 measures the 2.5 V reference. Channel 7 checks the sensor supply.'))
    monitors=['BR_ZERO','IB_BUF'] if x=='A' else ['VB_BUF',l('REF25')]
    for i,net in enumerate([n('LOAD_BUF'),*monitors],4):
        b.r('DRV'+str(i),'47R',net,l('CF'+str(i)))
        b.cap('LP'+str(i),'47n' if net=='BR_ZERO' else '2n2',l('CF'+str(i)),G)
    channels=[l('ADC'+str(i)) for i in range(8)]
    b.ic('ADC','ADS7038IRTER','channel:TI_RTE0016C_WQFN-16_3x3mm_P0.5mm_EP1.68mm',
         'SBAS979C p3 table 5-1, RTE, pin 17 exposed pad',
         'AIN2i AIN3i AIN4i AIN5i AIN6i AIN7i AVDDp DECAPa GNDp DVDDp CSni SDOt SCLKi SDIi AIN0i AIN1i EPp',
         channels[2:]+[V,l('DECAP'),G,V,n('ADC_N'),l('SDO'),'MON_CLK','MON_DATA']+channels[:2]+[G])
    b.cap('CA','1u',V,G)
    b.cap('CD','1u',V,G)
    b.cap('CDP','1u',l('DECAP'),G)
    b.r('RDO','47R',l('SDO'),n('MON_IN'))
    b.r('CS','4K7',V,n('ADC_N'))
    if x=='B':
        # Measure the converter span. The output has no connection to
        # the independent wired limit references or the brake supplies.
        b.ic('REF','REF3425IDBVR',SOT6,'SBAS804G p4 fig 5-1 and table 5-1, DBV six-pin non-T version',
             'GND_Fp GND_Sp ENi INp OUT_Si OUT_Fo',[G,G,V,V,l('REF25'),l('REF25')])
        b.cap('CREFI','1u',V,G)
        b.cap('CREFO','1u',l('REF25'),G)
    # The ADS7038 inputs can be configured as digital outputs. Limit
    # both the direct current into an input and the sampling capacitor
    # discharge. The wired trips use the sensor side of the 590 kΩ taps.
    for j,ph in enumerate('UVW'):
        b.r('RT'+str(j),'590K',x+ph+'_TEMP',l('TF'+str(j)),prec=True)
        b.cap('CT'+str(j),'100n',l('TF'+str(j)),G)
    paths=[l('TF'+str(j)) for j in range(3)]+[n('MOTOR_TEMP'),l('CF4'),l('CF5'),l('CF6'),l('SENS5')]
    for j,net in enumerate(paths):
        b.r('LIM'+str(j),'470R',net,channels[j],'0402')


def shared(b):
    b.page('serial','Differential encoder clocks',
           'Each axis has its own clock. Its motor and joint clock pairs carry identical timing on separate drivers.',
           'The driver uses 3.3 V per the recommended conditions. The pin table contains a conflicting 5 V description.')
    # Slave differential inputs terminate at the cable endpoint, not the transmitter.
    outputs=[]
    for x in 'AB':
        for kind in 'MJ':
            stem=x+'_'+kind+'_CK'
            plus,minus=stem+'_P',stem+'_N'
            outputs.append((x+'_SSI',plus,minus))
            b.r('R'+x+kind+'P','10R',plus,stem+'P')
            b.r('R'+x+kind+'N','10R',minus,stem+'N')
        b.r('IDLE'+x,'4K7',V,x+'_SSI')
    # Assign each pair to the closest driver outputs without crossing
    # the other axis. Motor and joint clocks share an input per motor.
    (d,e,f),(a,p,q),(u,r,s),(i,j,k)=outputs
    b.ic('TX','AM26LV31EIPWR',PW16,'SLLS848C pp1,3,4 PW. VCC 3.0-3.6 V per p4, see source register',
         '1Ai 1Yo 1Zo Gi 2Zo 2Yo 2Ai GNDp 3Ai 3Yo 3Zo Gni 4Zo 4Yo 4Ai VCCp',
         [a,p,q,V,f,e,d,G,i,j,k,G,s,r,u,V])
    b.bypass('TX')
    b.cap('CB','1u',V,G)
    b.page('buffer','Analog buffers and storage',
           'The converter reference follows 3.3 V. Sample precision, torque calibration and settling require tests.',
           'Use nonvolatile storage only for configuration and calibration. Do not stream history into the EEPROM.')
    b.ic('AMP','TLV9064IPWR',PW14,'SBOS839N p8 PW pin functions. Unity buffers for ADC sampling',
         'OUT1o IN1-i IN1+i VCCp IN2+i IN2-i OUT2o OUT3o IN3-i IN3+i VEEp IN4+i IN4-i OUT4o',
         ['A_LOAD_BUF','A_LOAD_BUF','A_LOAD_DIV',V,'BR_V','VB_BUF','VB_BUF',
          'IB_BUF','IB_BUF','BR_I',G,'B_LOAD_DIV','B_LOAD_BUF','B_LOAD_BUF'])
    b.bypass('AMP')
    b.cap('CB2','1u',V,G)
    b.ic('EE','25LC256-I/SN',SO8,'Microchip DS20001822J pp1,6 SOIC column. WP and HOLD inactive',
         'CSni SOt WPni VSSp SIi SCKi HOLDni VCCp',
         ['CAL_N','CAL_OUT',V,G,'MON_DATA','MON_CLK',V,V],maker='Microchip')
    b.bypass('EE')
    b.r('EESEL','4K7',V,'CAL_N')
    b.r('EEDATA','220R','CAL_OUT','A_MON_IN')
    for tag,net in [('CK','MON_CLK'),('DO','MON_DATA')]:
        b.r(tag,'33R',net+'_SRC',net)
        b.r('PD'+tag,'10K',net,G)
    for x in 'AB':
        b.r('MISO'+x,'47K',x+'_MON_IN',G)


def clocks(b):
    b.page('sample','Six simultaneous sampling clocks',
           'The same 18 MHz source drives six separate point-to-point clocks. All six data streams return separately.',
           'Review edge skew and receiver setup and hold on the routed board. The analog comparators need no sample clock.')
    for i,leg in enumerate(LEGS):
        b.r('LINE'+str(i),'40R2',leg+'_CLK_DRV',leg+'_MCLK')
    y1,y2,y3,y4,y5,y6=[l+'_CLK_DRV' for l in LEGS]
    clk='SAMPLE_CLK'
    b.ic('CLK','SN74LVC244APWR','bh:TI_PW0020A','SCAS414AG p3 PW pin configuration',
         '1OEni 1A1i 2Y4t 1A2i 2Y3t 1A3i 2Y2t 1A4i 2Y1t GNDp 2A1i 1Y4t 2A2i 1Y3t 2A3i 1Y2t 2A4i 1Y1t 2OEni VCCp',
         [G,clk,None,clk,y6,clk,y5,G,y4,G,clk,None,clk,y3,clk,y2,G,y1,G,V])
    b.bypass('CLK')
    b.cap('HF','1u',V,G)
    b.r('ZERO','2K2',clk,G)


def feedback(c):
    for i,x in enumerate('AB',19):
        axis(c.block('SENS'+x,i),x)
    shared(c.block('SENS',21))
    clocks(c.block('CLK',22))
