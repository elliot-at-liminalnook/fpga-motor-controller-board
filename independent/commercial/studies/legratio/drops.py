"""The project's 20 landings with its heavy motor, read from the pinned commit. Cut down from studies/revenew/five.py. SPDX-License-Identifier: MIT"""
import csv, gzip, io, subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
PIN = '0058b8ec1c68fe114283521ef4935cce0ad97ad7'; ROOT = Path(__file__).resolve().parents[4]; F = float


@lru_cache(None)
def table(name):
    d = subprocess.run(['git', '-C', str(ROOT), 'show', f'{PIN}:reve/evidence/{name}'], check=True, capture_output=True).stdout
    return list(csv.DictReader(io.StringIO((gzip.decompress(d) if name.endswith('.gz') else d).decode())))


@lru_cache(None)
def rows(): return [r for r in table('land_confirmation-runs.csv.gz') if r['motor'] == 'M83' and r['gear'] == '12']


@lru_cache(None)
def law(): return {(r['motor'], r['gear']): (F(r['frequency']), F(r['zeta'])) for r in table('land_confirmation-groups.csv')}


def setup(rs, gear, rotor=1.):
    """Plant inputs with the gear ratio and rotor inertia replaced. The leg's own control setting is the project's for that ratio, or its 12:1 one."""
    g = lambda k: np.array([F(r[k]) for r in rs]); w, z = law().get(('M83', f'{gear:g}'), law()['M83', '12'])
    return dict(body=g('body_kg'), foot=g('foot_kg'), reflected=rotor * g('inertia') * (gear / g('lever'))**2, floor=g('floor_N_m'), damper=g('damper'), drag=8., entry=g('entry'), speed=g('speed'),
                push=g('coefficient') * gear / g('lever'), nominal=g('force_per_A') * gear / g('gear'), rate=w, damping=z, offset=g('noise'))
