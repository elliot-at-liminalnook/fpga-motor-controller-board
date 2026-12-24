# Mechanics: ten rules worth using while designing

**Three habits prevent most of the trouble: clamp joints so tightly that they never slip, measure play before tuning, and size the end stop for the motor's push as well as the arm's speed.** All three are ordinary textbook, NASA or maker advice.

Written 2026-12-23 by reading only. Nothing was built, measured or simulated for this page. Worked numbers are hand estimates using the project's model inputs, which are themselves partly estimates.

## Words

- **Preload:** the squeeze a tightened bolt keeps in a joint.
- **Play** (backlash): how far the output moves before the teeth touch on the other side. 1° = 60 arcmin = 17.45 mrad.
- **Threadlocker:** glue that hardens inside a thread.
- **Keyless clamp:** a hub squeezed around a shaft, driving by friction alone.

## The rules, best first

### 1. Size a bolted joint so friction carries the whole load even with 35 % less squeeze than planned

- **Why it works.** Bolts unwind when the parts slip sideways. Friction prevents the slip, and friction is proportional to preload.
- **The number.** For torque-tightened bolts in ordinary joints, NASA allows for at least 25 % preload variation if lubricated and 35 % if not, unless tests justify another figure. Allow about 5 % more for settling.
- **When it fails.** Soft or painted layers settle more. A bolt that serves as a pivot needs a mechanical lock such as a cotter pin.
- **Strength: strong.** NASA standard, plus a Sandia paper that reviews earlier tests and names sideways load as the worst case. In Sandia's own shaker tests, only nearly loose bolts came undone.
- **Source.** [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf), pp. 22, 25, 38, 51, 83. [Sandia SAND2019-12525C](https://www.osti.gov/servlets/purl/1642845), pp. 2, 5.
- **Check in under an hour.** Holding torque = screws × preload × friction × circle radius. Then draw a paint line across each screw head and look again after work.
- **Example.** An M5 at 5.9 N·m gives about 5.9 / (0.2 × 0.005) = 5,900 N. With friction 0.15, a 25 mm radius and 35 % taken off, one screw holds 5,900 × 0.15 × 0.025 × 0.65 = 14 N·m. The simulated 84 N·m brake stop then needs six. The 0.2 and 0.15 are assumed values, not sourced ones.
- **Affects.** Joint flange in `independent/commercial/joint/outside/PARTS.md`.

### 2. Never rely on split spring washers. Use a torque wrench and medium threadlocker

- **Why it works.** A split washer depends on the same preload it is meant to protect. Cured threadlocker still resists turning when preload drops.
- **When it fails.** Dirty or oily threads, too little curing time, some plastics, and blind holes where trapped air pushes the glue out. Put the drops at the bottom of a blind hole.
- **Strength: strong.** NASA says split washers give "minimal, if any, locking". Harmonic Drive separately forbids spring and toothed washers on its gears and recommends Loctite 243 for all screws.
- **Source.** NASA-STD-5020B, pp. 83-84, 91, 96. Older NASA manual [RP-1228](https://ntrs.nasa.gov/citations/19900009424) (1990), PDF p. 13, says the same of split washers. Harmonic Drive HPG catalogue 1019651 (12/2014), p. 32, local copy `hd_hpg_us_catalog.pdf`. Loctite 243-SG data sheet (August 2009), local copy `loctite_243.pdf`: properties are stated after 24 h at 22 °C, and thermoplastics are warned against.
- **Check.** Glue one spare screw into a scrap of the same metal, wait 24 h, and compare the loosening torque with an unglued screw.
- **Affects.** Any assembly procedure for the joint.

### 3. Measure play at the output, with the motor shaft locked, before tuning anything

- **Why it works.** Play sets a floor on hand position that no controller setting removes. A later rise shows wear.
- **How.** Push the output both ways with a small known torque and note the angle. Use the same torque each time, because twist adds to the reading.
- **The number.** Free movement at the hand = play × arm length. At 0.4 m, 5 arcmin is 0.6 mm and 2° is 14 mm.
- **Fix the output first.** Play on the motor side is divided by the gear ratio. mayr allows 0.5° between brake rotor and hub on ROBA-stop sizes 2 to 32. Through 15:1 that is only 0.033°, or 0.2 mm at the hand. The same slack in the output shaft would be 3.5 mm.
- **When it fails.** A steady load can hide play until the load reverses.
- **Strength: strong** for the method and geometry. The mayr limit belongs to a different brake series from the one in our model.
- **Source.** Harmonic Drive catalogue, p. 23 (angle against torque) and its glossary (input locked). mayr B.8.1 instructions, maintenance section, local copy `mayr_B.8.1_instructions.pdf`.
- **Check.** This is the check: a lever, a weight and a dial gauge, with the drive unpowered and nothing hanging on the joint.
- **Affects.** `library/gears/play.md`, play range in `data.py`.

### 4. Add the motor's push to the arm's motion energy when sizing an end stop

- **Why it works.** A runaway motor keeps pushing while the stop compresses. Energy = ½ × inertia × speed² + torque × stopping angle. Include the rotor's inertia times the ratio squared.
- **When it fails.** The sum gives an average. A real stop has a higher peak force, and repeated hits lower its rating.
- **Strength: strong.** It is energy conservation, and a stop supplier prints the same sum.
- **Source.** [HPC shock absorber formulae](https://shop.hpceurope.com/docTech/an/TechAmortisseurDeChocs%2Epdf), cases 5 and 8. ACE profile damper catalogue (04.2018), capacity chart, local copy `ace_profile_dampers_catalog.pdf`.
- **Example.**
  1. Inertia: 0.18 + 5.69e-4 × 15² = 0.31 kg·m².
  2. Motion at 5.2 rad/s: ½ × 0.31 × 5.2² = 4.2 J.
  3. Push: 40 A × 0.083 × 15 = 50 N·m, plus 17.3 N·m of load, is 67 N·m. Over 0.1 rad that is 6.7 J.
  4. Total: 10.9 J. **The push is the larger part.**
  5. ACE's TA21-9 has a 9 mm stroke and is rated 10 J repeated, 16 J for emergencies. Mounted 90 mm from the axis, 9 mm is 0.1 rad.
  6. Average stopping torque: 10.9 / 0.1 = 109 N·m, before any peak.
  7. The gear carries the motor's part: rotor motion 1.7 J plus push 5.0 J, over 0.1 rad, is 67 N·m average. PARTS.md calls a 50 N·m flange too small and says it is destroyed at 75, so the peak matters.
- **Check.** Do this sum for the top speed the software permits, not the normal speed.
- **Affects.** End stops and gear load in `topics/VIRTUALJOINT.md` and `PARTS.md`.

### 5. On a shaft that reverses, clamp all round. Do not trust a set screw or a bare key

- **Why it works.** A key needs clearance to be assembled. Reversing load hammers that gap wider. A set screw marks the shaft and can shake loose.
- **When it fails.** A clamp slips if it is oily, undersized or poorly tightened. A key can remain as a backup.
- **Strength: medium to strong.** Several makers agree, but most sell clamps or servo motors, and none shows test data. The brake maker is the useful outsider: it sells keyed hubs, yet says to glue the hub to the shaft for reversing duty.
- **Source.** [Teknic](https://teknic.com/?p=41308). [Machine Design roundtable](https://www.machinedesign.com/motors-drives/article/21832375/engineering-roundtable-proper-use-of-locking-devices-in-motion-applications). U.S. Tsubaki POWER-LOCK catalogue, "Features", local copy `tsubaki_power_lock_catalog.pdf`. Kendrion INTORQ BFK458 manual BA 14.0168 (06/2021), PDF p. 39, local copy `intorq_bfk458_ba.pdf`.
- **Check.** Paint a line across shaft and hub. After a work block, look for a step in it.
- **Affects.** The keyed 8 mm motor shaft and brake hub in `PARTS.md`. Ask the brake maker before gluing its hub.

### 6. Carry the arm on two bearings at least three shaft diameters apart

- **Why it works.** Widely spaced bearings resist tilt with smaller forces. A third bearing fights the other two whenever alignment is imperfect.
- **When it fails.** Flat robot joints often have no room. Use one bearing rated for tilting load, such as a crossed-roller or slewing bearing, and check its tilt rating.
- **Strength: medium.** The ratio is one respected teacher's first-layout guide, not a test. He says to follow it with calculation. A search summary credits SKF with 3 to 3.5 bores for spindles, but we could not open that page. The fixed-and-sliding advice is strong: two bearing makers print it.
- **Heat and tolerance.** Fix one bearing along the shaft and let the other slide, so growth and length errors do not squeeze both. Angular-contact pairs set against each other are the usual exception.
- **Source.** A. Slocum, MIT, [Fundamental Principles](https://web.mit.edu/course/2/2.70/Lecture%20Materials/Documents/Week%2002/Topic%202%20Fundamental%20Principles.pdf) (2020), slide 3-8 for the ratio, slide 3-36 for two bearings. [Schaeffler](https://medias-at.schaeffler.com/en/knowledge-center/rolling-bearings/design-of-bearing-arrangements) and [NSK](https://www.nsk.com/content/dam/nsk/am/en_us/documents/bearings-americas/TI%20Choosing%20Bearing%20and%20Arrangement.pdf) for one fixed and one sliding bearing.
- **Example.** A 12 mm shaft wants 36 mm between bearings.
- **Check.** Count every bearing on the shaft line, including those inside the motor and gearbox. If there are more than two, add a flexible coupling or let one part float.
- **Affects.** The frame and bearings listed as "must make" in `data.py`.

### 7. Give a twisting cable at least 1 m of free length per 180°, and bend it no tighter than 10 diameters

- **Why it works.** Copper fatigues with twist per metre and with bend tightness. More length spreads both.
- **The number.** igus guarantees its CFROBOT9 for 5 million cycles at ±180° per metre, or 10 million at ±60° per metre, between -15 and +70 °C. Its smallest moving bend in a twisted chain is 10 diameters.
- **When it fails.** Ordinary cable may do much worse. These figures belong to one cable made for robots.
- **Strength: medium.** One maker's guarantee, with its own lab tests behind it.
- **Source.** igus CFROBOT9 data sheet, p. 2, local copy `igus_cfrobot9.pdf`. [igus bend radius page](https://www.igus.eu/flexible-cable/wiki/structure-and-shielding/bend-radius). [igus installation guide](https://igus.com/contentData/wpck/pdf/US_en/7_guidelines_for_continuousflex_cables.pdf), item 7: hold the cable at both ends.
- **Example.** A joint turning ±90° needs 90 / 180 = 0.5 m of free cable. A 0.3 m loop would see ±300° per metre.
- **Check.** Move the unpowered joint by hand through its full range. Look for pulling, rubbing and the tightest bend.
- **Affects.** `library/wiring/`.

### 8. With play in the gear, close the fast loop on the motor sensor and correct slowly from the joint sensor

- **Why it works.** Inside the play the motor turns and the joint does not. A fast loop on the joint sensor alone keeps pushing, then overshoots.
- **When it fails.** The outer loop can still hunt around the target. maxon lowers its gain near the target for this reason. The motor sensor alone cannot see play or a slipped hub.
- **Strength: medium to strong.** maxon explains it and shows bench tests with a 14:1 gear. A separate trade article gives the same layout. In maxon's springy-coupling test the peak error was about one sixth of the single-loop result. That figure is not for play.
- **Source.** [maxon dual loop note](https://support.maxongroup.com/hc/de/article_attachments/360010514459), sections "Control architecture", "Gain scheduler" and "Performance". [Machine Design, backlash instability](https://www.machinedesign.com/machine-design/article/21812727/backlash-instability).
- **Check.** Read the drive settings: which sensor feeds speed, and which feeds position?
- **Affects.** `topics/OUTPUTLOOP.md`.

### 9. Prepare a friction clamp exactly as its maker says: not polished, no threadlocker on the gripping faces

- **Why it works.** The torque rating assumes one particular friction. A mirror finish or a stray fluid changes it.
- **The number.** Fenner wants a shaft finish of 0.8 to 3.2 µm for its B-LOC compression hubs. It warns that smoother ground and polished shafting can make the connection fail. Its ratings contain no safety factor.
- **When it fails.** Makers differ on oil. Fenner supplies its own, while Tsubaki asks for a light coat and bans silicone and molybdenum lubricants. Never carry one maker's recipe to another.
- **Strength: medium.** Two makers, each speaking for its own product.
- **Source.** Fenner B-LOC compression hub pages, printed p. 35, local copy `fenner_bloc_compression_hubs.pdf`. Tsubaki catalogue, "Installation and Removal".
- **Check.** Read the finish on the shaft drawing. Keep threadlocker on the screws only, and only if the clamp maker permits it.
- **Affects.** Any clamp used under rule 5.

### 10. Thread a steel screw at least two diameters deep into aluminium, one into steel

- **Why it works.** The screw should break before the threads tear out. A broken screw is easier to notice and replace.
- **When it fails.** Softer alloys, printed plastic and special screws need a calculation or a threaded insert.
- **Strength: medium.** Widely repeated. We opened one maker's page, and it calls the figure a guideline.
- **Source.** [Nord-Lock, thread engagement in a tapped hole](https://www.nord-lock.com/insights/bolting-tips/2015/the-experts-thread-engagement-in-a-tapped-hole/).
- **Example.** M3 needs 6 mm of full thread in aluminium, and M5 needs 10 mm.
- **Check.** Count turns by hand. An M3 coarse thread advances 0.5 mm per turn, so 6 mm is 12 full turns.
- **Affects.** Frame and flange drawings.

## Rejected, or kept out of the ten

| Candidate | Why not |
|---|---|
| "Remove play by pushing the gears closer together" | Bad advice. KHK says it removes room for lubricant and causes early failure ([primer](http://khkgears.us/media/1224/a-primer-on-backlash-and-its-purpose-in-gear-designs.pdf), p. 30). |
| Play grows by 2 × centre error × tan(pressure angle) | True, same KHK page. At 20°, 0.1 mm adds 0.07 mm at the teeth. Useful only if we make our own gear housing, and we buy gears. |
| "Set screws keep only a quarter of their rating when reversing" | Folklore. We found it only in a search summary of a forum thread. |
| "A set screw added to a clamp collar weakens it" | Plausible, credited to Ruland, but the maker's pages refused our reader. Unverified. |
| "Use bolts of 65 % of yield or more" | Sandia repeats it from another author's experience. We did not open that source. |
| "Jam nuts lock a joint" | NASA warns that locks needing preload may not qualify (pp. 38, 85). |
| Brake mounting face square to the shaft within 0.08 mm | Real mayr limit for ROBA-stop sizes 2 to 8. It is a data-sheet value for another series, not a general rule. |
| "Drive stiffness and loop speed: keep a factor of three" | Our search found no source for the ratio in this chapter's material. Leave it to the control chapter. |

## What this page does not cover

- No open source we could read compared split washers, threadlocker and plain bolts side by side with numbers. The NASA statements are summary judgements.
- One Junker test paper (the standard sideways-shaking bolt test) was opened, but it studies prediction formulas and not locking methods: [Ince and Güden 2021](https://dergipark.org.tr/en/download/article-file/1675944).
- The Teknic, Nord-Lock, Machine Design, Schaeffler and igus bend-radius web pages were read through a summarising reader. Check their wording before quoting them. The PDFs were read directly as text.
- Slocum's own bearing chapter (Topic 10) was not reachable. Rule 6 rests on his principles chapter.
- Nothing here has been tried on our joint.
