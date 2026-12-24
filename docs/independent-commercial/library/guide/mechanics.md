# Mechanics: seven rules, and where we stand

**Our biggest gap is the end stop: we recommend one but never sized it. By hand it must take about 190 N·m on the real bench arm.**

Written 2026-12-23 by reading only. Joint loads are simulation or hand estimates, not measurements. Evidence paths start at `docs/independent-commercial/`; [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) is the joint's parts list. Costs and hours are guesses.

**Words.** *Preload*: the squeeze a tightened screw keeps. *Play*: free movement before gear teeth touch. *Threadlocker*: thread glue. *Dowel*: a tight pin against sideways load.

## 1. Size every part for the largest torque that reaches it, not the motor's torque

- **Why:** brakes and impacts exceed the motor. Ours: load 17, motor 50, brake stop 84 simulated and up to 165 N·m by hand.
- **Fails when:** a peak is missed, or a still-load rating is used for shocks. REV warns that shock can break its gear inside static limits.
- **Strength:** strong (arithmetic).
- **Source:** [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings).
- **Check:** one table, rotor to hand: part, worst torque, rating.
- **OUR STATUS: missed in the parts list.** PARTS stops at 84 to 105 N·m. `library/followup/creeping-clamp.md` uses 165. **Fix:** put that table in PARTS. Free, 1 hour.

## 2. Make friction carry the joint with 35 % less preload, 5 % settling and friction of 0.10

- **Why:** screws loosen when parts slip sideways. Use 0.20 only for bare metal, cleaned by a proven process.
- **Fails when:** faces are oily or painted, or threads are soft. Then add dowels.
- **Strength:** strong for the method (NASA).
- **Source:** [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf), pp. 22, 25, 35, 36, 51.
- **Check:** screws × preload × 0.65 × 0.95 × friction × circle radius.
- **OUR STATUS: partly followed.** `library/followup/creeping-clamp.md` plans seven M6 screws on a 50 mm circle, plus a pin, and claims 279 N·m.
  - Preload is about 15.3 N·m ÷ (0.2 × 0.006 m) = 12,750 N. (0.2: rule of thumb.)
  - At friction 0.10 the ring holds **138 N·m, below 165**. At 0.20 it holds 276.
  - The motor's M3 ring, at 1.4 N·m each, needs five screws at 0.10 to carry that page's 11 N·m. The page says three. The real count: unverified.
  - **Fix:** clean, bare faces, and a pin sized for the full load. A few dollars, 2 hours.

## 3. Size an end stop for motion plus motor push, then multiply by 1.2

- **Why:** a runaway motor keeps pushing. Peak torque = 1.2 × (½ × inertia × speed² + torque × stopping angle) ÷ stopping angle.
- **Where:** on the moving link, so it works even if a hub slips.
- **Fails when:** the stop is not a hydraulic damper. Rubber or bare metal can peak higher.
- **Strength:** strong for the energy; medium for 1.2 (one supplier).
- **Source:** [HPC shock absorber formulae](https://shop.hpceurope.com/docTech/an/TechAmortisseurDeChocs%2Epdf), case 8 and "Reactive force", PDF p. 2.
- **Check:** do the sum at the software's top speed.
- **OUR STATUS: missed.** `topics/HOLDARM.md` recommends damped stops. PARTS lists none, and `topics/VIRTUALJOINT.md` models none.
  - Model arm, 5.2 rad/s, assumed 0.1 rad stopping angle: 10.9 J gives 131 N·m.
  - Real bench arm (0.70 kg·m², `library/followup/true-arm.md`) at 4.7 rad/s: 9.2 + 6.7 = 15.9 J, so **about 190 N·m**.
  - **Fix:** add a damped stop to PARTS and the frame drawing. Price unknown; half a day.

## 4. No bare set screws, no split washers; use a torque wrench, locked threads and paint marks

- **Why:** a set screw bears on one spot; one kept loosening at about 1 N·m. A split washer needs the preload it should protect.
- **Fails when:** wet threadlocker reaches a brake or friction clamp. **Our brake's maker forbids it on the rotor screws** and recommends pre-coated screws.
- **Strength:** strong on washers (NASA and a gear maker); medium on set screws (one builder).
- **Source:** NASA-STD-5020B, p. 84. Next two in `docs/datasheets/library/`: Harmonic Drive HPG catalogue (12/2014), p. 32. mayr B.8981.EN (23/11/2023), section 9.1, p. 23. [Build log](https://blog-575.pages.dev/2019/01/11/pinions-set-screws-and-glue).
- **Check:** paint-mark each screw and hub; look again after an hour.
- **OUR STATUS: followed on paper** in `library/gears/failure.md` and `library/upkeep/service.md`. The service plan keeps threadlocker off brake linings, but neither it nor PARTS names the coated rotor screws. **Fix:** one line in each. A few dollars, 15 minutes.

## 5. Measure play at the output before tuning, and again after any overload

- **Why:** motor-side control cannot remove play. At 0.4 m, 10 mrad (0.57°) is 4 mm.
- **How:** lock the input and push both ways at two torques. What grows with torque is twist; the rest is play.
- **Fails when:** gravity holds the teeth on one side and hides it.
- **Strength:** strong. Six printed actuators measured up to 23 mrad, their main steady position error.
- **Source:** [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249v1), section IV-E.
- **Check:** unpowered, no hanging weight, lever and dial gauge.
- **OUR STATUS: followed on paper, not done.** `library/procedures/gear.md` separates play from twist without power, but is not yet approved for use. `topics/BENCHDAY.md` lets a joint lift without passing play. **Fix:** make the unpowered test the first bench step. Over $430; hours not estimated.

## 6. Let bearings carry the arm; the gear should feel torque only

- **Why:** side load bends the shaft and spoils tooth contact.
- **Fails when:** two bearing sets are out of line.
- **Strength:** medium to strong: a gear maker's warning, one robot whose shoulder flexed.
- **Source:** REV page above. [Build log](https://blog-575.pages.dev/2019/05/22/results-from-maker-faire-2019).
- **Check:** on the drawing, the arm's weight must reach the frame without crossing the gear.
- **OUR STATUS: followed on paper.** PARTS and `library/gears/SECOND.md` (change 1) require bearings. None is named or drawn. **Fix:** choose one bearing rated for tilt, or a spaced pair. Price unknown; half a day.

## 7. Glue the encoder magnet at every join

- **Why:** the drive steers current by this magnet. Our motor has 20 pole pairs, so 1° of slip is 20 electrical degrees. At 4.5° the torque is zero.
- **Fails when:** heat softens the glue.
- **Strength:** medium to strong; the drive maker requires it.
- **Source:** [moteus calibration troubleshooting](https://mjbots.github.io/moteus/troubleshooting/calibration), "Magnet attachment".
- **Check:** compare the calibration offset after the first hot run.
- **OUR STATUS: missed on the build pages.** `library/angle/SECOND.md` (change 5) asks for it but says "no reference". This is one. `topics/FIRSTJOINT.md` lacks a gluing step. **Fix:** add it. A few dollars, 15 minutes plus curing.

## Rejected or left out

- **Overload budget:** sound, but the only formula is for another maker's gears.
- **Cable twist of 180° per metre:** one cable's rating, valid to 180 °/s; our joint reaches about 300.
- **Bearings three shaft diameters apart:** flat joints rarely have room.
- **Threads two diameters deep in aluminium:** often insufficient, says its source.
- **Print along the load; fast loop on motor:** we should not print this path; control chapter.
- **Glue at one fifth of rated strength; recheck play after 10 hours:** one builder's margin; an invented interval.
- **Trap loose parts; clamp maker's recipe:** single cases; only if we buy a clamp.
- **Stop sized for 50 N·m; "never use a key":** ignores impact; too broad.
