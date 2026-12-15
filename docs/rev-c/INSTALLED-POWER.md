# Gearing changes the battery load more than the controller does

The [corrected voltage check](BUYER-MOTION.md) uses the published amplifier timing. It preserves the normal-load results here and changes the optional speed comparison.

**Compare the 12 to 1 heavy joint first if it can meet the robot's speed, precision and backdrive needs.** In the simulated 24-axis robot it saved 269 W during steady motion. Moving the custom electronics from a nearby group to each motor saved another 20 W on the original gear. Changing between the regional custom system and the purchased drives changed the estimate by just 5 W. Extra control power or cooling can reverse that last result.

## Most of the energy goes through the motor

Each example drives eight light, eight arm and eight heavy motors at their [trial speeds and continuous currents](TRIALS.md). The terminal supply is 23.2 V at the hub. Each motor is 1.35 m from that hub along the power route. The original heavy reduction is 8 to 1. The comparison includes 16 motor-mounted brake coils held open, load sensors and protection allowances. Idle means enabled switches, zero current request and all brakes open. A hold produces effort at zero speed.

| Implementation | Active idle | Hold | Steady motion | Net return during braking | Power wire |
|---|---:|---:|---:|---:|---:|
| Purchased at motors, c1 and x1 | 197 W | 873 W | 2,930 W | 1,131 W | 1.67 kg |
| Custom heavy only, purchase the rest | 193 W | 839 W | 2,897 W | 1,163 W | 1.67 kg |
| Custom processor at every motor | 200 W | 846 W | 2,904 W | 1,157 W | 1.67 kg |
| Four individual processors near a group | 200 W | 868 W | 2,925 W | 1,136 W | 1.92 kg |
| Paired programmable logic near a group | 248 W | 915 W | 2,973 W | 1,089 W | 1.92 kg |
| Paired logic in a central cabinet | 247 W | 987 W | 3,021 W | 1,019 W | 3.50 kg |

The [2,016 scored events](../../revc/evidence/installed-events.csv) retain individual terms. In the regional processor example the motor shafts receive 2,009.6 W. Estimated output after the gears is 1,791.36 W, or 61.25% of pack input. The windings dissipate 558 W. Major remaining costs include 101 W for open brakes and their conversion, 40 W in the power bridges, 27 W for the current sensors and board copper, and 43 W in the wires and terminals between the drives and motors. [Per-job results](../../revc/evidence/installed-loads.csv) separate those terms by drive type.

At 12 to 1 the same ideal torque needs 20 A on the heavy joint. Total input falls to 2,656 W and modeled efficiency reaches 67.45%. Wire mass falls to 1.48 kg. The comparison fixes forward gearbox efficiency at 90% for both reductions and omits iron loss. Backlash, friction, peak motor speed and reflected inertia can change the decision. This lower-current alternative earns no 60 A qualification.

### Small differences change sign easily

The load script charges the custom processor drive 1.25 W of extra power beyond the common services. Raising that assumption to 3 W moves regional running power from 2,925 to 2,968 W. A 1.25 W fan on each custom heavy drive alone moves it to 2,935 W. Allowing an extra 1 W interface and external capacitor losses on every purchased drive moves the purchase example to 2,958 W. A [direct brake comparison](SUPPORT.md) raises the regional case to 3,190 W. Measure complete modules at matched load before spending engineering effort chasing a small predicted bridge advantage.

The [duty examples](../../revc/evidence/installed-duty.csv) include a standing mix of 20% enabled idle, 55% holding, 20% motion and 5% braking. A more active mix uses 5%, 10%, 60% and 20% respectively, plus 5% with alternating motors returning energy. The report includes full recovery, no recovery and an illustrative 80% of net returned energy credited. The last convention gives 1,714 W regional and 1,718 W purchased for the active example. No robot duty trace, battery capacity or measured regenerative efficiency was supplied.

## A 150 A pack example changes which joints can help

Two heavy motors request peak effort while the others keep working. The [reservation test](RESERVATIONS.md) now includes the extra electronics and brake power. It uses the same 0.125 A accounting units. Each branch rounds up separately. The illustrative 150 A total and 5% reserve are assumptions. The table uses the regional processor case. Current in the final column is per heavy motor.

| Cells | Heavy reduction | Running reservation | Reservation for full help | Available request with 142.5 A |
|---|---:|---:|---:|---:|
| 8 | 8 to 1 | 132.625 A | 171.125 A | 38 A of 60 A |
| 8 | 12 to 1 | 120.625 A | 149.625 A | 35.33 A of 40 A |
| 10 | 8 to 1 | 105.500 A | 136.250 A | 60 A of 60 A |
| 10 | 12 to 1 | 95.500 A | 118.750 A | 40 A of 40 A |

The table scans in increments of 1 A at the original reduction or two-thirds of an ampere at 12 to 1. The [576 allowance cases](../../revc/evidence/installed-allowance.csv) also check a larger system and reserve changes. The full eight-cell, 48-motor example needs 252 A during ordinary simultaneous motion. A nominal 150 A source cannot honor the baseline. Adding cells changes the current and also changes [voltage protection](ISLAND.md), [stationary thermal limits](BUYER-RATES.md), pack weight and energy. Each needs separate evidence.

**Budget returning current separately.** In the mixed 24-motor example at 23.2 V, the branches draw 64.50 A and return 27.01 A at once. The hub reads only 38.01 A including the shared load. If the drawing drives disappear, the returning ones need an independent sink. All motors braking at the same trial currents return about 1.14 kW net. Imposing a receptive source measures the demand on that sink. It cannot prove that a full battery accepts it.

## Extra protection changes wire size

Putting the purchased system and added services on the [earlier wiring](WIRING.md) gives 5.49% peak DC drop, beyond the provisional 5% goal. Resizing raises local power wire from 1.52 to 1.67 kg. The revised estimate reaches 4.89% when every motor requests peak current. It does not grant that 349 A battery request.

The [wire search](../../revc/installed_power.py) first chooses a phase conductor for continuous holding at the highest-current orientation. For each DC branch it bounds current across the permitted operating voltages. Between model knots, power excluding storage heat is affine in voltage. Dividing by voltage therefore reaches a maximum at an endpoint. A separate bound adds the squared phase amplitude times bank resistance divided by minimum voltage. Upstream branches include all downstream loads. The search enumerates source and branch gauges, minimizing mass under the assumed temperature and voltage limits. It rechecks currents and losses using the actual solved voltages.

The [192 installations](../../revc/evidence/installed-sizing.csv) include a second case allowing any two motors to request peak, with the rest at continuous. On every subtree, only the two largest additional demands can apply. With the regional processor and eight cells, the two-drive assumption saves 80 g and $3.87 in insulated wire. Maintain the broader supply envelope unless a credible enforcement mechanism earns the smaller one.

The [additional comparisons](../../revc/evidence/installed-variations.csv) include 25% higher RMS current for supply-wire sizing only. This resizes the cable. It does not inject extra ripple heat into the power balance. [Seven examples](../../revc/evidence/installed-unsupported.csv) had no adequate size through 120 mm² in the assumed thermal model. All involve 48 motors. Check independent supplies or shorter trunks and the physical cable temperatures. None of these estimates proves safe wire, connector or fuse operation.

## The comparison has defined electrical boundaries

- Use the [12 installation definitions](../../revc/population.py), [purchase rate choices](BUYER-RATES.md), [discrete heavy bridge model](RAIL-POWER.md) and [integrated light and arm switch estimates](STAGES.md). Custom switching is 60 kHz. The two-axis logic option pays the same conductor allowances, with additional isolated converter and logic power in the auxiliary estimate. These are modeled losses.
- Allow 1.5 W per motor for sensing and independent services plus 1.25 W per custom processor drive or 2.5 W per programmable-logic axis. Add 2.4 W per gateway, allocated across its branches. A line network adds 1 W per gateway. A switched network adds 3 W plus 0.45 W per used port including the uplink. Allow 6 W for shared supervision. The [input record](../../revc/evidence/installed-power.json) identifies the alternatives.
- Include 0.15 mΩ in the pack path and 2 mΩ per protected branch for metering and isolation hardware. The custom phase sensor and copper loss is explicit. Purchased-drive loss already covers its normal controller. External protection and interface availability still require verification. Use the [ZS bank with variation](BUS-PULSES.md) at installed count and nominal resistance for the custom alternating loss estimate. The purchased baseline assumes the commercial loss fit covers its internal bank. Its external storage needs remain unknown.
- The [brake comparison](SUPPORT.md) uses Cobot 60 and 80 or, for the direct alternative, Cobot 90 and Classic 120. Conversion efficiency is an assumed 90%. Holding the coils open is distinct from the initial higher power to release them. The examples include no startup surge or claim of mechanical support.
- Solve voltage-dependent loads at the actual branch terminals. The source voltage is specified after battery sag. Negative motor speed represents return with unchanged phase amplitude. [256 off-grid checks](../../revc/evidence/installed-interpolation.csv) differed from direct bridge calculations by under 2 µW each. The whole-system balance must close within 1 µW or one part per billion, whichever allows more. These tolerances test arithmetic. Other uncertainties include cooling, PWM ripple, physical actuator loads and cable routing.
