# A missing capacitor can put a 200 V transistor above its rating

**Keep the 51 Ω turn-on resistor, 3.3 Ω turn-off resistor and 3.3 nF gate capacitor. Check every phase gate before considering release.** In a 60 A stress simulation on phase U of motor A, losing the commanded transistor’s capacitor raised the peak from 112.80 to 213.65 V. Replacing the capacitor with extra resistance alone also left too little margin. Keep the [detector](../fields/DETECTOR.md), fault energy, cooling and power-loss holds.

PCB SHA-256 `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. All results below are simulations. [Part and model evidence](../datasheet-log.md) and [the power loop study](../fields/LOOPS.md) describe the reference planes. The first two studies use the actual board and change the electrical approximation at the same terminals. The taller current paths are an assumed assembly variation.

## A low-stress check can miss this fault

Both columns use the same frequency approximation for the external circuit at 10 MHz. The second column removes only the driven transistor’s capacitor. The figures are the larger voltage across either switch during the pulse.

| A-U current, supply and assumption | Fitted | One missing |
|---|---:|---:|
| +60 A, 50.4 V, 100 °C, gradual diode recovery | 76.05 V | 78.56 V |
| −60 A, same case | 76.20 V | 78.28 V |
| +60 A, 60.3 V, fast drive and taller current paths | 112.80 V | 213.65 V |
| −60 A, same stress | 104.44 V | 198.07 V |
| +72 A, 60.3 V, stronger gate clamp, taller paths | 126.82 V | 230.14 V |

The 72 A case tests fault margin. Current in the idle transistor reached 61.5 A in the last omission test. An open turn-off path kept the gate above 1 V through the observation window. Either fault can leave both switches conducting. This comparison uses A-U. The six-leg study below also tests missing parts with nominal current path heights.

**Inspect all 36 positions in `gate-inspection.csv`.** Check the feeder code and value as well as both joints. A photograph cannot identify the capacitance of an unmarked chip. Check C101/C103, C201/C203, C301/C303, C401/C403, C501/C503 and C601/C603 for Yageo CC0603JRNPO9BN332. Check R107/R110 and R108/R111 and the equivalent pair at each following hundred. Use the position table for the exact codes and coordinates. Inspection remains unverified.

## Copper currents change the predicted spike

At +60 A and 60.3 V with abrupt diode recovery, the earlier 15 Ω drive and no added capacitor gave 239.60 V. The fitted circuit gave 85.76 V on the same A-U network with frequency dependence. Neither case uses the gate omission fault. The 28 first comparisons include both current directions. In 28 numerical trials, 12 comparisons to the smaller time step changed peak voltage by at most 0.082% with the selected solver and scaling changes. The other 12 pairs froze the copper response at different frequencies and changed peak voltage by as much as 4.91%.

Holding the copper current distribution fixed misses redistribution by magnetic induction. The matched A-U pair uses identical terminals, height, mesh, drive and waveform. At +60 A, 50.4 V it changes the estimated peak from 93.56 V fixed to 76.26 V with induction. At +72 A and nominal heights it changes the peak from 160.89 to 102.79 V and idle current from 38.24 A to 0.007 A. For the reverse pulse the peaks are 169.11 and 95.26 V. The two directions matter.

The fixed model peaks at 170.95 V on B-W at −72 A, above the 160 V design screen. Use each leg’s own return path and coupled copper calculation. The actual transistor and interconnect behavior still needs measurement.

## All six legs lose the voltage margin with one part missing

**A 3.3 nF capacitor matters at each of the twelve driven gates.** Each leg is a pair of transistors that drives one phase of a motor. In the +72 A trial the switch that should be idle carried up to 16.70 A with the driven capacitor disconnected. With all parts fitted it carried less than 0.010 A. Preventing this unintended turn-on matters even if the transistor survives the voltage spike.

The table uses the routed drive and return for each phase. Each row reports peak transistor voltage at +72 A and 60.3 V, with fast drive, nominal conductor heights, magnetic induction in the copper and a 0.10 mm mesh. The first two columns use the same maximum time step. The third tests the effect of halving that step after opening the capacitor.

| Phase | Fitted, 0.25 ns | Open, 0.25 ns | Open, 0.125 ns |
|---|---:|---:|---:|
| A-U | 104.22 V | 200.36 V | 200.42 V |
| A-V | 104.25 V | 200.34 V | 200.43 V |
| A-W | 104.32 V | 200.51 V | 200.57 V |
| B-U | 104.42 V | 200.57 V | 200.65 V |
| B-V | 104.32 V | 200.46 V | 200.54 V |
| B-W | 104.37 V | 200.54 V | 200.61 V |

At −72 A the same omission reaches 186.67–186.87 V. Both directions exceed the 160 V design screen. The +72 A predictions exceed the 200 V rating by less than 1 V. In the intact 72 A cases, changing the copper grid alone changed some peaks by about 2%. Only the fine grid includes missing parts. The resulting uncertainty prevents a claim about breakdown. The loss of margin is clear.

At 50.4 V, all intact ±30 A cases stay below 62 V. The highest intact ±60 A result is 76.59 V. Each trial starts with a prescribed current and observes one switching pulse. No trial establishes a safe current limit, fault interruption time or sustained rating.

## The protection threshold can be later than 72 A

**Keep the trip timing open.** The [static threshold study](SHUNTS.md) gives maximum trip estimates of 74.40–76.20 A depending on direction and location. The existing 72 A comparison alone cannot cover them. For each leg the [late trip script](../fields/late_trips.py) rounds the larger estimate up to the next 5 A and adds a separate 20 A sensitivity case. The extra current has no assumed time delay behind it.

| Intact network on all six legs, both signs | Range of peak voltage | Largest idle current |
|---|---:|---:|
| 80 A at 50.4 V | 81.39–81.52 V | Below 0.001 A |
| 80 A at 60.3 V with fast drive, refined step | 103.06–111.22 V | 0.028 A |
| 100 A at 60.3 V with fast drive | 116.82–125.93 V | 0.214 A |

Across the twelve 80 A fast-drive comparisons, reducing the time step changed the voltage peak by up to 0.101%. The intact estimates remain under 160 V. These cases impose a current at the start of a pulse. A short circuit can continue to increase the current during detector, driver and transistor delay. The unresolved [two-way detector model](../fields/DETECTOR.md) matters for that case.

## One comparison used the same step twice

**Retain one unresolved check out of 72.** For A-W at −72 A with the driven capacitor missing, the first run requested 0.25 ns. A retry solved at 0.125 ns, the same step as the intended refinement. The peaks were 186.789 and 186.846 V. Their proximity does not prove convergence with a smaller step. In total 171 of 448 events needed retries after 180 unsuccessful attempts. The records preserve the first requested and actual solved steps and the failed solver logs.

The other 71 checks used a smaller step and met the numerical criteria. Each requires less than 1% change in peak voltage, switching energy above conduction, turn-off and turn-on times, and maximum channel current. The idle current may change by less than 0.15 A. Both time measurements must be complete. These tolerances compare methods. They cannot establish hardware accuracy.

## Short resistor pulses need separate evidence

[Switch duty](switch_duty.py) traces 132 installed parts from 12 order codes. It checks circuit role, fitted status, pad-to-net connections and waveform provenance. It integrates current squared over each event. For a resistor, multiply by resistance for joules and by assumed events per second for watts. Root mean square current is the square root of the integral times event rate. The unsimulated time contributes zero in these comparisons.

| Part or circuit | Reference maximum | Wider study maximum | Required evidence |
|---|---:|---:|---|
| ERJ-P08J2R0V, 12 transient damping resistors | 0.047 W | 0.572 W | Pulse train and pad temperature, especially R603 |
| RC0805FR-0751RL, 12 turn-on paths | 0.022 W | 0.044 W | 1.10 µJ events and peak stress |
| RC0805FR-073R3L, 12 turn-off paths | 0.014 W | 0.031 W | Up to 3.40 A pulses |
| ERJ-P08F39R0V, two brake gates | 0.00091 W | 0.00875 W | Up to 19.42 V pulse |
| D1WEL1206MR330F-T5, six damping paths | 0.00044 W | 0.00654 W | Peak voltage and pad heat |
| B40910A0107M100, 14 of 16 bulk capacitors | 3.32 A | 12.80 A | Frequency-adjusted ripple, simultaneous bank response |

Reference trials use 50.4 V and up to 30 A per tested phase at 20 kHz or one 52 V brake with 0.90 Ω at 1 kHz. The wider study includes stress pulses, phase repetition up to 40 kHz and isolated brake pulses at 1, 5 and 9.5 kHz. Do not add this finite-pulse transistor energy to the full thermal model. Missing loss values indicate unmodeled resistance or dielectric behavior.

All twelve 2 Ω resistors exceeded the 0.427 W hot comparison in the accelerated study. R603 would reach this comparison at about 29.8 kHz if every cycle repeated that 14.31 µJ event. The comparison assumes linear derating from 70 °C to 155 °C at 100 °C ambient. Verify the applicable mounting and temperature definition. A short pulse exceeding a continuous voltage comparison calls for pulse data. It does not establish a pulse rating violation.

For C1101 the 3.32 A result uses a 2 µH external lead. The 12.80 A result assumes 9,500 events per second, 0.81 Ω and 60.3 V. At that rate the simulated 105.1 µs trace occupies almost the entire cycle. Each pulse starts from the same condition. For an actual modeled stop use the [complete bank](BANK.md), which also includes C1001 and C1002, both brake circuits and charge sharing. Its largest estimated alternating current was 4.363 A. Keep the [100 kHz data point](https://www.tdk-electronics.tdk.com/inf/20/30/db/aec/b40910.pdf#page=9) separate from these estimates.

## Reproduce 328 initial cases, 3,776 part comparisons and the six-leg study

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

For the extended comparison run `python3 -B qualification/rebuild.py --from-stage sites --through sites` after the earlier [input stages](REPORT.md#rebuild-from-the-retained-sources). The study follows 448 simulated pulses including repeated numerical tests. The 156 selected cases provide 3,060 individual device comparisons and 936 driver pin checks. The files `site-events.csv`, `site-comparisons.csv`, `site-devices.csv` and `site-drivers.csv` retain the distinctions. Check `switch-sites.json` for failed attempts and numerical disagreements.

The 112 driver and 48 assembly tests probe uncertainty and defects. The component table uses 60 location pulses, 32 brake cases and 20 matched coupling cases. See `out/qualification/live/switch-cases.csv` for individual waveforms, `switch-load.csv` for per-position peaks and `switch-coupling.csv` for ten matched pairs. Each maximum can occur in a different case.
