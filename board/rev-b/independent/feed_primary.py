"""Repeat the original positive-feed calculation on the identified board."""
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from provenance import DESIGN, PCB, OUT, save, sha
sys.path.insert(0, str(DESIGN / 'fields'))
import metal
from loads import links, loads
from sheets import Network, Process

# The original two checkpoints in fields/FEED.md must remain reproducible.
HISTORY = {
    'before': ('e9a251477492f507ddeaa20f3119c6eaa5364455',
               'a226ccad1ae0c361fdc0289e1aace5de5d41a6620c7ce8a4f3ce96b56903e42e'),
    'revised': ('291d5eeb376c3a93f4ceb81da7fcafb497303ee7',
                'e60d0e810d6416693efe94fe9124a05b5d40a773cf978615d6ca998ee90ccbf6')
}


def prepare(name, folder):
    folder.mkdir(exist_ok=True, parents=True)
    if name == 'current':
        board = PCB
    else:
        commit, expected = HISTORY[name]
        board = folder / PCB.name
        data = subprocess.check_output(['git', '-C', str(DESIGN), 'show',
                                        commit + ':board/rev-b/kicad/' + PCB.name])
        board.write_bytes(data)
        assert sha(board) == expected
    return board


def run(name, folder, board):
    metal.run(board, folder)
    material = Process()
    case = loads('LINK')['far60']
    ports = {key: pins[0] for key, pins in links('LINK').items()}
    assert case == {'branch': 60., 'AW': -30., 'BU': -30.}
    data = metal.Cache(folder / 'metal.zip', board).read('LINK')
    runs = []
    for h in (.14, .07):
        start = time.monotonic()
        net = Network(data, links('LINK'), h)
        sol = net.compile(material).solve(case)
        sol.summary()  # Retain the primary energy, component and conservation tests.
        peak = abs(sol.barrel).max(axis=1)
        idx = int(np.argmax(peak * (net.diam < 1.)))
        row = dict(h_mm=h, nodes=int(net.size), W=sol.watts,
                   drop_mV=sol.drop, via_A=peak[idx], via_xy_mm=net.xy[idx].tolist(),
                   terminal_mV={k: sol.port['branch']-sol.port[k] for k in ('AW','BU')},
                   barrel_W=sol.barrel_w.sum())
        runs.append(row)
        print(name, 'primary', round(time.monotonic()-start, 2), 's', row, flush=True)
        if h == .07:
            # Match physical locations, not IDs assigned by different readers.
            save(folder / 'primary_vias.json', [[*xy, d, i]
                for xy, d, i in zip(net.xy, net.diam, peak) if d < 1.])
        del sol, net
    save(folder / 'primary.json', dict(sha256=sha(board), ports=ports,
         case_A=case, rho_ohm_mm=material.rho*.001, copper_mm=material.foil,
         wall_mm=material.wall, celsius=material.celsius, z_mm=metal.Z.tolist(),
         layers=metal.LAYERS, copper_mm2=[p.area for p in data.layers], runs=runs))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('key', choices=[*HISTORY,'current'])
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    work = args.output or OUT / 'feed' / args.key
    run(args.key, work, prepare(args.key, work))
