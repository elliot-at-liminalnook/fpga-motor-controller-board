"""The smallest useful script: swing the arm up and back. Each yield ends one control cycle (1/500 s here)."""
import math
from independent.commercial.openstack.interface.units import deg


def script(bot, args):
    yield from bot.start()
    q0, t0 = bot["knee"].position, bot.t
    while bot.t < t0 + .5:
        swing = (1 - math.cos(2 * math.pi * 2 * (bot.t - t0))) / 2                      # 0 up to 1 and back, in half a second
        bot.command("knee", position=q0 + deg(20) * swing)
        yield
