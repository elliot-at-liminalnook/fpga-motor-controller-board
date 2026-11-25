# Reference: who could build and ship the board

**What to take away:** three companies that make a board, buy the parts,
solder them on and post the result were looked up, and what each says it
can make is now a file the checks read. Our current board is within the
limits of two of them. This says a board is *makeable*. It does not say
what it costs, how long it takes, or whether they have our parts.

## Terms

- **Fabrication:** making the bare board.
- **Assembly:** soldering the parts onto it.
- **Turnkey:** the company also buys the parts, so one order gives a
  finished board.
- **Capability, or limit:** the smallest feature a factory will promise
  to make: the narrowest track, the smallest hole.

## How this was read

On 2026-11-25, through Firefox, from each company's own public
capability page. No account was made, nothing was ordered, no form was
filled in and no file was uploaded. The page text is not stored here: it
is theirs. Only the figures are, in [limits.json](limits.json), with the
page each came from.

A search for turnkey assembly services returned JLCPCB among others. The
other two below were opened directly.

## What each page says

Lengths in mm. "Ring" is the copper left around a via's hole.

| | JLCPCB | PCBWay | MacroFab |
|---|---|---|---|
| Where | China | China | United States |
| Narrowest track | 0.09 | 0.10 | 0.076 |
| Narrowest gap | 0.09 | 0.10 | 0.076 |
| Smallest hole | 0.15 (0.2 preferred) | 0.15 (under 0.2 costs extra) | 0.10 |
| Via ring | 0.05, derived | 0.15 | 0.076 |
| Gap between holes | 0.2 between vias | not found | 0.5 |
| Most layers | 32 | 14 | 36 |
| Parts on both sides | yes | yes | yes |
| Smallest part | "01005" | "01005" | "01005" |
| Buys the parts | see below | see below | yes: "Turnkey component sourcing" |

- **"01005"** is a part size code, about 0.4 by 0.2 mm. Our smallest
  parts are "0603", about 1.6 by 0.8 mm, so this limit is far away.
- **JLCPCB, buying parts:** the search result's summary of their assembly
  page mentions a stock of components. Their capability page, the one
  read here, does not discuss it. Not confirmed from their own page.
- **PCBWay, buying parts:** the assembly page read here lists the forms
  it accepts parts in. It does not say whether they buy them. Not
  confirmed.
- **MacroFab's 0.5 mm between holes** is listed as "PTH Drill to Drill".
  The page does not say whether that is edge to edge or centre to centre.
  The check takes the stricter reading, edge to edge.
- **JLCPCB's via ring** is derived from one sentence: the via should be
  0.1 mm larger than its hole. That is 0.05 mm each side.

## The check

`run.py` step 1e measures the board's smallest features and compares
them with each company's limits.

| | Our board now |
|---|---|
| Narrowest track | 0.20 mm |
| Gap the board's rules demand | 0.20 mm |
| Smallest hole | 0.30 mm |
| Via ring | 0.15 mm |
| Closest two holes | 0.44 mm |
| Layers | 4 |
| Parts on both sides | yes |

| Company | Could make it as it stands? |
|---|---|
| JLCPCB | Yes, within every limit read |
| PCBWay | Yes, within every limit read |
| MacroFab | No: two holes 0.44 mm apart, under their 0.5 mm |

The MacroFab result comes from upstream's layout. Seven pairs of
upstream ground vias sit 0.44 to 0.49 mm apart. None of the holes change
01 added is involved. Nothing was changed to fix it.

A planted fault confirms the check can say no: with one hole shrunk to
0.08 mm, all three refuse.

## What this does not cover

- **Whether they have our parts.** The largest gap. A turnkey order
  fails if one part is out of stock. Checking it needs a supplier part
  number for every part, which the new board's part list should carry
  from the start.
- **Price, delivery time, and delivery to us.** Not looked at.
- **Their own checks.** Each company runs its own review on upload and
  may refuse for reasons its capability page does not list.
- **The standard option.** Several figures are the smallest a company
  can do, sometimes at extra cost. A board at the limit is makeable, not
  cheap.
- **Assembly limits beyond part size:** how close parts may sit, tall
  parts, parts near the board edge. Not read.
- **Whether the pages are current.** They were read once, on the date
  above.
- **Which file format each wants.** Not read, beyond MacroFab's page
  asking for a part list and "Gerbers or native design files". Gerbers
  are the standard drawing files a board editor exports for a factory.

## Seen, not read

- **AISLER** (Germany). Its assembly page mentions free worldwide
  shipping and part sourcing. Its design-rule page was not found.
- **AdvancedPCB** (United States). Appeared in the search as a turnkey
  assembler. Its capability page was not found at the address tried.

Nothing is sent to any of these without the owner's own review.
