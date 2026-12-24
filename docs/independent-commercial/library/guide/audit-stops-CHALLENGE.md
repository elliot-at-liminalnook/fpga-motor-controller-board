# Second audit: which labels in the stop and brake audit hold up?

**18 of the 22 labels stand and 4 change. My count is 8 already known, 13 worth checking and 1 genuinely new. The [first audit](audit-stops.md) had 10, 9 and 3.**

- **Two "new" findings are known methods applied to a new board.** VESC, another open drive, ships a processor watchdog that is fed only while its other tasks run. LinuxCNC, a machine-tool controller, documents a heartbeat output for outside hardware.
- **Two "already known" results do not follow from the hand sum given for them.** These are the current check and the fault tree.
- **The main brake rule is too kind.** A late brake costs more than hand speed × time, because the load gains speed while it falls. With our brakes the true cost is 1.4 to 1.8 times that.
- **Six related studies were in no audit.** Four of them mostly repeat known rules.

2026-12-23. Reading and hand sums only; nothing was run or measured. All project numbers are **our simulation** or our estimates. I read the opening summary of all 22 pages and searched the rest for the numbers I needed. I did not read every line.

**Labels**, as in the first audit: *already known* = an opened source or a short sum gives the main result. *Worth checking* = the principle is known, but not the number on our design. *Genuinely new* = no published answer found.

## The four changed labels

| Study | First audit | Now | Evidence | Confidence |
|---|---|---|---|---|
| [WATCHDOG](../../topics/WATCHDOG.md) | New | **Worth checking** | VESC starts the chip's watchdog and feeds it only if its motor and bus tasks have both reported [1]. It also slows the watchdog before it writes settings [1][2]. Our page itself has a section on VESC's watchdog; the first audit did not mention it. New are only the facts about moteus: the settings list holds the main loop for up to 12 ms, and the repaired patch acts in 0.2 ms (emulation) | High: code read |
| [FAULTWIRE](../../topics/FAULTWIRE.md) | New | **Worth checking** | LinuxCNC's manual describes a watchdog output that can drive a pulse generator as a heartbeat for external hardware [3]. A health wire is the same idea. New are only the two free pins and the table of when the wire falls silent | High for the idea |
| [CURRENTCHECK](../../topics/CURRENTCHECK.md) | Known, sum H | **Worth checking** | The idea is known: ODrive and VESC both switch off above a current limit [4][5]. But sum H does not predict our result, see below. The choice of 2 times over 1.5 times came only from the runs | High |
| [FAULTTREE](../../topics/FAULTTREE.md) | Known, sum E | **Worth checking, low trust** | Sum E is circular, see below. No outside source gives the number | High that it is circular |

### Why sum H does not settle CURRENTCHECK

- Sum H says the check can never act below 23 % of full voltage **at standstill**. That is correct: 120 A × 0.044 Ω = 5.3 V, and 5.3 / 23.0 = 23 %.
- It does not follow that the check works above 23 %. On a falling joint the drive stopped itself in only **44 of 60** runs at 30 %, and **47 of 60** at 40 %.
- At 40 % the worst extra hand travel was still 76 mm. Only from 70 % up was it about 10 mm.
- So the sum gives a floor. The useful limit is two to three times higher, and only the moving joint showed that.

### Why sum E is circular

- The sum is 0.0063 / 0.01 = 0.63 false stops per 500 hours. The 0.0063 is the harm saved per supply branch, **which the fault tree itself produced**.
- From the page's own table: (0.052 − 0.012) runaways / 6 branches = 0.0067. Divided by 0.01 that is 0.67. The rounding differs, but the source is the same.
- The sum shows that the program divides correctly. It is not independent support.
- 45 of the 53 inputs are judgement. Use "well below one false stop" as a target, not 0.632.

## The 18 labels that stand

| Study | Label | What I checked | Correction or limit |
|---|---|---|---|
| [HOLDARM](../../topics/HOLDARM.md) | Known | Schneider keeps torque on until the brake grips [6]. Universal Robots keeps the motors on if a brake did not engage [7]. The patent allows both brakes at once [8] | The same patent prefers to avoid the output brake because of the forces. Our advice to close both every time goes further than the source |
| [WATCHER](../../topics/WATCHER.md) | Known, for the cause | Siemens starts its braking check after a set delay [9] | The *rate*, 24 per 500 hours, could not have been known. 21 of the 48 drops came during or just after a push, so the delay is not the whole cure |
| [GUARDPACK](../../topics/GUARDPACK.md) | Known | Sum A gives 2.7 rad/s; the page says 2.8 | The first audit's hand speed of 4.4 m/s ignores that the load speeds up. See the brake sum below |
| [GUARD](../../topics/GUARD.md) | Known, weakly | Sums B and C explain the distance and the wrong limit | No sum predicts "no false drops in 1,400 arms". That part was worth a run |
| [FALSESTOP](../../topics/FALSESTOP.md) | Known, for the failure | 294 / 56 = 5.25 times faster | The sum also needs the old margin: it trips only if healthy work already used over 1 / 5.25 = 19 % of the limit. The new limit and the 0.25° angle need were worth checking. [Another audit](audit-precision.md) labels the whole study that way |
| [RESETSTOP](../../topics/RESETSTOP.md) | Known | 10 µs × ln(3.33) = 12.0 µs | This covers only the reset pin, not the whole 15 µs. It also misses the page's bad case of about 60 µs, which comes from leakage |
| [MINCUSTOM](../../topics/MINCUSTOM.md) | Known | √(37.4² + 2 × 0.125 / 0.0001) = 62 V; 44 V with 470 µF | The page says its own costs and points are out of date. Do not quote "62 of 100 points" |
| [ROBOTPACK](../../topics/ROBOTPACK.md) | Known, for the false stop | 35 / 1,614 = 0.0217 rad, over the 0.020 limit | The whole-robot half was worth checking: 6 of 12 still failed the deep crouch *after* the twist rule |
| [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) | Worth checking | 24° at 0.4 m = 168 mm; 771 of 992 = 78 % | The relay is less equal than it looks. On 4 of 7 machines nobody noticed wrong orders any more. Three of those were already counted as bad, so the table shows only 1. The relay also needs our unproven firmware changes |
| [STOPBOARD](../../topics/STOPBOARD.md) | Worth checking | 97 + 28 + 3 = 128. The insurers' sheet does ask for 1.3 times the load, at the latest after 8 hours or a shift [10] | Two wrong numbers in memory also take the stop away, so the page's total is five, not three |
| [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md) | Worth checking | The reset must be separate, manual and deliberate [11] | None |
| [WATCHMORE](../../topics/WATCHMORE.md) | Worth checking | Bad current readings: 11 of 64 noticed, before and after | "People pushing reach 98 % of the limit" comes only from the small model, where today's board cut harder pushes short. The full joint gave 53 %. So 98 % is a cap, not a measured margin |
| [WEAKOUT](../../topics/WEAKOUT.md) | Worth checking | 1.7 V / 23.0 V = 7.4 % | 960 of 960 is for one kind of fault. With half the asked-for output, moteus took up to 71 ms and ended 56 mm off. The hiding place of 5.5 to 8.5 % holds only at rest; on a fast joint it can be 12 to 50 % |
| [REVEINJOINT](../../topics/REVEINJOINT.md) | Worth checking | 0.145 × √3 / √12 = 0.0725 A; 0.293 / 0.0725 = 4.0. About 3 false alarms a second | "No sum could show" the tie is too strong. In 298 of 466 single-fault runs that ended, the shared boards acted before moteus did. A tie was the natural guess |
| [SHORT](../../topics/SHORT.md) | Worth checking | TI's sheet confirms ±1 V, and ±3 V for 200 ns, at the amplifier pins; −5 V, and −7 V for 200 ns, at the motor pin [12] | The danger is known, the cure was worth simulating. Two hand lines would have listed *both* pin limits before the first version |
| [RECOVER](../../topics/RECOVER.md) | Worth checking | The outside paper's 0 % is right, and holds for all three of its methods [13] | It does not show that every limp joint is hopeless: hip pitch reached 58 % and ankle pitch 62 %. It tests 20 s of walking, not a crouch. Our lean result is a sum: 1 kg × 0.27 m / 44.5 kg = 6 mm |
| [PATCHREVIEW](../../topics/PATCHREVIEW.md) | Worth checking | Four faults, all shown on the emulator | One hazard was avoidable by reading. VESC already lengthens its watchdog during a settings save [1][2] |
| [ROBOTSTOP](../../topics/ROBOTSTOP.md) | **New, for the wiring only** | 2 of 76 = 3 %, 22 of 76 = 29 %, 45 of 76 = 59 % | "Put the foot down first" is published: a 2026 preprint says a stop in mid step must place the foot before holding still [14]. [Another audit](audit-robots.md) agrees. Three searches found nothing on cutting one joint against a whole leg |

## The brake rule needs a factor

**Rule 1 of the first audit says each extra millisecond costs the hand's speed × 1 ms. That is too little.** The load also speeds up while nothing holds it, and the brake must then remove that extra speed.

- Let *L* be the load torque and *B* the brake torque, both at the joint. While falling, speed grows at L / J. While braking, it shrinks at (B − L) / J. *J* is the inertia, the resistance to a change of speed.
- Extra travel per extra second = speed when the brake grips × **B / (B − L)**.
- 60 N·m brake, 17.3 N·m load: 60 / 42.7 = **1.41**.
- 37.8 N·m brake, same load: 37.8 / 20.5 = **1.84**.

**Check against [GUARDPACK](../../topics/GUARDPACK.md).** Its runs add 17 to 18 mm for each 4 ms, or 4.4 m/s. If its brake gives the 60 N·m of sum B, the hand moved at 4.4 / 1.41 = **3.1 m/s** when the brake gripped. At 0.4 m that is 7.8 rad/s.

**Check against [PROTECTION](../../PROTECTION.md),** with a 37.8 N·m brake and a load that falls at 76 rad/s²:

- J = (17.28 − 0.41 friction) / 76 = 0.222 kg·m². Braking: (37.8 + 0.41 − 17.28) / 0.222 = 94 rad/s².
- An instant brake takes 12°, so the starting speed is √(2 × 94 × 0.209) = 6.3 rad/s.

| Brake grips after | My sum | The page |
|---:|---:|---:|
| 20 ms | 26.6° | 26° |
| 24 ms | 29.8° | 30° |
| 32 ms | 36.8° | 36° |

The page's figures are hand sums too, so this confirms the arithmetic, not the real joint. From 24 to 32 ms the plain rule gives about 3.9°. The full sum gives 7°.

**Better wording for rule 1:** *Each late millisecond costs hand speed × 1 ms × B / (B − L). A brake at twice the load doubles the cost of being late.*

- **Why it works:** plain mechanics with constant torques.
- **When it fails:** a brake whose torque builds slowly, a slipping gear, or a load that changes with angle.
- **Strength:** strong as arithmetic. Not measured on a joint.
- **Check in under an hour:** put your own load, brake torque and speed into the formula.

## Studies the first audit skipped

I searched all four audits for these names and found none. My labels rest on the opening part of each page.

| Study | Main result | Label | Why |
|---|---|---|---|
| [PROTECTION](../../PROTECTION.md) | The brake, not the electronics, sets how far a lowered load drops | **Already known** | The sum above. Still useful: a frozen processor does not hold a joint that was moving; it sank at about 3 rad/s |
| [VETO](../../VETO.md) | Most open drives can be stopped through the reset pin | **Already known**, by reading board files | A good model of cheap work: drawings and data sheets, no large study |
| [CAPSTONE](../../topics/CAPSTONE.md) | Worst fault: 83 mm with bought drives, 81 mm with ours | **Already known** for the tie | Both arms had the same supervisor and brakes. The size of the worst case was worth checking: 22 mm at the first moment tried, 83 mm at a worse one |
| [ENGINE](../../topics/ENGINE.md), the standing robot | Stopping every drive because one wrist is lost makes the robot fall in 0.31 s | **Already known** | Removing power from a biped makes it fall [14]. The page's own hand limit is 0.24 s |
| [IMAGE](../../topics/IMAGE.md) | All eight additions fit, but the first image stopped healthy motors | **Worth checking** | Only running the joined program shows such clashes. It found the 12 ms problem first |
| [BENCHDAY](../../topics/BENCHDAY.md) | The kit named 64 of 65 large faults, but passed 8 of 45 small ones | **Worth checking** | It tests our own procedure. Useful warning: a coupling may need 84 N·m, more than the kit can prove |

**The lesson from CAPSTONE is worth a rule:** *try each fault at many moments, not one.* The moment changed the result almost four times; the drive changed it by 2 mm.

## What the first audit got right

- Its sums A to D, F, G, I and J are correct as arithmetic. I redid all of them.
- Its main advice stands: do the hand sum first, and simulate only near a limit or where effects combine.
- Its strongest case also stands: running the maker's real program found faults that no book lists. **I would add one step before it: read how the other open drives solved the same problem.** VESC's watchdog file is short and would have warned us about settings saves.
- The brake sheet does print 20 ms for direct-current switching and 90 ms for mains-side switching at size 80 [15]. It also says that a voltage limiter below 1,200 V makes the brake slower. Our 24 to 32 ms already counts such a clamp.

## Findings for the project

| Claim | Value and conditions | Source and type | Confidence | File |
|---|---|---|---|---|
| Late brakes cost 1.4 to 1.8 times hand speed × time | 17.3 N·m load; 60 and 37.8 N·m brakes | Sum above, estimate | High for the arithmetic | `topics/STOPBOARD.md`, rule 1 of the guide |
| A drive watchdog fed by several tasks already exists in open code | Motor and bus tasks must each report between checks, 10 ms apart | [1], code reading | High | `topics/WATCHDOG.md` |
| A heartbeat to outside hardware is an old pattern | Named in a manual for machine-tool software | [3], maker's documentation | High for the idea | `topics/FAULTWIRE.md` |
| The mark of 0.632 has no independent support | 0.0063 comes from the tree itself | Our own pages | High | `topics/FAULTTREE.md`, `topics/GUARD.md` |
| The torque rule's margin is unknown | 53 % in the full joint; 98 % is cut off by another rule | Our simulation | Medium | `topics/WATCHMORE.md` |

## Experiment cards

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Does the factor B / (B − L) hold in the existing runs? | It would replace several brake-time studies with one line | Read stored runs with 20, 24, 28 and 32 ms brakes. Compare extra travel with speed at grip | 1.41 at 60 N·m | A ratio under 1.2 or over 1.7 | light | 1 |
| Does a relay fail on wrong orders alone? | It decides whether the boards are worth building | Layer test with message and order faults only, on new machines. Count "unnoticed" separately from "already bad" | The relay notices almost none | The relay within 1 run in 16 of the boards | heavy | 1 |
| How hard do people push before the torque rule trips? | 98 % is a cap, not a margin | Repeat the small model with the 0.1 rad path rule off, notes only | Some pushes pass 60 N·m | None passes 80 % | light | 2 |

## Sources

Opened on 2026-12-23. **Text** = I read the text. **Tool** = a web tool answered questions about the page, so check wording before quoting.

1. VESC firmware, `timeout.c`, lines 43-80 and the functions `timeout_configure_IWDT_slowest` and `timeout_thread`. Our local copy, `independent/commercial/vendor/bldc`. Code reading.
2. VESC firmware, `conf_general.c`, lines 170-202. Same copy. Code reading.
3. LinuxCNC, [watchdog manual page](https://manpages.debian.org/trixie/linuxcnc-uspace/watchdog.9.en.html), pin `ok-out`. Tool.
4. ODrive firmware, `motor.cpp`, lines 635-643. Local copy. The default margin in `motor.hpp`, line 29, is 8 A. Code reading.
5. VESC firmware, `mc_interface.c`, lines 2005-2010. Local copy. Code reading.
6. Schneider Electric, [Lexium 32 brake parameters](https://www.se.com/ie/en/faqs/FA297206). Tool.
7. Universal Robots, [safe brake check](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/UR20/serv-man-safe-brake.htm). Tool.
8. Kassow Robots, [US 11,850,736](https://patents.google.com/patent/US11850736B2/en), description. Tool, about three quarters of the text.
9. Siemens, [SINAMICS S120 Safety Integrated, 06/2020](https://cache.industry.siemens.com/dl/files/722/109781722/att_1031219/v1/S120_safety_fct_man_0620_en-US.pdf), section 5.2.14.1, printed p. 157. Text.
10. German accident insurers, [FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), p. 9, items 2.2 and 2.3. Page 3 adds that a passed static test does not prove the emergency stop. Text.
11. Phoenix Contact, [reset requirements](https://engineer.plcnext.help/latest/safetyrequirements_RESET.htm), quoting EN ISO 13849-1, 5.2.2. Tool. The standard was not opened.
12. TI, [DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf), p. 12, absolute maximum ratings. Text.
13. TOLEBI, [arXiv 2602.05596](https://arxiv.org/html/2602.05596v1), Table II. Others' simulation, 4,096 robots, success = 20 s without a fall. Tool.
14. Humanoid safety study, [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), pp. 1, 4 and 7. Preprint. Text, by search.
15. mayr, [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf), p. 18. Text.

**Searches for the "new" label:** one on moteus and watchdogs, two on bipeds with a failed joint, and one on a switch per joint against a switch per limb. All were short, so "nothing found" is weak evidence.

**Not rechecked:** the first audit's sources on engine torque monitoring, sensor-fault observers and the robot-collision survey. No label changed because of them.
