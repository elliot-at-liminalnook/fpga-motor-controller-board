# Catching a landing leg: a rubber block at the end of its travel does more than any faster brake

**A drive can fail while a leg is landing. Our planned brake then needs 24 to 32 ms to grip, and the leg has folded to its stop before that.** We simulated 15 ideas for catching it, some of them pairs, then combined the best.

- **Fit an elastic block in the last 25 to 46 mm of the fold.** It needs no signal, no power and no working gear. The leg must be able to fold that much further than normal work uses.
- **Then tie the motor's three wires together when the drive fails.** The turning motor becomes its own brake within a millisecond. It weighs almost nothing and costs no power while walking.
- **Keep the planned brake, but only for holding.** Tied wires slow a leg, they cannot hold it still.
- **An always-on oil damper scored best and is still the wrong part for walking.** The maker gives its life as about 10,000 m of rod travel. Our walking stride uses that up in about 17 hours.
- **Up to 1.8 m/s, a drop of 165 mm, every combination with a block kept 200 of 200 legs off the hard stop.** From 2.4 m/s our example leg uses up its travel even when healthy.

"Kept off the hard stop" is not "kept standing". Everything here is **our simulation**, except one section that runs the drive maker's code. Nothing was built or measured.

## Words

- **Fold:** how far the leg has shortened. Normal work may use 65 mm. **Hard stop:** where it cannot fold further.
- **Hit:** the leg reached the hard stop faster than 0.3 m/s at one or more of eight moments of failure, from just before touchdown to 150 ms after it. We count machines, not runs.
- **Torque gone:** the motor stops pushing. **Wrong way:** the motor pulls the leg together with full torque until somebody notices, 2 to 17 ms later. **Gear broken:** motor and leg are no longer connected.
- **Tied windings:** the three motor wires joined through small resistors.

## What each idea did

Each ran on 24 machines that differ in weight, friction, play, floor, temperature and part tolerance. The numbers are hits out of 24.

<!-- first -->
| Idea | Torque gone, 1.2 m/s | Torque gone, 1.8 m/s | Wrong way, 1.2 m/s | Wrong way, 1.8 m/s | Gear broken, 1.2 m/s | Gear broken, 1.8 m/s |
|---|---:|---:|---:|---:|---:|---:|
| Nothing | 24 | 24 | 24 | 24 | 24 | 24 |
| Planned brake | 0 | 21 | 18 | 24 | 24 | 24 |
| Two small brakes | 0 | 18 | 17 | 24 | 24 | 24 |
| Magnet brake | 0 | 1 | 9 | 18 | 24 | 24 |
| One-way friction | 0 | 4 | 3 | 19 | 0 | 24 |
| Spring | 4 | 24 | 18 | 24 | 24 | 24 |
| Damper | 5 | 10 | 10 | 14 | 7 | 11 |
| Spring + damper | 0 | 0 | 0 | 0 | 0 | 0 |
| Second drive | 0 | 21 | 2 | 23 | 24 | 24 |
| Crush block | 0 | 0 | 0 | 0 | 0 | 0 |
| Rubber block | 0 | 0 | 0 | 0 | 0 | 0 |
| Oil block | 24 | 24 | 24 | 24 | 24 | 24 |
| Windings | 0 | 1 | 11 | 16 | 24 | 24 |
| Windings + planned brake | 0 | 0 | 1 | 13 | 24 | 24 |
| Windings + spring | 0 | 0 | 0 | 2 | 24 | 24 |
| Windings + light friction | 0 | 0 | 0 | 2 | 24 | 24 |
<!-- end first -->

| Idea | Why it stays or goes |
|---|---|
| Faster brakes | **Not enough.** The magnet brake grips in about 7 ms, yet still loses to a motor pushing the wrong way. No motor-side brake helps when the gear breaks |
| Spring that always carries weight | **Helper only.** It holds weight but gives back what it takes, so the leg bounces |
| Always-on damper | **Works, wears out.** Alone it lets the leg sink to the stop. With a block it had no hits at all |
| Clutch that locks only the folding direction, with friction behind it | **Out.** It drags at every fold: the costliest entry in the walking table. A clutch that needs current to grip is no use when the supply dies |
| Second drive | **Out for this job.** Half the torque is not enough from 1.8 m/s, and it shares the gear |
| Crush block | **Works once,** then must be replaced. Rubber did as well and can be used again |
| Oil block (fluid through a fixed hole) | **Out.** Its force grows with speed squared: huge at first contact, then almost nothing to hold the weight |
| Tied windings | **Stays.** Fast and free, but the leg keeps sinking slowly |
| Landing more softly | **Not enough alone,** see below |

## The best ones on 200 fresh machines

Sizes and program were fixed before this run, and the machines were used once. Each cell: **torque gone or stuck / wrong way / gear broken**, hits out of 200.

<!-- score -->
| Concept | 1.2 m/s (73 mm) | 1.8 m/s (165 mm) | 2.4 m/s (294 mm) | 3.0 m/s (459 mm) | 3.6 m/s (661 mm) | Largest leg force at 1.8, N | at 3.0, N |
|---|---:|---:|---:|---:|---:|---:|---:|
| Planned 4 N·m brake | 1 / 159 / 200 | 186 / 200 / 200 | 200 / 200 / 200 | 200 / 200 / 200 | 200 / 200 / 200 | 1759 | 2807 |
| Planned brake + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 4 / 0 | 4 / 77 / 1 | 135 / 189 / 64 | 823 | 1572 |
| Tied windings + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 8 / 1 | 0 / 72 / 61 | 821 | 1428 |
| Tied windings + spring + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 7 / 0 | 661 | 1083 |
| Always-on damper + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 538 | 928 |
| Planned brake + tied windings + bought block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | not run | 728 | 1065 |
<!-- end score -->

Zero hits do not mean zero risk:

<!-- exact -->
| Machines of 200 that hit the stop | 0 | 1 | 2 | 4 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|
| True share may be up to | 1.8 % | 2.8 % | 3.6 % | 5.0 % | 7.1 % | 7.7 % |
<!-- end exact -->

The last row is what one would really fit, with a block from a catalogue. It ran on its own 200 fresh machines, with 46 mm of extra fold instead of 25.

**Why a small block is enough:** a landing leg carries little energy. In the last row the block took at most 5.2 J at 1.2 m/s and 13.2 J at 3.0 m/s. Its maker allows 34.5 J per hit.

**Caught legs still bounce.** On most of these machines the foot left the floor again by more than 10 mm, or the leg was still moving at the end of the run.

## For which landing speeds nothing here is good enough

A healthy drive with no fault, 48 machines:

<!-- healthy -->
| Landing speed, m/s | Drop height, mm | Deepest fold, mm | Reached the 65 mm stop | Largest ground force, N |
|---|---:|---:|---:|---:|
| 0.6 | 18 | 46.9 | 0 of 48 | 183 |
| 1.2 | 73 | 48.9 | 0 of 48 | 316 |
| 1.8 | 165 | 62.8 | 0 of 48 | 456 |
| 2.4 | 294 | 67.5 | 45 of 48 | 601 |
| 3.0 | 459 | 69.5 | 48 of 48 | 746 |
<!-- end healthy -->

- **Up to 1.8 m/s:** good enough in simulation, if the leg's structure survives the forces in the table above.
- **2.4 and 3.0 m/s:** the full set still had no hits, so it may soften an accidental fall. But the healthy leg already runs out of travel, so do not land this fast on purpose.
- **3.6 m/s, a drop of 661 mm:** only the damper with a block had no hits, and we did not run the full set. Treat nothing here as good enough.
- **Faster:** not tested, so assume none works.

## Landing softly does not rescue the brake

This is the brake with no block, on 96 other machines.

<!-- gait -->
| Hits of 96 machines: torque gone / wrong way | 0.05 m/s | 0.2 m/s | 0.4 m/s | 0.6 m/s | 0.9 m/s |
|---|---:|---:|---:|---:|---:|
| Planned brake alone | 0 / 35 | 0 / 35 | 0 / 34 | 0 / 38 | 0 / 52 |
| Faster magnet brake alone | 0 / 8 | 0 / 7 | 0 / 6 | 0 / 5 | 0 / 17 |
| Tied windings alone | 0 / 21 | 0 / 21 | 0 / 22 | 0 / 22 | 0 / 26 |
<!-- end gait -->

When the torque is simply gone, a gentle gait is enough. **When the motor pulls the wrong way, the leg can reach its stop even if it barely lands.** The motor pulls the foot off the floor and folds the leg by another 35 to 76 mm before the brake grips (pencil sum, noticed after 2 or 17 ms). It already stood 20 to 40 mm folded. Tied windings alone always reach the stop sooner or later, mostly gently.

## The tied windings on the complete virtual joint

Here the maker's drive program is **executed**, and it freezes while the 15:1 arm is lowered. Only the tying is our model.

<!-- joint -->
| 16 machines: least / middle / most | Hand moves, mm | Gear torque, N·m | Winding current, peak A |
|---|---:|---:|---:|
| Planned stop of a healthy drive | 59 / 65 / 68 | - | - |
| Program frozen, brake only | 80 / 98 / 111 | 76 / 96 / 114 | 15 / 16 / 21 |
| Program frozen, windings tied and brake | 43 / 50 / 55 | 49 / 58 / 66 | 41 / 44 / 46 |
<!-- end joint -->

**This helps every joint, not only legs.** The arm stopped in about half the distance and with less load on the gear, on all 16 machines. These are 16 machines from the set we use for choosing, one moment each, not a final confirmation. The joint model was still being reviewed, so repeat this when it is final.

## What it costs while walking

A paper stride: 0.6 s, 8 kg on the leg for half of it. All of this is an **estimate**.

<!-- walk -->
| Concept | Motor copper, W | Lost in the part, W | Holding it open, W | Total, W | Added mass, kg |
|---|---:|---:|---:|---:|---:|
| No catch | 3.2 | 0.0 | 0.0 | 3.2 | 0.00 |
| Planned 4 N·m brake | 3.2 | 0.0 | 6.7 | 9.9 | 0.52 |
| Planned brake + block | 3.2 | 0.0 | 6.7 | 9.9 | 0.62 |
| Tied windings + block | 3.2 | 0.0 | 0.0 | 3.2 | 0.15 |
| Tied windings + spring + block | 8.3 | 0.0 | 0.0 | 8.3 | 0.30 |
| Always-on damper + block | 3.2 | 5.3 | 0.0 | 8.6 | 0.40 |
| Planned brake + tied windings + bought block | 3.2 | 0.0 | 6.7 | 9.9 | 0.67 |
| One-way friction, 190 N | 11.8 | 15.8 | 0.0 | 27.6 | 0.25 |
| Second drive | 2.0 | 0.0 | 0.0 | 2.0 | 0.84 |
<!-- end walk -->

**The block's real price is room.** The leg must fold 25 to 46 mm further than normal work without parts colliding.

The spring costs motor heat because the motor must pull against it when the foot is in the air.

## When the catch itself fails

96 other machines, hits as torque gone / wrong way / gear broken.

<!-- fail -->
| What is fitted or broken | Hits at 1.2: gone / wrong way / gear | Hits at 1.8: gone / wrong way / gear | Hits at 2.4: gone / wrong way / gear | Largest leg force at 1.8, N |
|---|---:|---:|---:|---:|
| Windings + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 788 |
| Damper + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 511 |
| Brake + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 0 | 790 |
| Only the block works | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 6 / 0 | 1193 |
| Windings, block missing | 0 / 4 / 96 | 0 / 29 / 96 | 24 / 79 / 96 | 1653 |
| Damper, block missing | 14 / 17 / 26 | 15 / 24 / 28 | 38 / 47 / 38 | 511 |
| Windings with one wire open + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 788 |
| Windings tied 10 ms late + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 0 | 788 |
| Windings through diodes + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 788 |
| Damper at half strength + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 730 |
| Windings + TS35-19 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1433 |
| Windings + TR76-46 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 724 |
| Damper + TR76-46 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 511 |
| Only TR76-46 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1018 |
<!-- end fail -->

- **A missing block is the failure that matters.** Without it the leg reaches the stop on every machine, often fast. A visual check finds it.
- **If only the block works, it still catches everything up to 1.8 m/s,** with higher forces.
- **One open wire or late tying hardly shows** in hits, so it must be tested on purpose, for example at every start.

## Parts one can buy

| Job | Part | From the maker's sheet |
|---|---|---|
| Block | ACE TUBUS TR76-46 | 34.5 J per hit, 46 mm stroke, 0.104 kg, up to 5 m/s, takes up 25 to 45 % of the energy (issue 08.2016, pp. 100-101) |
| Stiffer, shorter block | ACE TUBUS TS35-19 | 30 J per hit, 19 mm stroke, takes up 35 to 64 % (issue 08.2016, pp. 98-99). Higher forces, see above |
| Tying without power | Transistor that conducts when unpowered, onsemi UJ3N065025K3S | Normally on, 25 mΩ typical, 250 A pulsed (UJ3N065025K3S/D rev. 4, pp. 1-2). **A candidate, not a design** |
| Tying by the drive | moteus `d brake` command | Shorts all motor phases ([maker's documentation](https://github.com/mjbots/moteus), `docs/protocol/diagnostic.md`). Works only while the drive is alive |
| Faster brake | KEB COMBIPERM P1 size 05 | 4.5 N·m, first torque after 2 ms, 90 % after 7 ms, 12 W (catalogue 05.2019, p. 21) |
| Damper | ACE DVC-32, 100 mm stroke | 42 to 2,000 N, each direction set separately, life about 10,000 m (issue 04.2018, pp. 194-195) |

We chose no catalogue spring, and could not read a sheet for a damper with electrically controlled fluid, so we did not judge that one.

**Before copying this, check the current.** Tied windings carried up to 172 A at 1.8 m/s for a few milliseconds. The motor's maker allows 80 A for 3 s and says nothing about more. Whether the magnets survive is **unverified**.

## Can the numbers be trusted?

Eight pencil sums against the same case in the simulation:

<!-- sums -->
| Pencil sum | By hand | Simulated | Allowed gap |
|---|---:|---:|---:|
| No catch: speed at the 65 mm stop | 1.22 m/s | 1.22 m/s | 4 % |
| Windings tied: sinking speed under 8 kg | 0.179 m/s | 0.179 m/s | 2 % |
| Windings tied: largest force they can ever make | 994 N | 994 N | 4 % |
| Brake 4 N.m, no delay: fold until it stands | 14.5 mm | 14.9 mm | 4 % |
| Crush block 600 N: length crushed | 17.1 mm | 16.8 mm | 4 % |
| One-way friction 190 N: fold until it stands | 34.5 mm | 34.4 mm | 4 % |
| Spring 2.5 kN/m with 40 N at rest: standing fold | 15.4 mm | 15.4 mm | 2 % |
| Rubber block 50 kN/m: squeezed by | 20.5 mm | 20.3 mm | 4 % |
<!-- end sums -->

A time step four times finer changed none of 2,592 hit verdicts. The largest leg force of a group moved by up to 7 %, and that of single machines by up to 22 %, so read forces as rough.

Revision E tested an ideal spring and damper with a delay. We put the same one on our leg. Caught, out of 160:

<!-- reve -->
| Catch starts after | 2 ms | 5 ms | 10 ms | 15 ms | 20 ms | 30 ms |
|---|---:|---:|---:|---:|---:|---:|
| Revision E | 160 | 160 | 159 | 137 | 98 | 17 |
| Our leg | 146 | 145 | 144 | 110 | 73 | 5 |
<!-- end reve -->

The same cliff between 10 and 30 ms appears. Ours catches fewer, partly because our leg stands about 3 mm deeper.

## Run it

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_landcatch

Code and stored results: [studies/landcatch](../../../independent/commercial/studies/landcatch/).

## What this does not show

- **Whether a robot stays upright.** This is one leg with a straight up-and-down body. A leg resting on its block is short, and the robot may tip.
- **Whether the leg survives.** Forces of 600 to 1,100 N on foot, knee and frame were not checked against any structure.
- **A real block.** We used a straight force line through the maker's one energy point. Real rubber is not straight, stiffens in the cold and ages.
- **Friction, play and rotor inertia as measured.** They are estimates with wide ranges.
- **Sideways landings, stairs, repeated hits, or a block warm from earlier hits.**
- **How the tying is triggered and powered safely.** Tying while the drive is still switching would short the supply. The switch-over needs its own study.
- **A failure rate.** We planted the faults. 200 machines with no hit still allow 1.8 % bad ones.
