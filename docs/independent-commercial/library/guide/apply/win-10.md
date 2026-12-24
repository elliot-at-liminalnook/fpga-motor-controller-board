# Win 10: print the loop speed beside the gear-spring speed

**Status: ready after a named decision.** The owner must agree to leave Kp and Kd alone until the gear stiffness is measured (part 5). The edits fit the files as read today. No code was run.

**Add one small calculator, its test and a short table to the settings page. They show that the heavy joint's control loop is nearly as fast as its gear spring, and that a real arm rings more than the page claims. The fix waits for a measured gear.**

*2026-12-23. PROPOSAL: no existing file was changed and nothing was run. All joint numbers are hand sums on estimated inputs. Other wins also edit `PACKAGE.md`, `spec.py`, `VIRTUALJOINT.md` and the field guide, so search for the old text, not the line number.*

**The attack changed the main message.** The first version said a higher Kd is the danger. A fuller hand sum says the opposite for an ideal joint: more Kd calms the arm on all three gears. What we lack is proof that this survives play, delay and speed noise.

**Words.** *Crossover*: roughly the fastest change the control loop corrects. *Gear-spring speed*: how fast the arm swings on its springy gear while the motor is held still. *Kp, Kd*: the drive's stiffness and damping, here at the joint. *Damping ratio*: 1 settles without overshoot; 0.7 overshoots a little; 0.2 rings for several swings. *Inertia*: resistance to starting or stopping a turn. *Play*: free movement before gear teeth touch.

## 1. The change and why

**Print both speeds, their ratio, and how strongly the arm rings. If the ratio is under 2, measure the gear before changing Kp or Kd.**

- Above the gear-spring speed, the arm stops following the motor. A faster loop then moves the motor more than the arm.
- Source: [Beckhoff](https://infosys.beckhoff.com/content/1033/te5960_tc3_autotuning/16806690315.html), section on the two-mass system. It advises against a controller faster than this resonance. Opened through a page reader. *Maker's guidance; high confidence for the direction.*
- **The same page limits the rule.** It says the motor's own behaviour decides the tuning when the sensor sits on the motor, as ours does. Its example passes 100 Hz with a notch filter. So the rule is a warning, not a stability limit.
- **The factor 2 is our judgement.** No source we opened gives a safe fraction.
- Rules: [field guide](../FIELD-GUIDE.md) 30 and 31.

### The inputs

| Input | Value | From | Kind |
|---|---:|---|---|
| Load torque, level | 17.28 N·m | `joint/outside/data.py:21` | Example job |
| Arm inertia, all mass at the hand | 17.28 ÷ 9.81 × 0.4 = 0.705 kg·m² | Geometry | Hand sum |
| Rotor, brake and gear input, seen at the joint | 0.000569 × 15² = 0.128 kg·m² | `data.py:21` | Estimate |
| Total | 0.833 kg·m² | Sum | Hand sum |
| Kp | 400 N·m/rad | `data.py:21` | Our choice |
| Kd in the model | 1.4 × √(400 × 0.308) = 15.5 N·m·s/rad | `data.py:31` | Our choice, for the light 0.18 kg·m² arm |

### First sum: the rigid joint

At crossover the loop's torque equals the torque needed to shake the inertia: √(Kp² + (Kd·ω)²) = J·ω². With x = ω²:

x = (Kd² + √(Kd⁴ + 4·J²·Kp²)) ÷ (2·J²)

- **Today:** x = (241.5 + √(58,305 + 443,637)) ÷ 1.386 = 685. So ω = 26.2 rad/s, or **4.2 Hz**.
- **Damping ratio today:** 15.5 ÷ (2 × √(400 × 0.833)) = **0.43**, not the 0.7 the page claims.
- **At Kd 25.5, for a ratio of 0.7:** x = 1,144, ω = 33.8 rad/s, **5.4 Hz**.

| Gear stiffness | Spring | Spring ÷ loop today | Spring ÷ loop at Kd 25.5 |
|---|---:|---:|---:|
| 640 N·m/rad, kit's aluminium shaft, low case | 4.8 Hz | 1.15 | **0.89: loop faster than spring** |
| 1,060 N·m/rad, short steel shaft, low end | 6.2 Hz | 1.48 | 1.15 |
| 1,614 N·m/rad, the model's number | 7.6 Hz | 1.83 | 1.42 |

**No row reaches 2.** So the answer today is "measure the stiffness", whichever shaft is fitted.

### Second sum: the same joint with its spring

The rigid sum cannot say what Kd does on a soft gear. Two masses joined by a spring can. Let Jm be the rotor's inertia, Ja the arm's and k the gear stiffness. The motor's sensor drives Kp and Kd. The motion follows

Jm·Ja·s⁴ + Kd·Ja·s³ + (Jm·k + Ja·(Kp + k))·s² + Kd·k·s + Kp·k = 0

For 640 today, divided by the first term: s⁴ + 121.4 s³ + 9,034 s² + 110,280 s + 2,838,786. It splits into (s² + 8.96 s + 370.8) × (s² + 112.45 s + 7,656). The first part is the arm's swing: √370.8 = 19.3 rad/s = 3.1 Hz, with a damping ratio of 8.96 ÷ (2 × 19.3) = 0.23.

| Gear stiffness | Arm's damping ratio today | At Kd 25.5 |
|---|---:|---:|
| 640 N·m/rad | **0.23**, at 3.1 Hz | 0.35, at 3.6 Hz |
| 1,060 N·m/rad | 0.30, at 3.3 Hz | 0.51, at 3.9 Hz |
| 1,614 N·m/rad | 0.34, at 3.4 Hz | 0.60, at 3.8 Hz |

- **Today's arm rings more than even 0.43 suggests.** At 0.23, each full swing is still 22% of the one before.
- **The light arm of our simulations does get about 0.7.** The same sum gives 0.68 for 0.18 kg·m² and 1,614. So the old claim was right for that arm only.
- **In this ideal sum, Kd 25.5 helps on every gear.** That is true even where the loop is "faster than the spring".
- **It leaves out what could spoil that.** Play removes the arm's damping while the teeth are apart. Speed noise grows with Kd, here by 25.5 ÷ 15.5 = 1.64 times. Delay is also missing.
- **More is not always better.** A very large Kd holds the motor still, and then nothing damps the arm.

### How weak the inputs are

- **All three stiffnesses are weak.** The 1,614 was calculated for a cable-driven leg, not this gear. The other two are built on it ([gears](../../gears/SECOND.md), change 2). *Estimates; low confidence.*
- **A lighter possible arm does not rescue the ratio.** 0.705 is the most a 0.4 m arm can have without a counterweight. An even bar has 0.47 ([second look](../../guesses/SECOND-2.md)). Then the loop is 5.2 Hz and the aluminium spring 5.9 Hz: ratio 1.12.
- The older pair in our notes, 8.9 against 15 Hz, used the 0.18 kg·m² arm. Its ratio, 1.70, also fails.

## 2. Every place to edit

Paths starting with `topics/` or `library/` are under `docs/independent-commercial/`. Paths starting with `joint/`, `studies/` or `tests/` are under `independent/commercial/`. Write the test in part 3 first, then edit in this order.

### Edit A. New file `independent/commercial/studies/loopspeed/speeds.py`

**Do not put it under `joint/`.** `joint/predict.py`, `inputs()`, records a checksum of nearly every program file there. A new file would be listed as a changed input of the locked prediction.

Not run:

```python
"""Loop speed beside gear-spring speed for the heavy joint. HAND FORMULAS on estimated inputs. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.loopspeed.speeds        (repository root)

The loop is a rigid sum. `ring` adds the gear spring. Neither has delay, friction, play or noise: a warning light, not a proof of stability.
"""
import math
import numpy as np
from independent.commercial.joint.outside import data
G0 = 9.81; ENOUGH = 2.      # the factor 2 is OUR CHOICE
GEARS = (('kit, aluminium shaft, low case', 640.), ('short steel shaft, low end', 1060.), ("the model's number", data.K_GEAR))


def crossover_hz(kp, kd, j):
    """Where |kp + i kd w| = j w^2. kp N.m/rad, kd N.m.s/rad, j kg.m2: arm plus rotor, all at the joint."""
    return math.sqrt((kd**2 + math.sqrt(kd**4 + 4 * j**2 * kp**2)) / (2 * j**2)) / math.tau


def spring_hz(k, j_arm): return math.sqrt(k / j_arm) / math.tau      # motor held still
def damping(kp, kd, j): return kd / (2 * math.sqrt(kp * j))           # rigid joint
def matched(kp, j): return 1.4 * math.sqrt(kp * j)                    # the kd for a rigid damping ratio of 0.7
def real_arm(torque=data.G, reach=.4): return torque / G0 * reach    # all mass at the hand: the most this reach can have


def ring(kp, kd, k, j_arm, j_rotor):
    """Hz and damping ratio of the arm's slow swing: rotor held by kp and kd, arm on the gear spring k."""
    s = np.roots([j_rotor * j_arm, kd * j_arm, j_rotor * k + j_arm * (kp + k), kd * k, kp * k])
    s = min((complex(x) for x in s if x.imag > 1e-6), key=abs); return abs(s) / math.tau, -s.real / abs(s)


def gains():
    """What the simulated drive is really given, turned back to the joint: never typed in twice."""
    j = data.heavy()['joint']; c = j['conf']; n2 = j['gear']['ratio']**2
    return c['servo.pid_position.kp'] / math.tau * n2, c['servo.pid_position.kd'] / math.tau * n2


def rows():
    kp, kd = gains(); arm = real_arm(); rotor = data.J_ROTOR * data.RATIO**2; j = arm + rotor; loop = crossover_hz(kp, kd, j)
    return [dict(gear=name, k=k, loop_hz=loop, spring_hz=spring_hz(k, arm), ratio=spring_hz(k, arm) / loop, rigid=damping(kp, kd, j),
                 now=ring(kp, kd, k, arm, rotor)[1], more=ring(kp, matched(kp, j), k, arm, rotor)[1]) for name, k in GEARS]


def line(r): return f"| {r['k']:,.0f} N·m/rad, {r['gear']} | {r['loop_hz']:.1f} Hz | {r['spring_hz']:.1f} Hz | {r['ratio']:.2f} | {r['now']:.2f} | {r['more']:.2f} | {'enough' if r['ratio'] >= ENOUGH else 'measure first'} |"


if __name__ == '__main__':
    print(*map(line, rows()), sep='\n'); print(f"rigid damping ratio {rows()[0]['rigid']:.2f}")
```

### Edit B. New file `independent/commercial/tests/test_loopspeed.py`

See part 3.

### Edit C. `topics/PACKAGE.md:148`

- **Old:** `Damping ratio 0.7 | structs.h:711-715 |`
- **New:** `Damping ratio 0.7 for the light arms in our models. A real arm on the heavy joint rings more. Measure the gear before changing it: see [loop speed](#loop-speed-beside-gear-spring-speed) | structs.h:711-715 |`

The value 0.4787 stays. `tests/test_package.py` compares the values, not this reason.

### Edit D. `topics/PACKAGE.md`, new section just before line 159

- **Find:** `### Why 47.8 V`
- **Insert above it:**

```markdown
### Loop speed beside gear-spring speed

**Measure the heavy joint's gear stiffness before you change `kp` or `kd`.** The control loop is nearly as fast as the gear spring, and a real arm rings more than our simulated one. *Added 2026-12-23. Hand sums on estimated inputs, not measurements.*

The joint is the 15:1 bench joint with a real arm: 17.3 N·m from a weight 0.4 m out is 0.70 kg·m², not the 0.18 our simulations used. The drive has 400 N·m/rad and 15.5 N·m·s/rad at the joint. *Damping ratio*: 0.7 overshoots a little, 0.2 rings for several swings.

| Gear stiffness | Loop | Gear spring | Spring ÷ loop | Arm's damping ratio | With `kd` at 25.5 | Verdict |
|---|---:|---:|---:|---:|---:|---|
| 640 N·m/rad, kit, aluminium shaft, low case | 4.2 Hz | 4.8 Hz | 1.15 | 0.23 | 0.35 | measure first |
| 1,060 N·m/rad, short steel shaft, low end | 4.2 Hz | 6.2 Hz | 1.48 | 0.30 | 0.51 | measure first |
| 1,614 N·m/rad, the model's number | 4.2 Hz | 7.6 Hz | 1.83 | 0.34 | 0.60 | measure first |

- **We ask for a spring at least 2 times faster than the loop.** That factor is our choice.
- **Even a rigid gear gives 0.43 with this arm, not 0.7.** For 0.7 it needs 25.5 N·m·s/rad.
- **More damping would probably calm the arm, but we have not shown it.** The sum leaves out play, delay and speed noise. The noise grows 1.6 times with that `kd`.
- **Order of work:** fit the steel shaft, measure stiffness and play, then choose `kp` and `kd` together. A lower `kp` also slows the loop, but the arm then sags more.
- **The list above gives 14.9 at the joint, not 15.5,** because it leaves out the brake's rotor and uses 14:1. The loop is then 4.1 Hz.
- **Not covered:** friction, other poses and the other joints.

Program: `independent/commercial/studies/loopspeed/speeds.py`.
```

Check of the 14.9: 0.4787 ÷ 2π × 14² = 14.9. The page's own rule for 15:1 gives the same joint value.

### Edit E. `independent/commercial/studies/package/spec.py:51`

`settings.csv` is the file someone would load, so it must not keep the bare claim.

- **Old:** `'damping ratio 0.7', S + '711-715')`
- **New:** `'damping ratio 0.7 for the light model arms. A real arm on the heavy joint rings more. Measure the gear before changing it: PACKAGE.md, Loop speed', S + '711-715')`

Then run the command in that file's heading. It rewrites `settings.csv` and `spec.json`. **From this win, only the `reason` of `servo.pid_position.kd` may differ, once in each file.** Wins 3 and 12 also change `spec.py`. If they were applied without running the command, their changes appear too.

### Edit F. `topics/VIRTUALJOINT.md:293`

- **Find:** `**Real hardware behaviour.** Gear friction, play, stiffness, rotor inertia`
- **Add a new bullet below that line:** `- **How a real arm rings.** Our arm is too light for its load. By hand, a real one has a damping ratio of 0.23 to 0.34 on its gear, not 0.7, and the loop runs close to the gear spring ([both speeds](PACKAGE.md#loop-speed-beside-gear-spring-speed)).`

Win 5 adds a bullet above the same line. Both fit.

### Edit G. After A to F are done, the guide itself

**G1. `library/guide/FIELD-GUIDE.md:292`, rule 30.**

- **Old:** `**Our status: missed.** By hand with the real 0.705 kg·m² arm`
- **New:** `**Our status: printed, not yet met.** By hand with the real 0.705 kg·m² arm`

**G2. `library/guide/FIELD-GUIDE.md:300`, rule 31.** Its present reason is the one that failed.

- **Old:** `**Do not simply raise it:** the right Kd, 25.5 instead of 15.5 N·m·s/rad, also lifts crossover from 4.2 to 5.4 Hz, above the aluminium shaft's 4.8.`
- **New:** `**Measure before raising it:** 25.5 instead of 15.5 N·m·s/rad lifts crossover from 4.2 to 5.4 Hz, above the aluminium shaft's 4.8. An ideal two-mass sum still says it calms the arm, from 0.23 to 0.35, but leaves out play, delay and noise.`

**G3. `library/guide/EASY-WINS.md:92`.**

- **Old:** `- **So do not raise Kd on that shaft.** The value`
- **New:** `- **So measure before raising Kd on that shaft.** An ideal sum says more Kd calms the arm, but it leaves out play, delay and noise ([win 10](apply/win-10.md)). The value`

### Searched for contradictions

I searched the project's pages, programs and library, without vendor and build folders, for the damping claim, 15.5, 25.5, 640, 1,614 and "loop speed".

| Place | Says | Action |
|---|---|---|
| `joint/outside/data.py:21, 31` | 0.18 kg·m²; Kd worked out from it | **Leave.** The locked prediction uses it. See part 4 |
| `studies/package/spec.py:26` | "damping ratio 0.7" in a function's note | Leave. True for the inertia it is given |
| `studies/stepping/__init__.py:85` | Same method, light arm, walking joints | Leave. It describes runs already made |
| `studies/robotpack/pack.py:79`, `studies/recover/robot.py:78` | Scale Kd by the root of the Kp change | Leave. Same reason |
| `docs/independent-commercial/PROTECTION.md:158-159` | Older gains, 39.3 and 1.29 | Leave. The page says they belong to 8:1 joints |
| `topics/PACKAGE.md:147` | Ankle Kp 600 with `kd` 0.586 | Leave. **Not checked against its spring** |
| `topics/BENCHDAY.md:82` | Stiffness passes from 650 N·m/rad | Leave. It is a mark for a healthy gear, not a tuning limit |
| `topics/TORQUECELL.md:105` | Resonance 175 Hz, for an assumed very stiff gear | Leave |
| `library/specs/virtual-joint-two.md:344` | Asks whether Kd 25.6 is the right choice | Leave. It is the same open question |
| `library/guide/apply/win-20.md`, part 3 | Its real-arm runs use Kd 25.5 | Leave. It sets Kd in the open |
| `library/guide/control.md`, section 5 | 8.9 against 15 Hz | Leave as a dated note. The field guide already corrects it |
| `library/guide/CHECK-USE.md:113`, `EASY-WINS.md:171` | "Do not raise Kd on that shaft" | Leave as dated review records |

## 3. The failing test to write first

**In words.** Give the calculator the inputs and demand the hand results within 1%, or 2% for the ringing. Demand that leaving the rotor out is noticed. Demand that the page shows exactly what the program prints. Demand that the drive's Kd is still 15.5, so that a later change of arm cannot raise it silently.

**Before edit A it fails** because the module does not exist. After A, only the page test should fail. After D, all should pass.

Not run:

```python
"""Loop speed beside gear-spring speed: hand sums, and the page. SPDX-License-Identifier: MIT"""
import unittest
from pathlib import Path
from independent.commercial.studies.loopspeed import speeds as s
PAGE = Path(__file__).resolve().parents[3] / 'docs/independent-commercial/topics/PACKAGE.md'


class ByHand(unittest.TestCase):
    def near(self, a, b, share=.01): self.assertAlmostEqual(a, b, delta=share * b)

    def test_the_loop(self):
        """x = (241.5 + sqrt(58305 + 443637)) / 1.386 = 685; sqrt = 26.2 rad/s = 4.17 Hz"""
        self.near(s.crossover_hz(400., 15.54, .8326), 4.17)

    def test_more_damping_makes_it_faster(self): self.near(s.crossover_hz(400., 25.55, .8326), 5.38)

    def test_the_spring(self):
        for k, hz in ((640., 4.80), (1060., 6.17), (1614., 7.62)): self.near(s.spring_hz(k, .7046), hz)

    def test_a_forgotten_rotor_is_noticed(self):
        """Arm alone gives 4.67 Hz, 12% too fast. The 1% tolerance must catch it."""
        self.assertGreater(s.crossover_hz(400., 15.54, .7046), 4.17 * 1.05)

    def test_rigid_damping_ratio(self): self.near(s.damping(400., 15.54, .8326), .426)

    def test_the_ringing(self):
        """640 today: (s2 + 8.96 s + 370.8)(s2 + 112.45 s + 7656); sqrt(370.8) = 19.26 rad/s = 3.07 Hz; 8.96 / 38.5 = 0.233"""
        for k, kd, hz, z in ((640., 15.54, 3.07, .233), (640., 25.55, 3.57, .351), (1060., 15.54, 3.27, .298), (1060., 25.55, 3.86, .509), (1614., 15.54, 3.36, .340), (1614., 25.55, 3.80, .600)):
            with self.subTest(k=k, kd=kd): a, b = s.ring(400., kd, k, .7046, .1280); self.near(a, hz, .02); self.near(b, z, .02)

    def test_a_very_stiff_gear_is_the_rigid_joint(self): self.near(s.ring(400., 15.54, 1e6, .7046, .1280)[1], .426)

    def test_the_drive_still_has_the_kd_we_printed(self):
        """If someone corrects the arm in data.py, its formula raises Kd to 25.5 by itself. That must not pass unseen."""
        kp, kd = s.gains(); self.near(kp, 400.); self.near(kd, 15.54)


class Page(unittest.TestCase):
    def test_every_row_is_on_the_page(self):
        t = PAGE.read_text()
        for r in s.rows():
            with self.subTest(r['gear']): self.assertIn(s.line(r), t)
```

**Then run:** this suite, `tests/test_package.py`, `tests/test_documents.py` and `tests/test_joint_all.py`. The second checks the settings, the third the new links, the fourth the virtual joint page. By reading, I found no check in them that these edits break. The new link names match the rule in `test_documents.py`.

**What the test does not cover:** whether an ideal spring and two masses describe the real joint. It checks arithmetic and wording only.

## 4. What could go wrong, and how to undo it

- **Leaving Kd alone has a price.** A real arm would ring at 0.23 to 0.34. The watching board's limits were tuned on a calmer joint, so a healthy arm may trip it more often. *Not simulated.*
- **Raising Kd without a test has one too.** Play, delay and noise could undo the gain. The board's limits were also tuned at 15.5.
- **Wins 5 and 10 meet in `data.py`.** Line 31 works Kd out from the arm. [Win 5](win-05.md) adds `heavy(load=...)`: any real arm then gets Kd 25.5 by itself, and its test expects that. This may prove right, but it is not today's drive setting. **So each run with a real arm must print the Kd it used.** To keep today's, pass `conf={'servo.pid_position.kd': 0.434}` (15.54 ÷ 225 × 2π). Our test sees only the default arm.
- **The sums may be read as stability limits.** They are not. They leave out delay, play, friction and noise.
- **The factor 2 may be too strict.** To reach it at a rigid damping ratio of 0.7 with the 6.2 Hz steel shaft, by hand, Kp falls to about 131 N·m/rad and Kd to about 14.6. One leftover N·m then moves the hand 3.0 mm instead of 1.0 mm.
- **Exact rows on a page break easily.** A new input fails the page test. That is intended: copy the printed rows, do not loosen the test.
- **Undo:** delete the two new files, remove the new section and bullet, and restore the old texts in edits C, E and G. Then rerun the `spec.py` command. No drive setting changes, so nothing else depends on it.

## 5. The owner's decision

**Shall we keep Kp and Kd on the heavy joint where they are until its gear stiffness and play have been measured? Yes or no.**

Advice: yes. It costs nothing now, because nothing is built. The price is a joint that probably rings more than our simulations show. Run the card below before choosing new values.

## 6. What stays unproven until hardware

- **The gear's stiffness.** We have no published figure for this kit. It decides every ratio above.
- **The arm's inertia.** No arm has been drawn. 0.705 kg·m² is the upper end for 0.4 m.
- **The rotor's inertia,** which is estimated from motor weight and size.
- **How much the joint really rings.** Friction may calm it and play may worsen it.
- **Whether a factor of 2 is useful.** A bench sweep of the finished joint would show it.
- **Every other joint.** No row was printed for the arm joints, ankle or leg.

### Experiment card

- **Question:** does raising Kd to 25.5 help or hurt a real arm on a soft gear with play?
- **Why it matters:** the ideal sum says it helps. The rule about loop speed suggests caution.
- **Method:** the simulated bench joint, Kd set through `conf`, with a 0.705 kg·m² arm, stiffness 640 and 1,614 N·m/rad, and play of 0 and 35 mrad. Try Kd 15.5 and 25.5 with Kp 400. Give one small step, log arm and motor angles, and count false stops.
- **Expected by hand, without play or friction:** at 640 the arm swings at 3.1 Hz and each full swing is 22% of the last. With Kd 25.5 it is 3.6 Hz and 9%.
- **Would change our minds:** with play, the arm settles clearly faster at 25.5 on both gears and causes no more false stops. Then raise Kd. If it settles slower or buzzes, keep 15.5 and lower Kp.
- **Load:** light, eight short runs. **Priority:** high, because wins 5 and 20 already use 25.5. Do it after win 5 has added a real arm.

## Changed after attack

| Attack | Result |
|---|---|
| Does a higher Kd really hurt on a soft gear? | **No, not in an ideal sum.** The first version compared a rigid loop with a spring and warned against 25.5. With the spring in the sum, damping rises from 0.23 to 0.35 at 640. The message, table, program, tests and card were changed |
| Is 0.43 the arm's damping? | Only for a rigid gear. With the spring it is 0.23 to 0.34 |
| Does the source support the rule? | Yes for direction. The page also says the motor side decides the tuning when the sensor is there. That limit is now stated |
| Are the numbers right? | Every rigid sum was repeated and holds: 4.17, 5.38, 4.80, 6.17 and 7.62 Hz; ratios 1.15, 1.48 and 1.83; 14.9; 131 and 14.6 |
| Do the edits apply? | The old texts for C, D, E, F and G1 were each found once. "Paths without a folder" was unclear and is now spelled out |
| Does it break a locked result? | No, by reading. The locked prediction does not list `studies/package/spec.py`, and `studies/package/inputs.json` does not either |
| Did it miss a place? | Yes: field guide rule 31 and EASY-WINS repeat the failed reason. Edits G2 and G3 are new |
| Would the test block good news? | Yes. It demanded that every ratio stay under 2, so a measured stiff gear would have failed. Removed |
| Does it make the joint less safe? | No setting changes. But calling 25.5 dangerous could have kept a ringing arm. Both risks are now stated |
