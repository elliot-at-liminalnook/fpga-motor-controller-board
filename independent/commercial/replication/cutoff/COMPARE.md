# Cut-off times: the blind answer against ours

**The physics agrees. Our verdicts were too generous.** "Closed, at 5–50 ms" in MARKET.md is wrong: a 50 ms cut lets a stuck full-torque fault move the example leg about 19–20 degrees. In ARCHITECTURE.md the supervisor card's 8 ms claim fails when the heavy joint is lowering a load, and its 15 ms arm branch misses the replicator's arm limits. The replicator was wrong about two certificates and about one upper bound.

Motion results are **our simulation**, with synthetic joints from `revb/profiles.json` at `e77d0b55`. Nothing was measured. The degree and energy limits are the replicator's choices, not owner requirements. `docs/independent-commercial/PROTECTION.md` did not exist at 23:14 UTC on 2026-12-21, so it is not compared.

Safe torque off (STO) is a drive input that turns the power transistors off in hardware.

## Where both agree

| Quantity | Blind | Ours |
|---|---|---|
| Everest NET STO | under 4.8 ms | 4.8 ms |
| Capitan NET STO | under 5.1 ms | 5.1 ms |
| Pilz relay on emergency stop | 10 ms typical, 20 ms maximum (s4) | same (s3) |
| Contactor release | 10–12 ms | about 10 ms, partly the same file |
| ODrive clamp response time | not published | not published |
| Power returned by the leg at 60 A braking, 12 rad/s | model gives 250.2 W | 250.2 W |
| Residual fault | up to 180 electrical degrees | same |
| Supply cut alone is not a torque cut. STO does not hold a load or absorb energy | yes | yes |

## Different numbers that are both right

| Point | Blind | Ours | Reason |
|---|---|---|---|
| Synapticon Circulo | 7 or 14 ms by input, 10 ms by network | 10 ms | Blind read the Safe Motion version, we read the plain one |
| Denali | 25 ms | 9.5 ms | Denali Safe NET against Denali NET |
| TI TPS4811 switch | 5 µs | 1 µs | Enable pin against input pin, both maxima, SLUSEE5E p. 10 |
| Leg supply rise | 1.9 ms | 0.35 ms | 165 W from 48 to 60 V, against 250.2 W from 50.4 to 54 V. Our case takes 1.22 ms from 48 to 60 V |
| maxon EPOS4 STO | not certified | 60/20 STO certified | The support article speaks of EPOS4 in general. The feature chart marks only the 60/20 (order 894249) as certified |

## Disagreements

**1. Is 5–50 ms good enough? Blind is right.** We never set a deadline. Re-run with a stuck full-torque fault:

| Cut after | Arm, extra travel | Leg, extra travel |
|---:|---:|---:|
| 4.8 ms | 0.2° | 0.2° |
| 10 ms | 0.7–0.9° | 0.7–0.8° |
| 50 ms | 18–22° | 19–20° |

The Nanotec at €316 is the 50 ms drive. Its 25.5 A crest peak is also below the arm's 30 A.

**2. Certification. Neither side was fully right.** Both quoted Novanta's "pending" notes correctly, but the notes are out of date: Novanta's certificate pages link TÜV Rheinland certificates. We read the certificates and their revision lists.

| Drive | Certificate | Valid until | Who was wrong |
|---|---|---|---|
| Everest NET, XCR (EVE) | 01/205/5800.01/25 | 2030-10-07 | Blind said NET pending |
| Everest S NET, XCR (EVS), the ones we priced | 01/205/5974.00/24 | 2029-09-26 | Nobody. Our "certified" stands |
| Denali NET | 01/205/5976.00/24 | 2029-09-26 | We said pending |
| Denali Safe NET | 01/205/6022.00/25 | 2030-05-06 | Blind said pending |

They cover listed hardware versions only, so a buyer must check the version.

**3. The supervisor card's "about 8 ms". Blind's mechanism is right.** Lowering its load at 12 rad/s, the leg returns 165 W. Into our 1.5 Ω drain resistor that settles at sqrt(165 × 1.5) = 15.7 V, above the 5.4 V at which the gate driver stops. The torque does not end. The threshold is about 3.6 rad/s when lowering 17.28 N·m, not 7.3 rad/s. Our 7.3 covers only a motor feeding the supply passively through its diodes.

The brakes may not drop either. The Mayr brakes need only 8 V to stay open (B.8981.EN p. 15), and our brake supply is fed after the cut. Whether it would fall far enough at 15.7 V is **unverified**.

**4. The arm branch at 15 ms. Blind is right.** It misses 6.9 ms (energy) and 10.8 ms (1 degree). The fault would add 3.8–4.5 rad/s and 1.6–2.0°. This is the resistor-only time. A drive that is pushing hard empties its own capacitors sooner.

**5. "Adds 1.4 rad/s to the heavy joint". Ours is wrong.** It leaves out gravity, which helps the fault: (34.56 + 17.28) / 0.2 × 8 ms = 2.07 rad/s. Without gear loss it is 2.2.

**6. The certified drive's time in ARCHITECTURE.md. Ours is wrong.** The robot price uses the $797.90 Everest XCR, but 4.8 ms belongs to the NET. The XCR page (`evs-xcr/safe-torque-off-sto`) says 6.3 ms. Our 8 ms also includes 1 ms to notice a dead supervisor, and the drive's figure includes no detection.

**7. How long capacitors can push. Ours is right.** Blind says "up to 45 ms", but that is a finger spinning up freely, which uses energy faster. A **stalled** finger at 2 A drains 470 µF from 37.8 to 5.4 V in 157 ms, as we said. Blind's own 24 V and 1,730 µF case, stalled, takes 196 ms.

**8. Cheapest and slowest certified drive. Blind missed it.** It has no Nanotec entry.

## Weak points in the blind verdicts

- **Circulo on the arm.** The 0.25 ms miss assumes no gear loss. With the profile's 80% efficiency the energy limit is 8.2 ms and Circulo's 7 ms input passes by about 1 ms. Call it undecided.
- **Everest NET on the finger at 1 degree.** It misses by 0.7 ms without gear loss and passes by 0.1 ms with the profile's 70%. That leaves no useful time for detection, so "too slow" still holds in practice.
- **Brake travel.** Its 4.4° for a leg that simply loses torque uses the late end of the tolerance. At the nominal 20 ms, the size 80 brake gives 2.5°. The project's own model gives 1.88° (`docs/rev-c/SUPPORT.md`).

## Corrections our documents need

**MARKET.md**

| Now | Replace with |
|---|---|
| "Four are certified, have a public price and need no quote: Nanotec at €316, maxon at €453.78, and Novanta at $577.10 and $645.22." | "Five are certified, have a public price and need no quote: Nanotec at €316, maxon at €453.78, and Novanta at $479.33, $577.10 and $645.22." |
| "**It is slow.** Published reaction times run from under 4.8 ms to 50 ms." | "**Speed decides which joint it suits.** Published reaction times run from under 4.8 ms to 50 ms. In our simulation a stuck full-torque fault must end within about 7 ms on the arm and 11 ms on the leg, including detection. The €316 Nanotec takes up to 50 ms and is too slow for both." |
| Denali NET row: "STOA, STOB, certification pending" | "STOA, STOB, certified (TÜV 01/205/5976.00/24)" |
| "The tip moves 7.7 mm in 4.8 ms and 80 mm in 50 ms, before any coasting." | "At constant speed the tip moves 7.7 mm in 4.8 ms and 80 mm in 50 ms. A stuck full-torque fault on the example leg adds about 1 mm and 130–140 mm." |
| "**Closed**, at 5–50 ms. Not closed for cheap drives" | "**Closed for the leg** with drives of 10 ms or less, and **for the arm** only with the fastest, about 5–6 ms. **Not closed** for the finger's strict limits, for the 50 ms Nanotec, or for cheap drives" |
| "buy a certified STO drive, add a clamp and a brake." | "buy a certified STO drive that acts within about 6 ms (arm) or 10 ms (leg), and add an independent fault detector, a clamp and a brake." |

**STATUS.md**

| Now | Replace with |
|---|---|
| "What purchased robot drives still lack is a way to cut motor power that does not rely on their own processor." | "What the cheap robot drives still lack is a way to cut motor power that does not rely on their own processor." |
| "Drives with a certified one, called Safe Torque Off, start near €316. Their published delays are 4.8–50 ms, while" | "Drives with a certified one, called Safe Torque Off, start near €316, but that one takes up to 50 ms, too slow for the example arm and leg. The priced ones with a published delay under 10 ms start at $479 (5 A) and reach 45 A at $645. Meanwhile" |

**ARCHITECTURE.md**

| Now | Replace with |
|---|---|
| "With the resistor on, torque ends within about 8 ms on the heavy branch and 15 ms on the arm branch. The certified drive takes 4.8 ms." | "With the resistor on, torque ends within about 8 ms on the heavy branch and 15 ms on the arm branch, but only if no joint is feeding energy back. The 15 ms misses the arm's limit of about 7–11 ms. The certified drive priced here takes 6.3 ms after its input drops, plus the time to detect the fault." |
| "In those 8 ms, a drive stuck at full torque adds 1.4 rad/s to the heavy example joint." | "In those 8 ms, a drive stuck at full torque, helped by gravity, adds about 2.1 rad/s to the heavy example joint." |
| "A heavy joint turning faster than about 7.3 rad/s generates enough voltage to keep its gate driver awake after the cut. It can keep control until it slows. The brake must handle that case." | "A heavy joint lowering its load faster than about 3.6 rad/s returns enough power to keep its gate driver awake after the cut, even with the resistor on. At 12 rad/s the rail stays near 16 V and torque does not end. The brakes need their own switch-off, because 8 V is enough to hold them open. Above roughly 7.3 rad/s, ignoring diode losses, this happens even without active braking." |
| "about 20 ms, set by the brake" | "about 20 ms, set by the brake. The heavy joint falls about 2–4° before it stops if torque is simply lost, and about 11° after 8 ms of stuck full torque" |

`architecture/supervisor.py` needs the same three fixes: gravity in `added_joint_speed_rad_s`, 6.3 ms for `sto_s`, and a lowering case in `bus()`.

## Still open

- Fault detection time. It must fit inside every margin above.
- Whether 1 degree or doubled energy is the right limit. That is a robot decision.
- Real capacitance, gate-driver cut-out voltage and brake drop-out voltage on the rail.
- maxon 60/20 STO reaction time, and the AMC, Copley and Elmo times.
- Shorted transistors. STO cannot stop them, and neither side simulated them.
- A finger remedy. Neither side tested limiting current, supply power or gearing.

## Sources and checks

Certificates were opened on 2026-12-21 from the "Declarations & Certifications" page of each product at `drives.novantamotion.com`. First 16 digits of each SHA-256: EVE `24793732d34afcdf`, EVS `4050ffefd81f2ff3`, Denali `56fad59a8ac669e3`, Denali Safe `b8413b284e18d937`. Copies were kept outside the repository. The Capitan revision list link returned 404, so its status rests on its manual ("after STO certification approval").

The replicator's 13 tests pass. The block below repeats every new number here. It fails if one moves by more than 3%. From this folder, run `sed -n '/^import math/,/^print/p' COMPARE.md | ../../bin/light python3 -B -`.

```python
import math, sys; sys.path.insert(0, '.')
from model import *
J=joints(); F,A,H=J['P'],J['arm'],J['H']
def ok(name,got,want): print(name,round(got,3)); assert abs(got/want-1)<.03,(name,got,want)
def fault(j,s,eta): _,w,x=runaway(j,j['peak'],0.,lambda t,w,x:t>=s,eta); return w,math.degrees(x)
for j,s,lo,hi in((A,.0048,.17,.20),(H,.0048,.17,.18),(A,.01,.73,.86),(H,.01,.74,.80),(A,.05,18.29,21.72),(H,.05,18.56,19.93),(A,.01501,1.64,1.95)):
    ok(j['name']+f' {s*1e3} ms deg, gear loss',fault(j,s,j['eff'])[1],lo); ok('  no loss',fault(j,s,1.)[1],hi)
ok('arm speed added, 15 ms',fault(A,.01501,.8)[0],3.83); ok('  no loss',fault(A,.01501,1.)[0],4.54)
ok('leg speed added, 8 ms',fault(H,.008006,.9)[0],2.07); ok('  no loss',fault(H,.008006,1.)[0],2.23)
stall=lambda I,C,V1,V0:.5*C*(V1**2-V0**2)/(1.5*F['R']*I*I)*1e3
ok('finger stalled ms, ours',stall(2,470e-6,37.8,5.4),157); ok('finger stalled ms, blind case',stall(2,1730e-6,24,10),196)
P=lambda w:17.28*w-1.5*H['R']*27**2                       # watts returned while lowering 17.28 N m at 27 A
ok('leg rail with 1.5 ohm at 12 rad/s, V',math.sqrt(1.5*P(12)),15.7)
ok('lowering speed that holds 5.4 V, rad/s',(5.4**2/1.5+1.5*H['R']*27**2)/17.28,3.6)
ok('48 to 60 V at 250.2 W, ms',.5*470e-6*(60**2-48**2)/250.2*1e3,1.22)
ke=lambda j:runaway(j,j['peak'],j['speed'],lambda t,w,x:w>=2**.5*j['speed'],j['eff'])[0]*1e3
ok('arm energy limit with gear loss, ms',ke(A),8.15)
ok('finger 1 deg with gear loss, ms',runaway(F,5,0.,lambda t,w,x:x>=math.radians(1),.7)[0]*1e3,5.16)
ok('leg drop, size 80, 20 ms, deg',math.degrees(drop(17.28,.2,0.,None,.02,28.8)[0]),2.48)
w,x=fault(H,.008006,.9); ok('leg, 8 ms fault then size 80 brake, deg',x+math.degrees(drop(17.28,.2,w,None,.02,28.8)[0]),11.0)
print('all within 3%')
```
