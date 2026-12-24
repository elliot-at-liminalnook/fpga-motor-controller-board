# What to copy from other robots

**Copy their build habits before adding more simulation. Robot after robot lost time to cables, heat, screws and wrong zeros. Most fixes are cheap, and our build steps still leave them out.**

*2026-12-23. Merged from the 13 `robot-*.md` pages here, which hold the original links; I did not reopen those sources. Nothing of ours is built: our figures are simulation or estimates. † marks my own guess.*

**Words.** *Play:* free movement between gear teeth. *Zero:* the stored angle a joint measures from.

## What independent robots share

Counts show that something happens, not how often.

| Practice or problem | Robots | Which |
|---|---:|---|
| Cable or plug failed or worked loose | 11 | 25 kg quadruped, moteus-family biped, hopping leg, mjbots, iCub, OpenArm, Solo12, ORCA, Allegro, ToddlerBot, VALOR |
| Heat stopped or damaged it | 9 | Atlas, 25 kg quadruped, student Solo8, mjbots, ToddlerBot, MIDAS, Allegro, DRC-Hubo, CSIRO |
| Zero set on a fixture or hard stop | 9 (7 teams) | Solo, TriFinger, mjbots, ToddlerBot, OpenArm, Berkeley Lite, ORCA, Doggo, Pupper v3 |
| Drive or its board reacts when orders stop | 8 (7 teams) | Solo, TriFinger, Mini Cheetah, Berkeley Lite, mjbots, ATRIAS, AGILOped, YAM |
| Screws loosen | 7 | Berkeley Humanoid, OpenArm, ROBEL, AR3, mjbots, ToddlerBot; PAROL6's manual warns of it |
| One limb tested first | 5 | Solo, mjbots, TOPS, Valor, hopping leg |
| Friction measured or fitted for the model | 5 | Solo, Berkeley Humanoid, ToddlerBot, RUA hand, UR7e arm |
| Joint limits in low-level software | 3 (2 teams) | Solo12, TriFinger, Pupper v3 |

## Ten things we do not do yet

Most useful first. These are gaps in our main build pages; some library pages already ask for them.

| # | Copy this | Smallest fix | Cost | Effort |
|---:|---|---|---|---|
| 1 | **Joint limits inside the drive.** Our firmware simulation switches them off | Add `servopos.position_min` and `position_max` to [PACKAGE](../../topics/PACKAGE.md). ±70° is ±2.9 motor turns at 15:1 | $0 | 2 h, plus a simulation† |
| 2 | **An angle check that trusts no sensor.** A joint sensor that slipped 24° while off fooled 16 of 16 simulated machines | Scribe a line across each joint. At start, arm on its lower stop and brake closed, compare the angle with the stored one. Refuse above 0.1 rad | $0 | 1 h per joint† |
| 3 | **A stiff motor-sensor mount.** By hand, 4.5° of magnet slip removes torque and 9° reverses it. [Our start checks](../procedures/start-angle.md) miss that | Specify glue, gap and bracket in [FIRSTJOINT](../../topics/FIRSTJOINT.md). Test motor direction before the brake opens | a few dollars† | half a day† |
| 4 | **Cables clamped on both sides of a joint** | Add clamps to FIRSTJOINT, PACKAGE and the parts list | a few dollars | 1 h per joint |
| 5 | **Screws locked and paint-marked** | Add to FIRSTJOINT. No wet threadlocker on the brake's rotor screws: its maker forbids it | a few dollars | 1 h† |
| 6 | **The bare gear tested, on several units** | Run the [gear procedure](../procedures/gear.md) on three, once approved. Simulate 10–80 mrad of play for a kit gear, not 2–30 | $300 for three kits, plus instruments | 1–2 days† |
| 7 | **A zeroing fixture with an allowed error** | Pin an unpowered joint ten times; record the spread. Our stepping model needs 0.2–0.3° | one part, not priced | half a day† |
| 8 | **One weight table, with a torque margin per kind of load.** Known errors add 2.8 kg | Mark each part guessed, datasheet or weighed; use [robot.md](robot.md), rules 1 and 2 | $0 | 1 day |
| 9 | **The metal limb as heatsink.** One robot ran 30 minutes instead of 10 | Add to PACKAGE. Record how long each torque lasts, stopping at a preset temperature | not priced | half a day |
| 10 | **A main fuse at the battery.** From our [fuse page](../battery/fuses.md), not from a robot | Draw it ahead of the contactor in [STOPBOARD](../../topics/STOPBOARD.md). Do not order: its size is unsettled | not priced | 1 h† |

**Limits**

- If the drive wakes one motor turn wrong, its joint limits are 24° wrong too. So item 1 needs item 2.
- Drive limits cannot stop a frozen drive. By hand, an arm let go at 6 rad/s travels about 0.48 rad before the brake stops it.
- A scribed line shows damage, not small errors: 1° is 7 mm at the hand.

**Next in line:** spares and a fault log; a separate stage for the first battery run; a power-up report of disabled checks; a computer that survives a motor power cut.

## Common failures

| What happened | Lesson |
|---|---|
| One OpenArm user saw about 2 hours between cable faults, then about 20 after fixes | Log faults per hour from the first run |
| A student Solo8 melted a motor mount while standing, despite a 10 A limit | A current limit is not heat protection |
| mjbots cut every servo after one overheated; the robot fell and broke a leg | Keep healthy joints working |
| VALOR lost a data wire; the joint held its last command and the robot fell | Every drive needs its own timeout |
| mjbots lost its supply while jumping on a nearly full battery (cause: the maker's theory) | Plan where braking energy goes |
| All six top DARPA teams reported a major operator error | Let software refuse steps out of order |
| ATRIAS disabled checks that stopped it needlessly | Count false stops; grade the stops |

## Where our plan is unusual

| Our choice | What others do | Justified? |
|---|---|---|
| **A brake on every loaded joint** | We found none in the nine teardowns. Only PAROL6's maker confirms it; the rest is silence | **Yes.** Our arm joint holds 17.3 N·m and releases about 17 J if it drops. A motor-side brake still cannot hold a broken gear |
| **Separate boards that judge a joint and reset its drive** | We found none. Others use timeouts, a stop loop or a power cut | **Not yet.** The [brief](../BRIEF.md) says to draw neither board until a repaired comparison is rerun |
| **Nine cells, 37.8 V** | ATRIAS used 44.4 V, so the voltage is not unusual. The moteus maker advises at most 8 cells for hard braking, unless a battery that can take charge is always connected | **Weakly.** The brief now leans to 8 |
| **Our own drive firmware changes** | Several teams write firmware. Doggo's private copy aged until a user could not build it | **If small.** Name each build; retest after updates |
| **Much simulation before hardware** | Five teams learned from one real limb | **Partly.** We simulate faults that mjbots' simulator omits, but nothing has been checked against a real joint |

## What this changes

1. Put items 1 to 5 into PACKAGE and FIRSTJOINT before ordering anything.
2. Test the gear alone before designing the joint around it.
3. Copy habits, not settings. Most of these robots are far smaller; their timeouts, homing scripts and limp stops could drop our arm.

Nobody may be within reach of a powered joint. Buying needs the owner's written yes.

**Not found in these pages:** failure counts by part for a modern electric legged robot, or a measured fall distance after a power cut.
