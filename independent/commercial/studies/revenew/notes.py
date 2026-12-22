"""Our reading of the 62 commits, and our own claims that need a change. Writes commits.csv and claims.csv.

    python3 -B -m independent.commercial.studies.revenew.notes
"""
import csv
from . import pin

# effect: answers = replies to a criticism of ours; changes = we should alter a claim or number;
# contradicts = disagrees with a number of ours; supports = agrees with us; neutral = neither.
READ = """
5b140bcf timing answers First cycle counts for the fast loop. The first version was far too slow for one 168 MHz processor.
fc34588b timing neutral Plan for the next timing comparison.
26f86f54 monitor answers Separate scores for missed faults, late catches and needless stops.
ff757b32 timing changes The prepared calculation moves the fast loop from unshown to nearly fitting on paper.
fffd7f55 monitor supports Rail faults can stay invisible to a check that shares the rail.
6bf02a3c monitor changes Adds independent shaft and current sensing, so an earlier blind spot is partly closed.
7a280750 monitor supports Common gain loss is seen late or not at all without a separate scale.
736b24d7 monitor answers The monitor is written as logic and matches its reference decisions.
57760498 timing answers Adds packets and reports to the timing sum. One processor alone then has no shown margin.
ce556004 stop answers First table of what each extra delay in removing the gates does.
b33a8719 stop answers Tests what current and supply do after the gates are removed.
d88987af monitor neutral Chooses a check for repeated encoder words.
a573ce9f monitor neutral Records faults the check misses.
f5a7d1d1 monitor supports Slow encoders leave some late catches and refusals.
5065841e monitor supports Light torque and correlated noise still beat the check.
79bb5555 monitor supports A third late reversal is reported openly.
2562b760 monitor answers Closes the elbow loop around compiled code with the monitor present.
0c7f2be6 monitor neutral Diagnostic readout kept apart from the stop path.
749f9838 monitor neutral Removes cases beyond the sensors' own speed limits.
d266bf4e contact neutral An arm meeting a wall. No bought drive is compared.
2028fe15 monitor neutral Reads real encoder traffic beside the monitor.
c879adc7 wheel answers A wheel must stop when its permission expires.
fd256088 contact neutral Rules for a small local retreat after contact.
265ea2fa wheel neutral Wheel start-up checks.
a608393e wheel supports Losing motor authority costs balance whichever drive is used.
8687d0b3 monitor neutral Repairs a timing screen and keeps the failure.
3c6b27f1 wheel supports A frozen shared sensor is still the hard case.
1c0be992 fingers neutral Prepares the hand test.
bd1e47e7 wheel answers Wheel balance runs through the real pulse code.
546e2e90 wheel supports Eight wrong-torque cases remain.
ed759e73 output answers Moves a score from motor current to torque after the gears.
ecf56bfb output answers Repeats the loaded torque task and keeps the failures.
fe7b9433 wheel supports A wheel warning cried wolf when the robot was held, as our watcher did.
c64e4157 wheel neutral Corrects a scope note.
b6d6e703 output supports Gear friction, not current sensing, limits small torque changes.
6cd1fb1f output neutral Fixes test rules before scoring.
cf32c104 fingers answers 6,720 reference hand runs recorded.
060a9d09 wheel supports An independent wheel sensor is needed when all motor sensing freezes.
11ab716e output neutral Fixes margins before scoring.
1aa17b2c output supports A joint torque standard can hide its own scale error.
05de0a28 fingers neutral Finds and keeps a one-tick grip instability.
35d7f5df fingers neutral A local support reflex for the hand.
e18bba2b coil neutral A coil in place of a wrist servo.
4b7eff01 fingers changes Rev D's ten-task hand score recounted at 91 % with weak slip recovery.
192e0f38 output supports Torque scale, vibration and useful response are separate things.
b8e0694e fingers neutral Wrist settling is not the same as stopping a fall.
a5933b17 output supports Keeps one wrongly admitted joint.
048e480a fingers supports False warnings from floor contact, the same weakness as our watcher.
bc5c3fbf coil neutral Tests a moving coil.
1a5eaa9a leg changes First landing task with impact, which we had said was not scored.
39af2fb2 brushed supports Swapping in a real motor broke the current target.
1d8aa626 brushed supports An outside current limiter fixes it, a small part beside the drive.
21f0170c leg changes Shows ground force rising with gear ratio.
3ff28c67 leg neutral Test plan.
b1751bf9 leg neutral Test plan.
65bc565a leg neutral Pins real brake sizes before the test.
757c5ed9 leg answers Faults and power loss while a leg is falling.
9a26cf60 leg supports Removing the gates does not hold the load.
4533f954 leg neutral Test plan.
113a4a26 leg changes Real brakes catch 20 of 112 falls. Holding torque alone is not enough.
167dcd3d leg supports A locked leg can still bounce.
0058b8ec heat neutral Test plan only. No heat result yet.
"""

C, P, T = "CLAIMS.md", "PROJECT-EVIDENCE.md", "topics/"
CLAIMS = [
    (C, "Impact and backdriving get worse. That is a real trade and has not been scored on a leg task.", "wrong now",
     "docs/rev-e/LAND.md", "They scored impact at 6:1 to 16:1. Our own topics/GEARING.md also had a landing sum. Say what it costs."),
    (C, "None of its task tests covers a frozen processor, gateway or supply branch.", "partly wrong now",
     "docs/rev-e/ARREST.md", "Power loss and frozen measurements are tested on a falling leg, and expired permission on wheels. A frozen processor on a shared branch is still not."),
    (C, "The project's own checker rejected normal motion", "improved, not solved", "docs/rev-e/REPEATS.md",
     "The newer monitor, which adds sensors, stopped 8 of 2,024 healthy runs. All 8 were start-up refusals on 2 of 64 motor and device pairs. All runs together last 87 seconds, so the rate over hours is unknown."),
    (C, "Neither option solves this.", "partly out of date for Revision E", "docs/rev-e/SCALE.md",
     "It depends on where the error sits. Separately scaled backup currents plus an accumulated comparison hid 0 of 912, with 166 of 768 late. Backup currents alone hid 77. An error ahead of both readings hid 658. Simulation only."),
    (C, '"Feasibility is open."', "out of date", "docs/rev-e/SCHEDULING.md",
     "On paper it fits a 480 MHz processor by 1.4 us in their middle cost case and misses by 0.2 us in the busy case. The slower moteus-class processor fits only in the optimistic case. Nobody has timed it on a chip."),
    (P, "nobody has shown that the calculation can finish in time", "needs softer words", "docs/rev-e/SCHEDULING.md",
     "Say: shown on paper in the middle case, not in the busy case and not on a chip."),
    (P, "They may already answer the 60 kHz timing question.", "answered", "docs/rev-e/DELIVERY.md",
     "They answer it in part. The project itself says one fast processor alone has no shown margin."),
    (T + "FASTLOOP.md", "The fast loop may not be buildable.", "needs softer words", "docs/rev-e/SCHEDULING.md",
     "The half microsecond applied to the older calculation. The prepared one does most work before the last reading."),
    ("PROTECTION.md", "It never flagged a dead current sensor, a half-gain sensor or a frozen encoder in our runs.",
     "true of the old pin only", "docs/rev-e/MONITOR.md",
     "Name the pin beside the sentence. The newer monitor catches these while the joint moves, using extra sensors. A freeze at rest is still missed."),
    ("STATUS.md", "Test faults while lowering a load.", "partly answered", "docs/rev-e/HOLD.md",
     "They now test a falling leg. Slow lowering at constant speed is still missing."),
    ("STATUS.md", "Score torque after the gears.", "answered", "docs/rev-e/DELIVERED.md",
     "They do so now. Credit them and drop the request. Their friction correction helps large changes on heavy geared joints and harms others."),
    ("STATUS.md", "Say how fast torque must end after a fault.", "half answered", "docs/rev-e/WITHDRAWAL.md",
     "They show the harm at each delay but still set no limit."),
]


def main():
    log = {h: s for h, _, s in pin.commits()}
    rows = []
    for line in READ.strip().splitlines():
        h, theme, effect, note = line.split(" ", 3)
        rows.append([h, theme, effect, note, log[h]])
    with open(pin.HERE / "commits.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["commit", "theme", "effect_on_us", "our_reading", "subject"])
        w.writerows(rows)
    with open(pin.HERE / "claims.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["our_file", "our_words", "state", "their_file", "what_to_say_now"])
        w.writerows(CLAIMS)


if __name__ == "__main__":
    main()
