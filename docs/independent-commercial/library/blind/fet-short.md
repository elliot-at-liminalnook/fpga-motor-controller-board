# Blind repeat: how fast a shorted half bridge dies, and how fast its driver reacts

Written from outside sources and hand calculation only. No project page was opened.
Everything about silicon destruction time below is an **estimate**. Nothing here was measured by us.

## Answer

| Question | Best value | Likely range | Confidence |
|---|---|---|---|
| Destruction, short fed by capacitors close to the bridge, about 38 V, one 5x6 mm 60 V silicon MOSFET per switch | **8 us** | 3 to 30 us | low to medium |
| Destruction, short limited by about 50 mohm of battery and cable, no large capacitor nearby | **a few ms** | 1 to 10 ms | low |
| Protection: fault to MOSFET off, common driver at its 4 us setting | **5 us** | 3 to 8 us | medium |
| Same, across all filter settings offered | - | about 1.5 to 10 us | medium |

**Takeaway.** The default protection and the destruction time are the same size.
The driver probably wins, but these numbers do not prove it.
Treat driver protection as likely to save the MOSFETs, not as certain to.

No published destruction time for a 40 to 100 V *silicon* MOSFET in this fault was found.
About ten web searches (short-circuit withstand, shoot-through, 40/48/60/80/100 V, trench, motor drive,
Infineon, Nexperia, ST, Toshiba, TI) returned almost only 650 V and 1200 V parts.
This is a limit of the search, not proof that no such paper exists.

## Terms

- **Half bridge:** two switches in series across the supply, with the motor wire between them.
- **Shoot-through:** both switches on together, so the supply is shorted through them.
- **Saturation:** above some current the MOSFET stops acting as a small resistor. It limits the current and takes the supply voltage itself.
- **Deglitch time:** how long a driver waits before it believes a fault is real.
- **VDS monitor:** a driver circuit that watches the voltage across a switch that should be fully on.

## Findings

**1. The nearest direct measurement is 9 to 22 us, but on gallium nitride parts.**
At 60 V, groups of eight parts were tested to failure. EPC2203 (80 V) failed at a mean of 20 us with a 5 V gate and 13.1 us with 6 V.
EPC2051 (100 V) failed at 21.9 us and 9.33 us. The earliest failure in the table is 9.08 us.
The maker's calculated heating follows the square root of time.
- Source: Bodo's Power Systems, September 2020, p. 24, Table 2 and Figure 3, [EPC article](https://epc-co.com/epc/Portals/0/epc/documents/articles/BP-testing-GaN-to-failure-under-extreme-voltage.pdf).
- Type: measured by the maker. Confidence: high for those parts, low as a stand-in for silicon.
- Why it does not transfer directly: the calculated temperature rise at failure was 850 to 1050 C, and silicon fails far cooler (finding 2).

**2. Silicon MOSFETs fail at roughly 380 C, within 300 to 500 C.**
- NXP gives about 380 C for single avalanche failure: [AN10273 rev 02](https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/other/5352/1/AN10273.pdf), section 2.
- A 2024 review gives about 300 to 500 C, higher for lower-voltage classes, and says thermal failure is also often seen in short circuits: [Tambone et al., IEEE TED 71(6)](https://ris.utwente.nl/ws/portalfiles/portal/450661911/Ruggedness_of_Silicon_Power_MOSFETsPart_I_Cell_Structure_Design_Related_Failure_A_Review.pdf), section II-A.
- The same review reports that past a critical energy a device can fail even after a correct turn-off. So switching off just before the limit may still be too late.
- Type: maker's statement and review. Confidence: medium. The 380 C figure is for avalanche, not shoot-through.

**3. Common gate drivers wait about 4 us before acting.**

| Driver | VDS deglitch time | Source |
|---|---|---|
| TI DRV8323 | 2, 4, 6 or 8 us typical; 4 us default and fixed on hardware-set parts | [SLVSDJ3D](https://www.ti.com/lit/ds/symlink/drv8323r.pdf), section 7.5, section 8.3.6.3, OCP_DEG register field |
| TI DRV8353 | 1, 2, 4 or 8 us; 4 us default | [SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf), electrical table, OCP_DEG field |
| ST STDRIVE101 | 2.75 min, 4.4 typical, 6.45 max, plus 200 ns delay | [DS13472 rev 2](https://www.st.com/resource/en/datasheet/stdrive101.pdf), p. 8, Figure 6 |

- Type: maker's specification. Confidence: high. TI prints no minimum or maximum for this time, so ST's spread is the best guide to tolerance.

**4. The turn-off after a fault is deliberately slower.**
The DRV8323 lowers its gate current after a VDS fault to limit the voltage spike.
Its datasheet does not say to what value in the section read (8.3.6.3.1). TI gives the same reason in [SLVAF66](https://www.ti.com/lit/an/slvaf66/slvaf66.pdf), section 6.1.1.
- Type: maker's specification. Confidence: high that it happens, low on how long it takes.

**5. The protection can be configured away.**
On SPI versions of the DRV8323 the fault can be set to report only or to disabled. On hardware-set versions one pin setting disables it.
Both versions retry by default (4 ms on hardware-set parts), so a lasting short is hit again and again.
- Source: SLVSDJ3D, section 8.3.6.3. Confidence: high.

**6. MOSFET data used in the calculation.**
CSD18540Q5B: 60 V, 1.8 mohm typical at a 10 V gate, 41 nC gate charge, 400 A pulsed limit, 320 mJ single avalanche at 80 A and 0.1 mH.
- Source: [SLPS488B](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf), pp. 1, 3, and Figures 1, 3 and 10. Type: maker's specification; curve values were read by eye.

## Hand calculation: destruction

**Step 1, current.** Figure 3 shows about 100 A at 3.3 V on the gate and 200 A at 3.87 V, a slope near 175 A/V.
Extended to 10 V: 200 A + 6.1 V x 175 A/V = about 1270 A. The curve stops at 200 A, so this is a long extrapolation. I use 1000 A.
With an assumed 15 nH loop, current rises at 38 V / 15 nH = 2.5 A/ns, so it takes about 0.4 us to get there.

**Step 2, power.** 1000 A x 38 V = 38 kW. If one switch saturates first it takes nearly all of it. If they share equally, each takes 19 kW.

**Step 3, heating.** For short pulses the rise is about P x z x sqrt(t). The datasheet gives three different values of z:
- Thermal curve, Figure 1: 0.0063 x 0.8 C/W at 10 us = 0.0050 C/W, so z = 0.0050 / 3.16 = 0.0016 C/W per root-us.
- Safe operating area, Figure 10: about 250 A at 60 V for 10 us is 15 kW. For a 150 C rise, z = 150 / (15000 x 3.16) = 0.0032.
- Avalanche rating: 80 A into an assumed 72 V is 5.8 kW falling to zero in 0.1 mH x 80 A / 72 V = 111 us.
  The peak rise of such a pulse is 0.47 x P x z x sqrt(t). For 150 C, z = 150 / (0.47 x 5800 x 10.5) = 0.0052.

I use 0.004, between the last two. The first is the most optimistic and is likely unreliable at its left edge.

**Step 4, time.** From 60 C to 380 C is a 320 C rise, and t = (rise / (P x z))^2.

| Case | Calculation | Time |
|---|---|---|
| One switch takes all | (320 / (38000 x 0.004))^2 | 4.4 us |
| Equal sharing | (320 / (19000 x 0.004))^2 | 18 us |
| Harsh: 48 kW, z 0.005, 240 C rise | (240 / (48000 x 0.005))^2 | 1.0 us |
| Kind: 19 kW, z 0.003, 440 C rise | (440 / (19000 x 0.003))^2 | 60 us |

The best value of 8 us is about the geometric middle of the first two rows.
Time depends on the *square* of power, so a factor of two in current moves it by four.

**Step 5, is there enough energy?** The first two rows need about 170 mJ in one switch, or 340 mJ in each of two.
A 500 uF capacitor at 38 V holds 0.5 x 500 uF x 38^2 = 361 mJ. A 100 uF capacitor holds 72 mJ.
So a small local capacitor may empty before it kills anything, and the battery then sets the pace.

**Step 6, battery-limited case.** 38 V / 50 mohm (assumed) = 760 A at most, below saturation.
Each switch then stays a resistor: 760^2 x 1.8 mohm = 1.0 kW. A 320 C rise needs a normalised thermal impedance of 320 / (1040 x 0.8) = 0.38.
Figure 1 reaches that at about 5 ms. Resistance rises as it heats, so the real time is shorter.
This ignores bond, clip and copper damage, although 760 A is above the part's 400 A pulsed limit.

## Hand calculation: protection

- Wait: 4 us typical. ST's limits suggest roughly 2.75 to 6.45 us.
- Internal delay: 0.2 us for ST. The DRV8323 lists 0.15 us for input to gate, which is only a guide here.
- Gate discharge: 41 nC at an assumed 50 to 100 mA takes 0.4 to 0.8 us.

Total: 4 + 0.2 + 0.6 = about 5 us. With ST's limits: 3.4 to 7.5 us. At the DRV8323's 8 us setting: about 9 us.
At 50 mA the discharge matters little. If the reduced current were 10 mA it would add 4 us, and the answer would change.

The clock starts when the voltage across a switch passes the trip level, not when the fault begins.
At a 1 V trip level and 1.8 mohm that needs about 560 A, reached in roughly 0.2 us in the hard case.

## What would change this answer

- **Larger or paralleled MOSFETs** raise both the current limit and the heated area. The effect on time was not worked out.
- **A lower gate voltage** lowers saturation current. EPC's data shows the effect: 9.3 us became 21.9 us going from 6 V to 5 V.
- **A switch that has already failed short** cannot be turned off. Only its partner can clear the fault.
- **A failed driver** cannot protect anything. A separate supply cut works in milliseconds or slower unless designed otherwise, so it limits fire and further damage. It does not save the MOSFETs in the hard case.

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** how long does the chosen MOSFET pair survive a hard short, and when does the driver turn it off?
- **Why it matters:** the two estimates overlap, so paper cannot settle it.
- **Method:** a remote, enclosed single-pulse test on a sacrificial half bridge, fed by a capacitor bank with no battery. Lengthen the pulse in small steps and record current, both switch voltages and gate voltage. Then repeat with the driver protecting itself.
- **Expected by hand:** failure near 8 us (3 to 30 us). Driver off near 5 us.
- **Would change our minds:** any failure below 6 us, or a driver turn-off later than half the shortest failure time.
- **Load:** hardware. A light circuit simulation of current sharing could come first, but it would not give a trustworthy failure time.
- **Priority:** medium. High if any safety argument relies on the driver saving the MOSFETs.

## Limits of this page

- The project file this affects is unknown to me, because this was a blind repeat. The coordinator should compare it.
- Loop inductance, battery resistance, avalanche voltage, reduced gate current and start temperature are assumptions, not sourced values.
- A paper reporting thermal runaway starting at 340 to 520 C in a silicon trench MOSFET (DOI 10.1109/TED.2011.2160867) appeared in search results. Its page refused access, so it is **unverified** and not used.
- The datasheet folder was listed once to save files, so file names there were seen. The CSD19532Q5B sheet already in it was read but not used in the numbers.
