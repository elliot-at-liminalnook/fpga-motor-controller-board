# getairunning.com

The rebuilt site. Plain HTML, CSS and JavaScript, with no framework and nothing loaded from other companies.

| Folder | What it holds |
|---|---|
| `src/` | The words, styles and scripts. Edit these. |
| `tools/` | `build.py` makes the site, `share.mjs` draws the link preview, `check.mjs` tests it. |
| `public/` | The finished site. This is the only folder to upload. |
| `previous/` | A copy of the old home and Teams pages, saved 2026-12-21. Pages only, not their pictures. Kept on the owner’s computer, not in git. |

```bash
python3 tools/build.py
```

Add `--fast` to skip remaking the pictures. Artwork and data come from the earlier page's folder. Set `SOURCE` if it moves.

The checks need Playwright and axe from that same folder, and Chromium. They cover errors, sideways scrolling, links within the site, the main controls, and automatic accessibility checks at two sizes. They don't cover other browsers, real phones, screen readers, outside links or whether a claim is true.

The arm animation uses `src/arm.json`, one matched pair from the recorded bump test. `tools/arm.py` makes it from the large local recordings and checks them against their saved fingerprints.

The motors, cup, arm, circuit and screen are 3D renders made in Blender 4.5 LTS. `tools/art/render.sh` makes them again, and `pack.py` crops them into `static/img` and saves their positions in `src/art.json`. They share the main gripper picture's lighting and model. The pictures are illustrations. The hand's closing movement and the arm's position, cushion travel and force come from recorded simulations. The motor's turning is tied to the hand's travel at a speed chosen to look right.

Results live in `src/results.json`. Each one needs its limits and a source. Revision D and E write-ups link to the public commit in `LATEST` in `build.py`.

`_redirects` sends `/teams` to the home page.

## The live site

Put live 2026-12-23 as version `96f41a01-cc33-451e-95bb-e12a82edf017` of the Cloudflare Worker `getairunning`: the one-story redesign with the owner's own copy, plus mail forwarding. Version `a1990e14-25bd-49c4-8f84-0ef2274d1028` is the same site without forwarding. That replaced `b7cd9470-3a22-40c3-8a44-e73bcc3779fd`, the longer homepage with the corrected slip result, which had replaced `411be054-e6f6-4240-b70a-0259d168a81d` earlier that day. The version from 2026-12-21 is `aa7fdada-0530-457c-905b-890abacd0ef9`. The first rewrite is `d83f9f3f-204b-43cc-b30f-808dc5a9d35f`. The old business pages are `c274d9c9-8c50-4e84-b3be-e28d6070c6cc`.

`worker.js` does more than serve pages:

- `/api/need` emails form answers to `hello@getairunning.com`, which is a Resend inbox.
- `/twilio/…` answers the business phone line, records voicemail and forwards texts by email. The greetings are in `static/assets/audio/`. Without them callers hear nothing.
- `/api/mail-in` forwards mail for one Resend inbox to a private address. Resend calls it when mail arrives. The code and its five settings are in `forward.js`. Mail that Resend files as spam is not forwarded. If forwarding stops, check Resend for a disabled webhook and for the destination on the suppression list. Marking a forwarded message as spam can put it there.
- `/api/visit` is the old visit form's route, kept for anyone with an old page open.

Mail settings, keys and the phone token live in Cloudflare. `--keep-vars` stops an update from erasing them.

```bash
node --test test/worker.test.mjs test/forward.test.mjs
```

To update, build, run the checks and the test above, then use Wrangler from this folder:

```bash
wrangler versions upload --keep-vars
```

That prints a version ID and a private preview address. Compare it with `tools/compare-live.sh`, then switch visitors to it:

```bash
wrangler versions deploy <version-id>@100%
```

Deploying the old ID the same way brings the old site back. If Wrangler times out here, set `NODE_OPTIONS=--network-family-autoselection-attempt-timeout=5000`.
