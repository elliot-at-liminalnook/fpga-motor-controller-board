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
- **How the pieces fit together:** [docs/system-map.md](docs/system-map.md).
- **What to rerun to check everything:** `make check`.

Other people's designs kept for study are indexed in
[docs/reference](docs/reference/README.md).

## The stack

Everything is installed from Ubuntu's own package archive, so each package
is signed by the distribution and the source is available.

| Tool | Version | Used for |
|---|---|---|
| KiCad (`kicad`, `kicad-cli`) | 9.0.8 | Schematics, layout, ERC and DRC from the command line |
| ngspice | 45.2 | Circuit simulation |
| Python with numpy, scipy, matplotlib | 3.14 | Running simulations and comparing them with hand calculations |
| poppler-utils (`pdftotext`, `pdftoppm`) | 26.01 | Reading and rendering reference PDFs |
| Tesseract (`tesseract-ocr`) | 5.5.0 | Reading text back from PDFs that store it as drawings |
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
| 03 | The high-side problem: bootstrap supply | Planned |
| 04 | Dead time and shoot-through | Planned |
| 05 | Three legs and a motor model with back-EMF | Planned |
| 06 | Current sensing: shunt, amplifier, sample timing | Planned |
| 07 | Bus capacitors and ripple current | Planned |
| 08 | Hardware overcurrent protection | Planned |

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
