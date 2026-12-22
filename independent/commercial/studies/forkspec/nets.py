"""Check that the wires the copy cuts are the only ones there, on the maker's own board files, and that the new parts fit by area. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.forkspec.nets        (from independent/commercial; a few seconds; writes nets.json and parts.csv)
Reads vendor/moteus/hw (commit dfd74db, Apache-2.0). Sizes are from data sheets unless marked estimate; the margin round each part is ours (0.25 mm a side)."""
import csv, json
from pathlib import Path
from ..schematics import netlist as N
HERE = Path(__file__).resolve().parent; HW = HERE.parents[1] / 'vendor/moteus/hw'
FILE = dict(c1='c1/r1.2/moteus_c1.kicad_pcb', x1='x1/r1/moteus_x1.kicad_pcb')
# Every pin on each net that the copy cuts or listens to. A pin missing here means a branch we did not know about.
WANT = dict(
    c1={'MOTOR_HIZ': {('U3', '4'), ('U4', '35'), ('U4', '37'), ('U4', '39')}, 'MOTOR_ENABLE': {('U3', '3'), ('U4', '30')}, 'AS5047_CS': {('U3', '19'), ('U6', '1')}},
    x1={'MOTOR_HIZ': {('U4', '4'), ('U5', '33'), ('U5', '35'), ('U5', '37')}, 'MOTOR_ENABLE': {('U4', '3'), ('U5', '31')}, 'AS5047_CS': {('U4', '19'), ('U7', '5')}})
CPU, FAULT, FAMILY = dict(c1='U3', x1='U4'), dict(c1=('U4', '25'), x1=('U5', '26')), dict(c1=('22', '24'), x1=('22', '24'))
AREA = dict(c1=(38.0 * 38.0, dict(F=784, B=448)), x1=(56.0 * 56.0, dict(F=1662, B=836)))        # courtyard sums measured from the maker's board file
def pins(board, name): return {(r, p.split(':')[0]) for r, p, _ in board.on(board.find(name))}
def differ(board, want): return {n: sorted(pins(board, n) ^ w) for n, w in want.items() if pins(board, n) != w}
# block, part, how many, body mm x mm, source
PARTS = [('stop', 'SN74LVC1G17 Schmitt buffer, SOT-23-5', 1, 2.9, 2.8, 'SCES351Y p.1'), ('stop', 'SN74HCS74 latch, WQFN-14', 1, 3.0, 2.5, 'SCLS782D p.1'), ('stop', 'SN74HCS08 four AND gates, WQFN-14', 1, 3.0, 2.5, 'SCLS778D p.1'),
         ('stop', 'BZX84C5V1 zener, SOT-23', 1, 3.0, 2.5, 'estimate'), ('stop', '10 k input resistor, 1206', 1, 3.2, 1.6, 'estimate'), ('stop', 'small resistors and capacitors, 0402', 8, 1.0, .5, 'estimate'),
         ('stop', 'four-pin JST GH connector', 1, 8.25, 5.6, 'width JST GH p.3; depth from the six-pin part on x1 (68.5 mm2 with 10.75 mm)'),
         ('inline', 'INA296A2 amplifier, SOT-23-8', 3, 2.9, 2.8, 'SBOSA04D p.1'), ('inline', 'capacitor, 0402', 3, 1.0, .5, 'estimate'),
         ('diodes', 'V10P10 power diode, TO-277A', 3, 6.65, 4.8, 'Vishay 89006 p.4'), ('diodes', 'MBR1H100SF diode, SOD-123FL', 6, 3.6, 1.65, 'onsemi MBR1H100SF p.4; length estimate'), ('diodes', '10 ohm, 0402', 6, 1.0, .5, 'estimate')]
def area(block): return round(sum(n * (a + .5) * (b + .5) for k, _, n, a, b, _ in PARTS if k == block), 1)
def main():
    out = {}
    for b, f in FILE.items():
        B = N.kicad_pcb(HW / f); size, used = AREA[b]
        out[b] = dict(parts=len(B.parts), unknown_branches=differ(B, WANT[b]), fault_net=sorted(pins(B, B.pin(*FAULT[b]).split('/')[-1])), free_top_mm2=round(size - used['F']), free_bottom_mm2=round(size - used['B']))
    out['new_mm2'] = {k: area(k) for k in ('stop', 'inline', 'diodes')}
    (HERE / 'nets.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
    with (HERE / 'parts.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow('block part count body_x_mm body_y_mm size_from'.split()); w.writerows(PARTS)
if __name__ == '__main__': main()
