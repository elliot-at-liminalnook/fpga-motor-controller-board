# A second drive behind the same scripts

Findings: [SECONDDRIVE.md](../../../../docs/independent-commercial/topics/SECONDDRIVE.md). All numbers: [report.md](report.md). Simulation only.

```
independent/commercial/bin/light independent/commercial/openstack/second/vesc/build.sh                                   # once, after adapters/vesc/build.sh
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.second.run slip --drive vesc_position    # one test. --robot leg3 for the leg
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.second.conform own_board                 # does a drive do what is asked?
independent/commercial/bin/light python3 -B -m independent.commercial.tests.test_openstack_second
```

| File | What it is | Licence |
|---|---|---|
| `drivers.py` | The drive-neutral interface, the card each drive fills in, five drivers | MIT |
| `conform.py`, `clamp/` | The conformance test and its test stand | MIT |
| `openwire.py`, `own_board.py` | An open message layout, and an example third drive that speaks it | MIT |
| `run.py`, `parts.py`, `scenarios/` | The tests of `../demo` on any mix of drives, and two lost-bus tests | MIT |
| `tune.py`, `report.py`, `*.json`, `report.md` | How settings were chosen, all results | MIT |
| `vesc/` | VESC's own control code as a separate program, with our added stiffness law | **GPL-3.0-or-later**, see `vesc/COPYING.md` |

**Your own board:** copy `own_board.py`, replace `core` with your electronics, run `conform own_board`. `--broken sign` (or `per_turn`, `ceiling`, `expiry`, `mark`) shows what a mistake looks like.
