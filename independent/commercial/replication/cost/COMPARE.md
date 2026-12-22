# The two cost studies agree once cooling, capacitors and protection match

> **Written against the first version of `architecture/model.py`.** That model has since taken in the main corrections below, so the script at the end no longer prints the numbers quoted here. Current totals are in [ARCHITECTURE.md](../../../../docs/independent-commercial/ARCHITECTURE.md): lean custom cards save $369 per robot at 100 robots with a shared stop, or $427 with a stop on every joint, and pay off after about 1,100 or 910 robots. The text below is kept as the record of the comparison.

**Our 600-robot break-even against moteus is not robust. It comes from two lines charged only to the bought drives: a fan and extra supply capacitors.** With equal cooling it moves to about 1,100 robots. If the bought drives also need no extra capacitors, custom never repays its engineering.

**Our headline comparison is also unequal.** It sets $22,477 custom cards with protection on every motor against bought systems with protection per power branch. Give moteus the same protection on every motor and it costs about $23,300 for one robot, slightly more than custom.

Both studies still agree on the main result: cheap actuators with the drive built in beat custom boards, and cost alone does not justify a custom drive. All totals are **estimates**. Neither side has a quote for a board or a source for engineering hours.

"Ours" is `docs/independent-commercial/ARCHITECTURE.md` and `architecture/model.py` (pin `b4a9646`). "Blind" is the `model.py` in this folder (pin `e77d0b5`). Both reuse the project's card parts and block allowances, so agreement on card cost is not independent evidence.

## Matched numbers, 24 joints

A positive gap means moteus costs more than custom, per robot at 100 robots. Break-even uses each study's own extra one-off cost.

| Definition | Our gap | Our break-even | Blind gap | Blind break-even |
|---|---:|---:|---:|---:|
| Shared protection, as each published it | $651 | 600 | −$27 | never |
| Shared, equal cooling, extra capacitors on moteus | $369 | 1,100 | $318 | 1,300 |
| Shared, equal cooling, no extra capacitors | −$18 | never | −$27 | never |
| Protection on every motor, as each model stands | $1,138 | 350 | $762 | 330 |
| Protection on every motor, equal cooling | $856 | 460 | $762 | 330 |

- "Never" means not within 5,000 robots (ours) or 10,000 (blind).
- Our two protection-on-every-motor rows are new. They put the project's adapter on moteus inside our model.
- The last row uses $390,000 extra one-off cost for ours and $251,000 for blind, because blind charges the buyer about $144,000 to develop the adapter. With $251,000, ours gives 300.
- Blind reports 355 rather than 330 because it tries order sizes in 12% steps.

## Who is right, point by point

| Point | Blind | Ours | Verdict |
|---|---|---|---|
| Heavy-joint cooling | Same allowance on both sides | $32 fan on moteus only | **Blind.** `ROBOT-BILL.md:54` at `e77d0b5` says the custom budget has "no active fan" and does not establish the thermal path |
| Extra capacitors | None on moteus, though its custom cards carry them | $20 on each loaded moteus | **Unsettled.** Ours follows the project's adapter. Our own clamp check uses 470 µF, not this bank |
| Arm drive, moteus r4.11 | Warns about voltage | "cover this arm" | **Blind.** See below |
| Swap x1 for r4.11 | $570 per robot at 100 | "about $630" | **Neither exactly.** Published price steps give $488 for one robot and $616 at 100, before spares and shipping |
| Brakes with integrated actuators | Left out as common to all | $2,440 more, because they move to the joint output | **Ours.** The cost is not common. It halves blind's gap but does not reverse it |
| Integrated actuators | Heavy joint $225–799 | RobStride only | **Both, for different products.** With CubeMars at $99.90, $398.90 and $798.90, custom wins from about 66 robots in our model and 170 in blind's |
| Certified stop on a heavy joint | None among the drives it priced. Capitan is too small | Everest: 45 A, 60 A for 1 s, SIL 3 | **Ours.** Blind missed Everest, which is in the same capture folder |
| $100,000 repaid at 57 robots | 131, or 75 with x1 arms | 57 reproduced | **Both.** 57 is correct arithmetic on the project's inputs. Using r4.11 arms there gives 88, and equal cooling 120 |
| Extra one-off cost | $389,000 shared, $251,000 per motor | $390,000 | **Not confirmed.** The match is a coincidence of two guesses: 3,000 hours plus 30% upkeep against 2,500 plus 900 |
| "The notes price no custom cooling" (blind README) | Stated | – | **Too strong.** The project prices $216 of heat plates for custom, but no fan |

**r4.11 voltage.** The maker lists 44 V as the *absolute maximum* ([hardware page](https://mjbots.github.io/moteus/reference/hardware/), stored copy). A charged nine-cell pack is 37.8 V. That leaves 1.8 V above our simulated 42.2 V clamp peak and 0.5 V above the project's 43.5 V late trip. It fails the project's 50 V screen. Current and power do fit: by hand, the arm's 30 A peak needs about 195 W (135 W winding, 60 W shaft) against 400 W allowed at 38 V and above.

## Corrections our documents need

Checked 2026-12-22 04:33 UTC: the CLAIMS.md and MARKET.md items (9 to 11) are applied. ARCHITECTURE.md has been rewritten since, so its line numbers below no longer match.

**ARCHITECTURE.md**

1. Line 3: "The project's custom cards, protected as costed, come to about $22,500 on the same basis."
   Replace: "The project's custom cards come to about $22,500, but they put protection on every motor. moteus with the same protection comes to about $23,300. With one shared card per branch, custom is about $18,900."
2. Line 5: "The clear saving comes from actuators sold with the motor, gears and drive in one housing."
   Replace "actuators" with "low-priced actuators such as RobStride", and add: "At CubeMars list prices the saving disappears."
3. Line 44: "Its limits, 12 A bare, 100 A peak and 10–44 V, cover this arm. That saves about $630 per robot."
   Replace: "Its current limits cover this arm. Its 44 V is an absolute maximum, only 1.8 V above our simulated clamp peak, and it fails the project's 50 V screen. It saves about $490 on one robot and $620 each at 100, if the voltage is accepted."
4. Line 46, the sentence starting "Not charged: engineering inside the robot price": add "or active cooling for the heavy custom card".
5. Line 65: "By the tenth robot, moteus wins only 12% of draws."
   Add: "That charges a fan and extra capacitors only to moteus. With equal cooling it wins 24%. Without the extra capacitors too, it wins 49%."
6. Line 130: "| $390,000, our likely value | 600 | 60 | never |"
   Change 600 to "1,100 with equal cooling, never without extra capacitors". In the same column, $25,000 becomes 69 and $100,000 becomes 270 with equal cooling. The certified-drive column was not rechecked.
7. After line 132, add: "If every motor needs its own protection, custom repays in roughly 300–500 robots."
8. Section 5, arm row: list the r4.11 voltage margin as a weakness of the second choice.

**CLAIMS.md**

9. Line 7: "Take the adapters away and the bought drives cost $2,124 less per robot."
   Add: "That is not a fair comparison, because the custom card keeps the same functions." ARCHITECTURE.md already says this. CLAIMS.md line 7 does not.
10. Line 51: "| Robots to repay $100,000 | 57 | 57 | Exact | 56 falls $1,388 short |"
    Add to the note: "Depends on x1 arms and a fan charged only to the bought side. 120 with r4.11 arms and equal cooling."

**MARKET.md**

11. Line 3: "Novanta at $577.10 and $645.22."
    Add: "The SPI-only CORE versions list at $427.53 and $616.56. We read the safety manual for the NET versions only."

## What decides the answer

1. **Is a cheap integrated actuator an acceptable joint?** If yes, buy it. Both studies agree.
2. **If not, does every motor need its own protection, or is one card per branch enough?** Per motor, custom can repay in the hundreds of robots. Shared, it takes over 1,000 or never.
3. **Then: does a bought drive need extra capacitors, and does the custom heavy card need a fan?** These small lines decide the shared case. Neither has been measured.

## Not settled

- Engineering hours. No source on either side.
- r4.11 quantity prices. Ours ($86 and $78) came from a search listing. The shop refused again today (429). Blind assumed $89.
- Import duty, custom board yield and field failures.
- Whether an integrated actuator matches in force control, heat or life.
- The certified-drive and 48-joint results. Blind did not study them.

## Reproduce

Written 2026-12-21 23:15 UTC. From `independent/commercial`, this runs the script below:

    sed -n '/^```python/,/^```$/p' replication/cost/COMPARE.md | sed '1d;$d' | bin/light python3 -B -

```python
import sys, random, importlib.util
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
O = load('ours', 'architecture/model.py'); T = load('blind', 'replication/cost/model.py')
L, M, R = O.LIKELY, T.MODE, O.robot
def tie(gap, extra, top=10000):
    for n in (*range(1, 101), *range(110, 1001, 10), *range(1100, top + 1, 100)):
        if n * gap(n) >= extra: return n
fan = lambda p: 8 * p['fan'] * p['landed']
bank = lambda p: 16 * p['bank'] * (1 + p['spares']) * p['landed']
lean = lambda n, p=L: R('moteus', '24', n, p)['total'] - R('custom lean', '24', n, p)['total']
def blind(level, other='moteus', x=M): return lambda n: T.recurring(other, level, n, x)[2] - T.recurring('custom', level, n, x)[2]
def each(n):   # moteus with the project's adapter on every motor, in our model
    r, c = R('moteus', '24', n), R('custom as costed', '24', n); k = 'supervisor cards and clamps'
    a = O.near({f'{q}x24': v['adapter_each'] for q, v in O.A['as_costed'].items()}, n, 24)
    d = (24 * a + c[k] - r[k]) * (1 + L['spares']) - 24 * L['adc'] - 6 * L['hub']
    return r['total'] + d * L['landed'], c['total']
per = lambda n: each(n)[0] - each(n)[1]
def show(name, gap, extra, top): print(f'{name:44s} gap at 100 {gap(100):7.0f}  tie {tie(gap, extra, top)}')
fx = lambda level: T.fixed('custom', level, M) - T.fixed('moteus', level, M)
show('ours shared, published', lean, 390000, 5000)
eq = lambda n: lean(n) - fan(L); no = lambda n: eq(n) - bank(L)
show('ours shared, equal cooling', eq, 390000, 5000); print('  extra 25k, 100k:', tie(eq, 25000), tie(eq, 100000))
show('ours shared, equal cooling, no capacitors', no, 390000, 5000)
b = blind('basic'); show('blind shared, published', b, fx('basic'), 10000)
show('blind shared, capacitors added', lambda n: b(n) + 320 * (1 + M['spare_frac']), fx('basic'), 10000)
show('ours per motor', per, 390000, 5000)
show('ours per motor, equal cooling', lambda n: per(n) - fan(L), 390000, 5000)
show('ours per motor, equal cooling, blind one-off', lambda n: per(n) - fan(L), fx('full'), 5000)
show('blind per motor', blind('full'), fx('full'), 10000); print('one robot, moteus and custom per motor:', each(1))
rng = random.Random(20261221); D = [O.draw(rng) for _ in range(2000)]; g = [(lean(10, p), p) for p in D]
print('moteus cheaper at 10 robots:', [sum(f(a, p) < 0 for a, p in g) / 2000 for f in
      (lambda a, p: a, lambda a, p: a - fan(p), lambda a, p: a - fan(p) - bank(p))])
t = lambda k, q: O.TIER[k][2 if q >= 100 else 1 if q >= 10 else 0]
swap = lambda n: t('x1', 16 * n) * 16 - 8 * t('r4', 8 * n) - 8 * t('x1', 8 * n)
A = {f'{q}x24': v for q, v in O.A['as_costed'].items()}; pj = lambda n: O.near(A, n, 24)['buy'] - O.near(A, n, 24)['region']
print('r4.11 swap at 1 and 100:', swap(1), swap(100), ' project 100k tie:', tie(pj, 1e5), tie(lambda n: pj(n) - swap(n), 1e5), tie(lambda n: pj(n) - swap(n) - 256, 1e5))
print('smart less custom at 10, ours and blind:', R('smart', '24', 10)['total'] - R('custom lean', '24', 10)['total'], blind('basic', 'smart')(10))
X = dict(M, smart_P=99.9, smart_arm=398.9, smart_H=798.9, import_smart=0); Q = dict(L, rs00=99.9, rs02=398.9, rs03=798.9)
print('CubeMars prices, tie, ours and blind:', tie(lambda n: R('smart', '24', n, Q)['total'] - R('custom lean', '24', n, Q)['total'], 390000),
      tie(blind('full', 'smart', X), T.fixed('custom', 'full', X) - T.fixed('smart', 'full', X)))
```

The matched script is a recalculation of both models, not new price evidence. Our 22 architecture tests and blind's 4 checks passed today.
