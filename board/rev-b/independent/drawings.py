"""Transcriptions from manufacturer drawings in ORIENTATION.md, dimensions in mm.

Keep these independent of lands.py, KiCad libraries and routing code. Return
the target mounting view for each part, with +Y down and before rotation.
"""

# Perimeter count, pitch, row spacing, lead length and width, PDF and page.
TWO_ROWS={
    'Infineon_PG-DSO-8':(8,1.27,5.53,1.47,.65,'revb/2edn8534f-en:29'),
    'D0008A':(8,1.27,5.4,1.55,.6,'lm2903b:44'),
    'DBV0006A':(6,.95,2.6,1.1,.6,'revb/tps3808:37'),
    'DBZ0003A':(3,.95,2.1,1.3,.6,'revb/tlv760:22'),
    'DCK0003A':(3,.65,2.2,.95,.4,'tpd2e007:14'),
    'DCT0008A':(8,.65,3.8,1.1,.4,'sn74lvc1g123:24'),
    'DDC0006A':(6,.95,2.7,1.1,.6,'tlv62569:25'),
    'DQA0010A':(10,.5,.835,.565,.2,'revb/tpd4e05u06:29'),
    'RZE0008A':(8,.5,.825,.575,.25,'revb/tps628302:39,40'),
    'DRL0008A':(8,.5,1.48,.67,.3,'tps62933:49'),
    'DW0016B':(16,1.27,9.30,2.,.6,'revb/ucc21750:53'),
    'DWN0036A':(36,.65,9.95,1.85,.45,'revb/ucc14141-q1:54'),
    'DWV0008A':(8,1.27,10.9,1.8,.6,'revb/amc1306m05:42'),
    'PW0008A':(8,.65,5.80,1.5,.45,'ina240:37'),
    'PW0014A':(14,.65,5.80,1.5,.45,'revb/sn74hcs74:29'),
    'PW0016A':(16,.65,5.80,1.5,.45,'revb/am26lv31e:29'),
    'PW0020A':(20,.65,5.80,1.5,.45,'revb/sn74lvc244a:31'),
    'DDA0008B':(8,1.27,5.4,1.55,.60,'revb/lm5013:36,37'),
}

# Overall pad span, inside gap and pad height.
TWO_PADS={
    # C1012 Oct 2025 Table 3B, median. Overall 2*C+Y, inside 2*C-Y, width X.
    'KEMET_C_1210_FO':(4.40,1.56,2.91,'revb/kemet-c1012:13'),
    'KEMET_C_0805_FO':(3.02,.54,1.56,'revb/kemet-c1012:13'),
    'KEMET_C_1206_B':(4.15,1.85,1.80,'revb/kemet-c1003:12 + revb/kemet-c1010:9'),
    'Panasonic_ERJP08':(4.40,2.00,1.60,'revb/pan-res:84'),
    'Murata_BLM21PG':(3.20,1.20,1.00,'revb/murata-BLM21PG221:7'),
    'D_SOD-323_Vishay':(3.2,1.6,.6,'revb/bav21ws-auto:1,4'),
    'SRP1265A':(14.2,8.,5.,'srp1265a:1'),
    'L_Bourns_SRR1208':(14.,6.,7.,'bourns_srr1208:1'),
    'L_Bourns_SRP4020TA':(5.2,2.2,2.4,'srp4020ta:1'),
    'L_Bourns_SRP7028A':(8.4,2.5,3.5,'srp7028a:2'),
    'TFT_WEL1206':(4.8,1.2,1.84,'revb/d1wel:6'),
    'TDK_B40910':(12.7,3.9,4.7,'tdk_b40910:5,9'),
    'Shunt_Bourns':(7.,3.4,3.4,'bourns_css2h-2512:2'),
}

# A solder opening is described by x, y, width, height, shape.
def pattern(name):
    code=name.split('_')[1] if name.startswith('TI_') else name.split('_')[0]
    if name=='Infineon_PG-DSO-8':
        code=name
    if name.startswith('Texas_HSOP'):
        code='DDA0008B'
    if name.startswith('Texas_RMQ'):
        code='RMQ0024A'
    # pads without a unique number are treated separately.
    pads={}
    paste=[]
    mask=[]
    drill=[]
    reference=''
    orientation='ccw'
    pin1='top-left'
    notes=[]
    def add(n,x,y,w,h):
        pads[str(n)]=(x,y,w,h)
    def extra(seq,x,y,w,h,shape='rect'):
        seq.append((round(x,6),round(y,6),w,h,shape))
    if code in TWO_ROWS:
        n,pitch,span,length,width,reference=TWO_ROWS[code]
        if n==3:
            add(1,-span/2,-pitch,length,width)
            add(2,-span/2,pitch,length,width)
            add(3,span/2,0,length,width)
        else:
            for i in range(1,n+1):
                row=-1 if i<=n//2 else 1
                y=(min(i,n+1-i)-(n//2+1)/2)*pitch
                add(i,row*span/2,y,length,.40 if code=='DQA0010A' and i in (3,8) else width)
        if code=='DQA0010A':
            reference='revb/tpd4e05u06:29,30'
            for x in (-.4175,.4175):
                extra(paste,x,0,.565,.36,'roundrect')
            notes.append('DQA0010A ground apertures print at 90% height. DQA0010B needs a separate assembly review.')
        if code=='DDA0008B':
            add(9,0,0,2.95,4.9)
            extra(mask,0,0,2.71,3.40,'roundrect')
            extra(paste,0,0,2.71,3.40,'roundrect')
            notes.append('LM5013 and LM5164. DDA0008B example at 125 µm. Separate mask over the ground pad.')
    elif code in ('RTE0016C','RMQ0024A'):
        adc=code=='RTE0016C'
        reference='ads7038:84,85' if adc else 'revb/dp83825i:97,98'
        if adc:
            left=[(-1.40,y,.60,.24) for y in (-.75,-.25,.25,.75)]
        else:
            left=[(-1.475,y,.45,.4 if not y else .2) for y in (-.9,-.5,0,.5,.9)]
            left.append((-1.325,1.325,.25,.25))
        for i in range(4):
            for p in left:
                add(len(pads)+1,*p)
            left=[(y,-x,h,w) for x,y,w,h in left]
        ep=1.68 if adc else 1.90
        aperture=1.55 if adc else 1.71
        add(len(pads)+1,0,0,ep,ep)
        extra(paste,0,0,aperture,aperture,'roundrect')
        notes.append('EP paste at '+('125' if adc else '100')+' µm stencil. Corners and paste transfer need process review.')
    elif name.startswith('PG_HSOF8'):
        reference='revb/IPT067N20NM6-cn:1,10 + revb/HSOF8-1:1'
        # Tab right. Translation of the manufacturer's datum to the board
        # uses 0.04 mm to align the lead row, without shifting its pitch.
        datum=.04
        for i in range(8):
            add(i+1,datum-5.29,(i-3.5)*1.2,2.8,.8)
            extra(paste,datum-5.34,(i-3.5)*1.2,2.7,.8)
            extra(mask,datum-5.29,(i-3.5)*1.2,2.8,.8)
        extra(mask,datum-5.29+1.,.6,.8,7.6)
        x=datum-1.39
        for length,span in ((3.7,9.7),(2.8,8.7),(1.5,10.1)):
            extra(mask,x+length/2,0,length,span)
            x+=length
        add(9,2.65,0,8.0,10.1)
        for i,count in enumerate((8,6,6,6,8,8)):
            for j in range(count):
                extra(paste,datum+5.79-i*1.2,(j-(count-1)/2)*1.2,1.,1.,'circle')
        notes.append('Shared source opening and notched tab. Confirm layer registration and copper coverage.')
    elif name.startswith('TO-277A'):
        reference='vishay_v10p10:1,4'
        orientation='cw'
        add(1,-1.04,-3.4+1.27/2,1.4,1.27)
        add(2,1.04,-3.4+1.27/2,1.4,1.27)
        add(3,0,3.4-4.72/2,4.80,4.72)
        notes.append('Anodes 1 and 2 are common. Check tab K. Nine paste windows are a board choice.')
    elif name.startswith('JST_GH'):
        reference='jst_gh:2,3'
        n=int(name.split('_')[-1])
        orientation='row'
        for i in range(n):
            add(i+1,(i-(n-1)/2)*1.25,5.6/2-1.7/2,.6,1.7)
        for m,sign in [('M1',-1),('M2',1)]:
            add(m,sign*((n-1)*1.25/2+1.35+.5),-5.6/2+2.8/2,1.,2.8)
    elif name.startswith('Hirose_DF40'):
        reference='hirose_df40:8'
        orientation='double'
        for i in range(60):
            x=-11.6/2+(i//2)*.4
            y=(-1 if i%2==0 else 1)*(3.78+2.38)/4
            add(i+1,x,y,.20,.70)
            extra(paste,x,y,.18,.62)
        notes.append('Row directions independently compared with the module CAD. Paste reduction is a board choice.')
    elif name.startswith('Oscillator_SMD'):
        reference='revb/sit1602B:2,11'
        pin1='bottom-left'
        for i,(u,v) in enumerate([(-1,1),(1,1),(1,-1),(-1,-1)]):
            add(i+1,u*1.1,v*.95,1.40,1.20)
    elif name.startswith('RJ45_Wuerth'):
        reference='Würth 7499010121A rev 003.001 p1 (online)'
        orientation='rj'
        for i in range(8):
            drill.append((str(i+1),2.54*(i%2),1.27*i,.90))
        for i,y in enumerate([-.5*10.93,-.5*10.93+2.54,.5*10.93-2.54,.5*10.93]):
            drill.append((str(i+9),8.89-13.72,4.445+y,1.02))
        for s in (-1,1):
            drill.append(('',8.89,4.445+s*11.43/2,3.25))
            drill.append(('SH',8.89-3.05,4.445+s*8.,1.60))
        notes.append('Confirm shield clips, housing, latch clearance and panel against the exact current drawing.')
    elif name.startswith('Primer_1.7'):
        reference='sipeed_tang_primer_25k/som_52300_dimension:1'
        orientation='hole'
        drill.append(('',0,0,1.70))
    elif name=='onsemi_CASE318':
        reference='onsemi_bzx84c:1,3,9'
        for n,x,y in [(1,-1,-.95),(2,-1,.95),(3,1,0)]:
            add(n,x*(2.9-.95)/2,y,.95,.56)
    elif name=='Nexperia_BAT54H':
        reference='revb/nex-bat54h:4,5'
        orientation='row'
        for n,direction in [(1,-1),(2,1)]:
            x=direction*(4.+1.6)/4
            add(n,x,0,(4.-1.6)/2,1.2)
            extra(paste,x,0,1.1,1.1)
        notes.append('Band at 1. Local mask and paste centering need process review.')
    elif any(name.startswith(k) for k in TWO_PADS):
        key=next(k for k in TWO_PADS if name.startswith(k))
        total,gap,h,reference=TWO_PADS[key]
        if key=='KEMET_C_0805_FO':
            # Keep exact maker widths but allow the explicitly reviewed change
            # to satisfy the traction rule. The maker sheet alone gives .54.
            total+=.12
            gap+=.12
            notes.append('Density B pad dimensions. Pitch increased 0.12 mm to preserve DC spacing. Check assembly.')
        for n in (1,2):
            add(n,(2*n-3)*(gap+total)/4,0,(total-gap)/2,h)
        orientation='row'
        if key=='Shunt_Bourns':
            notes.append('Maker dimensions apply to the two solder pads. Sense fingers are a local choice.')
    else:
        return None
    return dict(reference=reference,pads=pads,paste=paste,mask=mask,drill=drill,
                orientation=orientation,pin1=pin1,notes=notes)
