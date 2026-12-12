# Project rules

## Engineering priorities

Engineering conservatism must be traceable to a requirement, physical constraint or credible failure scenario. Every significant cost, complexity or performance penalty should have a documented justification. Prefer measured evidence over speculative margins, and distinguish protection against a fault from continuous operation during that fault.

Deliver a capable, affordable, robust robotics controller. Evaluate speed,
torque, manufacturability, parts supply, installed mass and cost across
the whole robot. Consider shared energy management and independent local
fault protection. Board dimensions are flexible. Treat simulations as
evidence with assumptions. Record the conditions for retiring provisional
limits. Start with [the current handover](board/HANDOVER.md) and
[owner requirements](board/features.md). See [AGENTS.md](AGENTS.md)
for the same priorities across tools.

## What this project is

An open-source motor controller with a good feature set, built so that
anyone can check it.

- **The goal is a design worth using,** not a set of lessons. The feature
  set of Trampa's VESC 6 MkVI is the inspiration. Its features, and the
  evidence for each, are listed in `sim/baseline_vesc6/mkvi-features.md`.
- **Open source throughout:** the tools, and the design itself. Anything
  borrowed keeps its licence, and where it came from is written down.
- **Checkable by anyone.** Use `make check` and document any separate
  engineering studies, evidence files and bench checks. That is what makes an open design worth trusting.
- **The owner is new to motor drives and power electronics.** Writing
  stays plain. A lesson is written when it helps the owner understand or
  decide something. Lessons are no longer the point.
- Being correct and checkable matters more than being finished quickly.

Decided by the owner on 2026-11-25: **we are designing a new board**, and
choosing its feature set ourselves.

- `board/features.md` is the new board's feature list. A feature is in
  only when the owner has marked it there. Claude proposes, the owner
  decides.
- The copy of the community VESC 6 board in `sim/baseline_vesc6` stays as
  a reference and as the place the tools were proven. Do not extend it
  further unless asked.
- The tools made for it (the netlist checks, the board script helpers,
  the layout checks) are meant to be reused on the new board.

## How to read these rules

Most of these rules are defaults. Claude uses its own judgment about how
to get the work done: which tool, what order, how large a step. When it
departs from a default, it says so in its report: which rule, and why.

A few rules are marked **always**. Those are not defaults. They change
only when the owner says so.

## Writing

- Explain each new term the first time it appears.
- One idea per section. State what the reader should take away.
- Say what a check does not cover as well as what it does.

## Features

- Every feature has a row in a feature list: what it is, the evidence for
  it, and how far it has got (schematic, simulation, board).
- A feature is not called done on the strength of one of those. Say which
  it has reached.
- Record what a feature costs as well as what it adds: board area, parts
  on a second side, holes in a plane, anything moved to make room.

## Verification

- Every simulation has a hand calculation, and a script that fails if the
  two disagree by more than a stated tolerance. Explain any remaining gap.
- Every schematic connection to an IC gets an entry in the datasheet
  reference log: part, pin, datasheet page or figure. A choice with no
  source is logged as "no reference, design decision".
- **Always:** never state a part's pinout, rating or behaviour from
  memory. Read the datasheet and cite it. If the datasheet cannot be
  read, say so and log the fact as unverified.
- Build in blocks and check after each one: ERC after a schematic block,
  DRC after a layout block. How large a block is, is a judgment call.
- After layout, run `kicad-cli pcb drc --schematic-parity`.
- When a custom design rule is added, add a test that plants a violation
  and confirms DRC catches it.
- Any failure seen becomes a small, reproducible test case with a known
  answer before it is fixed (the owner, 2026-12-09). For the router these
  live in `tools/router/cases.py`.
- `make check` should pass before work is called done. If it does not,
  the report says exactly what fails and why. A check is never weakened
  to make it pass without saying so.

## Tools

- **Always:** only open-source tools.
- Anything in the distribution's own archive (Arch Linux's since
  2026-12-09, Ubuntu's before) may be installed without asking.
- **Always:** ask before adding a tool or downloading a file from any
  other source unless the owner already authorized it for the task.
  Verify the official source, available signatures or hashes, compatibility
  and dependencies. Prefer isolated installs. Skip unverified tools.
- Makers' datasheets are the exception (the owner, 2026-12-09): download
  them without asking. Keep them in `docs/datasheets/`, which is out of
  git, and log each in `board/datasheet-log.md`.
- KiCad files may be changed as text, with `kicad-cli`, or by a script
  that uses KiCad's own Python module (`pcbnew`). Keep the script in the
  project, so the change can be read and re-run.
- GUI automation is a last resort. Prefer anything that leaves a script
  behind.
- Exploratory work (trial layouts, renders, scratch simulations) needs no
  permission. Keep it out of the project until it is worth keeping.
- **Always:** nothing is sent for fabrication without the owner's own
  review.
