"""Test program for the starter exercises: go to an angle and hold it there. SPDX-License-Identifier: MIT

at_rad     angle to hold
share      share of the drive's own stiffness
on_robot   False: the DRIVE is the spring. It compares angle and target itself, 20,000 times a second.
           True: THIS PROGRAM is the spring. It works out the torque and sends it, 500 times a second.
late       how many 2 ms cycles old the angle is that this program uses (only with on_robot)
k, d       this program's stiffness in N.m/rad and damping in N.m.s/rad (only with on_robot)"""
import collections


def script(bot, args):
    yield from bot.start()
    n = bot.names[0]; at, share, late = args.get("at_rad", 0.), args.get("share", 1.), args.get("late", 0); old = collections.deque(maxlen=late + 1); q0 = bot[n].position; t0 = bot.t; lasts = .4
    while True:
        u = min(1., (bot.t - t0) / lasts); q = q0 + (at - q0) * u**3 * (10 - 15 * u + 6 * u * u); weight = bot.model.inverse([q], [0.], [0.])[0]; old.append((bot[n].position, bot[n].velocity))
        if args.get("on_robot"): x, v = old[0]; bot.command(n, torque=weight + args["k"] * (q - x) - args["d"] * v, stiffness=0., damping=0.)
        else: bot.command(n, position=q, torque=weight, stiffness=share, damping=args.get("damping", 1.))
        yield
