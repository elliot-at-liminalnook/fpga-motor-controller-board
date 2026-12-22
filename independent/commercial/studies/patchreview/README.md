# Review of our own firmware additions

Report: [PATCHREVIEW.md](../../../../docs/independent-commercial/topics/PATCHREVIEW.md). Licence of everything here: Apache-2.0, as moteus.

| File | What |
|---|---|
| `patches/0101` to `0104` | Our fixes, on top of `../image/patches` and `../faultwire/patches` |
| `combined/first.patch`, `combined/motor.patch` | One file each against moteus `dfd74db`. Use these, not the pieces |
| `combined/first-and-check.patch`, `motor-and-check.patch` | The same with `../currentcheck/patches/0004`. Built by `../currentcheck/build.py` as `first+check` and `motor+check` |
| `headers.cc`, `stubs/`, `hosts.py` | Our headers compiled for the computer, before and after the fixes. Also writes `combined/` |
| `review.rs`, `emulate.py` | The hazards as emulator cases, and a private copy of the emulator |
| `build.py`, `check.py` | Development builds, and the emulator runs into `results/` |
| `planted/` | A 17th settings group, to show that it stops the start. Never load it |

```
export PATCHREVIEW_WORK=/some/empty/folder
python3 -B studies/patchreview/hosts.py
python3 -B studies/patchreview/emulate.py    # needs build/faultwire, see ../faultwire/README.md
python3 -B studies/patchreview/build.py
python3 -B studies/currentcheck/build.py     # the two files with the current check
python3 -B studies/patchreview/check.py
python3 -B studies/patchreview/check.py speed
```

Run `hosts.py` again after any patch changes: it writes the combined files that the builds read.
