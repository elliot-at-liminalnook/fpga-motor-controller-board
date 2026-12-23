# What a dead short does to the drives, and which fuse and switch to fit

**Do not put 20 mΩ sense resistors on a c1 with only a filter and small diodes at the amplifier pins. That network saves the amplifier pins but not the phase pin.** In our simulation a short to ground pulled the phase pin to −7.1 V; the chip allows −5 V. 5 of 36 shorted-lead cases failed.

**20 mΩ passed all 36 cases once a power diode was added from ground to each motor terminal.** It also passed 180 random mixes of our guesses, 12 of them with less than 20% to spare. All of this needs a revised c1 board. We could not read the c1 transistor's pulsed current rating, so nobody has shown that the transistors survive.

**For the supply branches: Eaton JJN fuses of 60 A (two heavy joints), 30 A (four arms) and 15 A (eight fingers), each behind an electronic switch that opens in microseconds.** They hold normal peaks and can break the battery's fault current.

**Corrected after an independent review.** The first version scored the amplifier pins only and said the small network "passed all 36". It also put 0.6 V on pins of the finger branch switch that allow 0.3 V. Both are fixed below and each has a test.

Written 2026-12-22 09:27 UTC. Nothing was built or measured. Unless a line says otherwise, numbers are **our simulation** (ngspice). Fuse and part ratings are **documented by vendor**. Wire, supply and capacitor values are **estimates**.

## What we checked

A *sense resistor* turns motor current into a small voltage for the amplifier. Bigger resistors read quiet currents better. In a short they also make more voltage.

The c1's driver chip (DRV8323, TI SLVSDJ3D p. 12) has two groups of pins that a short can overstress:

| Pins | Allowed all the time | Allowed for 200 ns |
|---|---|---|
| *Amplifier pins*, across the sense resistor | ±1 V | ±3 V |
| *Phase pin*, on the motor terminal | −5 V | −7 V |

We count anything over 200 ns as continuous. "With margin" means 20% below these limits.

The chip has two trips. One watches the sense resistor. The other watches the voltage across each switched-on transistor. Both must see a fault for a set delay before they act.

We tried leads of 0.05 to 2 µH (roughly 5 cm to 2 m of wire), two trip settings on the c1 and three on the x1, and typical and slow chips. The c1 ran from 24 V and the x1 from 37.8 V.

## The c1: how large a resistor survives?

Best trip settings: 260 mV on the transistor, 250 mV on the resistor, 2 µs delay. The firmware ships with 940 mV, 500 mV and 4 µs. The table counts shorted-lead cases over a printed limit, out of 36.

| Resistor on the c1 | Bare | With 10 Ω and two small diodes at the amplifier pins | The same, plus a power diode at each motor terminal |
|---|---|---|---|
| 2 mΩ (as sold) | 0 | not needed | not needed |
| 5 mΩ | 17 | 0 | 0 |
| 10 mΩ | 24 | 0 (3 lack margin) | 0 |
| 15 mΩ | 30 | 3 | 0 |
| 20 mΩ | **34** | **5** | **0** |

- **Bare, 20 mΩ is hopeless.** In 34 of 36 cases the amplifier pins went over a limit, reaching 4.4 V and −5.6 V. The small network keeps them between 0.65 V and −0.68 V.
- **Bare, 2 mΩ is the largest that passes with margin at every lead length.** That margin is thin.
- **With at least 1 µH in every shorted path, 7 mΩ passes bare.** You cannot promise that: a lead can short right at the board.
- **No bare resistor passes when a transistor fails short.** Even 2 mΩ sees 1.8 V for 0.7 µs. That board is already scrap. With the small network, 0 of 4 such cases failed.

**A short to ground is the awkward one.** Its current returns through ground, so the sense trip never sees it. Only the transistor trip acts. After switch-off the current flows backwards, up through the sense resistor. That pulls both the amplifier pin and the phase pin negative for microseconds. By hand, the phase pin goes to the current times (resistor + wiring + transistor), plus 0.9 V for the transistor's own diode.

## All our guesses at once

We drew 180 random shorts. Temperature, capacitors, wire, supply, trip levels and transistor strength all varied together. The spreads are our guesses.

| Board | Fail a limit | Lack 20% margin | Lowest phase pin |
|---|---|---|---|
| 2 mΩ, bare | 0 of 180 | 7 | −3.9 V |
| 10 mΩ, small network | **14** | 23 | −6.5 V |
| 20 mΩ, small network | **25** | 34 | −9.9 V |
| 10 mΩ, small network and power diode | 0 | 0 | −4.5 V |
| 20 mΩ, small network and power diode | 0 | 12 | −6.1 V (under 200 ns) |

**So 10 mΩ needs the power diode too.** It passed the tidy grid above but not the random mixes.

## Which protection works

- **Small network, for the amplifier pins:** 10 Ω in series with each amplifier pin and two small Schottky diodes from the positive pin to ground (MBR1H100SF). Schottky diodes start to conduct at a low voltage. Hot leakage could shift the reading by up to about 35 mA at 20 mΩ (hand bound from the data sheet, before calibration).
- **Power diode, for the phase pin:** a 10 A Schottky (V10P10) from ground to each motor terminal. It gives the current a path that avoids the sense resistor. It carried up to 171 A for microseconds; its rating is 180 A for 10 ms (Vishay 89006 p. 1). It costs three large parts close to the transistors, some switching loss we did not work out, and a new board layout.
- **A cheaper clamp also passed, but we do not recommend it.** 10 Ω in the phase-pin wire and one small diode hold the pin at −0.7 V in every case. But the chip then holds the upper transistor partly on after switch-off: 47 A still flowed at 4.5 µs with a 0.1 µH lead. We did not try it with a failed transistor.
- **A 10 A Schottky pair straight across the resistor fails.** At 20 mΩ it still broke a limit in 26 of 36 cases.
- **Moving the resistor into the motor lead avoids the phase-pin problem.** See Revision E below.
- **Faster trips alone do not help enough.** Current rises by up to hundreds of amperes within the shortest 2 µs delay.

## Do the tight trips fire in normal finger use?

No, in our simulation.

- Switching spikes stayed over a trip level for at most 0.26 µs. The shortest delay we assume is 1.4 µs.
- The lowest current that could trip a hot, unlucky c1 is 6.6 A (hand calculation). A finger with 20 mΩ reads to about 1.75 A, or 3.5 A at the lower gain. The motor's own peak is 5 A.
- At rest, the drive sends bursts of only 0.43 µs, shorter than the trip delay. We feared the chip would miss a short then. It did not, because the current keeps circulating. The one miss was 2 mΩ with 2 µH of lead, at 15 A.

TI prints only typical trip levels and delays for this chip. Our spread (level ±20%, delay ±30%) is a guess.

## The x1: the resistor is fine, the shipped trip settings are not

| Trip settings on the x1 (transistor, resistor, delay) | Not tripped after 45 µs | Over a pin limit | Highest supply |
|---|---|---|---|
| As shipped: 700 mV, 500 mV, 4 µs | **21 of 36** | 8 of 36 | 109 V |
| 200 mV, 500 mV, 4 µs | 0 | 0 (3 lack margin) | 83 V |
| 200 mV, 250 mV, 2 µs | 0 | 5 of 36 | 67 V |

- **Neither better setting wins everywhere.** The faster one keeps the supply lower. The slower one keeps the pins inside their limits. The board's supply limit is 54 V, so with either one the branch clamp and diodes matter.
- **Pins:** the few cases over the limit last at most 72 ns too long. They come from a guessed 0.5 nH inside the resistor. Treat this as borderline. The x1's chip allows −10 V for 200 ns on the phase pin (TI SLVSDY6A p. 10), and no case went below −2.4 V.
- **Transistor:** it saw at most 1162 A with the fast setting, against a pulsed rating of 1453 A (onsemi FDMT80080DC p. 1, at 25 °C). The lowest trip, 81 A, is above the 57 to 65 A peak of ordinary moves ([RESETSTOP](RESETSTOP.md)). *Added on 2026-12-22:* it is not above harsh healthy work, where 173 of 200 simulated machines passed 81 A ([current check](CURRENTCHECK.md)). So measure the board's real trip before you choose 200 mV.
- **A transistor that fails short** draws about 1825 A from the board's own capacitors. That is above the rating. Expect to lose the board.

## Revision E

Revision E (pin e77d0b5) has chosen no gate driver, transistor or trip for this stage, so we tested two readings of it. *Added on 2026-12-22:* by commit `173ec1f6` its studies keep separate EPC2361 transistors and a 50 A trip on the supply branch. We did not run the shorted-lead cases on those.

| Version | Shorted-lead cases over a pin limit | Peak current |
|---|---|---|
| Resistor in the motor lead, INA296 amplifier, our 8 A fast trip, 5 mΩ | **0 of 36** | 339 A |
| The same at 20 mΩ | **0 of 36** | 296 A |
| Same chip and layout as a c1, 5 mΩ | 18 of 36 | 413 A |

**Revision E's arrangement is better here than the c1's, for two reasons.** The amplifier allows ±30 V (TI SBOSA04D p. 4). And a resistor in the motor lead is outside the path that drags the phase pin down. The fast trip is our assumption and exists only on paper. Its quick switch-off pushed the supply to 87 V with the shortest lead, so it would need slowing or a clamp.

## Fuse and switch for each branch

A battery with 45 mΩ of total resistance gives 840 A into a short. [WATCHER](WATCHER.md) says about 930 A because it starts from 42 V. A stiff pack with 5 mΩ would give 7.6 kA. We sized for that.

| Branch | Highest normal draw, all joints at once | Switch trips at | Fuse | Fuse current for 0.1 s, against that peak |
|---|---|---|---|---|
| Heavy, two joints | 77 A | 140 to 180 A | JJN-60 | 3.2 times |
| Arm, four joints | 23 A | 117 to 150 A | JJN-30 | 5.6 times |
| Fingers, eight, before their 24 V converter | 4.2 A | 117 to 150 A | JJN-15 | 15.7 times |

Peaks are our calculation at an empty battery, from the [PACKAGE](PACKAGE.md) motors. PACKAGE is being repaired, so run `branch.py` again if its currents change. The heavy figure is above the 60 A branch target in [ARCHITECTURE](../ARCHITECTURE.md). That target must rise, or both joints must not peak together.

- **The switch is meant to do the normal work, but it is unproven.** *Corrected on 2026-12-22,* see [below](#the-branch-switch-may-damage-its-own-driver). It is a TPS48111-Q1 driver with four CSD19532Q5B transistors. It opens at most 1.6 µs after its trip level (TI SLUSEE5E p. 10). Peak current was 293 A with 0.5 µH of wire and 698 A with 0.1 µH. The four together are rated 1600 A for a pulse (TI CSD19532Q5B p. 1).
- **The arm and finger switches use the same 0.3 mΩ sense resistor.** The switch chip allows 0.3 V between its two current-sense pins (TI SLUSEE5E p. 7). Our first finger value, 1 mΩ, put 0.60 V there in a short. With 0.3 mΩ it is 0.20 V, and 0.17 V on the heavy branch. The price is a higher trip: a finger fault under about 120 A is left to the fuse and the drives.
- **The fuse is for a switch that has itself failed.** JJN is rated 160 V and breaks 20 kA of direct current (Eaton 1025 p. 1). It should melt in about 2 ms at 840 A. A 200 ms heavy burst uses about 10% of its melting energy.
- **The fuse does not save a drive.** It is far too slow to protect a transistor. It protects the wire, but only if the wire is thick enough. *Added on 2026-12-23:* we calculated with 5.26 mm² of copper (10 AWG) on the heavy branch and 2.08 mm² (14 AWG) on the arm and finger branches, for short circuits only. Do not use thinner wire behind these fuses, including the taps to single drives. We did not check steady heating in a bundle.
- **The switch needs its input capacitors and an output diode.** We assumed both.
- **Main contactor:** the Sensata GV24 is rated to break 3000 A, enough only if battery and wiring exceed 12.6 mΩ. The GV21 named earlier is not shown to break even 840 A: its chart ends near 220 A.
- **Rejected:** Littelfuse MIDI 498 (32 V) and Bel 0ACH (breaks 1000 A).

### The branch switch may damage its own driver

**When the switch opens a short, its supply side jumps faster than the driver chip allows.** The chip's limit is 60 V/µs on its supply-side pins (TI SLUSEE5E p. 7). This is our simulation, from the [newest check](LATEST.md):

| Circuit | Fastest jump | Highest voltage |
|---|---:|---:|
| Ideal input capacitors, as this page assumed | 196 to 381 V/µs | 37 V |
| Capacitors with 5 nH of inductance (estimate), no ceramic one at the switch | about 10,500 V/µs | 104 to 105 V, on a 100 V part |
| The same with 10 µF of ceramic at the switch | about 1,500 to 2,500 V/µs | 48 to 54 V |

- **The speed limit is broken in every row.** The ceramic capacitor cures the voltage only.
- **A small filter, 10 Ω and 0.1 µF, helps the supply pin only.** The current-sense pins have the same limit and must follow the sense resistor.
- **A slower gate helps** but lets the short reach 464 to 1,131 A.

Treat the switch as unproven until it is redesigned. The fuse and the reset lead do not depend on it.

**One shorted heavy motor lead can also open the whole branch.** Battery current passed 140 A in 30 of 36 x1 cases with the faster setting and in all 36 with the slower one. Both joints on that branch would lose power, so their brakes must close.

## What to change

1. Keep 2 mΩ on any c1 that stays as sold.
2. For 10 or 20 mΩ, build a c1 copy with the small network **and** the power diodes. The c1 design files are open.
3. **Leave the driver chip's transistor trip (`vds_lvl_mv`) as delivered until you have measured where your own board trips.** *Corrected on 2026-12-23;* we first said to set tighter trips on every c1 and x1. At 200 mV some x1 boards may trip at 81 A, and 173 of 200 simulated healthy machines passed that. A false trip lets go of a loaded joint, which then falls ([current check](CURRENTCHECK.md)). Every result above with a tighter trip, the 20 mΩ board included, holds only once that trip is measured and set.
4. Get the TPN19008QM data sheet from Toshiba. If its pulsed rating is below about 385 A, a direct short at the board can break even a stock c1.
5. Choose a main fuse for the pack. We sized only the branches.

## How we know

1556 simulated shorts on a grid, 66 with one guess changed at a time, and 1440 random ones (180 shorts on 8 boards). Hand formulas agree within 10% for lead current, 12% for the phase pin at 0.5 µH, and 3% for the branch switch. For very short leads the transistor limits its own current, and the phase-pin formula reads too low a voltage.

Run from `independent/commercial`:

    bin/light python3 -B -m studies.short.sweep PART     (names in sweep.py)
    bin/light python3 -B -m studies.short.normal
    bin/light python3 -B -m studies.short.doubt
    bin/light python3 -B -m studies.short.draws SHARE    (0, 1, 2)
    bin/light python3 -B -m studies.short.branch
    python3 -B -m studies.short.report
    bin/light python3 -B -m unittest tests.test_short

Results are in `studies/short/*.json`. Data sheets, pages and hashes are in `studies/short/sources.tsv`.

## What this does not show

- **That any c1 transistor survives.** Its peak was 385 A on the grid and 437 A in the random draws. We estimate 17 to 21 °C of heating for a shorted lead, scaled from another maker's part, and up to 38 °C in the draws. Its pulsed current and breakdown energy ratings are unread.
- **What the driver chip does when its own supply collapses.** A short right at the board empties the capacitors: in up to 15 of 36 cases the supply fell below 6 V for a moment. The chip switches off near 5.6 V. Our model does not include that.
- **Real boards.** Wire, capacitor and resistor inductance are guesses, and so are the random spreads. The random mixes cover the c1 only, not the x1 or Revision E.
- **What the chip really does past its limits.** The data sheet gives limits, not damage.
- **The power diode in normal running.** Its leakage, extra switching loss and heat are not worked out.
- **The amplifier pins on the ground side.** We assumed they stay at ground.
- **Repeated shorts,** or a short that comes and goes while the firmware restarts the drive.
- **How the branch switch and a shorted x1 act together.** We simulated them apart.
- **Fuse aging, arc time and energy let through after melting.** Melting times were read by eye from a printed average curve, about ±15%. Below 10 ms we extended it by hand.
- **Prices and stock** of the fuses, switches and contactor.
