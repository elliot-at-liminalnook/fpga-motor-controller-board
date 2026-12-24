# Citation audit: standards and accidents

**The citations are sound. Four need a repair, and none of the four changes a design action.** The largest: a robot test described as a cut radio link also included cable and safety-controller failures.

*2026-12-23. Audits [REPORT](../standards/REPORT.md) and [SOURCES](../standards/SOURCES.md). Read by opening the files. Nothing was run, built or measured.*

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 34 | 30 | 4 | 0 |

A row is one source used for one claim or one group of claims. "Right" means that the source exists and says it, for the same part and conditions. It does not mean that our conclusion from it is right.

No source audited here is marked confidential. No private details or home paths were found in the `standards/` pages. Every web link in REPORT and SOURCES opened, and the internal links lead to existing files.

## Replace these four

**1. arXiv 2608.02809 (finding 1): not only the radio link.** The paper cut communication in four ways, three trials each. Two hit the radio (access point power, antenna). One unplugged the wired uplink. One stopped the safety controller. The result, 0.5 to 1.3 s and no fall in 12 trials, is right.

- REPORT finding 1, third bullet, replace with:
  > - A real Unitree G1 came to a balanced stand 0.5 to 1.3 s after its *safety communication* was lost, in 12 of 12 trials (four ways of cutting it, three trials each). Its stop-button results are not published.
- REPORT, "What changed after review", replace "the G1's lost link" with "the G1's lost safety communication".
- SOURCES, "Supports" cell, replace with:
  > Finding 1: loss of safety communication, four ways, 12 trials; button tests to come

**2. Etherton and Collins (finding 5): the article gives no year for this case.** It supports the stall, the continued pressure and the 30 minutes. It dates only its second case (1986). A US government alert, NIOSH publication 85-103, gives 21 July 1984 for the same accident.

- REPORT finding 5, "Source", replace the first link with:
  > [Etherton and Collins](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf), pp. 15–16; date from [NIOSH 85-103](https://archive.cdc.gov/www_cdc_gov/niosh/docs/85-103/default.html);
- SOURCES, add a row:
  > | [NIOSH 85-103](https://archive.cdc.gov/www_cdc_gov/niosh/docs/85-103/default.html), December 1984 | Case description | Finding 5: the date, 21 July 1984 | Extract | Official alert |

**3. Kobe lift report (finding 3): one force is calculated, and one section is missing.** The 56 V was measured and 2,169 N comes from the brake maker's test. The 1,968 N is the panel's approximation from pulls measured at 50 V and 60 V. Rubbing, heat and lost grip are in section 3.2, which we do not cite, and the panel calls them presumed.

- REPORT finding 3, "Source", replace "2.4.5, 3.3" with "2.4.5, 3.2, 3.3".
- REPORT finding 3, "Type", replace "measured (lift)" with "measured voltage and presumed cause (lift)".
- SOURCES, Kobe row, last three content cells, replace with:
  > | 2.4.5, 3.2, 3.3 | Finding 3: 56 V for 70 V; magnet pull about 1,968 N against a spring of 2,169 N | Text, checked. Our translation | Voltage measured after the accident. Spring force from a maker's test. Magnet pull calculated by the panel. Cause presumed by the panel |

**4. `joint/outside/data.py` (SOURCES): wrong line.** Line 16 is not the load. The load text is on line 15. Line 21 holds the load, the ratio and the torque constant.

- SOURCES, that row, replace "10, 16, 21" with "10, 15, 21".

## Right, but the wording should be tighter

These count as right.

- **Finding 1, EU law.** The regulation applies from 20 January 2027, so it does not apply yet. Replace "EU law: an emergency stop must act" with:
  > EU law that applies from 20 January 2027: an emergency stop must act

  The official EUR-Lex page has the same clause. Cite it first, since the other link is a private site's copy.
- **Finding 7, "targets minor injury"** can be read backwards. The table's force limits are meant to stay *below* minor injury. Its pressure limits are pain thresholds. Replace the first sentence of "Value" with:
  > - Value: its force limits run from 65 N (face) to 220 N (thigh) and are set to stay below minor injury. Its pressure limits, a separate column, are pain thresholds.
- **Finding 8** leaves out the torque behind its angles, and the study behind 245 N. That study is Kent and others, 2008: hands of eight adult donors, pinched between thin aluminium edges at 54 mm/s. We read it only as quoted by Hohendorff. Replace the second sentence of "Value" with:
  > By hand, a 15 mm finger is squeezed to 35% of its thickness, at 245 N, after 1.5° (0.375 m from the axis, 92 N·m of wrong torque with gravity) to 2.6° (0.21 m, 52 N·m). 245 N is the lowest injury in one study of donated hands.
- **Finding 10, "second edition".** The catalogue page does not name the edition. It shows a new ISO 13482 under publication and lists 2014 as the previous one. Replace "the second edition of ISO 13482" with "the successor to ISO 13482:2014".
- **Rejected objection, 180° per pole pair.** The guide says this for two simultaneous faults in the power stage. Add "with two power-stage faults at once".

## Every citation

| # | Source | Used for | Found where | Verdict |
|---:|---|---|---|---|
| 1 | EU 2023/1230, Annex III, 1.2.4.3 | No additional risks from a stop | Point (b), in the copy and on EUR-Lex | Right; add the date |
| 2 | arXiv 2608.02809 | G1: 12 of 12, 0.5 to 1.3 s | Section VII; tests S4 and S5 (button) have no results yet | **Wrong** on "radio link" |
| 3 | DGUV FBHM-005, Table 2 | 1.3 times; 8 hours or a shift; automatic; safe position; after repair | 2.1, 2.2, 2.3, 2.5, PDF p. 9. Link same as local copy | Right |
| 4 | DGUV FBHM-005, Table 3 | One ordinary brake over people | PDF p. 11, column V0, mode A3: not suitable. Table 1, A3 also asks for a redundant device | Right |
| 5 | mayr static brake test, 04/26/2022 | 5° of rotor turn, plus play and twist; factor 1 to 1.3 | p. 1. Link same as local copy | Right |
| 6 | mayr B.8981.EN, 23/11/2023, p. 15 | 24 V and 8 V; size 80: 60.6 W, 6.7 W | By hand 8² / 6.7 = 9.55 Ω, 0.84 A. Hot by 100 °C: 0.60 A | Right |
| 7 | The same, p. 19 | Designed for 120 °C | Section 6.1 | Right |
| 8 | The same, p. 23 | No thread locker on the rotor disk; coated screws | Section 9.1 | Right |
| 9 | mayr B.8981.EN, 15/11/2022 | No such warning found | Word search finds none. Pictures not searched | Right |
| 10 | Kobe report, 2.4.5 | 56 V for 70 V, 2018 | 2.4.5; accident on 26 June 2018 | Right |
| 11 | Kobe report, 3.3 | Forces, rubbing, heat, lost grip | 3.3 for the forces, 3.2 for the rest | **Wrong** type and section |
| 12 | WorkSafeBC | Motor removed, brake off, 12 seats, one death | Whole page, November 2011 | Right |
| 13 | Etherton and Collins | "In 1984", 30 minutes, kept pressing | pp. 15–16; no year given | **Wrong** source for the year |
| 14 | OSHA STD 01-12-002 | Axes movable by hand without drive power | p. A-7, item 11. 21 September 1987, archived | Right |
| 15 | DGUV FB HM-080, Table A.2 | 65 to 220 N | p. 8, notes 1 and 2 | Right; tighten |
| 16 | Fraunhofer FP430, Table 22 | Lower in 10 of 12 regions; chest 60 to 90 N | Printed p. 48; compliant foam contact, 3rd quartile. Our recount gives 10. Neck partly estimated | Right |
| 17 | Hohendorff and others | 245 N; 35% gap; injury below 100 N possible | Discussion, first two from Kent and others 2008 | Right; tighten |
| 18 | Layne 2023, p. 458 | 78% of 41, robot under power | "Seventy-eight percent (n = 32)". Fixed robots 83%, abstract | Right |
| 19 | Genorma, ISO 13482 | Under publication, 11 November 2026 | Status line, stage 60.00 | Right; tighten |
| 20 | IFA Report 4/2018e | Jerk up to 180° per pole pair | p. 23 note, and section 5.6 from p. 34. By hand 180 / 20 / 15 = 0.6° | Right; add the condition |
| 21 | arXiv 2602.17822, Table 12 | Contact limits kept | PDF p. 33 | Right |
| 22 | mayr B.0286002.EN, 29/09/2026 | Falling supply voltage as a warning cause | p. 2 | Right |
| 23 | Intertek webinar page | "Updated EN ISO 13482:2026", no date | Summary text | Right |
| 24 | ROBOTSTOP 7, 32, 47 | 45 of 76; brakes only when not stepping | Those lines; one frozen joint per robot is stated above the table | Right |
| 25 | STOPBOARD 40, 49, 131, 149, 255, 286, 355 | Button, brake faults, rail, test load, limit | Those lines | Right |
| 26 | `walk.py` 108–110, 201, 299 | 0.4 A; rail low tried at 0 V; start test 20 to 28 V | Those lines | Right |
| 27 | `stopboard.c` | The same 28 V and 0.4 A checks | Lines 164 and 206. Add the line numbers | Right |
| 28 | `params.py` 59, 64 | 1% brake guess; `contactor_ok` is about time | Those lines | Right |
| 29 | `bridge.json` | 4.878° peak, 1.189° at the end | Lines 85, 87 | Right |
| 30 | `data.py` 10, 16, 21 | 17.28 N·m, 15:1, 0.083 N·m/A | Lines 10, 15, 21 | **Wrong** line |
| 31 | ARCHITECTURE 215 | Certified drive and *a* brake | That line | Right |
| 32 | RECOMMENDATION 7 | Nobody within reach of a powered joint | That line | Right |
| 33 | FAULTTREE, stop path table | No path protects a finger | Section "How far the joint moves"; the best level case is 2.6° | Right |
| 34 | stopboards/REPORT, findings 1 and 2 | The comparison has a hole | Both findings | Right |

## What this audit did not cover

- **The detailed pages** [which](../standards/which.md), [accidents](../standards/accidents.md) and [numbers](../standards/numbers.md), and the other accidents, failure rates and catalogues that SOURCES lists as background.
- **"We found none" in NEEDS, PROTECTION and FAULTTREE.** Proving that no contradiction exists needs a full read of those pages.
- **Pages read through a web tool, not as raw text:** WorkSafeBC, OSHA, Genorma, Intertek, NIOSH 85-103 and EUR-Lex. Check the wording before quoting them.
