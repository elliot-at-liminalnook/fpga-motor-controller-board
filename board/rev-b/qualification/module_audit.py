"""Check both module sockets against Sipeed and Gowin, independently of module.py.

Observe the physical pin numbers, not schematic order. The configurable port
names come from the review constraints, never from our copy of A's generator.
This checks the proposed contract. Separate evidence is needed to show that
the true top level implements it and meets timing after place and route.
"""
from collections import Counter
import csv
import json
import math
import re
import subprocess

from inventory import BOARD,ELEC,HERE,OUT,digest,table,write
from ti import checked_file

# Each row lists *odd* positions followed by the parallel even row. Read each
# from top to bottom on Sipeed's 52300 SOM sheet 5, facing the header symbol.
# Power labels refer to the module side. VDD_3V3 is an output of the module.
CONTACTS={
    'J1':(
        'GND IOT31A IOT31B IOT56A IOT56B IOT58A IOT58B GND READY IOB56A '
        'IOB56B IOB60A DONE GND VCCIO6/7 VCCIO6/7 IOT1A IOT1B IOT3A IOT3B '
        'IOT7A IOT7B GND IOL9A IOL9B IOL5A IOL5B IOL12A IOL12B GND',
        'GND IOT61A IOT61B IOT63A IOT63B IOT66A IOT66B IOT68A IOT68B IOT72A '
        'IOT72B VCCIO0/1 VCCIO0/1 GND IOT23A IOT23B IOT21A IOT21B IOT19A IOT19B '
        'IOT15A IOT15B IOT11A IOT11B GND IOL3A IOL3B IOL14A IOL14B GND'),
    'J2':(
        'GND IOB4A IOB4B IOB26A IOB26B IOB24A RECONFIG IOB12B IOB14B GND '
        'TCK TMS TDO TDI GND M0_D3P M0_D3N GND M0_D2P M0_D2N '
        'GND M0_CKP M0_CKN GND M0_D1P M0_D1N GND M0_D0P M0_D0N GND',
        'VCCIO2/3 VCCIO2/3 IOR18A IOR18B IOR20A IOR20B IOR22A IOR22B IOR24A IOR24B '
        'IOR31A IOR31B IOR33A IOR33B IOB89A IOB89B IOB91A IOB91B VDD_1V8 VDD_1V8 '
        'VDD_2V5 VDD_2V5 VDD_3V3 VDD_3V3 VDD_3V3 VCC_5V VCC_5V VCC_5V VCC_5V VCC_5V')}
# Sipeed pp2–3, module schematic net names to the primary aliases in UG985.
ALIASES={'READY':'IOB37A','DONE':'IOB64A','RECONFIG':'IOB1A','TCK':'IOR1A',
         'TMS':'IOR3A','TDO':'IOR3B','TDI':'IOR1B'}
# External design obligations, distinct from manufacturer restrictions.
FIXED={'VCCIO0/1':'3V3','VCCIO2/3':'3V3','VCCIO6/7':'3V3','VDD_3V3':'MOD_3V3',
       'VCC_5V':'5V','GND':'GND','READY':'RAW_READY','DONE':'RAW_DONE',
       'TCK':'JTAG_TCK','TMS':'JTAG_TMS','TDI':'JTAG_TDI','TDO':'JTAG_TDO'}
RESERVE=set('VDD_1V8 VDD_2V5 IOB4A IOB4B RECONFIG IOB12B IOB14B'.split())
BUFFERED=set('A_LIVE B_LIVE ARM_REQ A_REL_CMD B_REL_CMD SCAN_CLK_SRC'.split())
INPUTS=set('A_CLOSED B_CLOSED WAITING GRANTED BOTH_OK A_PUSH B_PUSH POR_OK'.split())
SOURCES=('som_52300_schematic','som_52300_dimension','footprint','som_dxf','gowin_ug985e','hirose_df40')


def io_balls(pages):
    rows={}
    pending=None
    for i,page in enumerate(pages[11:18],12):
        for line in page.splitlines():
            name=re.match(r'^\s*(IO[BTLR][0-9]+[AB])\b',line)
            if name:
                if pending:
                    raise ValueError(f'No bank or ball for {pending} on p{i}')
                pending=name[1]
            match=re.search(r'\bI/O\s+(\d+)\b.*\s([A-L]\d+|GND|VCCIO|NC)(?:_\w+)?(?:\[\d+\])?\s*$',line)
            if pending and match:
                if pending in rows:
                    raise ValueError(f'Duplicate {pending}')
                rows[pending]=(match[2],int(match[1]),i)
                pending=None
    if pending:
        raise ValueError(f'Dangling alias {pending}')
    return rows


def module_pattern(text):
    """Sipeed's footprint is rotated 180 degrees about each socket."""
    pads={}
    centers={}
    for fp in text.split('(footprint "Connector_mine:BTB-DF40C-60DS-0.4V(51)#"')[1:]:
        ref=re.search(r'\(fp_text reference "(J[12])"',fp)[1]
        x,y,rot=map(float,re.search(r'\(at (\S+) (\S+) (\S+?)\)',fp).groups())
        if rot!=180 or ref in centers:
            raise ValueError('Sipeed socket reference or orientation')
        centers[ref]=(x,y)
        for pin,u,v in re.findall(r'\(pad "(\d+)" smd roundrect \(at (\S+) (\S+) 180\)',fp):
            key=(ref,int(pin))
            if key in pads:
                raise ValueError('duplicate Sipeed pad')
            pads[key]=(-float(u),-float(v))
    if len(pads)!=120 or not math.isclose(centers['J1'][0],centers['J2'][0]):
        raise ValueError('missing or displaced Sipeed contacts')
    return pads,round(centers['J1'][1]-centers['J2'][1],6)


def dimension(text):
    """Resolve the rounded 14.0 mm drawing against the 4:1 DXF and board library."""
    holes=[]
    for block in text.split('CIRCLE\n')[1:]:
        lines=iter(block.splitlines()[:18])
        fields={k.strip():v.strip() for k,v in zip(lines,lines)}
        if fields.get('8')=='Visible' and math.isclose(float(fields['40']),3.4,abs_tol=.0001):
            holes.append(tuple(float(fields[k])/4 for k in ('10','20')))
    if len(set(holes))!=8:
        raise ValueError('Expected four mounting holes per projection')
    x=sorted(set(round(p[0],5) for p in holes))
    y=sorted(set(round(p[1],5) for p in holes))
    if len(x)!=4 or len(y)!=2 or abs(x[1]-x[0]-x[3]+x[2])>.0001:
        raise ValueError('Inconsistent dimensions between module views')
    return round(x[1]-x[0],4),round(y[1]-y[0],4),1.70


def constraint(text):
    pattern=r'IO_LOC\s+"([^"]+)"\s+([A-L]\d+);'
    lines=[s.strip() for s in text.splitlines() if s.strip() and not s.strip().startswith('//')]
    if not all(re.fullmatch(pattern,s) for s in lines):
        raise ValueError('Review pin file has unsupported content')
    ports=re.findall(pattern,text)
    if len(ports)!=65 or any(len(set(column))!=65 for column in zip(*ports)):
        raise ValueError('Expect exactly 64 distinct signal constraints plus module clock')
    return {ball:net for net,ball in ports}


def board_net(contact,port):
    if contact in FIXED:
        return FIXED[contact]
    if contact.startswith('M0_') or contact in RESERVE:
        return 'NC'
    if not port:
        raise ValueError('No assignment for '+contact)
    if port in BUFFERED:
        return 'MOD_'+port
    if port in INPUTS:
        return 'READ_'+port
    if re.fullmatch('[AB][UVW]_PWM[HL]',port):
        return port+'_SRC'
    return port


def direction(contact,port,pin,net):
    """Check declared direction against the role at each connector.

    'c' is a design representation for configuration status. It cannot
    establish the analog drive mode of a populated module.
    """
    if net=='NC':
        return 'x'
    if contact in ('TDI','TMS','TCK'):
        return 'i'
    if contact=='TDO':
        return 'o'
    if contact in ('READY','DONE'):
        return 'c'
    if contact=='VDD_3V3':
        return 'v' if pin==46 else 'a'
    if contact in FIXED:
        return 'p'
    if port=='MDIO':
        return 'b'
    if (port in INPUTS or port in ('CLK50','CRS_DV','RX_D0','RX_D1','RX_ER','CAN_RX','SCAN_IN')
        or re.fullmatch('[AB](?:[UVW]_SD|_ENC_[ABZD]|_MON_IN)',port)):
        return 'i'
    if (port in BUFFERED or port in ('MON_CLK_SRC','MON_DATA_SRC','MDC_SRC','CAN_TX','SAMPLE_CLK',
        'TX_D0_SRC','TX_D1_SRC','TX_EN_SRC','SCAN_LOAD_SRC','CAL_N')
        or re.fullmatch('[AB](?:[UVW]_PWM[HL]|_SSI|_ADC_N)',port)):
        return 'o'
    raise ValueError('Unrecognized FPGA role '+port)


def read_sources():
    docs=json.loads((HERE/'maker-sources.json').read_text())
    files={k:checked_file(docs[k]) for k in SOURCES}
    pdf=subprocess.check_output(['pdftotext','-layout',str(files['gowin_ug985e']),'-'],text=True)
    balls=io_balls(pdf.split('\f'))
    nominal,pitch=module_pattern(files['footprint'].read_text())
    dims=dimension(files['som_dxf'].read_text(encoding='latin-1'))
    if abs(dims[1]-pitch)>.001 or abs(pitch-14)>.05 or abs(dims[0]-19.0)>.050001:
        raise ValueError('Check module socket centers against mechanical drawings')
    return balls,nominal,dims


def check(board,ports,pinmap,expected):
    balls,nominal,(span,pitch,diam)=expected
    rows=[]
    faults=[]
    if len({(i['Module'],i['Pin']) for i in pinmap})!=len(pinmap) or len(pinmap)!=120:
        raise ValueError('Lost or duplicate contacts in assembly table')
    design={(item['Module'],int(item['Pin'])):item for item in pinmap}
    def problem(ref,n,reason):
        faults.append(f'{ref}.{n} {reason}')
    refs=[part for part in board.values() if part['maker']=='Hirose']
    if len(refs)!=2:
        raise ValueError('Expected two Hirose sockets')
    lower,upper=sorted(refs,key=lambda f:-f['y'])
    if abs(lower['x']-upper['x'])>.001 or abs(lower['y']-upper['y']-pitch)>.001:
        problem('SOM','pitch','incorrect socket spacing')
    for dx in (-span/2,span/2):
        for f in (lower,upper):
            if not any(abs(f['x']+dx-x['x'])<.001 and abs(f['y']-x['y'])<.001 and
                       x['board_only'] and len(x['pads'])==1 and x['pads'][0]['drill']==[diam,diam]
                       for x in board.values()):
                problem(f['ref'],'mount','1.70 mm hole or location missing')
    if ports.get(balls['IOB12A'][0])!='CLK_SOM':
        problem('SOM','E2','wrong clock assignment')
    for sock,part in [('J1',lower),('J2',upper)]:
        ref=part['ref']
        if part['function']!='SOM.'+sock or part['deg'] or part['side']!='top':
            problem(ref,'package','swapped or rotated socket')
        pads={int(a['pin']):a for a in part['pads'] if a['pin']}
        if set(pads)!=set(range(1,61)):
            problem(ref,'pads','missing or extra contacts')
            continue
        odd,even=(seq.split() for seq in CONTACTS[sock])
        pairs=zip(odd,even,strict=True)
        for n,c in enumerate((v for pair in pairs for v in pair),1):
            key=sock,n
            doc=design[key]
            p=pads[n]
            u,v=nominal[key]
            dx=round(p['x']-part['x']-u,6)
            dy=round(p['y']-part['y']-v,6)
            if max(abs(dx),abs(dy))>.02:
                problem(ref,n,'contact position differs from Sipeed by over 0.02 mm')
            ball,bank,page=balls.get(ALIASES.get(c,c),('','',''))
            if (c in ALIASES or c.startswith('IO')) and not ball:
                raise ValueError('Unmapped module signal '+c)
            port=ports.get(ball,'')
            net=board_net(c,port)
            observed='NC' if p['net'].startswith('unconnected-') else p['net']
            code=direction(c,port,n,net)
            kind=dict(x='no_connect',p='power_in',v='power_out',a='passive',c='open_collector',
                      b='bidirectional',i='input',o='output')[code]
            if p['kind']!=kind or doc['Direction']!=code:
                problem(ref,n,'direction mismatch')
            if net!=observed:
                problem(ref,n,'PCB '+observed+' expected '+net)
            if (c in FIXED or c in RESERVE) and port:
                problem(ref,n,'assigned a reserved or fixed pin')
            if ball and not re.fullmatch(ball+'_B'+str(bank)+r'(?:_\w+)?',p['signal']):
                problem(ref,n,'wrong ball or bank on schematic')
            if (ref,ball,str(bank),net,port)!=tuple(doc[k] for k in ['Baseboard','Ball','Bank','Net','Port']):
                problem(ref,n,'module pin export differs')
            rows.append(dict(ref=ref,connector=sock,pin=n,schematic_alias=c,ball=ball,bank=bank,
                gowin_pdf_page=page,constraint=port,direction=kind,required=net,observed=observed,
                delta_x_mm=dx,delta_y_mm=dy,pad_x_mm=p['x'],pad_y_mm=p['y']))
    if Counter(v['constraint'] for v in rows if v['constraint'])!=Counter(x for x in ports.values() if x!='CLK_SOM'):
        problem('SOM','pins','unmatched constraints')
    return rows,faults


def run(folder,assembly=ELEC):
    doc=json.loads((folder/'reconciliation.json').read_text())
    if doc['board_sha256']!=digest(BOARD) or doc['mismatches']:
        raise ValueError('Require freshly reconciled board')
    board=json.loads((folder/'board.json').read_text())
    loc,pins=[assembly/f for f in ('module-locations.cst','module-pins.csv')]
    ports=constraint(loc.read_text())
    with pins.open(newline='') as f:
        pinmap=list(csv.DictReader(f))
    expected=read_sources()
    results,errors=check(board,ports,pinmap,expected)
    table(folder/'module-check.csv',results)
    report=dict(board_sha256=doc['board_sha256'],sources=SOURCES,
           map_sha256=digest(pins),constraints_sha256=digest(loc),contacts=len(results),
           constrained=sum(bool(v['constraint']) for v in results),open=sum(v['required']=='NC' for v in results),
           dimensions_mm=expected[2],max_error_mm=max(max(abs(v['delta_x_mm']),abs(v['delta_y_mm'])) for v in results),
           errors=errors)
    write(folder/'module-check.json',report)
    print(report['contacts'],'module contacts,',report['constrained'],'proposed ports. Errors',errors)
    if errors:
        raise ValueError('Module mapping needs review')
    return results


if __name__=='__main__':
    run(OUT/'live')
