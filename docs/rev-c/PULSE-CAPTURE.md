# Save the first motor pulse before the next one overwrites it

**Check the report while the pulse arrives. Copy the rising and falling times separately.** This approach kept up with an added 4 µs of delay at 32 clocks per snapshot. [Waiting for all the inputs](WIDTH-REPORT.md#waiting-for-every-input-leaves-less-than-half-a-microsecond) missed 55,860 of 111,720 pulse deadlines. A slow copy can still lose an edge even if all the calculations finish on time.

## The monitor needs two snapshots

1. A 32-bit counter captures message starts. The [first calculation](../../revc/m0/report_stage.c) checks the seven words, integrity code, readings, phase commands, sequence and age. Allow 800–872 local clocks from start to completion. Check the latest interval and estimate the clock ratio over the preceding 32 intervals, or 1.6 ms.
2. Continuously running 16-bit counters store each pulse's rising and falling times in separate registers. The next rising edge could replace the first at about 17.39 µs. The next falling edge could arrive at 25.67 µs. Require copies by 16.57 and 24.90 µs respectively. The fixture uses unsigned elapsed counts across counter rollover.
3. The [second calculation](../../revc/m0/edge_stage.c) checks each width and the time when the pulse occurred. A centered pulse's two edge times should sum to 2,810 motor ticks including blanking. Allow 32 monitor ticks of error in that sum and 2.75 ticks in the width. Both limits are provisional. A late pulse with an unchanged width now fails.

The fixture offsets each capture clock by up to two ticks relative to the message clock. It adds up to 100 ns of message-start movement and up to 6 ns per pulse edge. With steady rates, averaging 32 intervals reduces the [calculated width error](PULSE-MONITOR.md#the-timing-reference-matters-as-much-as-edge-precision) from 7.394 to 2.361 ticks. A rate change of about 320 parts per million could consume the remaining allowance on the widest pulse. That estimate combines adverse errors.

## The clock reference can cause a shutdown

The [161 trials](../../revc/evidence/staged.csv) include all 112 earlier workloads. The [fixture](../../revc/m0/check_timing.hpp) runs both compiled routines on the emulated processor and compares them with native execution. A [separate reconstruction](../../revc/staged.py) checks the packets, timing history, signed readings and decisions.

- The receiver detected all 66 earlier injections. It disabled the next update in 64. The 16-update delay on the 8 µH motor took 2.45 ms. A small timing bias on one phase took **7.25 ms**, up from 2.15 ms. Averaging changes which side of the tolerance a pulse falls on.
- All 46 earlier controls and 18 new clock and edge variations continued. The new controls reached 2.116 ticks of width error and 23.739 ticks of displacement in the edge sum, rounded up.
- Fourteen invalid transfers or captures stopped on the first affected update. Both exact time boundaries continued. The [six-bit substitution](WIDTH-REPORT.md#a-longer-report-carries-the-intended-outputs) still changed the reported current without setting a pulse fault.
- Steps of ±0.01%, ±0.05% and ±0.10% in relative clock rate stayed inside the tolerance. At +0.20% the monitor stopped after three updates. At −0.20% it continued. Both signs of 0.5% and 1% triggered a stop on the first changed pulse. The table labels these stress rows `caught` or `escaped` according to whether a stop occurred. Their acceptance in normal service remains open.
- Starting with a nominal interval at either end of the 3,733–4,001 tick guard band and adding jitter caused an immediate inhibit in both trials. Keep the nominal clock away from the guard band.

The fixture synthesizes 32 earlier timestamps and a balanced first command. It checks that a missing first report causes a stop. It cannot establish startup order or prevent a first bad pulse. Register contents, transfer flags and counts are modeled inputs. The signed readings still need a separate sensor comparison.

## The 32-pin version leaves few clock options

TI's MSPM0G3507 offers four channels on TIMA0 and two on TIMA1. The [device data sheet, pp. 69–70](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=69) puts both timers and the 32-bit TIMG12 in power domain 1. The [timer reference, pp. 2150 and 2159–2163](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=2159) describes clock selection, edge synchronization and selecting the other input in a pair. [TI's TIMER_ERR_01, pp. 3 and 33](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=33) warns that restarting a timer with a measured event can return the reset count. Keep the counters running and check their relative offset separately.

A [pin search](../../revc/monitor_mux.py) counted assignments from a [transcription](../../revc/reference/monitor-mux.csv) of [TI's table 6-2, pp. 11–12](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=11). The RHB package needs two phase inputs, a midpoint reading, reference pins, encoder A/B/index, a serial input, three pulse inputs, a timestamp input, debug pins, a possible CAN port and a clock output for independent checking. The search reserves power, reset, boot selection and two general-purpose pins. A timestamp input could observe the same signal as chip select.

| Constraints within the searched functions | Midpoint A1_0 | Midpoint A1_1 |
|---|---:|---:|
| Earlier serial and encoder pins, internal clock | 10 | 48 |
| Free choice, internal clock | 1,395 | 5,638 |
| Free choice, external high-frequency crystal | 160 | 752 |
| Avoid default boot communications, internal clock | 1 | 19 |
| Avoid default boot communications, external oscillator resistor or crystal | 0 | 0 |

In the one A1_0 solution avoiding boot communications, the pulse inputs could use pins 12, 7 and 21. Pin 18 could timestamp the report. Encoder inputs move to 9, 8 and 11. The serial input could use 6, 10 and 13. Recheck default boot behavior, signal contention, startup frequency validation, peripheral routing, analog settling, actual veto wiring and other packages before choosing. The [18 searches](../../revc/evidence/monitor-mux.csv) cover function conflicts only. No PCB design has started.

## A 512-byte table prevented the backlog in this test

The first split program could miss deadlines indefinitely as unfinished work accumulated. Two changes saved 112 monitor clocks per update in the worst observed instruction counts including an extra wait for each data access. Checking two bytes at once uses a second 512-byte CRC table. The [shorter edge check](../../revc/m0/quick_edge.c) compares unsigned differences and returns the fault bits. The fixture computes the two peak errors for diagnostics. Those diagnostic maxima no longer consume controller time.

| Executed calculation | First split | Faster split |
|---|---:|---:|
| Report check | 626 ticks | 554 ticks |
| Pulse comparison | 422 ticks | 382 ticks |
| Code size for both routines | 1,032 bytes | 908 bytes |

The [comparison](../../revc/evidence/quick.json) checked 515,200 updates including stopped intervals. The motor response, decisions and all recorded fields outside the four instruction counts matched. This establishes equivalence on the traces. The [unit tests](../../revc/test/test_staged.py) also exhaust the 65,536 possible CRC word differences.

The [first schedule](../../revc/evidence/capture-budget.csv) and [faster schedule](../../revc/evidence/quick-budget.csv) each reuse 111,720 heavy-axis updates per workload. They retain the [previous allowances](WIDTH-REPORT.md#waiting-for-every-input-leaves-less-than-half-a-microsecond), including the earlier decoder's data waits. They charge each snapshot separately. The reported margins are minima over clock ratios, sample counts and trigger choices. Negative values mean a missed deadline.

| Workload | Late pulse decisions | Minimum rising / falling copy margin | Minimum pulse / current decision margin |
|---|---:|---:|---:|
| First split, 4 µs added, 32 ticks per copy | 0 | 133 / 100 ticks | 358 / 359 ticks |
| First split, 4 µs added, 64 ticks per copy | 36,250 | Backlog | Backlog |
| Faster split, 4 µs added, 64 ticks per copy | 0 | 101 / 108 ticks | 374 / 407 ticks |
| Faster split, 6 µs added, 64 ticks per copy | 0 | −49 / −42 ticks | 224 / 257 ticks |

The last case risks losing 4,647 rising snapshots and 4,647 falling snapshots despite having time for the decisions. A missing edge flag or a stale register must invalidate the update. The 4 µs figure is a stress point. It is not an established peripheral guarantee. Measure the copy deadlines with the actual data transfers, interrupts, clock source and shutdown hardware before relying on the result.

## Reproduce the capture and timing results

After the [width comparison](WIDTH-REPORT.md#reproduce-both-schedules), run these modules from the project root in order.

```sh
python3 -B -m revc.staged
python3 -B -m revc.capture_budget
python3 -B -m revc.quick_capture
python3 -B -m revc.monitor_mux
python3 -B -m unittest revc.test.test_staged
```

The [stage record](../../revc/evidence/staged.json) and [faster program](../../revc/quick_capture.py) identify the source, compiler, controller and exact trace inputs. The reproduction compares the original and optimized versions in order. It needs the alignment logs and both full traces in `revc/out`.
