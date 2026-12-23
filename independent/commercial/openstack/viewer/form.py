"""The recording file, the only thing the page knows. SPDX-License-Identifier: MIT

A `.json.gz` file. The page carries the very same bytes, so nothing can differ between file and page.

    format   'joint-recording/1'
    kind     'simulation' or 'measurement'. It decides the banner of the page. There is no default
    name, title, look, zero_is, evidence [{what, label}], made {...}
    view     [from, to] in ms: what the page shows first
    typical  optional: one sentence that says how usual this run is among others with the same fault
    beside   the role of the run to put beside the first one at the start, or null
    joints   [{name, hand_m, joined_to: null or the number of the joint before it, angle_from: 'level' or 'joint before'}]
    channels {key: {name, unit, step, digits, about}}      the drive's own numbers, once per joint. Keys starting with 'branch.' belong to the shared supply
    lamps    {key: {name, on, off, good, about}}           what a wire or part can say. good: 1 or 0, the state in healthy work, or null
                                                           follows (optional): another lamp. While that one is not in its healthy state, this one is marked as changed too
    runs     [{role, name, t, data, lamps, events, numbers, end, note}]. The first run is the one the page is about, the others can be put beside it
             numbers: the first one is shown large, the others under "more distances". note (optional): what must be known about the end of the film

Times are ms from the zero moment. In a run, `t` and each list of `data` are whole numbers written as differences: add them up and multiply by the step.
null means "no value at this moment", for a lamp too. A channel or lamp that a run does not have is missing, and the page then says "not recorded".
Where the rows of a run leave a hole, five times longer than its usual distance between rows, the page marks the last value as old.
Data keys are 'j0.angle' or 'branch.volts'. Lamps are [[t, state], ...], each state holds until the next. Events are [{t, joint, text, who}] and t may be null: "never".
"""
import gzip, io, json, math
FORMAT = 'joint-recording/1'
T_STEP = 1e-4                                                      # ms: 0.1 us, so that the exact moment of a fault survives


def pack(values, step):
    """Numbers -> differences of whole steps. nan or None -> null, and the difference then runs from the last real value."""
    out, last = [], 0
    for v in values:
        if v is None or not math.isfinite(v): out.append(None); continue
        k = round(v / step); out.append(k - last); last = k
    return out


def unpack(d, step):
    out, k = [], 0; per = round(1 / step)
    for x in d:
        if x is None: out.append(None); continue
        k += x; out.append(k / per)                                # dividing by a whole number gives the same double in Python and in the page
    return out


CHANNELS = {
    'angle': dict(name='Arm angle', unit='deg', step=.001, digits=1, about='from level, up is positive'),
    'plan': dict(name='Planned angle', unit='deg', step=.001, digits=1, about='what the robot computer wanted before anything went wrong'),
    'amps': dict(name='Motor current', unit='A', step=.01, digits=1, about='current that makes torque, at the peak of a phase'),
    'said_amps': dict(name='Current in the drive\'s last answer', unit='A', step=.01, digits=1, about='what the drive told the robot computer last. With a bad sensor this is not the real current'),
    'gear': dict(name='Torque of the gear on the arm', unit='N·m', step=.01, digits=1, about='what really moves or holds the arm'),
    'brake': dict(name='Friction the brake can give', unit='N·m', step=.001, digits=1, about='on the motor shaft, before the gear multiplies it'),
    'volts': dict(name='Voltage at the drive', unit='V', step=.01, digits=1, about='at the drive\'s own capacitor'),
    'branch.volts': dict(name='Voltage of the branch', unit='V', step=.01, digits=1, about='the cable that feeds the drives'),
    'branch.amps': dict(name='Current from the battery', unit='A', step=.01, digits=1, about='negative: braking energy goes back'),
}
LAMPS = {
    'health': dict(name='Health wire', on='pulses arrive', off='silent', good=1, about='the drive toggles it while its control loop runs'),
    'motor': dict(name='Motor output', on='on', off='off', good=1, about='the transistors that feed the motor'),
    'coil': dict(name='Brake coil', on='on, brake open', off='off', good=1, about='the coil holds the brake open. Without current springs close it'),
    'grips': dict(name='Brake', on='grips', off='does not grip', good=0, follows='coil', about='at least 90 % of this brake\'s full friction'),
    'stop_wire': dict(name='Stop wire', on='says run', off='open: let go', good=1, about='the drive lets go when it opens'),
    'reset': dict(name='Reset wire', on='holds the drive off', off='free', good=0, about='holds the drive\'s processor in reset'),
    'branch.watcher': dict(name='Watching board', on='watches', off='no longer runs', good=1, about='reads wires, sensors and messages, and works the brake'),
    'branch.acted': dict(name='Its first action', on='has acted', off='not yet', good=0, about='its first action of any kind'),
    'branch.switch': dict(name='Supply board', on='branch on', off='branch cut', good=1, about='the electronic switch for the branch'),
    'branch.contactor': dict(name='Main contactor', on='closed', off='open: whole robot off', good=1, about='the big switch behind the battery'),
    'branch.clamp': dict(name='Braking resistor', on='burns energy', off='idle', good=None, about='takes braking energy when the voltage climbs'),
}


def check(r):
    """Raises ValueError with a plain reason. Everything that writes a page calls this first."""
    def need(ok, why):
        if not ok: raise ValueError(f"recording {r.get('name', '?')!r}: {why}")
    need(r.get('format') == FORMAT, f'format must be {FORMAT!r}'); need(r.get('kind') in ('simulation', 'measurement'), "kind must be 'simulation' or 'measurement'"); need(r.get('joints') and r.get('runs'), 'needs at least one joint and one run'); need(r['kind'] == 'simulation' or r.get('evidence'), 'a measurement must say what was measured, with what and when (--source)'); n = len(r['joints'])
    for i, j in enumerate(r['joints']): b = j.get('joined_to'); need(b is None or 0 <= b < i, f'joint {i} must be joined to an earlier joint'); need(j.get('angle_from') in ('level', 'joint before'), f"joint {i}: angle_from must be 'level' or 'joint before'"); need(b is not None or j['angle_from'] == 'level', f'joint {i} has no joint before it')
    known = lambda k, table: k in table if k.startswith('branch.') else k[:1] == 'j' and k.split('.')[0][1:].isdigit() and int(k.split('.')[0][1:]) < n and k.split('.', 1)[1] in table
    for run in r['runs']:
        t = unpack(run['t'], T_STEP); need(len(t) > 1 and None not in t and all(b > a for a, b in zip(t, t[1:])), 'times must rise')
        for k, d in run['data'].items(): need(known(k, r['channels']), f'unknown channel {k}'); need(len(d) == len(t), f'{k} has {len(d)} values for {len(t)} times')
        for k, d in run['lamps'].items(): need(known(k, r['lamps']), f'unknown lamp {k}'); need(all(b[0] >= a[0] for a, b in zip(d, d[1:])), f'{k}: times must rise'); need(all(s in (0, 1, None) for _, s in d), f'{k} must be 0, 1 or empty')
    return r


def dumps(r): return gzip.compress(json.dumps(check(r), separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode(), 9, mtime=0)
def loads(b): return check(json.load(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(b)), 'utf-8')))
def load(path):
    with open(path, 'rb') as f: return loads(f.read())


def at(run, key, t, channels):
    """The value shown at time t: the last one stored at or before t. Never something in between."""
    ts = unpack(run['t'], T_STEP); k = max((i for i, x in enumerate(ts) if x <= t), default=None)
    return None if k is None or key not in run['data'] else unpack(run['data'][key], channels[key if key.startswith('branch.') else key.split('.', 1)[1]]['step'])[k]


def lamp_at(run, key, t):
    s = [v for a, v in run['lamps'].get(key, []) if a <= t]; return s[-1] if s else None
