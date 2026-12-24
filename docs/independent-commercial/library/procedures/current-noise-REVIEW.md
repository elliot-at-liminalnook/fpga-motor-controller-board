# Safety review: current-noise.md

2026-12-23. Written by reading only. Nothing was run or measured. It reviews [current-noise.md](current-noise.md) as saved at 17:22 that day.

## Answer first

**The setup is low in danger: no motor, 12 V, about 1 W, and 4 mJ stored. It is not ready to follow yet.** Four things must change:

1. The 50 °C stop cannot be seen while recording.
2. One forgotten button turns the safe switch-on into a hot plug, and the check does not catch it.
3. The program's last printed line gives withdrawn resistor advice, and the page does not warn about it.
4. A mirrored cable puts the drive's 5 V on the computer's ground.

One number would also make a reader throw away a good gain-5 recording. The drift test probably fails on typical parts, and the page does not say so.

## Must fix

### 1. Nobody can see the temperature or the smoke while it records

- **Problem:** step 8 closes `tview`. The recorder asks the drive only for mode, fault and voltage. So the "50 °C" stop condition has no reading behind it. The cardboard box also hides smoke.
- **What still protects:** the drive's own fault at 75 °C, and the supply's 0.1 A limit, which caps heat at 12 V × 0.1 A = 1.2 W.
- **Source:** `studies/firstjoint/record.py`, `Drive.stat` and `record`; `fw/bldc_servo_structs.h:542-545`. *Type:* code reading. *Confidence:* high.
- **Fix:** put a second temperature probe under the box, on insulation beside the drive, and read it by eye. Or have the recorder read the board temperature and stop at 50 °C (card 1). Use a non-burning bench surface. Leave a gap in the box to look through. **Never use the box with a battery.**

### 2. The "below 1 V" check passes with the supply still live

- **Problem:** the last row before power says "output and switch both off, meter below 1 V". The meter is on the lead, **after** the switch. With the switch open it reads about 0 V even if the supply's output was left on.
- **What follows:** the reader plugs in, then closes the switch at step 2. That is the hot plug the page warns about. The 0.1 A limit does not help, because the supply's own output capacitor delivers the first rush.
- **The same gap** follows an emergency stop. "Turn the output off" does not show that the supply's posts have fallen.
- **Source:** the page's own order; the maker's inrush warning, `docs/guides/electrical-setup.md:67-78`. *Type:* reasoning. *Confidence:* high for the gap. The size of a given supply's output capacitor is **unverified**.
- **Fix:** measure at the **supply's posts**, before the switch, and require below 1 V there every time before the switch is closed.

### 3. The program prints resistor advice that we have withdrawn

- **Problem:** after "change resistors", `noise.py` ends with a recipe: 10 Ω and two small diodes per phase, "on a spare board". The page sends the reader to that output and says nothing about this line.
- **Why it matters:** [Short](../../topics/SHORT.md) found that this recipe fails. With a shorted motor lead the phase pin went to −7.1 V, and the chip allows −5 V. Five of 36 simulated cases failed. *Type:* our simulation.
- **Source:** `noise.py`, `say`; [First joint](../../topics/FIRSTJOINT.md) already says not to follow the line. *Confidence:* high.
- **Fix:** copy that warning to step 9 and to the decision table: "Ignore the last line. Never change resistors on a c1." The program should be corrected too.

### 4. Nothing checks the 7-pin cable before it meets the computer

- **Problem:** on aux2, pin 1 is **5 V** and pin 7 is **ground**. Read from the wrong end, "pin 7" is pin 1 and "pin 5" is pin 3.
- **What follows:** the wire joined to the adapter's ground carries 5 V. The CAN cable already joins the two grounds, so this shorts the drive's 5 V supply through the USB cables. The drive, the adapter or a USB port may be damaged.
- **Source:** `docs/reference/encoders.md`, table "c1/r5/n1/x1 Pins (AUX2/ABS)". *Type:* maker's specification, then reasoning. *Confidence:* high for the pins. We found no source that fixes wire order or colour for loose-end cables.
- **Fix:** add a check with all power off, the cable in the drive and the adapter not joined. The meter must beep between the chosen ground wire and supply **minus**, and must not beep from the chosen signal wire to minus. Then, on the first power-up and still without the adapter, the ground wire must read 0 V and the insulated pin 1 wire about 5 V. Do not trust colours.

## Should fix

### 5. The 5 A fuse protects nothing on the bench supply

- The suggested supply gives at most 5 A, so a 5 A fuse is unlikely ever to open. The only real protection is a knob.
- **One failure:** the current knob is bumped or was never set. A fault can then take 12 V × 5 A = 60 W.
- **Fix:** fit a fuse of about 1 A for this test. By hand the drive needs only 0.08 A. Check the limit with the drive unplugged: set the supply to about 2 V, join its leads, and read 0.1 A. Part the leads before setting 12 V.

### 6. The 0.1 A limit is close to the normal current

- **By hand:** the maker's heat table gives 0.906 W for an idle, switching c1 at 12 V and 30 kHz. 0.906 ÷ 12 = **0.076 A**. That leaves 24%.
- **Risk:** a supply that touches its limit lets the voltage sag. The drive may restart, or the supply may add noise of its own.
- **Source:** `docs/mpat.html`, c1 table, `k0`. *Type:* maker's data. *Confidence:* medium; it may leave out some of the board's own supply.
- **Fix:** give the expected value, "about 0.08 A while switching, less before". Allow 0.2 A if the first reading is above 0.09 A. That still caps heat at 2.4 W.

### 7. The 15-minute warm-up warms the wrong state

- **Problem:** the board waits in mode 0, not switching. Recording then starts the switching, and the board warms again.
- **By hand:** 0.906 W × 11.3 K/W = **10 °C** above the air, with a time constant of 11.3 × 10.7 = 121 s. At worst the first run warms by about 0.08 °C/s × 20 s = 1.7 °C, or 8 mA per phase at 5 mA/°C.
- **Effect:** the first runs, all at gain 20, may drift. That bends the gain 40 to gain 20 comparison. The program's hint to wait 15 minutes would not help.
- **Fix:** let the board switch at 50% for 10 minutes before the first run, still with no motor. Say how, or add it to card 1.

### 8. A dead or altered board can look quiet

- First joint warns that three equally dead amplifiers, or resistors already changed, look like a very quiet c1. This page leaves that out.
- **Fix:** add it to "What this test does not show". "Fine" must mean "not ruled out", until the drive has read a known current.

### 9. "Fine as is" is worded too strongly

- The decision table says "No finger board on noise grounds". Further down, the page says a pass without a motor is "needed, not enough". The table should say the second.

### 10. The battery recording does not fit this page's switch-on order

- A battery has no output button, so closing the switch **is** a hot plug.
- The page links to the right rules but does not say that its own order no longer applies.
- **Fix:** say so in one line. The connector with a built-in resistor goes on last, with the switch already closed. No box.

### 11. The meter has nowhere to touch

- Once the power plug is mated, no metal is exposed, yet the page asks for a reading "at the power lead". A beginner may push probes into a live connector and short it.
- **Fix:** add two insulated test points to the lead, after the switch.

## Wrong or misleading numbers

| Place | It says | Should be |
|---|---|---|
| Pass/fail, gain 5 | "The converter alone should give 7.0 mA. A total clearly below that points to a bad recording" | **Wrong for the program's output.** Even noise of 0.62 × 80.6 = 50 mA prints as "equal to" 50 ÷ 9.7 = **5.2** up to 50 ÷ 5 = **10.0 mA**. A good recording can print 5.2. Compare the **"fast"** line instead: about 50 mA or more. That is itself a typical figure, not a minimum |
| Answer first | Gain 5 fails because 7.0 is above 5.4 | The conclusion holds, but the two figures use different measures. The program would most likely say "unclear", not "change" |
| Fault 32 | 199 codes, just under 200 | Leaves out the gain spread. 4 mV × 41.2 = 164.8 mV, ÷ 0.806 = **204 codes** (DRV8323 pp. 16-17). So a chip within its limits can fault |
| "How warm an idle c1 gets is unknown" | Unknown | The maker's table gives about **10 °C** above still air at 12 V, more under a box. Not measured by us |
| Drift, expected result | Not stated | If the three amplifiers drift independently at 5 mA/°C, the torque axis moves 5 × √(4/3) = **5.8 mA/°C**. The pass line is 1. It passes only if they match to about a fifth. Say "expect a fail, unless they track" |
| Drift, first 60 s | Used as the cold start | With a 121 s time constant the board is already about 2 °C warm on average. Use the temperature averaged over the same 60 s |
| Gain 10, slow, high case | 28 mA | √((183 × 0.141)² + 9.2²) = 27 mA. Harmless |
| Sense resistor tolerance | "Not found in the schematic" | The part number is there: CSSH0805FT2L00, `hw/c1/h_bridge.kicad_sch`. Its data sheet was not opened, so the tolerance stays **unverified** |

**"Unclear" is the likeliest result at gain 40.** "Fine" needs an upper value of 5.2 mA or less, so fast noise alone must stay below 5.2 × 5 = 26 mA. The middle estimate is 24 to 42 mA. The page should say this at the top, before anyone spends $309.

## Attacked and held

- **Stored energy:** ½ × 56.4 µF × 12² = 4.1 mJ. Correct, for the board's twelve main capacitors only.
- **Gain not really set in the chip:** this would have halved the noise falsely. The firmware reads its registers back and faults if they differ (`fw/drv8323.cc:431-441`, `fault`).
- **Back-feeding from a motor:** none is connected.
- **Supply set too high:** the example supply stops at 30 V, and the c1 is listed for 10 to 51 V (`docs/reference/hardware.md:17`).
- **`d raw` has no time limit:** the page says so, and forbids it with a motor.
- **Pins, file sizes, wire load, code sizes, range and the price sum:** recomputed or checked, and correct.

## Not checked

- The supply's behaviour at mains switch-on, and its output capacitor. One search found nothing firm.
- Whether the CAN adapter is isolated. If not, CAN and serial join the computer's ground twice, and mains hum may turn a result into "unclear".
- The STM32G474 sheet's 67.3 dB, the prices and the shop pages.
- Whether `tview` and the recorder run on the reader's computer.
