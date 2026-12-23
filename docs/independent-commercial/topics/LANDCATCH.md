# Catching a landing leg: a rubber block at the end of its travel does more than any faster brake

**A drive can fail while a leg is landing. Our planned brake then needs 24 to 32 ms to grip, and the leg has folded to its stop before that.** We simulated 15 ideas for catching it, some of them pairs, then combined the best.

- **Fit an elastic block in the last 46 mm of the fold. It does nearly all of the catching.** It needs no signal, no power and no working gear. The leg must be able to fold 46 mm further than normal work uses. A 25 mm block was enough only under kind assumptions.
- **Then tie the motor's three wires together when the drive fails.** The turning motor becomes its own brake within a millisecond. While the gear is whole this roughly halves the force on the leg, and the leg comes to rest more often. It costs no power while walking.
- **Keep the planned brake for holding, not for landing.** Tied wires slow a leg, they cannot hold it up. With the 46 mm block fitted, the brake prevented no hit we could measure and made the leg bounce.
- **Use this up to 1.8 m/s, a drop of 165 mm.** There the full set kept 200 of 200 legs off the hard stop for every kind of failure we planted. From 2.4 m/s our example leg uses up its travel even when healthy.
- **Off the hard stop is not standing still.** With the full set nearly every leg still hopped or moved at 1.8 m/s, and forces reached about 930 N.

Everything here is **our simulation**, except one section that runs the drive maker's code. Nothing was built or measured.

**This is the second round.** A review found that the first one let the sprung foot sink without end and made the catalogue block about half as stiff as its maker's curve. Both are corrected, and every table except the one for the complete joint was made again. The scoring machines are new.

## Words

- **Fold:** how far the leg has shortened. Normal work may use 65 mm. **Hard stop:** where it cannot fold further.
- **Hit:** the leg reached the hard stop faster than 0.3 m/s at one or more of eight moments of failure, from just before touchdown to 150 ms after it. We count machines, not runs.
- **Torque gone:** the motor stops pushing. **Torque stuck:** it keeps pushing as it did. **Gear broken:** motor and leg are no longer connected.
- **Wrong way:** the motor pulls the leg together with 42 A until somebody notices, 2 to 17 ms later. Both numbers are mild, so a section below makes them worse.
- **Tied windings:** the three motor wires joined through small resistors.
- **Sprung foot:** every leg here has a foot plate on a spring of 28 kN/m that can give 22 mm, taken from [Revision E](../../rev-e/TOE.md). A leg with a stiff foot gets larger forces, see below.

## What each idea did

Each ran on 24 machines that differ in weight, friction, play, floor, temperature and part tolerance. The numbers are hits out of 24.

<!-- first -->
| Idea | Torque gone, 1.2 m/s | Torque gone, 1.8 m/s | Wrong way, 1.2 m/s | Wrong way, 1.8 m/s | Gear broken, 1.2 m/s | Gear broken, 1.8 m/s |
|---|---:|---:|---:|---:|---:|---:|
| Nothing | 24 | 24 | 24 | 24 | 24 | 24 |
| Planned brake | 0 | 21 | 18 | 24 | 24 | 24 |
| Two small brakes | 0 | 18 | 17 | 23 | 24 | 24 |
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
| Always-on damper | **Works, wears out.** Alone it lets the leg sink to the stop. With a block it had no hit on the 200 machines below. With a spring instead, it needed no extra fold up to 1.8 m/s on these 24 |
| Clutch that locks only the folding direction, with friction behind it | **Out.** It drags at every fold: the costliest entry in the walking table. A clutch that needs current to grip is no use when the supply dies |
| Second drive | **Out for this job.** Half the torque is not enough from 1.8 m/s, and it shares the gear |
| Crush block | **Works once,** then must be replaced. Rubber did as well and can be used again |
| Oil block (fluid through a fixed hole) | **Out.** Its force grows with speed squared: huge at first contact, then almost nothing to hold the weight |
| Tied windings | **Stays.** Fast and free, but the leg keeps sinking slowly |
| Landing more softly | **Not enough alone,** see below |

## The best ones on 200 fresh machines

Sizes, program and block curve were fixed before this run, and the machines were used once. Each cell: **torque gone or stuck / wrong way / gear broken**, hits out of 200. "Block" is a 25 mm block, except in the last row.

<!-- score -->
| Concept | 1.2 m/s (73 mm) | 1.8 m/s (165 mm) | 2.4 m/s (294 mm) | 3.0 m/s (459 mm) | 3.6 m/s (661 mm) | Largest leg force at 1.8, N | at 2.4, N | at 3.0, N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Planned 4 N·m brake | 4 / 162 / 200 | 183 / 200 / 200 | 200 / 200 / 200 | 200 / 200 / 200 | 200 / 200 / 200 | 1751 | 2275 | 2794 |
| Planned brake + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 4 / 1 | 4 / 82 / 65 | 133 / 192 / 171 | 932 | 1272 | 1879 |
| Tied windings + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 1 | 0 / 5 / 65 | 1 / 83 / 170 | 932 | 1272 | 1879 |
| Tied windings + spring + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 1 | 0 / 4 / 54 | 722 | 1144 | 1634 |
| Always-on damper + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 518 | 744 | 1108 |
| Planned brake + tied windings + bought block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 927 | 1235 | 1628 |
<!-- end score -->

Zero hits do not mean zero risk:

<!-- exact -->
| Machines of 200 that hit the stop | 0 | 1 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| True share may be up to | 1.8 % | 2.8 % | 4.3 % | 5.0 % | 5.7 % |
<!-- end exact -->

The last row, **the full set**, is what one would really fit: a block from a catalogue with 46 mm of stroke. It ran on its own 200 fresh machines.

**Why a small block is enough:** a landing leg carries little energy. In the full set the block took at most 4.4 J at 1.2 m/s and 14.2 J at 3.0 m/s. Its maker allows 34.5 J per hit.

### Caught legs still bounce, and the brake is the reason

Machines that ended still, with the foot on the floor, at all eight moments:

<!-- held -->
| Held still, of 200 at 1.8 m/s | Torque gone | Torque stuck | Wrong way | Gear broken |
|---|---:|---:|---:|---:|
| Brake + 25 mm block | 56 | 63 | 8 | 0 |
| Windings + 25 mm block | 200 | 200 | 111 | 0 |
| Windings + spring + 25 mm block | 200 | 200 | 191 | 0 |
| Damper + 25 mm block | 150 | 154 | 64 | 180 |
| Full set, 46 mm block | 0 | 18 | 2 | 0 |
<!-- end held -->

We looked for the cause on 48 machines from the set used for choosing:

<!-- bounce -->
| Held still, of 48 at 1.8 m/s | Torque gone | Wrong way |
|---|---:|---:|
| Windings + 25 mm block | 48 | 25 |
| Windings + TR76-46 | 48 | 24 |
| Brake + windings + 25 mm block | 0 | 1 |
| Brake + windings + TR76-46 | 0 | 1 |
| Brake 300 ms later + windings + TR76-46 | 48 | 28 |
<!-- end bounce -->

The kind of block makes no difference. Once the brake grips, the motor stands still, so the tied windings take no more energy out, and the leg bounces on its springy foot. **Closing the brake 300 ms later gave a calm stop as often as no brake.** That is an idea to test, not a result: it was not run on fresh machines.

## When our own assumptions are too kind

100 other machines. Each cell: hits at 1.2 / 1.8 / 2.4 / 3.0 m/s, for the worst kind of failure.

<!-- rough -->
| Assumption made worse | Brake + 25 mm block | Windings + 25 mm block | Windings + spring + 25 mm block | Damper + 25 mm block | 46 mm block alone | Windings + 46 mm block | Full set | Full set: largest leg force at 1.8, N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| As scored | 0 / 0 / 1 / 52 | 0 / 0 / 1 / 34 | 0 / 0 / 0 / 1 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 917 |
| Stiff foot | 0 / 0 / 13 / 62 | 0 / 0 / 13 / 61 | 0 / 0 / 0 / 14 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1186 |
| Stiff foot, floor 4 x harder | 0 / 4 / 53 / 81 | 0 / 4 / 53 / 81 | 0 / 0 / 0 / 52 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1329 |
| 60 A the wrong way | 0 / 0 / 10 / 62 | 0 / 0 / 0 / 13 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 574 |
| 100 A the wrong way | 0 / 21 / 39 / 78 | 0 / 0 / 10 / 35 | 0 / 0 / 0 / 4 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 776 |
| 140 A the wrong way | 25 / 39 / 58 / 90 | 1 / 8 / 31 / 55 | 0 / 1 / 5 / 22 | 0 / 0 / 0 / 0 | 0 / 0 / 1 / 2 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 924 |
| Noticed after 30 ms | 4 / 35 / 74 / 99 | 1 / 12 / 59 / 94 | 0 / 0 / 1 / 41 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 902 |
| Noticed after 60 ms | 58 / 80 / 98 / 100 | 58 / 80 / 96 / 100 | 0 / 1 / 44 / 92 | 0 / 0 / 0 / 3 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 1 | 0 / 0 / 0 / 0 | 1339 |
| Fault in the last 160 ms of flight | 0 / 0 / 3 / 38 | 0 / 0 / 3 / 38 | 0 / 0 / 0 / 1 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 906 |
<!-- end rough -->

- **The length of the block decides.** All three sets with the 46 mm block had no hits up to 1.8 m/s in any row. The full set had none at any speed, the block alone 3 in the whole table and windings with the block 1. That is too few to rank them.
- **The 25 mm block is not robust.** With a stiff foot and a hard floor it already fails at 1.8 m/s when the gear breaks. With 140 A or a late notice it fails sooner. 60 A is the current limit we set in the drive, and 140 A is where the supply board starts to trip.
- **A stiff foot raises the leg force,** in the full set from about 920 to 1,190 N at 1.8 m/s, and to 1,330 N on a harder floor.
- **The damper with a block passed every row up to 2.4 m/s** and hit 3 times at 3.0 m/s. It wears out, see below.
- **Each row makes one thing worse.** We did not combine them, and 0 of 100 still allows 3.6 % bad machines. The columns with a 46 mm block and no brake were added after a first look, on the same machines.

What the other parts add to the 46 mm block:

<!-- adds -->
| 100 machines at 1.8 m/s, nothing made worse | Largest leg force, torque gone, N | Wrong way, N | Gear broken, N | Held still, torque gone | Wrong way | Gear broken |
|---|---:|---:|---:|---:|---:|---:|
| 46 mm block alone | 925 | 1007 | 899 | 17 | 0 | 0 |
| Windings + 46 mm block | 494 | 532 | 906 | 100 | 55 | 0 |
| Full set | 582 | 556 | 917 | 1 | 2 | 0 |
<!-- end adds -->

When the gear breaks, only the block is left, so nothing on the motor side changes the force.

## For which landing speeds nothing here is good enough

A healthy drive with no fault, 48 machines:

<!-- healthy -->
| Landing speed, m/s | Drop height, mm | Deepest fold, mm | Reached the 65 mm stop | Largest ground force, N |
|---|---:|---:|---:|---:|
| 0.6 | 18 | 46.9 | 0 of 48 | 183 |
| 1.2 | 73 | 48.9 | 0 of 48 | 316 |
| 1.8 | 165 | 62.8 | 0 of 48 | 456 |
| 2.4 | 294 | 67.5 | 45 of 48 | 601 |
| 3.0 | 459 | 69.5 | 48 of 48 | 801 |
<!-- end healthy -->

- **Up to 1.8 m/s:** good enough in simulation, if the leg's structure survives the forces in the table above.
- **2.4 to 3.6 m/s:** the full set still had no hits with the sprung foot, so it may soften an accidental fall. But the healthy leg already runs out of travel, and the leg forces reach 1,200 to 2,000 N. **Treat nothing here as good enough.**
- **Faster:** not tested, so assume none works.

## Landing softly does not rescue the brake

This is the brake with no block, on 96 other machines.

<!-- gait -->
| Hits of 96 machines: torque gone / wrong way | 0.05 m/s | 0.2 m/s | 0.4 m/s | 0.6 m/s | 0.9 m/s |
|---|---:|---:|---:|---:|---:|
| Planned brake alone | 0 / 26 | 0 / 28 | 0 / 28 | 0 / 32 | 0 / 48 |
| Faster magnet brake alone | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 11 |
| Tied windings alone | 0 / 11 | 0 / 11 | 0 / 11 | 0 / 17 | 0 / 21 |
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

**This may help every joint, not only legs.** The arm stopped in about half the distance and with less load on the gear, on all 16 machines. **This is one test case:** the arm being lowered, the program frozen at 0.75 s, and machines from the set we use for choosing. The joint model was still being reviewed, so it must be repeated on fresh machines and at several moments when the joint is final.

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

**The block's real price is room.** The leg must fold 46 mm further than normal work without parts colliding.

**The damper wears out.** Its maker gives a life of about 10,000 m of rod travel, and our stride uses that up in about 17 hours.

The spring costs motor heat because the motor must pull against it when the foot is in the air.

## When the catch itself fails

96 other machines, hits as torque gone / wrong way / gear broken.

<!-- fail -->
| What is fitted or broken | Hits at 1.2: gone / wrong way / gear | Hits at 1.8: gone / wrong way / gear | Hits at 2.4: gone / wrong way / gear | Largest leg force at 1.8, N |
|---|---:|---:|---:|---:|
| Windings + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 2 | 883 |
| Damper + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 510 |
| Brake + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 2 / 2 | 883 |
| Only the block works | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 3 / 3 | 1130 |
| Windings, block missing | 0 / 2 / 96 | 0 / 28 / 96 | 19 / 74 / 96 | 1721 |
| Damper, block missing | 14 / 18 / 27 | 16 / 28 / 30 | 34 / 47 / 37 | 510 |
| Windings with one wire open + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 2 | 883 |
| Windings tied 10 ms late + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 2 | 883 |
| Windings through diodes + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 2 | 883 |
| Damper at half strength + block | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 715 |
| Windings + TS35-19 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 2209 |
| Windings + TR76-46 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 900 |
| Damper + TR76-46 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 510 |
| Only TR76-46 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 996 |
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

**The block's curve is an estimate.** ACE prints the force curve of one size only, TR93-57. We scaled it to TR76-46 by stroke and rated energy, then let each machine's block be between half as stiff and 25 % stiffer. The leg forces depend on it. ACE offers the curves of all types on request.

**Before copying this, check the current.** Largest value at each speed, for a few milliseconds:

<!-- amps -->
| Largest current in the tied windings, A | 1.2 m/s | 1.8 m/s | 2.4 m/s | 3.0 m/s | 3.6 m/s |
|---|---:|---:|---:|---:|---:|
| Windings + 25 mm block | 143 | 167 | 191 | 213 | 217 |
| Full set, 46 mm block | 141 | 168 | 196 | 198 | 218 |
<!-- end amps -->

The motor's maker allows 80 A for 3 s and says nothing about more. Whether the magnets survive is **unverified**. The transistor above is rated 85 A without a break at 25 °C case temperature, and 250 A for pulses short enough to keep it below 175 °C.

## Can the numbers be trusted?

Ten pencil sums against the same case in the simulation:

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
| Catalogue block, curve by points: squeezed by | 18.5 mm | 18.3 mm | 4 % |
| Sprung foot driven past its 22 mm: pushed in by | 25.6 mm | 25.5 mm | 2 % |
<!-- end sums -->

A time step four times finer changed 2 of 2,592 hit verdicts, both for a 25 mm block at 3.0 m/s. The largest leg force of a group moved by up to 4 %, and that of single machines by up to 23 %, so read forces as rough.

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
- **Whether the leg survives.** About 930 N at 1.8 m/s, 1,630 N at 3.0 m/s, and more with a stiff foot, were not checked against any foot, knee or frame.
- **A real block or a real sprung foot.** The block's curve is scaled from a larger size. The foot plate is a design assumption of Revision E, and nobody has built it.
- **A real oil damper.** We let its force rise in a straight line with speed. The pages we read show no such curve.
- **Friction, play and rotor inertia as measured.** They are estimates with wide ranges.
- **Sideways landings, stairs, repeated hits, or a block warm from earlier hits.**
- **How the tying is triggered and powered safely.** Tying while the drive is still switching would short the supply. The switch-over needs its own study.
- **A failure rate.** We planted the faults. 200 machines with no hit still allow 1.8 % bad ones.
