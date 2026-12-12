"""Cross-check signed static results and tabulate pickup sensitivity on one PCB."""
import argparse
import csv
import hashlib
import math
from pathlib import Path


def report(folder, board):
    sha = hashlib.sha256(board.read_bytes()).hexdigest()
    phases = {f'M{m}{p}' for m in (1, 2) for p in 'ABC'}
    sources = phases | {'brakeA', 'brakeB'}
    focus = {'M1B', 'M2A'}
    enc = {f'ENC{m}{p}' for m in (1, 2) for p in 'ABZ'}
    can = {'CAN_J7', 'CAN_J8'}
    targets = phases | enc | can
    freqs = (.02, .2, 2., 10.)

    def read(name):
        with (folder / (name+'.csv')).open() as f:
            for row in csv.DictReader(f):
                if row['sha256'] != sha or not 0 <= float(row['residual']) < 1e-6:
                    raise ValueError((name, row))
                yield row

    def transfer(name, grid, margin, window, loops):
        data = {}
        for r in read(name):
            k = r['loop'], r['target'], float(r['f_MHz'])
            meta = tuple(float(r[c]) for c in ('h_mm','margin_mm','window_mm','sense_mm','receiver_z_mm','split'))
            v = 100 * complex(float(r['real_nH']), float(r['imag_nH']))
            if (meta != (grid,margin,window,.05,-.5,0) or k in data or
                    not math.isfinite(abs(v)) or not math.isclose(abs(v), float(r['mV_at_100_A_us']), abs_tol=1e-9)):
                raise ValueError((name, k))
            if k[:2] in static and grid == .2:
                if not math.isclose(float(r['dc_transfer_nH']), static[k[:2]], abs_tol=1e-9):
                    raise ValueError(('DC mismatch', name, k))
            data[k] = v
        if data.keys() != {(s,t,f) for s in loops for t in targets for f in freqs}:
            raise ValueError('Incomplete sweep '+name)
        return data

    def baseline(name, loops):
        data = {(r['source'],r['target']):float(r['M_nH']) for r in read(name)
                if float(r['h_mm']) == .2}
        if data.keys() != {(s,t) for s in loops for t in targets}:
            raise ValueError('Incomplete DC sweep '+name)
        return data

    static = baseline('coupling', sources)
    local = transfer('transfer', .2, 12, 20, sources)
    fine = transfer('transfer-check', .16, 12, 30, focus)
    static = baseline('coupling-full', focus)
    whole = transfer('transfer-full', .2, 0, 20, focus)
    print('# Differential magnetic pickup on the routed candidate\n')
    print('Board SHA-256 `'+sha+'`. The signed static terms agreed with the separate DC sweep.')
    print('All voltages below are open-circuit mV per 100 A/µs at a single frequency.')
    print('The four frequencies were 0.02, 0.2, 2 and 10 MHz. No waveform or input filter is assumed.\n')
    print('| Return paths | Receiver | Largest magnitude | Source → receiver | MHz |')
    print('|---|---|---:|---|---:|')
    for label, values in [('12 mm margin, eight sources',local), ('Full board, two sources',whole)]:
        for group, members in [('Shunt',phases),('Encoder',enc),('CAN',can)]:
            key = max((k for k in values if k[1] in members),key=lambda k:abs(values[k]))
            print(f'| {label} | {group} | {abs(values[key]):.3f} | {key[0]} → {key[1]} | {key[2]:g} |')
    print('\n## Sensitivity at matched source, receiver and frequency\n')
    for label, values in [('Local mesh refinement from 0.20 to 0.16 mm with a larger eddy window',fine),
                          ('Extending the 0.20 mm source model to the full board',whole)]:
        diff = {k:abs(v-local[k]) for k,v in values.items()}
        s,t,f = max(diff,key=diff.get)
        print(f'- {label} changed the complex response by up to {max(diff.values()):.3f} mV ({s} → {t}, {f:g} MHz).')
    print('''
Use the full-board results to select probe locations. The local model can
miss distant paths. Only M1B and M2A have full-board forcing, and even
these restrict induced circulating currents to the inner ground plane
within a 20 mm margin. The local refinement cannot establish full-board
convergence. Cable pickup, electric fields, common impedance, actual
current slew and input filtering remain unverified. Check the shunt
signals against independent current measurements and look for encoder
count errors and CAN errors during switching on both axes.''')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('--board', type=Path, default=Path(__file__).resolve().parents[1]/'kicad/dual.kicad_pcb')
    args = p.parse_args()
    report(args.folder, args.board)
