"""Known answers for the output-loop study. bin/light python3 -m unittest tests.test_outputloop"""
import json, pathlib, unittest
from unittest import mock
import numpy as np
from studies.outputloop import lin, nl, checks, tune
RES = pathlib.Path(lin.__file__).with_name('results')
RIGID = dict(lin.mech('heavy_mid'), k=1e6, ks=1e8, zeta=.02, jh=1e-3, name='rigid')

class Linear(unittest.TestCase):
    def test_locked_spring_bandwidth(self):
        """Current-only force through a light spring: -3 dB at 1.554 x natural frequency."""
        for j in ('heavy_mid', 'sea', 'exo_qdd'):
            m = dict(lin.mech(j), zeta=.02); lp = lin.Loop(m, 50000, (1e-5, 0.), 'none', ('locked',))
            b = lin.band(lp.f, lp.P['locked'][0])[1]; self.assertAlmostEqual(b/checks.h_open(m), 1, delta=.03)
    def test_published_exoskeleton_model(self):
        """1.554 sqrt(500/(64 x 895 g cm2))/2pi = 73.1 Hz; the authors' own simulation says 73.3."""
        self.assertAlmostEqual(checks.h_open(lin.mech('exo_qdd')), 73.3, delta=.5)
    def test_current_loop_is_first_order(self):
        """With a stiff joint the output follows the current loop: -3 dB at fc."""
        lp = lin.Loop(dict(RIGID, k=1e8, ks=1e8), 200, (1e-5, 0.), 'none', ('locked',)); self.assertAlmostEqual(lin.band(lp.f, lp.P['locked'][0])[1]/200, 1, delta=.03)
    def test_delay_limit(self):
        """Speed damping on a bare inertia behind a delay T goes unstable at b = (pi/2) J/T."""
        m = dict(RIGID, k=1e7, zeta=.5, jh=1e-6); T = .002; h = 2e-5; J = m['jm']
        with mock.patch.object(lin, 'env_k', lambda *_: 1e-3): lp = lin.Loop(dict(m, jl=1e-6), 1e5, (h, T), 'none', ('free',), nf=4)
        lim = [b for b in np.linspace(5, 30, 400) if lp.eig('free', [(4, lp.pid(b, 0, 0, 1e5))]) < 1][-1]
        self.assertAlmostEqual(lim/(np.pi/2*J/(T+h/2)), 1, delta=.03)
    def test_fractional_delay(self):
        """A delay of 0.4 samples must land between 0 and 1 sample in phase, linearly."""
        A, B, C = lin.plant(lin.mech('heavy_mid'), 1000, 'none'); z = np.exp(1j*.1); ph = []
        for d in (0, .4, 1):
            F, G = lin.sampled(A, B, 1e-4, d*1e-4); c = np.hstack([C[0], np.zeros(len(F)-len(A))]); ph.append(np.angle(c@np.linalg.solve(z*np.eye(len(F))-F, G))[0])
        self.assertAlmostEqual((ph[1]-ph[0])/(ph[2]-ph[0]), .4, delta=.01)
    def test_poles_and_nyquist_agree(self):
        """Raising proportional gain: poles leave the unit circle where |1+L| touches zero."""
        lp = lin.Loop(lin.mech('heavy_mid'), 1000, 'drive2k', 'torque', ('locked',), nf=6000); prev = None
        for g in np.geomspace(.01, 10, 400):
            fb = [(1, lp.pid(g, 0, 0, 100))]
            if lp.eig('locked', fb) > 1: break
            prev = lp.ms('locked', fb)
        self.assertGreater(prev, 25)
    def test_band_known(self):
        f = np.geomspace(1, 1000, 400); self.assertAlmostEqual(lin.band(f, 1/(1+1j*f/50))[0], 50, delta=.3)

class TimeDomain(unittest.TestCase):
    def test_matches_linear(self):
        """No friction, no play, no limits: C simulation and frequency response agree within 7%."""
        m = lin.mech('heavy_mid')
        for pl in ('drive30k', 'host2ms'):
            g = [.2, 5., .003, 200.]; lp = lin.Loop(m, 1000, pl, 'torque', ('locked',)); c = lp.pid(*g)
            T = lp.P['locked'][0]*(1+lp.fr(c, lp.z))/(1+lp.L('locked', [(1, c)]))
            for f in (5., 30.):
                want = np.interp(f, lp.f, T.real)+1j*np.interp(f, lp.f, T.imag)
                got = nl.sim(m, 1000, pl, 'torque', g, 1., f, bits=(60, 60), friction=0, play=0, sat=False)['gain']
                self.assertLess(abs(got-want)/abs(want), .07)
    def test_friction_swallows_small_changes(self):
        """Slow request, current only: output amplitude = request - friction."""
        m = dict(lin.mech('heavy_mid'), fric_load=0., gap=0.); g = [1., 100.]
        for A in (1., 2., 5.):
            r = nl.sim(m, 1000, 'drive30k', 'none', g, A, 1.); self.assertAlmostEqual(abs(r['gain'])*A, A-.4057, delta=.12*A)
    def test_tiny_request_inside_presliding(self):
        """Below friction the rotor still creeps 0.2 mrad: gain = k/(k + friction/creep) = 1614/(1614+2029) = 0.44."""
        m = dict(lin.mech('heavy_mid'), fric_load=0., gap=0.); g = abs(nl.sim(m, 1000, 'drive30k', 'none', [1., 100.], .1, 1., settle=1.)['gain'])
        self.assertAlmostEqual(g, checks.h_presliding(m), delta=.05)
    def test_play_crossing(self):
        """Reversing torque through play: hand formula predicts the ceiling within a factor of 2."""
        m = dict(lin.mech('heavy_mid'), fric_fixed=0., fric_load=0.)
        for A in (2., 9.6):
            b = nl.bandwidth(m, 1000, 'drive30k', 'none', [2., 500.], A, freqs=np.geomspace(1, 200, 60)); h = checks.h_play_freq(m, A)
            self.assertLess(abs(np.log(b/h)), np.log(2), (A, b, h))
    def test_torque_limit(self):
        """Above resonance the motor needs A((f/fn)^2-1). Below the limit the output follows, above it falls."""
        m = dict(lin.mech('heavy_soft'), fric_fixed=0., fric_load=0., gap=0., wmax=1e4); A = 3.84; h = checks.h_authority(m, A); g = [2., 5., .05, 2000.]
        r = nl.sim(m, 5000, 'drive30k', 'torque', g, A, h*.8, bits=(60, 60)); q = nl.sim(m, 5000, 'drive30k', 'torque', g, A, h*1.5, bits=(60, 60))
        self.assertGreater(abs(r['gain']), .8); self.assertLess(abs(q['gain']), .75)
    def test_published_delay_experiment(self):
        """arXiv 1811.11573 figure 14: 15 ms on stiffness is survivable, on damping it is not."""
        s = checks.ut_delay()['model_stable']
        self.assertEqual(list(s.values()), [True, False, True, False])

    def test_play_shake_and_its_cure(self):
        """Seen in the first version: gains tuned on the joint without play shake once play is added at 200 Hz current bandwidth.
        Weak torque gain with rotor-speed damping calms it. Gains are the first version's (results/before_review/play.json)."""
        m = lin.mech('heavy_stiff'); A = .05*m['peak']
        g = next(r for r in json.loads((RES/'before_review/play.json').read_text()) if (r['fc'], r['place']) == (200, 'drive30k') and 'gap' not in r)['gains']
        self.assertGreater(nl.sim(m, 200, 'drive30k', 'torque', g, A, 2.)['resid'], .5*A)
        self.assertLess(nl.sim(m, 200, 'drive30k', 'torque', g, A, 2., play=0.)['resid'], .5*A)
        self.assertLess(nl.sim(m, 200, 'drive30k', 'torque', [.05*x for x in g[:3]]+[g[3]], A, 2., bv=3.)['resid'], .5*A)
    def test_rotor_damping_known(self):
        """No feedback but damping bv on a locked spring: gain at resonance = k/(w*(bv+d))."""
        m = dict(lin.mech('heavy_mid'), fric_fixed=0., fric_load=0., gap=0.); bv = 3.; k = 1/(1/m['k']+1/m['ks']); f = np.sqrt(k/m['jm'])/2/np.pi
        d = 2*m['zeta']*np.sqrt(m['k']*m['jm'])*(k/m['k'])**.5; h = k/(2*np.pi*f*(bv+d))
        g = abs(nl.sim(m, 5000, 'drive30k', 'torque', [0., 0., 0., 1000.], .5, f, bits=(60, 60), bv=bv, settle=1.)['gain']); self.assertAlmostEqual(g/h, 1, delta=.06)

class Review(unittest.TestCase):
    """One test for each real failure the outside reviewer found."""
    def test_two_rate_reduces_to_one_rate(self):
        """No fast damping: the two-rate model equals the plain delayed model, whatever the delay is in periods."""
        for pl in ('drive30k', 'drive2k', 'host2ms'):
            a, b = (lin.Loop(lin.mech('heavy_stiff'), 1000, pl, 'torque', damp=d) for d in (None, (0., 1000.)))
            for e in a.envs: self.assertLess(np.abs(a.P[e]-b.P[e]).max()/np.abs(a.P[e]).max(), 1e-6)
    def test_two_rate_damping_by_hand(self):
        """Fast speed damping bv on a locked spring: gain at resonance = k/(w (bv + d)), as for an ideal damper."""
        m = lin.mech('heavy_mid'); bv = 3.; k = 1/(1/m['k']+1/m['ks']); lp = lin.Loop(m, 20000, 'host2ms', 'torque', ('locked',), damp=(bv, 1e4)); w = np.sqrt(k/m['jm'])
        d = 2*m['zeta']*np.sqrt(m['k']*m['jm']); self.assertAlmostEqual(np.interp(w/lin.TAU, lp.f, np.abs(lp.P['locked'][0]))/(k/(w*(bv+d))), 1, delta=.08)
    def test_fast_damping_frees_a_slow_loop(self):
        """First version: '2 kHz is too slow for 50 Hz correction on the stiff joint'. Wrong once the drive damps the motor.
        Time domain, 1 N m disturbance on the rotor at 50 Hz: the 2 kHz torque loop takes it from 1.03 to 0.72."""
        m = lin.mech('heavy_stiff'); g = [.4702, 108.4, .001076, 899.4]; kw = dict(bv=12.52, bfd=3000., dist=1., bits=(60, 60), friction=0, play=0, sat=False)
        lp = lin.Loop(m, 1000, 'drive2k', 'torque', damp=(12.52, 3000.)); fb = [(1, lp.pid(*g))]; self.assertTrue(lp.inner_ok())
        for e in lp.envs: self.assertLess(lp.eig(e, fb), 1); self.assertLess(lp.ms(e, fb), 2.02)
        S = np.abs(1/(1+lp.L('locked', fb))); self.assertGreater(lin.reject(lp.f, S), 100)
        on, off = (abs(nl.sim(m, 1000, 'drive2k', 'torque', x, 0., 50., **kw)['gain']) for x in (g, [0, 0, 0, 100.]))
        self.assertAlmostEqual(on/off, np.interp(50, lp.f, S), delta=.03); self.assertLess(on/off, .72)
        bare = lin.Loop(m, 1000, 'drive2k', 'torque'); self.assertGreater(max(bare.ms(e, [(1, bare.pid(*g))]) for e in bare.envs), 10)   # same gains without the damping: on the edge of ringing
    def test_stiffness_search_stopped_early(self):
        """First version: 1,200 N m/rad was the most a 200 Hz current loop could hold. The reviewer's point holds 2,581 inside the same rules."""
        m = lin.mech('heavy_stiff'); lp = lin.Loop(m, 200, 'drive30k', 'none'); a, b, c, d = lp.pid(0, 0, 15.1, 572); fb = [(3, lp.pid(2581, 0, 0, 1000)), (3, (a, b, c, d))]
        for e in ('stiff', 'soft', 'free'): self.assertLess(lp.eig(e, fb), 1); self.assertLess(lp.ms(e, fb), 2.001)
        self.assertLess(lin.noise_u(lp, [(3, (a, b, c, d+2581))], [lin.TAU/2**14/12**.5/8]), .02*m['peak'])
        self.assertGreater(tune.tune_stiffness(m, 200, 'drive30k')['kv'], 2500)
    def test_matching_sine_is_not_tracking(self):
        """First version called 43 Hz 'tracking' (5% reversing, 0.33 deg, 1 kHz current). The total error there is worse than doing nothing."""
        r = json.loads((RES/'before_review/damping.json').read_text())[2]; m = lin.mech('heavy_stiff'); g = [r['share_kept']*x for x in r['gains'][:3]]+[r['gains'][3]]
        q = nl.sim(m, 1000, 'drive30k', 'torque', g, .05*m['peak'], 43., bv=r['bv']); self.assertGreater(abs(q['gain']), .7); self.assertGreater(q['miss'], 1.2)
    def test_miss_scale(self):
        """miss = 1 when the output holds still and the request swings."""
        m = lin.mech('heavy_mid'); self.assertAlmostEqual(nl.sim(dict(m, fric_fixed=50.), 1000, 'drive30k', 'none', [0., 100.], .01, 20., bits=(60, 60))['miss'], 1, delta=.02)

@unittest.skipUnless(all((RES/f'{n}.json').exists() for n in ('joint', 'linear', 'stiffness', 'vendor_damping')), 'run study.py first')
class Quoted(unittest.TestCase):
    load = staticmethod(lambda n: json.loads((RES/f'{n}.json').read_text()))
    def test_rows_respect_the_rule(self):
        d = self.load('linear'); ok = [r for r in d if r['ok']]; self.assertGreater(len(ok)/len(d), .9)
        for r in ok: self.assertLess(r['ms'], 2.03); self.assertLess(r['noise'], .0205)
    def test_hand_rule(self):
        """An integral loop behind a pure lag T, tuned to a largest sensitivity of 2, leaves 71% of a disturbance at 0.0728/T.
        With damping in the drive, every slow loop on a geared joint lands within a factor of 2 of that."""
        w = np.linspace(1e-3, 20, 20000); k = next(k for k in np.linspace(.1, 1.4, 1301) if np.abs(1/(1+k/(1j*w)*np.exp(-1j*w))).max() > 2)
        c = w[np.argmax(np.abs(1/(1+k/(1j*w)*np.exp(-1j*w))) > 2**-.5)]/lin.TAU; self.assertAlmostEqual(c, .0728, delta=.0005)
        rows = [r for r in self.load('linear') if r['split'] and r['joint'] != 'direct' and r['place'] != 'drive30k']; self.assertGreater(len(rows), 30)
        for r in rows: h, td = lin.PLACES[r['place']]; q = r['reject']/(c/(td+h/2+1/(lin.TAU*r['fc']))); self.assertTrue(.7 < q < 2, (r['joint'], r['place'], q))
    def test_joint_rows_again(self):
        """Two rows of the friction-and-backlash table, simulated again from their stored gains."""
        from studies.outputloop import study
        for r in [r for r in self.load('joint') if r['joint'] == 'heavy_stiff' and r['gap_deg'] == .33 and r['fc'] == 1000 and r['place'] == 'drive30k' and r['seed'] == 1]:
            m = lin.mech('heavy_stiff', gap=float(np.radians(.33)))
            for k, (b, a) in study.GATE.items(): self.assertAlmostEqual(study.miss(m, r, b, a, 50.)/r[k]['miss'], 1, delta=.1)
    def test_conclusions(self):
        """The sentences the report leads with, against the stored rows (better of two searches)."""
        best = {}
        for r in self.load('joint'):
            k = (r['joint'], r['gap_deg'], r['fc'], r['place'], r['sensor'], r['enc'])
            if r.get('ok', True) and (k not in best or r['score'] < best[k]['score']): best[k] = r
        row = lambda gap, fc, pl, s='torque': best['heavy_stiff', gap, fc, pl, s, 14]; e = lambda r: r['reversing_20']['miss_20']
        self.assertGreater(e(row(.33, 1000, 'drive30k'))/e(row(.03, 1000, 'drive30k')), 3)       # a tenth of the backlash
        self.assertLess(e(row(.33, 200, 'drive30k'))/e(row(.33, 5000, 'drive30k')), 1.6)          # 25 times the current bandwidth
        self.assertGreater(e(row(.33, 1000, 'host2ms')), e(row(.33, 1000, 'drive30k', 'none')))   # computer loop: no better than no sensor when reversing
        for r in best.values(): self.assertGreater(r['reversing_5']['miss_20'] if r['gap_deg'] == .33 and r['joint'] == 'heavy_stiff' else 1, .7)
        lin_ = {(r['joint'], r['place'], r['split'], r['enc']): r for r in self.load('linear') if r['fc'] == 1000 and r['slow_rule'] == .1 and r['sensor'] == 'torque'}
        for j in ('heavy_stiff', 'heavy_mid', 'heavy_soft', 'sea', 'harmonic', 'finger_stiff', 'finger_tendon'):
            self.assertGreater(lin_[j, 'drive2k', True, 14]['reject'], 60); self.assertLess(lin_[j, 'host2ms', True, 14]['reject'], 50)
    def test_vendor_damping(self):
        """Stock moteus, vendor code executed: with a torque request and damping K the free motor settles at torque / K."""
        for r in self.load('vendor_damping'): self.assertAlmostEqual(r['final_speed']/r['hand_final_speed'], 1, delta=.04); self.assertEqual(r['fault'], 0)
if __name__ == '__main__': unittest.main()
