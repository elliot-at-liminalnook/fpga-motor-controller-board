"""Sweeps for the output-loop study, corrected after review. Single thread, about a minute per part. From independent/commercial:
  bin/light python3 -m studies.outputloop.study linear|bits|stiffness|joint PART/PARTS   -> build/outputloop/<name>-<part>.json
  bin/light python3 -m studies.outputloop.study collect                                  -> results/<name>.json
linear     smooth joints: torque loop alone, and with motor-speed damping kept inside the drive
bits       sensor resolution
stiffness  largest stable simulated spring
joint      friction, backlash, limits and quantised sensors in the time domain, one controller family for every row
First-version results are kept in results/before_review/."""
import json, sys, pathlib, datetime, warnings
import numpy as np
from studies.outputloop.lin import *
from studies.outputloop import nl, tune
OUT = pathlib.Path(__file__).with_name('results'); OUT.mkdir(exist_ok=True)
JOINTS = ['heavy_stiff', 'heavy_mid', 'heavy_soft', 'sea', 'harmonic', 'finger_stiff', 'finger_tendon', 'direct']
ENC, CELL = 14, 12                                       # bits: motor encoder, torque sensor
def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)): return float('%.4g' % o)
    if isinstance(o, np.bool_): return bool(o)
    return o
def lin_job(a):
    j, fc, pl, s, bits, split, slow, enc = a; r = tune.tune_torque(mech(j), fc, pl, s, bits, enc, tune.RATIOS if split else (0.,), slow_max=slow)
    return dict(joint=j, fc=fc, place=pl, sensor=s, bits=bits, enc=enc, split=split, slow_rule=slow, **r, unstable=unstable(mech(j), fc, pl, r['gains'], r['bv'], r['bfd']) if s == 'torque' else None)
def kv_job(a):
    j, fc, pl, bits, split = a; r = tune.tune_stiffness(mech(j), fc, pl, bits, split=split); m = mech(j)
    return dict(joint=j, fc=fc, place=pl, bits=bits, split=split, **r, unstable=unstable(m, fc, pl, None, r['bv'], r['fd'], r['kv'], split) if r['kv'] else None)

def unstable(m, fc, pl, gains, bv=0., bfd=1000., kv=None, split=True):
    """How many of 80 contacts (16 stiffnesses, 5 link weights) make this loop unstable; second number: those with the normal link or heavier (of 32)."""
    bad = []
    for ke in np.geomspace(1e-3, 100, 16)*m['k']:
        for jl in (.03, .1, .3, 1, 3):
            lp = Loop(dict(m, jl=m['jl']*jl), fc, pl, 'torque' if gains else 'none', (float(ke),), nf=2, damp=(bv, bfd) if split and bv else None)
            fb = [(1, lp.pid(*gains))] if gains else [(3, lp.pid(kv, 0, 0, 1000))]+([] if split else [(3, lp.pid(0, 0, bv, bfd))])
            if lp.eig(float(ke), fb) > 1: bad.append(jl)
    return len(bad), sum(j >= 1 for j in bad)

# ---- time domain ---------------------------------------------------------------------------------
REQUESTS = {'reversing_5': (0., .05), 'reversing_20': (0., .2), 'loaded_5': (.1, .05), 'loaded_20': (.4, .2)}   # steady torque, swing, as shares of peak
GATE = {'gate_loaded': (8.64, 3.456), 'gate_reversing': (0., 3.456)}   # N m at 50 Hz: docs/rev-c/SHORTLIST.md at e77d0b5, heavy stand
def run(m, x, bias, amp, f, **kw): return nl.sim(m, x['fc'], x['place'], x['sensor'], x['gains'] if x['sensor'] != 'none' else [0., 100.], amp, f, bias=bias, bv=x['bv'], bfd=x['bfd'], bits=(x['enc'], CELL), **kw)
def miss(m, x, bias, amp, f, **kw): r = run(m, x, bias, amp, f, **kw); return 9. if r['rc'] else r['miss']
def measure(m, x, freqs=np.geomspace(2, 300, 32)):
    """miss: total error of the delivered torque, 1 = as bad as holding the steady torque and ignoring the change.
    band: the first version's rule, size of the matching sine only. useful: highest frequency reached with miss <= 0.5."""
    out = {}
    for k, (b, a) in REQUESTS.items():
        b, a = b*m['peak'], a*m['peak']; R = [run(m, x, b, a, f) for f in freqs]; g = [abs(r['gain']) for r in R]; e = [9. if r['rc'] else r['miss'] for r in R]
        band = next((freqs[i-1] if i else 0. for i in range(len(R)) if not 2**-.5 <= g[i] <= 2**.5), freqs[-1]); use = next((freqs[i-1] if i else 0. for i in range(len(R)) if e[i] > .5), freqs[-1])
        out[k] = dict(band=band, useful=use, slow_gain=g[0], shakes=R[0]['resid'] > .5*a, **{f'miss_{f}': miss(m, x, b, a, f) for f in (5, 10, 20, 50)})
    for k, (b, a) in GATE.items():
        r = run(m, x, b, a, 50.); g = r['gain']; out[k] = dict(gain=abs(g), phase=np.degrees(np.angle(g)), miss=r['miss'], miss_sent_early=np.sqrt(max(0, r['miss']**2-abs(g-1)**2+(abs(g)-1)**2)), other=r['resid']/a, mean_error=r['mean']-b)
    return out
LO, HI = np.log([1e-2, 1., 1e-7, 20., .02, 300.]), np.log([10., 3e3, .1, 1e4, 2., 3000.])
def joint_job(a):
    """One gain set per row, chosen on the nominal joint for low total error over eight requests, inside the smooth-joint rules
    (stable, sensitivity <= 2, command noise <= 2% of peak, four contacts). Then scored on 12 joints it never saw."""
    j, gap, fc, pl, s, enc, seed = a; m = mech(j, gap=float(np.radians(gap))); wr = 2*np.sqrt(m['k']*m['jm']); warnings.filterwarnings('ignore')
    jobs = [(b*m['peak'], q*m['peak'], f) for b, q in (REQUESTS['reversing_5'], REQUESTS['reversing_20']) for f in (50., 20., 10.)]; jobs = [(*v, 50.) for v in GATE.values()]+jobs
    def unpack(x): e = np.exp(x); return dict(fc=fc, place=pl, sensor=s, enc=enc, gains=[float(v) for v in e[:4]], bv=float(e[4]*wr), bfd=float(e[5]))
    def one(x, beat):
        c = unpack(x); lp = Loop(m, fc, pl, 'torque', nf=120, damp=(c['bv'], c['bfd'])); bad = 0.
        if not lp.inner_ok(): return 40.
        n = lp.inner_noise(TAU/2**enc/m['ratio']/12**.5)
        if s != 'none':
            r = tune.assess(lp, 'torque', np.array([c['gains']]), CELL, base_noise=n, slow_max=9.)
            if r['pole'][0] >= 1-1e-7: return 20+10*min(r['pole'][0], 3)
            bad = 10*max(0, r['ms'][0]/2-1); n = r['noise'][0]*m['peak']
        bad += 5*max(0, np.log(n/m['peak']/.02+1e-12)); bad += .5*(bad > 0)
        t = 0.
        for i, q in enumerate(jobs):                     # stop once even a perfect remainder (miss 0.1) could not win
            if bad+(t-2.3*(len(jobs)-i))/len(jobs) > beat: return 10.
            t += np.log(np.clip(miss(m, c, *q, dt=8.4e-6, settle=.15, cycles=max(2, round(.06*q[2]))), .05, 9))
        return bad+t/len(jobs)
    x, v = tune.evolve(lambda X, V: np.array([one(q, v) for q, v in zip(X, V)]), LO, HI, [np.log([.4, 60, 1e-3, 1000, .3, 3000]), np.log([.05, 20, 1e-6, 200, .3, 1000]), np.log([.02, 5, 1e-7, 100, .1, 1000])], 24, 28, seed)
    c = unpack(x); lp = Loop(m, fc, pl, 'torque', damp=(c['bv'], c['bfd'])); r = tune.assess(lp, 'torque', np.array([c['gains']]), CELL, base_noise=lp.inner_noise(TAU/2**enc/m['ratio']/12**.5), slow_max=9.) if s != 'none' else {}
    rng = np.random.default_rng(77); other = {k: [] for k in ('reversing_5_20Hz', 'reversing_20_20Hz', *GATE)}
    for _ in range(12):
        q = lambda w: float(np.exp(rng.uniform(-np.log(w), np.log(w)))); mm = dict(m, k=m['k']*q(1.5), jm=m['jm']*q(1.15), zeta=m['zeta']*q(1.5), fric_fixed=m['fric_fixed']*q(1.7), fric_load=m['fric_load']*q(1.5), gap=m['gap']*q(1.4))
        for k, b, A, f in (('reversing_5_20Hz', 0., .05*m['peak'], 20.), ('reversing_20_20Hz', 0., .2*m['peak'], 20.), *((k, *v, 50.) for k, v in GATE.items())): other[k].append(miss(mm, c, b, A, f))
    return dict(joint=j, gap_deg=gap, seed=seed, score=v, **c, ratio=c['bv']/wr, **{k: r[k][0] for k in ('reject', 'bw', 'ms', 'noise', 'left1', 'ok') if r}, **measure(m, c), unseen_median={k: float(np.median(v)) for k, v in other.items()}, unseen_worst={k: max(v) for k, v in other.items()})

def linear():
    """Torque loop alone in five places, then the same with the damping left in the drive; last, the reviewer's looser rule (no demand on slow errors)."""
    E = [(200, 'drive30k', False), (1000, 'drive30k', False), (5000, 'drive30k', False), (1000, 'drive2k', False), (1000, 'host2ms', False), (1000, 'drive30k', True), (1000, 'drive2k', True), (1000, 'host2ms', True), (200, 'host2ms', True)]
    return lin_job, [(j, fc, pl, 'torque', CELL, split, .1, ENC) for j in JOINTS for fc, pl, split in E]+[(j, 1000, pl, 'torque', CELL, True, .1, 17) for j in JOINTS for pl in ('drive2k', 'host2ms')]+[(j, 1000, 'host2ms', 'torque', CELL, True, .9, 17) for j in ('heavy_stiff', 'heavy_mid')]+[(j, 1000, 'host1ms', 'torque', CELL, True, .1, ENC) for j in JOINTS]
def bits(): return lin_job, [(j, 1000, 'drive30k', s, b, False, .1, ENC) for j in ('heavy_stiff', 'harmonic') for s, bb in (('encoder', (14, 17, 20)), ('torque', (8, 12))) for b in bb]
def stiffness():
    return kv_job, [(j, fc, pl, 14, split) for j in JOINTS for fc, pl, split in ((200, 'drive30k', False), (1000, 'drive30k', False), (5000, 'drive30k', False), (1000, 'drive2k', False), (1000, 'host2ms', False), (1000, 'drive2k', True), (1000, 'host2ms', True))]+[
        (j, 1000, 'drive30k', b, False) for j in ('heavy_stiff', 'heavy_mid') for b in (12, 17)]
def joint():
    L = [('heavy_stiff', g, fc, 'drive30k', 'torque') for g in (.33, .11, .03) for fc in (200, 1000, 5000)]+[('heavy_stiff', g, 1000, pl, 'torque') for g in (.33, .03) for pl in ('drive2k', 'host2ms')]
    L += [('heavy_stiff', .33, 200, 'host2ms', 'torque')]+[('heavy_stiff', g, fc, 'drive30k', 'none') for g, fc in ((.33, 200), (.33, 1000), (.03, 1000))]
    L += [('heavy_mid', .33, fc, pl, s) for fc, pl, s in ((200, 'drive30k', 'torque'), (1000, 'drive30k', 'torque'), (5000, 'drive30k', 'torque'), (1000, 'host2ms', 'torque'), (1000, 'drive30k', 'none'))]
    L = [(*a, ENC) for a in L]+[('heavy_stiff', .33, 1000, pl, 'torque', 17) for pl in ('drive30k', 'drive2k', 'host2ms')]
    return joint_job, [(*a, sd) for a in L for sd in (1, 2)]
SWEEPS = dict(linear=linear, bits=bits, stiffness=stiffness, joint=joint); TMP = nl.ROOT/'build/outputloop/parts'
if __name__ == '__main__':
    if sys.argv[1] == 'collect':
        for n, f in SWEEPS.items():
            want = len(f()[1]); got = {}
            for p in TMP.glob(n+'-*.json'): got.update({int(k): v for k, v in json.loads(p.read_text()).items()})
            if sorted(got) == list(range(want)): (OUT/(n+'.json')).write_text('[\n'+',\n'.join(json.dumps(got[i]) for i in range(want))+'\n]\n'); print(n, want)
            else: print(n, 'incomplete:', len(got), 'of', want)
    else:
        f, L = SWEEPS[sys.argv[1]](); p, n = map(int, sys.argv[2].split('/')); TMP.mkdir(parents=True, exist_ok=True); t0 = datetime.datetime.now(datetime.timezone.utc)
        (TMP/f'{sys.argv[1]}-{p}of{n}.json').write_text(json.dumps({i: clean(f(a)) for i, a in enumerate(L) if i % n == p-1}))
        print(sys.argv[1], sys.argv[2], t0.isoformat(timespec='seconds'), 'to', datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), flush=True)
