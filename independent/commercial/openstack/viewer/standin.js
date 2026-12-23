// SPDX-License-Identifier: MIT
// A small stand-in for a browser's page, so that the test can run the whole script of page.html without a browser. It has only what the page uses. It draws nothing.
// The test calls load(tree of page.html, texts of the recordings, {card, window}) and then runs the page's own script.
var STATE = { frames: [], keys: {}, texts: [], card: 500 };
class Event { constructor(type, more) { this.type = type; Object.assign(this, more || {}); } preventDefault() { this.stopped = true; } }
class Node_ {
  constructor(tag, attrs) { this.tagName = tag; this.attrs = {}; this.kids = []; this.on = {}; this.style = {}; this.parentNode = null; for (const k in attrs || {}) this.setAttribute(k, attrs[k]); const me = this; this.dataset = new Proxy({}, { get: (_, k) => me.attrs['data-' + k], set: (_, k, v) => { me.attrs['data-' + k] = String(v); return true; } }); }
  setAttribute(k, v) { this.attrs[k] = String(v); if (k === 'value') this.value = v; } getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  get className() { return this.attrs.class || ''; } set className(v) { this.attrs.class = String(v); }
  get hidden() { return 'hidden' in this.attrs; } set hidden(v) { if (v) this.attrs.hidden = ''; else delete this.attrs.hidden; }
  get open() { return 'open' in this.attrs; } set open(v) { if (v) this.attrs.open = ''; else delete this.attrs.open; }
  get children() { return this.kids.filter(k => k instanceof Node_); } get lastChild() { return this.kids[this.kids.length - 1]; }
  get textContent() { return this.kids.map(k => k instanceof Node_ ? k.textContent : k).join(''); } set textContent(s) { this.kids = s === '' ? [] : [String(s)]; }
  append(...a) { for (const x of a) { if (x instanceof Node_) { x.parentNode = this; this.kids.push(x); } else this.kids.push(String(x)); } } replaceChildren(...a) { this.kids = []; this.append(...a); }
  get min() { return this.lo; } set min(v) { this.lo = String(v); } get max() { return this.hi; } set max(v) { this.hi = String(v); }
  get value() { const v = this.val === undefined ? (this.tagName === 'select' && this.children[0] ? this.children[0].value : '') : this.val; return this.attrs.type === 'range' ? String(Math.max(Number(this.lo || 0), Math.min(Number(this.hi || 100), Number(v)))) : v; } set value(v) { this.val = String(v); }
  addEventListener(t, f) { (this.on[t] = this.on[t] || []).push(f); } dispatchEvent(e) { e.target = e.target || this; (this.on[e.type] || []).forEach(f => f(e)); } click() { this.dispatchEvent(new Event('click')); }
  get clientWidth() { return STATE.card; } getBoundingClientRect() { return { left: 0, top: 0, width: STATE.card - 26, height: 170 }; } setPointerCapture() {}
  walk() { const o = []; for (const k of this.children) o.push(k, ...k.walk()); return o; }
  fits(q) { const m = q.match(/^([\w-]*)(.*)$/); if (m[1] && this.tagName !== m[1]) return false; for (const p of m[2].match(/#[\w-]+|\.[\w-]+|\[[^\]]+\]/g) || []) { if (p[0] === '#') { if (this.attrs.id !== p.slice(1)) return false; } else if (p[0] === '.') { if (!this.className.split(' ').includes(p.slice(1))) return false; } else { const [, k, v] = p.match(/^\[([\w-]+)(?:="?([^"\]]*)"?)?\]$/); if (!(k in this.attrs) || v !== undefined && this.attrs[k] !== v) return false; } } return true; }
  querySelectorAll(q) { const parts = q.split(' '), end = parts.pop(); return this.walk().filter(e => { if (!e.fits(end)) return false; let k = parts.length - 1, p = e.parentNode; while (k >= 0 && p) { if (p.fits(parts[k])) k--; p = p.parentNode; } return k < 0; }); } querySelector(q) { return this.querySelectorAll(q)[0] || null; }
}
var document, window = globalThis, innerWidth = 1200, navigator = { userAgent: 'stand-in' }, location = { hash: '' }, history = { replaceState() {} };
function load(tree, texts, size) {
  const grow = ([tag, attrs, kids]) => { const e = new Node_(tag, attrs); e.append(...kids.map(k => typeof k === 'string' ? k : grow(k))); return e; };
  const root = new Node_('#document'), html = grow(tree); root.append(html); STATE = { frames: [], texts, card: size.card, late: {} }; innerWidth = size.window;
  document = root; root.documentElement = html; root.title = ''; root.getElementById = id => root.walk().find(e => e.attrs.id === id) || null; root.createElement = t => new Node_(t); root.createElementNS = (_, t) => new Node_(t);
  const ids = {}; root.walk().forEach(e => { if (e.attrs.id) ids[e.attrs.id] = e; }); root.getElementById = id => ids[id] || null;      // the page makes no element with a name later on
}
function addEventListener() {} function matchMedia() { return { matches: false }; } function requestAnimationFrame(f) { STATE.frames.push(f); } function frames(from, step, n) { let t = from; while (n-- > 0 && STATE.frames.length) { const f = STATE.frames.shift(); f(t); t += step; } return STATE.frames.length; }
// the unpacking is the browser's work and not looked at here: a recording node holds only its number
function atob(s) { return s; } class Blob { constructor(a) { this.a = a[0]; } stream() { return this; } pipeThrough() { return Number(String.fromCharCode(...this.a)); } } class DecompressionStream {} class Response { constructor(n) { this.n = n; } text() { return Promise.resolve(STATE.texts[this.n]); } }
