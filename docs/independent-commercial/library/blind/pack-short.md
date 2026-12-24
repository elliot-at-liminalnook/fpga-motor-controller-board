# Blind repeat: short-circuit current of a 9-cell lithium pack

Written 2026-12-23 from outside sources and hand arithmetic only.
No project page was opened.
Every pack current below is an estimate.
I found no published short-circuit measurement of a 9-cell, 10 Ah high-power pack.

## Answer

| Question | Value |
|---|---|
| Best value, short at the end of the pack leads | **about 1.25 kA** |
| Likely range | **0.6 to 2.5 kA** |
| Credible extreme, very low resistance pouch pack | about 4 kA |
| Fuse breaking rating, pack not yet chosen | **at least 5 kA, at a DC voltage above 37.8 V** |
| Fuse breaking rating, cylindrical pack known to stay near 1.3 kA | 2 kA is the least I would accept |

Confidence in the range is medium.
Confidence in the best value is low to medium, because the cell type is not given and moves the answer by about four times.
Confidence that a 32 V fuse is wrong is high, because a full pack is 37.8 V.

These figures are for one pack.
Packs in parallel add their currents at a shared fault.

**Terms.**
Prospective current is what would flow if the fuse were a plain wire.
Breaking rating (also "interrupting rating") is the largest current a fuse can stop safely at a stated voltage.
AC resistance is measured with a 1 kHz signal and shows the first moments of a short.
DC resistance is measured over about a second, is higher, and shows the current after the first moments.

## Hand calculation

Current = 37.8 V / (9 x cell-group resistance + 3 mΩ).
37.8 V is 9 x 4.2 V.
The 3 mΩ for leads, connector and fault is my assumption, not a sourced value.

| Pack basis | One cell group | Nine groups | At the cells | With 3 mΩ |
|---|---|---|---|---|
| P50B, 2 in parallel (10 Ah), DC | 12.8 / 2 = 6.4 mΩ | 57.6 mΩ | 656 A | 624 A |
| P42A, 3 in parallel (12.6 Ah), DC | 16 / 3 = 5.33 mΩ | 48 mΩ | 788 A | 741 A |
| 10 Ah pouch pack at its maximum, AC | 25 / 6 = 4.17 mΩ | 37.5 mΩ | 1,008 A | 933 A |
| P42A, 3 in parallel, AC | 10 / 3 = 3.33 mΩ | 30 mΩ | 1,260 A | 1,145 A |
| P50B, 2 in parallel, AC | 6.5 / 2 = 3.25 mΩ | 29.25 mΩ | 1,292 A | 1,172 A |
| 6 Ah pouch cell scaled to 10 Ah, AC | 3 x 6/10 = 1.8 mΩ | 16.2 mΩ | 2,333 A | 1,969 A |
| Hobby 5.1 Ah pack scaled to 10 Ah | 1.4 x 5.1/10 = 0.71 mΩ | 6.4 mΩ | 5,900 A | 4,020 A |

The best value is the geometric mean of the four AC rows from 933 to 1,969 A, which is about 1,250 A.
The last row sets the extreme only.
Scaling resistance as 1/capacity assumes the same cell construction.

The 10 Ah pouch pack's 25 mΩ is a maximum, so its real current is probably higher than 1,008 A.
A warm pack has lower resistance, which also raises the current.

## Findings

**1. High-power cylindrical cells give roughly 0.6 to 1.3 kA.**
The P42A lists 10 mΩ AC (1 kHz) and 16 mΩ DC (10 A, 1 s), at 4.2 Ah typical.
The P50B lists 6.5 mΩ AC (30% charge) and 12.8 mΩ DC (50% charge), at 5.0 Ah typical.
Type: maker's specification for resistance, estimate for current.
Confidence: high for resistance, medium for current.
Sources: [P42A sheet](https://www.rcscomponents.kiev.ua/datasheets/INR21700P42A-V4-80092.pdf), page 1; [P50B sheet](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf), page 1.

**2. Pouch packs can go well above 1 kA.**
One 6-cell, 10 Ah pack lists at most 25 mΩ for the whole pack at 1 kHz, and a 600 A burst for up to 10 s.
One 6 Ah pouch cell lists 3 mΩ typical at 1 kHz.
Type: vendor claim.
Confidence: medium for resistance, low for the burst rating.
Sources: [10 Ah pack sheet](https://uavgarage.com/wp-content/uploads/2025/10/6S-10Ah-LiPo-Battery-Data-Sheet-Datasheet.pdf), items 4.3 and 4.10; [6 Ah cell sheet](https://cdn.shopify.com/s/files/1/0609/0811/0079/files/MaxAmps_6000_1S_LiPo_Data_Sheet.pdf), page 1.

**3. One hobby report suggests an even lower resistance.**
A new 5.1 Ah, 6-cell pack is reported with 1.4 mΩ in its highest cell, at room temperature.
Type: user report.
Confidence: low, because it is one pack and the page does not name the instrument or say whether the reading is AC or DC.
Source: [LiPo resistance page](https://www.rchelicopterfun.com/lipo-internal-resistance.html).

**4. A measured short agrees with the simple resistance method.**
A 4.6 Ah pouch cell peaked at 232 A, about 50C, through about 6.7 mΩ outside the cell and 4.1 mΩ of tab connection.
(50C means 50 times the capacity in amps.)
Taking 4.2 V, total resistance is 4.2 / 232 = 18.1 mΩ, leaving about 7.3 mΩ in the cell.
Scaled to 10 Ah that is 3.4 mΩ, or 30 mΩ for nine, which gives 1.26 kA at the cells.
These were energy cells, not high-power cells, so a high-power pack should give more.
Data was logged ten times a second, so a shorter, higher peak could have been missed.
Type: measured for the 232 A; my estimate for the rest.
Confidence: high for the measurement, medium as a check on the method.
Source: [external short paper, 2022](https://par.nsf.gov/servlets/purl/10412353), Section II and Table II.

**5. The cell itself can deliver far more than its connections allow.**
Tiny single-layer cells held at 0 V peaked near 9 to 10 A, from 17 to 60 mAh of capacity.
That is about 150C for the largest and 9.9 / 0.017 = 580C for the high-power type.
At 10 Ah those ratios would be 1.5 kA and 5.8 kA.
Real 10 Ah cells have more tab and foil resistance, so this is a ceiling, not a forecast.
Type: measured; the scaling is an estimate.
Confidence: medium. The page was read through an automated summary, not line by line.
Source: [quasi-isothermal short tests, Part I, 2018](https://iopscience.iop.org/article/10.1149/2.0451814jes).

**6. A marine rule of thumb gives a lower number and should not set the limit here.**
A fuse vendor says the 2025 marine wiring standard allows 5 kA per 100 Ah when lithium short-circuit current is unknown.
That is only 500 A for 10 Ah.
It is lower than every row in the table above.
Type: vendor claim about a standard I did not read.
Confidence: low.
Source: [fuse comparison article](https://viox.com/class-t-vs-anl-vs-mrbf-fuse-lithium-battery/).

## What the fuse needs

The rule is that the breaking rating must meet or exceed the circuit's largest fault current, at rated voltage.
Source: [Littelfuse fuse guide](https://info.littelfuse.com/hubfs/Fuseology%20Design%20Guide.pdf), "Maximum Fault Current" and "Interrupting Rating".
Confidence: high.

5 kA comes from the 4 kA extreme rounded up to the next common rating.
It is not an extra safety factor on 1.25 kA.
A measured pack resistance would justify a smaller number.

| Fuse family | DC breaking rating | Verdict for an unchosen pack | Evidence |
|---|---|---|---|
| Littelfuse Class T, JLLN | 20 kA; 160 V up to 60 A, 125 V from 70 A | Suitable | [Maker's sheet](https://www.qdatasheet.com/pdf-view/JLLS001.T-Littelfuse.pdf), Specifications |
| Blue Sea ANL | 6 kA at 80 V | Suitable on paper | Vendor article in finding 6; maker's page not opened |
| Blue Sea terminal fuse (MRBF) | 2 kA at 58 V; 5 kA only at 32 V | Covers the best value, not the range | [Dealer listing](https://www.fisheriessupply.com/blue-sea-systems-battery-terminal-fuses/5175) |
| Littelfuse MEGA 70 V | 2.5 kA at 70 V | Just covers the range, not the extreme | Search excerpt only: unverified |
| Littelfuse BF1 58 V | 1 kA at 58 V | Too low | Search excerpt only: unverified |
| Any fuse rated 32 V DC | Not valid at 37.8 V | Reject | Voltage arithmetic |

A rating at 32 V must not be used at 37.8 V, and values between listed voltages should not be guessed.
Motor braking can lift the bus above 37.8 V, so the voltage rating needs room for that too.
This page covers breaking rating only, not the fuse's current rating or its speed.

## What would change the answer

- A chosen pack with a stated short-circuit current, or a measured DC and 1 kHz resistance.
- Two or more packs in parallel.
- A fuse mounted directly on the cells, where the 3 mΩ no longer helps.

**Experiment card.** This is a proposal. It approves no bench test: hardware work needs the owner's decision first.
Question: what is the chosen pack's resistance in the first milliseconds?
Why it matters: it decides between a 2 kA and a 5 kA or larger fuse.
Method: a qualified lab applies a brief, current-limited load step to a fused pack and records voltage at the terminals; no short is made.
Expected by hand: 27 mΩ (30 mΩ less the assumed 3 mΩ), so a 50 A step drops about 1.4 V.
Would change our minds: below about 12 mΩ, which means more than 2.5 kA with leads.
Load: hardware.
Priority: high once a pack is chosen, and not needed if a 20 kA fuse fits.

## Searches and sources that failed

Generic searches covered external shorts of 18650, 21700 and pouch cells, 6-cell pack shorts, high-rate pouch sheets and fuse ratings.
None returned a measured peak for a complete high-power pack.
A European study of shorted 10 Ah pouch cells appeared in search excerpts with a first-stage current near 274C.
That would be about 2.7 kA for a 10 Ah cell, but its [record](https://publications.jrc.ec.europa.eu/repository/handle/JRC105863) was offline, so it is unverified and was not used in the range.
The Littelfuse pages and distributor copies for BF1 and MEGA 70 V refused access, timed out or had expired certificates.
The [DC short-circuit standard](https://law.resource.org/pub/us/cfr/ibr/inc/iec/iec.61660-1.1997.pdf) opened, but I could not extract its battery equations, so none are quoted.
