# Safety review of the fingertip bench procedure

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Reviewed page: [fingertip.md](fingertip.md).*

**Verdict: a person is unlikely to be badly hurt, but do not run it as written.** Two steps can ruin a $100 button. Four faults in the scoring can turn a bad sensor into a "pass".

- **People:** the supply is 5 V from USB and the heaviest load is 210 g. The soldering iron is the one real burn and fire risk, and the page gives it one line.
- **Part:** a rigid screw in Part 9 and an unset soldering iron are the likeliest ways to break it.
- **Answer:** the page averages away scatter, uses the wrong gain for the skin, and never scores the light-touch test.

"Sheet" means the [Honeywell FSS sheet](https://static.chipdip.ru/lib/506/DOC011506782.pdf). "TI sheet" means the [ADS1220 sheet](https://www.ti.com/lit/ds/symlink/ads1220.pdf), SBAS501D.

## Must fix

### 1. Part 9 can crush the bare button

- The page says to do all parts for setup B (bare) on day one. Part 9 then lowers a screw in a fixed frame onto it.
- The button bends 26 µm at 5 N (sheet p. 2). At the 15 N damage limit that is about 78 µm, if it stays linear.
- An M4 screw moves 0.7 mm per turn (general knowledge). So 78 µm is 0.11 turn, or **40 degrees**. The 100 g target is under 3 degrees.
- The scale's own give would soften this by an unknown amount. Do not rely on it.
- **Fix:** allow Part 9 only with the real skin (S). Bring the screw down while watching the button reading, and stop at 150 g.

### 2. No iron temperature is given

- The page quotes the limit, 10 s at 260 °C (sheet p. 3, Table 3). It does not say that many irons run hotter than that.
- The sister FSG allows 315 °C, but for only 2.5 s per lead ([FSG sheet](https://docs.rs-online.com/63a5/A700000015857014.pdf), Table 2). That is a different part, so it is no permission for ours.
- **Fix:** ask for an iron with a set temperature. Solder wires to a small carrier board first, and practise on scrap. Let the part cool between pins.
- **Also add for the person:** use a stand, work in moving air, wash hands afterwards, and unplug the iron before leaving or starting the test.

### 3. The skin's errors are converted with the wrong gain

- The page finds the gain in B and says to use it "from then on". The verdict is then taken in S.
- If the skin carries part of the force, every error in S reads too small by the same share.
- Example: S has half the gain of B. A real 8 mN gap reads 4 mN, which is a **false pass**. At a ratio of 0.8, a real 5 mN gap reads 4 mN.
- **Fix:** judge S with the gain measured in S. Use B's gain only for the S ÷ B ratio.

### 4. The gain sum forgets the zero and the cup

- The page says: the reading at 100 g, divided by 981 mN. It also says the program never subtracts the zero.
- At 5 V the zero may be off by 15 mV. A 10 g cup adds 3.5 mV. The 100 g signal is only 35.3 mV.
- So the gain could be wrong by (15 + 3.5) ÷ 35.3 = **52%**, and every later force with it.
- **Fix:** gain = (reading with 100 g − reading with the empty cup) ÷ 981 mN. Print this sum in the results table.

### 5. The verdict uses averages and the best-looking errors

- It scores the *average* gap over ten ladders. A robot gets one touch, not an average of ten.
- The scatter of the ten readings has no pass mark at all. The page itself expects up to ±10 mN, which alone fails "Touch".
- It takes the worst of three errors. They can add: three errors of 4 mN each could reach 12 mN.
- The "Touch" limit of 4.9 mN is for the whole finger. Our model checks the lowest and highest true force against it (`independent/commercial/studies/fingers/model.py`, lines 122 and 128). A 4 mN sensor error leaves only 0.9 mN for the drive.
- **Fix:** score the worst single ladder and the worst single touch. Add the errors, or show why they cannot happen together. Call the result "sensor alone", and let the finger model give the final pass.

### 6. The test that matches the job is not scored

- "Touch" is a 1 g press starting from nothing. That is Part 3.
- Part 3 has no row in the results table and no pass mark. The verdict comes from a cup that already presses with up to 10 g, so it never sees the first contact.
- **Fix:** give Part 3 its own row and mark. Use the largest error of the ten touches for 1, 2 and 5 g.

### 7. The crossbar can rest on the body or rub on the strip

- The ball stands only 0.375 ± 0.10 mm above the body (sheet p. 3, Fig. 2).
- Our pages give the body as 9.1 × 5.6 mm. A flat bar touches its edge at a tilt of about 4.7 degrees along it (0.375 ÷ 4.55) and 7.6 degrees across it (0.375 ÷ 2.8).
- Then part of the weight misses the ball. The reading is low and sticky, which looks exactly like a bad sensor.
- Two parallel threads do not pull the bar level. The cup stays level while the bar tilts.
- The page gives no strip width. On a strip wider than about 25 mm, a 30 mm bar lets the threads rub the wood. "Nothing rubs" is then false.
- **Fix:** strip at most 15 mm wide near the button. Join both threads at one point below the strip, then hang the cup from that point. Keep the solder joints clear of the bar. Check with a strip of thin paper that the bar touches only the ball. Turn the bar end for end and repeat 100 g; the two readings must agree.

### 8. Setup C cannot be turned over or slid

- In C the pad sits on a loose disc that touches only the ball. In Part 8 it falls off when turned down, and can fall when the strip lies on its side.
- **Fix:** do Part 8 in B and S only.

## Should fix

1. **The 5 V limit is set too low.** The page says 4.2 kΩ or more is safe at 5 V, yet accepts up to 5.25 V. At those values the current is 5.25 ÷ 4.2 = 1.25 mA, over the 1.2 mA in Fig. 1. Require **measured volts ÷ measured kΩ ≤ 1.2 mA**. At 5.25 V that needs 4.38 kΩ.
2. **"Use 4.5 V or less" names no source.** A beginner may bring a second supply. That can feed current back through the converter pins when USB is off. Use the board's 3.3 V for both the button and AVDD instead. The current is then at most 3.3 ÷ 4.0 = 0.83 mA, and 3.3 V is the sheet's lowest allowed supply. The signal falls to 24 µV per mN, so the readings table needs a second column.
3. **Say "one USB cable and no other supply".** The rules ban battery packs but not bench supplies.
4. **Wrong wiring can pass the resistance check.** Supply and output pairs both read 4 to 6 kΩ, so swapping them is invisible. In an equal four-resistor bridge, neighbouring pins read about three quarters of that. Mark pin 1 from the sheet's drawing, and check each wire by eye. Whether reversed supply harms the button is unverified: the sheet does not say.
5. **Check the converter board's grounds and supplies.** Its [schematic file](https://github.com/OLIMEX/BB-ADS1220/tree/master/HARDWARE/BB-ADS1220_Rev.A) shows AVSS and ground joined only by a capacitor, so both need a wire. We read it as text and could not confirm the pin order. Before connecting the NUCLEO, check that DVDD is 3.3 V and not 5 V, because DVDD sets the output level.
6. **The shorted input does not test the wiring.** Code 1110b joins the inputs inside the chip (TI sheet p. 43), so the button's wires are not connected to the reading. Part 1 step 4 and Part 8 step 4 are wrong about this. Use a dummy bridge of four equal resistors, about 4.7 kΩ, in place of the button.
7. **"Moved by more than 5%" means nothing for a zero.** Read as 5% of full range it is 250 mN, so a damaged button would stay in use. State the zero limit in mN. We suggest 10 mN after temperature correction.
8. **A tiny drop is enough to do damage.** At 15 N the button stores 15² ÷ (2 × 192,000) = 0.59 mJ. By the page's own rigid model, 100 g reaches that from **0.6 mm**, and 10 g from 6 mm. Real contacts are softer. Load the cup while it rests on a raised tray, then lower the tray.
9. **Lifting the cup lets the bar fall off.** Part 5 slackens the threads, and only the ball holds the bar. Use the same lowering tray.
10. **Threads stretch.** If the cup touches the tray at 200 g, the tray carries some weight and the reading looks low. Slide paper under the cup at full load, every time.
11. **"Fix the button" gives no method.** Liquid glue can enter the vent or reach the ball. Soft tape creeps. The carrier board from "Must fix" 2 avoids both.
12. **The foam box does not fit the rig.** The cup hangs below the bench edge, and each weight means opening the box. Say how the box is built, and how long to wait after closing it.
13. **The chip's temperature is not the button's.** Part 7 trusts the converter's sensor. Say that both sit side by side in the box, or tape a small thermometer beside the button.
14. **Creep and gap are mixed.** The "down" readings come minutes after the "up" ones, so slow creep counts as hysteresis. Record times. Run one ladder at half speed, and compare.
15. **Contact size changes the skin result.** The skin shares force by area. The bar in Part 4 and the 1 g weight in Part 3 press on different areas. Use one flat contact of stated size.
16. **The converter must ride on the strip in Part 8.** Otherwise 100 mm wires tug on the button at every stroke.
17. **Have a spare button before starting.** One slip ends the test, and one sample cannot show the spread between parts.
18. **The headline goes too far.** Over 11 mN shows that this sensor, zeroed this way, is not enough. Re-zeroing just before contact was not tried, so "no motor drive can" is unproven.

## Wrong or incomplete numbers

| Page says | Should say | Source |
|---|---|---|
| 5 V is safe from 4.2 kΩ | From 4.38 kΩ at 5.25 V | Sheet p. 3, Fig. 1; hand sum |
| Down minus up: 10 to 60 mN after 200 g | Those are *typical* figures. The older part's maximum is 180 g on 1,500 g, or 12%. Scaled the same way, that is **235 mN after 200 g** and 118 mN after 100 g | [FSG/FSL sheet](https://led.det.polito.it/datasheet/Sensori/ForceSensors.pdf) p. 62 |
| Spread within ±10 mN | True for the FSS's typical figure. The older 500 g sister, closest to our range, gives ±10 g at 300 g, or **±98 mN** | Same sheet, page after 62, FSL05N2C |
| Same row | The surface-mount sister gives ±1.5 mV at 300 g. At 0.12 mV per gram that is 12.5 g, or ±123 mN | [FSS-SMT sheet](https://www.rgbautomatyka.pl/pl/p/file/1025/FSS1500NGT__HONEYWELL_3_1_2.pdf), operating table |
| Zero shift 2.8 mN for 10 °C | Typical only; no maximum is published. The 500 g sister gives 0.5 mV over about 15 °C at 5 V. At 36 µV per mN that is 9 mN for 10 °C | Same FSG/FSL page |
| Uncertainty ±1.0 mN | Covers only the ten-ladder average of the gap. One down-minus-up reading is about ±2.8 mN, from 2 × 1.0 × √2. Wander and leftover zero have no uncertainty sum, yet use the same bands | Hand sum from the page's own guess |

The sister figures are for other products. They widen what to expect. They do not predict our button.

## Checked and correct

- The 61 N drop sum, the 36 µV per mN gain and every row of the expected-readings table.
- The converter's 287 mV limit and 1.76 to 3.24 V window (TI sheet, equations 12 and 13). The extra rule in equation 14 needs 1.25 V, and 2.5 V passes.
- Converter noise of 0.35 µV at 20 SPS and gain 16 (TI sheet Table 7-1), measured at 3.3 V as the page says.
- Input, short and reference codes (TI sheet pp. 43 and 45), and the button's pin list (sheet p. 3).
- The sliding and turning sums, and the 0.48 mN root sum.
- The creep and one-gram limits match the finger model's 20 and 2.5 mN.

## Not checked

- The NUCLEO manual: the file was too large to open here. Its 5 V pin, current limit and input-voltage tolerance are unverified.
- The OIML weight limits and all shop prices except the converter board, which is still €14.95.
- How far real thread stretches, and how hard a real contact is. Both need a bench.

## Smallest safe order of work

1. Fix items 1 to 8 above.
2. Prove the wiring and program with the dummy bridge.
3. Run B, Parts 2 to 6, and stop there if the bare button fails.
4. Go on to C and S only after that.
