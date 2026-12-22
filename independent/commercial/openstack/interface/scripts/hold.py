"""Hold one angle and carry the arm's weight, whatever pushes on it. guard_rad: stop if a joint is further than this from its target."""
import math


def script(bot, args):
    yield from bot.start()
    q = {n: bot[n].position for n in bot.names}; zero = [0.] * len(q)
    while True:
        tau = bot.model.inverse([q[n] for n in bot.names], zero, zero)
        for n, f in zip(bot.names, tau):
            off = bot[n].position - q[n] if bot.age(n) < .05 else 0.
            if abs(off) > args.get("guard_rad", math.inf): bot.abort(f"{n} is {off:+.3f} rad from its target")
            bot.command(n, position=q[n], torque=f)
        yield
