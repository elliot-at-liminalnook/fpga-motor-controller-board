# A temperature observation can earn more service and also expose new faults

**Keep conditional thermal budgeting as a controller feature. Withhold any increase in physical limits.** At 40 °C ambient, a shared cooler and an 8 to 1 reduction, the [local check](../../reve/controller/cool.h) accepted 79 to 102 short efforts in two simulated minutes. A 58 s recovery timer allowed three. At 50 °C this same check declined all high efforts at 8 to 1, even though the timer comparison stayed under the temperature target. The controller must explain which limit blocked a request. A plate sensor alone can miss a failing contact or report an old value.

[Protocol](THERMOMETER-TEST.md) · [all 1,632 scenarios](../../reve/evidence/thermometer-cases.csv.gz) · [selected requests and temperatures](../../reve/evidence/thermometer-series.csv.gz) · [declared power checks](../../reve/evidence/thermometer-screen.csv) · [independent calculation](../../reve/evidence/thermometer-comparison.csv)

## Give a boost a short lifetime

Every 500 ms, a fresh reading can earn at most one 240 ms boost under existing external limits. All three simulated policies must separately clear the lower operating condition. The timer reference waits 58 seconds **after** the previous high interval, rounding up to the next opportunity. It illustrates the [old restriction](../../board/decisions.md). This is a different winding, power stage and cooling model.

1. Estimate how high the common cooling surface can get before the next check. Start at its reading, add 1 °C for possible low indication, and assume that no heat escapes during up to 100 ms of reading age, a 200 ms first-order lag allowance and the next 500 ms. A 79 W source on 40 J/K can raise that surface up to 1.975 °C per second under these assumptions. The lag allowance presumes valid initial temperatures and bounded input rate.
2. Add each switch's full sustained temperature rise. At 8 to 1 the assumed ceiling is 6.4 W times 6.5103 K/W. This includes the 5 K/W local mounting hypothesis. Another 0.21 °C covers the [intrinsic timing bound](BURSTS.md) and residual storage at the end of 260 ms lower load. The local spreading model uses a carrier average and no storage. Neither intra-pulse local contact behavior nor a physical path is established.
3. Compare against 125 °C. A refusal can allow a separately validated lower limit with a 1.8 W switch ceiling. A missed or stale check, unknown thermal path, invalid data, broken sequence or loss of that lower condition latches withdrawal. A separate cut and support strategy remain mandatory. Receipt of another packet cannot restart the simulated filter.

The rounded bounds for 8 and 12 to 1 come from 9750–9753. At 12 to 1 the device ceilings are 3.1 W and 1 W. The single-card limits are 34 and 19 W, and the two-heavy-card groups with neighbors allow 79 and 49 W respectively. The card and shared powers are averages over 0.5 ms. On four previously untested devices 9920–9923 the largest region value was 78.62 W at 8 to 1. Peak device heat was 6.346 W. The tiny headroom does not cover ordinary device, contact or measurement uncertainty. The test asks how much **known** limits could buy.

## Nominal outcomes across new devices, speeds and gear ratios

Each row contains eight runs, four stationary and four rotating, each with 240 opportunities. All start at lower-effort thermal equilibrium. Two heavy axes request effort together on a shared cooler. The private cooler model has only one axis. The body sensor lags by 200 ms and reads 1 °C low, sampled 100 ms before the decision. See [thermal paths](BURSTS.md).

| Reduction | Ambient | Private, high grants | Shared, high grants | Hottest of both with measured rule |
|---|---:|---:|---:|---:|
| 8 to 1 | 40 °C | 31–50 | 79–102 | 117.36 °C |
| 8 to 1 | 50 °C | 0 | 0 | 97.41 °C |
| 12 to 1 | 40 °C | 240 | 240 | 97.43 °C |
| 12 to 1 | 50 °C | 240 | 240 | 107.43 °C |

The measured rule and the timer stayed inside the comparison on all 64 nominal histories. Granting every request while the lower condition was still available exceeded the target on 31. The 12 to 1 result means the drive comparison left room. The simulated motor could still be dissipating **57 W in copper alone**. Winding, magnet, driver, connector, mechanics, braking, pack and support constraints must each permit the request.

## A missing packet is easier to detect than a false temperature

Change conditions 20 s into a nominal run. Each row uses the measured controller. Counts refer to histories, regardless of how many times one history crossed the threshold. When withdrawal latches, scoring ends there. Remaining heat and loss of support after shutdown require other evidence.

| Challenge | Cases | Ever over 125 °C | Over during a granted cycle | Withdrawals |
|---|---:|---:|---:|---:|
| Heat extraction blocked, sensor works | 64 | 0 | 0 | 64 |
| No fresh reading | 64 | 0 | 0 | 64 |
| Neighbor uses its reserved maximum | 32 | 0 | 0 | 0 |
| Heat extraction blocked and reading frozen | 64 | 64 | 33 | 0 |
| Heat extraction blocked and additional −8 °C bias | 64 | 64 | 44 | 64 |
| Heat extraction blocked and lag rises to 3 s | 64 | 26 | 0 | 64 |
| Local contact increases from 5 to 8 K/W | 64 | 16 | 16 | 0 |
| Unreported extra 80 W appears on the surface | 64 | 19 | 0 | 64 |

The [separate plant](../../reve/lab/thermometer.py) propagates every recorded switch and card loss. It computes the sensor's delayed reading from a separate first-order response. It does not pass junction temperature, fault time, future requests or actual cooling to the controller. A 0.5 ms envelope bounds the effect of the starting temperature on each peak. The reconstruction of 16 earlier repeating conditions agreed within 0.00081 °C. This checks math and indexing. It does not validate contact, accuracy or transfer function.

**Require a second observation close to the hot device.** Check temperature rise per unit of known dissipated energy during maintenance, bound the thermal lag of that observation and test an independent overtemperature path while drive logic is unavailable. A case of bad contact can raise the local temperature while the sensor still sees a normal plate. Use the existing timer within its original restrictions until these assumptions and the separate winding limits have evidence.
