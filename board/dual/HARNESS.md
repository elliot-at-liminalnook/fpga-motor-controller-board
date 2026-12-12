# Dual Rev A harness

**Pins 1 and 5 on the two CAN headers have changed places.** Label
both ends DUAL A. Do not use cables made for the single-channel or
earlier dual board. Confirm cavity numbers from the mating face drawing
and pad 1 marks, then check continuity before energizing either side.
Keep all five cable conductors isolated from battery ground.

| Pin | Both CAN headers | Connection |
|---:|---|---|
| 1 | RUN_F_IN | Open or ground to stop. Drive from pin 5 for run. |
| 2 | GND_F | Cable return and the only pin adjacent to stop |
| 3 | CANH | Twisted pair with pin 4 |
| 4 | CANL | Twisted pair with pin 3 |
| 5 | +5V_F | Current-limited, isolated 5 V |
| MP | GND_F | Mounting pads |

Use a straight-through cable. Confirm each pin reaches only the matching
number at the far end before plugging in. Reject swaps, shorts, intermittent
continuity and reversed ends. A wrong cable can energize stop from 5 V.
A short from CANL to power can interrupt communication. Fit termination
only at the two ends. Check the safety function with each plug removed
and with just the 5 V wire open. Follow [bring-up](BRINGUP.md).

For run, require at least 98% of the local isolated supply at every
pin 1 under full cable load. With 4.5 V at pin 5 that allows 90 mV
of drop. At 5.5 V allow about 0.73 mA of drive per board in addition
to the rail loads. Qualification must cover contact and ground drops,
noise and temperature. Confirm actual 5 V supply limiting under a cable
short. Isolate a failed branch. The onboard TVS cannot clear a sustained
overvoltage. A broken 5 V feed can take milliseconds to stop the bridge.
A wire stuck high while running requires independent system protection.
A single wire cannot establish redundant emergency stopping.

The [circuit check](check.py) rejects the former pinout and missing
local stop bias. [SPICE tests](../../sim/18_can/README.md) cover cable
removal, lost power and leakage. Compare loaded thresholds on hardware
before operation. See [TI input thresholds](https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf)
p7 and [onsemi clamp leakage](https://www.onsemi.com/pdf/datasheet/bas16lt1-d.pdf)
p2. The 1% resistor error budget includes temperature. Procurement must
meet that budget across service conditions.

[Battery, fuse and precharge](BATTERY.md) and [braking branches](BRAKING.md)
are required parts of the system harness.

## Each motor's differential encoder

Reference for layout and tests is **RLS RM36IC, 13B resolution**, 5 V
RS422 with A, B and Z. The candidate order string RM36IC0013B10F2B00
uses 1 m flying leads. Confirm the combination, actuator, alignment,
clearances, stock and installed speed with RLS before purchase. See
[RLS RM36D01 issue 05](https://cdn.rls.si/documents/datasheets/RM36D01_05EN_datasheet.pdf)
pp2, 4, 8. Wire colours apply to the Ix column. Check continuity, lead
markings and polarity before plugging into either motor port.

| GH pin | Function | Reference wire |
|---:|---|---|
| 1 | Switched 5 V | Red |
| 2 | Encoder ground | Blue |
| 3, 4 | A+, A− | Grey, pink |
| 5, 6 | B+, B− | Green, yellow |
| 7, 8 | Z+, Z− | White, brown |
| 9 | Temperature return | Separate motor lead |
| 10 | Temperature sensor | Separate motor lead |

**Pins 9 and 10 changed places** to keep the temperature input away
from Z−. Do not bridge them. With the cable disconnected check pin 9
to ground and 3.3 V on pin 10. Connect a known resistance at the far
end, repeat with Z toggling and verify the reported temperature.
A Z− to ground short can still corrupt the index. Follow the RLS
shield diagram and check for unintended ground paths.

Use 120 Ω twisted pairs. All six terminations are fitted (120 Ω in
series with 10 nF). The build supports differential encoders only.
A clockwise magnet rotation makes B lead A. Confirm software direction
and rotor offset with both bridges disabled. Expect 8,192 counts per
turn, 2,048 pulses on A, and one index per turn. Do not
infer permission to operate at the sensor's 30,000 rpm limit.

At the specified 35 mA maximum, the hot switch and resistor together
drop about 15 mV. From a 4.89 V source even a 1 Ω cable loop then
leaves 4.84 V, above 4.75 V. Verify supply and actual drive current
including cable termination at speed and during module startup. Measure
both ends, including the 5.25 V upper limit and supply noise. A 610 mA
current limit is a fault condition. Do not size a load to it.

**Separate sensor and phase wiring physically** including through
moving joints. Provide strain relief, keyed housings and independent
insulation. A phase or bus short to these inputs can damage both
channels through shared supplies. No release for a mixed route. A
[100 V blocking diode](https://www.onsemi.com/pdf/datasheet/mbr1h100sf-d.pdf)
would consume more than the available voltage margin at some loads and
leave the input TVS exposed. A [THVD2450](https://www.ti.com/lit/ds/symlink/thvd2450.pdf)
per pair has ±70 V fault protection, below the 71.2 V breakdown corner
used in the bus study. Neither option protects all ten pins. Qualification
of the wiring and independent system shutdown remains a release hold.
