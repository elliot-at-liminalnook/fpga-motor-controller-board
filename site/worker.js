// Serves the site, emails answers from the form, and runs the business phone line.
// Mail forwarding is in forward.js. The phone code and /api/visit are carried over unchanged in behavior from the earlier site.
import { handleMailIn } from './forward.js'

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } })
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f]/g, '').trim().slice(0, max)
const EMAIL = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/

async function sendMail(env, subject, text, reply) {
  if (!env.RESEND_API_KEY) return false
  const mail = { from: env.MAIL_FROM, to: [env.MAIL_TO], subject: subject.replace(/[\r\n]+/g, ' '), text }
  if (EMAIL.test(reply || '')) mail.reply_to = reply
  try {
    const res = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
      body: JSON.stringify(mail),
    })
    if (!res.ok) console.error('resend failed', res.status, await res.text())
    return res.ok
  } catch (e) {
    console.error('resend unreachable', String(e))
    return false
  }
}

// The form on the home page. Works with or without JavaScript in the visitor's browser.
async function handleNeed(request, env) {
  if (request.method !== 'POST') return json(405, { ok: false, error: 'method' })
  const page = !(request.headers.get('accept') || '').includes('application/json')
  const say = (status, body, words) => page
    ? new Response(`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Get AI Running</title><link rel="stylesheet" href="/css/site.css"><main><section class="band yel"><div class="in"><h1>${words}</h1><p><a class="btn" href="/">Back to the home page</a></p></div></section></main></html>`, { status, headers: { 'content-type': 'text/html; charset=utf-8' } })
    : json(status, body)
  const origin = request.headers.get('origin')
  if (origin && origin !== new URL(request.url).origin) return json(403, { ok: false, error: 'origin' })
  if (+(request.headers.get('content-length') || 0) > 40000) return say(413, { ok: false, error: 'too_long' }, 'That answer is too long to send.')
  let form
  try { form = await request.formData() } catch { return say(400, { ok: false, error: 'bad_form' }, 'That didn’t come through. Please try again.') }
  if (clean(form.get('website'), 200)) return say(200, { ok: true }, 'Thank you.') // hidden field that only bots fill in
  const need = form.getAll('need').slice(0, 12).map(v => clean(v, 60)).filter(Boolean).join(', ')
  const f = k => clean(form.get(k), 5000)
  const more = f('more'), build = f('build'), now = f('now'), reply = clean(form.get('reply'), 200)
  if (!need && !more && !build && !now) return say(400, { ok: false, error: 'empty' }, 'Choose an option or write a few words first.')
  const text = [['What matters most', need], ['What they need that they can’t buy today', more], ['What they’d like to build', build], ['What they use now, and what they’d change', now], ['Reply to', reply || '(no email given)']]
    .filter(([, v]) => v).map(([k, v]) => `${k}:\n${v}`).join('\n\n')
  return await sendMail(env, 'Motor controller need: ' + (more || need || build || now).replace(/\s+/g, ' ').slice(0, 70), text + '\n', reply)
    ? say(200, { ok: true }, 'Thank you. We got it.')
    : say(502, { ok: false, error: 'send_failed' }, 'That didn’t send. Please email hello@getairunning.com.')
}

async function handleVisit(request, env) {
  if (request.method !== 'POST') return json(405, { ok: false, error: 'method' })
  if (!env.RESEND_API_KEY) return json(503, { ok: false, error: 'not_configured' })
  let data
  try { data = await request.json() } catch { return json(400, { ok: false, error: 'bad_json' }) }
  if (clean(data.website, 200)) return json(200, { ok: true })
  const name = clean(data.name, 120), company = clean(data.company, 160), contact = clean(data.contact, 160), job = clean(data.job, 2000)
  if (!name || !company || !contact) return json(400, { ok: false, error: 'missing_fields' })
  return await sendMail(env, `Visit request: ${company}`, `Name: ${name}\nBusiness: ${company}\nPhone or email: ${contact}\n\nWhat takes the most time:\n${job || '(not given)'}\n`, contact)
    ? json(200, { ok: true }) : json(502, { ok: false, error: 'send_failed' })
}

const AUDIO = 'https://getairunning.com/assets/audio'
const twiml = body => new Response(`<?xml version="1.0" encoding="UTF-8"?><Response>${body}</Response>`, { headers: { 'content-type': 'text/xml' } })
async function handleTwilio(request, env, url) {
  const [, , token, action] = url.pathname.split('/')
  if (!env.TWILIO_HOOK_TOKEN || token !== env.TWILIO_HOOK_TOKEN) return new Response('Not found', { status: 404 })
  if (request.method !== 'POST') return new Response('Method not allowed', { status: 405 })
  const form = await request.formData()
  const get = k => clean(form.get(k), 2000)
  const base = `https://getairunning.com/twilio/${token}`
  if (action === 'voice') {
    const from = encodeURIComponent(get('From'))
    // Recorded greeting: "Thanks for calling Get AI Running. Please leave your name, your company and
    // your phone number after the tone, and I'll call you back within one business day."
    return twiml(`<Play>${AUDIO}/greeting.wav</Play><Record maxLength="120" playBeep="true" trim="trim-silence" action="${base}/done" recordingStatusCallback="${base}/recording?from=${from}" recordingStatusCallbackEvent="completed"/><Play>${AUDIO}/no-message.wav</Play>`)
  }
  if (action === 'done') return twiml(`<Play>${AUDIO}/thanks.wav</Play><Hangup/>`)
  if (action === 'recording') {
    const from = clean(url.searchParams.get('from'), 40) || 'unknown number'
    const ok = await sendMail(env, `Voicemail from ${from}`, `New voicemail on the Get AI Running line.\n\nFrom: ${from}\nLength: ${get('RecordingDuration') || '?'} seconds\nListen: ${get('RecordingUrl')}.mp3\n`)
    return new Response(ok ? 'ok' : 'mail failed', { status: ok ? 200 : 502 })
  }
  if (action === 'sms') {
    await sendMail(env, `Text from ${get('From') || 'unknown number'}`, `New text to the Get AI Running line.\n\nFrom: ${get('From')}\n\n${get('Body')}\n`)
    return twiml('')
  }
  return new Response('Not found', { status: 404 })
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url)
    const isLocal = url.hostname === 'localhost' || url.hostname === '127.0.0.1'
    if (!isLocal && (url.protocol === 'http:' || url.hostname === 'www.getairunning.com')) {
      url.protocol = 'https:'
      if (url.hostname === 'www.getairunning.com') url.hostname = 'getairunning.com'
      return Response.redirect(url.toString(), 301)
    }
    if (url.pathname === '/api/need') return handleNeed(request, env)
    if (url.pathname === '/api/visit') return handleVisit(request, env)
    if (url.pathname === '/api/mail-in') return handleMailIn(request, env, ctx)
    if (url.pathname.startsWith('/twilio/')) return handleTwilio(request, env, url)
    return env.ASSETS.fetch(request)
  },
}
