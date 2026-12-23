"""The same steps for a real moteus x1, through the maker's own Python library. NEVER RUN on hardware: nobody here has a drive. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.hardware            prints the plan and opens nothing

For the owner alone, by hand, from a Python prompt. The kit does nothing that moves unless this exact line is typed for EACH step that moves:
    <step> moves the joint and nobody is within its reach
Only ordinary messages are used: position mode with its scales (registers 0x020 to 0x027), stop, and one query with mode, position, velocity, currents, power, voltage and fault (0x000 to 0x00f, vendor/moteus/docs/protocol/registers.md).
What the owner must bring and this file cannot know: `coil(on)`, which throws the relay of the brake coil, `sensors()`, which gives (joint angle rad, its time, flange N.m, its time), and the weighed arm (N.m, error N.m).
The times may come from any clock, but each must be the time that reading was TAKEN: a time made up at the call hides a dead sensor.
    s = session(link, coil, sensors, arm=(17.3, .3), folder='day1'); s.do('look'); s.do('winding'); ...
    python3 -B -m independent.commercial.studies.benchday.report day1            the verdict in words, after any step, also after one that broke down"""
import math, sys
from . import kit, steps
from .player import MODE, Player
from .steps import SAY_NOTHING
TAU = math.tau; SENTENCE = '{} moves the joint and nobody is within its reach'


def ask(step, read=input):
    """The typed yes. Anything but the exact sentence is a no, and so is a program feeding the prompt."""
    if read is input and not sys.stdin.isatty(): return False
    print(f'\n{step.title}\n' + '\n'.join('  must be true: ' + b for b in step.before)); return read('type the sentence, or press Enter to leave it: ').strip() == SENTENCE.format(step.id)


def split(mode, code):
    """Codes 96 to 106 say that a limit holds the drive back while it works on (vendor/moteus/fw/error.h:57-71). They are no reason to stop."""
    return 0 if mode == 10 and 96 <= code <= 106 else code


class Drive:
    made_by = 'hardware'
    def __init__(self, link, coil, sensors, id=1, port=0, watchdog_s=.02):
        """link: openstack/interface Link (send, poll, now, wait_until), as studies/firstjoint/record.py uses it."""
        from ...openstack.interface.drive import library
        self.m = m = library(); r = m.QueryResolution(); r.q_current = r.d_current = r.power = r.voltage = m.multiplex.F32 if hasattr(m, 'multiplex') else m.F32; self.c = m.Controller(id=id, query_resolution=r); self.link, self.coil, self.sensors, self.id, self.port, self.dog = link, coil, sensors, id, port, watchdog_s

    def order(self, f, zero):
        """One frame of player.py -> the maker's message. Units: turns, turns/s, N.m. No position given means: no position held."""
        if f[6] == 0: return self.c.make_stop(query=True)
        return self.c.make_position(position=math.nan if math.isnan(f[0]) else (f[0] + zero) / TAU, velocity=f[1] / TAU, feedforward_torque=f[2], kp_scale=f[3], kd_scale=f[4], maximum_torque=f[5], ilimit_scale=0., velocity_limit=math.nan, accel_limit=math.nan, watchdog_timeout=self.dog, query=True)      # no memory in the loop, no reshaping of the path by the drive

    def play(self, frames, limits, zero):
        from ...openstack.interface.core import Frame
        from ...openstack.interface.drive import pad
        p, rows, new, R, t0 = Player(frames, limits, zero), [], None, self.m.Register, self.link.now(); k = 0; seen = (None,) * 4; on = False; broke = None
        try:
            while (f := p.next(new, *seen)) is not None:
                if bool(f[7]) != on: on = bool(f[7]); self.coil(on)
                if f[MODE] != SAY_NOTHING: self.link.send([Frame('canfd', pad(self.order(f, zero[0]).data), self.id | 0x8000, True, self.port)])
                k += 1; self.link.wait_until(t0 + k * 1e-3); new = None; q, ta, F, tf = self.sensors(); seen = q, F, ta, tf; num = lambda x: math.nan if x is None else x
                for _, g in self.link.poll():
                    if g.port == self.port and g.id >> 8 & 0x7f == self.id:
                        v = self.m.moteus.parse_reply(g.data); new = dict(t=self.link.now(), mode=int(v[R.MODE]), fault=split(int(v[R.MODE]), int(v[R.FAULT])), pos=v[R.POSITION] * TAU, vel=v[R.VELOCITY] * TAU, iq=v[R.Q_CURRENT], id=v[R.D_CURRENT], vq=math.nan, vd=math.nan, volt=v[R.VOLTAGE], power=v[R.POWER], ta=num(ta), angle=num(q), tf=num(tf), force=num(F), coil=float(on)); rows.append([new[c] for c in kit.COLS])
        except (Exception, KeyboardInterrupt) as e: broke = f'broke down: {type(e).__name__}'      # what was recorded until then is kept
        finally:
            self.coil(False); self.link.send([Frame('canfd', pad(self.c.make_stop(query=True).data), self.id | 0x8000, True, self.port)])      # whatever happened: brake closed, drive off
        return dict(rows=rows, why=broke or p.why)

    def reading(self, what): raise kit.NotDone('the locked readings need the stop board and its own recorder. This kit does not start them on hardware')


def session(link, coil, sensors, arm, folder): return kit.Session(Drive(link, coil, sensors), arm, ask, folder)


if __name__ == '__main__': print('Nothing is opened and nothing is sent. The plan:\n'); print('\n'.join(f"{s.id:8s} {'needs: ' + repr(SENTENCE.format(s.id)) if s.moves else 'does not move'}" for s in steps.LIST))
