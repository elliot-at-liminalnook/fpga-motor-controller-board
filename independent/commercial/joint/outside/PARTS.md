# The parts around the drive, and the first heavy bench joint one can buy

Written 2026-12-22T19:56:52Z. Everything here is OUR SIMULATION or a maker's paper number. No part was bought or measured.
Numbers with their sources: [data.py](data.py), table `SRC`. Tests: `../../tests/test_joint_outside.py`.

## What to buy

| Part | Choice | Price | What the maker states | What nobody states |
|---|---|---|---|---|
| Motor | ODrive M8325s 100KV, LCC40 version | $149 | 24 mohm, 9.9 uH, 0.083 N.m/A, 20 pole pairs, 40 A in still air | rotor inertia, heat paths, torque lost at high current |
| Gear | REV MAXPlanetary base kit with a 3:1 and a 5:1 stage, 15:1 | $100 | standing load: 3:1 held 290 N.m, 5:1 broke at 240, output socket at 250 | friction, play, stiffness, top input speed |
| Brake, closes without current | mayr ROBA-servostop 8981, size 80 | ask | 4 N.m (+75 %, -10 % when warm), t11 15 ms, t1 20 ms | a single unit's spread |
| Force flange | ATO-DYJN-103, 100 N.m | $135 | 0.3 % bend, last limit 150 % | its delay in our amplifier |

Pages read 2026-12-22. ODrive's live shop refused us, so price and stock are from the listing saved 2026-12-21.
Earlier work used 9:1. REV does list a 9:1 stage, but it broke at 180 N.m; two stages give 15:1 from one kit.

**To make yourself:** a flanged 8 mm keyed shaft: the motor drives only through M3 screws on a 31 mm circle; a hub that carries the brake rotor on that shaft; the frame, and bearings for sideways load: the maker warns that it weakens the gear. None of it is drawn yet.

**The 50 N.m flange is too small.** A brake stop at full speed puts 84 N.m on gear and flange in simulation, 105 N.m by hand with the strongest brake. That flange is destroyed at 75 N.m.

**The brake is weaker when hot.** Page 15 of B.8981.EN takes off 10 % above 60 C, 20 % above 80 C and 30 % above 100 C. `heavy()` takes off only the first 10 %, by winding temperature, and the states "hot" in the healthy list leave the brake as it was. How warm the brake gets beside a hot motor is unknown. At its weakest it is 4 x 0.7 x 15 = 42 N.m at the joint against a load of 17.3, so it holds, but a stop takes longer. `test_a_hot_brake_stops_later` says how much. The machines were not drawn anew, because the locked prediction uses them.

## Estimates that matter

Gear friction, play (2 to 30 mrad) and stiffness (half to one and a half of 1614 N.m/rad); rotor inertia; winding temperature (50 C nominal, 20 to 110 C); cable coupling (20 to 150 pF a metre); what the neighbours on the branch draw; the brake coil's inductance.
`heavy(unit)` draws all of them anew for each machine. One is not used: the busy neighbour drawn for each machine. `cases/play.py` puts a constant 12 W in its place, except in the two states "neighbours brake" and "neighbours work".

## Limits of the watching board

Found on 20 development machines, looked at once on 20 selection machines. Confirmation machines were not opened. Two jobs each.

| Reading | Limit | Largest healthy, development | Largest healthy, selection |
|---|---|---|---|
| off its path, rad | 0.10 | 0.057 | 0.053 |
| faster than ordered, rad/s | 1.5 | 0.85 | 0.90 |
| speed, rad/s | 10 | 5.2 | 5.2 |
| motor and joint angle apart, rad | 0.065 | 0.042 | 0.039 |

These runs open the motion limits wide. No other rule stopped any of the 40 machines, and every reading stayed under its limit. That is far too few hours to promise a rate of false stops. **Nobody pushed on the arm in these runs.** With people pushing, the arm comes close to the first two limits, and two of the three false stops seen came from there. The third was hard work while the neighbours brake. Better limits are the subject of `studies/watchmore`.
Command: `independent/commercial/bin/light python3 -B -m independent.commercial.joint.outside.tune development 0 10` (also 10 10, and selection). Results: `results/`.
The motor/joint limit was 0.060 at first and was raised after the first ten development machines.

## Where the paper design had to change

1. **Checking a cut by voltage stops the whole robot.** The paper expects 0 V one millisecond after a branch is cut. The drives' own 2.4 mF still hold about 37 V. Our board looks at the current. `cut_check='volts'` shows the paper's version.
2. **Silence counts only when somebody asked.** Otherwise a pause of 8 ms in the robot computer's orders stops a joint, although the limit for that is 100 ms.
3. **After a planned stop the arm rings on its gear.** The paper's speed rule then resets the drive and cuts the branch. Now the joint may not get further than 0.05 rad from where it is 60 ms after the stop.
4. **A drive that our own stop wire told to stop is not a fault.**
5. **Not changed, a weakness:** if the board's processor dies with its pins let go, reset and cut come together. RESETSTOP asks for 3 ms between them.
6. **A cut brakes the healthy joints of that branch at once.** Before, they were braked only when their voltage had sagged, 7 to 16 ms later in our three-joint runs.
7. **Only current out of the battery means that a cut failed.** Braking current flows back through the open switch's own diode. Our first version took it for a switch that had not opened and dropped the main contactor. That stopped the whole robot and closed the energy's way back.
8. **A drive that dies in its first 20 ms** after the brake opened is now reported and stays braked.

## Defect in the motor solver, cured in our own copy

`joint/native.py` applies the cure below to its copy of the source. `bench/plant.hpp` itself still has the defect.

With a stopped drive, a turning motor and a sagging branch the run ended with "diode commutation did not settle". It hit a frozen drive whose brake does not grip, a short on the branch and a clamp that sticks on.
Cause: a diode's current hovers near 1 nA and the solver switches it for ever. With the cure the healthy and the frozen run print the same digits, and six machines that failed now finish.

    // members, before settle():
    double rest[3] = {-1, -1, -1};
    // instead of the throw:
    if (++stuck > 3) { rest[who] = t + 1e-7; stuck = 0; }
    // in settle(), before the last line's open_node(x):
    if (t < rest[x]) { open_node(x); return; }

A rest of 20 ns instead of 100 ns gave the same printed digits.

## Left out

Slow brake opening is squeezed by default (`squeezed=False` gives the real 70 to 140 ms). The 24 V and 12 V rails, precharge and the start test are not played. The force sensor only advises; the paper gives it no stopping rule.
