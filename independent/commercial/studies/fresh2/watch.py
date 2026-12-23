"""Freeze the drive's program and watch the arm stop. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.fresh2.watch                              (repository root, about 10 s)
    ... watch --list                                                                       every fault it can play
    ... watch "gear slips" --at 0.62                                                       another fault, another moment
    ... watch "brake does not grip" --then-stop                                            a fault that only shows when somebody orders a stop
    ... watch --save                                                                       also replaces the stored numbers that USEIT.md quotes

Plays one fault on the nominal joint, and a planned stop of the same joint at the same moment. Prints who did what and when, and writes a page with a moving
picture to build/fresh2/watch.html. The maker's control source with our repairs is EXECUTED; motor, gear, brake, supply and boards are OUR SIMULATION.
Neither the drive nor the boards are told that a fault is coming: the fault player acts on the simulated parts only."""
import argparse, json, math, sys, time
from dataclasses import replace
import numpy as np
from ...bench import bm
OUT = bm.TOP / 'build/fresh2'; STORED = bm.TOP / 'studies/fresh2/results/watch.json'; FAULT, JOB, AT = 'drive program frozen', 'lower', .75


def by_hand(m, w0, q0):
    """The frozen run without a computer: fall freely until the brake holds, then slow down evenly. -> mm at the hand.
    The brake's torque rises between about 0.75 and 1 of its time to grip, so half of that rise is counted as falling."""
    g, j, mo = m['joint']['gear'], m['load'], m['joint']['motor']; total = j['j'] + mo['rotor_j'] * g['ratio']**2; rub = g['fric_fixed_nm'] + g['fric_load'] * mo['rotor_j'] * g['ratio']**2 / total * j['gravity_nm']
    t = .88 * m['brake']['grip_s']; pull = (j['gravity_nm'] * math.cos(q0) - rub) / total; w = w0 + pull * t; a = (m['brake']['nm'] * g['ratio'] + rub - j['gravity_nm'] * math.cos(q0)) / total
    return 1e3 * j['hand_m'] * (w0 * t + pull * t * t / 2 + w * w / (2 * a))


def play(fault=FAULT, job=JOB, at=AT, then_stop=False):
    from ...joint.outside import data
    from ...joint.cases import FAULTS, JOBS, play as player, score
    if fault not in FAULTS: raise SystemExit(f'no fault called {fault!r}. Try --list')
    if job not in JOBS: raise SystemExit(f'no job called {job!r}. Try --list')
    if not 0 < at < JOBS[job].end: raise SystemExit(f'The job {job!r} lasts {JOBS[job].end:g} s. Give a moment inside it with --at')
    f = replace(FAULTS[fault], t=float(at)); go = lambda **k: player.run(JOBS[job], [data.heavy() for _ in JOBS[job].q0], **k)          # cases/play.py, not core.py: only it can do every fault
    a = go(faults=[f], stop_at=f.t if then_stop else None); b = go(stop_at=f.t); return a, b, score(a, b), score(b)

def numbers(a, b, x, y, fault, job):
    keep = lambda z: {k: (bool(v) if isinstance(v, np.bool_) else round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in z.items()}; t0 = a.t_fault; k = int(np.searchsorted(a.trace['t'], t0)); q0, w0 = float(a.trace['j0.q'][k]), abs(float(a.trace['j0.qd'][k]))
    d = dict(command='python3 -B -m independent.commercial.studies.fresh2.watch --save', label="maker's control source with our repairs executed; everything around it our simulation; one nominal machine", drive=a.label, fault=fault, job=job, at_s=t0, frozen=keep(x), planned_stop=keep(y),
             events=[[round(1e3 * (e[0] - t0), 3), e[2]] for e in a.log if e[0] >= t0 - 1e-9])
    if fault == FAULT and job == JOB: d['by_hand_mm'] = round(by_hand(a.machines[0], w0, q0), 1)
    return d


def sketch(a, b):
    """The hand's height below where the fault struck, one line per 20 ms."""
    m = 1e3 * a.machines[0]['load']['hand_m']; t0 = a.t_fault; out = [f"{'ms':>5}  {'fault':>7} {'planned':>8}   hand has gone down, one # is 3 mm"]
    for ms in range(0, 201, 20):
        d = [m * abs(np.interp(t0 + ms / 1e3, r.trace['t'], r.trace['j0.q']) - np.interp(t0, r.trace['t'], r.trace['j0.q'])) for r in (a, b)]; out.append(f'{ms:5}  {d[0]:4.0f} mm  {d[1]:4.0f} mm   ' + '#' * round(min(d[0], 200) / 3))
    return '\n'.join(out)


PAGE = '''<!doctype html><meta charset="utf-8"><title>Virtual joint</title><style>body{font:16px/1.5 system-ui;max-width:860px;margin:2em auto;padding:0 1em;color:#222;background:#fff}canvas{width:100%;border:1px solid #ccc}li.on{font-weight:600}li{color:#555}</style>
<h1>TITLE</h1><p>Solid arm: the fault. Pale arm: the same joint, stopped as planned at the same moment. Slowed down ten times. <button id="b">Play again</button></p><canvas id="c" width="860" height="430"></canvas><p id="t"></p><ol id="e"></ol>
<p>The drive maker's control source with our repairs was executed. Motor, gear, brake, supply and stop boards are our simulation. One nominal machine. This is not a measurement and says nothing about a real arm's safety.</p>
<script>const D=DATA,c=document.getElementById("c"),g=c.getContext("2d"),T=document.getElementById("t"),E=document.getElementById("e");
for(const e of D.events){const l=document.createElement("li");l.textContent=e[0].toFixed(2)+" ms: "+e[1];E.append(l)}
function arm(q,col,w){const x=140,y=230,r=620;g.strokeStyle=col;g.lineWidth=w;g.lineCap="round";g.beginPath();g.moveTo(x,y);g.lineTo(x+r*Math.cos(q)*.95,y-r*Math.sin(q)*.95);g.stroke()}
let s=0;function frame(n){if(!s)s=n;const ms=Math.min(D.from+(n-s)/10,D.to),i=Math.min(D.a.length-1,Math.round((ms-D.from)/D.step));g.clearRect(0,0,860,430);arm(D.b[i],"#bcd",18);arm(D.a[i],ms<0?"#357":"#c42",10);g.fillStyle="#222";g.beginPath();g.arc(140,230,16,0,7);g.fill();
T.textContent=(ms<0?"Working normally, ":"After the fault, ")+ms.toFixed(0)+" ms";[...E.children].forEach((l,k)=>l.className=D.events[k][0]<=ms?"on":"");if(ms<D.to)requestAnimationFrame(frame)}
document.getElementById("b").onclick=()=>{s=0;requestAnimationFrame(frame)};requestAnimationFrame(frame)</script>'''


def page(a, b, d):
    lo, hi, step = -150, 250, 2; t = a.t_fault + np.arange(lo, hi + step, step) / 1e3; q = lambda r: [round(float(v), 4) for v in np.interp(t, r.trace['t'], r.trace['j0.q'])]
    data = json.dumps(dict(events=d['events'], a=q(a), b=q(b), to=hi, step=step) | {'from': lo}).replace('<', '\\u003c'); OUT.mkdir(parents=True, exist_ok=True); f = OUT / 'watch.html'; f.write_text(PAGE.replace('TITLE', d['fault'].capitalize()).replace('DATA', data)); return f


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); g = p.add_argument; g('fault', nargs='?', default=FAULT); g('--job', default=JOB); g('--at', type=float, help='seconds; default 0.75, top speed'); g('--then-stop', action='store_true', help='also order a planned stop when the fault strikes'); g('--list', action='store_true'); g('--save', action='store_true'); a = p.parse_args()
    if a.list:
        from ...joint.cases import FAULTS, JOBS
        print('Faults:', *sorted(FAULTS), sep='\n  '); print('Jobs (--job):', ', '.join(JOBS)); return
    t = time.time()
    try: r = play(a.fault, a.job, AT if a.at is None else a.at, a.then_stop)
    except FileNotFoundError: sys.exit('The drive program is not built yet. Run: python3 -B independent/commercial/studies/fresh2/start.py')
    except KeyError as e: sys.exit(f'The simulated drive cannot play this fault: {e.args[0]}. Nothing was tested. Try another one from --list')
    d = numbers(*r, a.fault, a.job); x, y = d['frozen'], d['planned_stop']; print(f"\nThe joint is doing the job '{a.job}'. After {d['at_s']:.2f} s: {a.fault}.\n\nWhat happened next")
    for ms, w in d['events']: print(f'  {ms:8.2f} ms  {w}')
    print('\n' + sketch(r[0], r[1]) + '\n'); held = x['held']
    print(f"The arm {'STOPPED' if held else 'DID NOT STOP'}." + (f" The hand moved {x['moved_mm']:.0f} mm after the fault. A planned stop from the same moment takes {y['moved_mm']:.0f} mm." if held else ' The distances mean nothing beyond "it fell": the simulation has no end stops.'))
    if 'by_hand_mm' in d: print(f"By hand calculation: {d['by_hand_mm']:.0f} mm.")
    print(f"\nMoving picture: {page(r[0], r[1], d).relative_to(bm.TOP.parents[1])}  (open it in a browser)\nExecuted: the maker's control source with our repairs. Everything around it is our simulation. No hardware was measured.\n{time.time() - t:.0f} s")
    if a.save and a.fault == FAULT and a.job == JOB and not a.then_stop: STORED.parent.mkdir(exist_ok=True); STORED.write_text(json.dumps(d, indent=1) + '\n'); print('stored in', STORED.relative_to(bm.TOP.parents[1]))


if __name__ == '__main__': main()
