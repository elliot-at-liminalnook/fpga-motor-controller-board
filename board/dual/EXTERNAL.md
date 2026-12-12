# External parts for engineering review

**Hold all purchases.** These parts go outside the assembled PCB.
There is enough uncertainty in the installation to change the selection.
Prices are USD screens read December 12, 2026. They exclude tax,
shipping, wire, fuses, interlocks, contactors, battery protection, the
thermal plate, fan or cooling loop, harness, encoder and mechanical brake.

| Function | Candidate | Total count | Indexed unit price | Availability at index time |
|---|---|---:|---:|---|
| Precharge R1 | [TE300B4R7J](https://www.te.com/en/product-1879448-9.html) | 1 | [$83.05](https://www.digikey.com/en/products/detail/te-connectivity-passive-product/TE300B4R7J/2367486) | 4 |
| Brake bank option A | [TE1000B1R8J](https://www.te.com/en/product-1879453-4.html) | 4 | [$122.24](https://www.digikey.com/en/products/detail/te-connectivity-passive-product/TE1000B1R8J/2367682) | DigiKey 0, [Mouser](https://www.mouser.com/ProductDetail/TE-Connectivity-Holsworthy/TE1000B1R8J?qs=iJVBkmKXgrlfIoOBhJZabw%3D%3D) 4 in an older index |
| Brake bank option B | [TE750B2R7J](https://www.te.com/en/product-1879452-6.html) | 6 | [$83.11](https://www.mouser.com/ProductDetail/TE-Connectivity-Holsworthy/TE750B2R7J?qs=Im7Ui%252B8riBUerufzOKmaqw%3D%3D) | Non-stocked, 26 weeks estimated |

Option A and R1 together add $572.01. Option B and R1 add $581.71.
The first uses two 1.8 Ω elements in parallel per branch. The second
uses three 2.7 Ω elements in parallel per branch. Each forms 0.9 Ω
nominal. Keep the two branches independent. A reduces the count.
B has more aggregate thermal capacity by rated watts and less change
in resistance when one element opens. Both require bulky, guarded,
ventilated mounting away from wiring and touch surfaces. See
[BRAKING.md](BRAKING.md) and [BATTERY.md](BATTERY.md) for protection
and remaining mechanical work.

The [TE sheet](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=9-1773453-2&DocType=Data+Sheet&PartCntxt=1879452-6)
lists 3 times rated power for 5 seconds on page 1. The overload test
on page 4 uses a voltage multiple. Use the lower power interpretation
for screening and obtain written confirmation, pulse and repetition
limits, inductance, temperature derating and mounting data. Do not
infer suitability for repetitive PWM or continuous driven loads.

At 64.4 V and −5% resistance at room temperature, option A dissipates
2.43 kW per element versus 3.00 kW screening power. B dissipates
1.62 kW versus 2.25 kW. The 2.18 kW per branch driven-shaft case already
exceeds the continuous nameplate total of A. With either bank the
3.61 kW case exceeds continuous power. One failed switch can concentrate
the load or connect the bank indefinitely. R1 sees about 569 W and
57 J at 50.4 V for 100 ms into a short, below the 900 W screening
figure. An independent timeout, contact state checks and fuse
coordination are still required. A welded path can overheat R1.

Allowing another ±4% for a 100 °C element change at ±400 ppm/K
expands the ideal branch range to 0.821–0.983 Ω before leads,
aging or pulse drift. At 64.4 V the low extreme would draw 78.5 A.
That exceeds the current of the 76 A brake edge study. The higher
resistance reduces braking after a fault. These are release holds.
Measure the installed bank, including the loop to its terminals.

## Robot-level cost screen

The $572.01 is one deliberately oversized hardware comparison. It is
neither a minimum system price nor an approved selection. No measured
robot duty trace, braking event frequency, reflected inertia, cooling
surface or installed mass allowance is available. See [Revision B](../REV-B-BACKLOG.md)
for the measurements needed.

**Normal braking.** A 12 ms trial in [the branch study](BRAKING.md)
put 47.94 J into the earlier branch and 8.87 J into the other.
Repeating that energy every 10 seconds gives 4.79 and 0.89 W by
division. Once a second gives 47.94 and 8.87 W. Neither describes the
rest of the stop. At 56 V a conducting 0.90 Ω branch sees 3.48 kW
instantaneously. A pulse-rated bank should be compared by hot pulse
energy, peak current, inductance, repetition limit, cooling time and
measured enclosure temperature. Continuous lowering of a load and
a welded switch require separate duration limits and independent
isolation. Do not buy several kilowatts of continuous dissipation solely
because of an instantaneous peak. Do not substitute a low average-wattage
part solely because of the stop interval.

**Precharge.** A possible qualification sample is the
[Ohmite HS100 4R7 J](https://www.digikey.com/en/products/detail/ohmite/HS100-4R7-J/5307126).
The indexed listing showed 43 at $15.74 each in a December 12 search,
a potential $67.31 saving per board. The
[manufacturer HS data](https://www.ohmite.com/hs-aluminium-housed-resistors/)
calls for heatsink mounting and thermal compound. A matched value and
100 W label do not verify 569 W for a 100 ms fault. The published family
table as read online is inconsistent. Obtain a part-specific pulse
curve and validate mounting, temperature and fault isolation before
changing R1. In ordinary unloaded startup the 1.73 mF upper assumption
stores only 2.20 J at 50.4 V, with comparable heat in the resistance.
The fault screen demands roughly 26 times this energy.

**Four-controller example.** Four individual option A assemblies would
cost $2,288.04 at the quoted unit prices. Sharing just R1 would reduce
the resistor subtotal to $2,038.89 before extra switches, local protection,
cooling or wiring. Sharing all resistors would appear to save $1,716.03,
but that arithmetic assumes one assembly can absorb all stops and is
always connected. Four simultaneous repetitions of the 12 ms example
deliver 227.24 J. Current sharing depends on harness impedance and
threshold spread. Opening any branch can disconnect its only sink.
Retain local protection and independent dump switching on Rev A.

| Controllers connected together | Maximum assumed capacitance | Energy at 50.4 V | Initial unloaded 4.7 Ω time constant | Steady gap with 75 mA each |
|---:|---:|---:|---:|---:|
| 1 | 1.73 mF | 2.20 J | 8.13 ms | 0.353 V |
| 2 | 3.46 mF | 4.39 J | 16.26 ms | 0.705 V |
| 4 | 6.92 mF | 8.79 J | 32.52 ms | 1.410 V |

For constant current the gap tends to I × R. Two or four cannot reach
the [0.5 V closure criterion](BATTERY.md) under that assumption even
with unlimited time. Compare individually sequenced isolated branches
with a central active precharger. Account for inrush, welded contacts,
reverse feed and the need to keep controls powered during a fault.
Do not simply extend the 100 ms timeout or parallel brake outputs.
