# Open source motor control for robots

Get AI Running designs electronics and software that help robots handle everyday objects with care. The designs, code, test data and failures are here for anyone to use, check and improve.

**Everything here is simulated so far.** Nothing has been tested on real hardware, and no board is ready to build.

[Website](https://getairunning.com) · [What works and what doesn't](https://getairunning.com/results) · [Tell us what you need](https://getairunning.com/#ask)

## The problem we're working on

An AI can choose the right grasp and still drop the object if the hand can't react in time.

In simulation, a low-cost two-finger gripper lifted 110 of 120 objects. When we made those objects suddenly more slippery, 22 started to slide. **It caught three**.

Noticing the slide isn't enough. An earlier design noticed 40 of 46 slides and fully recovered none. Finger travel, squeeze limits, fingertip material and motor response all limit each other. Some of the difficulty may come from our own test rules. The two results use different designs and objects, so they don't measure progress from one to the other.

The low-cost gripper's report counts 32 slides. Ten of those were objects it had already failed to lift, so we leave them out here. Ten of the earlier design's 46 had also failed the lift.

Read the [low-cost gripper test](docs/rev-d/COMMERCIAL.md) or the [earlier test](docs/rev-c/force/affordable/INTEGRATION.md). If you have an idea, [email us](mailto:hello@getairunning.com?subject=Catching%20a%20slipping%20object).

## Check our numbers

You need Git and Python 3.9 or later. The whole project is over 600 MB, so this downloads only the few files the check uses.

```bash
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/elliot-at-liminalnook/fpga-motor-controller-board robots
cd robots
git sparse-checkout set --no-cone /site/check_claims.py /site/public/data/ /revd/evidence/market_gears.jsonl.gz /revc/force/affordable/evidence/joint/slides.jsonl
git checkout
python3 site/check_claims.py
```

It recounts these results from the recorded trials:

| Result | Count |
|---|---:|
| Simulated hands that changed a strong grip by one gram-force, about the weight of a paper clip | 24 of 24 |
| Hands that also kept their total force on target | 19 of 24 |
| Objects a low-cost gripper lifted | 110 of 120 |
| Lifted objects that then slid, and were caught | 3 of 22 |
| Slides an earlier design noticed | 40 of 46 |
| Slides that design fully recovered | 0 of 46 |

This shows that our counts match our records. It doesn't rerun the simulations or show how a real hand would behave. To go further, run `git sparse-checkout disable` to download everything, then [run the experiments](reve/README.md).

## Current work

**[Explore the Revision E universal motor controller](docs/rev-e/index.html).** [Check a motor](docs/rev-e/BUILDER.md), [compare two landing speeds](docs/rev-e/RESPONSE.md) or [follow a fault through shutdown](docs/rev-e/RACK-STOP.md). Bring your own motor and sensors. The goal is predictable local interaction, clear setup guidance and a useful record when something goes wrong. This is an offline architecture study. All hardware remains on hold.

[Findings](docs/rev-e/FINDINGS.md) · [Controller](reve/controller) · [Reference applications](reve/examples) · [Run the experiments](reve/README.md) · [Evidence and open risks](docs/rev-e/VERIFICATION.md) · [Handover](reve/HANDOVER.md)

**[What could a builder actually buy?](docs/rev-d/commercial.html)** Explore Revision D stock parts, price breaks, motor swaps, spring lengths and failures. The [commercial study](docs/rev-d/COMMERCIAL.md) includes a [supplier audit](docs/rev-d/SOURCING.md) and [replay instructions](revd/market/README.md). The shopping lists are incomplete. All hardware remains held.

**[How gently can a strong hand grip?](docs/rev-c/force/index.html)** Replay the two fingers lifting a 360 g block, try smaller changes and watch a probe touch down with the force of a 25 mg weight. These are simulations. Read the [findings and failure cases](docs/rev-c/force/FINDINGS.md) or [repeat the comparisons](revc/force/README.md).

**[Revision C recommends one controller per motor near the limb base](docs/rev-c/DECISION.md).** Four drives share a timed gateway. Keep independent electrical shutdown and load support. The proposed architecture is a simulation result. No new circuit board has been designed or qualified.

[Read the study offline](docs/rev-c/index.html) · [Watch the arm and compare costs](docs/rev-c/decision.html) · [Inspect the FPGA trials](docs/rev-c/review.html) · [See open risks](docs/rev-c/COVERAGE.md)

**Revision B has a [routed dual-motor board](board/rev-b/README.md) on engineering hold.** Use the [handover](board/rev-b/HANDOVER.md) to find the current design, [component review](board/rev-b/qualification/REPORT.md) and manufacturing evidence. The [logic studies](revb/RESULT.md) cover individual functions. No hardware has been qualified.

New to motor control? [Start with a cup and a robot hand](docs/rev-c/GUIDE.md). To check the evidence, read the [test boundaries](docs/rev-c/BOUNDARIES.md), [independent audit](docs/rev-c/FINDINGS.md), [replay instructions](revc/README.md) and [handover](revc/HANDOVER.md).

Use [status](STATUS.md) for current results. The [Revision B comparison](docs/rev-b/review.html) is historical. The goal is precise interaction from delicate grasps to strong actuation. The [five earlier defaults](DECISIONS.md#owner-review) belong to B. Use the [Revision C comparisons](docs/rev-c/SHORTLIST.md) to challenge the current proposal.

| Need | Read |
|---|---|
| Product and scope | [Vision](PRODUCT-VISION.md) · [Requirements](REQUIREMENTS.md) · [Decision record](DECISIONS.md) |
| Revision C | [Architecture](ARCHITECTURE.md) · [Command conflict](docs/rev-c/COMMAND-FIT.md) · [Requirements and evidence](docs/rev-c/COVERAGE.md) |
| Historical B design | [Earlier architecture](ARCHITECTURE.md#proposed-revision-b-architecture) · [Torque](docs/rev-b/TORQUE.md) · [Power](docs/rev-b/POWER.md) · [Network and recording](docs/rev-b/NETWORK.md) · [Cost](docs/rev-b/COST.md) |
| Evidence | [A audit](docs/rev-b/AUDIT.md) · [A reproduction](docs/rev-b/BASELINE.md) · [Verification](VERIFICATION.md) |
| Next work | [Roadmap](ROADMAP.md) · [Earlier B plan](REV-B-PLAN.md) · [Agent guidance](AGENTS.md) |

Preserve the historical reading copy and checks with B. Run `python3 -B -c 'from revc.check import documents; documents()'` to check the links without rerunning earlier engineering. The existing `make check` tests A and historical projects and has [known failures](board/dual/REGRESSION.md).

## Historical tools and lessons

The following stack and teaching examples describe the original development environment. They are not B requirements. [Reference materials](docs/reference/README.md) keep their own licenses.

## The stack

Everything is installed from the distribution's own package archive, so
each package is signed by the distribution and the source is available.
Since 2026-12-09 that is Arch Linux's, at the versions below; before, it
was Ubuntu's, with KiCad 9.0.8 and ngspice 45.2. What the move broke is
listed in `board/STATUS.md`.

| Tool | Version | Used for |
|---|---|---|
| KiCad (`kicad`, `kicad-cli`) | 10.0.8 | Schematics, layout, ERC and DRC from the command line |
| ngspice | 47 | Circuit simulation |
| Python with numpy, scipy, matplotlib | 3.14 | Running simulations and comparing them with hand calculations |
| poppler (`pdftotext`, `pdftoppm`) | 26.11 | Reading and rendering reference PDFs |
| Tesseract (`tesseract`) | 5.5.5 | Reading text back from PDFs that store it as drawings |
| gcc | 16.2 | Compiling the router's grid search (`tools/router/astar.c`) |
| pyopencl with Mesa's OpenCL (`python-pyopencl`, `opencl-mesa`) | 2026.1.4, 26.3.1 | The router's maps of fixed copper on a graphics card. Optional: without a card numpy does the same |
| git | system | History and review of every change |

Deliberately left out for now, to keep the set of things you have to trust
small: KiCad MCP servers, third-party autorouters, and code-to-circuit
languages. The AI assistant edits KiCad's plain-text files, runs
`kicad-cli`, and for board layout uses `pcbnew`, the Python module that
comes with KiCad. Board changes are scripts kept in the project. One of
them holds a small track router, about 150 lines, written here so it can
be read.
KiCad's 3D model library (about 4.8 GB) is also not installed.

## Lessons

Each lesson is one small circuit, one idea, and one hand calculation that
the simulation must match.

| # | Lesson | Status |
|---|---|---|
| 01 | [One half-bridge leg and one motor phase](sim/01_half_bridge/README.md) | Done |
| 02 | [The gate is a capacitor, and it needs a driver](sim/02_gate_drive/README.md) | Done |
| 03 | [A filter trades noise for delay, so make it switchable](sim/03_switchable_filter/README.md) | Done |
| 04 | [Braking sends energy back: the brake resistor](sim/04_brake_resistor/README.md) | Done |
| 05 | [The motor as equations: a plant to test a controller on](sim/05_motor_plant/README.md) | In progress |
| 06 | [The heat path over time: how long 60 A can last](sim/06_heat_path/README.md) | Done |
| 07 | [The 3.3 V regulator inside the gate driver](sim/07_buck_regulator/README.md) | Done |
| 08 | [Dead time, and what the driver's overcurrent trip can and cannot do](sim/08_dead_time_and_overcurrent/README.md) | Done |
| 09 | [Bus capacitors and ripple current](sim/09_bus_capacitors/README.md) | Done |
| 10 | [Measuring current: when the board can, and when it cannot](sim/10_current_sensing/README.md) | Done |
| 11 | [Measuring current in the motor wire: a reading at every speed](sim/11_inline_current_sensing/README.md) | Done |
| - | The high-side problem: bootstrap supply | Planned, no number yet |

## Baseline

Separate from the lessons, [sim/baseline_vesc6](sim/baseline_vesc6/README.md)
is a complete existing motor driver set up to run here: a community KiCad
project following the VESC 6, plus a circuit file of its power stage
driving our motor. Its part values flow from the KiCad schematic into the
simulation, so it is something to build from and compare against.

The [MkVI comparison](sim/baseline_vesc6/mkvi-features.md) is retained for study.

## Licence

Our own work here (the board design, the scripts, the simulations and the
writing) is under the MIT licence: see [LICENSE](LICENSE). You may use,
change and sell it, provided the copyright notice stays with it. It comes
with no warranty. **Nothing here has been built or tested as hardware.**

Other people's work keeps its own licence. The MIT licence above does not
cover it:

| What | Where | Licence |
|---|---|---|
| The community VESC 6 KiCad project, by craigg96 | `docs/reference/vesc6_open_hardware`, and our changed copy in `sim/baseline_vesc6/kicad` | MIT, craigg96's own: the `LICENSE` file in each folder |
| The official VESC 6 MK5 schematic, by Benjamin Vedder | `docs/reference/vesc6/VESC_6_mk5.pdf`, and the same file in `docs/reference/vesc6_open_hardware/Published Schematics` | Creative Commons Attribution-ShareAlike 4.0, as its source page states |
| Trampa's VESC 6 MkVI manual | not stored; only our review of it, in `docs/reference/vesc6_mkvi_manual` | none: Trampa's document |

[docs/reference/README.md](docs/reference/README.md) says where each came
from.
