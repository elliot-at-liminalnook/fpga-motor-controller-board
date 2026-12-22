# Automatic joint set-up

Sets up an unfamiliar simulated joint through a bought moteus c1 drive, then checks the result against hidden truth.
The report is [COMMISSIONING.md](../../../../docs/independent-commercial/COMMISSIONING.md).

| File | What it does |
|---|---|
| `identify.py` | The set-up procedure and four fitting methods. Sees telemetry only |
| `client.py` | The only pipe between the procedure and the joint. Refuses any reply with an unlisted field |
| `rig.py` | Separate process holding the hidden joint. Truth is released only to a caller with a one-run key |
| `tap.cc`, `build.py` | The maker's firmware behind a 1 kHz command player, and a patched private copy of the shared bench |
| `study.py` | Holds the key, runs joints in short stages, scores them, writes `results-second.json` |

```
python3 studies/commission/build.py                                        # after the moteus adapter is built
export RTIMEOUT=240                                                        # a set-up takes about 60 s alone, longer on a busy machine
python3 studies/commission/study.py tune                                   # integrator gain, development joints 0-3
python3 studies/commission/study.py selection                              # joints 10-12, then the gate
python3 studies/commission/study.py confirmation                           # joints 10-15, only if the gate passes
bin/light python3 studies/commission/study.py table                        # rewrite results-second.json from build/commission/cases-second
bin/light python3 studies/commission/study.py do development 0 slip setup  # one joint, one scenario, one stage
seq 0 5 | xargs -I{} bin/light python3 studies/commission/checks.py {}     # side checks, then: checks.py table
bin/light python3 -B -m unittest tests.test_commission
```

The three batches start short single-thread jobs through `bin/light`, four at a time (`WORKERS` changes that).

**Two rounds.** `results.json` is the first round, frozen as published. An independent review then changed the procedure.
`results-second.json` holds the new round on joints nobody had opened: selection opened 2026-12-22 03:17 UTC, confirmation 03:23 UTC, once.
Between the two only the table-making code in `study.py` was repaired, so its hash differs; the procedure and scoring did not change.
To get the first round's code back, copy this folder and run `patch -p1 < first-round.patch` inside the copy.
That is the version the first report shipped with. Its cases were made by an earlier `study.py` (hash in the file), before a scoring sign was repaired.

`checks.py` answers two side questions on development joints: heat carried between moves, and how long the drive holds 20 A.

`tap.cc` compiles the moteus adapter in unchanged (Apache-2.0 firmware). `build.py` copies the shared bench into
`build/commission/src` and adds hidden faults there; with none switched on, a test checks that the copy matches the shared bench exactly.
Joint spreads, faults and friction are our estimates, not measurements.
