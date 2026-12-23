# From a fresh copy to a stopped arm

**You can freeze a robot drive's program and watch the arm stop, without owning a motor. From a small copy it took 34 seconds, and 6 minutes on a day when the computer was very busy.** The hand got 102 mm further after the freeze. In a planned stop from the same moment it gets 63 mm further. The brake decides most of that, not the electronics.

**It is a simulation.** The motor maker's control program really runs, with our repairs. The motor, gear, brake, supply and safety boards around it are our models. Nothing was measured, and it does not show that a real arm would be safe.

## Words

- **Drive:** the board that turns battery power into motor current. Here it is a moteus x1.
- **Drive program:** the maker's code on the drive's processor. "Frozen" means that it stops running, and the transistors would keep their last setting.
- **Health wire:** a wire that the running program keeps toggling. Silence means trouble.
- **Guard timer:** a timer on the drive's processor that we added. If the program stops resetting it, it switches the transistors off after 0.2 ms.
- **Stop board:** our own small board. It closes the brake when the health wire goes quiet. No such board has been built.
- **Brake:** springs hold the shaft, and current keeps it free. It takes time to **grip**, 28 ms here.
- **Planned stop:** the board closes the brake while the healthy drive slows the arm.

## Do it

**1. Install, once.** On Arch Linux. Other systems were not tried.

```sh
sudo pacman -S --needed git gcc patch diffutils fmt boost python-numpy python-scipy
```

**2. Get a small copy.** Use the address from this repository's own page.

```sh
git clone --depth 1 --filter=blob:none --sparse --branch independent-commercial <address> joint && cd joint
git sparse-checkout set independent docs/independent-commercial
```

Our own computer has no Boost package installed. In our trials the Boost files came from Arch's own package, unpacked by hand and laid beside the system. So step 1 itself was not tried word for word.

This leaves out the other boards and all history: 60 MB in all. If the server ignores `--filter`, it is about 440 MB and still works. It is enough for the virtual joint. It is **not** enough for the drive comparisons, which read old commits ([README](../../../independent/commercial/README.md)).

**3. Build, freeze the program and watch.**

```sh
python3 -B independent/commercial/studies/fresh2/start.py
```

It downloads the maker's source at two fixed versions and compiles it inside this folder. Nothing is installed on your system. Compiling takes most of the time. The folder then holds about 0.2 GB. Later runs take about 5 s.

## What you see

An arm lowers 17.3 N·m of weight at its top speed. At 0.75 s its drive program freezes.

<!-- table watch -->
| After the fault | What happens |
|---:|---|
| 0 ms | The program freezes. The transistors keep pushing |
| 0.2 ms | The stop board sees that the health wire is quiet and orders the brake to close |
| 0.25 ms | The guard timer has switched the transistors off. The motor no longer pushes |
| 3.5 ms | A slower check finds that the drive no longer answers |
| 3.5 ms | The board resets the drive |
| 12.5 ms | The board cuts the supply |
| 28.25 ms | The brake grips |
<!-- end -->

<!-- table stop -->
| | Furthest the hand gets, mm | It then swings around, mm |
|---|---:|---:|
| Program frozen | **102** | 98 |
| Planned stop from the same moment | 63 | 49 |
<!-- end -->

Both distances are the furthest point of a swing, not where the hand rests. The held arm swings on its springy gear. Our gear model damps that too little, so a real arm would probably calm down sooner.

**Why so far?** The program freezes, but the weight does not. Until the brake grips, the arm keeps moving and gravity speeds it up. Then the brake slows it, and the gear twists. By hand that gives 109 mm. The simulation gives 102 mm. The hand calculation has no damping, so it reads a little high. On 28 other simulated machines it was between 1% and 8% high.

Noticing takes a fraction of a millisecond, so faster electronics would barely help. **A faster brake would.**

Open `independent/commercial/build/fresh2/watch.html` for a moving picture, ten times slowed.

## Other machines and other moments

**The machine above is near the bad end, but not the worst.** We drew 28 others, with different gears, brakes, motors and temperatures, and froze each at the same moment. All 28 were stopped. 17 got less far than 102 mm and 9 got further. The range is 82 to 112 mm. 28 machines are far too few to call it safe.

The moment matters too. On the first machine:

<!-- table moments -->
| Frozen at, s | Furthest the hand gets, mm | Planned stop, mm | Past the end of its plan, mm |
|---:|---:|---:|---:|
| 0.3 | 13 | 0 | 0 |
| 0.5 | 13 | 0 | 0 |
| 0.6 | 26 | 11 | 0 |
| 0.7 | 89 | 56 | 0 |
| 0.75 | 102 | 63 | 0 |
| 0.8 | 88 | 52 | 0 |
| 0.9 | 27 | 6 | 25 |
| 1 | 14 | 0 | 14 |
<!-- end -->

A freeze in the middle of the move gives the longest distance, but the arm was going that way anyway. **A freeze later in the move carries the hand past the end of its plan,** and that is where it can hit something.

## Break something else

```sh
W="python3 -B -m independent.commercial.studies.fresh2.watch"
$W --list                                   # every fault and job
$W "drive program frozen" --at 0.9          # another moment
$W "gear slips"                             # this one falls
$W "winding hot"                            # nobody notices this one
$W "brake does not grip" --then-stop        # the board orders a stop, and the arm falls
```

The list has 57 faults. All but one play from the small copy. At the usual moment they end like this:

<!-- table every -->
| What the guide says | Faults |
|---|---:|
| STOPPED: a board, the drive or the brake ended the motion | 37 |
| NOBODY NOTICED: the arm finished its move, so this job hid the fault | 17 |
| FELL | 2 |
| Cannot be played, and says so | 1 |
<!-- end -->

**A fault that nobody notices is not harmless.** A brake that cannot grip does nothing until you need it. That is why the last line above also orders a stop. Only the brake can hold this arm when the drive lets go, so no electronics can save it. [One complete virtual joint](VIRTUALJOINT.md) runs every fault on many machines.

## The rest of the environment

| You want to | Go to | Copy needed |
|---|---|---|
| Try every fault on one joint | [Virtual joint](VIRTUALJOINT.md) | Small |
| Compare moteus, VESC, ODrive, SimpleFOC and Revision E on one task | [README](../../../independent/commercial/README.md#compare-two-drives-on-one-task) | Full |
| Test your own control code | [README](../../../independent/commercial/README.md#add-your-own-controller) | Full |
| Test a leg or a 24-joint robot | [Robot environment](../../../independent/commercial/openstack/README.md) | Full |
| Run the maker's compiled program in a processor model | [Emulator](../../../independent/commercial/emulator/README.md), 6 GB | Full |
| Choose parts | [Recommendation](../RECOMMENDATION.md) | None |
| Reuse the code | [Whose work is in this folder](../../../independent/commercial/NOTICE.md) | None |

## What broke on a fresh copy

We followed the guides as a stranger, in a closed-off folder with an empty home. On 2026-12-23 every command in the [README](../../../independent/commercial/README.md) up to the robot test worked from the published branch, with nothing added.

<!-- table broke -->
| Trouble | Now |
|---|---|
| A zip file or `git archive` copy: the old setup script stops, because it reads old commits | Use a clone. The small copy here reads no old commit |
| The old setup script never built the drive program of the virtual joint. That build wanted a 6 GB toolchain | `start.py` builds only what is needed from the committed patch |
| The old setup script ended after 9 minutes **without a message**: one compile job passed the 120 s limit on a busy computer | `start.py` allows 1,800 s. For the old script, set `RTIMEOUT=1800`. It still gives no message |
| 25 files on this branch hold the home folder of one person, 9 of them in the two folders of this guide. Two builds read the place of a library from there | `start.py` goes around it. `fix_paths.py` repairs the 9. It was tried on a copy and is not yet applied. The other 16 belong to older studies that are kept as they were, so the owner decides |
| The guide offered 57 faults, and 29 of them crashed: our script used the wrong part of the joint | Repaired, with a test. 56 play, and the last one says that it cannot |
| For 17 faults the guide said that the arm fell. It had finished its move: nobody had noticed the fault | Repaired, with tests. The guide now says stopped, not noticed, or fell |
| The suite `joint_cases` fails: the old setup script does not build a library that it needs, and that build holds a private folder name | Open. After `fix_paths.py`, `studies/currentcheck/build.py libraries` makes it, and all 36 tests passed |
| Two of our own new scripts failed: one import was missing, and a file called `numbers.py` hid a part of Python | Repaired, with tests |
<!-- end -->

## Our published numbers, read again

We took 25 numbers from the [recommendation](../RECOMMENDATION.md) and [where custom hardware helps](../WHERE-CUSTOM.md) and worked each out again from the stored results.

Eight of the 25 come from two models of our own guesses. We ran both again with new random numbers. None of their 22 published values moved by more than rounding or 4%. **That shows that luck did not make them. It does not show that the guesses are right.**

<!-- table numbers -->
| Verdict | Numbers |
|---|---:|
| Holds | 11 |
| Condition missing | 13 |
| Does not hold | 1 |
<!-- end -->

We used one rule for all 25:

- **Does not hold:** our own stored results contradict the sentence.
- **Condition missing:** the number is stored, but the page leaves out the brake time, or that fewer than 30 machines were run, or another stored result that changes how you would read it.
- **Holds:** everything else, to within one unit of the last digit shown.

The ones that did not pass:

<!-- table wrong -->
| Page | Published | Verdict | Why |
|---|---|---|---|
| Recommendation | the worst simulated hand end 77 mm past its plan with 15:1 gears | Condition missing | The 77 mm needs a 20 ms brake. A later study with a 32 ms brake, the slow end of what our stop boards allow, gives 124 mm on other machines. The "within 4 mm" beside it comes from that later study |
| Where-custom | With 8:1 gears, 128 and 134 mm. | Condition missing | Also with a 20 ms brake. The later study with 32 ms gives 159 and 165 mm |
| Recommendation | Each noticed all 960 faults on a falling joint | Condition missing | Only 320 of the 960 runs lower the load. The others hold or lift it. They come from 60 machines, and from one form of the fault: with half the asked output instead, Revision E missed 3 of 18 in the same study |
| Where-custom | the joint turned up to 86 mm further along its path, against 8 mm on Revision E | Does not hold | Our own stored runs hold a worse one: 102 mm on moteus, once in 960 runs. There Revision E reached 7 mm. The 86 and 8 come from a reviewer whose runs are not in the table. Over both sets the worst are 102 and 8 |
| Recommendation | both miss about half the cases where the program believes its own wrong voltage | Condition missing | True for the voltage rule alone. With both of our rules, as in the virtual joint, moteus noticed 197 of 240 and missed 18%. That does not make the 197 safe: 45 were noticed after more than 2 ms, and the worst hand ended 103 mm past its plan |
| Where-custom | 52 mm on moteus as sold, 19 mm with our check, 17 mm on Revision E | Condition missing | Also with a 20 ms brake. With 32 ms the last two become 50 and 46 mm in the later study, on other machines |
| Where-custom | At half voltage: 45, 39 and 17 mm | Condition missing | Also with a 20 ms brake. With 32 ms the last two become 92 and 53 mm in the later study |
| Where-custom | It stopped 1 of 400 healthy x1 machines | Condition missing | The limit was chosen on the first 200. The honest count is 0 of 200 fresh ones, which still allows 1.5% |
| Recommendation | the hand goes 71 to 106 mm past its path with the 24 to 32 ms brake | Condition missing | The page does not say that these are six moteus machines and four of Revision E |
| Recommendation | Revision E noticed a sensor 3 A wrong in 48 of 48 simulated runs, and moteus in none | Condition missing | Only with limits fitted to each drive. With one shared set, Revision E also sees 0 of 48. With its best limits moteus saw 1 of 48. 48 runs are 8 machines |
| Recommendation | Our outside board takes 9 to 65 ms | Condition missing | That range is for a slipped angle sensor. For a weak wrong voltage the same kind of board, which has no current sensors, took up to 86 ms. A watcher with its own current and shaft sensors, not designed yet, noticed half within 0.8 ms, but took 367 ms at worst and missed 1 of 960 |
| Recommendation | caught 159 of 160 legs when it engaged within 10 ms, 98 at 20 ms and 17 at 30 ms | Condition missing | For the nominal spring and damper. With 20% less damping it caught only 111 to 114 of 160 at 10 ms, with a stiffer or a softer spring |
| Recommendation | Without one, even a perfect drive passed 0 of 24 gentle-force tests | Condition missing | For a cable finger with friction. A finger without friction passed 22 of 24 without a force sensor |
| Where-custom | It passed 46 of 48 simulated fingers in one noise test and 40 of 48 in another | Condition missing | It is 12 different simulated fingers, each on four objects, not 48 fingers |
<!-- end -->

## What this does not show

- **Nothing about a real arm.** No motor turned. A real brake, gear or processor can fail in ways that we did not model.
- **A safe limit.** One load, one move and 29 machines are a demonstration. See the wider spread in [One complete virtual joint](VIRTUALJOINT.md).
- **The virtual joint is still being checked** by another part of this project, so every distance here is provisional.
- **The safety boards exist on paper only.** The 200 µs guard timer on the drive is our model too.
- **The download was tested against a copy on the same computer,** not over the public address. A slow connection adds time.
- **Reading a stored result again** shows that a page quotes it correctly. It does not show that the simulation was right.
