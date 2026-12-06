# Price-reading scripts

These scripts read public price pages for
[docs/research/price-estimate.md](../../docs/research/price-estimate.md) and
[docs/research/mosfet-alternatives.md](../../docs/research/mosfet-alternatives.md).
They were written on 2026-11-29 and 2026-11-30.

Each one drives Firefox through Selenium. Selenium is the `python3-selenium`
package from Ubuntu's archive, and geckodriver comes from the Firefox snap
(`/snap/bin/geckodriver`).

**What they do not do:** sign in, upload a design file, add anything to a cart,
or accept terms. They enter board settings or part counts into the makers'
public calculators, and read the page text back. Sending the design to a maker
needs the owner's review first (CLAUDE.md).

**Run them from a scratch folder.** Several write their pages into `pages/`
under the folder they are run from. The sites change their pages without
notice, so expect to mend the page-reading parts; the comments in each script
say what they look for.

| Script | Reads |
|---|---|
| `fetch_text.py OUTDIR WAIT name=url ...` | Any page's visible text |
| `lcsc_search.py LIST OUTDIR` | LCSC's search page for each part number in LIST |
| `lcsc_parse.py PAGES OUT.json` | Turns those pages into rows: part, LCSC number, stock, price breaks |
| `lcsc_api.py OUTPREFIX 'path\|json' ...` | LCSC's catalogue through its own search, called from inside its page (used for the MOSFET listing) |
| `lcsc_fets.py OUT.json pages...` | Turns that listing into a table of N-channel MOSFETs |
| `jlc_board.py "Label=Option" ...` | JLCPCB's bare-board quote (cart.jlcpcb.com/quote), 4 layers, 180 × 150 mm, then each option given |
| `pcbway_board.py 3/3mil` | PCBWay's bare-board quote (pcbway.com/orderonline.aspx) at the given track and gap class |
| `pcbway_assembly.py QTY KINDS SMD BGA THT` | PCBWay's assembly estimate (pcbway.com/quotesmt.aspx) |
| `macrofab_board.py` | MacroFab's quote from specifications (factory.macrofab.com/quick_quote) |

Downloaded pages are untrusted text. Read them with `python3 -I`.

Not covered: DigiKey refused automated reading (a bot check, which these
scripts do not get round), and Mouser's page came back empty.
