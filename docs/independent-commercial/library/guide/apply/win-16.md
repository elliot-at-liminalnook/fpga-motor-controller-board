# Win 16: only a new order restarts the deadline

**Status: ready after a named decision (section 5).** Checked by reading only: every place exists and every old text fits, but nothing was compiled. The drive and board parts must go in together, for bare boards and unloaded motors only.

**The rule:** accept an order only if its number is 1 to 10 newer than the last one, in drive and board, and let a stop clear the stored number.

*2026-12-23. A proposal: no existing file was changed and nothing was compiled or run. Results marked "by hand" are sums. Item 16 of [EASY-WINS](../EASY-WINS.md), rule 27 of the [FIELD-GUIDE](../FIELD-GUIDE.md). Paths starting with `studies/`, `tests/`, `joint/`, `openstack/` or `vendor/` are under `independent/commercial/`. Find each place by its text: other proposals may move the lines.*

**Words.** *Order:* one message that tells a drive where to go. *Permission:* the 20 ms right to make torque that each order carries. *Order number:* 16 bits in the same register, 0x180. *Stop order:* mode 0. *Wrap:* after 65,535 the number starts again at 0.

## 1. The change and why

**Today an old order, repeated for ever, keeps the drive running.** `Arm` in our firmware patch 0102 sets the 20 ms for any number, old or new. The stop board never reads the number.

| Finding | Evidence | Confidence |
|---|---|---|
| Any number renews the permission | Code reading: `studies/patchreview/patches/0102-permission-latch.patch`, `Arm` | High |
| The board does not read 0x180 | Code reading: `studies/boardfirmware/fw/stopboard.c`, `regs` and `hear` | High |
| The maker's code can drop a whole message and send no answer | Code reading: `vendor/moteus/fw/moteus_controller.cc`, `CompleteFrame`; `vendor/mjlib/mjlib/multiplex/micro_server.cc:241-247` | High |
| "1 to 10 newer" alone would lock a stopped joint out | Three-vote review, [SECOND](../../orders/SECOND.md), changes 1 and 2 | High: simple arithmetic |
| Safety protocols also number their messages | [OPC UA Safety, 7.2.2.5](https://reference.opcfoundation.org/specs/OPC-10000-15/7.2.2.5): the receiver waits for a changed number, then wants exactly the expected one. **It is stricter than this rule:** a jump is an error there, and here up to 9 lost orders pass. Read through a page converter | Medium |

**The rule**

- **New:** `(number − last) mod 65,536` is 1 to 10. Ten orders of 2 ms are the whole permission.
- **Old:** the drive drops the order and sends no answer. The permission runs on towards its end.
- **Missing:** once a number has been seen, a position order without one is dropped too. A plain question is still answered.
- **A stop order is never refused.** It clears the stored number, and the next order sets it.
- **The board counts:** old +2, new −1, never below 0. At 4 it closes the brake while the drive holds. One repeat is harmless; two in a row stop the joint.

**What it does not find**

- A smooth wrong plan, or a sender that counts on while the planner hangs. The planner must write the number, not the sending loop.
- A new number in a damaged order. A message with a number but no mode still renews the permission, and a missing angle still means 0. That is R2 of [order-format](../../specs/order-format.md), a separate change.
- Settings in a dropped message. The clock (0x1d0) and the angle settings (0x130 to 0x133) act while the message is read, before the number is judged.

## 2. Every place to edit

### A. Drive: new file `studies/patchreview/patches/0105-newer-orders.patch`

It goes on top of fixes 0101 to 0104. Make it with `diff` from the tree that `hosts.py` builds, so that its line counts are right. It changes two files.

**A1. `fw/ext_reflex.h`, function `Arm`.** Replace the whole function and the comment above it. Old text to find: `void Arm(uint32_t value) {`

```cpp
  /// Main loop, at the end of a whole frame.  The upper 16 bits are the
  /// number of the order, the lower 16 the permission in milliseconds.
  /// False: not a new order.  It renews nothing and ends no trip.
  bool Arm(uint32_t value) {
    const uint32_t number = value >> 16;
    __disable_irq();
    const uint32_t ahead = (number - last_) & 0xffff;
    const bool newer = !have_last_ || (ahead >= 1 && ahead <= kAhead);
    if (newer) {
      last_ = number;
      have_last_ = true;
      // The host is there, so a retreat may go on ...
      lease_s_ = static_cast<float>(value & 0xffff) * 0.001f;
      // ... and a trip never ends during a retreat.
      if (!(retreat_left_s_ > 0.0f)) { cause_ = kNone; }
    }
    __enable_irq();
    return newer;
  }

  /// A stop: the next order may carry any number.
  void ForgetNumber() { have_last_ = false; }
  bool has_number() const { return have_last_; }

  // Orders come every 2 ms and the permission lasts 20 ms.
  static constexpr uint32_t kAhead = 10;
```

**A2. The same file, private members.**

| Old | New |
|---|---|
| `uint32_t token_ = 0;` | `uint32_t last_ = 0;  // number of the last accepted order` |
| `bool ended_ = false;` | the same line, then `bool have_last_ = false;` |

- `last_` moves with every accepted order, also during a contact retreat. The old `token_` stood still then, so good orders would soon have looked old.
- By reading, this takes no fast memory. Only functions marked `MOTEUS_CCM_ATTRIBUTE` go there (`vendor/moteus/fw/ccm.h`), and none of them changes. `motor.patch` has only 32 bytes left and a test expects exactly 32, so the build must confirm it.

**A3. `fw/moteus_controller.cc`, register 0x180.** The drive must wait for the end of the frame, because a stop may stand behind the number.

- Old: `case 0x180: { bldc_.ext_reflex()->Arm(v); return kSuccess; }`
- New: `case 0x180: { permit_ = v; have_permit_ = true; return kSuccess; }`

**A4. The same file, `CompleteFrame`.** Replace the whole function. Old text to find: `Action CompleteFrame() override {`

```cpp
  Action CompleteFrame() override {
    const bool numbered = have_permit_;
    have_permit_ = false;
    if (discard_all_) {
      command_valid_ = false;
      return kDiscard;
    }
    if (command_valid_ && command_.mode == BldcServo::Mode::kStopped) {
      // A stop is never refused, whatever number it carries.
      bldc_.ext_reflex()->ForgetNumber();
    } else if (numbered ? !bldc_.ext_reflex()->Arm(permit_) :
               command_valid_ && bldc_.ext_reflex()->has_number()) {
      // An old number, or an order that lost its number.
      command_valid_ = false;
      return kDiscard;
    }
    return kAccept;
  }

  uint32_t permit_ = 0;  // register 0x180 of the frame being read
  bool have_permit_ = false;
```

### B. Drive: build list and test senders

| File and line | Old | New |
|---|---|---|
| `studies/patchreview/build.py:19` | `('0101', '0102', '0103', '0104')` | `('0101', '0102', '0103', '0104', '0105')` |
| `studies/patchreview/README.md:7` | `` `patches/0101` to `0104` `` | `` `patches/0101` to `0105` `` |
| `studies/image/image.rs:56` and `:368` | `((k as i32 & 0x3fff) + 1) << 16` | `(k as i32 & 0xffff) << 16` |
| `studies/patchreview/review.rs:29` | `((h.count & 0x3fff) + 1) << 16` | `(h.count & 0xffff) << 16` |

- The senders wrap at 16,384 today. By hand (1 − 16,384) mod 65,536 = 49,153, so the new rule would refuse them. No run in `review.rs` is that long, so this is a repair for later, not a cause of failure now.
- The two `image.rs` lines are optional here: that study builds the old patches without 0105. Editing them makes its kept runs stale (`studies/image/study.py`, `HASH`).
- **The sender for real joints sends no number and no permission at all** (`openstack/interface/drive.py`, `_encode`). It must learn register 0x180 before this rule protects anything outside a test.
- `hosts.py` needs no edit: it takes every file in `patches/`. Run it again, and it writes `combined/motor.patch` and `motor-and-check.patch`. The two `first` files have no permission and stay the same.

### C. Board: `studies/boardfirmware/fw/`

**C1. `stopboard.h:60`, two edits in `sb_watch`**

| Old | New |
|---|---|
| `ang_age, poll_age; uint8_t have` | `ang_age, poll_age, ord_last; uint8_t have` |
| `pulled, counted; int32_t turns;` | `pulled, counted, ord_have, n_old; int32_t turns;` |

**C2. `stopboard.c:44`**

- Old: `uint32_t low, high, steps; int counted; } sb_regs;`
- New: `uint32_t low, high, steps, order; int counted, ordered; } sb_regs;`

**C3. `stopboard.c`, first line of `regs`**

- Old: `r->low = r->high = r->steps = 0; r->counted = 0;`
- New: `r->low = r->high = r->steps = r->order = 0; r->counted = r->ordered = 0;`

**C4. `regs`, before the line that starts** `if (reg >= 48 || (type != 3` **insert:**

```c
      if (reg == 0x180u && type == 2) { r->order = word(f->d + at); r->ordered = 1; }        /* number of the order, and the permission: our register */
```

**C5. `hear`, before the line that starts** `if ((r.low & 1) && r.v[0] == 10.f` **insert:**

```c
      if ((r.low & 1) && r.v[0] == 0.f) { w->ord_have = 0; return; }                          /* a stop: the next order may carry any number */
      if ((r.low & 1) && r.v[0] == 10.f && (r.ordered || w->ord_have)) {
        const uint16_t ahead = (uint16_t)((r.order >> 16) - w->ord_last);
        if (!r.ordered || (w->ord_have && (ahead < 1u || ahead > SB_AHEAD))) { w->n_old = w->n_old >= 2 ? 4 : (uint8_t)(w->n_old + 2); return; }      /* the drive drops it too */
        w->ord_last = (uint16_t)(r.order >> 16); w->ord_have = 1; if (w->n_old && w->n_old < 4) { --w->n_old; }
      }
```

**C6. `watch`, after the line** `if (w->poll_age > 100) { stop(w, K_HOLD, W_HOST); }` **insert:**

```c
  if (w->n_old >= 4) { stop(w, K_HOLD, W_HOST); }                                              /* the computer sends, but nothing new */
```

**C7. `stopboard.h`, after** `#define SB_ADC 4095u` **insert:**

```c
#define SB_AHEAD 10u                         /* newest order number accepted: 20 ms of permission at one order in 2 ms. The drive uses the same: kAhead in patch 0105 */
```

- **No new reason code.** "Computer silent" and "computer repeats itself" both show as `W_HOST`. A log cannot tell them apart; a code of its own would.
- **Senders without numbers still work.** The board starts counting only after it has seen a number. Today's recordings have none, so their decisions should not change.
- **A new start clears the count:** `sb_step` already sets the whole watcher to zero on entering "ready".
- **Memory:** 4 bytes a joint by hand, 16 in all.
- `studies/boardfirmware/emulate.py:56`: add 384 (0x180) to the list `[0, 1, 7, 15, 32, 40, 47, 48, 300, 480]`. This random list feeds only answers today, so it tests the reader, not the rule.

### D. Pages, step 1: true today, can go in now

| Place | Old | New |
|---|---|---|
| `topics/PATCHREVIEW.md`, before `## Pins at reset and shared pins` | (insert) | `**Found later, not repaired: an old order renews the permission.** The drive takes the 20 ms from any order, whatever its number. One old order, repeated for ever, keeps the motor on. By reading, not run. The repair is [proposed](../library/guide/apply/win-16.md).` |
| `topics/BOARDFIRMWARE.md`, after the line starting `- **A flooded bus.**` | (insert) | `- **An old order, repeated.** The program does not read the number in an order. It stops the joint only if the joint leaves that order's path. The repair is [proposed](../library/guide/apply/win-16.md).` |
| `topics/VIRTUALJOINT.md:22` | `The drive lets go 20 ms after the last one.` | `The drive lets go 20 ms after the last one it receives. Today a repeated old order counts too.` |
| `topics/VIRTUALJOINT.md:117` | `What could help, not tried: a counter in every order that the board checks, and limits` | `What could help: a counter in every order that the board checks ([tried later](WATCHMORE.md); it finds repeats, not drift), and, not tried, limits` |
| `topics/WATCHMORE.md:29` | `Today there is none` | `Today our patched order carries one, but nothing checks it` |
| `topics/WATCHMORE.md:125` | `and so is a number that leaps 0.1 s ahead.` | the same, then: ` This was tried with a number that never wraps. A real 16-bit number wraps after 131 s, and a stop must clear the stored one.` |

By hand: 65,536 ÷ 500 orders a second = 131 s.

### E. Pages, step 2: only after the tests in section 3 pass

| Place | Old | New |
|---|---|---|
| `topics/PATCHREVIEW.md`, the paragraph from step 1 | `**Found later, not repaired:` … | `**Found later: an old order renewed the permission.** Fix 0105 accepts only an order 1 to 10 newer than the last. A stop clears the number.` |
| `topics/PATCHREVIEW.md:22` | `unless the computer renews it.` | `unless a new order renews it.` |
| `topics/PATCHREVIEW.md:76` | `torque curve, and all four fixes` | `torque curve, and all five fixes` |
| `topics/PATCHREVIEW.md:90` | `Reflex and permission, with fix 0102` | `Reflex and permission, with fixes 0102 and 0105` |
| `topics/BOARDFIRMWARE.md`, the line from step 1 | `- **An old order, repeated.**` … | `- **A sender that counts on while the planner hangs.** The program refuses old order numbers, but it cannot see who made a new one.` |
| `topics/VIRTUALJOINT.md:22` | `Today a repeated old order counts too.` | `In these runs a repeated old order counted too.` |
| `topics/WATCHMORE.md:29` | `but nothing checks it` | `and fix 0105 and the stop board's program check it` |

- PATCHREVIEW also quotes cycle counts and free memory. Take them from the new build, not from here.
- BOARDFIRMWARE's marked tables come from `tables.py`. Rebuild them; do not type them.

### Does anything then contradict it?

I searched the main pages, `topics/`, `library/` and the project code, outside vendor and build, for the register, the old wrap, "permission", "lease" and the old sentences.

| Place | Result |
|---|---|
| `joint/image/combined/joint.patch:746`, `:1250` | **Keeps the old rule, on purpose.** Its files are fingerprinted by the locked prediction (`joint/predict.py`, `inputs`). VIRTUALJOINT therefore says "in these runs". When it is changed, edit A3 needs its own patch: the line after 0x180 differs there |
| `studies/image/patches/0003-reflex.patch`, `topics/IMAGE.md`, `FIRMWARE.md` | The first version. Both pages already say not to load it |
| `studies/watchmore/rules.c:25` | Compares numbers that never wrap. Right for that study, wrong for a real board. Do not copy it |
| `topics/BENCHDAY.md:105`, `topics/WATCHMORE.md:217` | Agree: they speak of a silent computer and of gaps |
| `library/orders/`, `library/pages/`, `library/audit/` | Dated reviews that quote the old text. Leave them |
| [order-format](../../specs/order-format.md), R2 to R11 | Goes further: field list, 50 mrad check of the first order, 20 ms cap, and R4 switchable. This win is its R3, R4, the clearing part of R5, and R10. **One difference:** here R4 is not switchable |

## 3. The tests to write first

### Test 1, drive rule, on a computer

**In words:** feed numbers to `Arm` and see which ones renew the permission. Then repeat one order for 100 ms and measure how long torque lasts. The same file is compiled against the old and the new header, so the old one must fail.

Sketch for `studies/patchreview/headers.cc`. **Not run:**

```cpp
// above main()
static bool took(ExtReflex& r, uint32_t n) { r.ISR_Update(g_analog, 0.0f); r.Arm(n << 16 | 20); return r.lease_s() > 0.01999f; }
template <class R> static void stop_order(R& r) { if constexpr (requires { r.ForgetNumber(); }) { r.ForgetNumber(); } }

// in main(), before the last number
{ ExtReflex r; r.Update(kStep); int n = took(r, 5); for (int i = 0; i < 5; i++) { n += took(r, 5); } number("same_number_taken", n); }
{ ExtReflex r; r.Update(kStep); int n = 0; for (uint32_t i = 0; i < 12; i++) { n += took(r, (65530 + i) & 0xffff); } number("wrap_taken", n); }
{ ExtReflex r; r.Update(kStep); took(r, 100); number("ten_ahead", took(r, 110)); number("eleven_ahead", took(r, 121)); number("one_behind", took(r, 109));
  number("far_before_stop", took(r, 610)); stop_order(r); number("far_after_stop", took(r, 610)); }
{ ExtReflex r; r.config.require_lease = true; r.Update(kStep); int on = 0;
  for (int i = 0; i < 3000; i++) { if (i % 60 == 0) { r.Arm(7 << 16 | 20); } r.ISR_Update(g_analog, 0.0f); on += r.ISR_Current(7.0f) == 7.0f; } number("repeat_torque_ms", 1e3 * on * kStep); }
```

| Result | By hand, today | By hand, with 0105 |
|---|---:|---:|
| `same_number_taken`, one new and five repeats | 6 | **1** |
| `wrap_taken`, 65,530 to 5 | 12 | 12 |
| `ten_ahead` / `eleven_ahead` / `one_behind` | 1 / 1 / 1 | **1 / 0 / 0** |
| `far_before_stop` / `far_after_stop` | 1 / 1 | **0 / 1** |
| `repeat_torque_ms`, within 0.07 | 100 | **20** |

**Three lines of `tests/test_patchreview.py` must change with it. This is a change of meaning, not a looser check:**

- `test_a_retreat_lasts_as_long_as_asked`: `retreat_repeating_host_ms` is expected to be 50 today. It becomes **19**, within 0.07. That host's last new order comes 1 ms before the trip, and 20 − 1 = 19 ms. A host that repeats itself now counts as gone. `retreat_counting_host_ms` stays 50.
- `test_removing_a_fix_brings_the_hazard_back`: replace `undo('(fresh && !(retreat_left_s_ > 0.0f))', 'fresh')` with `undo('if (!(retreat_left_s_ > 0.0f))', 'if (true)')`. Still 7 A by hand.
- The same test: add `undo('ahead >= 1 && ahead <= kAhead', 'true')`, and expect `same_number_taken` to be 6 again.

### Test 2, board rule, on a computer

**In words:** bring the program to "run". Send numbered orders every 2 ms, with healthy answers, pulses and angles. Then try each row below in a fresh copy. `board.order` needs an optional number that puts the bytes `09 80 03` and the 32-bit value in front (48 + 7 = 55 bytes, which fits in 64).

Sketch for `tests/test_boardfirmware.py`; `running` (as `stopped` there, but without its planned stop) and `feed` are helpers still to be written. **Not run:**

```python
def test_only_new_orders_count(self):
    for sent, end in (([1, 2, 2, 3, 4, 5], 'run'), ([1, 2, 2, 2], 'braked'), ([65534, 65535, 0, 1], 'run'),
                      ([1, 2, 502, 503], 'braked'), ([1, 2, 'stop', 502, 503], 'run'), ([None] * 6, 'run')):
        p = self.running(); self.feed(p, sent); self.assertEqual(p.stage(), end, sent)
```

| Sent | Count by hand | End |
|---|---|---|
| One repeat | 2, 1, 0 | run |
| Same number twice more | 2, 4 | **braked**, 4 to 5 ms after the last new order |
| Through the wrap | 0 | run |
| A jump of 500 | 2, 4 | **braked** |
| A stop order, then the jump | 0 | run |
| No numbers at all | 0 | run |

Today all six end in "run", so rows 2 and 4 must fail first. Look within 1.5 ms of the last order: "braked" lasts only about 45 ms.

### Test 3, the real drive program in the emulator

Add three cases to `studies/patchreview/review.rs`. They need builds, so they come after tests 1 and 2.

- **Repeat:** hold with permission, then send the same number each millisecond. By hand: fault 67 about 20 ms after the last new number, health wire silent, no answers. Today: it runs on.
- **Number lost:** hold with numbers, then send position orders without 0x180. No answers, and fault 67 at about 20 ms. The existing case `lease` covers the fault, not the missing answers.
- **Stop with an old number:** send mode 0 behind an old number. The motor must go off. Then order number 40,000 must run. This checks A4, which test 1 cannot see.

**Then run again, in this order**

1. `studies/patchreview/`: `hosts.py`, `emulate.py`, `build.py`.
2. `studies/currentcheck/build.py`, then its `study.py combined`. That stored result carries the fingerprint of the `motor+check` program, so `tests/test_currentcheck.py` fails without it.
3. `studies/patchreview/`: `check.py` and `check.py speed`.
4. The board: `run_all.sh program` and `run_all.sh joint`. Every stored board result carries the program’s fingerprint. The second is a heavy job.
5. The tests of all three folders.

Old results fail on purpose until then. No input of the locked prediction changes: it reads neither fix 0105 nor the stop board’s program (`joint/predict.py`, `inputs`).

## 4. What could go wrong, and how to undo it

| Risk | What limits it |
|---|---|
| **A repeated order now lets the arm fall for a moment.** The drive lets go at 20 ms; the brake grips at 28 to 36 ms. By hand 4 to 5 mm from rest at 0.4 m, tens of mm at top speed | Build the board rule with it, never the drive rule alone. No loaded joint until the comparison in section 6 is done |
| **A healthy joint stops because its numbers are wrong.** Two old orders in a row are enough | The planner writes the number and sends nothing if it has nothing new. Count old orders on the bench first |
| **The sender is faster than 2 ms.** At 1 ms, ten numbers are only 10 ms, so a 12 ms gap locks the joint until a stop | Change `kAhead` and `SB_AHEAD` with the order rate: permission ÷ period |
| **An old order waits in a queue during a stop.** It would set the number, and good orders would be refused | The sender empties its queue before it starts again. The next stop also clears it |
| **The drive runs with numbers but with `require_lease` off.** A gap of more than 10 orders then locks it until a stop, though no permission was asked for | Turn the setting on wherever the sender writes numbers |
| **A stop typed as text (`d stop`) does not clear the number** | On the bench, send the stop as a normal bus message, or restart the drive |
| **Drive and board hold different limits** | The comment names the twin. A test should read both files and compare the two tens |

**Undo:** delete patch 0105, take '0105' out of `build.py`, and restore the test lines. Run `hosts.py` and the builds again. For the board, remove edits C1 to C7. No saved setting is added, so a drive can go back without losing any. The sender edits in B are right either way and can stay.

## 5. The owner's decision

**May we build this rule into the drive's `motor` image and the board program now, for bare boards and unloaded motors only?** Yes or no.

- **Advice: yes.** It closes a hole that three reviewers confirmed, and it adds no parts.
- **Yes also means:** the joint image behind the locked prediction keeps the old rule for now.
- **No** still leaves step 1 of the page edits worth doing, because those sentences are true today.

## 6. What stays unproven

- **Everything here was read, not run.** The code has not even been compiled.
- **Is dropping better than obeying, when the board is healthy?** Undecided. A drive that obeys an old order still holds the arm. Repeat one order on 16 simulated machines, at random moments and at top speed, with each rule on and off. Load: heavy. It comes before any loaded joint. Both simulator doors number the orders by themselves today (`joint/image/chip.py:76`; `joint/image/build.py:65`), so they must first be able to repeat one.
- **How often healthy orders arrive twice, late or out of turn on a real bus.** Only a bench can tell.
- **That the real drive lets go at 20 ms and the real brake grips at 24 to 32 ms after its order.** Both are simulation or makers' figures.
- **Legs.** A leg that lets go is a fall. Not studied.

## Changed after attack

Checked against the patches, the board program, the maker's code and the tests, by reading only.

- **Code repaired (A1, A4).** The rule said that an order without a number is dropped, and the board counted it as old. The drive code obeyed it. Now both agree.
- **"Drops the whole message" was too strong.** The clock and angle settings in a dropped message still act. A number without a mode still renews the permission. Both are now stated.
- **OPC UA read again.** Its rule is stricter than ours: exactly the expected number, not up to 10 ahead. The old row did not say so.
- **Fast memory:** the reason was wrong. Data does not live there; marked functions do.
- **Missed places added:** the sender for real joints writes no 0x180, and the current-check study must be built and measured again.
- **`image.rs` edits are now optional:** nothing in this change needs them.
- **Test 2** called a helper that does not exist. It is now named as still to be written.
- **New risk:** numbers without `require_lease` can lock a drive after a gap.
- **Checked and kept:** all old texts, the 4 bytes a joint, the wrap sum, the 131 s, every row of the test 1 table, 19 ms in the retreat test, the 55-byte order and the page edits.
- **The fall, by hand:** 17.3 N·m ÷ 0.308 kg·m² = 56 rad/s². Drive off at 20 ms and brake at 36 to 37 ms gives 16 to 17 ms of free fall, 2.9 to 3.2 mm at 0.4 m. Braking at 139 rad/s² adds 1.2 to 1.3 mm. Total 4 to 5 mm, as stated, from rest only.
- **Is it less safe?** For one case, yes: today a healthy drive that gets one order for ever holds the arm still, and with this change the arm drops a few mm. That is why section 6 keeps it off loaded joints.
