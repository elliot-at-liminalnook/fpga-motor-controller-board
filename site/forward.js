// Forwards mail that arrives in one Resend inbox to another address.
// Resend calls /api/mail-in when mail arrives. The call holds only a summary, so this fetches the
// message and sends it on. Resend's own "forward" call can't set Reply-To, so it isn't used here.
//
// Settings, all kept in Cloudflare because the destination is private:
//   FORWARD_INBOX  the ID of the one inbox to forward. Mail for any other inbox is ignored.
//   FORWARD_FROM   that inbox's address, used as the sender
//   FORWARD_TO     where the mail goes
//   RESEND_FORWARD_KEY     secret: a Resend key with full access, needed to read stored mail
//   RESEND_WEBHOOK_SECRET  secret: proves a call came from Resend
const API = 'https://api.resend.com'
const LOOP = 'X-Getairunning-Forwarded'
const MAX_ATTACHMENTS = 27_000_000 // bytes before encoding. Resend's limit is 40 MB after encoding.
const ADDRESS = /^[^\s@<>(),;:"[\]\\]+@[^\s@<>(),;:"[\]\\]+\.[^\s@<>(),;:"[\]\\]+$/

const reply = (status, words) => new Response(words, { status })
const oneLine = (v, max) => String(v ?? '').replace(/[\u0000-\u001f\u007f\u2028\u2029]+/g, ' ').trim().slice(0, max)
const escape = v => v.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])

// "Ada Lovelace <ada@example.org>" becomes its name and address. The address is '' if it isn't usable.
export function parseAddress(value) {
  const s = oneLine(value, 1000)
  const m = s.match(/^(.*)<([^<>]*)>$/)
  const address = (m ? m[2] : s).trim()
  const name = m ? m[1].replace(/["\\<>]/g, '').trim() : ''
  // A name containing "=?" is still encoded, so it is unreadable.
  return { name: name.includes('=?') ? '' : name, address: ADDRESS.test(address) ? address : '' }
}

// Reads the call, giving up past the limit even if the caller didn't state a size. Returns null then.
async function readUpTo(request, limit) {
  if (Number(request.headers.get('content-length') || 0) > limit) return null
  if (!request.body) return ''
  const reader = request.body.getReader(), decoder = new TextDecoder()
  let size = 0, text = ''
  for (;;) {
    const { done, value } = await reader.read()
    if (done) return text + decoder.decode()
    size += value.byteLength
    if (size > limit) { await reader.cancel(); return null }
    text += decoder.decode(value, { stream: true })
  }
}

// Resend signs "id.timestamp.body" with the secret (the Svix scheme). Calls over five minutes old are refused.
export async function signedByResend(headers, body, secret, now = Date.now()) {
  const id = headers.get('svix-id'), time = headers.get('svix-timestamp'), signatures = headers.get('svix-signature')
  if (!id || !signatures || !/^\d+$/.test(time || '') || Math.abs(now / 1000 - Number(time)) > 300) return false
  const bytes = b64 => Uint8Array.from(atob(b64), c => c.charCodeAt(0))
  const key = await crypto.subtle.importKey('raw', bytes(secret.trim().replace(/^whsec_/, '')), { name: 'HMAC', hash: 'SHA-256' }, false, ['verify'])
  const signed = new TextEncoder().encode(`${id}.${time}.${body}`)
  for (const part of signatures.split(' ')) {
    if (!part.startsWith('v1,')) continue
    let signature
    try { signature = bytes(part.slice(3)) } catch { continue }
    if (await crypto.subtle.verify('HMAC', key, signature, signed)) return true
  }
  return false
}

async function resend(env, path, options = {}) {
  const res = await fetch(API + path, {
    ...options,
    headers: { authorization: `Bearer ${env.RESEND_FORWARD_KEY}`, 'user-agent': 'getairunning-forward/1.0', 'content-type': 'application/json', ...options.headers },
  })
  // An answer that was cut off or isn't JSON counts as a failure, so the message is tried again.
  let data = {}, readable = true
  try { data = await res.json() } catch { readable = false }
  return { ok: res.ok && readable, status: res.status, data: data || {} }
}

// Builds the outgoing message. `missing` says why any attachments were left off. `plain` leaves out
// everything the sender controls except the subject and body, for when Resend refuses the usual form.
export function buildForward(env, mail, attachments, missing = '', plain = false) {
  const from = parseAddress(mail.headers?.from || mail.from)
  if (!from.address) from.address = parseAddress(mail.from).address
  const own = env.FORWARD_FROM.toLowerCase()
  const replyTo = [mail.reply_to].flat().slice(0, 50).map(v => parseAddress(v).address).filter(a => a && a.toLowerCase() !== own).slice(0, 10)
  if (!replyTo.length && from.address && from.address.toLowerCase() !== own) replyTo.push(from.address)

  // The copy comes from our own domain, so the mail app can't judge the original sender. This says it instead.
  // It comes before anything the sender wrote, so a long name or address list can't push it out of sight.
  const check = mail.authentication?.dmarc
  const lines = [`Forwarded from ${env.FORWARD_FROM}`]
  if (check === 'fail') lines.push('Warning: this message failed the check that it really came from the sender below.')
  else if (check !== 'pass') lines.push('Note: it could not be confirmed that this message really came from the sender below.')
  lines.push(
    `From: ${from.name ? `${from.name.slice(0, 100)} <${from.address || 'unknown address'}>` : from.address || oneLine(mail.from, 200) || 'unknown'}`,
    `To: ${[mail.to].flat().map(v => oneLine(v, 200)).filter(Boolean).slice(0, 20).join(', ')}`,
  )
  const cc = [mail.cc].flat().map(v => oneLine(v, 200)).filter(Boolean).slice(0, 20)
  if (cc.length) lines.push(`Cc: ${cc.join(', ')}`)
  if (missing) lines.push(missing)
  if (plain) lines.push(`Replying will not reach the sender. Write to them directly${replyTo.length ? `: ${replyTo.join(', ')}` : ''}.`)

  const out = {
    from: plain ? env.FORWARD_FROM : `"${(from.name || from.address || 'Unknown sender').slice(0, 60)} via getairunning.com" <${env.FORWARD_FROM}>`,
    to: [env.FORWARD_TO],
    // Marked in the subject too, because the sender's own styling could hide the note in the body.
    subject: (check === 'fail' ? '[Unverified sender] ' : '') + (oneLine(mail.subject, 900) || '(no subject)'),
    headers: { [LOOP]: '1' },
  }
  if (replyTo.length && !plain) out.reply_to = replyTo
  // Naming the original message lets a reply join the sender's own conversation.
  const earlier = Object.entries(mail.headers || {}).find(([k]) => k.toLowerCase() === 'references')?.[1]
  const references = (`${earlier || ''} ${mail.message_id || ''}`.match(/<[^<>\s]+>/g) || []).slice(-20)
  if (references.length && !plain) out.headers.References = [...new Set(references)].join(' ')

  if (mail.html) {
    const note = `<div style="font:13px/1.5 sans-serif;color:#444;background:#f3f3f3;padding:8px 12px;margin:0 0 16px">${lines.map(escape).join('<br>')}</div>`
    // The note goes first, not after <body>: a sender could put a false <body> inside a comment to hide it.
    const at = mail.html.match(/^\s*<!doctype[^>]*>/i)?.[0].length || 0
    out.html = mail.html.slice(0, at) + note + mail.html.slice(at)
  }
  if (mail.text || !mail.html) out.text = `${lines.join('\n')}\n\n${mail.text || '(This message had no text.)'}`
  if (attachments.length) out.attachments = attachments
  return out
}

async function send(env, id, message) {
  const res = await resend(env, '/emails', { method: 'POST', headers: { 'idempotency-key': id }, body: JSON.stringify(message) })
  // Attachment links change on every try, so a repeat of a message already sent is reported this way.
  if (res.status === 409 && res.data.name === 'invalid_idempotent_request') return { ok: true, status: 200, data: {} }
  return res
}

async function forward(env, id) {
  const got = await resend(env, `/emails/receiving/${id}?html_format=cid`)
  if (!got.ok) return { status: 502, words: `could not read the message (${got.status})` }
  const mail = got.data
  if (Object.keys(mail.headers || {}).some(k => k.toLowerCase() === LOOP.toLowerCase())) return { status: 200, words: 'already forwarded once' }

  // Resend accepts mail for an address on its suppression list, then drops it. Failing here keeps that visible.
  if ((await resend(env, `/suppressions/${encodeURIComponent(env.FORWARD_TO)}`)).ok) return { status: 502, words: 'the destination is on the Resend suppression list' }

  let attachments = [], missing = ''
  if (mail.attachments?.length) {
    const list = await resend(env, `/emails/receiving/${id}/attachments?limit=100`)
    if (!list.ok) return { status: 502, words: `could not read the attachments (${list.status})` }
    const files = list.data.data || []
    if (files.reduce((n, f) => n + (f.size || 0), 0) > MAX_ATTACHMENTS) missing = 'The attachments are too large to forward. Open this message in Resend to get them.'
    else {
      attachments = files.map(f => {
        const file = { path: f.download_url, filename: oneLine(f.filename, 200) || 'attachment' }
        if (f.content_type) file.content_type = f.content_type
        // An ID marks a file as a picture inside the message, so keep it only when the message shows it.
        const cid = (f.content_id || '').replace(/^<|>$/g, '')
        if (cid && cid.length < 128 && [cid, encodeURIComponent(cid)].some(c => mail.html?.includes(`cid:${c}`))) file.content_id = cid
        return file
      })
      if (files.length < mail.attachments.length) missing = 'Some attachments may be missing. Open this message in Resend to check.'
      if (list.data.has_more) missing = 'Only the first 100 attachments are included. Open this message in Resend to get the rest.'
    }
  }

  const refused = r => !r.ok && [400, 413, 422].includes(r.status)
  let sent = await send(env, `forward-${id}`, buildForward(env, mail, attachments, missing))
  // A refused attachment, such as a blocked file type, must not cost the whole message.
  if (refused(sent) && attachments.length) {
    console.error('forward refused with attachments', sent.status, sent.data.name)
    missing = 'The attachments could not be forwarded. Open this message in Resend to get them.'
    sent = await send(env, `forward-bare-${id}`, buildForward(env, mail, [], missing))
  }
  // Nor must an odd reply address or name. Sending the same thing again would never work.
  if (refused(sent)) {
    console.error('forward refused', sent.status, sent.data.name)
    sent = await send(env, `forward-plain-${id}`, buildForward(env, mail, [], missing, true))
  }
  return sent.ok ? { status: 200, words: 'forwarded' } : { status: 502, words: `could not send (${sent.status})` }
}

// Any answer other than 2xx makes Resend try again, for a little over a day.
export async function handleMailIn(request, env, ctx) {
  if (request.method !== 'POST') return reply(405, 'method')
  if (![env.FORWARD_INBOX, env.FORWARD_FROM, env.FORWARD_TO, env.RESEND_FORWARD_KEY, env.RESEND_WEBHOOK_SECRET].every(Boolean)) return reply(503, 'not configured')
  const body = await readUpTo(request, 1_000_000)
  if (body === null) return reply(413, 'too long')
  let genuine
  try { genuine = await signedByResend(request.headers, body, env.RESEND_WEBHOOK_SECRET) } catch {
    console.error('RESEND_WEBHOOK_SECRET is not a valid signing secret')
    return reply(503, 'not configured')
  }
  if (!genuine) return reply(401, 'bad signature')

  let event
  try { event = JSON.parse(body) } catch { return reply(400, 'bad json') }
  const data = event?.data || {}
  if (event?.type !== 'inbox.email.received' || data.inbox_id !== env.FORWARD_INBOX) return reply(200, 'ignored')
  if (data.thread?.folder === 'spam') return reply(200, 'spam, left in Resend')
  if (!/^[0-9a-f-]{36}$/i.test(data.email_id || '')) return reply(400, 'bad email id')

  // Large attachments can outlast Resend's wait. waitUntil lets the work finish anyway.
  const work = forward(env, data.email_id).catch(e => ({ status: 502, words: `failed: ${e.message}` }))
  ctx?.waitUntil?.(work)
  const { status, words } = await work
  if (status !== 200) console.error('mail forward', data.email_id, words)
  return reply(status, words)
}
