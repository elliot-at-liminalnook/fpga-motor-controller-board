"""Published actuators against the model, and hand formulas.
bin/light python3 -m studies.outputloop.checks -> results/checks.json"""
import json, pathlib
import numpy as np
from studies.outputloop.lin import *
from studies.outputloop import nl
OUT = pathlib.Path(__file__).with_name('results')

# ---- hand formulas -------------------------------------------------------------------------------
def h_open(m, sensor=False): return np.sqrt(1+np.sqrt(2))*fn(m, sensor)        # -3 dB of 1/(1-(f/fn)^2)
def h_authority(m, A, sensor=False): return fn(m, sensor)*np.sqrt(1+m['peak']/A)  # torque needed is A((f/fn)^2-1)
def h_speed(m, A): return m['wmax']*m['k']/(TAU*A)                             # rotor must wind the spring this fast
def h_friction(m, load): return m['fric_fixed']+m['fric_load']*load
def h_smallest(m, load): return h_friction(m, load)/(1-2**-.5)                 # output = request - friction, >= 0.707
def h_presliding(m, presl=2e-4): return m['k']/(m['k']+m['fric_fixed']/presl)  # share of a tiny request that still gets through
def h_play_time(m, A, f): return (6*m['jm']*m['gap']/(A*TAU*f))**(1/3)         # free rotor under A sin(wt) crossing the play
def h_play_freq(m, A, share=.25): return np.sqrt(share**3*TAU*A/(6*m['jm']*m['gap']))  # crossing takes `share` of a period

def ut_delay():
    # UT linear actuator: 1 kHz servo, 256 kg, 1250 N s/m, delays of 1 or 15 ms on stiffness or damping
    M, b, w = 256., 1250., TAU*12; Kq, Bq = M*w*w, 2*M*w-b; out = {}
    s = 1j*np.geomspace(1, 3000, 40000)
    for tk in (.001, .015):
        for tb in (.001, .015):
            L = (Kq*np.exp(-s*(tk+.0005))/s+Bq*np.exp(-s*(tb+.0005)))/(M*s+b); ph = np.unwrap(np.angle(1+L)); out[f'stiffness {tk*1e3:.0f} ms, damping {tb*1e3:.0f} ms'] = bool(abs(ph[-1]-ph[0]-np.pi/2) < .5)   # a quarter turn means no unstable poles
    return dict(case='UT linear actuator, delay on stiffness or damping', measured='15 ms on stiffness is tolerated, 15 ms on damping goes out of control at 12 Hz', model_stable=out, url='https://arxiv.org/abs/1811.11573')

def published():
    R = []
    ex = mech('exo_qdd'); 
    A, B, C = plant(ex, 1000, 'none', 'locked'); F = np.geomspace(1, 300, 2000)
    T = np.array([C[0]@np.linalg.solve(1j*TAU*x*np.eye(len(A))-A, B)[:, 0] for x in F])
    R.append(dict(case='Hip exoskeleton 8:1, stiffness and inertia published', measured='57.8, 59.3, 62.4 Hz at 10, 15, 20 N m', authors_model=73.3, hand=h_open(ex), model=band(F, T)[1], url='https://arxiv.org/abs/2004.00467'))
    R.append(dict(case='MIT Cheetah leg, natural frequency 79.7 Hz published', measured='103.7 Hz driver to foot force, estimated by its authors from the 3.38 ms rise of one step (0.35 / rise time)', authors_model=None, hand=79.7*np.sqrt(1+np.sqrt(2)), url='https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf'))
    # retrofit spring on an RMD-X8: 9:1, 0.00026 kg m2 rotor, 2155.4 N m/rad, 0.3336 deg play, 44 mN m friction, 6 A limit
    rm = dict(jm=.00026*81, k=2155.4, zeta=.1, ks=16400, jh=.0005, jl=.05, fric_fixed=.044, fric_load=0., gap=np.radians(.3336), peak=6*1.393, wmax=7.5, ratio=9, name='rmd')
    host = (1/479., .002); row = {}
    def limit(z):
        lp = Loop(dict(rm, zeta=z), 500, host, 'torque', ('locked',)); last = 0.
        for q in np.geomspace(.05, 50, 160):
            if lp.eig('locked', [(1, lp.pid(q, 0, 0, 100))]) >= 1: break
            last = q
        return last
    zs = np.geomspace(.05, 1.5, 40); lim = [limit(z) for z in zs]; zfit = float(zs[int(np.argmin(np.abs(np.log(np.array(lim)/1.4))))])
    rm['zeta'] = zfit                                    # one number fitted: damping that reproduces the published gain limit
    amps = (.5, 1., 1.25, 2., 5.); fr = np.geomspace(.5, 200, 90)
    for lab, s, g in (('open', 'none', [0., 100.]), ('closed', 'torque', [1., 0., 0., 100.])):
        for play in (1., 0.):
            row[f'{lab}_{"play" if play else "no_play"}'] = {str(A): nl.bandwidth(rm, 500, host, s, g, A, freqs=fr, dc=True, play=play, bits=(14, 12)) for A in amps}
    R.append(dict(case='RMD-X8 with a retrofitted 2155 N m/rad spring', measured='original motor without the spring at best 10.3 Hz at 1 N m; with the spring, open loop at best 8.1 Hz at 5 N m; spring feedback at best 30.3 Hz at 1.25 N m; gain unstable above about 1.4', simulated=row, kp_limit_undamped=lim[0], damping_fitted_to_gain_limit=zfit, hand_play={str(A): h_play_freq(rm, A) for A in amps}, hand_no_play=h_open(rm), assumed='479 Hz host loop with 2 ms delay, 500 Hz current loop, 7.5 rad/s speed limit at 12 V', url='https://arxiv.org/abs/2605.24127'))
    f0 = 13/np.sqrt(1+np.sqrt(2))                        # Valkyrie elbow: only passive 13 Hz and closed 70 Hz are published
    R.append(dict(case='Valkyrie elbow, series elastic', measured='13 Hz passive, 70 Hz with torque feedback', torque_per_output_at_70Hz=(70/f0)**2-1, url='https://sites.utexas.edu/hcrl/wp-content/uploads/sites/3888/2016/01/jfr-valkyrie-actuator-control-final.pdf'))
    f1 = 24/np.sqrt(1+40/10)
    R.append(dict(case='ANYdrive, series elastic, 40 N m peak', measured='70 Hz at low amplitude, 24 Hz at 10 N m', implied_natural_hz=f1, amplitude_where_70Hz_runs_out=40/((70/f1)**2-1), note='spring rate not in this source; assumes peak torque is the limit', url='https://echord.eu/public/wp-content/uploads/2018/01/D3.3-Integrated-Electronics-MODUL.pdf'))
    R.append(ut_delay())
    return R

def hand():
    R = []
    for j in json.load(open(pathlib.Path(__file__).with_name('mech.json'))):
        if j[0] == '_': continue
        m = mech(j); row = dict(joint=j, natural_hz=fn(m), current_only_hz=h_open(m), friction_at_quarter_load=h_friction(m, .25*m['peak']), smallest_followed=h_smallest(m, .25*m['peak']))
        for fr in (.02, .1, .25): row[f'authority_{fr}'] = min(h_authority(m, fr*m['peak']), h_speed(m, fr*m['peak'])); row[f'play_{fr}'] = h_play_freq(m, fr*m['peak']) if m['gap'] else None
        R.append(row)
    return R
if __name__ == '__main__':
    from studies.outputloop.study import clean
    d = dict(hand=hand(), published=published()); json.dump(clean(d), open(OUT/'checks.json', 'w'), indent=1)
