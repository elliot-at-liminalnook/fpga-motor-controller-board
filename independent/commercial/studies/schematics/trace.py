#!/usr/bin/env python3
"""Follow the power-off nets on each published open drive and say what an outside wire can reach.

    ../../bin/light python3 -B trace.py          (writes boards.json)

Boards with a parseable design file are traced by script. Boards published only as PDF are listed in
by_eye.json: a person or model read the drawing, and the tests check only that the named labels are on the page.
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import netlist

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]
HW = TOP / 'vendor/moteus/hw'
RAW = TOP / 'data/raw/schematics'
CONNECTOR = re.compile(r'^(SWD|J\d|P\d|PROG|M1$|AUX|CN|H\d)', re.I)
# file, gate-enable net, all-off net (None when the PWM pins do it), reset net, processor ref, driver ref
SCRIPTED = {
    'moteus r4.3': (HW / 'controller/r4.3/controller.sch', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'moteus r4.5': (HW / 'controller/r4.5/controller.sch', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'moteus r4.8': (HW / 'controller/r4.8/controller.sch', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'moteus r4.11': (HW / 'controller/r4.11/controller.sch', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'moteus n1 r1.3': (HW / 'n1/r1.3/moteus_n1.sch', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'moteus c1 r1.2': (HW / 'c1/r1.2/moteus_c1.kicad_pcb', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'moteus x1 r1': (HW / 'x1/r1/moteus_x1.kicad_pcb', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'moteus r5 (repository head)': (HW / 'r5/moteus_r5.kicad_pcb', 'MOTOR_ENABLE', 'MOTOR_HIZ', 'NRST'),
    'VESC 4.12': (RAW / 'vesc4.kicad_pcb', 'EN_GATE', None, 'NRST'),
    'Cheap FOCer 2': (RAW / 'cfoc2.kicad_pcb', 'EN_GATE', None, 'NRST'),
    'Mini Cheetah driver V4': (RAW / 'hkc4.sch', 'ENABLE', 'ENABLE', 'NRST'),
    'ODRI micro driver v2 (axis A)': (RAW / 'udriver2.sch', 'A.EN_GATE', None, 'RESET#'),
}
DRIVER = re.compile(r'DRV8\d\d\d', re.I)
MCU = re.compile(r'STM32|TMS320', re.I)
GROUND = {'GND', 'V-', 'PGND'}


def pulldowns(b, net):
    return [f'{r} {b.parts[r]}' for r, _ in b.nets[net] if r.startswith('R') and any(n.split('/')[-1] in GROUND for n in b.through(r, net))]


def pullups(b, net):
    return [f'{r} {b.parts[r]}' for r, _ in b.nets[net] if r.startswith('R') and any(re.match(r'\+?(VCC|3V3|3V|5V)$', n.split('/')[-1]) for n in b.through(r, net))]


def look(b, name):
    net = b.find(name)
    on = b.on(net)
    other = [(r, p, v) for r, p, v in on if not DRIVER.search(v) and not MCU.search(v)]
    return dict(net=net, processor=[f'{r}.{p}' for r, p, v in on if MCU.search(v)],
                driver=[f'{r}.{p}' for r, p, v in on if DRIVER.search(v)],
                connector_pins=[f'{r}.{p}' for r, p, _ in other if CONNECTOR.match(r)],
                pulldowns=pulldowns(b, net), pullups=pullups(b, net),
                other=[f'{r}.{p} {v}'.strip() for r, p, v in other if not CONNECTOR.match(r)])


def classify(row):
    """Least change that gives an outside signal control without the processor program taking part."""
    if row['enable']['connector_pins'] or (row['all_off'] or {}).get('connector_pins'):
        return 'enable on a connector'
    if row['reset']['connector_pins']:
        return 'reset on a connector'
    if row['reset']['other']:
        return 'one wire to reset'
    return 'supply interruption only'


def trace(path, en, off, rst):
    b = netlist.load(path)
    row = dict(file=str(path.relative_to(TOP)), enable=look(b, en), all_off=look(b, off) if off else None, reset=look(b, rst))
    row['least_change'] = classify(row)
    return row


def main():
    out = {k: trace(*v) for k, v in SCRIPTED.items()}
    (HERE / 'boards.json').write_text(json.dumps(out, indent=1) + '\n')
    for k, r in out.items():
        print(f"{k:32} {r['least_change']:24} EN {r['enable']['processor']}->{r['enable']['driver']} down {r['enable']['pulldowns']} up {r['enable']['pullups']} "
              f"other {r['enable']['other']} | reset {r['reset']['connector_pins'] or r['reset']['other']}")


if __name__ == '__main__':
    main()
