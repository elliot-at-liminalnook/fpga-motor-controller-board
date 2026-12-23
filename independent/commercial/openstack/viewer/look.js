// SPDX-License-Identifier: MIT
// Reads what the page really shows: every text, lamp mark, arm position and a few points of every curve. tests/test_viewer.py runs it on standin.js and compares each reading with the recording.
// In a real browser: open gallery.html, paste this file into the console, then `await proof()`. The answer goes into seen.json. The test then repeats the same readings and needs the same hash, letter by letter.
function screen_() {
  const $ = id => document.getElementById(id), all = (q, e = document) => [...e.querySelectorAll(q)], text = id => $(id).textContent, A = (e, ...ks) => ks.map(k => Number(e.getAttribute(k)).toFixed(4)), seen = e => e.style.display !== 'none';
  const texts = (a, x) => Object.fromEntries(all(`[${a}]`).map(e => [e.getAttribute(a), x(e)]));
  const stage = s => s.hidden ? null : { name: s.querySelector('h3').textContent, say: all('div', s).map(e => e.textContent), arms: all('g', s).map(g => { const [ghost, arm] = all('line', g), [hand, hub, core] = all('circle', g), r = all('rect', g), t = (all('polyline', g)[0].getAttribute('points') || '').split(' ');
    return { arm: seen(arm) ? A(arm, 'x1', 'y1', 'x2', 'y2') : null, ghost: seen(ghost) ? A(ghost, 'x1', 'y1', 'x2', 'y2') : null, hand: seen(hand) ? A(hand, 'cx', 'cy') : null, trail: t[t.length - 1].split(',').map(x => Number(x).toFixed(4)), motor: seen(core) ? core.getAttribute('fill') : null, pads: r.filter(seen).map(e => [((Number(e.getAttribute('x')) + Number(e.getAttribute('width')) / 2 - Number(hub.getAttribute('cx'))) / Number(hub.getAttribute('r'))).toFixed(3), e.getAttribute('fill')]) }; }) };
  const plot = c => { const svg = c.querySelector('svg'), title = c.querySelector('h3').textContent; if (!svg) return { title, says: c.querySelector('p').textContent };
    const ax = all('text', svg).map(e => [e.textContent, Number(e.getAttribute('x')), Number(e.getAttribute('y')), e.getAttribute('text-anchor')]), lines = all('line', svg), cur = lines[lines.length - 1];
    return { title, legend: all('.legend div', c).map(d => [d.children[0].getAttribute('style'), d.children[1].textContent, d.children[2].getAttribute('data-show')]), box: all('rect', svg).map(e => A(e, 'x', 'y', 'width', 'height'))[0], axes: ax, cursor: seen(cur) ? A(cur, 'x1')[0] : null, curves: all('path', svg).map(p => { const q = p.getAttribute('d').match(/[ML][^MLh]*/g) || [], pick = [...new Set([0, .13, .37, .5, .71, .9, 1].map(x => Math.round(x * (q.length - 1))))]; return { ink: p.getAttribute('stroke'), dash: !!p.getAttribute('stroke-dasharray'), n: q.length, points: pick.filter(i => i >= 0).map(i => [i, q[i]]) }; }) }; };
  return { clock: text('clock'), slider: Number($('slider').value), of: [Number($('slider').min), Number($('slider').max)], beside: Number($('beside').value), window: all('[data-win]').filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.win)[0], arm: all('#joints button').findIndex(b => b.getAttribute('aria-pressed') === 'true'),
    head: { kind: text('kind'), kindtext: text('kindtext'), tab: document.title, title: text('title'), look: text('look'), end: text('end'), first: text('numbers'), more: $('morewrap').hidden ? null : text('more'), note: text('note'), typical: text('typical'), zero: text('zero'), evidence: all('#evidence tr').map(r => [...r.children].map(e => e.textContent)) },
    values: texts('data-show', e => e.textContent), columns: all('#lamps thead th').map(e => e.textContent), lamps: texts('data-lamp', e => { const c = e.parentNode; return [e.textContent, c.children[0].textContent, c.className]; }), stages: [stage($('stage0')), stage($('stage1'))], plots: all('#plots section').map(plot),
    story: all('#story button').map(b => [b.children[0].textContent, b.children[1].textContent, b.className]), other: all('#other button').map(b => [b.children[0].textContent, b.children[1].textContent]) };
}
function look(n) {      // the whole tour through run n
  const $ = id => document.getElementById(id), out = [], cards = [...document.querySelectorAll('#gallery button')], win = w => document.querySelector(`[data-win="${w}"]`).click(), note = did => out.push({ did, ...screen_() });
  if (cards[n]) cards[n].click(); note('open');
  const slide = x => { const s = $('slider'); s.value = Math.round(Number(s.min) + x * (Number(s.max) - Number(s.min))); s.dispatchEvent(new Event('input')); };
  slide(.62); note('slide'); win('close'); slide(.4); note('slide'); win('all'); for (const x of [.08, .55, .97]) { slide(x); note('slide'); }
  [...document.querySelectorAll('#story button')].forEach((b, i) => { b.click(); note('event ' + i); });
  const b = $('beside'); for (const o of [...b.children].map(o => o.value)) if (o !== b.value) { b.value = o; b.dispatchEvent(new Event('change')); note('beside ' + o); }
  [...document.querySelectorAll('#joints button')].forEach((x, i) => { x.click(); note('arm ' + i); });
  return out;
}
async function proof() {
  const sha = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map(x => x.toString(16).padStart(2, '0')).join(''), films = [], n = document.querySelectorAll('#gallery button').length, script = [...document.querySelectorAll('script:not([data-recording])')].pop().textContent;
  document.getElementById('pick').open = true; let readings = 0, wide = new Set();
  for (let i = 0; i < n; i++) { const r = look(i); readings += r.length; document.querySelectorAll('#plots section').forEach(c => wide.add(c.clientWidth)); films.push(await sha(JSON.stringify(r))); }
  return JSON.stringify({ browser: navigator.userAgent.split(' ').filter(x => /^(Chrome|Firefox|Version)\//.test(x)).join(' '), window: innerWidth, card: [...wide], script: await sha(script), recordings: await sha([...document.querySelectorAll('script[data-recording]')].map(e => e.textContent).join('\n')), readings, films });
}
