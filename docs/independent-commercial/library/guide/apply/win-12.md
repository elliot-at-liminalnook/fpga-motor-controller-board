# Win 12: correct the motor temperature setting

**Status: ready after a named decision.** The owner must accept 15800 on the list as a hand sum, before a resistor test has proved it (section 5). The edits apply as written below. No test has been run.

**Set `servo.motor_thermistor_ohm` to 15800 on every joint with the M8325s motor. Without it the drive reads a real 110 °C as about 95 °C, and our 110 °C stop acts near a real 127 °C.**

*Proposal, 2026-12-23. No existing file was changed and nothing was run. All temperatures are hand sums on published constants, not measurements.*

**Three things the ranking table does not say:**

- **Editing `topics/PACKAGE.md` alone would break a test.** `test_package.py` demands that the page and `settings.csv` list the same settings. The change starts in `studies/package/spec.py`.
- **Our simulation cannot show this error.** Its fake sensor is built from the drive's own setting and the drive's own constant, so the two always agree.
- **The fix also makes the drive cut current earlier.** The cut then starts at a real 86 to 87 °C, not 90. Today it starts near 104.

## 1. Why

The motor's sensor is an NTC, a resistor whose value falls as it warms. A constant called B says how fast.

| Item | Value | Source, opened for this page |
|---|---|---|
| Sensor in the M8325s | "NTC 10k 3435": 10 kΩ, B = 3435 | [Maker's motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s table. Maker's specification |
| B inside moteus | 4050, fixed | `vendor/moteus/fw/thermistor.h`, `MakeTable`, at `dfd74db`; the same on [today's main branch](https://raw.githubusercontent.com/mjbots/moteus/main/fw/thermistor.h). Code reading |
| What we can set | Only the resistance at 25 °C, delivered as 10000 | `bldc_servo_structs.h:570`; `configuration.md:377` |

**The sum, at a real 110 °C (383.15 K):**

1. 1/298.15 − 1/383.15 = 0.000744 per kelvin.
2. The sensor is 10,000 Ω × e^(−3435 × 0.000744) = **776 Ω**.
3. The setting that makes B = 4050 give 110 °C at 776 Ω is 776 × e^(4050 × 0.000744) = **about 15,800 Ω**.

moteus reads through a 32-step table, which adds up to about 1 °C. Worked through that table:

| Real sensor temperature | Reads today | Reads with 15800 |
|---:|---:|---:|
| 25 °C | 25 | **35** |
| 90 °C | 79 | 93 |
| 110 °C | **95** | **111** |

| Event, as set in PACKAGE | Real temperature today | With 15800 |
|---|---:|---:|
| Current starts to fall (reading 90) | about 104 °C | about 86.5 °C |
| Drive stops the motor (reading 110) | about 127 °C | about 109 °C |

*Confidence:* high on the two constants, medium on the degrees. The sensor's tolerance is not published on that page.

## 2. What to edit

Paths starting `studies/`, `tests/`, `adapters/`, `joint/` or `vendor/` are under `independent/commercial/`. Line numbers are those of 2026-12-23, before any edit. Edit 2a adds a line, so 2b and 2c then sit one line lower. [Win 10](win-10.md) and [win 3](win-03.md) also change `spec.py` and `PACKAGE.md`, at other lines. Search for the old text, not the number. Do the edits in this order, after the test in section 3.

**2a. `studies/package/spec.py`, after line 54.** Old text, the end of line 54, stays:

```text
'our winding limit; starts cutting 20 C earlier', S + '572')})
```

New line 55, before `return d`:

```python
        if J['motor'] == 'M8325s': d['servo.motor_thermistor_ohm'] = (15800, 'corrects this motor only. Its sensor is 10 kOhm with constant 3435 and moteus assumes 4050. Right near 110 C; reads 35 C at a real 25 C. Never also change the constant in firmware', S + '570')
```

**2b. `studies/package/spec.py:60`.** This records that the stored runs did not use the setting.

- Old: `RAN = {'drv8323_conf.vds_lvl_mv': 'not modelled',`
- New: `RAN = {'drv8323_conf.vds_lvl_mv': 'not modelled', 'servo.motor_thermistor_ohm': 'not modelled',`

**2c. `studies/package/spec.py:78`.** This keeps the setting out of the bench, so stored runs can be repeated.

- Old: `'servo.motor_fault_temperature', 'servo.max_regen_power_W',`
- New: `'servo.motor_fault_temperature', 'servo.motor_thermistor_ohm', 'servo.max_regen_power_W',`

**2d. `studies/package/settings.csv` and `spec.json`.** Do not edit by hand. Regenerate both with the command in `spec.py:3`. From this win, expect one new last row in `settings.csv` and the same entry at the end of `spec.json`. If win 3 or win 10 is applied first, regenerate after each, so each change can be checked alone. The new row:

```text
servo.motor_thermistor_ohm,15800,not set,not set,not modelled,not modelled,corrects this motor only. Its sensor is 10 kOhm with constant 3435 and moteus assumes 4050. Right near 110 C; reads 35 C at a real 25 C. Never also change the constant in firmware,vendor/moteus/fw/bldc_servo_structs.h:570
```

**2e. `docs/independent-commercial/topics/PACKAGE.md:153`.** Old text:

```text
Our winding limit; starts cutting 20 C earlier
```

New text:

```text
Our winding limit; starts cutting 20 C earlier. On the M8325s it is only right with the next row
```

**2f. `PACKAGE.md`, new row directly after line 153.** The test needs `15800` without a comma, and exactly `open` in the other two cells.

```text
| `servo.motor_thermistor_ohm` | 15800 | open | open | **M8325s only.** Its sensor has constant 3435; moteus assumes 4050. Without this, by hand, a real 110 °C reads about 95 °C and the stop acts near 127 °C. With it a real 25 °C reads about 35 °C, which is harmless | structs.h:570; thermistor.h; [heat report](../library/heat/REPORT.md) |
```

**2g. `PACKAGE.md`, new paragraph after the one that begins** "`structs.h` is `vendor/moteus/fw/bldc_servo_structs.h`" (line 155 today):

```text
**Prove the motor sensor before trusting it.** Set all three motor temperature rows, save them with `conf write`, switch the drive off and on, and read them back. Unsaved values are lost at the next restart, and our stop restarts drives. Then, with no motor connected, switch off, put a 750 Ω resistor (1%) on the TEMP pads, switch on and read register 0x00a. By hand it should show about 112 °C. About 96 means the 15800 is missing. Exactly 0 means that sensing is off. Open pads should show about -40 °C. **A broken sensor wire therefore looks cold, and the drive never cuts.** So the robot's computer should refuse to start an M8325s joint that reads below +5 °C, and treat such a reading while running as a fault: rest pose, then brake. That check is not written yet. We could not confirm that the be8108 arm motor has a sensor. Without one, its two temperature settings protect nothing, and that joint needs its own limit on current and time.
```

*Why +5 and not the −10 of the [second check](../../heat/SECOND-3.md):* with sensing off, the drive reports exactly 0 (`bldc_servo.cc:999-1004`), and −10 would let that pass. With 15800, a healthy sensor at a real 5 °C reads about 17, by formula. A reading of 5 means a real −8 °C or so. The limit is for this motor and this setting only, indoors.

**2h. `docs/independent-commercial/library/course/lesson-12.md:93`.** Old text stays: "By our sum, a real 110 °C reads as about 95 °C." Add after it:

```text
 On this motor only, setting `servo.motor_thermistor_ohm` to 15800 should correct it near 110 °C, by hand sum. No drive has been tested.
```

**2i. `docs/independent-commercial/library/guide/FIELD-GUIDE.md:166`.** Old: `**Our status: missed.** A real 110 °C would read about 95 °C.` New: `**Our status: missed.** The time limit on high current is still missing. The sensor setting is corrected on paper; the resistor test is not done.` Delete the next sentence, "Set ... three resistors." The rule asks for a time limit, which this win does not add, so the status and the totals in line 3 stay.

**2j. `FIELD-GUIDE.md:49`.** Old: `Correct the motor temperature setting; it reads about 15 °C low`. New: `Prove the corrected motor temperature setting with resistors; uncorrected it reads about 15 °C low`.

### Checked for contradictions

I searched `docs/independent-commercial` and `independent/commercial`, without vendor and build folders, for the setting's name, 15800, 3435, 4050, "thermistor" and "110 °C".

| Place | Result |
|---|---|
| `library/heat/`, `library/specs/drive-firmware-changes.md:377`, `library/failures/part-01-REVIEW.md:74` | Agree with 15,800 |
| `library/pages/PACKAGE.md:85` | Proposes another wording for the same line. Use 2e and 2f instead, not both |
| `EASY-WINS.md:97` says 94 °C, other pages 95 | Both right: 94 by formula, 95 through the drive's table. No edit |
| `library/failures/NEWFAULTS.md:160`, `library/failures/part-01-REVIEW.md:74` | Refuse a sensor reading below −20 °C, not +5. That catches a broken wire but not sensing left off. Use +5 for the M8325s when that check is written |
| `library/guide/motors.md:25-26` | Dated audit that calls this missed. Leave as a record |
| `joint/image/settings.py` | Holds only our own additions, no motor temperature setting. No edit |
| `joint/predictions/first-heavy-joint.json` | Names the 3435 sensor in a parts note only. The locked prediction is untouched |
| `studies/package/inputs.json` | Its hashes do not cover `spec.py`, so no stored study is marked as out of date |
| `topics/THERMAL.md`, "thermistor" | Means the drive board's own sensor. No edit |
| `topics/GEARING.md:29`, `LEGRATIO.md:166`, `ROBOTPACK.md:171` | Use 110 °C as the copper limit in a calculation. No edit |
| `studies/robotpack`, `studies/recover`, `studies/stepping` | Pick named settings from `spec.py`, so the new one is not passed on. No edit |
| `topics/FIRSTJOINT.md` | Uses the mj5208 motor. **Do not copy 15800 there** |
| `joint/outside/data.py:34-35` | The M8325s virtual joint never switches motor sensing on. No edit; heat is outside that model |

## 3. The test to write first

**In words.** Take the resistance a 3435 sensor has at a real 110 °C. Put it through moteus's own table with the setting from our list. The reading must be within 2 °C of 110. If the list lacks the setting, use the delivered 10000.

It belongs in class `Settings` of `tests/test_package.py`. The sensor's constant must be written in the test, not taken from the drive.

```python
# NOT RUN. Sketch only.
def reading(ohm, r25, B):                         # vendor fw/thermistor.h, sensor on the high side
    T = lambda i: 1 / (1/298.15 + math.log(1e4 * (32/i - 1) / r25) / B) - 273.15
    adc = int(4096 * 1e4 / (ohm + 1e4)); i = max(1, min(30, adc * 32 // 4096))
    return T(i) + (T(i + 1) - T(i)) * (adc - 128 * i) / 128

def test_motor_sensor_reads_right_when_hot(self):
    src = (heat.FW / 'thermistor.h').read_text(); B = float(re.search(r'float B = ([\d.]+)f', src)[1])
    real = lambda c: 1e4 * math.exp(3435 * (1 / (c + 273.15) - 1/298.15))   # ODrive motor page: NTC 10k 3435
    r25 = spec.settings('heavy').get('servo.motor_thermistor_ohm', (10000,))[0]
    self.assertAlmostEqual(reading(real(110), 10000, B), 94.8, delta=.3)     # planted: as delivered
    self.assertAlmostEqual(reading(real(110), r25, B), 110, delta=2)
    self.assertNotIn('servo.motor_thermistor_ohm', spec.settings('arm'))     # another motor
```

**Expected by hand:**

1. 776 Ω gives a converter count of 4096 × 10,000 ÷ 10,776 = 3801. That is 0.695 of the way from table step 29 to step 30.
2. Before the edit the steps are 84.8 and 99.2 °C, so it reads 94.8. **The test fails, 15 °C off.**
3. After it they are 99.9 and 115.6 °C, so it reads 110.8. **The test passes.**

If the maker ever makes B a setting or changes it, this test fails too. That is wanted: 15800 would then be wrong.

**Then** run all of `tests/test_package.py`, not only the new test.

**Why the bench cannot replace this test.** `adapters/moteus/adapter.cc:126` and `:197` turn winding temperature into a sensor signal using 4050 and the configured resistance. Any setting therefore reads back perfectly. Giving the bench a separate 3435 sensor is a later job.

## 4. What could go wrong, and how to undo it

| Risk | What happens | Guard |
|---|---|---|
| Copied to another motor | A motor whose sensor does match 4050 reads about 17 to 20 °C too hot near 110 °C and cuts early. The reverse error is the unsafe one | The code tests for the M8325s; the page says so |
| Someone also changes B in firmware | Corrected twice: a real 110 °C reads about 131 °C, by formula | The setting's own reason text forbids it |
| Long holds lose current sooner | A bad-day hold needs 20.3 A, allowed up to about 98 °C real. By our model it settles near 19.5 A, above the 15.5 A the load needs. The [second check](../../heat/SECOND-3.md) gives 19.7 without the small reading offset | Do not raise the 110 limit to win it back. Narrowing the 20 °C band is a separate change |
| The stop now really acts | At the stop the drive gives no torque, so a loaded arm falls unless the brake closes | The brake path must work first |
| Broken sensor wire | Reads about −40 °C, so there is no protection and no warning. Today it would read about −46 | The start-up check in 2g |
| Setting not saved, or lost in a firmware update | After a restart the drive is back at 10000, or has sensing off and reports 0 | `conf write`, then the read-back in 2g. Sensing off also fails the +5 °C check; 10000 alone does not |
| Shorted sensor wire | Reads far above 110 °C, so the drive stops. Safe side | None needed |

**To undo:** remove the three edits in `spec.py`, regenerate the two files, and take out the page lines and the test. On a real drive, set the value back to 10000.

## 5. Owner's decision

**May we put 15800 on the settings list for M8325s joints now, marked "by hand", before a resistor test has proved it?** Recommended: yes. The delivered value is wrong by about 15 °C in the unsafe direction.

## 6. What stays unproven until hardware

- **That a real x1 reads as calculated.** The test needs a drive, a supply and a few resistors, but no motor:

| On the TEMP pads | Stands for a real | Reads today | Should read with 15800 |
|---:|---:|---:|---:|
| 10 kΩ | 25 °C | 25 | 35 |
| 1.3 kΩ | 89 °C | 78 | 92 to 93 |
| 820 Ω | 108 °C | 93 | 109 |
| 750 Ω | 111 to 112 °C | 96 | 112 |
| Open | broken wire | −46 | −40 |

  A miss of more than 3 °C would change our minds. A 1% resistor accounts for only about 0.4 °C.
- **That this motor's sensor follows 3435 up to 110 °C.** Compare it with a separate thermometer on a warm motor.
- **Where the sensor sits.** The maker's page does not say. At standstill another winding could be 4 to 18 °C hotter, by [our estimate](../../heat/similar.md). This change does not cure that.
- **That 110 °C is a safe limit.** The motor page lists no winding limit.
- **Short, heavy overloads.** Copper heats faster than a sensor can follow. Rule 16's time limit is still missing, and this setting does not replace it.

*"Reads today" in every table assumes that motor sensing is switched on, as our list says. The maker delivers it off, and it then reports 0.*

## Changed after attack

I opened every place named above, reopened the two outside sources, and repeated the sums by hand. Nothing was run.

**Held:** 776 Ω, 15,800 Ω, 94.8 and 110.8 °C, 127 °C, the 86.5 and 104 °C cut points, every row of the resistor table, and the expected failure and pass of the test. By reading, edits 2a to 2f satisfy the existing checks in `test_package.py`.

**Changed:**

1. **Start-up limit raised from −10 to +5 °C.** At −10 a drive with sensing switched off reports 0 and passes.
2. **The settings must be saved and read back.** Without `conf write` they vanish at a restart, and our stop restarts drives.
3. **A sensor that breaks while running is now covered.** The first version only checked at the start.
4. **Rule 16 stays "missed".** It asks for a time limit, and a corrected sensor is not one. The first version raised it to "partly".
5. **One missed place added:** the priority table in `FIELD-GUIDE.md:49` (edit 2j).
6. **Line numbers and clashes.** Edit 2a moves the lines of 2b and 2c. Wins 3 and 10 edit the same two files.
7. **The lesson no longer sounds proved.** It says "should" and "by hand sum".
8. **An arm motor without a sensor** needs its own current and time limit. The page now says so.

**Not settled:** whether the be8108 has a sensor, the tolerance of the drive's own 10 kΩ divider resistor, and whether any program will do the start-up check.
