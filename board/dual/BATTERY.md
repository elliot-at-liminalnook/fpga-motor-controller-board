# Battery interface for the dual controller

**Engineering hold.** The positive board terminal goes straight to the DC link.
The harness is essential. A bench supply with a current limit is required for
initial work. No live plug-in, unprotected battery test or pack fault injection.

## External assembly boundary

```
12S pack + ─ F1 ─ independent DC isolation ─┬─ main DC contact ────────┬─ + VBUS
                                          └─ precharge switch ─ R1 ─┘
12S pack − ──────────────────────────────────────────────────────────── − GND
```

Place F1 directly at the pack. Include continuous independent current and
voltage monitoring, BMS, keyed polarity, protected sense leads, finger-safe
covers, strain relief and a service disconnect. Verify the return path,
isolation from chassis and absence of alternate paths via computer, shields
and other drives. A charging battery and spinning motor can both energize
the board. Confirm a discharged bus by measurement before service.

| Item | Candidate or required specification | Remaining work |
|---|---|---|
| F1 | Mersen 10NH1GBAT80B, 80 A, direct mount, DC | Validate holder or busbars, terminal heat, cycling, overload and DC interruption for pack impedance |
| Both leads | Stäubli SILI-S16, 16 mm², 1 m total loop | Qualify keyed connector and M5 ring crimps, bend radius, insulation, heat and inductance |
| Board terminals | Two Würth 74650195, M5, 18 mm centers | Confirm finished PCB thickness, nine joints per terminal and resistance to cable forces. Check installed lug clearance and torque |
| R1 | 4.7 Ω ±5%, isolated precharge path | Choose rated part after checking pulse curve including 56.9 J in 100 ms on a short, cooling time and welded contact |
| External switchgear | BMS-controlled main and precharge contacts plus independent isolation | Rate both current directions, DC break, precharge, fault energy, suppression and auxiliary position contacts. Parts and firmware open |

## Required sequence and independent protection

1. Hold both drives disabled. Verify polarity, pack and bus voltages, open
   contacts, available charge current and a plausible bus discharge. Lock out
   on welded contacts, failed voltage sensing, backfeed or BMS fault.
2. With the main contact verified open, precharge through R1. Require actual
   difference ≤0.5 V including sensing error before main closure. Verify the
   main contact closed and open the precharge path. Abort independently at
   100 ms or earlier if the voltage trajectory is implausible. A welded switch
   must open the independent isolator. Latch a fault and require inspection.
3. Enforce provisional shared limits of 40 A continuous and 70 A transient
   including both drives and auxiliaries. Three seconds is a test point only.
   The BMS and drive must agree on a qualified time and thermal budget. Limit
   regeneration to the pack's **present** charge allowance, zero when unknown.
   A link loss, isolation event or full pack must leave a local energy sink.
4. An 80 A fuse cannot protect a terminal from every prolonged overload.
   Require independent timed overload cutoff, reverse-current blocking when charging is disallowed, and thermal protection on each brake branch. Verify
   partial shorts and cable and lug withstand against maximum and minimum
   clearing curves, current limiting and arc energy. Verify disconnect on
   control-power loss without defeating joint holding or bus protection.

## Model and limitations

Run `python3 sim/24_battery_path/run.py`. The assumed pack spans 36–50.4 V
and 5–50 mΩ, lead inductance 0.1–1 µH, contact resistance 0.5 mΩ total,
and 1,400 µF ±20% polarized capacitance plus ceramics to 1,730 µF total. The 75 mA startup load must be
measured. Heavier startup loads may prevent closure. The model compares
against the unloaded RC energy, ½CV² = 2.20 J at maximum capacitance.
The fuse's rated loss implies a 2.34 mΩ sensitivity case. A bolted short
directly across a 5 mΩ source gives 10,080 A prospective before any
intervening resistance. Compare the installed short current and L/R with the
[manufacturer limits](../datasheet-log.md#rev-a-system-entry--2026-12-11).
Times to accumulate the published I²t figures under prospective current
cannot establish actual clearing. No TVS credit is taken in the startup
comparison. Simulated copper at 95 A is an overload stress check only.
