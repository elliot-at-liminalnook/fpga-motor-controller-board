# Win 17: a resistor at both ends of each data bus

**Status: ready after a named decision.** The owner must choose the first joint's data cable: 30 cm with the adapter's resistor only (our advice), or longer with a resistor at both ends ([section 5](#5-the-owners-decision)). The texts below are written for the 30 cm choice. The first version was not ready: it told the builder to put an end plug in a second n1 socket that, by the board file, is not fitted.

**A bus needs 120 Ω at both ends. A cable under 0.5 m to a single drive may use the adapter's resistor alone, and that suits our c1 and n1 tests. Do not copy the guide's check "power off, read 60 Ω".** With the adapter's published sister design, a correct bus reads about 120 Ω when USB is unplugged. A builder who trusted the 60 would add a third resistor and make a good bus worse.

*Proposal of 2026-12-23, corrected the same day by a second reader. Desk study: nothing was built, run or measured. No existing file was changed. Paths are under `docs/independent-commercial/` unless they start with `independent/`.*

**Words.** *Bus:* the pair of data wires, high and low, that all drives of one limb share. *End resistor:* 120 Ω between high and low that stops the signal bouncing back. *End plug:* a data plug with that resistor inside. *Photorelay:* a switch worked by light inside a chip. *Adapter:* the box between the computer's USB port and the bus.

## 1. The change, and why

**One sentence:** add a short section on data cable ends to `topics/FIRSTJOINT.md`, fit steps 4, 8 and 10 to it, add one line each to `FLEET.md`, `MEASURE.md` and `topics/STOPBOARD.md`, and correct the 60 Ω check in the guide.

| Finding | Source | Type, confidence |
|---|---|---|
| Both ends need 120 Ω. moteus drives have none. Very short runs work with one end; over 0.5 m both are likely needed | `independent/commercial/vendor/moteus/docs/reference/pinouts.md:25-36`, copy `dfd74db` | Maker's documentation. High |
| Without them, reflected waves build up on the signal | [TI SLLA270](https://www.ti.com/lit/an/slla270/slla270.pdf), 4.5, pp. 6-7 | Chip maker's guide. High |
| Both USB adapters, mjcanfd-usb-1x and fdcanusb, have a resistor switched by software, on by default | Same moteus page, lines 28-30 | Maker's documentation. High |
| In the fdcanusb, 110 Ω sits in series with a TLP3317 photorelay, across the pair | [Drawing](https://github.com/mjbots/fdcanusb/blob/master/hw/can.kicad_sch), R2 and U3, read through a page tool | Design reading. Medium |
| That relay is **normally open**, 7 Ω typical and 12 Ω at most when on | [Toshiba TLP3317 sheet](https://github.com/mjbots/fdcanusb/blob/master/hw/ref/TLP3317.pdf), p. 1 | Maker's specification. High |
| Its program switches the resistor on by default | [`can_manager.cc`](https://github.com/mjbots/fdcanusb/blob/master/fw/can_manager.cc), `termination = true`, through a page tool | Code reading. Medium |
| The c1 has **one** JST data socket. Its 120 Ω pad R16 is left empty | `independent/commercial/vendor/moteus/hw/c1/can.kicad_sch:626` and `:768` | Design reading. High |
| **The n1 has pads for two data sockets, but only CAN1 is marked as fitted.** CAN2 has `POPULATE` 0 | `hw/n1/moteus_n1.brd:3386` and `:3392`, same vendor folder. `hw/n1/DESIGN.md:21` calls the second set optional | Design reading. High for the file, medium for what a shop sends |
| The maker sells the second connectors separately, and later a small PH3 junction board, for joining n1 drives in a chain | mjbots blog, [March 2023](https://blog.mjbots.com/2023/03/10/moteus-n1-beta-release/) and [March 2024](https://blog.mjbots.com/2024/03/22/external-daisy-chain-boards-and-new-ph3-cable-lengths/), through a page tool | Maker's statement. Medium |
| The x1 has two data sockets, both fitted. Its 120 Ω pad R20 is empty | `hw/x1/can.kicad_sch:1694, 1797, 2194` | Design reading. High |

**So with USB unplugged the fdcanusb's resistor is disconnected.** That follows from the rows above; nobody measured it. We found no published drawing of the **mjcanfd-usb-1x**, the $39 adapter our pages name. Whether it uses the same switch is **unverified**: the shop page refused us, and one web search showed no design files.

**By hand:**

| State | Sum | Reads |
|---|---|---:|
| End plug only | 120 | 120 Ω |
| fdcanusb's own resistor, USB in | 110 + 7 to 110 + 12 | 117 to 122 Ω |
| Both, as in use | 120 × 117 ÷ 237, to 120 × 122 ÷ 242 | 59 to 60 Ω |
| A third 120 Ω added by mistake | 120 ÷ 3 | 40 Ω |

**40 Ω is below what the bus chip is specified for.** The board files of the c1, n1 and x1 name a TCAN1057A as the part fitted. TI states its driving voltage for loads of 45 to 70 Ω, and in a second row 50 to 65 Ω (TCAN1057A-Q1 sheet, p. 7, `docs/datasheets/library/tcan1057a-q1.pdf`). Maker's specification, high confidence.

**One end only is a load of about 120 Ω, which is above that range too.** So the short-cable rule rests on the maker's experience, not on the chip's sheet.

## 2. Every place to edit

Line numbers are those of 2026-12-23. Other proposals here edit the same files, so find each place by its text. Every old text below was found exactly once in its file.

### A. `topics/FIRSTJOINT.md`

**A1, line 176 (step 4, the c1).**
Old: `| 4. Off. Connect CAN and the 3.3 V serial adapter:`
New: `| 4. Off. Use a data cable of about 30 cm ([why](#data-cable-ends-for-steps-4-and-8)). Connect CAN and the 3.3 V serial adapter:`

**A2, line 201 (step 8, the n1).**
Old: ``Set `servo.timeout_mode` 0 and a low current limit``
New: ``**Before switching on,** join the data cable by the [same rule](#data-cable-ends-for-steps-4-and-8). Set `servo.timeout_mode` 0 and a low current limit``

**A3, line 203 (step 10).**
Old: `at the computer's end, out of the joint's reach. Try the supply switch`
New: `at the computer's end, out of the joint's reach. With a 30 cm data cable that means the USB plug at the computer. Try the supply switch`

**Why A3 is needed:** a 30 cm cable puts the adapter close to the joint. Pulling the cable at the adapter would then bring a hand near a powered joint. The time-out runs inside the drive, so pulling USB should test the same silence.

[Win 13](win-13.md) changes the start of the same row. The two texts do not overlap, so either order works.

**A4, line 215.** Old text, stays: `## Commands`. Insert above it:

```
### Data cable ends, for steps 4 and 8

**A data cable needs 120 Ω between its two data wires at both ends, and nowhere else.** Without it the signal bounces back, and the errors look like random drive faults. moteus drives contain no such resistor (`vendor/moteus/docs/reference/pinouts.md:25-36`).

**For one drive on the bench, use a cable of about 30 cm and no end plug.** The USB adapter has a resistor, switched by software and on by default. Leave it on. The maker says very short runs work with one end, and that over 0.5 m you likely need both.

- **Neither the c1 nor a standard n1 has a free data socket for a plug.** By the maker's board file the n1's second socket is left off.
- **Fix the adapter to the bench outside the reach of the lever or arm,** and let the USB cable cover the distance. If 30 cm is too short for that, stop: use a longer data cable with both ends fitted. Never move the adapter closer.
- **Longer cable, or several drives:** the last drive needs a second socket or the maker's junction board, with a 120 Ω end plug in it.

**Check the adapter once. The drive is not connected and its supply is off.** Plug the data cable into the adapter only, and the adapter into USB, with no program talking. Measure between the two data contacts at the cable's free end. Swap the probes and take the average.

| Reads | Means |
|---|---|
| 105 to 135 Ω | Good. Unplug USB, join the drive, then go on |
| Thousands, or "open" | The resistor is off in the adapter's settings, or a wire is broken, or one probe is on the ground contact |
| Near 0 | A short. Do not connect it |

**With an end plug, check that end too:** adapter unplugged from the cable, drive supply off, 110 to 130 Ω between the data contacts. Near 60 means a second resistor.

Both ends together make about 60 Ω in use. **Do not expect 60 Ω with USB unplugged:** the adapter's resistor may be disconnected without power. If a dead bus reads 120, do not add another resistor.

The bands are our choice. Nothing here was measured.
```

### B. `FLEET.md`, line 102

Old: `A cut or shorted cable then costs one limb.`
New: `A cut or shorted cable then costs one limb. **Each bus needs 120 Ω at both ends and nowhere else:** the adapter's own at one end, an end plug at the last drive ([check](topics/FIRSTJOINT.md#data-cable-ends-for-steps-4-and-8)). An x1 has a second data socket for it. A standard n1 or c1 does not, so a chain of those needs added sockets or junction boards, not priced here.`

### C. `MEASURE.md`

**C1, line 73 (safety step 9).**
Old: `pull the data cable **at the computer's end, out of the joint's reach**, and see that torque stops.`
New: `pull the data cable **at the computer's end, out of the joint's reach** (with a 30 cm data cable, the USB plug at the computer), and see that torque stops.`

**C2, line 177.**
Old: `No product was checked for stock or fit.`
New: `No product was checked for stock or fit. Use a data cable of about 30 cm for one drive. A longer one needs a 120 Ω end plug and a socket for it, not priced here ([why](topics/FIRSTJOINT.md#data-cable-ends-for-steps-4-and-8)).`

Keep C2 out of the table: `test_measurement.py` compares the table's prices with `plan.json`.

### D. `topics/STOPBOARD.md`, line 72

Old: `| Bus wire | TCAN1042HGV. A listener on each drive bus | CAN |`
New: `| Bus wire | TCAN1042HGV. A listener on each drive bus. **No end resistor fitted.** Open: how the board joins the bus. It must not take the socket that the end plug needs | CAN |`

**Why:** a limb of six joints can need more than one stop board on its bus. With a resistor on each, the bus would have three or more. No page says how the board joins the bus. If it hangs on the last drive's free socket, there is no room for the end plug. Two data sockets on the stop board would solve this; that is a proposal, not a decision.

Any side branch must be short. The CAN standard, as TI reports it, advises at most 0.3 m at 1 Mbit/s (SLLA270, 4.8, pp. 9-10). moteus data runs at up to 5 Mbit/s, and we found no length for that.

By reading, `test_stopspec.py` compares other tables on this page, not this row.

### E. The guide itself

| File and line | Old text | New text |
|---|---|---|
| `library/guide/FIELD-GUIDE.md:250` | `power off, high to low should read about 60 Ω, because two 120 Ω resistors sit in parallel.` | `with the adapter unplugged, the cable and its end plug should read about 120 Ω. In use the two ends make 60, but a USB adapter's resistor may be disconnected while it has no power.` |
| `library/guide/FIELD-GUIDE.md:251` | `**Our status: missed.** We found no mention on any main page.` | `**Our status: followed on paper,** except that our single-drive bench tests use one end and a 30 cm cable, as the drive's maker allows. How the stop board joins the bus is open.` |
| `library/guide/EASY-WINS.md:110` | `With power off, the two data wires should read about 60 Ω.` | `With the adapter unplugged, the cable and end plug should read about 120 Ω, not 60 ([why](apply/win-17.md)).` |

Change the second row only after A to D are done.

### Pages checked for a contradiction

I searched `docs/independent-commercial/` and the joint model and test folders for "terminat", "end resistor", "120 Ω", "60 Ω" and "computer's end".

- `library/procedures/current-noise.md:79` says to turn on the adapter's resistor. **Agrees:** it is the c1 test.
- `library/failures/part-11.md:67` gives the same 0.5 m rule. **Agrees.**
- `library/guide/CHECK-USE.md:167` also says 60 Ω. It is a dated review, so leave it; the guide now overrides it.
- `library/procedures/motor-heat.md:261` pulls the data cable "at the computer" with the motor turning. With a 30 cm cable that must also be the USB plug. Correct it when that page is next edited, and before anyone uses it.
- **pi3hat, if used instead:** its resistors are built in (`pinouts.md:27-28`). It must then sit at an end of each bus.

## 3. The test to write first

**In words:** the first-joint page must state both ends, the short-cable exception, the missing n1 socket and the 60 Ω warning. Both pull tests must name the USB plug. The guide must no longer promise 60 Ω with the power off. Add to `independent/commercial/tests/test_first_steps.py`:

```python
# SKETCH, NOT RUN
class DataCableEnds(unittest.TestCase):
    H = '### Data cable ends, for steps 4 and 8'
    def test_the_section_and_its_steps(self):
        t = T['topics/FIRSTJOINT']
        self.assertIn(self.H, t)                                  # fails today
        part = t[t.index(self.H):t.index('## Commands')]
        for w in ('at both ends, and nowhere else', 'about 30 cm', 'second socket is left off', '105 to 135', 'Do not expect 60', 'outside the reach'):
            self.assertIn(w, part)
        self.assertIn('30 cm', row('topics/FIRSTJOINT', 4))
        r = row('topics/FIRSTJOINT', 8)
        self.assertLess(r.index('join the data cable'), r.index('servo.timeout_mode'))
        self.assertIn('USB plug at the computer', row('topics/FIRSTJOINT', 10))
    def test_the_other_pages_agree(self):
        a = '#data-cable-ends-for-steps-4-and-8'
        self.assertIn(a, (DOCS / 'FLEET.md').read_text()); self.assertIn(a, T['MEASURE'])
        self.assertIn('USB plug at the computer', T['MEASURE'])
        self.assertIn('No end resistor fitted', (DOCS / 'topics/STOPBOARD.md').read_text())
        g = (DOCS / 'library/guide/FIELD-GUIDE.md').read_text()
        self.assertNotIn('power off, high to low should read about 60', g)
    @unittest.skipUnless(GUIDE.exists(), 'vendor sources are not fetched')
    def test_the_n1_has_one_socket_fitted(self):
        b = (TOP / 'vendor/moteus/hw/n1/moteus_n1.brd').read_text()
        fitted = lambda n: re.search(rf'<element name="{n}".*?name="POPULATE" value="(\d)"', b, re.S)[1]
        self.assertEqual((fitted('CAN1'), fitted('CAN2')), ('1', '0'))
    def test_hand_sums(self):
        par = lambda *r: 1 / sum(1 / x for x in r)
        self.assertAlmostEqual(par(120, 110 + 7), 59.2, delta=.1)
        self.assertAlmostEqual(par(120, 110 + 12), 60.5, delta=.1)
        self.assertAlmostEqual(par(120, 120, 120), 40, delta=.1)
```

**Expected by hand, before the edits:** the first two tests fail, because the heading and the links do not exist. The other two pass: the board file says 1 and 0, and 14,040 ÷ 237 = 59.2 and 14,640 ÷ 242 = 60.5. **After the edits:** all four pass.

**Existing tests, by reading only:** the new heading gives the link name used above, by the test file's own rule. Step numbers, prices and the prediction's checksum do not change.

**What it does not cover:** it reads words and one board file. It cannot show that a real bus works.

## 4. What could go wrong, and how to undo it

| Risk | Guard |
|---|---|
| **The short cable brings the adapter, and a hand, near the joint** | Adapter fixed outside its reach. Pull USB at the computer. If 30 cm is too short, use both ends and a longer cable |
| One end is not enough even at 30 cm | Errors show in the c1 test, with no motor. Then fit both ends |
| The mjcanfd-usb-1x keeps its resistor connected without power | The checks still hold, because each end is measured alone |
| The adapter reading is off, because its chip has power | Swap the probes and average. The band is wide on purpose |
| A probe bends a small contact or shorts two | Touch from the wire side. Drive not connected |
| A later drive is added after the end plug | Move the plug to the new last drive, and check that end again |
| Resistors are right and errors remain | They are needed, not sufficient. For chains of more than 3 drives the maker also asks for twisted wires and good crimps at 5 Mbit/s (`vendor/moteus/docs/guides/electrical-setup.md:57-65`) |

**To undo:** delete the inserted section and restore the old texts above. No code, price or saved prediction changes. Remove the test in the same edit.

## 5. The owner's decision

**Which data cable for the first joint?**

| Choice | For | Against |
|---|---|---|
| **A. About 30 cm, adapter's resistor only (our advice)** | Nothing extra to buy or solder. The maker says very short runs work | The adapter sits near the joint, so it must be fixed out of reach and USB is the plug to pull |
| B. Longer cable, both ends | The adapter stays far away. It is the full rule | The n1 needs a second socket soldered on, or a junction board, plus an end plug. Prices and the number of sockets on the junction board are unverified |

If B is chosen, rewrite A1 to A3, C1 and C2 before applying them. B, D and E stand either way, except the words on 30 cm in E.

## 6. Unproven until hardware

- **What the mjcanfd-usb-1x reads with and without USB.** Two readings settle it, in minutes, with no drive.
- **Whether a shop's n1 has one data socket or two.** Look at the board when it arrives.
- **Whether one end is enough on our 30 cm cable.** The maker says very short runs work.
- **Whether pulling USB ends the torque as pulling the data cable does.** Step 10 itself tests it.
- **Error counts on a full limb** with four to six drives, the stop boards and motors switching.
- **How long a side branch may be** at the drives' fast data rate.
- **Whether a missing resistor causes the faults we would see.** Upkie robots had time-outs traced to a missing or broken end plug, as [control-B](../control-B.md) reports. That is a user report from another robot.

| Experiment card | |
|---|---|
| Question | Do both ends matter at our cable lengths? |
| Why it matters | A bus that fails now and then looks like a bad drive |
| Method | One bare drive with a second data socket, motor disconnected, 12 V limited supply. Ask for its state 100,000 times with the end plug, then without. Supply off for each change. Repeat at 0.3 m and 2 m |
| Expected by hand | With both ends: 0 lost at either length. That shows only "fewer than 1 in 33,000" at 95% confidence (3 ÷ 100,000) |
| Would change our minds | Losses with both ends fitted: then wires, crimps or data rate are the cause. Losses at 0.3 m without the plug: then choice A is wrong. No losses at 2 m without it: then the rule is a margin, not a need |
| Load, priority | Hardware, medium. Needs a drive |

## Changed after attack

1. **The n1 has one data socket fitted, not two.** The first version sent the builder to a "free data socket" that the board file marks as left off. Steps 4 and 8 now share the short-cable rule.
2. **A safety conflict is closed.** A short cable moves the adapter close to the joint, while step 10 and MEASURE step 9 ask for a pull at the computer's end. Both now name the USB plug (A3 and C1 are new).
3. **The bus chip was wrong.** The 45 to 60 Ω limit came from another chip. The board files name the TCAN1057A, and its sheet says 45 to 70 Ω. 40 Ω is still outside.
4. **STOPBOARD no longer claims that the board "sits along the bus".** No page says so. How it joins, and who gets the last socket, is now marked open.
5. **FLEET now says that n1 and c1 chains need extra sockets.** The first version assumed that every last drive has a free one.
6. **The adapter check is done with the drive disconnected,** and at the free end of the cable instead of inside the adapter's socket.
7. **The guide's status line is weaker:** the bench tests knowingly use one end.
8. **The decision changed** from "buy one plug?" to "which cable?". The plug alone would not have fitted.
9. **Upheld:** the 60 Ω correction, the normally open relay, the hand sums, and that each old text occurs once. No saved prediction is touched.
