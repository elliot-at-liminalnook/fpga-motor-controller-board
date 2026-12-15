"""Measure the heavy bridge at the trial battery voltages before costing the robot."""
import argparse
from dataclasses import replace, asdict
from collections import Counter
from . import edge_trade as trade, edge_map, edge_dc, edge_check, edge_start, edge_settle
from .baseline import rounded, save, tab
from .held import HERE, WORK, EVIDENCE, canonical, digest, data_hash, need

# Include the low rail with lead drop, the two pack intervals and recovery headroom.
VOLTS = (22., 23.2, 29., 33.6, 37., 42., 46.)
AMPS = edge_map.symmetric((0., .5, 1., 2., 3., 4., 5., 7., 10., 15., 20., 25., 30., 35., 40., 45., 50., 55., 60.))
HOLDOUT = ((22.6, -58.), (24., 2.5), (26., -12.), (28., 22.),
           (29.6, -37.), (30., 0.), (31.3, 13.), (32.2, -1.4),
           (35., -52.), (36., 34.), (40., -.75), (44., 57.))
CHECK = ((22., -60.), (23.2, 0.), (23.2, 30.), (23.2, -30.),
         (29., 60.), (33.6, 60.), (33.6, -60.), (33.6, -3.),
         (37., 20.), (42., 0.), (42., 60.), (46., -60.))


def mode(v):
    hot = next(m for m in trade.designs() if m.name == 'hot47')
    need(hot.corner.temp == 125. and hot.r == 4.7 and hot.n == 10, 'Power stage reference changed')
    return edge_dc.seeded(replace(hot, name=f'rail{v:g}', corner=replace(hot.corner, rail=v)))


def jobs():
    for v in VOLTS:
        for amp in AMPS:
            yield 'grid', v, amp, 'ngspice', 50.
    for v, amp in HOLDOUT:
        yield 'holdout', v, amp, 'ngspice', 50.
    for v, amp in CHECK:
        for solver in ('ngspice', 'xyce'):
            yield 'compare', v, amp, solver, 25.


class CoupledHint(edge_map.Mode):
    def task(self, i):
        return edge_dc.Coupled(**asdict(super().task(i)))


def recover(v, i, ps, index):
    # Reproduce warnings and retain the actual solver messages. Only accept a
    # substitute if the physical equations and independent DC solution agree.
    old = mode(v)
    coarse, _ = edge_map.capture(old, i, ps=ps, tail=395.)
    task = replace(old.task(i), after=395., step_ps=ps)
    probe, logs, _ = edge_map.ev.pair(task)
    need(all(coarse[k] == probe[k] for k in ('up_hash','down_hash')), 'Original warning deck')
    info = dict(index=index, original=coarse, diagnostics=[x['warnings'] for x in logs], tries=[])
    for cls in (edge_map.Mode, CoupledHint):
        alternative = cls(**vars(old))
        for up in (True, False):
            old_eq = edge_start.equations(replace(task,up=up).body())
            new_eq = edge_start.equations(replace(alternative.task(i),up=up,after=395.,step_ps=ps).body())
            need(old_eq == new_eq, 'Changed circuit on recovery')
        solved = []
        attempt = dict(initialization=cls.__name__, rows=solved)
        info['tries'].append(attempt)
        for s in ('ngspice','xyce'):
            for step in (ps/2., ps/4.):
                try:
                    r, _ = edge_map.capture(alternative, i, solver=s, ps=step, tail=395.)
                    solved.append(r)
                except (ValueError, RuntimeError) as error:
                    attempt.setdefault('failures',[]).append([s, step, type(error).__name__])
        deltas, problem = edge_check.assess(coarse,solved)
        attempt.update(deltas=deltas, problem=problem)
        if not problem:
            dc = edge_settle.analyze_dc(alternative, i, solved[1])
            need(max(abs(dc[x]) for x in ('top_uV','bottom_uV')) <= 2., 'Wrong DC starting point')
            info.update(solution=dc,accepted=cls.__name__)
            return solved[1], info
    raise ValueError('No clean recovery for '+str((v,i,index,info)))


def run():
    rows, failed, recovery = [], [], []
    for j, (kind, v, i, solver, ps) in enumerate(jobs()):
        # Retry oscillatory tails or solver warnings with a smaller timestep.
        # Retain all failed attempts. Do not silently fill a missing ordinate.
        for step in (ps, ps / 2., ps / 4.):
            try:
                row, _ = edge_map.capture(mode(v), i, solver=solver, ps=step, tail=395.)
                if not row['quality']:
                    rows.append(dict(case=j, purpose=kind, **row))
                    break
                problem = row['quality']
            except (ValueError, RuntimeError) as error:
                print('Solver', j, str(error)[-140:], flush=True)
                problem = type(error).__name__
            failed.append(dict(case=j, purpose=kind, rail=v, amp=i, solver=solver, ps=step, issue=problem))
            print('Rejected attempt', failed[-1], flush=True)
        else:
            need(kind in ('grid','holdout') and solver == 'ngspice', 'Unresolved secondary solver')
            row, detail = recover(v, i, ps, j)
            recovery.append(detail)
            rows.append(dict(case=j, purpose=kind, **row))
            print('Cross-checked recovery', j, detail['accepted'], detail['diagnostics'], flush=True)
        if j % 20 == 19 or (i == 60. and kind == 'grid'):
            print(j+1, v, solver, 'usable', len(rows), 'attempts rejected', len(failed), flush=True)
            if rows:
                (WORK/'pack-edges.csv').write_text(tab(rows))
    return rows, failed, recovery


def verify(record=False, local=False):
    if not edge_map.transistor.device_model.MODEL.is_file():
        need(not record and not local, 'Local model required')
        print('SKIP matched battery switching models')
        return
    rows, failed, recovery = run()
    need(len(rows) == len(list(jobs())), 'Missing edge results')
    counts = Counter(r['purpose'] for r in rows)
    doc = edge_map.gate_grid.info()
    doc.update(analysis={k:digest(HERE/k) for k in (
        'gate_choices.py', 'edge_map.py', 'edge_dc.py', 'edge_trade.py', 'edge_check.py', 'edge_start.py', 'edge_settle.py', 'pack_edges.py')},
        limits=edge_check.LIMIT, rejected=failed, recovery=recovery, counts=dict(counts), table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'pack-edges.csv', tab(rows), record)
    save(EVIDENCE/'pack-edges.json', canonical(doc), record)
    print(dict(counts), 'warnings', Counter(r['warnings'] for r in rows))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record', action='store_true')
    cli.add_argument('--local', action='store_true')
    args = cli.parse_args()
    verify(args.record, args.local)
