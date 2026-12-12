# Low-voltage fixture map

Viewed from the component side with the bulk capacitors toward the top.
Use the upper left of the board outline as zero. X increases to the
right and Y down. Coordinates are millimetres at pad centres. All 38
contacts are 1 mm round, exposed on the front and omitted from the
paste and placement files. Use coordinates where silk labels are absent.

Verify alignment and probe travel on an unpowered sample. Check fixture
clearance with both sockets populated. Use high impedance, low capacitance
measurement inputs. These points share local power ground. Keep the
isolated CAN return separate. No contact here is an injection port.
See [bring-up](BRINGUP.md) for stage limits and [trip checks](TRIP.md)
for threshold and settling assumptions.

| Pad | Net | X (mm) | Y (mm) |
|---|---|---:|---:|
| TP1 | `GND` | 2.400 | 48.000 |
| TP2 | `+12V` | 2.400 | 52.500 |
| TP3 | `+5V` | 2.400 | 61.350 |
| TP4 | `+3V3` | 2.400 | 64.700 |
| TP5 | `RAIL_OK` | 35.000 | 43.000 |
| TP6 | `RUN` | 30.000 | 74.000 |
| TP7 | `WDT_OK` | 119.000 | 84.000 |
| TP8 | `SYS_OK` | 125.000 | 84.000 |
| TP9 | `GND` | 46.000 | 100.600 |
| TP10 | `M1_CURR_A` | 51.000 | 100.600 |
| TP11 | `M1_CURR_B` | 59.000 | 100.600 |
| TP12 | `M1_CURR_C` | 62.000 | 100.600 |
| TP13 | `M1_VBUS_SENSE` | 65.000 | 100.600 |
| TP14 | `M1_TEMP_FET` | 72.000 | 100.600 |
| TP15 | `M1_TEMP_MOTOR` | 76.000 | 100.600 |
| TP16 | `GND` | 152.000 | 100.600 |
| TP17 | `M2_CURR_A` | 157.000 | 100.600 |
| TP18 | `M2_CURR_B` | 165.000 | 100.600 |
| TP19 | `M2_CURR_C` | 168.000 | 100.600 |
| TP20 | `M2_VBUS_SENSE` | 171.000 | 100.600 |
| TP21 | `M2_TEMP_FET` | 178.000 | 100.600 |
| TP22 | `M2_TEMP_MOTOR` | 182.000 | 100.600 |
| TP23 | `GND` | 74.000 | 112.500 |
| TP24 | `M1_OV_TEST` | 79.000 | 112.500 |
| TP25 | `M1_HI_TEST` | 84.000 | 112.500 |
| TP26 | `M1_TRIP_MON` | 89.000 | 112.500 |
| TP27 | `M1_TRIP` | 94.000 | 112.500 |
| TP28 | `M1_nFAULT` | 99.000 | 112.500 |
| TP29 | `M1_EN` | 104.000 | 112.500 |
| TP30 | `M1_PWM_OK` | 109.000 | 112.500 |
| TP31 | `GND` | 180.000 | 112.500 |
| TP32 | `M2_OV_TEST` | 185.000 | 112.500 |
| TP33 | `M2_HI_TEST` | 190.000 | 112.500 |
| TP34 | `M2_TRIP_MON` | 195.000 | 112.500 |
| TP35 | `M2_TRIP` | 200.000 | 112.500 |
| TP36 | `M2_nFAULT` | 205.000 | 112.500 |
| TP37 | `M2_EN` | 210.000 | 112.500 |
| TP38 | `M2_PWM_OK` | 215.000 | 112.500 |
