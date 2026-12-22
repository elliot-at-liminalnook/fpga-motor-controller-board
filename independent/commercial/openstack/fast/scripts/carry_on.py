"""As demo/scripts/move.py, but a drive that stops answering, or switches itself off, is left alone while the others carry on.

move.py stops EVERY drive at the first problem. On one joint that is safe. A robot on its feet then falls. This program trades the
other way: it keeps working without knowing what the lost joint does. Same arguments as move.py. A lost joint stays lost."""
from independent.commercial.openstack.demo.scripts.move import path
from independent.commercial.openstack.interface.core import Fault


def script(bot, args):
    yield from bot.start()
    q0 = {n: bot[n].position for n in bot.names}; moves, soft = args.get("moves", {}), args.get("stiffness", {}); guard = args.get("guard_rad", .1); lost = set()
    while True:
        at = [path(q0[n], moves.get(n, []), bot.t) for n in bot.names]
        tau = bot.model.inverse(*(list(x) for x in zip(*at))) if args.get("own_weight", True) else [0.] * len(at)
        for n, (q, v, _), f in zip(bot.names, at, tau):
            if bot[n].fault is not Fault.NONE or bot[n].mode == 0: lost.add(n)
            if n in lost: continue
            off = bot.last_ask(n) - bot[n].position
            if abs(off) > guard: bot.abort(f"{n} is {off:+.3f} rad from its target")
            bot.command(n, position=q, velocity=v, torque=f, stiffness=soft.get(n, 1.))
        yield
