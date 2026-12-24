# Blind repeat: injury limits, and what a falling arm delivers

Done 2026-12-23 without opening any project page. The inputs come from the task: 17 N.m of gravity load with the hand 0.4 m from the joint.
The arm figures are hand estimates. Nothing was measured.

## Conclusion

- **The hand delivers up to 4.25 J after falling 0.1 m, and up to 17 J after falling 0.4 m.** It moves at about 1.4 m/s and 2.8 m/s.
- **Both falls are far above the published contact limits.** A hand trapped on a hard surface reaches its 280 N short-contact limit after a fall of about 9 mm (estimate).
- **A 0.1 m fall can plausibly break a nose or crush a finger.** A 0.4 m fall has about the energy of a test that broke forearm bones.
- **The limits allow no extra force for a brief blow to the head.** Head contact has to be designed out.
- Stopping the arm after it has fallen 0.1 m therefore reduces harm, but does not make contact safe.

## 1. What the arm delivers

**Setup.** The arm starts horizontal with the motor and brake off and no friction. "Fall" means vertical drop of the hand.

| Quantity | 0.1 m fall | 0.4 m fall | Working |
|---|---:|---:|---|
| Energy, best value | 4.25 J | 17 J | 17 N.m / 0.4 m = 42.5 N; times the fall |
| Energy, likely range | 3 to 4.25 J | 12 to 17 J | the lower end assumes 30 % lost to gearbox drag, which is a guess |
| Hand speed, all mass at the hand | 1.40 m/s | 2.80 m/s | mass 17 / (9.81 x 0.4) = 4.33 kg; v = sqrt(2 g h) |
| Hand speed, uniform bar | 1.72 m/s | 3.43 m/s | bar mass 8.67 kg, acts like 2.89 kg at the hand |
| Time to fall | about 0.14 s | about 0.37 s | free fall; quarter swing 1.854 x sqrt(0.4 / 9.81) |

Notes:

- With a 0.4 m arm, a 0.4 m fall is the full quarter turn. The hand is then moving sideways and the arm hangs straight down.
- If "0.4 m" means distance along the arc, the energy is 17 x sin(1 rad) = 14.3 J.
- Motor inertia seen through the gearbox slows the fall. It does not reduce the total energy, and a trapped body part can receive all of it.
- 17 J is the most gravity can give from horizontal. A start above horizontal, or a motor still pushing, gives more.
- A load of 17.3 N.m instead of 17 raises every energy by 2 %.

Confidence: high for the energy ceiling (basic mechanics), medium for speed (depends on where the mass sits), low for the loss allowance.

## 2. Published limits

**Terms.** *Quasi-static* contact means trapped or clamped. *Transient* contact means a brief blow where the body part can move away.
AIS is a medical injury scale. AIS 1 is a minor injury.

### Contact limits taken into ISO/TS 15066

| Region | Trapped force | Brief-blow force | Trapped peak pressure |
|---|---:|---:|---:|
| Hands and fingers | 140 N | 280 N (x2) | 190 to 300 N/cm2 by spot |
| Lower arm and wrist | 160 N | 320 N (x2) | 180 to 190 N/cm2 |
| Upper arm and elbow | 150 N | 300 N (x2) | 190 to 220 N/cm2 |
| Skull and forehead | 130 N | no multiplier given | 130 (forehead), 110 (temple) N/cm2 |
| Face | 65 N | no multiplier given | 110 N/cm2 |

- Source: [DGUV Information FB HM-080, issue 08/2017](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), Table A.2, page 8. DGUV is the German accident insurers' body. Its Note 4 says ISO/TS 15066 took over these values.
- The pressure multiplier for brief blows is also 2, except on the head, which has none.
- The forces come from a literature review and aim below AIS 1. The pressures are pain onset, at the third quartile of 100 people (Notes 1 and 2).
- Page 3 says head contact should be excluded by design. Eyes and larynx must never be a contact point.
- Confidence: high for the numbers in this document. The ISO text itself is paywalled and was not opened.

### Later pain measurements

| Region, blunt pad | Trapped | Brief blow |
|---|---:|---:|
| Back of the hand | 140 to 150 N | 250 to 320 N |
| Forearm muscle | 100 N | 170 N |
| Forehead | 100 N | 130 N |
| Temple | 70 N | 80 N |
| Jaw muscle | 50 N | 70 N |

- Source: [DGUV project FP 430 final report, 2019](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), Table 22, page 48. Measured on volunteers, third quartile of pain onset.
- For sharper contact on the back of the hand, the same table gives 170 to 180 N/cm2 trapped and 470 to 700 N/cm2 for a brief blow.
- A [2022 paper from the same research line](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2021.667818/full), Table 8, gives similar values: hand 250 N, forearm muscle 170 N, forehead 150 N, temple 90 N. It is not a fully independent check.
- **The forearm and the temple hurt at lower forces than the 2017 table suggests.**

### Energy limits

No opened source prints an energy limit for the hand, arm or head. They can be derived by treating the body part as a spring: E = F^2 / (2k).
The stiffness k comes from [arXiv 2311.13814](https://arxiv.org/pdf/2311.13814), Table 1, which quotes ISO/TS 15066.

| Region | k | Trapped | Brief blow |
|---|---:|---:|---:|
| Hand | 75 N/mm | 0.13 J | 0.52 J |
| Lower arm | 40 N/mm | 0.32 J | 1.28 J |
| Skull | 150 N/mm | 0.056 J | no multiplier |
| Face | 75 N/mm | 0.028 J | no multiplier |

Check: the same method for the chest gives 280^2 / (2 x 25000) = 1.57 J. [arXiv 2304.14059](https://arxiv.org/pdf/2304.14059) quotes 1.6 J from the ISO tables.
Confidence: medium. The method reproduces the one published value found, but the printed ISO values may be rounded or defined differently, especially for the head.

## 3. Where bones break

These are damage results on donated bodies, not safe limits. Donor age and bone strength vary widely.

| Body part | Result | Source and type |
|---|---|---|
| Nose | 23 of 24 tests broke at 4 to 16 J with a 3.2 kg impactor. Half are expected to break at about 450 to 850 N | [PMC3242551](https://pmc.ncbi.nlm.nih.gov/articles/PMC3242551), measured |
| Upper jaw | Fracture limit taken as 660 N | [DLR 2007](https://elib.dlr.de/53004/1/HaddadinSafePhyscalHumanRobotbook_isrr2007.pdf), section 4, value used in a simulation |
| Forehead | Half injured at about 7500 N or 265 J, 17 kg impactor. An earlier series broke at 3580 N and 82 J | [PMC3217371](https://pmc.ncbi.nlm.nih.gov/articles/PMC3217371), measured |
| Fingers, trapped | 300 N: bruising and unstable joints. 500 N: open crush injuries and fractures | [Injury 2012, DOI](https://doi.org/10.1016/j.injury.2011.12.013), abstract via PubMed, measured |
| Knuckles, free to move | Half injured at 3.0 kN (base knuckle) and 4.2 kN (middle joint) | [J Mech Behav Biomed Mater 2019, DOI](https://doi.org/10.1016/j.jmbbm.2019.05.037), abstract via PubMed, measured |
| Forearm | Broke at 1370 N average. Drop weight 4.5 kg at about 3 m/s, which is 20 J | [SAE 99SC24](https://saemobilus.sae.org/papers/bending-strength-human-cadaveric-forearm-due-lateral-loads-99sc24), abstract, measured |

The DLR paper also simulates a trapped upper jaw. A light robot arm reached 0.6 kN at 1 m/s (no fracture) and 1.2 kN at 2 m/s (fracture).

## 4. The fall compared with the limits

**Trapped against something hard**, F = sqrt(2 k E). The arm's remaining weight adds about 40 N in the 0.1 m case.

| Region | 0.1 m fall | 0.4 m fall | Limit |
|---|---:|---:|---:|
| Hand | 800 N | 1600 N | 280 N first peak, 140 N held |
| Lower arm | 580 N | 1170 N | 320 N first peak, 160 N held |
| Face | 800 N | 1600 N | 65 N |
| Skull | 1130 N | 2260 N | 130 N |

**Free to move away**, F = v x sqrt(m k), where m combines the 4.33 kg arm with the body part (hand 0.6 kg, lower arm 2 kg, head 4.4 kg).

| Region | 0.1 m fall | 0.4 m fall | Limit |
|---|---:|---:|---:|
| Hand | 280 N | 560 N | 280 N |
| Lower arm | 330 N | 660 N | 320 N |
| Face | 570 N | 1130 N | 65 N |
| Skull | 800 N | 1600 N | 130 N |

- Likely range: half to twice these forces. Padding lowers them. A hard edge, or flesh squashed flat against bone, raises them.
- The spring values were chosen for low forces, so results near bone-breaking force are rough.
- **Pressure.** 800 N over 1 cm2 is 800 N/cm2, about four times the 200 N/cm2 trapped limit for the back of the hand. Contact area decides this, and it is unknown here.
- **Fall that just reaches the limit, trapped:** hand 280 N, 0.36 J, about 9 mm. Lower arm 320 N, 0.94 J, about 22 mm. These include the 42.5 N arm weight.
- **Face:** a 42.5 N load released while just touching peaks near 2 x 42.5 = 85 N. That already exceeds 65 N with no fall at all.

## 5. Findings

| # | Claim | Evidence | Confidence | Affects |
|---|---|---|---|---|
| 1 | The fall delivers at most 4.25 J (0.1 m) and 17 J (0.4 m) | estimate, section 1 | high | topics/VIRTUALJOINT.md |
| 2 | Hand limit is 140 N trapped and 280 N brief; lower arm 160 N and 320 N | published limit, DGUV Table A.2 | high | topics/ROBOTSTOP.md |
| 3 | Head limits are 130 N (skull) and 65 N (face), with no brief-blow allowance | published limit, same table | high | topics/ROBOTSTOP.md |
| 4 | A trapped hand reaches its limit after about 9 mm of fall | estimate, section 4 | medium: simple spring, likely 4 to 20 mm | topics/ROBOTSTOP.md |
| 5 | 4 to 16 J from a 3.2 kg impactor broke noses | measured, PMC3242551 | high for the test, medium for carrying it over to this arm | topics/ROBOTSTOP.md |
| 6 | 17 J is close to the 20 J of a forearm-breaking test | measured, SAE abstract | medium: abstract only, bone held at both ends | topics/ROBOTSTOP.md |

The affected pages are named from the task text. They were not opened.

## 6. Not established

- **ISO/TS 15066 and ISO 10218-2:2025 were not opened.** Whether the 2025 edition changed any limit is unverified.
- No fracture energy for a blunt blow to a trapped human hand was found in three web searches and two PubMed searches.
- Limits for children were not searched for. Do not assume the figures above cover them.
- The 40 J rule of thumb for dropped objects appeared only in a search summary. It is not used here, and it would be the wrong test for a trapped hand or a face.

## 7. Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** what peak force and pressure does the arm produce after a short fall?
- **Why it matters:** the spring estimate could be wrong by a factor of two, and pressure cannot be estimated without the real shape.
- **Method:** drop a dummy arm of equal load onto a force gauge with a 75 N/mm spring and pressure film. Use falls of 5, 10, 20, 50 and 100 mm, behind a guard, with nobody in reach.
- **Expected by hand:** 100 mm gives about 840 N including arm weight; 10 mm gives about 300 N.
- **Would change our minds:** under 280 N at 50 mm, which would mean the structure absorbs most of the energy.
- **Load:** hardware. **Priority:** high before any person shares space with a powered joint.

## Sources

Text read directly, in the parts cited: DGUV FB HM-080; DGUV FP 430 report; DLR 2007; arXiv 2311.13814 and 2304.14059.
Read through a page-summarising tool, so check the figures before relying on them: Frontiers 2022; PMC3242551; PMC3217371; SAE 99SC24 (abstract).
Abstract read directly, via PubMed: Injury 2012; J Mech Behav Biomed Mater 2019.
Tried and not readable: US defence report AD1099144 (refused), a US road-safety forearm paper (timed out), and Fraunhofer slides hosted by NIST (timed out).
