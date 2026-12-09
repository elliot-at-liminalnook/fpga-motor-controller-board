# FOC motor controller: the hardware between the FPGA and the motor

An open-source motor controller with a good feature set, built so that
anyone can check it. The FOC algorithm lives on an FPGA; this repository
designs everything between the FPGA's pins and the motor's wires.

It began as a set of lessons. On 2026-11-25 the aim changed: we are
designing our own board, taking the feature set of Trampa's VESC 6 MkVI
as inspiration and choosing what we want from it. The lessons remain, and
more are written when they help a decision.

- **What the board will do:** [board/features.md](board/features.md). A
  proposal so far. Nothing is designed yet.
- **The first prototype of one motor channel:** [board/channel/README.md](board/channel/README.md),
  tracked in [board/STATUS.md](board/STATUS.md). A schematic and a routed
  board made by script. Not built.
- **How the pieces fit together:** [docs/system-map.md](docs/system-map.md).
- **What to rerun to check everything:** `make check`.

Other people's designs kept for study are indexed in
[docs/reference](docs/reference/README.md).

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

## How to check everything

```bash
make check
```

This runs every simulation and fails if any result disagrees with its hand
calculation. ERC and DRC are added to it once schematics exist.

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

We are adding the features of Trampa's current VESC 6, the MkVI, to our
copy one block at a time. The list, with the evidence for each feature
and what is done, is in
[sim/baseline_vesc6/mkvi-features.md](sim/baseline_vesc6/mkvi-features.md).

## From lessons to our own board

After the lessons, each block is drawn in KiCad one at a time, with a
datasheet reference recorded for every connection.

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
