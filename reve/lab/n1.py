"""Inspect a read-only vendor example. No layout generation or firmware execution.

The archived comparison followed KiCad references. N1 uses Autodesk EAGLE.
Check the XML schematic's pin-to-package map against all declared contacts
and a separate transcription of the two ICs' manufacturer pin tables.
"""
import argparse
from collections import defaultdict
from hashlib import sha1, sha256
import json
from pathlib import Path
import subprocess as sp
from xml.etree import ElementTree as XML

from revc.tools.reference import REV, LOC, TREE
from .records import ROOT, EVIDENCE, check, receipt, compare, csv_text
from .sources import CACHED

FOLDER = CACHED/'mj'
PREFIX = 'https://raw.githubusercontent.com/mjbots/moteus/'+REV+'/hw/n1/'
PINS = {
    # ST DS12288 Rev 6, p. 49 Fig. 5, STM32G474CEU6 UFQFPN48, top.
    # TI SLVSDY6A, pp. 6-7 DRV8353S RTA, 40-pin, top. Pin names
    # here follow EAGLE pin aliases, with TI terms retained separately.
    # net              ST terminal and pad      TI symbol, package pad, TI name
    'MOTOR_ENABLE': ('PC14-OSC32_IN', 3, [('ENABLE', 31, 'ENABLE')]),
    'MOTOR_HIZ': ('PC15-OSC32_OUT', 4, [('INLA',33,'INLA'),('INLB',35,'INLB'),
                                      ('INLC',37,'INLC')]),
    'MOTOR1': ('PA0',8,[('INHA',32,'INHA')]),
    'MOTOR2': ('PA1',9,[('INHB',34,'INHB')]),
    'MOTOR3': ('PA2',10,[('INHC',36,'INHC')]),
    'MOTOR_FAULT': ('PB13',26,[('FAULT',26,'nFAULT')]),
    'DRV8323_MOSI': ('PC13',2,[('MOSI',28,'SDI')]),
    'DRV8323_MISO': ('PC11',40,[('MISO',27,'SDO')]),
    'DRV8323_CS': ('PB0',17,[('CS',30,'nSCS')]),
    'DRV8323_SCLK': ('PC10',39,[('SCLK',29,'SCLK')]),
}
EXTRAS = {'MOTOR_FAULT':('R26','P$2'), 'DRV8323_MISO':('R25','P$2')}
MODELS = {'U3':('STM32G474CEU6','QFN50P700X700X60-49N'),
          'U7':('DRV8353S','WQFN-40')}
VERIFY = {'drv8353.pdf':'8bb3a1d29ec9ea079d0ef452a2a0c614511f37575756b11a03646d8a82ed758c',
          'stm32g474re.pdf':'b018e20dbe34b63a43e49365518b186ef0e0e8e899deeabc1c9f53a3a10c1add'}


def tree():
    path = LOC/'moteus-tree.json'
    raw = path.read_bytes()
    check(sha256(raw).hexdigest()==TREE, 'unverified GitHub tree')
    data = json.loads(raw)
    check(data['sha']==REV and not data['truncated'], 'incomplete tree')
    return {r['path']:r for r in data['tree'] if r['type']=='blob'}


def raw_source(name, index, acquire=False):
    file = FOLDER / name.replace('/','__')
    meta = index['hw/n1/'+name]
    check(0 < meta['size'] < 1_000_000, name)
    if file.exists():
        check(not file.is_symlink() and file.stat().st_size==meta['size'], name)
        raw = file.read_bytes()
    elif acquire:
        raw = sp.check_output(['curl','-qfsS','--proto','=https','--max-time','60',
                              '--max-filesize','1000000',PREFIX+name])
    else:
        raise FileNotFoundError(file)
    obj = b'blob '+str(len(raw)).encode()+b'\0'+raw
    check(len(raw)==meta['size'] and sha1(obj).hexdigest()==meta['sha'], 'blob '+name)
    if not file.exists() and acquire:
        FOLDER.mkdir(exist_ok=True,parents=True)
        with file.open('xb') as f:
            f.write(raw)
    return raw


def xml(raw):
    # EAGLE exports a DTD reference. Parse only the literal tree, offline.
    raw = raw.replace(b'<!DOCTYPE eagle SYSTEM "eagle.dtd">',b'')
    check(b'<!DOCTYPE' not in raw and b'<!ENTITY' not in raw, 'XML declarations')
    root = XML.fromstring(raw)
    check(root.tag=='eagle',root.tag)
    return root


def schematic(root):
    """Resolve every physical pin. A supply symbol has no package."""
    devs = {}
    for lib in root.findall('.//libraries/library'):
        for fam in lib.findall('./devicesets/deviceset'):
            for d in fam.findall('./devices/device'):
                key = lib.get('name'),fam.get('name'),d.get('name')
                check(key not in devs, key)
                pins = {}
                for c in d.findall('connects/connect'):
                    p = c.get('gate'),c.get('pin')
                    check(p not in pins,p)
                    pins[p] = c.get('pad').split()
                devs[key] = d.get('package'),pins
    parts = {r.get('name'):(r.get('library'),r.get('deviceset'),r.get('device'))
             for r in root.findall('.//parts/part')}
    pins = defaultdict(set)
    contacts = defaultdict(set)
    for net in root.findall('.//nets/net'):
        name = net.get('name')
        for ref in net.findall('.//pinref'):
            part, pin, gate = ref.get('part'),ref.get('pin'),ref.get('gate')
            family = parts[part]
            padset, maps = devs[family]
            if padset is None:
                continue
            pins[name].add((part,pin))
            for pad in maps[gate,pin]:
                contacts[name].add((part,pad))
    return parts, pins, contacts


def physical(root):
    elements = {i.get('name'):(i.get('value'),i.get('package'))
                for i in root.findall('.//elements/element')}
    contacts = defaultdict(set)
    nets = {}
    for signal in root.findall('.//signals/signal'):
        name = signal.get('name')
        for e in signal.findall('contactref'):
            key = e.get('element'),e.get('pad')
            check(key not in nets, 'contact appears twice '+str(key))
            nets[key] = name
            contacts[name].add(key)
    return elements,contacts


def independent(name,pins,contacts):
    p,k,driver = PINS[name]
    symbols = {('U3',p)} | {('U7',q) for q,_,_ in driver}
    pads = {('U3',str(k))} | {('U7',str(n)) for _,n,_ in driver}
    if name in EXTRAS:
        symbols.add(EXTRAS[name])
        pads.add(EXTRAS[name])
    check(pins==symbols, f'{name} labels {pins ^ symbols}')
    check(contacts==pads, f'{name} contacts {contacts ^ pads}')


def audit(s,b):
    parts,pins,sv = schematic(s)
    devices,physical_nets = physical(b)
    check(sv==physical_nets,'schematic and layout differ on '+
          str([k for k in sv.keys()|physical_nets.keys() if sv.get(k)!=physical_nets.get(k)]))
    for ref,(model,package) in MODELS.items():
        check(parts[ref][1]==model and devices[ref]==(model,package), 'package '+ref)
    rows = []
    for name,(io,pad,targets) in PINS.items():
        independent(name,pins[name],physical_nets[name])
        for old,number,label in targets:
            rows.append(dict(net=name,controller=io,pad_U3=pad,driver=label,pad_U7=number,
                            symbol=old,other='/'.join(EXTRAS.get(name, ()))))
    counts = dict(nets=len(sv), contacts=sum(map(len,sv.values())), parts=len(devices),
                  audited_control_nets=len(PINS), driver_pins=len(rows))
    check(counts==dict(nets=104, contacts=617, parts=192, audited_control_nets=10,
                       driver_pins=12), counts)
    return counts,rows


def run(record=False,acquire=False):
    index = tree()
    sources = {}
    matched = []
    for prefix in ('', 'r1.3/'):
        roots = []
        for ext in ('sch','brd'):
            name = prefix+'moteus_n1.'+ext
            body = raw_source(name,index,acquire)
            sources[name] = dict(source=PREFIX+name,sha256=sha256(body).hexdigest())
            roots.append(xml(body))
        matched.append(audit(*roots))
    for path in ('DESIGN.md','pinout.txt'):
        body = raw_source(path,index,acquire)
        sources[path] = dict(source=PREFIX+path,sha256=sha256(body).hexdigest())
    check(matched[0]==matched[1], 'different control connections by revision')
    for part, expected in VERIFY.items():
        file = ROOT/'docs/datasheets/revc'/part
        check(sha256(file.read_bytes()).hexdigest()==expected,part)
    counts,rows = matched[0]
    path = EVIDENCE/'n1-control.csv'
    compare(path,csv_text(rows),record)
    receipt('n1',[__file__,'revc/tools/reference.py'],
            dict(project='mjbots/moteus, mjbots Robotic Systems LLC and contributors',
                 license='Apache-2.0', commit=REV, tree_sha256=TREE,
                 inspected=sources, IC_sheets=VERIFY, per_copy=counts,
                 scope='EAGLE declared connections. No copper continuity or shutdown proof.'),
            record,[path])
    print(counts, 'per copy. Control contacts matched. No connector on these nets.')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fetch',action='store_true')
    ap.add_argument('--record',action='store_true')
    opts = ap.parse_args()
    run(opts.record,opts.fetch)
