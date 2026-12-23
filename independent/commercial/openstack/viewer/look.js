// SPDX-License-Identifier: MIT
// Reads what the gallery page really shows. Open gallery.html in a browser, paste this into its console, and save the answer as seen.json. tests/test_viewer.py compares it with the recordings.
await (async () => {
  const $ = id => document.getElementById(id), wait = () => new Promise(r => setTimeout(r, 0)), seen = [], heads = [];
  const recs = await Promise.all([...document.querySelectorAll('script[data-recording]')].map(async n => JSON.parse(await new Response(new Blob([Uint8Array.from(atob(n.textContent.trim()), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).text())));
  const cards = [...document.querySelectorAll('#gallery button')];
  for (let i = 0; i < cards.length; i++) {
    cards[i].click(); await wait(); const name = recs[i].name;
    heads.push({ name, kind: $('kind').textContent, numbers: [...document.querySelectorAll('[data-number]')].map(e => e.textContent), events: [...$('story').querySelectorAll('button')].map(b => b.lastChild.textContent.replace(/^arm \d+: /, '')) });
    const read = t => { for (const run of [0, 1]) { const beside = Number($('beside').value), f = (a, x) => Object.fromEntries([...document.querySelectorAll(`[${a}]`)].filter(e => e.getAttribute(a).startsWith(run + '|')).map(e => [e.getAttribute(a).slice(2), e.textContent])); seen.push({ name, run: run ? beside : 0, t, clock: $('clock').textContent, values: f('data-show'), lamps: f('data-lamp') }); } };
    const events = recs[i].runs[0].events, rows = [...$('story').querySelectorAll('button')]; for (let k = 0; k < events.length; k += 3) if (events[k].t !== null) { rows[k].click(); read(events[k].t); }
  }
  return JSON.stringify({ browser: navigator.userAgent.replace(/\(.*?\)/g, '').replace(/ +/g, ' ').split(' ').filter(x => /^(Chrome|Firefox|Version)\//.test(x)).join(' '), seen, heads });
})()
