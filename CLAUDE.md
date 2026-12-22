# Project rules

Use the [Revision E handover](reve/HANDOVER.md) and [evidence map](docs/rev-e/VERIFICATION.md) to resume research. A motor profile proposes a job. Only fresh independent evidence can establish its limits. Preserve the difference between command, measured winding current, estimated torque and directly sensed output. Review the complete clock, signal, power and support paths before treating any combination as a working drive.

## Engineering priorities

Engineering conservatism must be traceable to a requirement, physical constraint or credible failure scenario. Every significant cost, complexity or performance penalty should have a documented justification. Prefer measured evidence over speculative margins, and distinguish protection against a fault from continuous operation during that fault.

Use the [Revision E plan](REV-E-PLAN.md) and [AGENTS.md](AGENTS.md) for the
current scope. Preserve the held boards and all prior studies at `a16aeba`.
Develop a universal controller independently of the example actuators and
simulation framework. No PCB development, purchases, external distribution,
fabrication, device programming or powered tests.

Use open-source tools. Write for an owner learning power electronics.
Record test limits, uncertainties and competing aims. Preserve third-party
licenses, original A test behavior and the VESC comparison baseline.
New proposals remain distinct from owner commitments.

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

- Every B feature has a traceable row in REQUIREMENTS.md covering what it is, the evidence for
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
  git. Preserve `board/datasheet-log.md` for earlier boards. Log any new
  Revision E references under `docs/rev-e` to keep the held archive intact.
- KiCad files may be changed as text, with `kicad-cli`, or by a script
  that uses KiCad's own Python module (`pcbnew`). Keep the script in the
  project, so the change can be read and re-run.
- GUI automation is a last resort. Prefer anything that leaves a script
  behind.
- Exploratory work (trial layouts, renders, scratch simulations) needs no
  permission. Keep it out of the project until it is worth keeping.
- **Always:** nothing is sent for fabrication without the owner's own
  review.
