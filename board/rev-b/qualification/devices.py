"""Manufacturer ordering evidence for the remaining parts. No board imports.

Each entry contains an independent reading of the cited ordering table, a
pointing key to a mounting pattern and a package envelope in its mounting
orientation. Envelope dimensions include terminals where they extend beyond
the body. Nominal-only fields are marked. Neither the expected name nor the
electrical value comes from the schematic or bill of materials.
"""
from pathlib import Path
import hashlib
import json
import subprocess

DEVICES={}


def add(code,maker,pkg,land,value,files,locator,anchor,key,xyz,note,rating,*,web='',offset=(0.,0.),partial=False):
    if code in DEVICES:
        raise ValueError('Duplicate code')
    DEVICES[code]=dict(mpn=code,maker=maker,package=pkg,pattern=land,value=value,
        sources=files.split(),pages=locator,anchor=anchor,order_key=key,
        envelope_mm=xyz,center_offset_mm=offset,envelope_scope=note,
        ratings=rating,web=web.split(),partial_identity=partial)


add('CSS2H-2512R-L500F','Bourns','2512 R, Cu-Mn','Shunt_Bourns','0.5m 1%',
    'bourns_css2h-2512 aim-rel22','1 order, 2 outline and sense points, 3 terminal derating, 4 pulse curves omit 0.5 mΩ',
    'CSS2H-2512R-L500x','L500 = 0.50 mΩ. F = ±1%. No E mini-reel suffix.',
    (6.50,3.25,1.21),'6.35 ±0.15 × 3.05 ±0.20. H max 1.21 at L500.',
    '6 W to 70 °C terminal, linear to zero at 170 °C. ±100 ppm/K. No 0.5 mΩ pulse graph on p4.')
# Inductance at stated test frequency, tolerance, max winding resistance,
# thermal rms rating and saturation (a drop in inductance, not an absolute limit).
INDUCTORS={
    'SRP1265A-330M':(33,100,20,.058,8.,11.,20,150),
    'SRR1208-680YL':(68,1,15,.135,1.8,2.6,10,125),
    'SRP7028A-6R8M':(6.8,100,20,.060,4.5,8.,20,150),
    'SRP4020TA-R47M':(.47,100,20,.014,8.,12.,20,150)}
for code,land,value,doc,pages,extent,body in [
    ('SRP1265A-330M','SRP1265A','33u','srp1265a','1, 3',(14.,12.8,6.5),
        'Lead frame. 13.5 ±0.5 × 12.5 ±0.3, height 6.2 ±0.3.'),
    ('SRR1208-680YL','L_Bourns_SRR1208','68u','bourns_srr1208','1',(13.,13.,8.5),
        'Shielded ferrite. 12.7 ±0.3 square, height 8.5 max.'),
    ('SRP7028A-6R8M','L_Bourns_SRP7028A','6u8','srp7028a','1–3',(7.6,6.9,3.),
        'Lead frame. 7.3 ±0.3 × 6.6 ±0.3, height 2.8 ±0.2.'),
    ('SRP4020TA-R47M','L_Bourns_SRP4020TA','470n','srp4020ta','1–2',(4.70,4.31,2.),
        'Lead frame. 4.45 ±0.25 × 4.06 ±0.25, height 1.8 ±0.2.')]:
    l,hz,tol,dcr,irms,isat,drop,temp=INDUCTORS[code]
    add(code,'Bourns',code.split('-')[0],land,value,doc,pages+' electrical row, winding and lands',
        code,f'Exact {code} row. {l} µH ±{tol}% at {hz} kHz.',
        extent,body,f'{dcr*1e3:g} mΩ max at room temperature. {irms:g} A rms at 40 °C rise. '
        f'{isat:g} A at {drop}% inductance loss. Upper temperature {temp} °C including rise.')

add('DF40C-60DS-0.4V(51)','Hirose','DF40C receptacle','Hirose_DF40',None,
    'hirose_df40 som_52300_schematic som_52300_dimension som_dxf footprint gowin_ug985e hirose',
    '5 ratings, 6 order, 8 top view, 16 tape, 21 mask. Sipeed pp2, 3, 5 and Gowin pp12–18',
    'DF40C-60DS-0.4V(##)','C without retention tabs. 60 contacts. DS receptacle. (51) embossed reel of 5000.',
    (14.8,3.58,1.65),'14.6 ±0.2 × 3.38 ±0.2. Catalog D 1.45 ±0.15. Use 1.45 ±0.20 for clearance from reference drawing EDC3-311352-00. Confirm applicable limit. Mated height 1.5 ±0.15.',
    '0.3 A per contact, 50 V. −55 to 85 °C including current heating. Board bow ≤0.02 mm at center.',
    web='df40-guide')
for n,length in [(4,8.25),(6,10.75),(8,13.25),(12,18.25)]:
    name=f'BM{n:02d}B-GHS-TBT'
    add(name+'(LF)(SN)','JST',f'GH top entry {n} circuit',f'JST_GH_{n:02d}',name,
        'jst_gh','1 current rating, 2 mounting side, 3 header row and label note',name,
        f'BM top entry. {n} contacts at 1.25 mm. TBT tape. Label suffix (LF)(SN) for tin finish.',
        (length,4.95,7.3),'Nominal. 4.25 body with 0.70 terminal projection. 4.05 header, 7.3 mated reference. Cable excluded.',
        '1 A with 26 AWG wire. 50 V, −40 to 105 °C including rise. Check conductor size, return current and strain.',
        offset=(0.,-.025))
add('7499010121A','Wurth Elektronik','WE-RJ45LAN','RJ45_Wuerth','RJ45 100BASE-TX',
    'W7499010121A-drawing WE-PCN-20240726','1 top drill view, 2 internal circuit, 3 electrical, PCN p1',
    '7499010121A','Exact A suffix. Shielded through-hole jack with magnetics and two LEDs.',
    (25.65,16.35,13.8),'25.4 × 16.1 × 13.55, ±0.25. 10.8 from locating holes to front lip. Check 3.2 leads below board.',
    '1:1 transformer, ≥350 µH at 100 kHz, 100 mV and 8 mA. 2250 V DC for 1 min test only. −40 to 85 °C.',
    offset=(6.99,4.445),web='we-current')
add('BZX84C12LT1G','onsemi','CASE 318 issue AV','onsemi_CASE318','12V',
    'onsemi_bzx84c','1 pin view, 2 ratings, 3 C12 row, 9–10 CASE 318 style 8',
    'BZX84C12LT1G','C12, mark Y2. LT1G lead-free. Do not substitute the B grade.',
    (2.64,3.04,1.11),'Span 2.10–2.64, body 1.20–1.40 × 2.80–3.04. Lead 0.37–0.50 wide.',
    '11.4–12.7 V at 5 mA. 11.2–12.7 V at 1 mA. Leakage ≤0.1 µA at 8 V. 250 mW at 25 °C on FR-5, −2 mW/K. Junction 150 °C max.')
for tag,value,ohms,tol in [('F1200','120R',120,1),('F1211','1K21',1210,1),('F39R0','39R',39,1),('J2R0','2R',2,5)]:
    add('ERJ-P08'+tag+'V','Panasonic','ERJ-P08 1206','Panasonic_ERJP08',value,
        'panasonic_erjp pan-res','1 order key, 2 ratings, 3 derating, 4 dimensions, 5 overload. Catalog PDF 84',
        'ERJP08',f'P08 = high surge 1206. {tag} = {ohms} Ω ±{tol}%. V = 4 mm punched paper, 5000.',
        (3.25,1.65,.70),'3.20 +0.05/−0.20 × 1.60 +0.05/−0.15. Height 0.60 ±0.10.',
        '0.66 W to 70 °C ambient or 125 °C terminal. Derate to 155 °C. Voltage limited by √(PR) and 500 V. '+
        ('−100 to +600 ppm/K below 10 Ω.' if ohms<10 else '±100 ppm/K.'))
add('D1WEL1206MR330F-T5','Thin Film Technology','WEL 1206 short side','TFT_WEL1206','0R33',
    'd1wel','1 ordering, 2 body, 3 electrical, 6 copper','D1WEL1206',
    'M metal alloy, R330 = 330 mΩ, F ±1%, T5 reel of 5000.',
    (3.50,1.90,.85),'3.30 ±0.20 × 1.70 ±0.20. 0.65 ±0.20 high. End termination 0.68 ±0.30.',
    '1 W at 70 °C ambient, linear to zero at 155 °C. ±50 ppm/K. Rated voltage √(PR).')
add('B40910A0107M100','TDK','B40910 vibration resistant','TDK_B40910','100u 80V',
    'tdk_b40910','3 limits, 5 support feet and polarity, 9 80 V row and suffix','B40910A0107M***',
    'A0107 = 100 µF at 80 V. M ±20%. 100 vibration resistant base.',
    (11.2,10.5,13.1),'10 ±0.5 can. Base 10.3 ±0.2 with projections to 11 ±0.2 across the two solder leads. Height 12.8 ±0.3.',
    '80 V DC. Surge 1.15 times rated under test conditions. 22 mΩ maximum at 20 °C, 100 kHz. 3.2 A rms at 125 °C and 100 kHz.',
    web='b40910-current')
add('B57330V2103F260','TDK','0603 NTC, curve 8509','NTC0603','10K NTC',
    'tdk_ntc_smd_0603_standard','2 dimensions and limits, 3 R/T row, 18 land maxima','B57330V2103+260',
    '103 at 25 °C. F ±1%. 260 packaging variant. Thermal curve 8509.',
    (1.75,.95,.90),'1.60 ±0.15 × 0.80 ±0.15. Height 0.90 max. Ends 0.35 ±0.15.',
    '10 kΩ at 25 °C. B25/85 3435 K, B25/100 3455 K, ±1%. −55 to 125 °C. 180 mW at 25 °C. About 3 mW/K and 4 s on test PCB.')
add('V10P10-M3/86A','Vishay','SMPC TO-277A','TO-277A','V10P10',
    'vishay_v10p10','1–2 polarity, ratings and reel, 3 curves, 4 top and bottom diagrams','V10P10-M3/86A',
    'M3, /86A 1500 on 7 inch plastic reel. Mark V1010.',
    (4.75,6.65,1.20),'4.45–4.75 with total span 6.35–6.65. Height 1.00–1.20.',
    '100 V peak repeated reverse. 10 A rectified average under Fig 1 conditions. 180 A single 10 ms half sine. Junction 150 °C max.')
add('BAV21WS-E3-08','Vishay','SOD-323','D_SOD-323_Vishay','BAV21WS',
    'bav21ws-auto','1 order, ratings and band, 2 recovery, 4 outline and lands','BAV21WS-E3-08',
    'BAV21WS, E3 non-automotive, 08 reel of 3000.',
    (2.85,1.50,1.15),'Span 2.50–2.85. Body 1.60–1.95 × 1.10–1.50. Leads 0.20–0.40 wide.',
    '200 V continuous, 250 V repetitive peak reverse. 225 mA DC under stated mounting. 1.5 pF at 0 V. 50 ns recovery at 30 mA. Junction 150 °C max.')
add('BAT54H,115','Nexperia','SOD123F','Nexperia_BAT54H','BAT54H',
    'nex-bat54h','1–3 cathode, limits, 4–5 package. Also see rev 4 and manufacturer packing table.',
    'BAT54H','Band at pin 1. Packing ,115 corresponds to 934059278115. No automotive credit.',
    (3.6,1.7,1.2),'Span 3.4–3.6. Body 2.5–2.7 × 1.5–1.7. Height ≤1.2. Lead 0.55–0.70 wide.',
    '30 V reverse, 200 mA DC. 300 mA repetitive up to 1 s and 50% duty. 600 mA once for ≤10 ms at 25 °C.',
    web='bat-current bat-115 bat-package bat-carrier',partial=True)
add('BLM21PG221SN1D','Murata','BLM21PG 0805','Murata_BLM21PG','220R at 100MHz',
    'murata-BLM21PG221','1 PG221 row, 3 outline, 7 power application, Murata reel table','BLM21PG221SN1D',
    'PG power-line series. 221 S = 220 Ω ±25% at 100 MHz. D 4000 on 180 mm paper reel.',
    (2.2,1.45,1.05),'2.0 ±0.2 × 1.25 ±0.2. Height 0.85 ±0.2. Ends 0.50 ±0.20.',
    '2 A to 85 °C, 1.25 A at 125 °C. DC resistance ≤45 mΩ initial and 90 mΩ after stress.',web='murata-order')
add('SIT1602BI-22-33E-25.000000D','SiTime','SiT1602B size 2','Oscillator_SMD','25MHz',
    'sit1602B','1–2 limits and pinout, 11 mounting, 13 order and frequency tables','SiT1602B',
    'B rev, I industrial, 2 ±25 ppm, 2 3.2 × 2.5, 33 3.3 V, E enable. 25 MHz, D 8 mm reel of 3000.',
    (3.25,2.55,.80),'3.2 × 2.5 basic. 0.05 package tolerance. Height 0.70–0.80.',
    '2.97–3.63 V and −40 to 85 °C. ±25 ppm under stated aging, load, supply and temperature conditions.')
add('25LC256-I/SN','Microchip','SN SOIC-8','TI_D0008A','25LC256-I/SN',
    '25lc256','1–3 ratings and timing, 6 pin table, 21–23 SN, 32 order key','25LC256',
    'LC 2.5 V grade. I industrial. SN narrow SOIC. No T reel suffix.',
    (6.0,5.20,1.75),'6.00 basic span. Body 3.90 × 4.90 basic. Include 0.15 flash each end. Height ≤1.75.',
    '2.5–5.5 V, −40 to 85 °C. Clock ≤5 MHz at 3.3 V. Chip select setup ≥100 ns and hold ≥200 ns there. 6.5 V supply absolute.')
add('2EDN8534FXTMA1','Infineon','PG-DSO-8','Infineon_PG-DSO-8','2EDN8534FXTMA1',
    '2edn8534f-en','5 table 3, 13 limits, 15–16 operation, 26 ordering, 28–29 PG-DSO-8',
    '2EDN8534FXTMA1','8534 non-inverting, 8 V lockout, F SOIC. Exact XTMA1 order and tape.',
    (6.20,5.48,1.73),'Body up to 3.99 × 4.98. Include 0.25 per end beyond the body under p28 note 1. Span ≤6.20. Lead 0.35–0.49 wide before any dambar protrusion, 0.41–0.89 long.',
    '4.5–20 V subject to lockout. Turn on ≤8.6 V, turn off ≥6.5 V. Inputs rise by 2.3 V and fall by 1 V. Supply absolute 22 V. Junction 150 °C max.')
add('IPT067N20NM6ATMA1','Infineon','PG-HSOF-8','PG_HSOF8','200V TOLL',
    'ipt067n20nm6-en HSOF8-1 infineon-npi-2024-03-ja drawing step','1 terminals, 3–5 limits, 6–9 curves, 10 outline. PG-HSOF-8-1 p1',
    'IPT067N20NM6','ATMA1 matches SP005562939 in March 2024 order table p8. Confirm reel quantity and finish at release.',
    (11.88,10.10,2.4),'Span 11.48–11.88. Body depth 10.28–10.58. Max height 2.4. Allow for uncertain placement center in mechanical review.',
    'Drain 200 V and gate ±20 V absolute. At 25 °C and 126 A, on-resistance ≤6.7 mΩ at 10 V or 6.2 mΩ at 15 V. Gate charge 71 nC typical, 107 nC max at 100 V, 50 A and 10 V gate. Junction 175 °C max.',
    web='ipt-opn')


def sources():
    from ti import checked_file
    here=Path(__file__).resolve().parent
    maker=json.loads((here/'maker-sources.json').read_text())
    detail=json.loads((here/'step-sources.json').read_text())
    if maker.keys() & detail.keys():
        raise ValueError('Duplicate dimensional source')
    maker.update(detail)
    online=json.loads((here/'maker-online.json').read_text())
    raw={}
    for name,meta in maker.items():
        path=checked_file(meta)
        if path.suffix=='.pdf':
            raw[name]=''.join(subprocess.check_output(
                ['pdftotext','-layout',str(path),'-'],stderr=subprocess.PIPE,text=True).split()).lower()
    if 'ipt067n20nm6atma1sp005562939pg-hsof-8' not in raw['infineon-npi-2024-03-ja']:
        raise ValueError('Missing exact Infineon ordering code or changed package')
    for name,e in online.items():
        if hashlib.sha256(e['fact'].encode()).hexdigest()!=e['fact_sha256']:
            raise ValueError('Changed observation '+name)
        if 'path' in e:
            checked_file(e)
            if e['source_sha256']!=e['sha256'] or not e['revision']:
                raise ValueError('Different document behind observation '+name)
        elif e['source_sha256'] is not None:
            raise ValueError('A web note is not a source file '+name)
    for code,d in DEVICES.items():
        if any(k not in maker for k in d['sources']) or any(k not in online for k in d['web']):
            raise ValueError('Missing source '+code)
        if d['anchor'].lower() not in raw[d['sources'][0]]:
            raise ValueError('Order anchor missing '+code)
    return maker,online
