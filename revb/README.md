# Reproduce the Revision B logic and preliminary models

**Use the [board workflow](../board/rev-b/qualification/REPORT.md) to check the routed circuit or manufacturing files.** The commands here reproduce the control and logic studies. Even a successful placement of the test logic leaves the real sensor ports, communication and external timing to verify.

Start with the [outcome](RESULT.md), [current response](CONTROL.md) and [switching study](BRIDGE.md). The immutable A baseline and B architecture proposal remain in the repository. These are offline simulations. No command here programs a device or submits a board.

## Software

Use the repository root, Python 3 with NumPy 2, SciPy, matplotlib, a C++17 compiler and existing engineering dependencies. Use a full clone with git history for the A boundary check. On the development machine the FPGA tools are in ~/.local/opt. The schematic uses local KiCad symbols at /usr/share/kicad/symbols. No installer or proprietary models supplied. Work in a clean checkout to avoid mixing logs. Run computationally heavy steps one at a time.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B docs/rev-b/check.py
python3 -B revb/check.py
python3 -B revb/recovery.py
python3 -B revb/assess.py
python3 -B revb/followup.py
python3 -B revb/coupon.py
python3 -B docs/rev-b/reader.py
```

[Model outputs](evidence/model.json) include the joint hypotheses, thermal sensitivities, stop trajectories, controller delays, clock statistics, corruption cases, encoder tests and golden frames. check.py recomputes and compares them with a relative tolerance of 1e-8 and an absolute floor of 1e-8. The optional --record flag overwrites the expected file and is reserved for intentional model revisions. assess.py checks recorded sweeps including deliberate failures. It never runs a solver or clears a hold.

The [packet dictionary](protocol.json) uses little-endian integers. See [scheduling and units](../docs/rev-b/NETWORK.md) and [frame acceptance](control.py). A C++ decoder reads hexadecimal records on standard input. [Cross checks](cross.py) verify both decoders against the same bytes. [Service](service.py) is an offline, read-only fragment codec. Cyclic motion and service messages have separate entry points. There is no network listener, external clock discipline, authenticated onboarding, physical brake controller or bus driver in this implementation.

## Power and protection

[Results and assumptions](RECOVERY.md) cover the December 13 follow-up. recovery.py checks saved switch comparisons and regenerates the veto and support trials. To regenerate everything with ngspice in a clean working copy, run these sequentially. Individual solver failures remain explicit. Review changes to CSV and JSON before accepting a new baseline.

```sh
python3 -B revb/commutation.py revb/evidence
python3 -B revb/veto.py revb/evidence/veto.csv
python3 -B revb/recovery.py --record
python3 -B revb/recovery.py
```

## Logic

```sh
out=board/rev-b/out
for step in lint test event plant study validate compensate route
do
  bash revb/hardware.sh "$step" || exit 1
done
python3 -B revb/timing.py "$out/logic" > "$out/timing.json"
for step in plant study validate compensate
do
  cmp "$out/logic/$step.csv" "revb/evidence/$step.csv" || exit 1
done
```

For a serial replay of all logic benches and eight plant tables, including the longer motor and tuning studies, run `OUT="$PWD/board/rev-b/out/verified-replay" bash revb/replay.sh`. The script stops at the first failure. Check steps.log for completion. Run placement separately.

Earlier [default timing](evidence/handoff-default.json) uses the ordinary route and timing commands above. The compensated seed 2 calibration failed for both profiles at ef9f33e.

At 75977f3 for the contact-aware [default](evidence/proof-default.json) use seed 2 with compensation off as above. For [correction](evidence/proof-correction.json) repeat route with COMPENSATE=1 and a separate OUT directory. Run timing.py on that directory. The [earlier restart fix timing](evidence/restart-timing.json) used the default seed 2 and disabled compensation. Older reports in the checkpoint describe earlier revisions.

At 49454c9, before the stop input changes, the following additional test reproduced an **expected failure** in the experimental configuration. Both variants route, but the heavy design has too few reported wire segments to pass independent calibration. Do not use its empty output file as timing evidence.

```sh
out=board/rev-b/out
SEED=3 COMPENSATE=1 OUT="$PWD/$out/with_comp" bash revb/hardware.sh route
python3 -B revb/timing.py "$out/with_comp"
```

The build references the unchanged A control engine, multiplier, sine table and complementary switch timing from fpga/dual and fpga/trial. [Test bench](rtl/bench.cpp) exercises trust-boundary inputs directly. The carrier is 20 kHz at 36 MHz. The internal input transaction stages ten words and accepts them atomically. Lease, sensor qualification, stop latch and clear inputs come from outside this block. The [resource fixture](rtl/fit.sv) serializes the staging port. Its pin order is arbitrary and incompatible with a physical board. No programming file is generated.

Yosys and the local ABC binary synthesize for GW5A-25A. nextpnr-himbaechel routes with seed 2 by default targeting 43.2 MHz to test 20% frequency headroom. [Timing check](timing.py) invokes the original A wire-delay calibration and multiplier audit under the existing Apicula environment. Logic frequency reports exclude multiplier internals. The independent calculation uses the slowest multiplier arc in that timing table. External input and output timing, pin legality on a product, PLL startup and measured clock limits remain open.

The short-window comparison corresponds to the early diode sign model, retained as a failed interpretation. To regenerate 30ms.csv use the default plant experiment with 600 settling samples for every command. The 400 ms test used 8,000 settling samples on the small steps. Both average 2,000 samples. The correction studies are shorter screening windows. Their ff values −1 and −2 identify the interpolated software hypothesis and the synthesized lookup logic respectively.

## Circuit studies

```sh
out=board/rev-b/out
mkdir -p "$out"
python3 -B revb/stress.py "$out/stress.csv"
python3 -B revb/refine.py "$out/stress.csv" "$out/refine.csv"
python3 -B revb/edge.py "$out/edge.csv"
python3 -B revb/leg.py "$out/leg.csv"
```

These import the previous A ngspice deck and charge functions from sim/02_gate_drive without editing them. Record the ngspice version. Numerical aborts can differ on other systems. Compare every completed peak, energy and solver outcome with the stored files. The generated KiCad drawing uses board/channel/schlib.py. Its nets, remaining warning and limits are described in the [pin register](BRIDGE.md). All prior code and library rights remain with their respective projects.

## Recorder and known limitations

The event store pins the most recent 200 records after the fiftieth post-trigger record. Its clock is 36 MHz. Timestamps use that clock, even when a trigger falls between samples. A reduced prehistory is valid following early startup. Reset loses volatile records. A requested clear requires an inhibited pair, no active cause and an idle writer. Saturated gap count reports missed ticks while pinned. The 256-pair fast ring remains separate.

Memory is 4 × 1,024 × 16 physical bits of addressable words, of which 3,200 words are used. All 3,200 were read back in a wrap and trigger test. Record words 0–3 hold the low-first 64-bit clock count. Words 4–13 contain the two staged sets of phase currents, electrical angle and current request. Words 14–15 hold the preceding q estimates. This internal format differs from the host model's event record. Do not interchange traces. After shutdown, inputs can be stale and cannot establish current decay.

The fit fixture shifts in a 20-bit staging register. For a read hold the address steady through the two-cycle pipeline. Bit 13 selects metadata, with selector 0 giving oldest index and count, 1 first cause, 2–3 gaps, 4–7 first time. Otherwise bit 12 selects the event memory, with frame and word in bits 11–4 and 3–0. Low addresses with both selects clear read the fast ring. This diagnostic port has no operational connection to a host device.

Initial unbanked RAM synthesis produced width warnings. The four explicit banks removed those warnings. The earlier logic-only [seed 1 placement](evidence/seed1.txt) failed on a routing conflict. With the experimental correction in the earlier fixture, seed 2 produced only six route calibration pieces on H, below the ten-piece acceptance floor. Keep that outcome separate from later successful placements. Tool versions used include KiCad 10.0.8, ngspice 47, Verilator 5.054 and Yosys 0.66. Generated source locations and implementation versions can affect placement.

## Local review copy

The local package is for engineering review only. Open board/rev-b/out/Handbook.html after extracting. The ZIP contains the tracked source snapshot, held historical references, recorded study results, generated review pages, coupon schematic and local regression logs. Vendor PDFs, a Git history, tool installations and the separate Revision A archive are excluded. The hardware files under A retain all original holds. To recreate the package use a clean committed checkout on the original workstation with the archived regression logs, rebuild the handbook and coupon, and run `python3 -B revb/package.py`. The script hashes each entry and verifies the contents of the completed ZIP against the input bytes.

## Current between samples

Use the same tool environment as the logic checks. The first ten columns must reproduce the old correction results before the added statistics are accepted.

```sh
bash revb/hardware.sh intersample
python3 -B revb/ripple.py board/rev-b/out/logic/intersample.csv > board/rev-b/out/ripple.json
cmp board/rev-b/out/ripple.json revb/evidence/ripple.json
cmp board/rev-b/out/logic/intersample.csv revb/evidence/intersample.csv
```

## Gate sensitivity

```sh
python3 -B revb/gate_corners.py board/rev-b/out/gate.csv
python3 -B revb/gate_corners.py --compare board/rev-b/out/gate.csv
cmp board/rev-b/out/gate.csv revb/evidence/gate-corners.csv
```

The comparison lists missing runs and disagreements separately. Review all 72 groups. Results apply only to these modeled pulses.

## Motor sensitivity

```sh
bash revb/hardware.sh motor
python3 -B revb/motor.py board/rev-b/out/logic/motor.csv > board/rev-b/out/motor-summary.csv
```

This exploratory test changes bus voltage and winding inductance independently with fixed winding resistance and controller tuning. It makes no claim that a real motor changes only its inductance. Compare the 48 V nominal subset against the heavy intersample evidence before using other points. Each setting includes 192 nonzero commands and 96 release cases. The repeated default route after the recorder change should be compared to [recorder timing](evidence/recorder-clear-timing.json).

## Shutdown timing

```sh
python3 -B revb/shutdown.py board/rev-b/out/shutdown.csv
python3 -B revb/shutdown.py --compare board/rev-b/out/shutdown.csv > board/rev-b/out/shutdown-summary.csv
cmp board/rev-b/out/shutdown-summary.csv revb/evidence/shutdown-summary.csv
```

The fault input is an imposed ramp. A positive margin only means the modeled conducting channel fell below the screening criterion before sensor span was exceeded.

## Experimental H gain scaling

```sh
bash revb/hardware.sh tuning
python3 -B revb/tuning.py board/rev-b/out/logic/tuning.csv > board/rev-b/out/tuning-summary.csv
```

[Gain injection](tuning.py) writes a simulation-only derived module into the output directory. The [plant](rtl/plant.cpp) scales the proportional gain by inductance ratio times 48 V divided by bus voltage and integral gain by 48 V divided by bus voltage. Winding resistance and correction stay fixed. The nominal 48 V, 16 µH results must match the original observations. A scaled model cannot be promoted to hardware without checking range, stability, ripple and sampling delays beyond the stationary study.

## Feedback from a branch fault

```sh
out=board/rev-b/out
python3 -B revb/fault_loop.py "$out/loop.csv"
python3 -B revb/fault_loop.py --retry "$out/loop.csv" "$out/loop-extra.csv" 10
python3 -B revb/fault_loop.py --retry "$out/loop.csv" "$out/loop-two.csv" 2
python3 -B revb/fault_loop.py --compare "$out/loop.csv" "$out/loop-two.csv" > "$out/loop-combined.csv"
cmp "$out/loop-combined.csv" revb/evidence/loop-combined.csv
```

Review unsuccessful attempts too. The 10 nF retry did not recover the missing waveform on the development machine.

## Asymmetric turn-off

```sh
python3 -B revb/fast_trip.py board/rev-b/out/fast.csv
python3 -B revb/fast_trip.py --compare board/rev-b/out/fast.csv > board/rev-b/out/fast-summary.csv
cmp board/rev-b/out/fast-summary.csv revb/evidence/fast-summary.csv
```

The gate column here is the turn-off resistance only. Two missing groups remain unresolved.

## Precharge and recovery

```sh
python3 -B revb/startup.py > board/rev-b/out/startup.csv
cmp board/rev-b/out/startup.csv revb/evidence/startup.csv
```

The final candidate flag describes only analytical reachability and the modeled startup current checks. Run the qualification regression with the same command.

## Detection uncertainty and extended H acquisition

```sh
out=board/rev-b/out
python3 -B revb/sense_budget.py "$out/sense.csv"
python3 -B revb/sense_budget.py --compare "$out/sense.csv" > "$out/sense-summary.csv"
cmp "$out/sense-summary.csv" revb/evidence/sense-summary.csv
python3 -B revb/range_check.py > "$out/range.csv"
cmp "$out/range.csv" revb/evidence/range.csv
bash revb/hardware.sh range
bash revb/hardware.sh wide
python3 -B revb/wide.py "$out/logic/wide.csv"
cmp "$out/logic/wide.csv" revb/evidence/wide.csv
bash revb/hardware.sh wide-route
python3 -B revb/timing.py "$out/logic/wide-placement" --wide
```

The fault comparison contains one unresolved group. range_check.py reads the archived fault summaries. The H wrapper exercise uses correction for the plant study. The separate routing trial keeps correction disabled. The default route and current scaling stay unchanged.

At 49454c9 the wide seed 2 timing command above was an expected failure. It reported seven critical routing segments and the independent check requires at least ten. To check other placements of the same netlist, run these separately after wide-route.

```sh
bash revb/wide_routes.sh
python3 -B revb/wide_review.py board/rev-b/out/logic/wide-placement
```

The review checks every attempted placement. Never use an empty checked.json after rejection as passing evidence.

## Loaded support

```sh
python3 -B revb/check.py
python3 -B revb/recovery.py
bash revb/hardware.sh support
```

The protocol and historical contact comparisons exercise the scheduler alone. The transfer regression uses the complete loaded Node. The RTL guard is a separate simulation target.

## Compensated placement follow-up

The combined H fixture uses wide acquisition, event memory and the optional correction. The narrow fixture uses nominal acquisition and correction. Use different output folders to preserve the reference.

```sh
export OUT="$PWD/board/rev-b/out/combined-check"
COMPENSATE=1 bash revb/hardware.sh wide-route
bash revb/wide_routes.sh
python3 -B revb/wide_review.py "$OUT/wide-placement"
python3 -B revb/timing.py "$OUT/wide-placement" --wide
export OUT="$PWD/board/rev-b/out/narrow-compensated"
COMPENSATE=1 bash revb/hardware.sh route
# Keep the original seed 2 failures in both review tables.
bash revb/wide_routes.sh --precision
python3 -B revb/wide_review.py "$OUT" --precision
mkdir -p "$OUT/wide-placement"
cp "$OUT"/{pair1.json,timing1.json,route1.log,placed1.json} "$OUT/wide-placement/"
bash revb/wide_routes.sh
python3 -B revb/wide_review.py "$OUT/wide-placement"
unset OUT
```

The --wide timing option checks the H index only, including in a narrow build. The default checks both. The compensated P seed 2 calibration in the narrow build failed at 49454c9 and passed at 75977f3 with separate stop inputs. At ef9f33e both compensated nominal-range placements at seed 2 failed calibration. The H directory name selects an index here and does not change the synthesized input range. The followup.py command near the start of this file recomputes summary tables from stored engineering results, reruns the startup and converter models, and checks negative controls. It cannot replace the solver and FPGA rebuilds.

## Supply loss during braking

```sh
python3 -B revb/ride_through.py > board/rev-b/out/isolated.csv
cmp board/rev-b/out/isolated.csv revb/evidence/isolated.csv
python3 -B revb/hold_energy.py > board/rev-b/out/hold.csv
cmp board/rev-b/out/hold.csv revb/evidence/hold.csv
```

The first screen models isolated powered braking until a rail threshold. It preserves early rail exits and excessive mechanical work. The second compares moving and stationary loads across seven storage sizes.

## Thermal policy comparison

```sh
python3 -B revb/thermal_policy.py > board/rev-b/out/thermal-policy.csv
cmp board/rev-b/out/thermal-policy.csv revb/evidence/thermal-policy.csv
```

The fixture reports scalar current magnitudes for a stationary duty cycle. It is separate from the motion scheduler. No simulated temperature is a measured thermal limit.

## Loaded-axis command handoff

Run `python3 -B revb/integration.py` for the state transitions and `python3 -B revb/transfer.py` for the 800-case timing sweep. The follow-up check reproduces [the summary](evidence/transfer.csv). The normal Node requires confirm_transfer with a withheld session after release. TransferTrial is a separate candidate for supervised waiting.

## Incomplete branch fault groups

Run `python3 -B revb/resolve_trip.py board/rev-b/out/trip-repeat` to regenerate fast and sense retries and combined comparisons. The follow-up command recomputes both summaries from the stored attempts. Run `python3 -B revb/range_check.py --complete` for the expanded sensor screen. The default reproduces the original 47-group comparison.

See [source-return studies](RETURNS.md) for switching rebuilds. Run `python3 -B revb/manual_veto.py > board/rev-b/out/manual-veto.csv` to regenerate the stuck-clear and pulse-width comparisons. The script expects the original restart failures and both versions' short-pulse misses.

Run `python3 -B revb/short_veto.py > board/rev-b/out/short-veto.csv` to repeat the post-detector pulse test. Keep the narrow missed events as negative controls.

## Dual loaded channel fixture

```sh
export OUT="$PWD/board/rev-b/out/loaded-check"
bash revb/hardware.sh loaded
bash revb/hardware.sh loaded-route
python3 -B revb/timing.py "$OUT" --wide
unset OUT
```

The last flag selects the H report index. This fixture uses the ordinary current range. The serial replay now also runs the loaded-pair bench.

## Shared power

`python3 -B revb/pack_grants.py` exercises the double allocation failure and bounded delivery histories, then generates the [workload table](evidence/grants.csv). The follow-up check compares this table byte for byte.

`python3 -B revb/settling.py` generates the [expiry comparison](evidence/settling.csv). The model uses explicit hypothetical response times. The throughput reference uses zero response.

`python3 -B revb/shared_dump.py` regenerates the [shared brake sizing table](evidence/dump.csv). Columns paths and band_paths include one redundant path. The local cost fraction excludes added wiring and control and may be negative.

`python3 -B revb/thermal_loss.py` regenerates the switching-to-thermal sensitivity, checks the steady-state inverse and tests rejection of malformed thermal data. The original coefficient remains the default for thermal_policy.py.

## Stored charge

Run the [isolated comparison](STORAGE.md) before the new bridge trials. Keep the old no-storage baseline for comparison.

```sh
d=board/rev-b/out/diode
mkdir -p "$d"
python3 -B revb/diode_storage.py >"$d/storage.csv"
cmp "$d/storage.csv" revb/evidence/storage.csv
python3 -B revb/diode_bridge.py "$d/diode.csv"
python3 -B revb/diode_bridge.py --compare "$d/diode.csv" >"$d/diode-summary.csv"
```

## Passive engagement

`python3 -B revb/engagement.py` reproduces [the passive engagement sensitivity](evidence/engagement.csv). The follow-up check verifies the table and the impulse and work balances.

## Switch-terminal damping

```sh
d=board/rev-b/out/diode
mkdir -p "$d"
python3 -B revb/snubber.py "$d/rc.csv"
python3 -B revb/snubber.py --compare "$d/rc.csv" >"$d/rc-summary.csv"
```

See the [comparison conditions](STORAGE.md#testing-damping-across-each-switch). Retain the earlier trap runs even when a later solver agrees.

To test numerical sensitivity, repeat the full grid with a 2 nF charge integrator and 4 µs settling, then with a loaded DC operating point and no initial ramp. Keep failures in the original table.

```sh
python3 -B revb/snubber.py "$d/rc2.csv" 2 4000
python3 -B revb/snubber.py "$d/rcdc.csv" 1 0
python3 -B revb/snubber.py --compare "$d/rc.csv" "$d/rc2.csv" "$d/rcdc.csv"
```

For the separate [numerical reference](STORAGE.md#solver-diagnosis) trials, keep the earlier attempts and use a separate comparison. The last argument to each simulation is the charge integrator scale.

```sh
python3 -B revb/snubber.py anode "$d/anode.csv" 1
python3 -B revb/snubber.py cathode "$d/cathode.csv" 1
python3 -B revb/snubber.py cathode "$d/cathode5.csv" 5
python3 -B revb/snubber.py --relative "$d"/{anode,cathode,cathode5}.csv
```

## Reset and trip overlap

`python3 -B revb/reset_race.py` generates the original and stronger-drain comparisons. Repeat with argument 8 for the scaled memory. Run `python3 -B revb/short_veto.py 8` for the scaled regression. [Trial assumptions](RECOVERY.md#reset-and-trip-arriving-together) include deliberate misses.

Repeat only the four incomplete groups, then the three remaining −30 A cases using a DC starting hint. Include **all** matched results.

```sh
for k in cathode3 cathode9 anode5
do
  python3 -B revb/snubber.py --fill "${k%?}" "$d/$k.csv" "${k: -1}"
done
python3 -B revb/snubber.py --relative "$d"/{anode,cathode,cathode5,cathode3,cathode9,anode5}.csv
python3 -B revb/snubber.py --fill hint "$d/hint.csv" 1
python3 -B revb/snubber.py --relative "$d"/{anode,cathode,cathode5,cathode3,cathode9,anode5,hint}.csv
```

`python3 -B revb/snubber_heat.py` reproduces the [switching heat comparison](evidence/snubber-heat.csv) from the completed relative trials. The optional local switching term defaults to zero in the older thermal scheduler regressions.

## Idle switch sensitivity

```sh
d=board/rev-b/out/diode
mkdir -p "$d"
for p in anode cathode
do
  python3 -B revb/idle.py "$d/idle-$p.csv" "$p" 1
  python3 -B revb/idle.py --taps "$d/tap-$p.csv" "$p" 1
  python3 -B revb/idle.py --light "$d/light-$p.csv" "$p" 1
  python3 -B revb/idle.py --bias "$d/bias-$p.csv" "$p" 1
done
python3 -B revb/idle.py --compare "$d"/idle-{anode,cathode}.csv
python3 -B revb/idle.py --tap-summary "$d"/tap-{anode,cathode}.csv
python3 -B revb/idle.py --light-summary "$d"/light-{anode,cathode}.csv
python3 -B revb/idle.py --bias-summary "$d"/bias-{anode,cathode}.csv
```

See [threshold sensitivity](STORAGE.md#can-the-other-switch-turn-on) for scope. The extra tests change the shared source path, load or idle gate bias separately.

For the light-load comparison repeat the entire grid twice, then recompute the phase-angle sensitivity from the checked-in tables.

```sh
python3 -B revb/idle.py --light "$d/light-cathode3.csv" cathode 3
python3 -B revb/idle.py --light "$d/light-anode5.csv" anode 5
python3 -B revb/idle.py --light-summary "$d"/light-{anode,cathode,cathode3,anode5}.csv
python3 -B revb/snubber_heat.py --phase
```

Test [both gate supplies](STORAGE.md#both-gates-on-the-same-supplies) with the same output directory.

```bash
for p in anode cathode; do
  python3 -B revb/idle.py --dual "$d/dual-$p.csv" "$p" 1
done
python3 -B revb/idle.py --dual "$d/dual-hint.csv" hint 3
python3 -B revb/idle.py --dual-summary "$d"/dual-{anode,cathode}.csv
python3 -B revb/idle.py --dual-summary "$d"/dual-{anode,cathode,hint}.csv
```

Replay the same component assumptions with the [late active branch trip](storage_trip.py). Retain all four runs, including the failures.

```bash
for p in anode cathode; do
  python3 -B revb/storage_trip.py "$d/trip-$p.csv" "$p" 1
done
python3 -B revb/storage_trip.py --compare "$d"/trip-{anode,cathode}.csv > "$d/trip-summary.csv"
python3 -B revb/storage_trip.py "$d/trip-anode5.csv" anode 5
python3 -B revb/storage_trip.py "$d/trip-hint.csv" hint 3
python3 -B revb/storage_trip.py --compare "$d"/trip-{anode,cathode,anode5,hint}.csv > "$d/trip-full.csv"
```

## Timing after the sensor interlock change

Run `bash revb/sensor_routes.sh` with OUT unset to rebuild all seed 2 placements. The script returns failure after all seven inspections if any fail. At d85362d only nominal H with correction failed wire calibration. Run `python3 -B revb/sensor_review.py board/rev-b/out/sensor-routes` to reproduce [the current results](evidence/sensor-routes.json). Compare with [the startup regression](RECOVERY.md#sensor-dropout-during-stop-proof).

## Initial response

Run `OUT="$PWD/board/rev-b/out/sensor-replay" bash revb/hardware.sh early`, then `python3 -B revb/early.py board/rev-b/out/sensor-replay/early.csv`. The [first 40 cycles](CONTROL.md#the-first-two-milliseconds) include the reversal transient. The CSV angle unit is 30 electrical degrees.

## Compare scaling during low-current reversals

With OUT unset, run these serially. The second script requires the sweep directory from the first. The offline [projection trial](CONTROL.md#why-the-correction-overshoots) leaves the default and historical compensation logic unchanged.

```bash
python3 -B revb/projection.py --test
bash revb/projection.sh
bash revb/projected.sh 0
```

The sweep requests fixed bias magnitudes via the study input for H only. The second build generates a temporary pair with [the new table](rtl/projected.sv), exhausts angles and boundary commands on the component, then compares all nominal closed-loop rows to the injected sweep. Offset arguments other than zero are sensitivity trials. No synthesis or device timing is implied.

Reproduce the [detected trip extension](RECOVERY.md#holding-an-already-detected-fault) with `python3 -B revb/trip_hold.py` and `python3 -B revb/trip_hold.py --refine`. The initial duration check must fail. The refined run keeps the same acceptance criteria.

For the [second angle grid](CONTROL.md#angles-between-the-original-tests), use the default projection output and build the original early bench with `OUT="$PWD/board/rev-b/out/sensor-replay" bash revb/hardware.sh early`. Run `bash revb/midpoints.sh` then `python3 -B revb/projection.py --mid board/rev-b/out/projection/mid-{original,projected}.csv`.

To reproduce the separate H fixture at zero offset, run the following with the tool versions above.

```sh
OUT="$PWD/board/rev-b/out/projection" SEED=2 bash revb/hardware.sh projected-route
python3 -B revb/timing.py board/rev-b/out/projection/projected-placement --wide
```

For the [actual gain screen](CONTROL.md#gain-checks-using-the-actual-voltage-scale), run `python3 -B revb/response.py --linear`, then `bash revb/response.sh` with OUT unset and `python3 -B revb/response.py board/rev-b/out/response/response.csv`. The gain ports and plant overrides are generated only inside the isolated trial directory. They have no placement evidence.

After response.sh, run the [four shortlisted gain pairs](CONTROL.md#comparing-the-four-gain-candidates) inside the existing output directory.

```sh
script="$PWD/revb/response.py"
(cd board/rev-b/out/response && python3 -B "$script" --repeat ./trial/Vpair)
python3 -B revb/response.py --grid board/rev-b/out/response/grid.csv
python3 -B revb/response.py --mid board/rev-b/out/response/mid.csv
```

Use `python3 -B revb/hold_budget.py` for the [analytical bounds](RECOVERY.md#detector-skew-and-added-capacitance) and append `--spice` to repeat the loaded-circuit experiment. Use `python3 -B revb/heat_reserve.py` for the [repeated boost comparison](STORAGE.md#does-repeated-boost-leave-enough-holding-current).

Run `python3 -B revb/consume.py` for the [manual authorization consumption study](RECOVERY.md#consume-a-manual-clear-before-exposing-permission). Repeat with `--entry` and `--fine` for faults during the initial clear at 40/20 and 10/5 ps maximum steps. The first comparison includes three numerical disagreements.

## Wide sensing with both support guards

Run the [combined H fixture](RECOVERY.md#measure-and-retain-overrange-during-loaded-operation) serially. These targets leave the ordinary pair and the production hold unchanged.

```bash
export OUT="$PWD/board/rev-b/out/combined-support"
bash revb/hardware.sh loaded
bash revb/hardware.sh wide-loaded
bash revb/hardware.sh wide-fit
SEED=2 bash revb/hardware.sh wide-loaded-route
python3 -B revb/timing.py "$OUT/wide-placement" --wide
bash revb/wide_routes.sh
python3 -B revb/wide_review.py "$OUT/wide-placement"
unset OUT
```

For the [receiver threshold comparison](RECOVERY.md#receiver-threshold-and-the-shortest-trip), run `python3 -B revb/receiver.py` for the paired transients, repeat with `--tradeoff` for the drive calculation and `--guard` for the reduced-load candidate. Run serially. The 5 pF failure is intentional.

## Smaller numerical charge integrators

Repeat both symmetric-gate studies with the same circuit and integration controls as the earlier runs. The numerical scaling arguments below are fractional, so use the Python functions directly. The older command-line wrappers parse integer factors. Run from the repository root. These commands write only to the ignored review output folder.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0,'revb')
import idle,storage_trip
out=Path('board/rev-b/out/reduced-charge')
out.mkdir(parents=True,exist_ok=True)
for scale in (0.1,0.01):
    idle.run(out/f'dual-{scale}.csv','anode',scale,'dual')
    storage_trip.run(out/f'trip-{scale}.csv','anode',scale)
PY
d=board/rev-b/out/reduced-charge
python3 -B revb/idle.py --dual-summary revb/evidence/dual-{anode,cathode,hint}.csv "$d"/dual-{0.1,0.01}.csv
python3 -B revb/storage_trip.py --compare revb/evidence/trip-{anode,cathode,anode5,hint}.csv "$d"/trip-{0.1,0.01}.csv
```

Use the same shell environment for the 15 Ω damping connection study. Keep the nominal 1 nH and 2.2 nF rows as controls against the full bridge simulation.

```bash
d=board/rev-b/out/reduced-charge
mkdir -p "$d"
python3 -B revb/damping_lead.py "$d/lead.csv" 0.1
python3 -B revb/damping_lead.py --compare "$d/lead.csv"
```

Repeat all three methods in each remaining ordinary switching group. The retry list follows the first two numerical scales, before looking at alternate references. Then repeat the six incomplete connection groups using the diode cathode reference.

```bash
python3 -B - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0,'revb')
import idle
d=Path('board/rev-b/out/reduced-charge')
retries=[]
for label,point,s in [('cathode','cathode',.1),('hint','hint',.1),('small','cathode',.025),('mid','cathode',.05)]:
    retries.append(d/f'dual-gap-{label}.csv')
    idle.run(retries[-1],point,s,'dual',retry=True)
idle.compare(*(Path('revb/evidence')/f'dual-{name}.csv' for name in ('anode','cathode','hint')),
             d/'dual-0.1.csv',d/'dual-0.01.csv',mode='dual',retries=retries)
PY
python3 -B revb/damping_lead.py --retry "$d/lead-retry.csv" 0.1
python3 -B revb/damping_lead.py --retry "$d/lead-retry2.csv" 0.025
python3 -B revb/damping_lead.py --retry "$d/lead-retry3.csv" 0.05
python3 -B revb/damping_lead.py --compare "$d"/lead{,-retry,-retry2,-retry3}.csv
```
