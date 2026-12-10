# Lesson 09: the capacitors across the battery supply

**What to take away:** the two bulk capacitors drawn on the prototype
channel are far too few. At 30 A the bridge pushes about 14 A of
alternating current into the supply, and the ordinary electrolytic
capacitors found so far may carry about 0.45 A each. The fix is a
different kind of capacitor, and more of them: **six Panasonic
EEHZS1K101UV (100 µF, 80 V), placed beside the half-bridges.** The
ceramics losing half their capacitance turns out not to matter for this
job. They are too small to carry it either way.

Run it with `python3 run.py`. It takes about three seconds.

This is a proposal. Nothing in `circuit.py` or `bom.md` was changed.

## The idea

The battery sits at the end of a wire. A wire has **inductance**: it
resists a quick change in current. The bridge takes its current from
the supply in pulses, 20,000 times a second (the switching frequency
assumed in [thermal.py](../../board/channel/thermal.py)). The wire
cannot follow pulses that fast, so capacitors on the board supply them
and the battery only supplies the average.

The pulsing part is called **ripple current**. It is measured as an
**RMS** value: the steady current that would cause the same heating. A
capacitor has a small **series resistance (ESR)** inside it, so ripple
current heats it. Its maker gives a ripple current rating for that
reason.

Two kinds of capacitor are on the bus:

- **Ceramics**: six of 2.2 µF, two beside each half-bridge. Small and
  quick. At 50 V each is worth about 1.0 µF (the maker's curve, read by
  eye, [bom.md](../../board/bom.md) section 2).
- **Bulk capacitors**: two of 100 µF. Large cans that hold much more
  charge. `circuit.py` gives a value and a 10 mm footprint but no part.

## 1. How much ripple the bridge makes

The current taken from the bus is the sum of the three motor currents,
each counted only while its top switch is on.

**By hand.** Square that sum and average it over one switching period.
A switch is on for a fraction of the period called its **duty**. The
average of one switch's state is its duty. With pulses centred on each
other, two switches are both on for the smaller of their two duties.
That gives the mean square from duties and currents alone, with no
waveform. Average it round one turn of the motor, take away the square
of the steady current, and take the root.

**Simulated.** The script builds the real on/off waveforms (a triangle
compared with three sine waves, 2000 points per switching period),
multiplies and adds.

The two agree within 0.6 % over 60 cases. The cases cover **modulation
depth** (how much of the bus voltage is used, 0.1 to 1.0) and **power
factor** (how far the current lags the voltage, 0 to 180 degrees; past
90 degrees the motor is braking).

A textbook formula for the same thing (Kolar and Round, 2006) was
written from memory, so it is not trusted on its own. Check 1c shows it
matches the hand method to four figures.

**Worst case:** depth 0.61 with the current in step with the voltage.
The ripple is 0.459 A RMS for each amp of phase current peak.

| Phase current (peak) | Ripple into the bus |
|---|---|
| 30 A, all day | 13.8 A RMS |
| 60 A, 2 seconds | 27.6 A RMS |

Almost three quarters of it is near 40 kHz, twice the switching
frequency, because the centred pulses give two bursts per period.

The motor's own current ripple (its winding is only 16 µH) raises
13.8 A to 14.0 A. That line is simulated but has no hand figure.

## 2. Where the ripple goes

Three paths leave the bridge: the ceramics, the bulk capacitors, and
the lead back to the battery. The current divides according to each
path's **impedance** (resistance to alternating current; a capacitor's
falls as frequency rises, a wire's climbs).

**Simulated:** every harmonic of the waveform up to 5 MHz is put
through the three paths, including each part's inductance.
**By hand:** all the ripple is treated as one tone at 40 kHz.

At 30 A, worst case:

| | As drawn (2 ordinary electrolytics) | Proposed (6 hybrid) |
|---|---|---|
| Bulk capacitors, all together | 6.6 A | 14.8 A |
| Each bulk capacitor | 3.3 A | 2.5 A |
| Battery lead | 10.0 A | 1.0 A |
| Six ceramics together | 4.7 A | 5.7 A |
| Bus ripple, peak to peak | 4.7 V | 1.9 V |

The paths can add up to more than 13.8 A because the currents are not
in step, and because of the ringing in section 3.

What it shows:

- **As drawn, most of the ripple runs down the battery lead.** The
  bulk capacitors' assumed 0.3 Ω is more than the lead's impedance. The
  battery and its connectors then carry 10 A of 40 kHz current.
- **Each ordinary electrolytic would carry about 3.3 A against a
  rating of about 0.45 A,** and turn about 3 W into heat. Both figures
  rest on unverified numbers, but a sevenfold gap is not a close call.
  About 15 such capacitors would be needed.
- **The ceramics' lost capacitance barely changes this.** With all
  2.2 µF they would carry 5.68 A, with 1.0 µF 5.72 A. Six microfarads
  or thirteen, they are too small at 40 kHz. Their job is the sharp
  edges, a thousand times faster. Without any bulk capacitors the bus
  would swing 13 V peak to peak.

**This is a consistency check, not evidence.** Both sides use the same
impedance formulas for the same three branches; the hand side at one
frequency, the simulation at many. Agreement shows the script adds up,
not that the split is right. The tolerances also sit only a little
above the gaps. The conclusion of this section does not rest on it.

The hand figures agree with the simulation within 4 to 20 %, when the
simulation is limited to harmonics below 200 kHz. The tolerances are
15 % and 25 %. The reason for the gap: the hand method puts everything
at 40 kHz, and a quarter of the ripple is at other frequencies. The
ceramics' current has no check: one tone is a poor picture of the
edges they handle.

## 3. Resonances

An inductance and a capacitance together have a **resonance**: a
frequency at which they pass energy back and forth and a small push
builds a large swing. **Q** says how sharp it is; under 0.5 there is no
ringing.

The battery lead is assumed to be 30 cm of twin 2.5 mm² wire, 6 mm
between centres: 259 nH by the formula for two parallel wires. Battery
and lead resistance is assumed to be 50 mΩ.

| Pair | Frequency | Near a multiple of 20 kHz? | Sharpness |
|---|---|---|---|
| Bulk and lead, as drawn | 22 kHz | Yes, the first | Q 0.18: damped flat by resistance |
| Bulk and lead, six hybrid | 13 kHz | Below the first | Q 0.40: no ringing, but not far off |
| Ceramics and lead, if no bulk fitted | 128 kHz | Between the 6th and 7th | peak 0.8 Ω |
| Ceramics and the copper to the hybrid capacitors | 620 to 635 kHz | The 31st | Q about 5 |

The last one matters. The low-resistance hybrid capacitors do not damp
it the way poor electrolytics would. The sharp edges of the bus current
ring there, and that ringing is most of the 5.7 A in the ceramics and
most of the 1.9 V on the bus. If the ceramics' resistance at that
frequency is 5 mΩ, not the 35 mΩ used, the figures become 9.2 A and
2.5 V. It depends on an assumed 10 nH of copper between cans and
half-bridges. Shorter copper moves it up and shrinks it.

A longer battery lead lowers the second row's frequency and raises its
Q. That is a reason to keep the lead short or to know its length.

## 4. Heating against the rating

The proposed part, from Panasonic's catalogue "Conductive Polymer
Hybrid Aluminum Electrolytic Capacitors", dated 2026.5, ZSU series,
pages 41 to 42 (pages dated 11-May-26),
https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/DMD0000COL92.pdf
read 2026-11-25:

- EEHZS1K101UV (vibration-proof; EEHZS1K101UP is the standard one):
  100 µF, 80 V, 10 mm across, 16.8 mm long (16.5 mm standard).
- Ripple current 3.5 A RMS at 100 kHz and 125 °C; 2.4 A at 135 °C.
- ESR 15 mΩ at 100 kHz and 20 °C.
- The maker's correction factor for 20 to 30 kHz is 0.85, so
  3.5 × 0.85 = 2.98 A each. (Most of the ripple is at 40 kHz, where
  the factor is also 0.85.)
- 4000 hours at 125 °C. Temperature range −55 to +135 °C.

A **hybrid** capacitor is an electrolytic with a conducting plastic
inside. Its resistance is about a twentieth of an ordinary one's.

| Case | Each capacitor carries | Limit |
|---|---|---|
| Six hybrid, 30 A all day | 2.47 A | 2.98 A |
| The same, motor ripple added, no help from the lead | 2.51 A | 2.98 A |
| Six hybrid, 60 A | 4.95 A | over, but for 2 s only |

At 60 A each can makes 0.37 W against 0.09 W at 30 A. Over 2 seconds
the extra is about 0.6 J, which warms a can by about 0.3 °C if it
holds 2 J per degree (assumed, not from a datasheet). The rating is a
limit on steady heating, so a 2 second burst is not a concern on these
figures. The maker gives no short-burst rating in the pages read.

Five would also pass by this model (the script prints the count). Six
is proposed for margin, and so that two sit beside each half-bridge.

## Recommendation

For 30 A all day and 60 A for 2 seconds, this channel needs:

1. **Six Panasonic EEHZS1K101UV, 100 µF 80 V,** in place of the two
   "100u 100V" parts. Owner's decision.
2. **Keep the six 2.2 µF 100 V ceramics.** Count them as 1 µF each.
3. **On the board:**
   - Count: six cans, not two.
   - Footprint: the can is still 10 mm across (base 10.3 mm square),
     so the diameter in `circuit.py` holds, but it is 16.8 mm tall.
     Draw the footprint from the maker's page 16 to 17 drawing, which
     was not read here.
   - Placement: two beside each half-bridge, not grouped at the
     battery pads. The copper between cans and half-bridges sets the
     620 kHz ringing. Aim well under the 10 nH assumed.
   - Cost: six cans of 10.3 mm square are about 6.4 cm² of board, on
     the same side as everything else, and the tallest parts on it.
4. **One thing to decide first: 80 V is close to the 75 V ceiling**
   the bus may reach while braking (bom.md problem 5). The maker's
   surge figure is 1.25 times rated, at 15 to 35 °C (page 41). No
   hybrid part above 80 V is in this catalogue. If 80 V is too close,
   the choices are a lower braking ceiling, or about 15 ordinary 100 V
   electrolytics, or film capacitors (not studied).

This also settles problem 3 of bom.md in practice: with 100 µF beside
each half-bridge, the gate driver's "10 µF local" is easily met, if
the owner accepts the bus capacitors as local.

## What this does not cover

- **Unequal sharing between the cans.** The six bulk capacitors are
  assumed to share the ripple equally. On a real board each half-bridge
  draws its pulses mostly from the cans nearest it, through the least
  copper. The margin per can found here is small enough that unequal
  sharing could use it up.

- **Nothing is measured.** Every inductance (lead, copper, cans,
  ceramics) is assumed. The ringing in section 3 is as good as those
  guesses.
- **The ordinary electrolytics' figures are unverified:** 0.45 A from
  search snippets in bom.md, 0.3 Ω from a distributor's search
  snippet. No datasheet for one was readable (the copies fetched were
  error pages).
- **The ceramic's figures were read by eye** from KEMET's curves:
  capacitance left at 50 V, and 35 mΩ near 20 kHz. Its resistance
  falls with frequency; one value was used throughout.
- **The hybrid's ESR is given at 100 kHz and 20 °C only.** It was used
  at every frequency and temperature.
- **The 80 V row is marked "NEW"** in the catalogue's table, while the
  same page's summary still says "25 V to 63 V". Stock was not checked.
- **The ripple rating is for 125 °C around the part.** How hot the
  cans run beside the MOSFETs, and how long they last there, was not
  worked out.
- **The modulation.** Plain sine waves and centred pulses are assumed.
  The usual trick of adding a third harmonic to reach more voltage was
  not simulated.
- **Dead time, switching edges and spikes** from the nanosecond
  current steps. That is the ceramics' real job, and a different
  lesson. The edges here are perfectly sharp, which overstates the
  ringing somewhat.
- **Several channels on one battery.** Three or four channels share a
  lead. Separate controllers with unsynchronised PWM add partly; on the
  two-channel board the PWM counters are shared and the two ripples add
  in full (see [DUAL.md](DUAL.md)).
- **Braking energy** raising the bus: lesson 04.
- **The motor-ripple line and the ceramics' current** have no hand
  figure.
- **The footprint** for the new can was not drawn or checked.

![Ripple against modulation depth, and the impedance the bridge sees](bus_capacitors.png)
