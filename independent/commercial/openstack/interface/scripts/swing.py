"""Smooth swings of every joint, with the torque a perfect model asks for sent along.
guard_rad: stop if a joint is further than this from its target. A person's test rig should always have one."""
import math


def script(bot, args):
    a, hz, guard = args["amplitude_rad"], args["swing_hz"], args.get("guard_rad", math.inf); w = 2 * math.pi * hz
    yield from bot.start()
    q0 = [bot[n].position for n in bot.names]; t0 = bot.t; zero = [0.] * len(q0)
    while True:
        x = w * (bot.t - t0); up, v, acc = a * (1 - math.cos(x)), a * w * math.sin(x), a * w * w * math.cos(x)
        tau = bot.model.inverse([q + up for q in q0], zero, [acc] * len(q0)) if args.get("feedforward", True) else [0.] * len(q0)
        for n, q, f in zip(bot.names, q0, tau):
            off = bot.last_ask(n) - bot[n].position
            if abs(off) > guard: bot.abort(f"{n} is {off:+.3f} rad from its target")
            bot.command(n, position=q + up, velocity=v, torque=f)
        yield
