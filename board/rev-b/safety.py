"""Hardwired permissives. All outputs default to inhibit. Use two copies in separate packages."""
from catalog import SOT6, quad
from design import G,V,LEGS
from gates import gh,protect,triple,inv,and4,memory
from supply import S


def contacts(b,x):
    b.page('contacts',f'Chain {x}  /  External contacts',
           'Four isolated dry contacts from the system harness. These pins carry only board-sourced logic voltage.',
           'In order, stop loop closed, system healthy, support engaged and normally open manual restart.')
    sigs=[]
    for k in ['STOP','EXTERNAL','HELD','KEY']:
        sense=x+'_'+k
        src,ret=sense+'_SRC',sense+'_RET'
        b.r('OUT'+k,'330R',V,src)
        b.r('IN'+k,'330R',ret,sense)
        b.r('DOWN'+k,'4K7',sense,G)
        b.cap('F'+k,'1u' if k=='KEY' else '1n',sense,G)
        sigs.extend([src,ret])
    gh(b,'PORT',sigs)
    # Pair each adjacent contact feed and return down one side of
    # the clamp. SLVSBQ9E Table 4-1 lists four separate I/O channels.
    for i,tag in enumerate(('ES1','ES2')):
        a,p,d,q=sigs[4*i:4*i+4]
        protect(b,tag,a,d,p,q)
    inv(b,'FILTER',(x+'_STOP',x+'_OPEN'),(x+'_OPEN',x+'_CLOSED'),
        (x+'_KEY',x+'_RELEASED'),(x+'_RELEASED',x+'_PUSH'),
        (x+'_EXTERNAL',x+'_UNSAFE'),(x+'_UNSAFE',x+'_SYS_OK'))


def supervisors(b):
    b.page('monitors','Voltage and configuration checks',
           'The 3.3 V monitor holds reset through startup. A different comparator on 3.3 V looks back at SAFE12.',
           'The monostables time out if either computation heartbeat stops, including with the clock frozen.')
    b.ic('RST','TPS3808G33DBVR',SOT6,'SBVS050N pp3-4,7 DBV, 3.07 V and CT open',
         'RESETnc GNDp MRni CTa SENSEi VDDp',['POR_OK',G,V,None,V,V])
    b.bypass('RST')
    b.r('PU','10K',V,'POR_OK')
    b.ic('CROSS','TPS3700DDCR','channel:TI_DDC0006A_SOT-23-6_Thin',
         'SBVS187G p4 DDC pins, pp5-6. Both outputs sink on fault',
         'OUTAc GNDp INA+i INB-i VDDp OUTBc',['AUX_OK',G,'AUX_UV','AUX_OV',V,'AUX_OK'])
    b.bypass('CROSS')
    for i,(name,r) in enumerate([('AUX_UV','249K'),('AUX_OV','332K')]):
        b.r('T'+str(i),r,S,name,prec=True)
        b.r('B'+str(i),'10K',name,G,prec=True)
    b.r('AUX','4K7',V,'AUX_OK')
    for x in 'AB':
        wdt=x+'_LIVE'
        b.ic('WD'+x,'SN74LVC1G123DCTR','channel:TI_DCT0008A_SSOP-8_3x3mm_P0.65mm',
             'SCES586E p3 DCT Table 4-1, retrigger on B rising. Validate RC tolerances',
             'Ai Bi CLRni GNDp Qo CEXTa RCEXTa VCCp',
             [G,wdt,'POR_OK',G,x+'_WD_OK',x+'_TIME_C',x+'_TIME_R',V])
        b.r('WT'+x,'10K',V,x+'_TIME_R')
        b.cap('CWT'+x,'15n',x+'_TIME_R',x+'_TIME_C')
        b.r('RWD'+x,'2K2',wdt,G)
        b.bypass('WD'+x)
    b.page('feedback','Pre-arm checks and driver faults',
           'All twelve commands must be low before arming. During motion the hardware trips stay connected.',
           'A separate active-low power-good on each floating converter prevents one good converter hiding another.')
    for x in 'AB':
        for name in ['PH_OK','DRV_OK','READY','AUX_PWR_OK']:
            b.r(x+name,'2K2',V,x+'_'+name)
    idle=[l+'_PWM'+s for l in LEGS for s in ('H','L')]
    for j,x in enumerate('AB'):
        sig=idle[6*j:6*j+6]
        triple(b,'Z'+x,'27',(*sig[:3],x+'_QUIET1'),(*sig[3:],x+'_QUIET2'),
               (*(x+p+'_BIAS_BAD' for p in 'UVW'),x+'_BIAS_OK'))
    and4(b,'PRE',('A_QUIET1','A_QUIET2','B_QUIET1','B_QUIET2','PWM_IDLE'),
         ('A_HELD','B_HELD','D1_PRESENT','D2_PRESENT','SECURED'))
    # Enable resets DESAT on this rising edge. The two command masks are still off.
    and4(b,'WAKE',('A_CLOSED','B_CLOSED','A_LIFE','B_LIFE','WAKE'),
         ('A_TOKEN','B_TOKEN','A_RELEASED','B_RELEASED','WAITING'))
    b.r('EN','33R','WAKE','DRIVER_EN','0805')
    b.r('GO','2K2','ARM_REQ',G)


def chain(b,x):
    contacts(b,x)
    n=lambda s:x+'_'+s
    b.page('inhibit',f'Chain {x}  /  Direct fault path',
           'The health gates for each chain occupy separate packages. Both see shared analog sensors and supply rails.',
           'Loss of any required input clears the active latch. Restoring an input alone must never grant permission.')
    and4(b,'MON1',('POR_OK','PG33','AUX_OK','PG12',n('RESET_OK')),
         ('REG_OK','LOGIC_OK','BRAKE_RAIL_OK','VOLT_OK',n('V_OK')))
    and4(b,'MON2',('A_BIAS_OK','B_BIAS_OK','A_AUX_PWR_OK','B_AUX_PWR_OK',n('OUTPUT_OK')),
         ('A_PH_OK','B_PH_OK','CURRENT_OK','HOT_OK',n('LOAD_OK')))
    and4(b,'MON3',(n('RESET_OK'),n('V_OK'),n('OUTPUT_OK'),n('LOAD_OK'),n('POWER_OK')),
         ('A_READY','B_READY','A_DRV_OK','B_DRV_OK',n('GATE_OK')))
    # Each path must clear its own token on either heartbeat or supervisor
    # drop. A short on the other mask must never turn EN recovery into a restart.
    and4(b,'PEER',('A_WD_OK','B_WD_OK','A_SYS_OK','B_SYS_OK',n('PEERS_OK')),
         ('A_HELD','B_HELD','D1_PRESENT','D2_PRESENT',n('SUPPORT_OK')))
    and4(b,'MON4',(n('POWER_OK'),n('PEERS_OK'),'MOD_DONE',V,n('LIFE')),
         (n('LIFE'),n('GATE_OK'),'A_CLOSED','B_CLOSED',n('BASE')))
    # Readiness for a new authorization is distinct from permission during motion.
    and4(b,'MON5',(n('SUPPORT_OK'),'PWM_IDLE',n('BASE'),n('STOPPED'),n('CAN_WAIT')),
         ('A_OPEN','B_OPEN',n('LIFE'),n('TESTABLE'),n('PROVING')))
    b.page('memory',f'Chain {x}  /  Manual restart',
           'A stop test, a new button edge and a fresh arm edge are three different events. Each consumes the prior token.',
           'The run latch clears without the host clock. Output stays blocked until the manual authorization is spent.')
    # Test long enough to reject short contact glitches. The rising clock samples
    # the undelayed condition, and cannot be generated by opening only one contact.
    b.r('RTEST','47K',n('PROVING'),n('TEST_RC'))
    b.cap('DELAY_TEST','100n',n('TEST_RC'),G)
    # GO is also an asynchronous veto. Delay the sampling edge so that the
    # release of /CLR precedes CLK. Short requests cannot be stretched into GO.
    b.r('RARM','10K','ARM_REQ',n('ARM_RC'))
    b.cap('CARM','1n',n('ARM_RC'),G)
    inv(b,'CLOCK',('ARM_REQ',n('NO_GO')),(n('ALLOW'),n('DENY')) if x=='B' else (G,None))
    and4(b,'TEST',(n('SUPPORT_OK'),'PWM_IDLE',n('NO_GO'),n('RELEASED'),n('TESTABLE')),
         (n('LIFE'),n('UNUSED'),n('STOPPED'),V,n('KEEP_TEST')))
    triple(b,'SEQ','11',(n('PROVED'),n('NO_GO'),'PWM_IDLE',n('QUALIFIED')),
           (n('TOKEN'),n('RELEASED'),n('SUPPORT_OK'),n('GO_DATA')),
           (n('BASE'),'ARM_REQ',V,n('KEEP_RUN')))
    # P ends as soon as M is granted. M ends as soon as R is granted.
    memory(b,'CHECK',(n('KEEP_TEST'),n('PROVING'),n('TEST_RC'),n('PROVED'),None),
           (n('CAN_WAIT'),n('QUALIFIED'),n('PUSH'),n('TOKEN'),n('UNUSED')))
    memory(b,'RUN',(n('KEEP_RUN'),n('GO_DATA'),n('ARM_RC'),n('RUN'),n('STOPPED')),
           (G,G,G,None,None))
    and4(b,'OUT',(n('RUN'),n('UNUSED'),n('BASE'),'ARM_REQ',n('ALLOW')))
    if x=='A':
        b.r('FAN','33R',n('ALLOW'),'ALLOW_A','0805')
    else:
        b.r('FAN','33R',n('DENY'),'BLOCK_B','0805')
    b.testpoint('PROBE',n('RUN'))


def handoff(b):
    b.page('request','Support request and permission',
           'Only low-current logic is available here. The separate support controller decides when release is possible.',
           'A request is withdrawn on a veto. Gravity support must be independent of link voltage, timing and software.')
    quad(b,'RUN','08',[('A_ALLOW','B_ALLOW','GRANTED'),('A_BASE','B_BASE','BOTH_OK'),
                       ('GRANTED','A_REL_CMD','A_REL_INT'),('GRANTED','B_REL_CMD','B_REL_INT')])
    signals=['A_REL_OUT','B_REL_OUT','EXT_GRANT','EXT_OK']
    for k,(a,z) in enumerate(zip(['A_REL_INT','B_REL_INT','GRANTED','BOTH_OK'],signals)):
        b.r('R'+str(k),'330R',a,z)
        b.r('PD'+str(k),'10K',z,G)
    for x in 'AB':
        b.r('SAFE'+x,'2K2',x+'_REL_CMD',G)
    gh(b,'PORT',[signals[0],G,signals[1],G,signals[2],G,signals[3],G])
    # Keep the two requests on the left, the two proofs on the right.
    protect(b,'ES',signals[0],signals[2],signals[1],signals[3])


def safety(c):
    supervisors(c.block('PROOF',15))
    for i,x in enumerate('AB',16):
        chain(c.block('PERMIT'+x,i),x)
    handoff(c.block('HOLD',18))
