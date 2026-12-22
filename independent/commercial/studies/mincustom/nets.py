"""What reaches the gate driver and the debug connector on five moteus boards, read from the maker's own schematics.

    bin/light python3 -B -m studies.mincustom.nets      (from independent/commercial, about 6 s)

KiCad boards are copied to build/ first, because kicad-cli may write beside a schematic. Vendor files stay untouched.
Reads printed connections only. It does not trace copper or a delivered board. Writes nets.json.
"""
import json, os, re, shutil, subprocess, xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
HW = ROOT / 'vendor/moteus/hw'; WORK = ROOT / 'build/mincustom/nets'
WANT = re.compile(r'(NRST|MOTOR_ENABLE|MOTOR_HIZ|MOTOR[123])$')
EAGLE = {'n1 r1.3': 'n1/r1.3/moteus_n1.sch', 'r4.11': 'controller/r4.11/controller.sch'}


def kicad(board):
    d = WORK / board; shutil.rmtree(d, ignore_errors=True); shutil.copytree(HW / board, d)
    out = WORK / f'{board}.xml'
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(out), str(d / f'moteus_{board}.kicad_sch')],
                   check=True, capture_output=True, env=os.environ | {'XDG_CONFIG_HOME': str(WORK / 'cfg')})
    r = ET.parse(out).getroot(); val = {c.get('ref'): c.findtext('value') for c in r.find('components')}
    return {n.get('name').split('/')[-1]: sorted((val[x.get('ref')], x.get('ref'), x.get('pin')) for x in n)
            for n in r.find('nets') if WANT.search(n.get('name'))}


def eagle(path):
    r = ET.parse(HW / path).getroot(); val = {p.get('name'): p.get('value') or p.get('deviceset') for p in r.iter('part')}; nets = {}
    for n in r.iter('net'):
        if WANT.search(n.get('name')): nets.setdefault(n.get('name'), set()).update((val[p.get('part')], p.get('part'), p.get('pin')) for p in n.iter('pinref'))
    return {k: sorted(v) for k, v in nets.items()}


def summary(nets):
    chip = lambda v: v.startswith('STM32'); drv = lambda v: v.startswith('DRV83')
    row = {}
    for name in ('MOTOR_ENABLE', 'MOTOR_HIZ', 'MOTOR1', 'MOTOR2', 'MOTOR3'):
        if name in nets: row[name + ' reaches only processor and driver'] = all(chip(v) or drv(v) for v, *_ in nets[name])
    row['reset reaches processor'] = any(chip(v) for v, *_ in nets['NRST'])
    row['reset reaches debug connector, pin'] = next((p for v, r, p in nets['NRST'] if r.startswith('SWD')), None)
    row['reset capacitor'] = next((v for v, r, p in nets['NRST'] if r.startswith('C')), None)
    row['anything else on reset'] = [r for v, r, p in nets['NRST'] if not (chip(v) or r.startswith(('SWD', 'C')))]
    return row


def drawn(board):
    """Labels on the maker's pinout drawing beside the debug connector. Text elements only: a plain search of the file also hits letters inside embedded pictures."""
    r = ET.parse(ROOT / f'vendor/moteus/docs/reference/{board}/moteus-{board}-pinout.svg').getroot()
    words = [''.join(t.itertext()).strip() for t in r.iter('{http://www.w3.org/2000/svg}text')]
    i = words.index('SWDIO'); far = i - 1 if words[i + 1] == 'GND' and words[i + 2] == 'SWCLK' else i + 1      # labels run in pin order, SWCLK GND SWDIO then pin 2
    return dict(names_reset='NRST' in words, has_SWDIO='SWDIO' in words, label_on_pin_2=words[far])


def connector(board):
    """Every net on the debug connector, by pin."""
    if board in EAGLE:
        r = ET.parse(HW / EAGLE[board]).getroot()
        return {p.get('pin'): n.get('name') for n in r.iter('net') for p in n.iter('pinref') if p.get('part') == 'SWD'}
    r = ET.parse(WORK / f'{board}.xml').getroot()
    return {x.get('pin'): n.get('name').split('/')[-1] for n in r.find('nets') for x in n if x.get('ref').startswith('SWD')}


def licence():
    """Licence and copyright notes inside each board's own design files and symbol libraries, and the hash of the repository licence.
    Counts words only. It does not read anyone's terms: SnapEDA's were not examined."""
    import hashlib
    top = ROOT / 'vendor/moteus'; out = {}
    for name, d in dict(c1='c1', x1='x1', r5='r5', n1='n1/r1.3', **{'r4.11': 'controller/r4.11'}).items():
        for p in sorted((HW / d).glob('*')):
            if p.suffix not in ('.kicad_sch', '.kicad_pcb', '.kicad_sym', '.sch', '.brd', '.lbr'): continue
            t = p.read_text(errors='ignore')
            out[f'{name}/{p.name}'] = dict(apache_notes=len(re.findall('Apache', t)), third_party_all_rights_reserved=len(re.findall('(?:Ultra Librarian|Accelerated Designs)[^\n]*', t)),
                                           mentions_SnapEDA=len(re.findall('snapeda', t, re.I)), mentions_moteus_or_mjbots=len(re.findall('moteus|mjbots', t, re.I)))
    return dict(repository_LICENSE_sha256=hashlib.sha256((top / 'LICENSE').read_bytes()).hexdigest(), first_line=(top / 'LICENSE').read_text().split('\n')[1].strip(), files=out)


def report():
    all_nets = {b: kicad(b) for b in ('c1', 'x1', 'r5')} | {k: eagle(p) for k, p in EAGLE.items()}
    pins = {b: connector(b) for b in all_nets}
    pinouts = {b: drawn(b) for b in ('c1', 'x1', 'r5', 'n1', 'r4')}
    fw = [p for p in (ROOT / 'vendor/moteus/fw').glob('*.[ch]*') if 'IWDG' in p.read_text(errors='ignore')]
    return dict(label='read from vendor schematics at the pinned commit', boards={k: summary(v) for k, v in all_nets.items()}, nets=all_nets,
                maker_drawing_labels_on_debug_connector=pinouts, debug_connector_pins=pins, licence=licence(), firmware_files_using_the_independent_watchdog=[p.name for p in fw])


if __name__ == '__main__':
    d = report(); (HERE / 'nets.json').write_text(json.dumps(d, indent=1) + '\n')
    print(json.dumps({k: v for k, v in d.items() if k != 'nets'}, indent=1))
