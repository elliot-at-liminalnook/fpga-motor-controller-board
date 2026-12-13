"""Low-voltage wiring between the six half bridges."""
from design import G,V,F,A
from layout import Cell,H,TOP,BOT,MID,rect
from power_copper import exit_pin


def jtag(c):
    t=c.track
    t('.REF',['CREF',(188.425,87.2),'REF:2',(193.5,85.6),(194.125,84.975),'J'],.26)
    exit_pin(c,'CREF:2',191.06,87.65)
    exit_pin(c,'J:2',195.375,85.05)
    t('JT_TCK',['J:3',(196.625,85.635),(196.5,85.76),'ES',(195.02,86.45),
                (193.8,87.67),'TCK'],.2)
    exit_pin(c,'ES:2',195.27,87.4)
    exit_pin(c,'J:4',197.875,84.98,.2,.50,.22)
    exit_pin(c,'ES:6',198.0,86.45,.2,.50,.22)
    exit_pin(c,'TDO',196.05,89.56,.2,.50,.22)
    t('JT_TDO',[(197.875,84.98),(198,85.105),(198,86.45),
                (198,87.61),(196.05,89.56)],.2,BOT)
    t('JT_TDI',['J:5',(199.125,84.54),(197.43,86.235),(197.43,88.09),
                (197.17,88.35),'ES:3'],.17)
    t('JT_TDI',['ES:3',(196.5,89.01),(197.18,89.69),(198.12,89.69),
                (198.30,89.87),'TDI'],.19)
    t('JT_TMS',['J:6',(200.375,87.9),(199.925,88.35),'ES:4'],.19)
    t('JT_TMS',[(199.925,88.35),(200.55,88.975),'TMS'],.19)
    t('.TCK',['TCK:2',(193.8,92.75),(190.675,95.875),'CLK'],.2)
    exit_pin(c,'CLK:2',192.325,97.2,.25,.5,.22)
    t('.TMS',['TMS:2',(200.55,92.85),(199.1,94.3),(196.81,94.3),
              (192.81,98.3),'MODE:2'],.19)
    t('MOD_3V3',['REF',(187.28,85.6),(186.615,86.265),(186.615,94.935),
                  (189.98,98.3),'MODE'],.25)



def clock(c):
    t=c.track
    for i,p in enumerate([18,16,14,9,7,5]):
        sig=c.signal('CLK',p)
        x,y=c.pin('CLK',p)
        tag=f'LINE{i}'
        xx,yy=c.pin(tag)
        w=1 if xx>x else -1
        t(sig,[f'CLK:{p}',(x+1.075*w,y),(x+(1.075+abs(y-yy))*w,yy),tag],.17)
    s='SAMPLE_CLK'
    for pin in [11,13,15,6,4,2]:
        x,y=c.pin('CLK',pin)
        t(s,[f'CLK:{pin}',(201.52 if pin>10 else 204.08,y)],.17)
    t(s,[(201.52,96.825),(201.52,99.425),(204.08,99.425),(204.08,102.025)],.19)
    t(s,[(201.52,96.825),(201.52,95.00),(202.83,93.69),(206.625,93.69),
         (207.125,94.19),'ZERO'],.17)
    t(s,[(202.8,99.425),(202.8,103.375)],.19)
    c.via(s,202.8,103.375,.5,.22)
    exit_pin(c,'ZERO:2',204.51,94.75)
    for pin in [1,8,10,17,19]:
        x,y=c.pin('CLK',pin)
        exit_pin(c,f'CLK:{pin}',204.08 if x>202 else 201.52,y,.24,.5,.22)
    t(V,['CLK:20',(199.125,102.675),'CCLK'],.33)
    exit_pin(c,'CCLK',198.08,104.75)
    exit_pin(c,'CCLK:2',200.675,105.83)
    exit_pin(c,'HF',202.625,105.83)
    exit_pin(c,'HF:2',204.175,105.83)

    t(s,[(193.65,113.83),(193.65,112.38),(193.52,112.25),(193.52,109.65),
         (196.37,106.8),(198.50,106.8),(201.925,103.375),(202.8,103.375)],.16,BOT)



def chains(b):
    return [Cell(b,'PERMITA',103,76),Cell(b,'PERMITB',164,H-76,180)]


def contacts(c):
    """The board sources a small current. All four loops require dry contacts."""
    t=c.track
    n=c.name[-1]+'_'
    for i,(tag,x) in enumerate(zip(['STOP','EXTERNAL','HELD','KEY'],[2.9,6.9,10.9,14.9])):
        # One local pull-down and filter on the board side of each return.
        t(n+tag,['IN'+tag+':2',(x+.825,16.45),'DOWN'+tag,'F'+tag],.23)
        t(G,['DOWN'+tag+':2','F'+tag+':2'],.27)
        exit_pin(c,'OUT'+tag,x+.825,12.96,.26,.50,.22)
        exit_pin(c,'F'+tag+':2',x+.775,21.21,.26,.50,.22)
    for j,tag in enumerate(['ES1','ES2']):
        x,y=c.pin(tag,1)
        first=1+4*j
        xx,yy=c.pin('PORT',first)
        t(c.signal(tag),[f'PORT:{first}',(xx,8.24),(x,8.24+abs(x-xx)),tag],.19)
        ix=xx+1.25
        t(c.signal(tag,3),[f'PORT:{first+1}',(ix,8.24),(x+1.08,8.24+abs(ix-x-1.08)),
                           (x+1.08,11.19),(x+.67,11.6),tag+':3'],.19)
        ix=xx+2.50
        t(c.signal(tag,6),[f'PORT:{first+2}',(ix,8.24),(x+2.60,8.24+abs(ix-x-2.60)),tag+':6'],.19)
        ix=xx+3.75
        t(c.signal(tag,4),[f'PORT:{first+3}',(ix,8.24),(x+3.55,8.24+abs(ix-x-3.55)),
                           (x+3.55,11.35),(x+3.30,11.60),tag+':4'],.19)
        exit_pin(c,tag+':2',x-1.09,10.65,.3,.50,.22)
    t(n+'STOP_SRC',['ES1',(2.91,9.7),(2.075,10.535),'OUTSTOP:2'],.2)
    t(n+'STOP_RET',['ES1:3',(4.95,14.50),(4.43,15.02),(2.51,15.02),
                    (2.075,15.455),'INSTOP'],.19)
    t(n+'EXTERNAL_SRC',['ES1:6',(6.89,9.7),(6.58,10.01),(6.58,11.9),
                        (6.075,12.405),'OUTEXTERNAL:2'],.19)
    t(n+'EXTERNAL_RET',['ES1:4',(8.25,11.6),(8.80,12.15),(8.80,14.45),
                        (8.23,15.02),(6.51,15.02),(6.075,15.455),'INEXTERNAL'],.19)
    exit_pin(c,'ES2',9.16,9.7,.21,.5,.22)
    exit_pin(c,'OUTHELD:2',9.65,12.93,.21,.5,.22,[(10.075,13.355)])
    t(n+'HELD_SRC',[(9.16,9.7),(9.77,10.31),(9.77,12.81),(9.65,12.93)],.19,BOT)
    t(n+'HELD_RET',['ES2:3',(10.9,12.25),(10.9,14.58),(10.075,15.405),'INHELD'],.19)
    t(n+'KEY_SRC',['ES2:6',(12.19,9.70),(11.88,10.01),(11.88,11.96),
                   (13.92,14.0),'OUTKEY:2'],.19)
    t(n+'KEY_RET',['ES2:4',(13.55,11.6),(14.9,12.95),(14.90,14.58),
                   (14.075,15.405),'INKEY'],.19)



def controls(b,stage):
    for c in chains(b):
        contacts(c)
        if stage>=2:
            inhibition(c)
    if stage>=3:
        hold(Cell(b,'HOLD'))
    if stage>=4:
        watchdogs(Cell(b,'PROOF'))
    if stage>=5:
        supervisors(Cell(b,'PROOF'))
    if stage>=6:
        diagnostics(Cell(b,'SCAN'))
        interface(Cell(b,'IO'))



def logic14(c,tag):
    p=tag+':'
    cap='C'+tag
    t=c.track
    x,y=c.pin(cap)
    t(V,[p+'14',(x,y+2.10),cap],.33)
    exit_pin(c,cap,x+1.02,y,.32,.55,.25)
    exit_pin(c,cap+':2',x-2.57,y,.32,.55,.25)
    x,y=c.pin(tag,7)
    exit_pin(c,p+'7',x+1.42,y,.28,.50,.22)


def inhibition(c):
    t=c.track
    a=c.name[-1]
    n=a+'_'
    for tag in ['FILTER','PEER','MON1','MON2','MON3','MON4','MON5','TEST','CHECK','OUT',
                'SEQ','CLOCK','RUN']:
        logic14(c,tag)
    t(n+'OPEN',['FILTER:2','FILTER:3'],.21)
    t(n+'RELEASED',['FILTER:6','FILTER:9'],.21)
    t(n+'UNSAFE',['FILTER:10',(10.26,28.15),(10.26,26.2),'FILTER:13'],.21)
    t(n+'STOP',['FSTOP',(2.125,24.6),(3.075,25.55),'FILTER'],.23)
    t(n+'EXTERNAL',['FEXTERNAL',(6.125,21.74),(6.93,22.545),(13.78,22.545),
                    (14.48,23.245),(14.48,26.31),(13.29,27.5),'FILTER:11'],.2)
    exit_pin(c,'FKEY',14.125,21.23,.21,.5,.22)
    exit_pin(c,'FILTER:5',4.52,28.15,.21,.50,.22)
    t(n+'KEY',[(14.125,21.23),(14.125,22.135),(12.01,24.25),(6.08,24.25),
               (4.52,25.81),(4.52,28.15)],.19,BOT)
    for k,d,v,o in [('RTEST','DELAY_TEST','CHECK','TEST_RC'),('RARM','CARM','RUN','ARM_RC')]:
        xx,yy=c.pin(k,2)
        t(n+o,[k+':2',d],.28)
        t(n+o,[(xx,yy+.425),v+':3'],.22)
        x,y=c.pin(d,2)
        exit_pin(c,d+':2',x+1.06,y,.28,.50,.22)
    t(n+'PROVING',['RTEST',(48.00,14.275),(48.27,14.545),(48.27,15.49),
                    (48.48,15.70),'CHECK:2'],.18)
    t(n+'LIFE',['MON4:6','MON4:9'],.2)
    t(V,['TEST:14','TEST:13'],.26)
    for tag,i in [('MON4',5),('SEQ',11),('CHECK',4),('CHECK',10),('RUN',4),('RUN',10)]:
        x,y=c.pin(tag,i)
        exit_pin(c,f'{tag}:{i}',x+(1.36 if i<=7 else -1.36),y,.25,.50,.22)
    for pin in [5,9,11,13]+([3] if a=='A' else []):
        x,y=c.pin('CLOCK',pin)
        exit_pin(c,f'CLOCK:{pin}',x+(1.36 if pin<=7 else -1.36),y,.25,.50,.22)
    t(G,['OUT:13','OUT:12'],.25)
    t(G,['OUT:10','OUT:9'],.25)
    t(G,['RUN:13','RUN:12','RUN:11'],.25)
    for tag,i in [('OUT',12),('OUT',10),('RUN',12)]:
        x,y=c.pin(tag,i)
        exit_pin(c,f'{tag}:{i}',x-1.36,y,.25,.50,.22)
    if a=='A':
        t('A_ALLOW',['OUT:6',(18.44,28.30),(18.17,28.57),(18.17,30.10),
                     (18.9125,30.8425),'FAN'],.22)
    else:
        t('B_DENY',['CLOCK:4',(38.03,27.0),(37.58,27.45),(37.58,30.1),
                    (38.2375,30.7575),'FAN'],.22)



def hold(c):
    t=c.track
    for j in range(4):
        tag='PD'+str(j)
        x,y=c.pin(tag,2)
        exit_pin(c,tag+':2',x+.98,y,.26,.50,.22)
        exit_pin(c,'PORT:'+str(2*j+2),106.875+2.5*j,115.55 if j==1 else 115.81,.28,.5,.22)
        t(c.signal(tag),['R'+str(j)+':2',tag],.25)
    exit_pin(c,'ES:2',107.47,118,.33,.55,.25)
    t('A_REL_OUT',['PORT',(105.625,116.43),(106.245,117.05),'ES'],.21)
    t('A_REL_OUT',[(106.245,117.05),(104.8,117.05),(103.175,118.675),'R0:2'],.21)
    t('B_REL_OUT',['PORT:3',(108.125,115.19),(109.84,116.905),(109.84,118.47),
                   (109.36,118.95),'ES:3',(108.025,118.95),(107.175,119.8),'R1:2'],.18)
    t('EXT_GRANT',['PORT:5',(110.625,115.98),(110.305,116.30),(110.305,116.75),
                   (110.605,117.05),'ES:6'],.18)
    t('EXT_GRANT',[(110.605,117.05),(110.305,117.35),(110.305,119.40),
                   (111.175,120.27),'R2:2'],.18)
    t('EXT_OK',['PORT:7',(113.125,117.78),(111.955,118.95),'ES:4'],.21)
    t('EXT_OK',[(111.955,118.95),(113.98,118.95),(115.175,120.145),'R3:2'],.21)
    logic14(c,'RUN')
    t('GRANTED',['RUN:3','RUN:12'],.22)
    t('GRANTED',[(111.41,128.60),(111.41,130.55),'RUN:9'],.22)
    t('B_REL_CMD',['RUN:13',(115.03,127.95),(115.08,128),'SAFEB'],.21)
    t('A_REL_CMD',['RUN:10',(114.2,129.9),(114.5,130.2),'SAFEA'],.21)
    exit_pin(c,'SAFEB:2',118.32,128)
    exit_pin(c,'SAFEA:2',118.32,130.2)


def watchdogs(c):
    t=c.track
    for j,x in enumerate('AB'):
        a=12*j
        w='WD'+x
        cw='C'+w
        r='R'+w
        t(V,[w+':8',(138.125,114.025+a),cw],.31)
        exit_pin(c,cw,139.15,112+a,.33,.55,.25)
        exit_pin(c,cw+':2',135.55,112+a,.33,.55,.25)
        exit_pin(c,w+':1',134.81,114.025+a,.25,.50,.22)
        exit_pin(c,w+':4',134.81,115.975+a,.25,.50,.22)
        t(G,[r+':2',(132.55,115.825+a),(132.7,115.975+a),w+':4'],.25)
        t(x+'_LIVE',[w+':2',(132.55,114.675+a),(132.05,114.175+a),r],.21)
        t(x+'_TIME_C',[w+':6',(138.35,115.325+a),(138.8,115.775+a),'CWT'+x+':2'],.2)
        t(x+'_TIME_R',[w+':7',(138.35,114.675+a),(138.8,114.225+a),'CWT'+x,
                       (142.35,114.225+a),(142.875,113.70+a),'WT'+x+':2'],.21)
        exit_pin(c,'WT'+x,141.225,111.86+a,.27,.50,.22)
    for z in ['PRE','WAKE','ZA','ZB']:
        logic14(c,z)
    for x in 'AB':
        for tag in ['PH_OK','DRV_OK','READY','AUX_PWR_OK']:
            xx,yy=c.pin(x+tag)
            exit_pin(c,x+tag,xx-1.04,yy,.24,.50,.22)
    exit_pin(c,'GO:2',145,124.21,.28,.5,.22)
    t('WAKE',['WAKE:6',(147.02,127.30),(146.82,127.5),(146.82,128.46),
              (148.71,130.35),'EN'],.23)



def supervisors(c):
    t=c.track
    # Keep the high impedance ends of both dividers beside the comparator.
    t('AUX_OK',['CROSS',(124.825,124.85),'CROSS:6'],.21)
    t('AUX_OK',['AUX:2',(124.825,124.85)],.21)
    exit_pin(c,'AUX',122.13,122.8)
    exit_pin(c,'CROSS:2',122.94,125.8,.26,.50,.22)
    t(V,['CROSS:5',(128.175,125.8),'CCROSS'],.29)
    exit_pin(c,'CCROSS',129.98,125.025)
    exit_pin(c,'CCROSS:2',129.98,126.575)
    for j,n in enumerate(['AUX_UV','AUX_OV']):
        a,d='T'+str(j),'B'+str(j)
        upper=a+':2'
        x,y=c.point(upper)
        t(n,[upper,(x,y+.35),d],.22)
        exit_pin(c,d+':2',x,133.05,.29,.5,.22)
        exit_pin(c,a,x-2.61,y,.25,.5,.22)
    t('AUX_UV',['CROSS:3',(124.15,128.0),(124.275,128.125),'T0:2'],.22)
    t('AUX_OV',['CROSS:4',(126.85,127.38),(128.375,128.905),'T1:2'],.22)
    t('SAFE12',[(84.0,129.1),(119.58,129.1),(120.48,130),(121.665,130),(125.765,130)],.4,MID)
    t(V,['RST:6','RST:5',(126.275,113),'CRST'],.30)
    exit_pin(c,'CRST',127.6,113.275)
    exit_pin(c,'CRST:2',127.6,111.725)
    exit_pin(c,'RST:2',120.76,113)
    exit_pin(c,'RST:3',120.76,113.95)
    exit_pin(c,'PU',122.15,116.3)
    t('POR_OK',['RST',(122.97,112.05),(123.28,112.36),(123.28,114.16),
                (124.825,115.705),'PU:2'],.20)



def diagnostics(c):
    for j in range(5):
        tag='SR'+str(j)
        cap='C'+str(j)
        x,y=c.pin(cap)
        xx,yy=c.pin(tag,16)
        c.track(V,[tag+':16',(x,yy),cap],.33)
        exit_pin(c,cap,x,y-1.06,.33,.55,.25)
        exit_pin(c,cap+':2',x-2.56,y,.33,.55,.25)
        for n in [8,15]+([10] if j==0 else []):
            x,y=c.pin(tag,n)
            exit_pin(c,tag+':'+str(n),x+(1.4 if n==8 else -1.4),y,.26,.5,.22)


def interface(c):
    from module import safe
    t=c.track
    exit_pin(c,'CU',167.54,125.6)
    exit_pin(c,'CU:2',171.16,125.6)
    t(V,['BUF:20',(168.575,123.675),'CU'],.33)
    for n in [1,10,19]:
        x,y=c.pin('BUF',n)
        exit_pin(c,'BUF:'+str(n),x+(1.4 if n==19 else -1.4),y,.26,.50,.22)
    for tag in safe:
        x,y=c.pin('DN'+tag,2)
        exit_pin(c,'DN'+tag+':2',x+1.0,y,.27,.5,.22)
    for tag in ['READY','DONE']:
        x,y=c.pin('DN'+tag,2)
        exit_pin(c,'DN'+tag+':2',x,y+.99,.26,.5,.22)
        t('RAW_'+tag,['UP'+tag+':2',(x-1.65,y-.35),'DN'+tag],.19)
    t('MOD_3V3',['UPREADY',(164.20,116.675),(164.20,119.325),'UPDONE'],.17)
    t('RAW_READY',['UPREADY:2',(167.72,117.195),(167.72,120.1),
                   (168.045,120.425),'BUF:15'],.17)
    t('RAW_DONE',['UPDONE:2',(168.25,121.725),'BUF:17'],.17)
    t('SCAN_LOAD',['SL:2','SLP:2'],.19)
    exit_pin(c,'SLP',178.425,129.96,.26,.5,.22)

