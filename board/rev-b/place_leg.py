"""One 76 mm square power stage, viewed from the top with the output towards the top edge."""


def position(c):
    put=c.part
    from outlet import post
    post(c)
    put('SH',36.5,24.5,180)
    for s in 'LH':
        def fit(tag,x,y,a=0):
            if s=='H':
                x,y,a=75-x,74-y,a+180
            put(tag+s,x,y,a)
        fit('Q',31.5,37,90)
        fit('GS',28.1,45.65)
        fit('SN',24.3,32.75,-90)
        fit('SC',24.3,37.6,-90)
        fit('DRV',13.5,42.75,180)
        fit('ON',23.9,43.65)
        fit('OFF',23.9,41.3)
        fit('CG',20.55,42.8,-90)
        fit('CB',21.25,36.9,90)
        fit('CD',6.05,46.9,-90)
        fit('DES',23.35,46.1)
        fit('DS',24.75,49.05,180)
        fit('NEG',20.95,49.95,-90)
        fit('Z',16.1,50.3,180)
        fit('BLK',20.4,45.85,90)
    for i in range(4):
        put('DC'+str(i),37.5,46.2+3.5*i,180)
    put('BK',32.5,68,180)
    put('BK2',46.5,68)
    put('RDC',40.05,59.9,180)
    put('CDC',35.3,59.9,180)

    put('BIAS',62.5,49.6,180)
    put('PGB',67.65,57.7)
    put('FB1',51.6,54.1,90)
    put('FB2',53.45,54.1,-90)
    put('CFB',55.3,54.1,-90)
    put('BI0',69.95,50.92,90)
    put('BI1',72.75,49.02,90)
    put('BI2',72.75,54.05,-90)
    put('BO0',55.25,50.55,-90)
    put('BO1',52.6,49.95,-90)
    put('REG',47.4,15.45)
    put('LIM',50.8,19.1,90)
    put('CRIN',47,18.85)
    put('CROUT',47,12.2)
    put('MOD',32.75,10.85,90)
    put('ISOP',31.75,20.85,90)
    put('ISON',33.75,20.85,90)
    put('CIN',32.75,18.35)
    put('CMA',29.05,19.15,-90)
    put('CMD',32.75,3)
    put('SD',36.2,3)
    put('OC',41,10.85,90)
    put('OCIN',39.95,21.05,90)
    put('CWIN',39.6,18.5,180)
    put('REF',42.95,18.5)
    put('CREF',42.95,20.4)
    put('COA',37.05,19.05,-90)
    put('COD',41,3)

    put('AND',11,58)
    put('OR',11,67)
    for j,s in enumerate('HL'):
        x,ang=(4,0) if j==0 else (18,180)
        put('PD'+s,x,55.6+4*j,180+ang)
        put('RDT'+s,x,57.5,180+ang)
        put('CDT'+s,x,59.4-4*j,ang)
    put('CAND',13.9,53.8,180)
    put('COR',13.9,62.9,180)
    put('PDA',4,64)
    put('PUB',4,67,180)
    put('PDE',4,70)

    missing={k for k in c.l.c.parts if k.startswith(c.name+'.')}-c.l.placed.keys()
    assert not missing,sorted(missing)
