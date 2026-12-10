# SN74LVC1G02DBVR (U55): RUN edge-rate check, 2026-12-10

| Part | Pin | Net (circuit.py now) | Datasheet ref | Finding |
|---|---|---|---|---|
| SN74LVC1G02 (U55) | 4 Y | RUN_NOR -> R159 10k -> RUN | SCES213Y p13, 8.2.1.2 (slow input transitions can cause oscillations) | RUN is an RC node behind 10 kohm |
| SN74LVC1G08 (U44) | 2 B | RUN | SCES217AA p5, 5.3: dt/dv max 10 ns/V at VCC 3.3 V +-0.3 V; p5 VIL 0.8 V, VIH 2 V; p6 Ci 4 pF typ | 10k x 4 pF: steepest point already 12.1 ns/V; 0.8-2.0 V: 21.8 ns/V rising, 30.5 ns/V falling. Over the limit. |
| TLV62569P (U53) | 5 PG | RUN | SLVSDG1C p4: ISINK_PG max 1 mA, VPG,OL 0.4 V at 1 mA; no pin capacitance given | Adds unknown C to RUN |
| SN74LVC1G08 (U44) | 4 Y | SYS_OK -> U21 pin 6, U42 pin 6, R158 1k -> FPGA | - | Any chatter reaches both enable gates and the FPGA |

Earlier reviews: claims-2026-12-10.md #28 covers RUN's extra DELAY behind 10 kohm only; not the transition-rate limit.
audit/footprints/lessons-dual 2026-12-10: no mention.
Hand figures (python): 10k/5 pF 27.2 / 38.2 ns/V; 10k/10 pF 54.5 / 76.4 ns/V; 3.3k/5 pF 9.0 / 12.6 ns/V.
