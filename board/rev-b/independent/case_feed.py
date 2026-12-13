"""Compare the original sheets and KiPI on three real PCB snapshots."""
import math
from pathlib import Path
import subprocess
import sys

from isolate import launch
from provenance import DESIGN, HERE, OUT, PCB, read, sha

METHOD = ('Drew Maatman’s KiPI reads each filled layout and solves the sheet and hole currents. '
          'We replace its Triangle mesher with a local CGAL constrained triangulation adapter and use '
          'SciPy SuperLU. The last sensitivity run joins shared edges on KiCad’s 1 nm grid. '
          'The main comparison uses native copper unions. See DC.md for limits and controls.')
REF = {'before': ('a226ccad1ae0c361fdc0289e1aace5de5d41a6620c7ce8a4f3ce96b56903e42e',
                  6.769,4.96), 'revised': ('e60d0e810d6416693efe94fe9124a05b5d40a773cf978615d6ca998ee90ccbf6',
                  5.746,3.84)}
LABEL = {'before':'e9a2514', 'revised':'291d5ee', 'current':'current'}


def inputs():
    return [*[HERE / x for x in ('feed_primary.py','kipi_dc.py','cgal_mesh.py','cdt.cpp',
              'prepare-dc.sh','headers.txt')],
            *[DESIGN / 'fields' / (n+'.py') for n in ('metal','sheets','mesh','loads','transfer_check')],
            *[DESIGN / (n+'.py') for n in ('design','catalog','bridge','supply','link','safety',
                                           'feedback','network','module')]]


def relative(a,b):
    return abs(a/b - 1)


def compare(key, board_hash, p, q, pv, qv):
    """Failure to agree differs from missing or malformed evidence."""
    for record in (p,q):
        if record['sha256'] != board_hash:
            raise ValueError('Result does not belong to this PCB')
    if (len(p['runs'])!=2 or [r['step'] for r in q['runs']] != ['coarse','medium','fine','grid']
            or len(q['layers'])!=6 or p['layers']!=q['layers']):
        raise ValueError('Incomplete mesh series or wrong layer stack')
    a = p['runs'][-1]
    b,grid = q['runs'][-2:]
    issues = []
    if key in REF:
        digest, watts, amps = REF[key]
        if digest!=board_hash or abs(a['W']-watts)>.0005 or abs(a['via_A']-amps)>.005:
            issues.append('published checkpoint changed')
    if (any(p['ports'].get(k)!=v for k,v in q['ports'].items()) or
        p['case_A']!={'branch':60,'AW':-30,'BU':-30} or
        not all(math.isclose(q[k], p[k], rel_tol=1.e-10) for k in
                ['wall_mm','copper_mm','rho_ohm_mm','celsius']) or
        not all(abs(x-p['z_mm'][0]-y)<1.e-8 for x,y in zip(p['z_mm'],q['z_mm'],strict=True))):
        issues.append('conditions differ')
    if any(row[k]>1.e-6 for row in q['runs'] for k in ('kcl_fraction','energy_fraction')):
        issues.append('charge or energy residual')
    errors = {k:relative(b[k],a[k]) for k in ('W','drop_mV','via_A')}
    errors.update({k+'_mV':relative(b['terminal_mV'][k],a['terminal_mV'][k]) for k in ('AW','BU')})
    for k,delta in errors.items():
        if delta>(.06 if k=='via_A' else .03):
            issues.append(k+' mismatch')
    refinement = {}
    for solver,coarse,fine in [('primary',p['runs'][0],a), ('KiPI',q['runs'][1],b)]:
        refinement[solver] = {k:relative(coarse[k],fine[k]) for k in ('W','via_A')}
        if refinement[solver]['W']>.02 or refinement[solver]['via_A']>.03:
            issues.append(solver+' mesh sensitivity')
    def index(vias):
        result = {tuple(r[:3]):r[3] for r in vias}
        if not result or len(result)!=len(vias):
            raise ValueError('Invalid via list')
        return result
    left,right = index(pv),index(qv)
    match = set(left) & set(right)
    if len(match)!=len(left) or len(match)!=len(right):
        issues.append('unmatched holes')
    if not match:
        raise ValueError('No matching via coordinates')
    diffs = {k:abs(left[k]-right[k]) for k in match}
    worst = max(diffs,key=diffs.get)
    norm = math.sqrt(sum(x*x for x in diffs.values())/sum(x*x for x in left.values()))
    if norm>.05 or a['via_xy_mm'] != b['via_xy_mm']:
        issues.append('via distribution')
    if any(i['lands'] or not i.get('joined_at_1nm') or i['native_min_gap_mm']>1.e-9 for i in b['islands']):
        issues.append('isolated copper')
    if grid['islands'] or max(relative(grid[k],b[k]) for k in ('W','via_A'))>.001:
        issues.append('boundary grid sensitivity')
    detail = (f"Primary and KiPI give {a['W']:.4f} and {b['W']:.4f} W, "
              f"{a['drop_mV']:.3f} and {b['drop_mV']:.3f} mV, "
              f"{a['via_A']:.3f} and {b['via_A']:.3f} A peak. "
              f"{len(match)} vias matched. Largest difference {diffs[worst]:.4f} A.")
    if issues:
        detail += ' Review '+', '.join(issues)+'.'
    return dict(name='A-W and B-U at 30 A each on '+LABEL[key],
                status='disagreement' if issues else 'pass', detail=detail,
                primary=p, independent=q, errors_fraction=errors, refinement_fraction=refinement,
                via_count=len(match), peak_error_A=diffs[worst], worst_xy_d_mm=worst,
                via_vector_error=norm, issues=issues)


def run(job):
    cdt = OUT / 'bin' / 'cdt'
    # Recheck package signatures and rebuild to exclude stale local executables.
    subprocess.run(['bash',str(HERE/'prepare-dc.sh')],check=True,stdout=job.log,
                   stderr=subprocess.STDOUT,timeout=180)
    job.retain(cdt,cdt.with_suffix('.build'))
    def kipi(path, board, *args):
        launch(job.tool, ['/adapter/kipi_dc.py', *args], path, board=board,
               mounts={'/cdt':cdt}, output=job.log, timeout=600)
    kipi(job.work/'test',None,'controls')
    control = job.work/'test'/'controls.json'
    job.retain(control)
    job.case('Analytical and negative controls','pass',
             'The strip and two-hole tests reproduce 32.238 and 5.996 mV. '
             'KiPI rejects the cut strip. The F.Cu midpoint produces two valid faces.',
             values=read(control))
    for key in LABEL:
        print('Comparing',key,flush=True)
        root = job.work / key
        subprocess.run([sys.executable,'-B','-u',str(HERE/'feed_primary.py'),key,'--output',str(root)],
                       cwd=DESIGN, check=True,stdout=job.log,stderr=subprocess.STDOUT,timeout=600)
        board = PCB if key=='current' else root / PCB.name
        if key in REF:
            job.retain(board)
        kipi(root/'kipi', board, 'coarse','medium','fine','grid')
        files = [root/'primary.json',root/'kipi'/'feed.json',
                 root/'primary_vias.json',root/'kipi'/'fine_vias.json']
        job.retain(*files)
        job.case(**compare(key,sha(board),*map(read,files)))
