"""Revision B H circuit description. Coordinates and power nets live in separate layers."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple
import csv
import re
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAD = HERE/'kicad'
OUT = HERE/'out'
BASE = 'RevB-H'
LIB = 'RevBH'
UID = uuid.UUID("5c26408d-5d80-441e-aec7-4f94c9470c6f")
G, V, F, A, P = 'GND','3V3','5V','DRV15','LINK'
LEGS = ('AU','AV','AW','BU','BV','BW')
TYPE = dict(a='passive', i='input', o='output', c='open_collector', b='bidirectional',
            t='tri_state', p='power_in', v='power_out', x='no_connect')
METRIC = dict(zip(('0402','0603','0805','1206','1210','1812','2010','2512'),
                  ('1005','1608','2012','3216','3225','4532','5025','6332')))


def uid(*keys):
    return str(uuid.uuid5(UID, '/'.join(map(str, keys))))


def table(path, names, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(names.split())
        w.writerows(rows)


class Pin(NamedTuple):
    name: str
    mode: str
    net: str | None


@dataclass
class Part:
    key: str
    ref: str
    function: str
    value: str
    maker: str
    mpn: str
    land: str
    source: str
    pins: dict[str, Pin]
    dnp: bool = False

    @property
    def sym(self):
        kind = self.ref.rstrip('0123456789')
        if kind in ('R','C','L','TP','H') and len(self.pins)<=2:
            return kind
        return re.sub('[^a-zA-Z0-9_]+','_', self.mpn)

    @property
    def fp(self):
        return LIB+':'+self.land.split(':')[-1] if self.land.split(':')[0] in ('bh','dual','channel') else self.land

    def net(self,n):
        return self.pins[str(n)].net


@dataclass
class Page:
    name: str
    title: str
    notes: tuple
    parts: list


class Circuit:
    def __init__(self):
        self.pages = {}
        self.parts = {}
        self.byref = {}
        self.power = {}  # passive feeds only, each with an engineering reason
        self.counters = Counter()

    def block(self,name,series):
        return Block(self,name,series)

    def nets(self):
        nets = defaultdict(list)
        for p in self.parts.values():
            for num,pin in p.pins.items():
                if pin.net is not None:
                    nets[pin.net].append((p,num,pin))
        return dict(nets)

    def pinlog(self,where):
        table(where/'connections.csv','Key Ref Part Pin Signal Type Net Evidence',
              [(p.key,p.ref,p.mpn,num,pin.name,TYPE[pin.mode],pin.net or 'NC',p.source)
               for p in self.parts.values() for num,pin in p.pins.items()])
        table(where/'power-origin.csv','Rail Source',sorted(self.power.items()))
        groups = defaultdict(list)
        for p in self.parts.values():
            groups[(p.dnp,p.maker,p.mpn,p.value,p.fp)].append(p.ref)
        table(where/'parts.csv','Fit Quantity References Manufacturer Manufacturer_PN Value Footprint',
              [('DNP' if d else 'Fit',len(refs),' '.join(refs),m,pn,v,fp)
               for (d,m,pn,v,fp),refs in sorted(groups.items())])


class Block:
    def __init__(self,c,name,series):
        self.c = c
        self.name = name
        self.series = series
        self.section = 'Unassigned'

    def page(self,short,title,*notes):
        name = self.name+'_'+short
        assert name not in self.c.pages,name
        self.sheet = Page(name,title,notes,[])
        self.c.pages[name] = self.sheet
        self.section = title

    def local(self,*suffix):
        names = [self.name+'_'+s for s in suffix]
        return names[0] if len(names)==1 else names

    def power(self,net,origin):
        assert net not in self.c.power, net
        self.c.power[net] = self.name+' '+origin

    def add(self,tag,prefix,value,maker,mpn,land,source,pins,nets,dnp=False):
        """Pins in numeric order as NAME+mode, e.g. ENi and VCCp. Optional explicit pad:name."""
        key = self.name+'.'+tag
        self.c.counters[(prefix,self.series)] += 1
        num = self.c.counters[(prefix,self.series)]
        assert num < 100
        ref = prefix+str(100*self.series+num)
        assert key not in self.c.parts and ref not in self.c.byref,(key,ref)
        pins = pins.split() if isinstance(pins, str) else pins
        assert len(pins)==len(nets),(key,len(pins),len(nets))
        assert value and maker and mpn and land and source,key
        tab = {}
        for i,(p,net) in enumerate(zip(pins,nets),1):
            number,_,label = p.rpartition(':')
            number = number or str(i)
            assert number not in tab and label[-1] in TYPE,(key,number,label)
            assert net is None or re.fullmatch(r'[A-Za-z0-9_+.-]+',net),(key,net)
            assert label[-1]!='x' or net is None,key
            tab[number] = Pin(label[:-1],label[-1],net)
        obj = Part(key,ref,self.section,value,maker,mpn,land,source,tab,dnp)
        self.c.parts[key] = self.c.byref[ref] = obj
        self.sheet.parts.append(obj)
        return obj

    def ic(self,tag,mpn,land,source,pins,nets,maker='Texas Instruments',value=None):
        return self.add(tag,'U',value or mpn,maker,mpn,land,source,pins,nets)

    def r(self,tag,value,a,b,size='0603',prec=False,dnp=False,custom=None):
        """Generated series codes require a match to the maker sheet in passive_check."""
        if custom:
            mk,pn,note = custom
        elif prec:
            mk,pn,note = 'Yageo',f'RT{size}BRD07{value}L','RT 0.1%'
        else:
            mk,pn,note = 'Yageo',f'RC{size}FR-07{value}L','RC 1%'
        land=f'Resistor_SMD:R_{size}_{METRIC[size]}Metric'
        if mk=='Panasonic' and pn.startswith('ERJ-P08'):
            if size!='1206':
                raise ValueError('ERJ-P08 requires a 1206 case')
            land='bh:Panasonic_ERJP08'+('_manual' if dnp else '')
        return self.add(tag,'R',value,mk,pn,land,
                        (note if custom else 'Yageo part sheet p1. '+note),'1a 2a',[a,b],dnp)

    def cap(self,tag,spec,a,b,dnp=False):
        from catalog import CAPS
        size,val,mk,pn,notes = CAPS[spec]
        land=f'Capacitor_SMD:C_{size}_{METRIC[size]}Metric'
        if pn in ('C1210J155K1RACAUTO','C0805J104K1RACAUTO'):
            land=f'bh:KEMET_C_{size}_FO'
            notes+=' and p13 Table 3B, flexible termination level B'
        elif pn in ('C1206C222JAGACTU','C1206C102KGRACTU'):
            land='bh:KEMET_C_1206_B'
            notes+=(' and C1003 p12' if spec=='SNUB' else ' and C1010 p9')+', Table 3 level B'
        return self.add(tag,'C',val,mk,pn,land,notes,'1a 2a',[a,b],dnp)

    def bypass(self,tag,rail=V,ref=G,spec='100n'):
        return self.cap('C'+tag,spec,rail,ref)

    def testpoint(self,tag,net):
        return self.add(tag,'TP',net,'PCB','TEST_PAD','TestPoint:TestPoint_Pad_D1.0mm',
                        'No reference, design decision','TPa',[net])


def circuit(upto=None):
    from bridge import phase
    c = Circuit()
    for i,leg in enumerate(LEGS,1):
        phase(c.block(leg,i))
        if upto == leg:
            return c
    from supply import supplies
    supplies(c)
    from link import link
    link(c)
    from safety import safety
    safety(c)
    from feedback import feedback
    feedback(c)
    from network import network
    network(c)
    from module import module
    module(c)
    return c
