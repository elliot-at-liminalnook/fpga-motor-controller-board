# Change 6: write the battery charging rules

**Status: ready after a named decision.** The decision is in section 5: finished packs only, yes or no. Edits C and D (lead-acid) need no decision and are ready now. Checked by reading; no test was run.

**Add one short section, "If you ever buy a lithium pack", to `topics/FIRSTJOINT.md`, and link it where the battery is chosen. In the same edit, say "lead-acid" wherever our pages allow a small 12 V battery.** Text and one small test. No purchase, and "do not buy a pack yet" stays.

*2026-12-23. A proposal: no other file was changed, no test was run, nothing was built or measured. Item 6 of [Easy wins](../EASY-WINS.md), rule 55 of the [Field guide](../FIELD-GUIDE.md). Paths are under `docs/independent-commercial/` unless they start with `independent/`.*

## 1. Why

- **The total voltage hides one bad cell.** By hand: nine cells show 36.9 V in total. That can be nine at 4.10 V. It can also be eight at 4.075 V and one at 4.30 V: 8 × 4.075 + 4.30 = 36.9 V. Only a reading of each cell shows the difference.
- **A builder never sees the rules.** `RECOMMENDATION.md`, `topics/PACKAGE.md` and `topics/FIRSTJOINT.md` give no lithium charging rule. The full advice sits in [Battery fires](../../battery/fire.md).
- **Our present words let a lithium battery in by accident.** Six places on three pages allow a "small sealed" battery and never say which kind. [Battery fires](../../battery/fire.md), finding 6, describes a lithium battery sold to replace a sealed lead-acid one that burned.

**What it does not do.** Rules lower the chance of a fire. They do not stop a cell that has already begun to heat itself. `EASY-WINS.md:3` says two items "prevent a battery fire"; "make a battery fire less likely" would be truer.

### What the sources support

| Claim | Source, opened for this page | Type | Confidence |
|---|---|---|---|
| Balance-charge packs of two or more cells in series, with a charger that monitors each cell. Never leave it unobserved. Heat-resistant, nonflammable, nonconductive surface. Unplug when done | [MIT guidance](https://ehs.mit.edu/wp-content/uploads/2019/09/Lithium_Battery_Safety_Guidance.pdf), section 4.3, printed p. 5 | University guidance, no test data | Medium |
| Not above 4.2 V "for most batteries", not below 3 V | same | same | Medium. The cell maker's sheet decides |
| Store out of the device, at 60 to 70% charge, about 3.8 V a cell | same, section 5.1, printed p. 6 | same | Medium |
| One candidate cell, Molicel P42A: charge to 4.2 V, at 0 to 45 °C. The sheet allows discharge to 2.5 V | P42A data sheet p. 1, `docs/datasheets/library/molicel_inr21700-p42a.pdf` | Maker's specification | High for this cell. We have not chosen it |
| A battery helps with braking energy only if never charged above about 75 to 80% | `independent/commercial/vendor/moteus/docs/guides/electrical-setup.md:106` | Maker's guide | Medium: no test given |

The points on mixed chargers, alarms, storage fires and fire bags come from [Battery fires](../../battery/fire.md), findings 2 to 8. I did not reopen those sources.

### Two corrections to the short version in Easy wins

1. **A finished pack may not offer a balance plug.** The pack's own electronics (the *BMS*, the board that watches and disconnects the cells) then do the balancing. So the rule must be "each cell is watched, by the charger or by the pack", not only "a charger that balances". MIT says the same of laptop packs: use the maker's own adapter (section 4.3, printed p. 4).
2. **"Never below 3 V" does not match our simulation.** The model calls the pack empty at 2.9 V a cell at rest, and 2.9 × 0.95 = 2.755 V a cell under load. For nine cells that is 24.8 V (`independent/commercial/studies/package/spec.py:12`). At 3 V a cell nine cells give 27.0 V. **Keep 24.8 V as a cautious sizing case and label it; do not use it as the running limit.** MIT does not say whether its 3 V is read at rest or under load. We take it under load, which is the stricter reading. That is our choice.

## 2. The edits

Find each place by its text, because line numbers will move when other proposals are applied.

### A. The rules: `topics/FIRSTJOINT.md`

Insert before the heading at line 215, exact old text `## Commands`. New text, placed above it:

```markdown
### If you ever buy a lithium pack

**Not now: no step on this page uses one.** These rules lower the chance of a fire. They do not stop a cell that is already heating itself. The pack maker's own limits come first wherever they are stricter.

1. **Buy a finished pack and the charger its maker names for it.** Do not build one or mix makers. Ask for a written statement that the pack watches every cell's voltage, its current and its temperature, while charging and while in use.
2. **Each cell must be watched and balanced,** by the charger or by the pack's own electronics. The total voltage hides one bad cell. If neither shows you the cell voltages, choose another pack.
3. **Never above 4.2 V or below 3 V a cell, read under load.** For nine cells that is 37.8 V and 27.0 V in total. Some kinds of cell have a lower upper limit. Before the pack gets that low, bring the joint to rest on its lower stop or a closed brake: a pack that switches itself off takes the drive's power with it. If a cell is found below 3 V at rest, do not charge it: ask the maker.
4. **Charge it off the robot, on a surface that cannot burn or conduct,** with nothing flammable near, a smoke alarm in the room, and never between you and the way out.
5. **Stay awake and in the room.** Know how to cut the charger's power from outside it. Unplug when it is done, and keep an eye on the pack for a while: some test packs began heating themselves after charging had ended.
6. **Only within the maker's charging temperatures.** One cell we looked at allows 0 to 45 °C. Let a warm pack cool first.
7. **Write down every cell's voltage before and after.** If one cell drifts further from the others each time, stop using the pack.
8. **Store it out of the robot, part charged, about 3.8 V a cell.** Many battery fires start with no charger attached.
9. **Dropped, crashed, wet, swollen, or smelling odd: do not charge or use it.** Ask the maker or your local waste service what to do.
10. **Smoke or hissing: leave, close the door, call the fire service.** Do not carry it. Do not count on a fire bag.

If the pack must also soak up braking energy, stop charging at 75 to 80% ([Regen](REGEN.md)). Ask the maker whether the pack still balances its cells there. Reasons and sources: [battery fires](../library/battery/fire.md).

```

### B. The links

| File and line | Exact old text | Exact new text |
|---|---|---|
| `RECOMMENDATION.md:74` | `Steps 2 to 4 use a current-limited bench supply.` | `Steps 2 to 4 use a current-limited bench supply. Read the [charging rules](topics/FIRSTJOINT.md#if-you-ever-buy-a-lithium-pack) before choosing any pack.` |
| `topics/PACKAGE.md:21` | `37.8 V full, 24.8 V empty and sagging` | `37.8 V full, 24.8 V empty and sagging. **24.8 V is a sizing case, 2.76 V a cell, not a running limit:** stop at 3 V a cell under load, or at the maker's limit if that is higher ([charging rules](FIRSTJOINT.md#if-you-ever-buy-a-lithium-pack))` |

### C. "Lead-acid", on the pages

| File and line | Exact old text | Exact new text |
|---|---|---|
| `topics/FIRSTJOINT.md:7` | `on a small sealed 12 V battery with a fuse` | `on a small sealed 12 V lead-acid battery with a fuse` |
| `topics/FIRSTJOINT.md:188` | `**Use a small sealed 12 V battery. Never a bare lithium pack.**` | `**Use a small sealed 12 V lead-acid battery, not lithium. Never a bare lithium pack.** Some 12 V lithium batteries are sold as replacements, so read the label.` |
| `topics/FIRSTJOINT.md:194` | `with a charger made for its type.` | `with a charger made for 12 V lead-acid batteries.` |
| `topics/FIRSTJOINT.md:243` | `sealed 12 V battery, 5 A fuse at plus` | `sealed 12 V lead-acid battery, 5 A fuse at plus` |
| `MEASURE.md:75` | `on a small sealed battery with a fuse` | `on a small sealed lead-acid battery with a fuse` |
| `MEASURE.md:127` | `**small sealed 12 V battery with a 5 A fuse` | `**small sealed 12 V lead-acid battery with a 5 A fuse` |
| `topics/STARTER.md:303` | `on a small sealed 12 V battery with a fuse` | `on a small sealed 12 V lead-acid battery with a fuse` |

### D. "Lead-acid", in the programs

Line 21 must change together with `FIRSTJOINT.md:243`: `test_firstjoint.py:133` checks that the page holds the typed words exactly.

| File and line, in `independent/commercial/studies/firstjoint/` | Exact old text | Exact new text |
|---|---|---|
| `record.py:21` | `sealed 12 V battery, 5 A fuse at plus` | `sealed 12 V lead-acid battery, 5 A fuse at plus` |
| `noise.py:4` | `small sealed 12 V battery with a 5 A fuse` | `small sealed 12 V lead-acid battery with a 5 A fuse` |
| `noise.py:244` | `One must be on the small sealed battery,` | `One must be on the small sealed battery (lead-acid, not lithium),` |
| `noise.py:259` | `small sealed 12 V battery with a 5 A fuse` | `small sealed 12 V lead-acid battery with a 5 A fuse` |

**Leave the stored label `'sealed battery'` in `record.py:21` alone.** Recordings carry it, and `test_firstjoint.py:130`, `:131` and `:136` expect it. Line 244 keeps the words "sealed battery" for the same reason.

### Does anything then disagree?

I searched the main pages, `topics/`, and the tests, studies and measurement folders of `independent/commercial` for the old wording, the voltages and "charger".

- **Agree already:** `topics/REGEN.md:7` and `:10` (75 to 80%), and `topics/REGEN.md:11` (no pack, charger or storage priced). No edit needed.
- **Agrees and asks for this:** [CONFLICTS](../../CONFLICTS.md) row 27 wants `MEASURE.md` and the programs changed. Mark it done afterwards.
- **Different on purpose:** 24.8 V stays in the simulation inputs and results. Changing it would need new runs.
- **Still open:** the [final battery debate](../../debates/battery-FINAL.md) prefers eight cells. The rules are written per cell, so they survive that choice. Only the two totals in rule 3 would become 33.6 V and 24.0 V.
- **A small clash with that debate.** It calls the pack empty at 3.1 V a cell at rest. With the model's 5% sag that is 3.1 × 0.95 = 2.945 V under load, just below our 3 V. Holding 3 V under load needs 3 ÷ 0.95 = 3.16 V at rest. Settle this when a cell is chosen. It changes no edit here.
- **Another proposal words the same lines differently.** [Page corrections](../../pages/BENCHDAY.md) (lines 57 to 84) writes "sealed lead-acid 12 V battery". Apply only one of the two, or the old text here will not be found. Use this one: its line 188 would drop "Never a bare lithium pack", which `test_no_plain_battery` requires.
- **MIT recommends a good fire-retardant bag** for charging and storage (sections 4.3 and 5.1). Rule 10 only says not to count on one, because some bags failed in tests ([Battery fires](../../battery/fire.md), finding 7). Using one as an extra is not forbidden.
- **No locked prediction is touched.** The checksum lists in `studies/firstjoint/predict.py:28`, `joint/predict.py` and the bench-day record do not include `noise.py` or `studies/firstjoint/record.py`.
- **Old recordings still load.** They store the label, not the typed words. Anyone typing the old words will be refused, which is intended.
- **One library page is a current draft, not history, and is not approved for use:** `library/procedures/current-noise.md:196`. Change `It needs a small sealed 12 V battery, with` to `It needs a small sealed 12 V lead-acid battery, not lithium, with`. Other library pages quote the old wording as history. Leave them.

## 3. The failing test to write first

Add to `independent/commercial/tests/test_first_steps.py`. It checks words only, not whether a pack is safe.

```python
# SKETCH, NOT RUN
class Lithium(unittest.TestCase):
    def test_the_builder_page_has_the_charging_rules(self):
        t = T['topics/FIRSTJOINT']; h = '### If you ever buy a lithium pack'
        self.assertIn(h, t); part = t[t.index(h):t.index('## Commands')]
        for w in ('4.2 V', '3 V a cell, read under load', 'Each cell must be watched', 'off the robot',
                  'cannot burn', 'Stay awake and in the room', 'maker\'s own limits come first'):
            self.assertIn(w, part)
        self.assertAlmostEqual(9 * 4.2, 37.8); self.assertAlmostEqual(9 * 3.0, 27.0)
        self.assertIn('37.8 V and 27.0 V', part)

    def test_a_small_12_v_battery_is_lead_acid(self):
        old = re.compile(r'sealed (12 V )?battery(?! \(lead-acid)')
        for p in ('MEASURE', 'topics/FIRSTJOINT', 'topics/STARTER'):
            with self.subTest(p): self.assertNotRegex(T[p], old)
        with self.subTest('noise.py'):
            self.assertNotRegex((TOP / 'studies/firstjoint/noise.py').read_text(), old)
        with self.subTest('typed words'):
            from studies.firstjoint import record
            for w in record.WORDS: self.assertNotRegex(w, old)
```

**Expected by hand, before the edits:**
- The first test fails at `assertIn(h, t)`, because the heading does not exist.
- The second fails in all five parts: three pages, `noise.py` and the typed words.

**After the edits:** both pass. If only section A is applied, the first passes and the second still fails.

**Then run the neighbours:** `test_first_steps`, `test_firstjoint`, `test_documents`, `test_package` and `test_measurement`. By reading and searching, not by running, I expect them to pass:
- The new section never says "second recording", which `test_no_plain_battery` watches for.
- That test also needs the exact words "Never a bare lithium pack" in `FIRSTJOINT.md`. The new line 188 keeps them.
- `test_documents` checks links and headings. The new anchor is `#if-you-ever-buy-a-lithium-pack`.

## 4. What could go wrong, and how to undo it

| Risk | Guard |
|---|---|
| The section reads like permission to buy | Its first line says "Not now". `RECOMMENDATION.md:74` still opens with "do not buy it yet" |
| Someone trusts the rules as protection | The second sentence says what they cannot do |
| 4.2 V is used on another kind of cell | Rule 3 warns, and the maker's limit comes first |
| Stopping at 75 to 80% may leave cells unbalanced, if the pack balances only near full. **Unverified** | The section says to ask the maker |
| The page and `record.py` are changed at different times | An existing test fails. Change them in one step |
| Other proposals edit `FIRSTJOINT.md` too. [Win 11](win-11.md) also inserts above `## Commands` | Match the old text, not the line number. Both sections can stand there, in either order |

**Undo:** these files are not tracked by Git on the current branch, so Git cannot restore them here. Swap each new text back for its old text, and delete the new section and the two tests. Copy the eight files that change, and the test file, before editing. Restore whole copies only if nothing else was edited since, or other people's changes are lost. No data format or stored result changes.

## 5. The owner's decision

**Shall our rule be "a finished pack with its maker's charger, never a home-built one"? Yes or no.**

My advice is yes. It costs choice, and perhaps money: we have not priced any pack. If no, rule 1 must be replaced by a real design study of the pack, not merely deleted. The rest can be applied either way.

## 6. What stays unproven until hardware

- **Which pack.** Capacity, cell, maker and number of cells are all open. I know of no 8 or 9 cell pack that meets rule 1. Our library has not searched the sellers' manuals yet ([card 3](../../battery/fire.md#card-3-pack-questionnaire)).
- **Whether its electronics really watch each cell.** A written statement is a claim. UK tests found many packs that did not hold cells within limits ([Battery fires](../../battery/fire.md), finding 1).
- **Whether it balances at 75 to 80% charge.**
- **What the pack does when braking energy arrives and it refuses charge.** That needs the clamp and diode tests first.
- **How much these rules reduce fires.** They are guidance. I found no measured figure in the sources opened here.
- **How the lead-acid battery itself behaves.** No data sheet for one was opened here. Its short-circuit current, charging voltage and need for fresh air are unverified. Follow its label. The 5 A fuse at the plus terminal stays.

## Changed after attack

**Checked and right:** all 13 old texts in tables B, C and D are present once in the named file, except the `noise.py` pair, which are two separate lines. The hand sums are right. The MIT text, the P42A sheet and the moteus guide were opened again and support the table. The planned test and its neighbours were traced by reading only.

**Changed:**
1. Added the status line.
2. Rule 3 and the `PACKAGE.md` text now say "under load". Before, 3 V could be read either way. "Or the maker's limit" now says "if that is higher".
3. Rule 3 now says to rest the joint on its lower stop or a closed brake first. The first joint has no brake, so the stop is named too. A pack that cuts out during a move removes the drive's power.
4. Corrected a wrong claim: 3.1 V at rest is not stricter than 3 V under load. It gives 2.945 V.
5. Added a missed place: `library/procedures/current-noise.md:196`.
6. Named the rival wording in the page corrections, and the shared insertion point with win 11.
7. Fixed the undo step. Restoring whole copies could erase other edits.
8. Said openly that MIT recommends a fire bag and we do not rely on one.
9. Listed what we have not checked about the lead-acid battery.
