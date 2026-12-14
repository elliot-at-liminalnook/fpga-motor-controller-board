"""Check the 27 remaining ordering codes against packing and body drawings.

A pocket drawing and an absolute package envelope often refer to different
planes. Screen the arithmetic, keep negative margins visible, and never
infer a guaranteed feeder fit or an impossible assembly from these alone.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
import math

from inventory import BOARD,ROOT,digest,table,write,rows
from part_evidence import HERE,LIVE,read,need,sets,verify_sha
from packing import REGISTER

TOLL='IPT067N20NM6ATMA1'
BRAKE='2EDN8534FXTMA1'
BAT='BAT54H,115'
CAN='B40910A0107M100'


@dataclass(frozen=True)
class Pack:
    location:str
    units:int|None
    width:float|None
    pitch:float|None
    note:str
    # Dimensions in increasing planar order then height. Leave the
    # adverse spare blank if no individual tolerance is available.
    dimensions:tuple=()
    tolerance:tuple=()
    kind:str='reel'


def register():
    return {
        'CSS2H-2512R-L500F':Pack('pp1,4 standard reel',3000,12,None,
             'Standard 13 inch reel. The E suffix would select a smaller quantity.'),
        'SRP1265A-330M':Pack('p4',500,24,16,
             'Use the larger across-tape cavity. A 13 mm inner step and the side features need confirmation.',
             (13.,14.2,7.),(.1,.1,.1)),
        'SRR1208-680YL':Pack('p2',400,24,20,
             'Drawing gives 11,200 mm of components. 400 positions at 20 mm require 8,000 mm. Check the delivered tape.',
             (None,None,8.6),(None,None,None)),
        'SRP7028A-6R8M':Pack('p4',1000,16,12,'Check cavity taper and actual position.',
             (7.1,7.8,3.3),(.1,.1,.1)),
        'SRP4020TA-R47M':Pack('p3',3000,12,8,'Confirm height and 4.4 mm cavity at the seated plane.',
             (4.4,5.,2.3),(.1,.1,.1)),
        'DF40C-60DS-0.4V(51)':Pack('EDC3-311352-00 pp1–2 section F–F, 60DS',5000,24,8,
             'Embossed tape. Use the 1.65 mm reference body limit. The catalog value is 1.60 mm. '
             'Cavity 4.6 × 14.9 mm is reference only. Confirm depth and orientation.',
             (4.6,14.9,1.65),(None,None,.15)),
        **{f'BM{n:02d}B-GHS-TBT(LF)(SN)':Pack('pp3,6 top entry',2500,None,None,
             'Embossed tape with suction cover. Use the top-entry drawing for the selected pin count.')
           for n in (4,6,8,12)},
        '7499010121A':Pack('pp4–5',30,None,None,
             '530 mm tube. Verify housing keying and separate through-hole assembly.',kind='tube'),
        'BZX84C12LT1G':Pack('p7 LT1G row',3000,None,None,
             'The LT3G packing option uses a different count. Verify the pin 1 corner.'),
        **{'ERJ-P08'+s+'V':Pack('p1',5000,None,4,
             'Punched paper. Verify the nominal resistance and tolerance marking.') for s in
             ('F1200','F1211','F39R0','J2R0')},
        'D1WEL1206MR330F-T5':Pack('pp3,5 paper tape',5000,8,4,
             'Use the 1206 pocket. T describes the paper thickness, so the free depth remains open.',
             (2.05,3.65,None),(.20,.20,None)),
        CAN:Pack('June 2026 p10',400,24,16,
             'Compare 10.6 with the can diameter only. The solder tabs sit on a different plane. '
             'H is the outside section. Verify the 11.2 mm tab span independently.',
             (10.6,None,None),(.2,None,None)),
        'B57330V2103F260':Pack('pp8–9, suffix 60',4000,8,None,
             'Cardboard tape on 180 mm reel. Verify the actual part and temperature curve.'),
        'V10P10-M3/86A':Pack('p2',1500,None,None,
             '7 inch plastic reel. Confirm band and cathode on the delivered reel.'),
        'BAV21WS-E3-08':Pack('p1',3000,None,None,'Confirm cathode orientation and marks.'),
        BAT:Pack('SOD123F_115 pp1–2',3000,8,4,
             'Cathode band faces sprocket holes. Depth comparison excludes pocket draft.',
             (1.73,3.73,1.25),(.05,.05,.05)),
        'BLM21PG221SN1D':Pack('JENF243A pp5–6, D order',4000,8,4,
             'Paper. Compare dimensions at the bottom of the cavity. Total tape thickness cannot establish free depth.',
             (1.45,2.25,None),(.1,.1,None)),
        'SIT1602BI-22-33E-25.000000D':Pack('p13 suffix D',3000,8,None,
             'Confirm 3.2 × 2.5 mm body and enable pin index.'),
        '25LC256-I/SN':Pack('p32',None,None,None,
             'No T reel suffix. Confirm the supply format and loading direction before feeder setup.',kind='unconfirmed'),
        BRAKE:Pack('pp28–29 Fig 26, Infineon product page',2500,12,8,
             '5.2 mm nominal against 4.98 mm body, or up to 5.48 mm with allowed plastic. '
             'Use 1.75 mm inside the cavity. 2.1 mm is the outside height.',
             (5.2,6.4,1.75),(None,None,None)),
        TOLL:Pack('pp1,10 and PG-HSOF-8-1 tape drawing',2000,24,12,
             'The eight leads face the sprocket holes. Confirm centering and feeder reference. '
             'The drawing has no individual cavity tolerances.',
             (10.2,12.,2.6),(None,None,None))}


def spare(inside,bounds):
    result={}
    adverse=False
    for i,key in enumerate(('short','long','depth')):
        size=inside.dimensions[i] if inside.dimensions else None
        tol=inside.tolerance[i] if inside.tolerance else None
        nominal=round(size-bounds[i],6) if size is not None else None
        low=round(nominal-tol,6) if tol is not None else None
        adverse|=any(x is not None and x<=0. for x in (low,nominal))
        for label,v in [('body',bounds[i]),('pocket',size),('tolerance',tol),
                        ('nominal_spare',nominal),('adverse_spare',low)]:
            result[key+'_'+label+'_mm']=v
    result['review_margin']=adverse
    return result


def cross(code,spec,pack,placements):
    a,b,h=spec['envelope_mm']
    size=(*sorted((a,b)),h)
    for f in placements:
        need(f['mpn']==code==spec['mpn'] and f['maker']==spec['maker'],'Different order or maker')
    if code==CAN:
        # Only compare the diameter at the tape floor, not the base or opposing tabs.
        need(size[0]==10.5 and size[1]==11.2,'Recheck can and tab spans')
    return dict(mpn=code,maker=spec['maker'],refs=' '.join(sorted(f['ref'] for f in placements)),
                locations=len(placements),kind=pack.kind,units=pack.units,tape_mm=pack.width,
                pitch_mm=pack.pitch,source=pack.location,note=pack.note,
                length_conflict=code=='SRR1208-680YL' and pack.units*pack.pitch!=11200,
                **spare(pack,size))


# Drawing coordinates in front view, sprocket holes above and feed to the
# right. The vectors describe directions. Use the actual package pitch for
# the quantity separately verified on all eight switch terminals.
ORIENTATION={
    TOLL:(('1',1,-1),('8',-1,-1),('9',0,1)),
    BRAKE:(('1',-1,-1),('4',-1,1),('5',1,1),('8',1,-1)),
    CAN:(('1',-1,0),('2',1,0)),
    BAT:(('1',0,-1),('2',0,1))}
BASIS={TOLL:'Pin 1 rightmost of eight leads',BRAKE:'Dot at upper left',CAN:'Plus on left',BAT:'Band at top'}


def orient(p):
    code=p['mpn']
    need(p['side']=='top' and not p['dnp'],'Wrong component side or variant')
    xy={v['pin']:(v['x']-p['x'],v['y']-p['y']) for v in p['pads'] if v['pin']}
    def sign(q):
        return int(q>1.e-5)-int(q<-1.e-5)
    def rotate(x,y,r):
        for _ in range(r//90):
            x,y=y,-x
        return x,y
    def trial(deg):
        return all(rotate(x,y,deg)==tuple(map(sign,xy[k])) for k,x,y in ORIENTATION[code])
    options=[d for d in (0,90,180,270) if trial(d)]
    need(len(options)==1,'Ambiguous orientation '+p['ref'])
    angle=options[0]
    # KiCad zero for TOLL has its leads to the left. For the diode it
    # puts the cathode on the left. Board Y grows down.
    expected=(p['deg']+(90 if code in (TOLL,BAT) else 0))%360
    need(expected==angle,'Carrier angle differs from board '+p['ref'])
    if code==TOLL:
        for i in range(1,9):
            a,b=rotate(4.2-1.2*(i-1),-5.25,angle)
            x,y=xy[str(i)]
            need(math.hypot(x-a,y-b)<.001,'Switch pitch or lead order '+p['ref'])
    return dict(ref=p['ref'],mpn=code,x_mm=p['x'],y_mm=p['y'],board_deg=p['deg'],
                tape_to_board_ccw_deg=angle,first=BASIS[code],
                warning='Drawing comparison only. Check incoming reel, machine reference and nozzle procedure.')


def run(folder):
    source=folder/'board.json'
    inventory=read(source)
    actual=folder/'devices.json'
    d=read(actual)
    rev=digest(BOARD)
    need(d['board_sha256']==rev,'Stale body dimensions')
    book=d['devices']
    packs=register()
    sets(book,packs,'Other carrier order codes')
    extra=read(REGISTER)
    other=ROOT/extra['toll']['path']
    verify_sha(other,extra['toll']['sha256'])
    inputs={source,actual,REGISTER,HERE/'other_packing.py',other,HERE/'step-sources.json'}
    by_code=defaultdict(list)
    for p in inventory.values():
        if p['mpn'] in book:
            by_code[p['mpn']].append(p)
    sets(book,by_code,'Packing placements')
    data=[]
    placement=[]
    for code,pack in sorted(packs.items()):
        spec=book[code]
        for doc in [*[d['files'][k] for k in spec['sources']],*[d['online'][n] for n in spec['web']]]:
            if 'path' in doc:
                path=ROOT/doc['path']
                verify_sha(path,doc['sha256'])
                inputs.add(path)
        rec=cross(code,spec,pack,by_code[code])
        data.append(rec)
        if code in ORIENTATION:
            placement.extend(orient(p) for p in sorted(by_code[code],key=lambda f:f['ref']))
    need(len(placement)==46 and len(data)==27,'Unexpected carrier coverage')
    files={}
    for filename,items in [('other-carriers.csv',data),('other-orientations.csv',placement)]:
        dest=folder/filename
        table(dest,items)
        files[filename]=digest(dest)
    write(folder/'other-packing.json',dict(board_sha256=rev,files=files,
          inputs={str(v.relative_to(ROOT)):digest(v) for v in sorted(inputs)},
          scope='External storage and input geometry only. Unknown tolerances or pocket dimensions remain unverified.'))
    print('Orders',len(data),'positions',sum(v['locations'] for v in data))
    print('Confirm pocket',[v['mpn'] for v in data if v['review_margin']])
    print('Quantity or length',[v['mpn'] for v in data if v['length_conflict']])
    print('Orientation examples',Counter(r['mpn'] for r in placement))


if __name__=='__main__':
    run(LIVE)
