# Rev A cooling and current limits

**Hold for physical qualification.** Keep assembly on the front. Provide a
removable, electrically insulated cooling interface under both bridges.
Use a chassis only if it passes the same temperature, contact and isolation
checks as a dedicated heatsink. Board area alone is insufficient.

## Proposed operating limits

Treat 30 A per motor as a continuous design target, 60 A as a provisional 0.24-second
boost, both expressed as peak winding current. Include field weakening and
holding current in that vector. Budget at least 58 seconds at or below
30 A between full boosts. Reduce sooner on high temperature. Require
measured recovery before restoring boost. Use the lower of these, motor,
pack, wiring and brake limits. A hot restart must not reset the thermal
budget. A joint must transfer load to independent support if the remaining
torque cannot hold it. Verify this before suspending any load.

The [switching model](../../sim/08_dead_time_and_overcurrent/dual.py)
uses 550 mA on and 100 mA off with 104 clocks of FPGA blanking.
The slower turn-off reduces voltage stress but increases losses. Using
the faster reset setting for cooling estimates understates heat. Even
on a fixed 50 °C frame, continuous 60 A gives 147 °C for the reference
motor at stall and 175 °C in the one-device worst case. See
[the local model](../../sim/06_heat_path/dual.py). The boost case
requires a separate transient analysis and an installed cooling test.

## Simulated cooling comparison

[The complete thermal network](../../sim/23_thermal_dual/run.py) uses
40 °C ambient, 125 °C resistance, both reference motors stalled, initially
soaked at 30 A. Each of 200 cycles has 2 s at 60 A and 58 s at 30 A.
The table gives junction temperatures at cycle endpoints. It excludes
local brake heat, solar load, enclosure heating and loss of fan power.

| Sink to air, °C/W | Steady 30 A | First boost | Hottest endpoint | Final sink |
|---:|---:|---:|---:|---:|
| **0.10** | **88.9** | **120.9** | **121.1** | **48.0** |
| 0.25 | 100.4 | 132.5 | 133.2 | 60.0 |
| 0.50 | 119.6 | 151.7 | 153.2 | 80.1 |
| 1.00 | 158.1 | 190.2 | 193.4 | 120.3 |
| 2.00 | 235.1 | 267.2 | 273.7 | 200.5 |

The previous 0.25 °C/W proposal fails at two seconds. At 0.10 °C/W
a half-second gives about 106 °C and one second about 112 °C.
The full two-second result leaves less than 4 °C for errors.
Require measured margin before allowing that duration. Treat estimates
past the part's rating only as failures.

Values beyond 125 °C indicate failure. The network assumes the heat capacity
of 300 × 146 × 5 mm of aluminium with uniform temperature. It uses a
37-node numerical solution and an independent solution separating average
temperature from differences among devices. For a simultaneous 70 A stall
from 60 °C with a 0.10 °C/W sink, both solutions cross 125 °C
in about 1.8 seconds. A bare board cannot support the full target.

## Post-layout limit revision

The 2 s column above is a stress study. The older 57 °C derating threshold
is rejected. With both axes loaded, sector 3, a 0.10 K/W sink, 40 °C air,
8 s sensor lag and a −3 °C reading error, the 1 mm spatial model found
Q2 at 145.1 °C following 31.5 s at 30 A and 2 s at 60 A. Even a half
second reached 125.3 °C after a 34.5 s preheat. These are separate starts
at 60.3 V with a modeled 80 mA sink drive. At 50.4 V and 100 mA it
reached 122.8 °C after 36 s plus 2 s, still rising at the search limit.
See the review archive's geometry/R/guard-high.csv and guard.csv.

Reduce the 60 A window to 0.24 s, reserve another 10 ms for intervention,
and move derating to about 47 °C. Re-arm below about 43 °C. At high
ambient the board may never qualify for a burst. The [spatial
screen](fields/guard.py) uses 48 °C as a conservative rounded upper
threshold and tests both channels until the last sensor responds. This
does not cover every prior duty history, temperature gradient or sensor
failure. Never use junction estimates as sensor readings.

### Why the one-second trial is on hold

With 80 seconds of possible preheating, the original command window
of 0.99 s plus 10 ms for intervention still fails the 125 °C junction
target in the high-voltage case. Each row below selects the hottest
Q2 result independently. It uses both channels, sector 3, a 1 mm grid,
0.25 s steps, 8 s sensor lag, −3 °C bias and a 48 °C cutoff. The assumed
0.5 mm interface conducts 3 W/(m·K). The cooler is 0.10 K/W.

| Bus and gate sink | Preheat at 30 A | Exposure at 60 A | Q2 |
|---|---:|---:|---:|
| 50.4 V, 100 mA | 18.50 s | 1.00 s | 109.31 °C |
| 60.3 V, 80 mA | 16.25 s | 1.00 s | **128.74 °C** |
| 50.4 V, 100 mA | 19.25 s | 0.50 s | 102.68 °C |
| 60.3 V, 80 mA | 17.00 s | 0.50 s | 120.55 °C |

Repeat the high-voltage cases at 0.125 s resolution. The half-second
peak rises to 120.79 °C after 16.75 s preheat. The full second rises to
129.15 °C after 16.125 s. With the 96.8 K·mm²/W interface below,
the 0.25 s step gives 116.04 °C for half a second and 124.00 °C
for one second. The smaller model impedance is a material sensitivity.
Keep the shorter command limit for both interfaces.

The remaining 4.21 °C in the finer reference calculation does not bound
numerical or physical uncertainty. Verify the actual current decay, source spreading,
temperature gradients and previous duty before enabling high current.
See the archived `earlier.csv` and `earlier-high.csv` in geometry/R.

## Mechanical and purchasing decision

| Option | What to price | Constraint |
|---|---|---|
| Existing chassis | Machined contact lands, insulation, clamp, inspection time and assembly | Lowest incremental material cost if the installed chassis dissipates the heat and remains cool under other robot loads |
| Dedicated assembly | Spreader, insulating interfaces, clamp, fin stack, guarded fan, wiring, monitoring and service access | Use as the design basis. Target **0.10 °C/W or lower** as installed at the worst ambient. Include the fan's load separately |
| Bare PCB | No added hardware | Reject for 30 A continuous on both channels |

Neither assembly has an approved price or part number. The PCB estimate
excludes both. Obtain installed costs including machining, fasteners,
inspection and replacements before choosing. A flat plate of the modeled
mass alone does not establish a sink-to-air resistance.

- Allow at least 162 mm² of usable back copper per MOSFET. The calculation
  assumes 90 filled 0.30 mm holes per tab and a 25 µm copper wall. Check
  actual finished copper, wetting, fill and solder voids on samples.
- The model uses 0.5 mm compressed insulating material at 3 W/(m·K),
  giving 1.03 °C/W per device in the material alone. Measure both contact
  resistances, thickness, compression, flatness and spreading. Prove
  isolation between live islands and chassis through heat cycles and
  vibration. Solder mask alone is inadequate.
- Use local lands on a relieved plate. Keep clear of terminal pins, leads,
  wire joints, back copper outside the thermal areas, fasteners, the module
  and isolated CAN region. Validate clamp load and board bending. The six
  board mounting holes alone do not establish uniform pressure.
- Characterize both motor sensors, tab-to-sensor delay and gradients,
  shunts, terminal joints, buck and driver temperatures. Repeat with a
  blocked rotor, uneven loading, repeated restarts, disconnected sensor,
  fan loss and degraded contact. Confirm the actual assembly stays within
  all component limits and fails safely. No cooling rating is released.

## Implemented guard and remaining uncertainties

The production top samples both inputs per channel. Each has a 10 kΩ
pull-up. Using the TDK B57330V2103F260 curve 8509 and the ideal divider
4096 × R/(10000 + R), code 1280 is about 47 °C, 576 about 81 °C and
1408 about 43 °C. See [TDK p. 6](https://www.tdk-electronics.tdk.com/inf/50/db/ntc/NTC_SMD_Standard_series_0603.pdf#page=6).
These are nominal **sensor** temperatures. The motor curve is assumed
identical and must be confirmed. Neither winding nor junction temperature
can be inferred from these thresholds alone.

- Either code below 1280 returns to the 30 A ceiling. Below 576 or
  at least 4050 latches shutdown. This includes uninitialized readings.
  Clear only while stopped with both inputs in 1408–4049.
- Boot, shutdown, heat and a spent burst cost 1,160,000 carrier periods
  at 20 kHz. To restore boost both sensors must recover and the channel
  must be off, at zero torque demand in current mode with light references,
  disabled by its cap, or commanded to at most 30 A. During recovery
  the timer may expire while holding a load. That alone cannot rearm it.
- First identification or sum of absolute current references above
  5958 counts during RUN spends the whole 4,800-period window even
  if briefly disarmed. The triangle bound can count a diagonal vector
  early. It is independent of the vector limiter. A command ceiling
  cannot guarantee measured peak current during ripple or a transient.
- Register 36 bits 15–12 indicate shutdown, critical input, warm input
  and boost enabled. Bits 11–10 encode cooling, available and spending
  as 0, 1 and 2. Bits 9–0 give whole 102.4 ms bins left. Register 37
  reads the effective cap in Q15 units of 165 A. Register 32 retains
  the requested value. The Verilator trip fixture injects a failed cap
  only for protection tests and is absent from synthesized logic.

Recheck thresholds against sensor tolerance, ADC errors, thermal lag,
the final copper loss map and both loaded channels before release.

### Interface candidate for qualification

[Parker Chomerics THERM-A-GAP PAD 80](https://www.parker.com/content/dam/Parker-com/Literature/Chomerics/Parker%20Chomerics%20THERM-A-GAP%20PAD%2080%20Datasheet%20CHODS1054.pdf)
lists a typical impedance of 0.15 °C·in²/W for the unsupported
1 mm material at 10 psi. That converts to 96.8 K·mm²/W, or about
0.60 K/W over 162 mm². The equivalent input for the spatial solver
is `--interface .0968`. The reference model uses .1667. A glass or
aluminium carrier changes the stack and needs separate characterization.

Even the twelve bridge patches alone would require about 134 N total
at that pressure. Include the brake devices and manufacturing tolerances
in the clamp calculation. Check bow, mounting support, compression stops,
live copper clearance and dielectric withstand after vibration. Typical
material properties cannot guarantee assembled isolation. This sheet
is a test candidate. No installed cooler or isolation system is approved.

## Back copper and plate fit — HOLD

A [contact check](fields/README.md#cooling-contacts-on-r) compares the
model with the filled R board, rear mask and drill exports. **The
162 mm² assumption is not met on this layout.** All 16 rectangles
include 90 tab-net holes. Surface area still varies.

| Device group | Drain copper within 12 × 13.5 mm | Mechanical conflict |
|---|---:|---|
| Odd Q1–Q11 | 154.3–161.0 mm² | Adjacent model lands touch |
| Even Q2–Q12 | 105.2–105.4 mm² | Lands touch and some include other nets |
| Q13 and Q15 | 149.4 mm² | Ground copper also lies under the land |
| Q14 and Q16 | 162.0 mm² | J17 and J19 opening boxes overlap by 0.225 mm |

The rear terminal openings reach y = 16.035 mm while the Q14 and Q16
footprints of the proposed plate begin at 15.810 mm. These are nominal
plan-view limits, before solder and tolerances. On Q2, 2.15 mm² of
the back area belongs to the temperature signal. Do not expose or bridge
that copper. The maximum drain-area change from 0.10 to 0.05 mm samples
is about 0.58 mm². See `contacts.csv` for the per-net breakdown.

Redraw the plate and its dielectric underlay using the assembled lead
and fastener envelopes. The overlap concerns a proposed cooling part.
It can exist on a board with clean electrical spacing checks. Keep the
continuous-area results above as an optimistic comparison.

### Reduced contact sensitivity

The [relieved model](fields/README.md#cooling-contacts-on-r) retains
1,935.5 of 2,592 mm². The following are peak junction estimates in °C
for both axes at stall, sector 3, 50.4 V, 100 mA sink, 40 °C ambient
and 0.125 s integration. For the stress sequence start at the steady
cycle-average temperature for two seconds at 60 A per minute, then
apply 60 A. These rows intentionally disregard sensor derating.

| Cooler K/W | Grid mm | Continuous 30 A | After 0.25 s | After 0.5 s | After 1 s | After 2 s |
|---:|---:|---:|---:|---:|---:|---:|
| 1.00 | 1 | 158.05 | 176.64 | 180.67 | 187.28 | 196.64 |
| 0.25 | 1 | 114.22 | 130.93 | 134.96 | 141.57 | 150.93 |
| 0.10 | 1 | 102.14 | 118.32 | 122.36 | 128.96 | 138.32 |
| 0.10 | 0.5 | 104.10 | 120.42 | 124.53 | 131.32 | 141.11 |

At 0.5 s, the last row rises 2.36 °C relative to the same grid with
full contact. Only 0.47 °C remains to target, less than the 2.17 °C
change on mesh refinement. This hot start exceeds the sensor threshold.
Do not assume it is an allowed command. At that instant the first tile
probe reads 87.2 °C in the model. At continuous stall its estimate is
83.6 °C, also above the nominal critical sensor threshold. **The
continuous stall target may be unavailable even with the strong cooler.**
Keep the shutdown threshold. Verify sustained torque and independent
support under load. The 1 mm grid gives 81.1 °C peak junction while
turning with that cooler. The distinction matters for a stationary joint.

With the earlier sensor-aware preheat search at 60.3 V and 80 mA sink,
use 1 mm contact cells, 8 s lag and −3 °C bias. At 0.125 s time steps
the reference interface now gives 121.75 °C for half a second after
15.625 s preheat and 130.15 °C for one second after 15 s. The candidate
interface gives 116.52 and 124.51 °C at 0.25 s steps. Treat all of these
as comparisons pending finer checks and material validation.

### Two stationary joints at different angles

**HOLD for sustained torque.** Either sensor reaching shutdown can
interrupt support. Evaluate both shafts together before accepting a
holding load. In the R model at 40 °C ambient, 0.10 K/W common cooler
and reduced plate contact, the hotter of the two thermistor pad averages
gives the following steady results. Each motor has the same current
amplitude. Each shaft independently takes one of six sampled positions.

| Bus and gate sink | Interface | Worst at 30 A, 1 mm → 0.5 mm | Pairs reaching 81 °C at 30 A, fine | Worst pair at 78 °C, fine |
| --- | --- | ---: | ---: | ---: |
| 50.4 V, 100 mA | Reference | 83.03 → 84.74 °C | 24/36 | 25.94 A |
| 50.4 V, 100 mA | Thin | 79.15 → 80.79 °C | 0/36 | 28.20 A |
| 60.3 V, 80 mA | Reference | 89.95 → 91.91 °C | 36/36 | 22.40 A |
| 60.3 V, 80 mA | Thin | 85.28 → 87.14 °C | 31/36 | 24.62 A |

The 78 °C column reserves 3 °C for sensitivity. It gives no guarantee
of sensor accuracy, junction temperature or achievable current. The thin
interface clears 81 °C at nominal conditions by only 0.21 °C, well within
the mesh change. The 0.25 K/W cooler at the higher bus already reaches
103.68 °C on the reference interface at 1 mm. Check actual stationary
loads with independent support, the full angle range, material tolerances,
contact pressure, sensor error and heat soak before specifying any
continuous holding current. Do not raise the shutdown threshold to
sustain a load.

Reproduce with `fields/holding.py filled.json.gz fields_dir manufacturing
holding-1.csv --pitch 1` and repeat with `--pitch .5 --sink .1` to a
different output. The symmetric heat equation allows one reverse solve per
sensor. Combine independent channel contributions with shared loads
counted once. Interpolate the model's cubic or lower losses from 0, 10,
20 and 30 A and solve for each temperature up to 30 A. A forward solve
at 25 A with sectors 3 and 1 agrees within 4e-10 °C in all cases. This
checks the reduction only. The physical uncertainties remain.

Run `python3 fields/holding_map.py holding-.5.csv holding.svg` to plot
all four cases. The nominal reference peak occurs at B− on motor 1 and
A− on motor 2. That pair also gives the largest value in the other
three cases. Include this orientation when validating the cooler.

### Half-second screen failed on the finer grid

The revised FPGA cap is **4,800 periods at 20 kHz**, or 0.24 s after
heavy demand is detected. Leave another 10 ms within a modeled 0.25 s
for response and current decay. Require a measured bound on this delay.
The earlier 9,800-period cap left the same allowance within 0.50 s.

Use reduced rear contact, 60.3 V, 80 mA gate sink, a 0.10 K/W cooler,
sector 3 on both motors, 8 s lag, 3 °C under-reading and 48 °C cutoff.
The 0.5 mm grid and 0.125 s time step give the following hot starts
for the reference material. Each row maximizes temperature separately.

| Modeled 60 A exposure | Prior 30 A stall | Peak Q8 estimate |
|---:|---:|---:|
| 0.125 s | 16.375 s | 116.88 °C |
| 0.250 s | 16.250 s | 119.80 °C |
| 0.375 s | 16.125 s | 122.52 °C |
| 0.500 s | 16.000 s | **125.06 °C** |

At half a second the peak rose 3.31 °C between 1 and 0.5 mm grids.
With only 2.48 °C of calculated margin, the 0.375 s case is also
too close for the design screen. At 0.25 s the calculated margin
is 5.20 °C. All 72 searches reached the cutoff for both sensors
by 24 s of continuous preheating. The direct solve and superposed
responses agreed within 1e−9 °C. This checks the calculation only.
Neither mesh convergence nor a physical limit has been established.
The model assumes ideal current transitions, a particular sector and
switching losses that require separate qualification. The new timer
does not address extended holding loads or a hot start at other angles.
Keep the thermal release hold.

For the candidate material, repeat with identical geometry, thresholds
and lag. The four hottest Q8 estimates in order of increasing exposure
were 111.72, 114.61, 117.28 and 119.71 °C. The corresponding preheats
were 17.75, 17.625, 17.5 and 17.25 s. All 72 searches reached both
cutoffs and direct-solve disagreement stayed below 1e−9 °C. The
0.25 s case improves by 5.19 °C despite the longer preheat. Keep the
same timer until assembled thermal and insulation tests establish the
benefit of the new material.
