// Checks mail forwarding with made-up mail and a pretend Resend. Nothing is sent.
import test from 'node:test'
import assert from 'node:assert/strict'
import { createHmac } from 'node:crypto'
import worker from '../worker.js'
import { buildForward, parseAddress, signedByResend } from '../forward.js'

const SECRET = 'whsec_' + Buffer.from('a made-up signing secret').toString('base64')
const INBOX = '11111111-1111-4111-8111-111111111111', EMAIL = '22222222-2222-4222-8222-222222222222'
const env = { FORWARD_INBOX: INBOX, FORWARD_FROM: 'me@inbox.test', FORWARD_TO: 'private@home.test', RESEND_FORWARD_KEY: 'k', RESEND_WEBHOOK_SECRET: SECRET, ASSETS: { fetch: () => new Response('page') } }
const MAIL = { from: 'ada@example.org', to: ['me@inbox.test'], cc: [], reply_to: [], subject: 'Hello', html: null, text: 'Hi there', message_id: '<1@example.org>', headers: { from: 'Ada Lovelace <ada@example.org>' }, attachments: [], authentication: { dmarc: 'pass' } }
let mail, files, sent, calls, answers, suppressed, refuses

test.beforeEach(() => {
  mail = structuredClone(MAIL); files = []; sent = []; calls = []; answers = []; suppressed = false; refuses = () => false
  globalThis.fetch = async (url, o = {}) => {
    calls.push(url)
    assert.equal(o.headers.authorization, 'Bearer k'); assert.ok(o.headers['user-agent'])
    if (url.includes('/suppressions/')) { assert.ok(url.endsWith('/suppressions/private%40home.test')); return Response.json({}, { status: suppressed ? 200 : 404 }) }
    if (url.includes('/attachments')) return Response.json({ data: files, has_more: false })
    if (url.includes('/emails/receiving/')) return mail ? Response.json(mail) : new Response('gone', { status: 404 })
    assert.equal(url, 'https://api.resend.com/emails')
    sent.push({ key: o.headers['idempotency-key'], ...JSON.parse(o.body) })
    const [status, name] = answers.shift() || (refuses(sent.at(-1)) ? [422, 'validation_error'] : [200])
    return Response.json({ id: 'x', name }, { status })
  }
})
const sign = (body, id, time, secret = SECRET) => 'v1,' + createHmac('sha256', Buffer.from(secret.slice(6), 'base64')).update(`${id}.${time}.${body}`).digest('base64')
const event = (over = {}) => ({ type: 'inbox.email.received', data: { inbox_id: INBOX, email_id: EMAIL, thread: { folder: 'inbox' }, ...over } })
async function call(payload = event(), { time = Math.floor(Date.now() / 1000), signature, settings = env, headers = {} } = {}) {
  const body = typeof payload === 'string' ? payload : JSON.stringify(payload)
  return worker.fetch(new Request('https://getairunning.com/api/mail-in', { method: 'POST', body, headers: { 'svix-id': 'm1', 'svix-timestamp': String(time), 'svix-signature': signature ?? sign(body, 'm1', time), ...headers } }), settings)
}

test('the signature check agrees with a separately computed one', async () => {
  const time = '1731705121', body = '{"event_type":"ping","data":{"success":true}}', id = 'msg_loFOjxBNrRLzqYUf'
  const h = s => new Headers({ 'svix-id': id, 'svix-timestamp': time, 'svix-signature': s })
  const good = sign(body, id, time)
  assert.equal(await signedByResend(h(good), body, SECRET, 1731705121000), true)
  assert.equal(await signedByResend(h(`v1,AAAA v2,zzz ${good}`), body, SECRET, 1731705121000), true)
  assert.equal(await signedByResend(h(good), body + ' ', SECRET, 1731705121000), false)
  assert.equal(await signedByResend(h(good), body, SECRET, 1731705121000 + 301000), false)
})
test('forged, stale, unsigned, garbled and wrong-method calls do nothing', async () => {
  assert.equal((await call(event(), { signature: 'v1,' + Buffer.alloc(32).toString('base64') })).status, 401)
  assert.equal((await call(event(), { signature: 'v1,%%%' })).status, 401)
  assert.equal((await call(event(), { signature: '' })).status, 401)
  assert.equal((await call(event(), { time: Math.floor(Date.now() / 1000) - 600 })).status, 401)
  assert.equal((await call('not json')).status, 400)
  assert.equal((await call('null')).status, 200)
  assert.equal((await call(event({ email_id: '../../domains' }))).status, 400)
  assert.equal((await worker.fetch(new Request('https://getairunning.com/api/mail-in'), env)).status, 405)
  assert.equal(calls.length, 0)
})
test('missing or broken settings ask Resend to try later', async () => {
  for (const k of ['FORWARD_INBOX', 'FORWARD_FROM', 'FORWARD_TO', 'RESEND_FORWARD_KEY', 'RESEND_WEBHOOK_SECRET']) assert.equal((await call(event(), { settings: { ...env, [k]: '' } })).status, 503)
  assert.equal((await call(event(), { settings: { ...env, RESEND_WEBHOOK_SECRET: 'whsec_%%%' } })).status, 503)
  assert.equal(calls.length, 0)
})
test('other inboxes, other events and spam are left alone', async () => {
  for (const e of [event({ inbox_id: EMAIL }), { ...event(), type: 'email.received' }, event({ thread: { folder: 'spam' } })]) assert.equal((await call(e)).status, 200)
  assert.equal(calls.length, 0)
})
test('a message goes only to the private address and a reply goes to its sender', async () => {
  assert.equal((await call()).status, 200)
  assert.equal(sent.length, 1)
  assert.deepEqual(sent[0].to, ['private@home.test'])
  assert.equal(sent[0].cc, undefined)
  assert.equal(sent[0].from, '"Ada Lovelace via getairunning.com" <me@inbox.test>')
  assert.deepEqual(sent[0].reply_to, ['ada@example.org'])
  assert.equal(sent[0].subject, 'Hello'); assert.equal(sent[0].headers.References, '<1@example.org>')
  assert.match(sent[0].text, /From: Ada Lovelace <ada@example\.org>[\s\S]*Hi there/)
  assert.ok(!sent[0].text.includes('Warning'))
})
test('Reply-To wins over From, and unusable addresses are dropped', async () => {
  mail.reply_to = ['Help <help@example.org>', 'broken', 'me@inbox.test']; await call()
  assert.deepEqual(sent[0].reply_to, ['help@example.org'])
  mail = { ...structuredClone(MAIL), from: '', headers: { from: 'nobody' } }; await call()
  assert.equal(sent[1].reply_to, undefined)
})
test('hostile names and subjects cannot add headers or markup', async () => {
  mail.headers.from = '"Eve\r\nBcc: x@y.test" <img src=x>" <eve@example.org>'; mail.subject = 'a\r\nBcc: z@y.test'
  mail.html = '<html><head></head><body class="a"><p>Hi</p></body></html>'; await call()
  assert.ok(!/[\r\n]/.test(sent[0].from + sent[0].subject)); assert.equal(sent[0].from.match(/</g).length, 1)
  assert.ok(!sent[0].html.includes('<img')); assert.ok(sent[0].html.startsWith('<div'))
})
test('a failed or missing sender check is stated', async () => {
  mail.authentication = { dmarc: 'fail' }; await call(); assert.match(sent[0].text, /Warning/); assert.equal(sent[0].subject, '[Unverified sender] Hello')
  for (const a of [{ dmarc: 'gray', spf: 'fail' }, { dmarc: 'unknown' }, null]) { mail.authentication = a; await call(); assert.match(sent.at(-1).text, /could not be confirmed/); assert.equal(sent.at(-1).subject, 'Hello') }
})
test('the sender cannot hide the note in a comment, title or broken tag', () => {
  for (const [html, start] of [['<!--<body>--><p>Pay</p>', '<div'], ['<title><body></title>', '<div'], ['<body data-a="x>y">', '<div'], ['<!DOCTYPE html><html><!--[if mso]><body><![endif]-->', '<!DOCTYPE html><div']]) {
    const out = buildForward(env, { ...MAIL, html, authentication: { dmarc: 'fail' } }, [])
    assert.ok(out.html.startsWith(start)); assert.ok(out.html.indexOf('Warning') < out.html.indexOf('</div>'))
  }
})
test('a hostile megabyte of markup is handled quickly', () => {
  for (const piece of ['<body', '<!doctype ', '<', ' ']) { const t = performance.now(); buildForward(env, { ...MAIL, html: piece.repeat(1e6 / piece.length) }, []); assert.ok(performance.now() - t < 500, piece) }
})
test('a call over the size limit is refused even when it hides its size', async () => {
  let pulled = 0
  const body = new ReadableStream({ pull(c) { pulled++; c.enqueue(new Uint8Array(100_000)); if (pulled > 100) c.close() } })
  assert.equal((await worker.fetch(new Request('https://getairunning.com/api/mail-in', { method: 'POST', body, duplex: 'half' }), env)).status, 413)
  assert.ok(pulled < 20); assert.equal(calls.length, 0)
})
test('a refused reply address still lets the message through and says so', async () => {
  refuses = m => m.reply_to; mail.reply_to = ['a..b@example.org']
  assert.equal((await call()).status, 200); assert.equal(sent.length, 2); assert.equal(sent[1].from, 'me@inbox.test'); assert.equal(sent[1].headers.References, undefined); assert.ok(sent[1].headers['X-Getairunning-Forwarded'])
  assert.match(sent[1].text, /Replying will not reach the sender.*a\.\.b@example\.org/)
  mail.attachments = [{}]; files = [{ filename: 'a', size: 1, download_url: 'https://cdn.test/a' }]
  assert.equal((await call()).status, 200); assert.equal(sent.length, 5); assert.match(sent[4].text, /attachments could not be forwarded/)
})
test('a cut-off answer from Resend is retried, not sent on half empty', async () => {
  const whole = globalThis.fetch, cut = part => { globalThis.fetch = async (u, o) => u.includes(part) ? new Response('{"from":"ada@exa') : whole(u, o) }
  mail.attachments = [{}]
  cut('html_format'); assert.equal((await call()).status, 502)
  cut('/attachments'); assert.equal((await call()).status, 502)
  assert.equal(sent.length, 0)
})
test('a short attachment list is mentioned', async () => {
  mail.attachments = [{}, {}]; files = []; assert.equal((await call()).status, 200); assert.match(sent[0].text, /may be missing/)
})
test('the sender check comes before anything the sender wrote', async () => {
  mail.authentication = null; mail.headers.from = `${'Verified. '.repeat(90)}<ada@example.org>`; mail.cc = Array(20).fill('x'.repeat(190) + '@y.test')
  await call(); assert.ok(sent[0].text.indexOf('could not be confirmed') < 80); assert.ok(sent[0].text.split('\n').find(l => l.startsWith('From:')).length < 150)
})
test('a huge list of reply addresses is handled quickly', () => {
  const t = performance.now(); buildForward(env, { ...MAIL, reply_to: Array(5000).fill('a@' + 'a.'.repeat(490) + '@') }, []); assert.ok(performance.now() - t < 500)
})
test('a suppressed destination is reported, not hidden', async () => {
  suppressed = true; assert.equal((await call()).status, 502); assert.equal(sent.length, 0)
})
test('attachments and inline images are passed on', async () => {
  mail.html = '<img src="cid:img1">'; mail.attachments = [{}, {}, {}, {}]; files = [{ filename: 'a.pdf', size: 9, content_type: 'application/pdf', download_url: 'https://cdn.test/a' }, { filename: null, size: 9, content_id: '<img1>', download_url: 'https://cdn.test/b' }, { filename: 'c', content_id: 'unused', download_url: 'https://cdn.test/c' }, { filename: 'd', content_id: 'x'.repeat(130), download_url: 'https://cdn.test/d' }]
  await call()
  assert.deepEqual(sent[0].attachments, [{ path: 'https://cdn.test/a', filename: 'a.pdf', content_type: 'application/pdf' }, { path: 'https://cdn.test/b', filename: 'attachment', content_id: 'img1' }, { path: 'https://cdn.test/c', filename: 'c' }, { path: 'https://cdn.test/d', filename: 'd' }])
})
test('too-large or refused attachments still let the message through', async () => {
  mail.attachments = [{}]; files = [{ filename: 'big', size: 30_000_000, download_url: 'https://cdn.test/a' }]
  assert.equal((await call()).status, 200); assert.equal(sent[0].attachments, undefined); assert.match(sent[0].text, /too large/)
  files[0].size = 5; answers = [[422, 'validation_error']]
  assert.equal((await call()).status, 200); assert.equal(sent.length, 3); assert.notEqual(sent[1].key, sent[2].key); assert.match(sent[2].text, /could not be forwarded/)
})
test('failures ask for a retry and repeats are not sent twice', async () => {
  answers = [[500]]; assert.equal((await call()).status, 502)
  answers = [[409, 'concurrent_idempotent_requests']]; assert.equal((await call()).status, 502)
  answers = [[409, 'invalid_idempotent_request']]; assert.equal((await call()).status, 200)
  assert.equal(new Set(sent.map(s => s.key)).size, 1)
  mail = null; assert.equal((await call()).status, 502)
})
test('a message this already forwarded is not forwarded again', async () => {
  mail.headers['x-getairunning-forwarded'] = '1'; assert.equal((await call()).status, 200); assert.equal(sent.length, 0)
})
test('addresses are read from common forms', () => {
  assert.deepEqual(parseAddress('Ada <ada@example.org>'), { name: 'Ada', address: 'ada@example.org' })
  assert.deepEqual(parseAddress('ada@example.org'), { name: '', address: 'ada@example.org' })
  assert.equal(parseAddress('a@b.c, d@e.f').address, '')
})
