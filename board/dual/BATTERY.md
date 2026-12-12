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

## What the FPGA estimates

The winding shunts provide phase currents. There is no pack-current
measurement on Rev A. Each control loop estimates signed bridge current
from the dot product of commanded voltage and measured winding current.
The two estimates are staggered in time. Copper, switching losses,
capacitor currents, auxiliary loads and dead-time error are outside that
measurement. The estimate can be particularly poor during a short,
a change in speed or loss of control.

A shared timer allocates **30 A continuous or 60 A temporarily** in
that estimate, leaving 10 A of the provisional pack limits for losses
and error. This margin is a design assumption requiring measurement.
One running motor gets the whole allowance. Two split it equally.
An inactive drive contributes zero. A generating motor earns no credit
against draw. After reset or a burst, count 58 seconds and require
estimated draw below 25 A. Once qualified, the first estimate above
30 A starts a 1.90 s window. Stopping or switching channels cannot
extend it. The register values round down to whole converter counts.

Register 30 can only lower the draw target. Zero selects the allocation.
The draw integrator reserves a further one eighth of a positive target
(rounded down in converter counts). Register 41 still shows the allocation
after register 30 and before this reserve. At a nominal 15 A target it
aims for about 13.13 A on the sampled estimate. At high speed a 15.10 A
estimate previously accompanied 16.58 A at the bridge. The reserve is an
engineering allowance. It cannot guarantee actual pack current or cover
losses for every motor.

Register 31 requests a maximum return current per channel. Give both
channels combined no more than the latest BMS charge allowance. Zero
requests no return and is the default. A latched link loss suppresses
that request. The host must also clear it if pack telemetry becomes
stale while control messages continue.

| Register | Meaning |
|---|---|
| 40 | Bits 15–14 select recovery, ready or spending (0, 1 or 2). Bits 13–12 report active motors. Bits 11–0 count whole 25.6 ms bins remaining. |
| 41 | Draw allocation for this channel before estimator reserve |
| 42 | Estimated signed DC bridge current |
| 43 | Return target for this channel |

The current registers have 165/32768 A per count. The controller
reduces torque via feedback, with delay. Field current, identification,
diode rectification and failures can bypass that action. Independent
overload cutoff and charge blocking are required. Verify braking under
zero charge allowance on a protected fixture before relying on it.

## Reverse current during a no-charge command

The contact diagram above does not provide reverse blocking by itself.
If charge acceptance can disappear, the interlock must cover the main
path, precharge bypass and any shared supply. Never close a bypass into
an energized link. An external one-way path would also prevent permitted
regeneration, so allow for the entire braking load in the dump banks.
A controlled two-way mode adds a transition and welded-bypass hazards.

Run `python3 sim/24_battery_path/reverse.py --table reverse.csv`.
This separates ideal blocking from finite interruption. Drive 10, 40
or 70 A onto a 50.4 V bus initially at zero cable current. Use 1.12 or
1.73 mF with 22 mΩ/14 ESR, 0.1 or 1 µH cable, 5 or 50 mΩ pack, wire,
contacts and fuse as above. A fully conducting series device contributes
2.7 or 4.455 mΩ as a sensitivity from the bridge part. This deliberately
pessimistic initial gate state ignores forward regulation. Capacitor
current is injected current minus return current. Cable current rises at
bus excess minus series drop divided by inductance. Compare 64 and 128
steps to 2 mA and 1 mV, final current to the exact second-order solution
within 1 µA, and integrated charge to capacitor balance within 0.01% of
injected charge.

| Time before interruption | Highest reverse current | Largest returned charge | Maximum cable energy at interruption |
|---|---:|---:|---:|
| 0.5 µs | 0.61 A | 0.147 µC | 0.019 µJ |
| 5 µs | 10.11 A | 21.98 µC | 5.11 µJ |
| 20 µs | 52.39 A | 503.34 µC | 137.25 µJ |

These are separate maxima over 144 pre-opening cases. Peak bus stayed
below 51.68 V. The brake has not yet reached its nominal threshold.
The table stops immediately before opening. It cannot determine clamp
or avalanche stress, reverse recovery, allowable charge or BMS response.

Two external approaches were screened. Neither is fitted or included
in the component estimate.

- An [LTC4359](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4359.pdf)
  active path has a published 0.5 µs maximum turn-off delay for a
  specified reverse step **with no gate load** (Rev F p. 3). A real
  MOSFET adds gate charge and depends on overdrive. Even 139 nC divided
  by 70 mA gives another 1.99 µs as a scale estimate, with different
  test conditions. The 4.455 mΩ case dissipates 7.13 W at 40 A.
- A passive [STPS160H100TV](https://www.st.com/resource/en/datasheet/stps160h100tv.pdf)
  path avoids controller delay. Its single-diode loss formula gives
  24.8 W at steady 40 A and 46.55 W at 70 A. At rated reverse voltage
  the 125 °C leakage limit is 50 mA per diode (pp. 2–3). Cooling,
  voltage headroom, leakage, reverse recovery, closure sequencing
  and fault coordination all need separate verification.

Require pack-specific allowable charge versus time, including short
pulses, before selecting the interface. Neither candidate proves zero
return. The ideal one-way element in the motor simulation is a boundary
condition only.
