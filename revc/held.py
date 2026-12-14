"""Read-only test article for the Revision C evaluation platform.

Read the sealed XML netlist and KiCad board independently. Never execute an
archive member or import a board generator. Retain all source identities.
"""
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import file_digest, sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EVIDENCE = HERE / 'evidence'
WORK = HERE / 'out'
OUTER = 'ee066499d410472d3a0d38c2bf21b45935e8e919d3682d9b62e8363a4b626c67'
INNER = '00381bf9d8ec8c7447da411b55bab3c8e160624ffb09b37a10941b5be3a26e93'
PCB = 'e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6'
NAME = f'RevB-H-checkpoint-HOLD-{INNER[:12]}-{OUTER[:12]}.zip'
ARCHIVE = ROOT/'board/rev-b/out/checkpoint'/NAME
LOCATIONS = HERE/'reference/held-locations.cst.txt'
HDL = tuple(ROOT/p for p in (
    'revb/rtl/pair.sv', 'revb/rtl/correction.sv', 'revb/rtl/support_guard.sv',
    'revb/rtl/loaded_pair.sv', 'revb/rtl/event.sv', 'fpga/dual/rtl/foc_core2.v',
    'fpga/dual/rtl/mul_dsp.v', 'fpga/trial/rtl/pwm3.v', 'fpga/trial/rtl/sin1024.hex'))
LEGS = ('AU','AV','AW','BU','BV','BW')


class Mismatch(ValueError):
    """A required reference, connection or source is inconsistent."""


def need(ok, message):
    if not ok:
        raise Mismatch(message)


def digest(path):
    with Path(path).open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def data_hash(blob):
    return sha256(blob).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n'


def table(data):
    return list(csv.DictReader(StringIO(data.decode('utf-8'))))


def checkpoint(path=ARCHIVE):
    need(digest(path) == OUTER, 'Wrong checkpoint. See board/rev-b/HANDOVER.md.')
    return ZipFile(path)


def insert(d, key, value, where):
    need(key not in d, f'Duplicate {where} {key}')
    d[key] = value


def by_pin(rows, keys=('ref','pin')):
    out = {}
    for r in rows:
        insert(out, tuple(r[k] for k in keys), r, 'table contact')
    return out


def pcb_pins(board):
    """A narrow reader for the pinned KiCad 10 text format.

    Each named pad must carry exactly one explicit net. Preserve multiple
    pads per pin, for example the Ethernet shield. Fail on a changed format.
    """
    text = board.decode('utf-8')
    need(text.startswith('(kicad_pcb\n\t(version 20260206)'), 'Unreviewed KiCad format')
    blocks = text.split('\n\t(footprint ')[1:]
    need(len(blocks) == 1177, 'Footprint count')
    refs, nets, counts = set(), {}, Counter()
    total = 0
    for block in blocks:
        contents, end, _ = block.partition('\n\t)')
        need(end, 'Footprint delimiter')
        matches = re.findall(r'\n\t\t\(property "Reference" "([^"]+)"', contents)
        need(len(matches) == 1 and matches[0] not in refs, 'Footprint reference')
        ref = matches[0]
        refs.add(ref)
        for pad in contents.split('\n\t\t(pad ')[1:]:
            total += 1
            pin = re.match(r'"([^"]*)" ', pad)
            need(pin is not None, f'Unexpected pad {ref}')
            number = pin[1]
            names = re.findall(r'\n\t\t\t\(net "([^"]+)"\)', pad.partition('\n\t\t)')[0])
            need(len(names) == int(bool(number)), f'Pad net {ref}.{number}')
            if not number:
                continue
            key = (ref, number)
            counts[key] += 1
            name = names[0]
            need(nets.setdefault(key, name) == name, f'Split pad {key}')
    need(total == 5230 and counts.total() == 4054, 'Pad population')
    return nets, counts


def xml_pins(xml):
    data = ET.fromstring(xml)
    nets, names = {}, set()
    for net in data.findall('nets/net'):
        name = net.attrib['name']
        need(name not in names, f'Duplicate net {name}')
        names.add(name)
        for node in net.findall('node'):
            attr = node.attrib
            insert(nets, (attr['ref'], attr['pin']), name, 'schematic contact')
    need(len(nets) == 4053 and len(names) == 824 and
         sum(n.startswith('unconnected-') for n in names) == 154, 'Schematic coverage')
    return nets


def normalized(name):
    return 'NC' if name.startswith('unconnected-') else name


def reconcile(xml, pcb, counts, connections, qualification):
    pins = by_pin(qualification)
    rows = by_pin(connections, ('Ref','Pin'))
    need(xml.keys() == pcb.keys() == pins.keys() == rows.keys(), 'Different contact lists')
    identities = {}
    for key, name in xml.items():
        qualified, row = pins[key], rows[key]
        need(name == pcb[key] == qualified['raw_net'], f'Pin disagreement {key}')
        need(normalized(name) == row['Net'], f'Export disagreement {key}')
        need(int(qualified['pads']) == counts[key], f'Physical count {key}')
        need(identities.setdefault(key[0], row['Part']) == row['Part'], f'Identity {key}')
    return identities


def locations(data):
    pins = {}
    for line in data.decode().splitlines():
        if line.startswith('//') or not line.strip():
            continue
        match = re.fullmatch(r'IO_LOC "(\w+)" (\w+);', line)
        need(match is not None, 'Location syntax')
        insert(pins, match[1], match[2], 'port')
    need(len(pins) == len(set(pins.values())) == 65, 'Location population')
    need(pins.pop('CLK_SOM') == 'E2', 'Oscillator changed')
    return pins


@dataclass
class Article:
    revision: dict
    # Named pin numbers are strings, including mechanical tabs.
    nets: dict
    mpn: dict
    modules: list
    contacts: dict
    loc: dict
    scan: list

    def pin(self, part, n):
        return normalized(self.nets[(part,str(n))])


def read(path=ARCHIVE):
    sources = {}
    def take(archive, name):
        data = archive.read(name)
        sources[name] = data_hash(data)
        return data

    with checkpoint(path) as z:
        stamp = json.loads(take(z, 'CHECKPOINT.json'))
        need(stamp['board_sha256'] == PCB and stamp['archive_sha256'] == INNER, 'Wrong design')
        member = z.read(stamp['archive'])
        need(data_hash(member) == INNER, 'Inner archive hash')
        qual = table(take(z, 'qualification/pins.csv'))
        contacts = by_pin(table(take(z, 'qualification/evidence/module-check.csv')))
        evidence = json.loads(take(z, 'qualification/evidence/module-check.json'))
    with ZipFile(BytesIO(member)) as a:
        board = take(a, 'source/RevB-H.kicad_pcb')
        need(data_hash(board) == PCB, 'Circuit board hash')
        xml = xml_pins(take(a, 'assembly/netlist.xml'))
        pads, counts = pcb_pins(board)
        parts = reconcile(xml, pads, counts, table(take(a, 'assembly/connections.csv')), qual)
        modules = table(take(a, 'assembly/module-pins.csv'))
        scan = table(take(a, 'assembly/scan-order.csv'))
    loc = LOCATIONS.read_bytes()
    need(not evidence['errors'] and evidence['board_sha256'] == PCB and
         sources['assembly/module-pins.csv'] == evidence['map_sha256'] and
         data_hash(loc) == evidence['constraints_sha256'], 'Wrong module evidence')
    sources.update({str(p.relative_to(ROOT)):digest(p)
                    for p in (LOCATIONS, *HDL, ROOT/'revb/profiles.json',
                              ROOT/'revb/evidence/sensor-routes.json')})
    info = dict(export_revision=stamp['export_commit'], board_sha256=PCB,
                archive_sha256=INNER, checkpoint_sha256=OUTER, inputs=sources,
                contacts=len(xml), named_pads=counts.total(), parts_and_lands=len(parts))
    return Article(info, xml, parts, modules, contacts, locations(loc), scan)


if __name__ == '__main__':
    print(canonical(read().revision))
