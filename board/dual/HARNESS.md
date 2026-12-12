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
