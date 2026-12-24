# Repair 09: the three-current sum check

**The fault is real and the repair is small: ten lines in, two out. It has a price: noise is no longer smoothed, so 6 A may be too tight for a joint held at full current (section 6). It touches no result of the virtual joint, because no image we recommend contains the check.** Prove the repair first as a small extra patch, which takes seconds and retires nothing. Change the three old copies only at the next full rebuild, because that retires several studies.

**One correction to [prior 8](../guide/prior-8.md):** "misses a dead sensor above about 3 rad/s" holds once the arm has settled. In the first milliseconds after a sudden fault, under full load, the old check may still trip up to roughly 5 to 7.5 rad/s. So the planned emulator test at 5 rad/s could pass on the bad code. Section 2 uses a test that cannot.

*2026-12-23. Code reading and hand sums. Nothing was compiled, run or measured. All project numbers are simulation or estimates.*

**Words.** *Sum check:* three motor wires must carry currents that add up to zero, so a large sum means a bad reading. *Electrical speed:* joint speed × 15 (gear) × 20 (pole pairs); 5 rad/s at the joint is 1500 rad/s. *Overlay:* a small patch applied on top of the existing ones. *Supervisor:* our add-on `ext_supervisor.h`, which holds this check and others.

## 1. The fault

The supervisor smooths the current sum **with its sign** over 3 ms and only then compares it with the limit. On a turning joint a dead sensor makes the sum swing between plus and minus, so smoothing shrinks it below the limit and no alarm comes.

**Published sentences it affects**

| Page | Sentence | What to do |
|---|---|---|
| `topics/WATCHMORE.md`, below the 6 A / 8 A table | The patch "must be repaired before use" | Still true. Add this fault as a reason; the page names only the other one |
| `topics/GUARDPACK.md:32` and its catch table | "three-current sum 6 A" | The scores belong to the study's check, not to the patch. Say so |
| `topics/TELEMETRY.md:125` | The cheap fix is written, but left out "until another fault in it is repaired" | Two faults, not one |
| `library/guide/prior-8.md`, opening and finding 1 | "The firmware patch we would load" | **Wrong.** [PATCHREVIEW](../../topics/PATCHREVIEW.md) says to leave the supervisor out, and the joint's image does |
| `library/QUEUE.md:21` | Plant it at 5 rad/s; the old filter misses it | Plant it at 10 rad/s, or use the test below |

**Where the code is.** Paths are under `independent/commercial/`.

| File | Contains the check? |
|---|---|
| `firmware/patches/ext_supervisor.patch` | Yes, copy 1 |
| `studies/image/patches/0008-supervisor.patch` | Yes, copy 2, generated from copy 3 |
| `studies/image/master.patch` | Yes, copy 3, the source |
| `joint/image/combined/joint.patch` | **No** |
| `studies/patchreview/combined/*.patch` (four files) | **No** |
| `studies/guard/drivecheck.c` | A different, sound check: size of the sum over the limit, 10 steps in a row |

I compared the whole header in the three copies: identical, 226 lines each.

**The caller** is `ISR_ExtSupervise` in the same patches (copy 1 keeps it in `firmware/patches/0001-hooks.patch`). It adds `cur1_A + cur2_A + cur3_A` and turns the result into fault 61. It is correct and needs no change. Register 0x1c3 reports the smoothed sum; it stays as it is, because it is useful for seeing slow drift.

## 2. The test to write first

**Where:** `studies/patchreview/`. Its `headers.cc` already compiles our headers for the computer, so no emulator is needed.

**a. In `headers.cc`,** inside the existing `#if __has_include("fw/ext_supervisor.h")` part, after the block that prints `probe_17_bit`:

```cpp
  {  // the sum check, 20 kHz, 6 A. NAN stands for "motor not controlled in this step"
    auto watch = [](auto sum, float limit, int* steps, float* peak) {
      ExtSupervisor s; s.config.sum_limit_A = limit; s.Update(5e-5f, 0.0271f, 9.9e-6f, 0.1f, 20, 16384);
      ExtSupervisor::Inputs in{}; int result = 0, n = 0;
      for (; n < 2000 && !result; n++) { in.sum_A = sum(n); in.active = std::isfinite(in.sum_A); result = s.ISR_Update(in); *peak = std::max(*peak, std::abs(s.sum_A())); }
      *steps = n; return result;
    };
    // one dead sensor on a joint turning at 5 rad/s: 17.3 A swing, 1500 electrical rad/s, struck at 64 different moments
    int found = 0, first = 1 << 30, latest = 0, n = 0; float peak = 0, unused = 0;
    for (int k = 0; k < 64; k++) {
      const int r = watch([k](int i) { return 17.3f * std::cos(0.075f * i + k * 6.2831853f / 64); }, 6, &n, &peak);
      if (r == ExtSupervisor::kSum) { found++; first = std::min(first, n); latest = std::max(latest, n); }
    }
    number("sum_turning_found", found); number("sum_turning_first", found ? first : NAN); number("sum_turning_latest", found ? latest : NAN); number("sum_turning_peak_A", peak);
    watch([](int) { return 13.9f; }, 6, &n, &unused); number("sum_rest_steps", n);
    watch([](int) { return -13.9f; }, 6, &n, &unused); number("sum_rest_negative_steps", n);
    number("sum_nine_wrong", watch([](int i) { return i < 9 ? 40.0f : 0.0f; }, 6, &n, &unused));
    number("sum_ten_wrong", watch([](int i) { return i < 10 ? 40.0f : 0.0f; }, 6, &n, &unused));
    number("sum_healthy", watch([](int) { return 5.9f; }, 6, &n, &unused));
    number("sum_switched_off", watch([](int) { return 1000.0f; }, NAN, &n, &unused));
    number("sum_across_a_stop", watch([](int i) { return i == 5 ? NAN : i < 11 ? 13.9f : 0.0f; }, 6, &n, &unused));
  }
```

**b. In `hosts.py`,** after the line that starts `SHIPPED =`:

```python
SUM = HERE / 'repair/current-sum.patch'     # not in patches/: FIXED and combined/ leave the self-check out
```

The file has no number on purpose. [Card 16](../guide/apply/win-16.md) and [repair 12](12-lock-every-start.md) both already claim 0105 in `patches/`, and those two still have to agree.

and in `main`, change `'with fixes': run(FIXED)}` to `'with fixes': run(FIXED), 'sum repaired': run(SHIPPED + [SUM])}`.

**c. In `tests/test_patchreview.py`,** class `Headers`. Add `cls.sum = hosts.run(hosts.SHIPPED + [hosts.SUM])` to `setUpClass`, and:

```python
    def test_a_dead_current_sensor_on_a_turning_joint(self):
        """The sum swings by 17.3 A. Smoothed with its sign it never reaches 6 A; ten steps in a row do."""
        k = 5e-5 / .003; d = 1 - k; turn = 1500 * 5e-5
        gain = k / math.sqrt(k * k + 2 * d * (1 - math.cos(turn)))
        start = max(math.sqrt(1 + d ** (2 * m) - 2 * d ** m * math.cos(m * turn)) for m in range(1, 200))
        self.assertAlmostEqual(self.old['sum_turning_peak_A'], 17.3 * gain * start, delta=.03); self.assertLess(17.3 * gain * start, 6)
        self.assertEqual(self.old['sum_turning_found'], 0); self.assertEqual(self.sum['sum_turning_found'], 64)
        self.assertEqual(self.sum['sum_turning_first'], 10); self.assertEqual(self.sum['sum_turning_latest'], 28)

    def test_the_sum_check_at_rest(self):
        by_hand = math.ceil(math.log(1 - 6 / 13.9) / math.log(1 - 5e-5 / .003))
        for k in ('sum_rest_steps', 'sum_rest_negative_steps'): self.assertEqual((self.old[k], self.sum[k]), (by_hand, 10), k)
        for k, want in dict(sum_nine_wrong=0, sum_ten_wrong=2, sum_healthy=0, sum_switched_off=0, sum_across_a_stop=0).items(): self.assertEqual(self.sum[k], want, k)

    def test_each_part_of_the_sum_rule_is_needed(self):
        def undo(old, new):
            def change(name, text):
                if name != 'ext_supervisor.h': return text
                self.assertEqual(text.count(old), 1, old); return text.replace(old, new)
            return hosts.run(hosts.SHIPPED + [hosts.SUM], change)
        self.assertEqual(undo('std::abs(in.sum_A)', 'std::abs(sum_)')['sum_turning_found'], 0)
        self.assertEqual(undo('std::abs(in.sum_A)', 'in.sum_A')['sum_rest_negative_steps'], 2000)
        self.assertEqual(undo('sum_steps_ >= kSumSteps', 'sum_steps_ >= kSumSteps - 1')['sum_nine_wrong'], 2)
        self.assertEqual(undo('      sum_steps_ = 0;\n', '')['sum_across_a_stop'], 2)
```

**What it must show**

| Number | Today | Repaired |
|---|---:|---:|
| Moments at which the turning fault is found, of 64 | **0** | **64** |
| Largest smoothed sum, A | **5.73** | not compared |
| Steps until the alarm, turning, first / latest | none | 10 / 28 (0.5 / 1.4 ms) |
| Steps until the alarm at rest, 13.9 A | 34 (1.7 ms) | 10 (0.5 ms) |
| Nine wrong steps of 40 A | no alarm | no alarm |
| Ten wrong steps of 40 A | alarm | alarm |
| Healthy 5.9 A, check switched off, five steps either side of a stop | no alarm | no alarm |

**By hand**

- **The swing.** Holding takes 17.3 N·m ÷ (15 × 0.083 N·m/A) = 13.9 A. A dead sensor makes the current loop push more real current. With the joint's 600 Hz loop at 1500 rad/s, and the position loop holding the average torque, the sum swings by 17.3 A (section 6).
- **Smoothing.** One step is 50 µs, so the weight is 50 µs ÷ 3 ms = 0.01667 and the sum turns 1500 × 50 µs = 0.075 rad per step.
- Gain = 0.01667 ÷ √(0.01667² + 2 × 0.98333 × (1 − cos 0.075)) = 0.01667 ÷ √(0.000278 + 0.005529) = **0.2187**. That leaves 3.78 A.
- **Start-up** can add up to a factor 1.514, reached at step 37: √(1 + 0.537² + 2 × 0.537 × 0.934). So the largest value is 17.3 × 0.2187 × 1.514 = **5.73 A**, under 6 A.
- **Repaired.** The swing is over 6 A for 2 × acos(6 ÷ 17.3) = 2.433 rad, or 32 steps, then under it for 0.708 rad, or 9 to 10 steps. At the very worst moment that is 9 + 10 + 10 = 29 steps.
- **Which of the 64 moments is worst?** Number 6, at 6 × 2π ÷ 64 = 0.589 rad. The swing leaves the limit at 1.217 rad, so (1.217 − 0.589) ÷ 0.075 = 8.4: steps 0 to 8 count, nine in all. It returns at 1.925 rad, so (1.925 − 0.589) ÷ 0.075 = 17.8: step 18 is the first of the next ten. The alarm comes at step 27, the **28th**. Number 5 starts 9.7 steps before the limit, so it gets its ten at once.
- **At rest, old:** ln(1 − 6 ÷ 13.9) ÷ ln(0.98333) = 33.6, so 34 steps.
- **Nine steps, old:** 40 × (1 − 0.98333⁹) = 5.6 A. Ten steps: 6.2 A.

The 5.73 A sits only 5% under the limit. The sum is fixed arithmetic with no random part, so that is enough here. It would not be enough for an emulator run.

## 3. The repair

**The rule becomes the study's:** size of the unsmoothed sum over the limit, 10 control steps in a row. No setting is added. A new setting would change the layout of the saved group, and the maker's library then skips the saved group without a word ([patches review](../patches/REVIEW.md)). The counter uses a spare byte after the last flag, so by reading the object should not grow. The compiler has to confirm that.

### Old and new text, the same in all three copies

In the patch files every line below starts with one more `+`.

| # | Old | New |
|---|---|---|
| 1 | `    // Sum of the three phase currents.  NaN disables.` | three lines, see hunk 1 |
| 2 | `  enum Result { kGood = 0, kAngle = 1, kSum = 2, kStuck = 3, };` | the same line, then two new ones, hunk 2 |
| 3 | `      same_ = 0;` (six spaces; the only one) | the same line, then `      sum_steps_ = 0;` |
| 4 | `    if (std::abs(sum_) > config.sum_limit_A) { return kSum; }` | two lines, hunk 4 |
| 5 | `  volatile bool probe_requested_ = false;` | the same line, then two new ones, hunk 5 |

### Step A, now: the overlay

New file `studies/patchreview/repair/current-sum.patch`. Add a row for it to `studies/patchreview/README.md`: "Repair of the self-check's current sum. Not in any file to load."

```diff
Subject: [PATCH] Current sum: count steps over the limit instead of smoothing with the sign

Smoothing with the sign hides a dead sensor on a turning motor. Goes on top of image/0008.

For moteus dfd74db (Apache-2.0). This change is offered under the same licence.
Written by an independent study, not by the maker. Never run on hardware.
---
--- a/fw/ext_supervisor.h
+++ b/fw/ext_supervisor.h
@@ -42,7 +42,9 @@
     float limit_ohm = 0.0f;
     float filter_s = 0.003f;
 
-    // Sum of the three phase currents.  NaN disables.
+    // Size of the sum of the three phase currents, over this for kSumSteps
+    // control steps in a row.  Not smoothed: on a turning motor the sum of a
+    // dead sensor changes sign, and smoothing would hide it.  NaN disables.
     float sum_limit_A = std::numeric_limits<float>::quiet_NaN();
 
     // The encoder word has not changed at all for stuck_s, in which the q
@@ -75,6 +77,8 @@
   };
 
   enum Result { kGood = 0, kAngle = 1, kSum = 2, kStuck = 3, };
+  // As in the study which chose the limit, studies/guard/drivecheck.c.
+  static constexpr int kSumSteps = 10;
 
   struct Inputs {
     float d_V;
@@ -112,6 +116,7 @@
       probe_step_ = -1;
       wait_ = 0;
       same_ = 0;
+      sum_steps_ = 0;
       return kGood;
     }
 
@@ -132,7 +137,8 @@
     const float limit = config.limit_V +
         config.limit_ohm * (std::abs(in.d_A) + std::abs(in.q_A));
     if (size2 > limit * limit) { return kAngle; }
-    if (std::abs(sum_) > config.sum_limit_A) { return kSum; }
+    sum_steps_ = std::abs(in.sum_A) > config.sum_limit_A ? sum_steps_ + 1 : 0;
+    if (sum_steps_ >= kSumSteps) { return kSum; }
 
     if (in.raw != old_raw_ || same_ == 0) {
       old_raw_ = in.raw;
@@ -221,6 +227,8 @@
   int32_t low_ = 0;
   int32_t high_ = 0;
   volatile bool probe_requested_ = false;
+  // In the spare bytes behind the flag, so that the object does not grow.
+  uint8_t sum_steps_ = 0;
 };
 
 }
```

The counter cannot overflow. At 10 the caller sets the fault, control ends, and the next step clears it. An empty limit (NaN) makes the comparison false, so "off" stays off.

### Step B, at the next full rebuild: the three copies

1. **`master.patch` and `0008`:** do not edit them by hand. Run `patchset.py --edit`, make the five changes in `build/image/master/fw/ext_supervisor.h`, then `patchset.py --write`.
2. **`firmware/patches/ext_supervisor.patch`:** make the same five changes, and change `@@ -0,0 +1,226 @@` to `@@ -0,0 +1,234 @@`.
3. **Delete the overlay** and the `SUM` line. `sum repaired` becomes `as shipped`. The expected "today" values stay in the test: take them from the old line through the `change` hook of `hosts.run`.
4. **Add a test that the header in copies 1 and 2 is the same text,** so that they cannot drift apart.

Repair the other known fault of this header in the same rebuild (PATCHREVIEW, row 15: a fine angle sensor is called stuck). Otherwise the image is built twice.

## 4. What it retires

**Step A retires nothing.** `results/headers.json` gains new keys, and `results/build.json` gains the two images of A4. Every old key must keep its value, and `combined/*.patch` must come out byte for byte the same. If `git diff` shows a change there, stop: the images named in `build.json` were built from those files.

**Step B retires these:**

| Result | Why | How to handle it |
|---|---|---|
| `studies/image/results/*`, images `full`, `lowtrip`, `fivems` | `test_images_are_of_these_patches` compares source hashes | Rebuild and rerun. `none`, `counter`, `nocheck` do not contain the supervisor |
| `studies/currentcheck/results/`, images `image`, `image+check`, `image+wire+check` | The test compares hashes of all eight patches (`dd7784fb48b4` for 0008) | Rebuild and rerun |
| `studies/faultwire/results/`, image `all` | `build.json` lists the 0008 hash. I saw no test that notices | Rebuild and rerun, or mark as "older 0008". Do not leave it silent |
| `studies/patchreview/results/`, `seventeen` and the `as shipped` emulator rows | Built with 0008 | Rebuild with the above |
| `firmware/results/*`, images `supervisor` and `all` | Same check, older image. I found no hash test for these patches | Rerun, or mark as "before repair 09" |

**The locked joint prediction stays valid.** `joint/predictions/first-heavy-joint.json` locks `joint.patch` (`bc70aa1fe74298e0`), which has no supervisor.

**Do not** loosen a hash test, or write new hashes beside old results. Keep each old result in Git and name its commit.

**Later, putting the check into the joint's image is a separate change.** It would alter `joint.patch`, so it retires the locked prediction and needs a new prediction file beside the old one. Two limits apply: the maker's library takes 16 settings groups, and the whole supervisor costs about 460 cycles per step. A lone sum check inside our existing current check would be cheaper. That design is not written.

## 5. What to rerun

| Step | Load | Estimate and basis |
|---|---|---|
| A1. The new tests with `cls.sum = hosts.run(hosts.SHIPPED)`, so without the overlay: must fail, 0 of 64 | light | `hosts.py` calls itself "a few seconds" for two compiles; five more here, so under a minute |
| A2. The same with the overlay | light | the same |
| A3. `hosts.py`, then `git diff` on `combined/` | light | a few seconds |
| A4. Two emulator images, `shipped` and `sum`, and the case below on each | light to medium | A similar joint build says "under two minutes"; the case itself is not timed |
| B. Full rebuild and all studies in section 4 | **heavy** | By file times: image study 18 min after its build, firmware 20 min, currentcheck 33 min, faultwire 98 min. About **3 hours**, builds partly included |

File times include pauses and waiting, so treat the 3 hours as a rough guide.

**The emulator case.** Put it in `studies/patchreview/review.rs`, before `main`, and add `"sumfast" => sum_fast(elf, board, pwm),` to the `match` there. Do not put it in `firmware/crate/more.rs` or `studies/image/image.rs`. Those programs are fingerprinted, so one new line there throws away every kept run of both studies (`firmware/measure.py`, `run`; `studies/image/study.py`, `key`).

```rust
/// Repair 09: one current sensor dies on a fast motor. 1319 electrical rad/s, 3.7 A.
/// The other two checks of the supervisor stay off: that is their default.
fn sum_fast(elf: &str, board: Board, pwm: u32) -> Res<()> {
    let confs = [("servo.pid_dq_hz", "600"), ("ext_supervisor.sum_limit_A", "4.5")];
    for (name, dead) in [("healthy, fast, loaded", false), ("phase A sensor dead, fast, loaded", true)] {
        let mut b = Bench::new(elf, board, pwm)?;
        b.conf("servo.default_timeout_s", "nan")?;
        for (k, v) in &confs { b.conf(k, v)?; }
        b.enter_position("d pos nan 0 nan")?;
        b.set_load(0.1);
        b.m.command("d pos nan 30 nan")?;
        b.isrs(period_isrs(b.period_cycles(), 0.8))?;   // inject_case waits 0.15 s: only 7.5 rev/s by then
        b.start_log();
        b.isrs(3)?;
        let at = b.m.cpu.cycle_count;
        if dead { b.m.soc.borrow_mut().inject.current_counts[0] = Some(2048); }
        let seen = b.watch(0.3, 0.5)?;
        b.report("sumfast", name, at, &seen)?;
    }
    Ok(())
}
```

**The two images.** Add to `ORDER` in `studies/patchreview/build.py`, then run `build.py shipped sum`:

```python
    'shipped': [*IMAGE.values(), *WIRE],                                      # with the old current sum
    'sum': [*IMAGE.values(), *WIRE, HERE / 'repair/current-sum.patch'],       # the same, repaired
```

Run `emulate.py`, then `review ELF n1 20000 sumfast` with `WIRES=0` for both images. **Not on c1 at 30 kHz:** with every addition in, its longest control step takes 5,390 of 5,666 cycles ([IMAGE](../../topics/IMAGE.md)), so a failure there could come from lack of time.

- **By hand.** 0.1 N·m ÷ 0.0273 N·m/A = 3.66 A. The sum swings by about 2.13 × 3.66 = 7.8 A at first. Old: at most 7.8 × 0.363 = **2.8 A**, under 4.5 A, so no fault 61.
- **New:** at 20 kHz the swing turns 0.066 rad per step. It is over 4.5 A for 1.91 rad, or 28 to 29 steps, then under it for 18 to 19. The worst moment needs 9 + 19 + 10 = 38 steps, or 1.9 ms. The status is read every 0.5 ms, so **fault 61 shows within about 2.5 ms**.
- **The healthy row** must run to the end in both.
- **`speed_before` must be over 29 rev/s** in every row, or the run proves nothing. The stored "fast" case asks for 30 but is struck at 7.5 rev/s, because the motor is still speeding up (`firmware/results/function.jsonl`). At about 50 rev/s² it needs 0.6 s.

## 6. Expected result, and what would change our advice

**At which joint speed does each version stop working?** Limit 6 A, 20 kHz, load as in the virtual joint:

| | Old patch | Repaired |
|---|---:|---:|
| Fault present, arm settled | about **3.3 rad/s** | about **15 rad/s** |
| First milliseconds after a sudden fault, every moment caught | up to about 5 rad/s | not the limit |
| First milliseconds, some moments caught | up to about 7.5 rad/s | not the limit |

- **Why two answers for the old patch.** Just after the fault the drive still orders 13.9 A, and the average torque is 1.64 times too high. The position loop needs about 0.308 kg·m² ÷ 15.5 N·m·s/rad = 20 ms to cut that back. The filter needs only 3 ms, so it sees the larger swing first.
- **At 5 rad/s:** 2.04 × 13.9 = 28.4 A at first, of which 0.22 to 0.33 pass: 6.2 to 9.4 A. That is over 6 A, but by as little as 4%. The low end is a fault that strikes where the filter has no start-up swing.
- **At 10 rad/s:** 23.5 A at first, at most 0.19 passes: 4.5 A. The old patch is blind at every moment.
- **Where 2.04 and 1.64 come from.** The drive sees one third of the current along the dead phase. I solved the current loop for that, with a bandwidth of 600 Hz (`joint/outside/data.py:34`). A perfect loop would give 3 and 2, as prior 8 used.
- **Limits of this sum:** ideal motor, no delay, no friction, current grows at once. A smaller load lowers every speed for the old patch. It can also blind the repaired one: a swing under 6 A is never seen.

**The price: noise is no longer smoothed.** By prior 8's sum, a healthy x1 with sensors zeroed warm can reach 5.7 A at 60 A. That leaves 0.3 A of room at the worst corner, and noise can cross it.

- The maker's figure is about 0.62 A RMS in the sum (`vendor/moteus/fw/test/simulation_fixture.h:195-200`). So 0.3 A is 0.48 times the usual noise, and one step in three (31%) is over the limit.
- Ten in a row: 0.314¹⁰ = 9.4 × 10⁻⁶. At 20,000 steps a second that is 0.314¹⁰ × 0.686 × 20,000 = 0.13 alarms a second: **one false stop in about 8 s at that corner**.
- The old filter cuts such noise to √(0.01667 ÷ 1.98333) × 0.62 = 0.057 A, so it had over 5 times the noise as room there.
- At 8 A the room is 2.3 A, or 3.7 times the noise, and ten in a row is out of the question. At 14 A of holding current it is no problem at 6 A either.
- *Limits:* every error at its worst sign, 60 A held at standstill, and noise that is independent from step to step. That corner is rare. The sum shows where to test, not how often a real joint stops.

The study's check, which works the same way, stopped no healthy joint in [GUARDPACK](../../topics/GUARDPACK.md)'s 42 test runs. I did not check whether any of them held near 60 A. The added time is a few cycles per step by reading; it was not measured.

**So job 4 needs one more healthy case:** 60 A held at standstill, worst sensor errors, 0.36 A of noise per phase. If it stops, report it and choose the limit again, in amps or growing with current. Do not bring the signed filter back.

**What would change our advice**

- **The overlay test does not give 0 and 64:** this page's reading of the code is wrong. Stop and find out why.
- **The emulator's old image gives fault 61 in the fast case:** the harm is smaller than we say. Keep the repair, but soften the published sentence.
- **The repaired image stops a healthy run:** do not raise the count or the limit until it passes. Report the false stop and reconsider the limit in [FALSESTOP](../../topics/FALSESTOP.md).
- **Queue job 4 leaves over 4 bad runs of 16:** second current sensors, or Revision E's monitor, become worth their price again.

A pass does **not** change the main advice. It only allows job 4 to start, with a check that matches the one we scored.

## 7. What stays unproven

- **False stops at high current.** See "The price" above. This is a hand sum, and it argues against switching the check on at 6 A before job 4.
- **Not run:** the C++, Python and Rust above, the hunk line numbers, and the claim that the object does not grow. I counted the lines by hand against copy 2.
- **Three sensors that all read low together.** The sum is zero. No version of this check sees them.
- **A stuck sensor at rest, or a dead one near a zero crossing.** About 10% of resting positions stay hidden at 6 A (prior 8, sum B).
- **Real noise near full output.** Ten steps in a row should ride over single jumps. Nobody has measured it on a real x1.
- **Other control rates.** Ten steps last 0.33 ms at 30 kHz and 0.67 ms at 15 kHz. The speed at which the repaired check goes blind moves with that.
- **The full virtual joint with this check and its real brake.** That is job 4, and it first needs the check in the joint's image.
- **The rest of the supervisor.** This repair does not clear it for use. PATCHREVIEW row 15 is still open.

## Sources

- **Code read:** the files named above; the emulator's `inject_case` in `emulator/crate/src/bin/probe.rs`; current readings in `vendor/moteus/fw/bldc_servo.cc:1019-1021`; the current transform in `vendor/moteus/fw/foc.h:78-87`.
- **Model inputs:** `joint/outside/data.py:21-35`. Estimates and maker's values, as listed there.
- **Earlier pages:** [prior 8](../guide/prior-8.md), [WATCHMORE](../../topics/WATCHMORE.md), [its page review](../pages/WATCHMORE-REVIEW.md), [PATCHREVIEW](../../topics/PATCHREVIEW.md), [FALSESTOP](../../topics/FALSESTOP.md).
- **Confidence:** high for the fault, the copies and the test arithmetic. Medium for the speeds in section 6. Low for the 3 hours, and for the false-stop rate at 60 A.

## Checked by a second reader

*2026-12-23. By reading and by hand. Nothing was compiled or run.*

**What was wrong, now corrected above**

- **The price was understated.** The page gave 0.3 A of room at 60 A but left out noise. With the maker's noise figure, that corner could stop a healthy joint in about 8 s. The old filter hid the fault, but it also hid this noise.
- **The emulator case sat in the wrong files.** A new line in `more.rs` and `image.rs` changes the fingerprint of two test programs, so "retires nothing" would have cost every kept run of two studies. It now sits in `review.rs`, which no result fingerprints.
- **It named the wrong board.** c1 at 30 kHz with every addition has only 5% of its control step left. The case now uses n1 at 20 kHz, with new hand numbers. The page also did not say how to build the two images.
- **The file name clashed.** Card 16 and repair 12 both use 0105, and also clash with each other. The overlay now has no number.
- **The slowest of the 64 moments is exactly 28 steps,** not "27 to 29". The test now asks for 28.
- **At 5 rad/s the old patch clears 6 A by 4%, not 10%.** That strengthens the warning about testing at that speed.
- **A comment in the patch gave a wrong reason.** The spare byte keeps the object from growing; it has nothing to do with fast memory.

**Checked and kept**

- All five old texts exist once in each of the three copies. All five hunks have the right start lines and line counts.
- The new test, traced against today's header: 0 of 64, 5.73 A, 34 steps at rest. Against the repaired one: 64 of 64, 10 and 28 steps. Each of the four "undo" texts occurs once and gives the stated result.
- The swings of 17.3, 28.4 and 23.5 A, and the limits of 3.3, 7.5 and 15 rad/s, worked out again from the current loop.
- The caller, the reset of the counter after a fault, and the "off" setting.
- No existing test reads the new files in a way that fails. The fault-number test does read every patch under `studies/`, but the overlay defines no fault number.
- **Cards 5, 7, 14 and 15** touch none of these files. **Card 16** edits `headers.cc`, `build.py`, `review.rs` and the same test file, but no line used here.
- **The repair removes the fault, it does not hide it.** Two blind spots stay: swings under 6 A, and three sensors wrong by the same share.

**Still needs a run:** steps A1 to A4, the object size, and the 60 A healthy case with noise. The last one decides whether 6 A can stay.
