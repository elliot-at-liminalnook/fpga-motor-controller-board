"""Turns wire changes and the board's log into plain sentences. SPDX-License-Identifier: MIT

A sentence holds no number of its own. Its time is the time of the change it tells. A log text without a sentence is shown as it is, never dropped (test: every text in the stored result tables has one)."""
from ...joint.cases.faults import KINDS
from ...joint.image.settings import FAULT as OURS
BROKE = {                                                          # (part, kind) -> what we broke
    ('drive', 'hang'): "the drive's program freezes", ('drive', 'hang_full'): "the drive's program freezes with full voltage on the motor", ('drive', 'wrong_volts'): 'the drive puts a strong wrong voltage on the motor, whatever its program asks', ('drive', 'current_scaled'): 'all current readings of the drive become too small',
    ('drive', 'gear_slip'): 'the gear starts to slip: it carries less than the arm weighs', ('drive', 'gear_broken'): 'the coupling between motor and arm breaks', ('drive', 'lead_cut'): "the drive's supply wire is cut", ('drive', 'limit_lost'): 'the current limit in the drive\'s memory is lost, and every order also asks for far too much torque',
    ('brake', 'no_grip'): 'the brake loses its grip. Nobody can see that yet', ('board', 'power_lost'): 'the stop board loses its own power', ('board', 'processor_dead'): "the watching board's processor dies", ('host', 'silent'): 'the robot computer stops sending orders', ('supply', 'battery_lost'): 'the battery is disconnected'}
MAKER = {33: 'motor driver fault', 34: 'voltage too high', 35: 'motor angle sensor fault', 38: 'too hot', 40: 'voltage too low', 49: 'too far from the ordered position', 50: 'speed too far from the ordered speed'}      # vendor moteus fw/error.h names, in our words
PLAIN = {74: 'the current is not what it asked for', 75: 'the voltage it needs does not fit the motion', 68: 'its current readings do not add up', 66: 'the stop wire is open', 67: 'no fresh permission came from the robot computer', 65: 'its guard timer ran out', 64: 'its main loop stands still', 63: 'a watchdog restarted it'}
LOG = {                                                            # text in the board's log -> (who, sentence)
    'health wire quiet: brake': ('watching board', "The board misses the drive's pulses and switches the brake coil off."), 'health wire never started: brake stays closed': ('watching board', 'No pulse ever came from the drive. The board keeps the brake closed.'),
    'planned stop: brake': ('watching board', 'The board switches the brake coil off for a planned stop. The healthy drive slows the arm meanwhile.'), 'branch cut: brake': ('watching board', 'This branch is about to lose its supply, so the board closes this brake too.'),
    'reset': ('watching board', 'The board holds the drive off with the reset wire and the stop wire.'), 'supply cut': ('supply board', 'The board cuts the supply of this branch.'), 'main contactor dropped': ('supply board', 'The board drops the main contactor: the whole robot loses its supply.'),
    'joint off its path': ('watching board', 'The board sees that the arm is too far from the ordered path.'), 'joint moves faster than ordered': ('watching board', 'The board sees that the arm moves faster than ordered.'), 'joint too fast': ('watching board', 'The board sees that the arm is far too fast.'),
    'motor and joint angle disagree': ('watching board', 'The board sees that motor and arm no longer turn together.'), 'drive silent on the bus': ('watching board', 'The board notices that the drive no longer answers messages.'), 'drive silent on the bus, pulses present': ('watching board', 'The board notices: pulses arrive, but no answers to messages.'),
    'drive reports a fault': ('watching board', 'The board reads in a message that the drive reports a fault.'), 'drive has gone quiet or reports a fault': ('watching board', 'A second rule of the board agrees: the drive is quiet or reports a fault.'), 'drive ignores the stop wire': ('watching board', 'The board sees that the drive does not obey the stop wire.'),
    'branch voltage too high': ('watching board', 'The board measures too much voltage on the branch.'), 'branch voltage lost': ('watching board', 'The board measures that the branch has lost its voltage.'), 'branch current too high': ('watching board', 'The board measures too much current in the branch.'),
    'clamp on without cause': ('watching board', 'The board sees the braking resistor on for longer than it can explain.'), 'joint still moves after the stop': ('watching board', 'The board sees that the arm still moves although the brake should hold it.'), 'angle sensor bad': ('watching board', 'The board no longer trusts the arm angle sensor.'), 'angle signal missing': ('watching board', 'The board gets no signal from the arm angle sensor.'),
    'brake current too high': ('watching board', 'The board measures more current in the brake coil than it should.'), 'no brake current': ('watching board', 'The board expects the brake coil to be on but measures no current in it.'),
    'joint outside its range': ('watching board', 'The board sees the arm outside its allowed range.'), 'robot computer silent': ('watching board', 'The board notices that the robot computer sends nothing.'), 'health pulses missing but the drive answers': ('watching board', 'The board notices: the drive answers, but its pulses are missing.'), 'branch switch did not open': ('supply board', 'The board believes that the branch switch did not open.'),
    'processor silent: brakes, then reset, then cut': ('timer chips', "The board's program is silent. Timer chips close the brakes, then reset the drives, then cut the supply."), 'wrong answer to the robot computer: everything stops': ('robot computer', 'The board gives a wrong answer to the check question. Everything stops.'),
    'board has no power': ('watching board', 'Without power the board lets go of every wire. Every wire then says stop.'), 'stop button': ('person', 'Somebody presses the stop button.')}
ORDER = 'we broke|person|drive|watching board|timer chips|brake|supply board|robot computer|nobody'.split('|')


OBEYS = .3                                                        # ms from a reset or an open stop wire to a motor that is off: 11 us or two control periods in joint/drives.py, and the steps of the film


def code(c): return PLAIN.get(c) or MAKER.get(c) or OURS.get(c) or f'error {c}'


def first(changes, state, after): return next((t for t, s in changes if s == state and t > after), None)


def story(lamps, codes, log, faults=(), asked=None, told=None, n=1):
    """[{t, joint, who, text}] in the order of time. t in ms from the zero moment. The start-up is left out."""
    out = []; put = lambda t, who, text, joint=None: out.append(dict(t=t, joint=joint if n > 1 else None, who=who, text=text)); begin = min([t for t, _ in faults] + ([asked] if asked is not None else []), default=None); log = [x for x in log if x[2] != 'started']
    for t, f in faults: put(t, 'we broke', 'BROKEN ON PURPOSE: ' + BROKE.get((f.part, f.kind), KINDS.get(f.part, {}).get(f.kind, f.kind).lstrip('* ')) + '. No part of the robot is told.', f.joint)
    if asked is not None: put(asked, 'person', 'Somebody asks for a planned stop.')
    for t, i, w in log:
        who, text = LOG.get(w, ('watching board', f'The board notes: {w}.'))
        if w == 'health wire quiet: brake' and [s for a, s in lamps.get(f'j{i or 0}.coil', []) if a < t - 1e-6][-1:] == [0]: who, text = 'timer chips', "The timer on the health wire runs out as well. The brake coil is already off."
        put(t, who, text, i)
    start = min([begin if begin is not None else 1e9] + [t for t, _, _ in log]) - 1.      # one millisecond of margin: a last pulse comes a little before the fault
    if start > 1e8: return out
    for i in range(n):
        p = f'j{i}.'; L = {k: lamps.get(p + k, []) for k in ('health', 'motor', 'coil', 'grips', 'stop_wire', 'reset')}
        t = first(L['health'], 0, start); t is not None and put(t, 'drive', "The drive's last health pulse. From here on its health wire is silent.", i)
        off = first(L['motor'], 0, start); at, c = next(((a, s) for a, s in codes.get(p + 'code', []) if s and off is not None and abs(a - off) < OBEYS), (None, 0))
        told_off = [t for t in (first(L['reset'], 1, start), first(L['stop_wire'], 0, start)) if t is not None]; ordered = off is not None and any(0 <= off - t < OBEYS and (at is None or at >= t) for t in told_off)
        if ordered and c != 66: put(off, 'drive', 'The motor output goes off, because the board ordered it.', i)      # any other code comes from the model: it stops the transistors of a drive in reset but lets its program run on, and that program then sees no current
        elif off is not None: put(off, 'drive', f'The drive switches its motor off: {code(c)} (error {c}).' if c else 'The motor output goes off.', i)
        coil = first(L['coil'], 0, start); same = lambda t, words: any(abs(a - t) < .06 and j in (i, None) and words in w for a, j, w in log)      # the log already tells it
        if coil is not None and not same(coil, 'brake'): put(coil, 'watching board', 'The brake coil goes off.', i)
        wire = first(L['stop_wire'], 0, start); wire is not None and not same(wire, 'reset') and put(wire, 'watching board', 'The stop wire opens and tells the drive to let go.', i)
        grip = first(L['grips'], 1, start)
        if grip is not None: put(grip, 'brake', 'The brake grips. From now on it holds the motor shaft.', i)
        elif coil is not None: put(None, 'brake', 'The brake never reached its grip in this film.', i)
    cut = first(lamps.get('branch.switch', []), 0, start); cut is not None and not any(abs(a - cut) < .06 and w == 'supply cut' for a, _, w in log) and put(cut, 'supply board', 'The branch switch opens. This branch has no supply.')
    burn = first(lamps.get('branch.clamp', []), 1, start); burn is not None and put(burn, 'supply board', 'The braking resistor switches on for the first time here: the voltage has climbed.')
    if told is not None and told > start: put(told, 'robot computer', 'The robot computer has heard of the stop and slows its orders down.')
    if not log and asked is None: put(None, 'nobody', 'No board, no drive and no program noticed anything in this film.')
    return sorted(out, key=lambda e: (e['t'] is None, e['t'] or 0., ORDER.index(e['who'])))
