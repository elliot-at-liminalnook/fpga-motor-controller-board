"""Python face of nl.c. Builds into build/outputloop/."""
import ctypes, pathlib, subprocess
import numpy as np
from . import lin
ROOT = pathlib.Path(__file__).resolve().parents[2]
KEYS = 'jm k d gap ff fl presl jl ke de locked fc peak wmax h td fs lsb enc mode kp ki kd fd bias amp freq t_settle cycles dt bv renc hb fbv dist'.split()
def lib():
    src = pathlib.Path(__file__).with_name('nl.c'); so = ROOT/'build/outputloop/nl.so'; so.parent.mkdir(parents=True, exist_ok=True)
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        tmp = so.with_suffix('.%d' % __import__('os').getpid()); subprocess.run(['cc', '-O2', '-shared', '-fPIC', str(src), '-o', str(tmp), '-lm'], check=True); tmp.rename(so)
    return ctypes.CDLL(str(so))
_L = None
def sim(m, fc, place, sensor, gains, amp, freq, bias=0., bits=None, friction=1., play=1., cycles=None, env='locked', trace=0, dt=None, sat=True, settle=None, bv=0., bfd=None, dist=0.):
    """bfd=None: damping bv runs with the torque loop (first version). bfd=filter in Hz: it runs inside the drive every 33 us."""
    global _L; _L = _L or lib()
    h, td = lin.PLACES[place] if isinstance(place, str) else place
    k = m['k'] if sensor != 'torque' else 1/(1/m['k']+1/m['ks']); d = 2*m['zeta']*np.sqrt(m['k']*m['jm'])*(k/m['k'])**.5
    ke = lin.env_k(m, env) or 0.; N = max(1, round(h/lin.TICK)); n = max(1, round(h/N/(dt or 4e-6)))*N if bfd else max(1, round(h/(dt or 4e-6)))
    enc, ts = bits or (17, 12)          # motor encoder, torque sensor
    g = dict(kp=0, ki=0, kd=gains[0], fd=gains[1]) if sensor == 'none' else dict(zip(('kp', 'ki', 'kd', 'fd'), gains))
    v = dict(jm=m['jm'], k=k, d=d, gap=m['gap']*play, ff=m['fric_fixed']*friction, fl=m['fric_load']*friction, presl=2e-4 if m['fric_fixed']*friction < 1 else 5e-4,
             jl=m['jl'], ke=ke, de=.1*np.sqrt(ke*m['jl'])+.002*np.sqrt(k*m['jl']), locked=env == 'locked', fc=fc, peak=m['peak'] if sat else 1e9, wmax=m['wmax'] if sat else 1e9,
             h=h, td=td, fs=2000, lsb=2*m['peak']/2**ts, enc=0 if enc > 40 else lin.TAU/2**enc/(m['ratio'] if sensor == 'none' else 1),
             mode={'none': 0, 'torque': 1, 'encoder': 2}[sensor], bias=bias, amp=amp, freq=freq, t_settle=settle or max(.15, 3/freq), cycles=cycles or max(4, round(.1*freq)), dt=h/n, bv=bv, renc=0 if enc > 40 else lin.TAU/2**enc/m['ratio'], hb=h/N if bfd else 0, fbv=bfd or 1, dist=dist, **g)
    if ts > 40: v['lsb'] = 0
    a = (ctypes.c_double*len(KEYS))(*[float(v[q]) for q in KEYS]); o = (ctypes.c_double*6)(); tr = (ctypes.c_double*(4*max(trace, 1)))()
    rc = _L.run(a, o, tr, trace)
    r = dict(rc=rc, gain=complex(o[0], o[1]), mean=o[2], resid=o[3], upk=o[4], err=o[5], miss=o[5]/(abs(amp)/2**.5) if amp else 0.)   # miss 1 = as bad as holding the steady torque and ignoring the change
    if trace: r['trace'] = np.array(tr).reshape(-1, 4)
    return r
def bandwidth(m, fc, place, sensor, gains, amp, freqs=np.geomspace(2, 400, 34), dc=False, **kw):
    """Highest frequency reached before the fundamental leaves +-3 dB of the request (or of its low-frequency value if dc)."""
    ref = abs(sim(m, fc, place, sensor, gains, amp, freqs[0], **kw)['gain']) if dc else 1.
    last = 0.
    for f in freqs:
        r = sim(m, fc, place, sensor, gains, amp, f, **kw); g = abs(r['gain'])/max(ref, 1e-9)
        if r['rc'] or not 2**-.5 <= g <= 2**.5: return last
        last = f
    return last
