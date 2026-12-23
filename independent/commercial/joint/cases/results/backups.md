# What the quiet layers are for

One nominal machine, lowering at top speed, no statistic: it shows what a layer is FOR, not how often it is needed. Level 1, the maker's control source with our additions, EXECUTED. Everything around it is OUR SIMULATION.

Made 2026-12-23 18:43 with joint/ files `0c5d0fc3bc20`.

| Layer | Already broken | With it: motor lets go after, ms | Without it | With it: current 0.2 to 0.4 s later, A | Without it | Hand moved with / without, mm |
|---|---|---:|---:|---:|---:|---:|
| supply cut | weak wrong voltage, output stage ignores off, reset lead broken | 30 | **never** | 0.0 | 27 | 29 / 29 |
| reset lead | weak wrong voltage, output stage ignores off | 3.8 | 30 | 0.0 | 0.0 | 87 / 29 |
| stop wire | planned stop, reset lead broken | 45 | 134 | 0.0 | 0.0 | 63 / 63 |
| drive's own watchdog | program frozen at full voltage, health wire stuck healthy | 0.2 | 0.5 | 0.0 | 0.0 | 124 / 95 |
