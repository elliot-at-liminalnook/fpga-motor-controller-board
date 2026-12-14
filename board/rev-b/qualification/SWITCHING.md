# A missing capacitor can put a 200 V transistor above its rating

**Keep the 51 Ω turn-on resistor, 3.3 Ω turn-off resistor and 3.3 nF gate capacitor. Check every phase gate before considering release.** In a 60 A stress simulation on phase U of motor A, losing the commanded transistor’s capacitor raised the peak from 112.80 to 213.65 V. Replacing the capacitor with extra resistance alone also left too little margin. Keep the [detector](../fields/DETECTOR.md), fault energy, cooling and power-loss holds.

PCB SHA-256 `bffa57f7f86e10740a33228b5a2e2b6531dd28a28ba09faefbe9628e4e7d7adf`. All results below are simulations. [Part and model evidence](../datasheet-log.md) and [the power loop study](../fields/LOOPS.md) describe the reference planes. These results supersede the earlier switching values for the retained board.

## A low-stress check can miss this fault

Both columns use the same frequency approximation for the external circuit at 10 MHz. The second column removes only the driven transistor’s capacitor. The figures are the larger voltage across either switch during the pulse.

| A-U current, supply and assumption | Fitted | One missing |
|---|---:|---:|
| +60 A, 50.4 V, 100 °C, gradual diode recovery | 76.05 V | 78.56 V |
| −60 A, same case | 76.21 V | 78.28 V |
| +60 A, 60.3 V, fast drive and taller current paths | 112.80 V | 213.65 V |
| −60 A, same stress | 104.43 V | 198.06 V |
| +72 A, 60.3 V, stronger gate clamp, taller paths | 126.82 V | 230.14 V |

The 72 A case tests fault margin. Current in the idle transistor reached 61.5 A in the last omission test. An open turn-off path kept the gate above 1 V through the observation window. Either fault can leave both switches conducting. The test covers A-U directly. The other five legs share the circuit and need the same assembly controls.

**Inspect all 36 positions in `gate-inspection.csv`.** Check the feeder code and value as well as both joints. A photograph cannot identify the capacitance of an unmarked chip. Check C101/C103, C201/C203, C301/C303, C401/C403, C501/C503 and C601/C603 for Yageo CC0603JRNPO9BN332. Check R107/R110 and R108/R111 and the equivalent pair at each following hundred. Use the position table for the exact codes and coordinates. Inspection remains unverified.

## Copper currents change the predicted spike

At +60 A and 60.3 V with abrupt diode recovery, the earlier 15 Ω drive and no added capacitor gave 239.54 V. The fitted circuit gave 85.75 V on the same A-U network with frequency dependence. Neither case uses the gate omission fault. The 28 first comparisons include both current directions. The 28 numerical comparisons changed peak voltage by at most 0.060% with the selected solver and scaling changes.

Holding the copper current distribution fixed misses redistribution by magnetic induction. The matched A-U pair uses identical terminals, height, mesh, drive and waveform. At +60 A, 50.4 V it changes the estimated peak from 93.56 V fixed to 76.24 V with induction. At +72 A and nominal heights it changes the peak from 160.85 to 102.75 V and idle current from 38.24 A to 0.007 A. For the reverse pulse the peaks are 169.23 and 95.25 V. The two directions matter.

Prefer the model with induction for A-U. The measured transistor and interconnect behavior remains unknown. The fixed-distribution model is useful for finding risks across all six legs. Its 170.92 V result on A-W at −72 A exceeds the 160 V design screen. Repeat the coupled calculation there before accepting that stress. No scaling factor from A-U applies automatically.

## Short resistor pulses need separate evidence

[Switch duty](switch_duty.py) traces 132 installed parts from 12 order codes. It checks circuit role, fitted status, pad-to-net connections and waveform provenance. It integrates current squared over each event. For a resistor, multiply by resistance for joules and by assumed events per second for watts. Root mean square current is the square root of the integral times event rate. The unsimulated time contributes zero in these comparisons.

| Part or circuit | Reference maximum | Wider study maximum | Required evidence |
|---|---:|---:|---|
| ERJ-P08J2R0V, 12 transient damping resistors | 0.047 W | 0.573 W | Pulse train and pad temperature, especially R403 |
| RC0805FR-0751RL, 12 turn-on paths | 0.022 W | 0.044 W | 1.10 µJ events and peak stress |
| RC0805FR-073R3L, 12 turn-off paths | 0.014 W | 0.031 W | Up to 3.40 A pulses |
| ERJ-P08F39R0V, two brake gates | 0.00091 W | 0.00461 W | Up to 19.42 V pulse |
| D1WEL1206MR330F-T5, six damping paths | 0.00043 W | 0.00654 W | Peak voltage and pad heat |
| B40910A0107M100, 14 bulk capacitors | 3.32 A | 9.28 A | Frequency-adjusted ripple, simultaneous bank response |

Reference trials use 50.4 V and up to 30 A per tested phase at 20 kHz or one 52 V brake with 0.90 Ω at 1 kHz. The wider study includes stress pulses, phase repetition up to 40 kHz and isolated brake pulses up to 5 kHz. Do not add this finite-pulse transistor energy to the full thermal model. Missing loss values indicate unmodeled resistance or dielectric behavior.

All twelve 2 Ω resistors exceeded the 0.427 W hot comparison in the accelerated study. R403 would reach this comparison at about 29.8 kHz if every cycle repeated that 14.31 µJ event. The comparison assumes linear derating from 70 °C to 155 °C at 100 °C ambient. Verify the applicable mounting and temperature definition. A short pulse exceeding a continuous voltage comparison calls for pulse data. It does not establish a pulse rating violation.

For C1101 the 3.32 A result uses a 2 µH external lead. The 9.28 A result also changes the load to 0.81 Ω and raises the supply to 60.3 V. These isolated events do not reproduce the duty of the braking controls or charge sharing across the full bank. Keep the [100 kHz data point](https://www.tdk-electronics.tdk.com/inf/20/30/db/aec/b40910.pdf#page=9) separate from these estimates.

## Reproduce 328 switching cases and 3,584 part comparisons

Start in `board/rev-b` with the inventory and routed loop inputs for the stated board. Preserve the saved circuit, simulator log and waveforms together. Resume only after checking the code, circuit, parameters, result and file hashes.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B fields/tests_edge_cache.py -v
  for batch in first accuracy driver assembly locations brakes coupling
  do
    python3 -B fields/drive_cases.py "$batch" --resume
    python3 -B fields/drive_checks.py "$batch"
  done
  python3 -B qualification/tests_switch_duty.py -v
  python3 -B qualification/switch_duty.py
)
~~~

The 112 driver and 48 assembly tests probe uncertainty and defects. The component table uses 60 location pulses, 32 brake cases and 20 matched coupling cases. See `out/qualification/live/switch-cases.csv` for individual waveforms, `switch-load.csv` for per-position peaks and `switch-coupling.csv` for ten matched pairs. Each maximum can occur in a different case.
