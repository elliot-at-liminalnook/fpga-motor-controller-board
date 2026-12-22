"""Moves joints along smooth paths and holds the rest still. The same file runs one knee, a leg and 24 joints.

moves      joint = [[start_s, lasts_s, to_rad], ...]    times on the test's own clock
stiffness  joint = share of the drive's own stiffness   1 if not listed
guard_rad  stop everything if a joint is further than this from its target
own_weight send the torque that carries the robot's weight and motion (needs a robot that hangs from a stand)
A joint this robot does not have is skipped; the report names it."""
import math


def path(start, moves, t):
    """Position, speed and acceleration of a path that starts and ends every move at rest."""
    q, v, a = start, 0., 0.
    for s, d, to in moves:
        if t < s: break
        u = min(1., (t - s) / d); h = to - q; q, v, a = (to, 0., 0.) if u >= 1 else (q + h * u**3 * (10 - 15 * u + 6 * u * u), h * 30 * (u * (1 - u))**2 / d, h * 60 * u * (1 - u) * (1 - 2 * u) / d**2)
    return q, v, a


def script(bot, args):
    yield from bot.start()
    q0 = {n: bot[n].position for n in bot.names}; moves, soft = args.get("moves", {}), args.get("stiffness", {}); guard = args.get("guard_rad", .1)
    while True:
        at = [path(q0[n], moves.get(n, []), bot.t) for n in bot.names]
        tau = bot.model.inverse(*(list(x) for x in zip(*at))) if args.get("own_weight", True) else [0.] * len(at)
        for n, (q, v, _), f in zip(bot.names, at, tau):
            off = bot.last_ask(n) - bot[n].position
            if abs(off) > guard: bot.abort(f"{n} is {off:+.3f} rad from its target")
            bot.command(n, position=q, velocity=v, torque=f, stiffness=soft.get(n, 1.))
        yield
