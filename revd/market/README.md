# Reproduce the commercial study offline

**Start with the [engineering findings](../../docs/rev-d/COMMERCIAL.md).** The catalog contains observations and engineering assumptions. No ordering, board export or account integration exists. The original Revision D timer ended December 18. This separate December 21 study uses its saved evidence. The preceding D simulations and fixtures are preserved at `cff2978`. Revision C and all earlier boards remain frozen.

## Replay the recorded outcomes

Run these commands from the repository root on a machine with the [D prerequisites](../README.md). The experiments used the current project Python 3.14, NumPy 2.5.5, SciPy, C++ compiler and Chromium. No new package installation. Set `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`. Run heavy jobs one at a time.

```sh
python3 -Bm revd.baseline
python3 -Bm revd.market.screen
python3 -Bm revd.market.trials --summary
python3 -Bm revd.market.length --summary
python3 -Bm revd.market.gears --summary
python3 -Bm revd.market.resilience
python3 -Bm revd.market.report
python3 -Bm revd.presentation
python3 -Bm unittest revd.tests.test_market
```

Run the full, independent motion replays with the following commands after building the [C pair fixture](../README.md). Allow about 16 minutes on the study workstation. Replays compare the entire uncompressed JSON against the archive. No network required.

```sh
for experiment in trials length gears; do
  QTHREADS=1 QTIMEOUT=2300 revc/force/affordable/team/q python3 -Bm "revd.market.$experiment" || exit 1
done
QTHREADS=1 revc/force/affordable/team/q python3 -Bm unittest discover -s revd/tests
QTHREADS=1 revc/force/affordable/team/q python3 -Bm revd.audit
```

Use `python3 -Bm revd.market.page_test` and `python3 -Bm revd.check_page` directly in sequence on one available CPU. Both use temporary profiles with external hosts disabled. Chromium failed at startup with signal 5 under the numerical queue's virtual memory limit. Single-CPU runs outside that wrapper passed. Keep the queue's memory limit for numerical work.

## Keep sources, trials and scoring separate

- [goods.csv](goods.csv) contains supplier observations in USD per pack. The price tier key is a minimum number of packs. Polymer quantities are grams, line quantities are millimeters, and other quantities are pieces. Empty values are unknown. The archived Dec 16 price on the long beam is explicitly marked. [specs.json](specs.json) supplies engineering data, including units in keys and source links. Refer to [SOURCING](../../docs/rev-d/SOURCING.md) for qualifications. Manufacturer drawings take precedence over a distributor description.
- [chips.csv](chips.csv) binds exact manufacturer, suffix and seller code. [jlc.json](jlc.json) retains public observed fields and page hashes. To refresh, inspect current public terms, then run `python3 -Bm revd.market.refresh revd/out/new-offers.json` with a new filename. This optional command reads only the listed public pages over HTTPS with a pause between requests. It does not run vendor scripts, submit a list, use private interfaces or access a profile. It joins JSON blocks in the public HTML and rejects ambiguous offers. A site change can break this adapter. Stock and price fields can have different update times. No raw pages or third-party code are redistributed.
- Review failures, dates, currency, maker, package, source and service class before promoting a candidate snapshot. Update mechanical rows and their observation dates manually from primary pages. Preserve the prior snapshot in version control. Advance the study date in [catalog.py](catalog.py) only with a new observation pass. Missing fields must block pricing or carry an explicit allowance. The seven-day shelf life is a local review rule. For a current check, pass today's ISO date to `check_stock`. Replaying the archive evaluates stock on the study date. No claim of future stock.
- [optimize.py](optimize.py) checks the actual motor group against independent catalog entries. It searches common steel stock and printed spans separately from gear ratio. The idealized control uses the unconstrained D span and rate values. The [earlier continuous search](../../docs/rev-d/SEARCH.md) is unchanged. [assembly.py](../assembly.py) accepts stock-specific guide and spring calculations while retaining its original equations for every historical design.
- Training seed 991667133, span test 991667914, commissioning 981255128, [first motion lot](trials.py) 991667859, [guide challenge](length.py) 1980359240 and paired motion 980359239, [motor substitutions](gears.py) 802489354. The first guide motion seed 1980359239 exceeded the inherited 30-bit limit before any result. It is now a regression case. The stock model assumes 200 GPa elastic modulus, 965 MPa trial static strength, thickness bands ±12 µm for spring strips and ±10 µm for the short separate guide. The single-size version uses the same ±12 µm draw throughout. The study excludes edge damage, proof certification, stacked clamp loads and fatigue. The guide is a small-deflection approximation. The [independent beam calculation](../leaf.py) provides a separate stress check for earlier geometries.
- [trials.py](trials.py) routes the same physical D controller model through the fast correction for all inexpensive arms. The reference runs its frozen response. Each lot has 120 pairs per arm in ten correlated groups. Reuse the same devices within a comparison. Changes to a drum assume the correct software conversion. No installation identity is sensed automatically. Summary reports keep scores, refusals, actual motion and trips. [Tests](../tests/test_market.py) independently count success and overlap, including vetoed cases. There is insufficient support for a ten-family claim.
- [basket.py](basket.py) prices the same part choices, estimator assumptions and pack counts in all views. `quote(8,'match75','motor_out')` returns lines, blocked items and the estimated total. [resilience.py](resilience.py) keeps a manufacturer list, quantities, unknowns and stock coverage. Precision screening requires two orders' worth of known stock where counts exist, the 20% force challenge and encoder increments below 1.27 µm. That last value divides one gram-force by a proxy stiffness of 7,750 N/m. It is a design preference. A missing stock count remains unknown. The winner is provisional and `qualified` remains null.
- [report.py](report.py) produces the catalog, shopping lists and offline page. Use `--record` only to establish a new reviewed snapshot, in the order shown above with full motion runs replacing the summary commands. Keep new studies separate when seeds, hardware, prices or assumptions change.
