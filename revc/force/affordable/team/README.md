# Shared interface for the parallel affordable-finger investigation

**Session:** 2026-12-16, 16:20–22:00 EST (budget window resets 03:00 UTC). Principal
investigator and integrator: the main Claude session. Twelve investigators work in
parallel; each owns one slug.

## Ownership (exclusive write access)

| Slug | Investigator | Code | Scratch output | Report |
|---|---|---|---|---|
| mech | 1 Mechanical architecture | `revc/force/affordable/team/mech/` | `revc/out/affordable/team/mech/` | `docs/rev-c/force/affordable/team/MECH.md` |
| motors | 2 Motor and transmission | `team/motors/` | `.../team/motors/` | `MOTORS.md` |
| sensing | 3 Low-cost force/tactile sensing | `team/sensing/` | | `SENSING.md` |
| calib | 4 Calibration station / system ID | `team/calib/` | | `CALIB.md` |
| learn | 5 Machine learning | `team/learn/` | | `LEARN.md` |
| control | 6 Advanced conventional control | `team/control/` | | `CONTROL.md` |
| adversary | 7 Adversarial testing/observability | `team/adversary/` | | `ADVERSARY.md` |
| simaudit | 8 Simulation realism | `team/simaudit/` | | `SIMAUDIT.md` |
| econ | 9 Economics | `team/econ/` | | `ECON.md` |
| manip | 10 Integrated manipulation (families 6–9) | `team/manip/` | | `MANIP.md` |
| embedded | 11 Embedded and protection | `team/embedded/` | | `EMBEDDED.md` |
| wild | 12 Unconventional approaches | `team/wild/` | | `WILD.md` |

Integrator-only (read, never edit): everything outside your own three paths, in
particular `revc/force/affordable/{jobs,lab,prototype,approach,motors,learn}.py`,
`revc/force/affordable/sim/*`, `revc/force/*.py`, all root documents, PROTOCOL.md.
Need a shared change? Copy the file into your own directory and modify the copy,
or post `[INTEGRATOR]` on the bulletin. Never run `git commit`, `git stash`,
`git checkout`, `git reset` or `git clean`. The integrator checkpoints commits.

## Running jobs (one heavy job at a time)

- `revc/force/affordable/team/run <cmd>`: light jobs. One thread, 3 GB, 120 s.
- `revc/force/affordable/team/q <cmd>`: heavy jobs, serialized by a lock. Use for
  anything >60 s, >1 core, >2 GB, neural training, installs or a new C++ build.
  `QTIMEOUT` (s, default 1800) and `QTHREADS` (default 4) override. Keep each
  queued job under 10 minutes; split longer work.
- Run Python as `python3 -B -m revc.force.affordable.team.<slug>.<module>` from the
  repository root. Do not use the GPU.
- Python packages not installed: torch, sklearn, mujoco, pandas. If needed, install
  into the shared venv `revc/out/affordable/team/venv` through `q`, from official
  PyPI only, and record name, version, license and sha256 in your report.

## The bench (read before simulating)

`team/common.py` wraps the frozen single-finger C++ bench: `devices(pop,n)`,
`reference(case)` for the $805.02 hinge, `cheap(case,motor)` for the previous agent's
mode 4 controller on a cheap motor, `scorecard(make,cases)`, `retention(ref,alt)`,
`bootstrap()`, `post(agent,text)`. One device through six families takes ~0.8 s.

- Implemented families: 1 Touch, 2 Fragile, 3 One gram, 4 Hold, 5 Squeeze, 10 Track.
- Families 6 Lift, 7 Slip, 8 Obstruction, 9 Let go are **not** in this bench. The
  manip investigator builds them; everyone else reports them as unresolved.
- **Caution:** `cheap()` swaps only the motor, driver model and controller. It keeps
  the reference's progressive cable, compliant face and well-zeroed bridge sensor.
  Its 95.8% retention on 8 development devices (16:45 EST) is therefore not a price
  result. Any cost reduction must also change mechanics or sensing in the model.
- Profile knobs: `profile.modify(rig=..., law=..., world=...)`. Field lists:
  `sim/rig.def` (sensing, drive, faults), `sim/law.def` (controller),
  `revc/force/finger.py` WORLD/LOOP (plant). `spring.py` and `leaves.py` show how
  the previous agent changed the cable and face.

## Populations and information rules

- Optimize only on `train`, `tune`, `development` devices (`jobs.POP`).
- `transfer` is reserved for the adversary and verifiers. `choice` is for candidate
  selection by the integrator. The final 128-pair population does not exist yet.
- A deployed controller sees only priced sensors, its own command history and
  constants from the declared calibration procedure. Never hidden plant state,
  true force, object identity, future samples or the device seed.
- Split learning data by whole device and object, never by adjacent frames.

## Reporting

- Write your report early and update it as you go. Lead with the conclusion.
  Label every number as calculation, simulation, published measurement or source
  price. There is no physical measurement of these designs.
- Preserve failed experiments in your report and outputs.
- Every simulation result gets a hand calculation and a check script that fails
  outside a stated tolerance (project rule). Put tests in `team/<slug>/test_*.py`.
- Post important discoveries to `docs/rev-c/force/affordable/team/BULLETIN.md`
  promptly. Read it every 30 minutes.
