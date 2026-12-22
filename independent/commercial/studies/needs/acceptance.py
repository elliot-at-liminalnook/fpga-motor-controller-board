"""Every acceptance number, the value the task physics gives, and what each kind of drive delivers.

sense 'max': the number is a ceiling on something bad.  'min': it is a floor on something good.
factor > 1 means the project's number is that many times stricter than the derived one.
"""
import math
from . import physics as p

CON, REQ, EVA = 'reve/reference/contract.json', 'REQUIREMENTS.md', 'docs/rev-e/EVALUATION.md'
BAND = 1.5          # within this factor either way the number counts as physically derived
CABLE = p.CABLE_LOSS * p.HEAVY_LOAD


def verdict(factor):
    if factor is None:
        return 'unprovable'
    return 'tighter than needed' if factor >= BAND else 'looser than needed' if factor <= 1 / BAND else 'physically derived'


def tightness(sense, stated, derived):
    return None if derived is None else derived / stated if sense == 'max' else stated / derived


def rows():
    """id, name, unit, sense, stated, where, derived, value under the other defensible choice, that choice, reason"""
    bw, loose = p.bandwidth_for(), p.bandwidth_for(miss=p.LOOSE_MISS)
    margin = p.margin_nominal()
    cable, easy = 'single cable stage', '10 % miss and 45 deg margin'
    slow = 'current loop missing 10 %'
    tendon = 'loss measured on a real tendon finger'
    push = p.jump()
    lo, hi = 'max', 'min'
    return [dict(zip(('id', 'name', 'unit', 'sense', 'stated', 'where', 'derived', 'other', 'other_case', 'reason'), r)) for r in [
        ('A01', 'Finger current error near zero', 'mA', lo, 2, f'{CON} signed_phase_peak_A.P.absolute_A', 1e3 * p.finger_offset(), 1e3 * p.finger_offset(p.TENDON_PACT), tendon,
         'A third of projected tendon friction, 0.0047 N.m, which is probably low. Gentle touch needs 1.2 mA, which friction hides anyway: use a pad force sensor'),
        ('A02', 'Heavy current error near zero', 'mA', lo, 20, f'{CON} signed_phase_peak_A.H.absolute_A', 1e3 * p.heavy_offset(), 1e3 * p.heavy_offset(CABLE), cable,
         'A third of the 0.39 N.m left after a friction model of one planetary actuator. The cable stage loses 0.4 %'),
        ('A03', 'Current gain error', '% of reading', lo, .5, f'{CON} current.relative_error', 100 * p.gain_error(), None, None,
         'A third of the torque lost when the magnets warm by 40 K at 0.107 % per K'),
        ('A04', 'Finger current noise, 0-100 Hz', 'mA RMS', lo, 1, f'{CON} signed_phase_peak_A.P.band_noise_A', 1e3 * p.finger_noise_rms(), None, None,
         'A third of the 0.025 N RMS allowed while tracking a moving force'),
        ('A05', 'Heavy current noise, 0-100 Hz', 'mA RMS', lo, 10, f'{CON} signed_phase_peak_A.H.band_noise_A', 1e3 * p.heavy_noise_rms(), 1e3 * p.heavy_noise_rms(CABLE), cable,
         'A third of the same friction error, taken as one standard deviation. Near standstill only: friction may not hide it in a joint that keeps moving'),
        ('A06', 'Finger smallest repeatable change', 'mA', lo, 5, f'{CON} signed_phase_peak_A.P.change_A', 1e3 * p.finger_step(), None, None,
         "The project's own example, 0.1 N at 35 mm"),
        ('A07', 'Heavy smallest repeatable change', 'mA', lo, 50, f'{CON} signed_phase_peak_A.H.change_A', 1e3 * p.heavy_step(), 1e3 * p.heavy_step(CABLE), cable,
         'The friction error that remains after a fitted model. Near standstill only: friction is nearly constant in a joint that keeps moving, so a small change can reach the output. That case is unknown'),
        ('A08', 'Error of a small change; 29 of 30 right signs', '%', lo, 20, f'{CON} current.relative_step_error', None, None, None,
         f'A test rule. 29 of 30 shows only that at least {100 * p.binomial_lower(29, 30):.0f} % of signs are right, with 95 % confidence'),
        ('A09', 'Current loop update', 'kHz', hi, 20, f'{CON} local.frequency_Hz', 1e-3 * max(p.update_rate_for(bw, margin), p.electrical_rate()), 1e-3 * max(p.update_rate_for(loose, p.LOOSE_MARGIN), p.electrical_rate()), easy,
         'Leaves the A13 margin at the A12 bandwidth when a whole period is spent computing. A drive that computes faster needs less'),
        ('A10', 'Current sample to new duty', 'us', lo, 50, f'{CON} local.sample_to_output_us', 1e6 * p.loop_delay_for(bw, margin) / 1.5, 1e6 * p.loop_delay_for(loose, p.LOOSE_MARGIN) / 1.5, easy,
         'Two thirds of the total delay that leaves the A13 margin at the A12 bandwidth'),
        ('A11', 'Update timing jitter', 'us', lo, .5, f'{CON} local.jitter_us', 1e6 * p.sample_slip(), None, None,
         f'Right for the instant of sampling against the switching pattern, which timer hardware sets. Computing may vary by about {1e5 * p.loop_delay_for(bw, margin):.0f} us, a tenth of the delay budget'),
        ('A12', 'Current loop bandwidth', 'Hz', hi, 1000, f'{CON} local.bandwidth_Hz', bw, loose, 'misses 10 %',
         'Misses 5 % of a 50 Hz torque sine, the share A16 allows'),
        ('A13', 'Phase margin', 'deg', hi, 45, f'{CON} local.margin_deg', margin, None, None,
         f"Nominal margin that still leaves 30 deg when inductance falls to 52 %, the project's own outside case. A nominal 45 deg leaves {90 - 45 / .52:.1f} deg"),
        ('A14', 'Current step overshoot', '%', lo, 15, f'{CON} local.overshoot_fraction', 100 * (72 / 60 - 1), None, None,
         'Room between a 60 A request and the 72 A trip comparison. That trip has no hardware qualification either'),
        ('A15', 'Local stiffness loop', 'kHz', hi, 2, f'{CON} local.interaction_Hz', 1e-3 * p.stiffness_rate(), 1e-3 * p.stiffness_rate(miss=p.LOOSE_MISS), slow,
         'Holds 5,000 N/m at the hand (10 N moves it 2 mm) on the light arm rotor with a factor of two in hand. A slower current loop leaves less delay to spend, so it needs a faster stiffness loop'),
        ('A16', 'Output torque bandwidth', 'Hz', hi, 50, f'{CON} local.output_torque_Hz', p.torque_bandwidth(), p.torque_bandwidth(miss=p.LOOSE_MISS), 'misses 10 %',
         f'Misses 5 % of a 0.2 s push. A 1,614 N.m/rad gear resonates at {p.gear_resonance(1614):.0f} Hz, so the gear decides'),
        ('A17', 'Disturbance to first corrective duty', 'ms', lo, 1, f'{CON} local.disturbance_to_first_duty_us', 1e3 * p.reaction_time(), 1e3 * p.reaction_time(miss=p.LOOSE_MISS), slow,
         'Keeps contact under 10 N at 0.12 m/s on the stiff 25 N/mm wall. On the 2.5 N/mm surface no reaction is needed'),
        ('A18', 'Command and state rate per joint', 'kHz', hi, 1, f'{CON} coordination.period_us', 1., .25, 'each joint closes its own stiffness loop',
         f'Lowest rate at which our simulated two-limb grasp was stable at both delays with the host closing the loop. It fails at 250 Hz, and at 500 Hz with one period of delay. A legged machine stood at 250 Hz. With local stiffness, planned motion needs {p.planned_rate():.0f} Hz'),
        ('A19', 'Timing spread between joints', 'us', lo, 5, f'{CON} coordination.skew_us', 1e6 * p.skew(), None, None,
         '1 N of false squeeze at 1 m/s between two stiff limbs. Known, corrected spread is over 50 times less harmful in our fleet simulation'),
        ('A20', 'Command bytes per joint', 'bytes', hi, 48, f'{CON} coordination.command_bytes', None, None, None,
         'A message format, not a task. moteus sends the same fields in 37 bytes'),
        ('A21', 'Delivery deadline in the cycle', 'us', lo, 945, f'{CON} coordination.delivery_us', None, None, None,
         'Bookkeeping: 1,000 us period less 50 and 5 us allowances. Follows from A18 and A19'),
        ('A22', 'Periods tested without a timing miss', 'periods', hi, 1e6, f'{CON} coordination.epochs', None, None, None,
         f'No finite run proves a bound. A clean million still allows {p.misses_not_excluded(1e6) * 28.8e6:.0f} misses in eight hours. Showing under 1 % loss takes {p.epochs_for(.01)} periods'),
        ('A23', 'Fault record length', 'ms', hi, 100, f'{CON} history.span_ms', 1e3 * (.1 + p.stop_time()), None, None,
         'Must reach back over a 100 ms command timeout and forward until a braked joint stops, 217 ms. The project keeps 75 and 25 ms'),
        ('A24', 'Optional fast record length', 'ms', hi, 2000, f'{CON} history.optional_ms', 1e3 * p.current_fault_time(.365, 900e-6), None, None,
         'Ten electrical time constants of the slowest winding. Longer events are slow enough for the 2 kHz record'),
        ('A25', 'Spare logic, memory, arithmetic and clock', '%', hi, 20, f'{CON} compute.logic_reserve', None, None, None,
         'A design habit. No task fails at 19 %'),
        ('A26', 'Heavy peak current', 'A', hi, 60, f'{CON} tasks.heavy.peak_A', None, None, None,
         f'An owner goal in the wrong unit. It means 34.6 N.m at 8:1, or 40 A at 12:1. At a 0.2 m knee lever that jumps 0.3 m with {34.56 / push["nm_per_kg"]:.0f} kg per leg. No robot is named'),
        ('A27', 'Heavy holding current', 'A', hi, 30, f'{CON} tasks.heavy.hold_A', None, None, None,
         f'An owner goal in the wrong unit. It means 17.3 N.m, or holding {17.28 / push["hold_nm_per_kg"]:.1f} kg at 0.2 m for ever'),
        ('A28', 'Heavy burst, short', 's', hi, .2, f'{CON} tasks.heavy.burst_s[0]', push['push_s'], None, None,
         'Push-off time for a 0.3 m jump over a 0.25 m stroke'),
        ('A29', 'Heavy burst, long', 's', hi, 2, f'{CON} tasks.heavy.burst_s[2]', push['push_s'], None, None,
         'Same jump. A slow lift at full torque would need it, and nobody has asked for one'),
        ('A30', 'Heavy joint speed', 'rad/s', hi, 12, f'{CON} tasks.heavy.joint_speed_rad_s', push['joint_rad_s'], None, None,
         'Take-off speed of a 0.3 m jump at a 0.2 m lever'),
        ('A31', 'Heavy joint speed, challenge', 'rad/s', hi, 24, f'{CON} tasks.heavy.challenge_rad_s', push['joint_rad_s'], None, None,
         'Same jump. 24 rad/s is a 1.2 m jump'),
        ('A32', 'Fingertip torque sine, 50 Hz', 'mN.m', lo, .7, f'{CON} tasks.joint.finger_sine_Nm', 1e3 * p.TENDON, 1e3 * p.TENDON_PACT, tendon,
         'Projected tendon friction, probably low. A smaller change need not reach the fingertip'),
        ('A33', 'Brushed finger current peak', 'A', lo, .75, f'{CON} tasks.brushed.search_A', None, None, None,
         "A search level. In the project's own runs 74 of 96 motors passed it and the job score moved by two"),
        ('A34', 'Task retention, average', '%', hi, 90, f'{CON} tasks.grip.retention', None, None, None,
         f"The owner's question, not physics. With 128 pairs, {p.passes_needed(128, .9)} must pass before 90 % is shown"),
        ('A35', 'Task retention, each family', '%', hi, 75, f'{CON} tasks.grip.floor', None, None, None,
         f'Same. With 24 cases, {p.passes_needed(24, .75)} must pass before 75 % is shown'),
    ]]


def missing():
    """Numbers the project does not set and the physics says it needs."""
    return [dict(zip(('id', 'name', 'unit', 'sense', 'derived', 'reason'), r)) for r in [
        ('N01', 'Torque gone after a drive fault, noticing it included', 'ms', 'max', 1e3 * p.cutoff_time(),
         f'From rest and unloaded, a heavy drive stuck at full torque moves the hand 5 mm in this time. {1e3 * p.cutoff_time(load=p.HOLD_LOAD):.1f} ms when a 17.28 N.m load pushes the same way. At speed it is the extra travel over a healthy joint'),
        ('N02', 'Voltage clamp acting, full 12-cell pack', 'us', 'max', .5e6 * p.overvoltage_time(50.4, 54, 250.2, 470e-6),
         "Half the time the project's braking example takes to pass 54 V. A nine-cell pack allows four times longer"),
        ('N03', 'Joint reacts to lost commands', 'ms', 'max', 50,
         'A choice, not a limit. At 4 rad/s the hand travels 32 mm in 20 ms, 80 mm in 50 ms and 160 mm in 100 ms. 20 ms stopped healthy arms when the computer paused (studies/capstone), and studies/package ran at 50 ms'),
    ]]


# What each system delivers. (low, high): fails at low, passes at high, nothing tested between.
# ('after', t): t is counted from the moment somebody notices the fault, and nobody has timed the noticing.
# ('range', low, high): depends on conditions nobody has measured, here converter noise and temperature.
# None = no evidence. Labels: executed (vendor code), documented, simulated (by us or the project), calculated.
# Heavy rows use 8:1 gearing throughout, because the contract's amperes do.
EMU, ADA, FLT = 'emulator/README.md', 'adapters/moteus/README.md', 'studies/fleet/results/need.json'
PAT = 'studies/needs/patched.jsonl'
MOT, MKT, ARC = 'evidence/moteus/', '@docs/independent-commercial/MARKET.md', '@docs/independent-commercial/ARCHITECTURE.md'
SYSTEMS = ('stock', 'settings', 'patched', 'supervisor', 'certified', 'reve')
same = lambda v, label, src: dict.fromkeys(('stock', 'settings', 'supervisor'), (v, label, src))
HOT = {**same(.1, 'simulated', '^reve/evidence/reduction-detail.csv'), 'patched': (.1, 'simulated', '^reve/evidence/reduction-detail.csv')}     # warm, 40 C air, nine cells
DELIVERED = {
    'A01': {**same(10.96, 'executed', MOT + 'current.json'), 'reve': (1.558, 'simulated', 'bench/baseline.json')},
    'A02': {**same(61.3, 'executed', MOT + 'current.json'), 'certified': (374, 'documented', MKT), 'reve': (21.13, 'simulated', 'bench/baseline.json')},
    'A04': {**same(('range', .951, 5.59), 'executed', MOT + 'current.json'), 'reve': (('range', .0645, 3.486), 'simulated', 'bench/baseline.json')},
    'A05': {**same(33.3, 'executed', MOT + 'current.json'), 'reve': (21.49, 'simulated', 'bench/baseline.json')},
    'A06': {**same((5, 50), 'executed', MOT + 'increments_c1.json'), 'reve': ((5, math.inf), 'simulated', '^docs/rev-e/INCREMENTS.md')},
    'A07': {**same(50, 'executed', MOT + 'increments_x1.json'), 'reve': (50, 'simulated', '^docs/rev-e/INCREMENTS.md')},
    'A09': {**same(15, 'documented', ADA), 'patched': (15, 'documented', ADA), 'certified': (50, 'documented', MKT), 'reve': (20, 'simulated', '^docs/rev-e/REGULATION.md')},
    'A10': {**same(33.4, 'calculated', EMU), 'reve': (50, 'simulated', '^docs/rev-e/EVALUATION.md')},
    'A12': {'stock': (652, 'executed', MOT + 'bandwidth.json'), 'settings': (1292, 'executed', MOT + 'bandwidth.json'), 'supervisor': (1292, 'executed', MOT + 'bandwidth.json'), 'reve': (1038, 'simulated', '^docs/rev-e/LOOP.md')},
    'A13': {'stock': (86.5, 'executed', MOT + 'bandwidth.json'), 'settings': (72.1, 'executed', MOT + 'bandwidth.json'), 'supervisor': (72.1, 'executed', MOT + 'bandwidth.json'), 'reve': (66.28, 'simulated', '^reve/evidence/returns-checks.csv')},
    'A14': {'reve': (10.4, 'simulated', '^docs/rev-e/LOOP.md')},
    'A15': {**same(15, 'documented', ADA), 'patched': (15, 'documented', ADA), 'certified': (25, 'documented', MKT), 'reve': (2, 'simulated', '^docs/rev-e/EVALUATION.md')},
    'A18': {**same(1, 'simulated', 'studies/fleet/fleet.json'), 'patched': (1, 'simulated', 'studies/fleet/fleet.json'), 'reve': (1, 'simulated', '^docs/rev-c/FLEET.md')},
    'A19': {**same(453, 'executed', EMU), 'patched': (43.5, 'executed', PAT), 'reve': (4.109, 'simulated', '^docs/rev-c/SYNCHRONY.md')},
    'A23': {**same(0, 'documented', '~docs/reference/configuration.md'), 'patched': (100, 'executed', PAT), 'reve': (100, 'simulated', '^docs/rev-c/RECORDER.md')},
    'A25': {**same(6.7, 'calculated', 'firmware/results/size.json'), 'patched': (.8, 'calculated', 'firmware/results/size.json')},
    'A28': {**HOT, 'certified': (1, 'documented', MKT)},
    'A29': {**HOT, 'certified': (1, 'documented', MKT)},
    'A30': {**same(17.43, 'simulated', '^docs/rev-e/REDUCTION.md'), 'patched': (17.43, 'simulated', '^docs/rev-e/REDUCTION.md')},
    'A31': {**same(17.43, 'simulated', '^docs/rev-e/REDUCTION.md'), 'patched': (17.43, 'simulated', '^docs/rev-e/REDUCTION.md')},
    'N01': {'stock': (math.inf, 'executed', EMU), 'settings': (math.inf, 'executed', EMU), 'patched': (math.inf, 'executed', PAT),
            'supervisor': (('after', .044), 'calculated', 'architecture/supervisor.json'), 'certified': (('after', 6.3), 'documented', 'architecture/supervisor.json')},
    'N02': {**dict.fromkeys(('stock', 'settings', 'patched'), (1267, 'calculated', '^docs/rev-e/INTERLOCK.md')), 'supervisor': (5, 'calculated', ARC)},
    'N03': {'stock': (101, 'executed', EMU), 'settings': (20, 'documented', '~docs/protocol/registers.md'), 'patched': (20.03, 'executed', PAT), 'supervisor': (20, 'documented', '~docs/protocol/registers.md'), 'reve': (5, 'simulated', '^docs/rev-c/COMMANDS.md')},
}


def meets(sense, target, got):
    """yes, no or unknown, with no rounding allowance. A pair means failed at the first and passed at the second."""
    if target is None or got is None:
        return 'unknown'
    if isinstance(got, tuple) and got[0] == 'after':
        return 'no' if got[1] > target else 'unknown'
    if isinstance(got, tuple) and got[0] == 'range':
        ends = {meets(sense, target, x) for x in got[1:]}
        return ends.pop() if len(ends) == 1 else 'unknown'
    if isinstance(got, tuple):
        bad, good = got
        return 'yes' if target >= good else 'no' if target <= bad else 'unknown'
    eps = 1e-9 * abs(target)
    return 'yes' if (got <= target + eps if sense == 'max' else got >= target - eps) else 'no'
