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
