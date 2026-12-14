// Admin review page for the RITA team. Email + password login (PBKDF2), HttpOnly session cookie scoped to /admin.
// New admins are invited by an existing admin; the invite link lets them choose their own password.
import page from './admin.html';
import { handleContent } from './content.js';
import { stats } from './analytics.js';
import { json, nowIso, sha256, randomToken, hashPassword, safeEqual, ipHash } from './util.js';

const COOKIE = 'rita_admin';
const SESSION_DAYS = 14;
const INVITE_DAYS = 7;
const STATUSES = ['new', 'subscribed', 'unsubscribed', 'submitted', 'under_review', 'accepted', 'accepted_poster', 'declined', 'withdrawn', 'done', 'spam'];

const secHeaders = {
  'x-frame-options': 'DENY', 'x-content-type-options': 'nosniff', 'referrer-policy': 'same-origin',
  'cache-control': 'no-store',
};

export async function handleAdmin(req, env, url) {
  const path = url.pathname.replace(/\/+$/, '') || '/admin';
  if (path === '/admin' && req.method === 'GET') {
    return new Response(page, { headers: { 'content-type': 'text/html; charset=utf-8', ...secHeaders,
      'content-security-policy': "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; frame-ancestors 'none'" } });
  }
  if (!path.startsWith('/admin/api/')) return json({ error: 'Not found' }, 404, secHeaders);
  const route = path.slice('/admin/api/'.length);

  // Mutating calls must be same-origin JSON (blocks cross-site form posts).
  if (req.method !== 'GET') {
    const origin = req.headers.get('origin');
    if (origin && origin !== url.origin) return json({ error: 'Bad origin' }, 403, secHeaders);
    if (!(req.headers.get('content-type') || '').includes('application/json') && req.method !== 'DELETE') return json({ error: 'JSON only' }, 415, secHeaders);
  }

  if (route === 'login' && req.method === 'POST') return login(req, env);
  if (route === 'setup' && req.method === 'POST') return setup(req, env);
  if (route === 'invite-info' && req.method === 'GET') return inviteInfo(env, url);

  const me = await currentAdmin(req, env);
  if (!me) return json({ error: 'Signed out' }, 401, secHeaders);

  if (route === 'logout' && req.method === 'POST') return logout(req, env);
  if (route === 'me') return json({ email: me.email, name: me.name, person: me.person || null }, 200, secHeaders);
  if (route === 'account' && req.method === 'POST') return updateAccount(req, env, me);
  if (route === 'counts') return counts(env);
  if (route === 'stats') return stats(env, url);
  if (route.startsWith('content/')) {
    try { return await handleContent(req, env, route, me); }
    catch (err) { console.error(err); return json({ error: err.message || 'Server error' }, err.status || 500, secHeaders); }
  }
  if (route === 'entries' && req.method === 'GET') return listEntries(env, url);
  if (route === 'export.csv') return exportCsv(env, url);
  if (route === 'admins' && req.method === 'GET') return listAdmins(env);
  if (route === 'admins' && req.method === 'POST') return invite(req, env, url);
  let m;
  if ((m = route.match(/^admins\/(.+)$/)) && req.method === 'DELETE') return removeAdmin(env, decodeURIComponent(m[1]), me);
  if ((m = route.match(/^entries\/([\w-]+)$/))) {
    if (req.method === 'GET') return getEntry(env, m[1]);
    if (req.method === 'PATCH') return patchEntry(req, env, m[1]);
    if (req.method === 'DELETE') return deleteEntry(env, m[1]);
  }
  if ((m = route.match(/^files\/([\w-]+)\/(\d+)$/))) return download(env, m[1], Number(m[2]));
  return json({ error: 'Not found' }, 404, secHeaders);
}

function cookieOf(req) {
  const c = req.headers.get('cookie') || '';
  const m = c.match(new RegExp(`(?:^|;\\s*)${COOKIE}=([^;]+)`));
  return m ? m[1] : null;
}

async function currentAdmin(req, env) {
  const token = cookieOf(req);
  if (!token) return null;
  const s = await env.DB.prepare("SELECT s.email, a.name, a.person FROM sessions s JOIN admins a ON a.email = s.email WHERE s.token_hash = ? AND s.expires > datetime('now')")
    .bind(await sha256(token)).first();
  return s || null;
}

async function startSession(env, email) {
  const token = randomToken(32);
  await env.DB.prepare(`INSERT INTO sessions (token_hash, email, expires) VALUES (?, ?, datetime('now', '+${SESSION_DAYS} days'))`)
    .bind(await sha256(token), email).run();
  await env.DB.prepare("DELETE FROM sessions WHERE expires < datetime('now')").run();
  return `${COOKIE}=${token}; Path=/admin; HttpOnly; Secure; SameSite=Strict; Max-Age=${SESSION_DAYS * 86400}`;
}

async function login(req, env) {
  const ip = await ipHash(req, env);
  const tries = await env.DB.prepare("SELECT COUNT(*) n FROM login_attempts WHERE ip_hash = ? AND at > datetime('now', '-15 minutes')").bind(ip).first();
  if (tries && tries.n >= 10) return json({ error: 'Too many attempts. Wait 15 minutes.' }, 429, secHeaders);
  const { email = '', password = '' } = await req.json();
  const a = await env.DB.prepare('SELECT * FROM admins WHERE email = ?').bind(String(email).trim().toLowerCase()).first();
  const ok = a && a.pw_hash && safeEqual((await hashPassword(String(password), a.pw_salt)).hash, a.pw_hash);
  if (!ok) {
    await env.DB.prepare('INSERT INTO login_attempts (ip_hash, at) VALUES (?, ?)').bind(ip, nowIso()).run();
    return json({ error: 'Wrong email or password' }, 401, secHeaders);
  }
  return json({ ok: true, name: a.name }, 200, { ...secHeaders, 'set-cookie': await startSession(env, a.email) });
}

async function logout(req, env) {
  const token = cookieOf(req);
  if (token) await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(await sha256(token)).run();
  return json({ ok: true }, 200, { ...secHeaders, 'set-cookie': `${COOKIE}=; Path=/admin; HttpOnly; Secure; SameSite=Strict; Max-Age=0` });
}

async function inviteRow(env, token) {
  if (!token) return null;
  return env.DB.prepare("SELECT * FROM admins WHERE invite_hash = ? AND invite_expires > datetime('now')").bind(await sha256(token)).first();
}

async function inviteInfo(env, url) {
  const a = await inviteRow(env, url.searchParams.get('token'));
  return a ? json({ email: a.email, name: a.name }, 200, secHeaders) : json({ error: 'This link has expired or was already used.' }, 404, secHeaders);
}

async function setup(req, env) {
  const { token = '', password = '', name = '' } = await req.json();
  const a = await inviteRow(env, token);
  if (!a) return json({ error: 'This link has expired or was already used.' }, 404, secHeaders);
  if (String(password).length < 10) return json({ error: 'Use at least 10 characters.' }, 400, secHeaders);
  const { hash, salt } = await hashPassword(String(password));
  await env.DB.prepare('UPDATE admins SET pw_hash = ?, pw_salt = ?, name = COALESCE(NULLIF(?, \'\'), name), invite_hash = NULL, invite_expires = NULL WHERE email = ?')
    .bind(hash, salt, String(name).trim(), a.email).run();
  await env.DB.prepare('DELETE FROM sessions WHERE email = ?').bind(a.email).run();
  return json({ ok: true }, 200, { ...secHeaders, 'set-cookie': await startSession(env, a.email) });
}

async function listAdmins(env) {
  const { results } = await env.DB.prepare("SELECT email, name, person, created_at, pw_hash IS NOT NULL AS active, invite_expires FROM admins ORDER BY created_at").all();
  return json(results, 200, secHeaders);
}

async function invite(req, env, url) {
  const { email = '', name = '' } = await req.json();
  const e = String(email).trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(e)) return json({ error: 'Enter a valid email' }, 400, secHeaders);
  const token = randomToken(24);
  await env.DB.prepare(`INSERT INTO admins (email, name, invite_hash, invite_expires, created_at) VALUES (?, ?, ?, datetime('now', '+${INVITE_DAYS} days'), ?)
      ON CONFLICT(email) DO UPDATE SET invite_hash = excluded.invite_hash, invite_expires = excluded.invite_expires, name = COALESCE(NULLIF(excluded.name, ''), admins.name)`)
    .bind(e, String(name).trim(), await sha256(token), nowIso()).run();
  return json({ ok: true, link: `${url.origin}/admin#setup=${token}`, expiresInDays: INVITE_DAYS }, 200, secHeaders);
}

async function removeAdmin(env, email, me) {
  if (email === me.email) return json({ error: 'You cannot remove yourself.' }, 400, secHeaders);
  await env.DB.prepare('DELETE FROM sessions WHERE email = ?').bind(email).run();
  await env.DB.prepare('DELETE FROM admins WHERE email = ?').bind(email).run();
  return json({ ok: true }, 200, secHeaders);
}

async function counts(env) {
  const { results } = await env.DB.prepare("SELECT form, COUNT(*) total, SUM(CASE WHEN status IN ('new','submitted') THEN 1 ELSE 0 END) open FROM entries WHERE status != 'spam' GROUP BY form").all();
  return json(results, 200, secHeaders);
}

function filters(url) {
  const where = [];
  const args = [];
  const form = url.searchParams.get('form');
  const status = url.searchParams.get('status');
  const q = url.searchParams.get('q');
  if (form) { where.push('form = ?'); args.push(form); }
  if (status) { where.push('status = ?'); args.push(status); } else where.push("status != 'spam'");
  if (q) { where.push('(email LIKE ? OR name LIKE ? OR title LIKE ? OR id LIKE ? OR data LIKE ?)'); const l = `%${q}%`; args.push(l, l, l, l, l); }
  return { sql: where.length ? `WHERE ${where.join(' AND ')}` : '', args };
}

async function listEntries(env, url) {
  const { sql, args } = filters(url);
  const { results } = await env.DB.prepare(`SELECT id, form, created_at, updated_at, status, email, name, title, files FROM entries ${sql} ORDER BY created_at DESC LIMIT 500`).bind(...args).all();
  return json(results.map((r) => ({ ...r, files: JSON.parse(r.files).length })), 200, secHeaders);
}

async function getEntry(env, id) {
  const r = await env.DB.prepare('SELECT * FROM entries WHERE id = ?').bind(id).first();
  if (!r) return json({ error: 'Not found' }, 404, secHeaders);
  delete r.edit_key_hash; delete r.ip_hash;
  return json({ ...r, data: JSON.parse(r.data), files: JSON.parse(r.files).map((f) => ({ name: f.name, size: f.size, field: f.field })) }, 200, secHeaders);
}

async function patchEntry(req, env, id) {
  const body = await req.json();
  const sets = [];
  const args = [];
  if (body.status !== undefined) { if (!STATUSES.includes(body.status)) return json({ error: 'Unknown status' }, 400, secHeaders); sets.push('status = ?'); args.push(body.status); }
  if (body.note !== undefined) { sets.push('note = ?'); args.push(String(body.note).slice(0, 5000)); }
  if (body.public_note !== undefined) { sets.push('public_note = ?'); args.push(String(body.public_note).slice(0, 5000)); }
  if (!sets.length) return json({ error: 'Nothing to change' }, 400, secHeaders);
  sets.push('updated_at = ?'); args.push(nowIso());
  await env.DB.prepare(`UPDATE entries SET ${sets.join(', ')} WHERE id = ?`).bind(...args, id).run();
  return getEntry(env, id);
}

async function deleteEntry(env, id) {
  const r = await env.DB.prepare('SELECT files FROM entries WHERE id = ?').bind(id).first();
  if (r) for (const f of JSON.parse(r.files)) await env.FILES.delete(f.key);
  await env.DB.prepare('DELETE FROM entries WHERE id = ?').bind(id).run();
  return json({ ok: true }, 200, secHeaders);
}

async function download(env, id, idx) {
  const r = await env.DB.prepare('SELECT files FROM entries WHERE id = ?').bind(id).first();
  const f = r && JSON.parse(r.files)[idx];
  if (!f) return json({ error: 'Not found' }, 404, secHeaders);
  const obj = await env.FILES.get(f.key);
  if (!obj) return json({ error: 'File missing' }, 404, secHeaders);
  return new Response(obj.body, { headers: { ...secHeaders, 'content-type': f.type || 'application/octet-stream',
    'content-disposition': `attachment; filename="${f.name.replace(/["\\\r\n]/g, '_')}"` } });
}

const csvCell = (v) => {
  let s = v == null ? '' : Array.isArray(v) ? v.join('; ') : typeof v === 'object' ? JSON.stringify(v) : String(v);
  if (/^[=+\-@\t\r]/.test(s)) s = `'${s}`; // stop spreadsheet formula injection
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

async function exportCsv(env, url) {
  const { sql, args } = filters(url);
  const { results } = await env.DB.prepare(`SELECT * FROM entries ${sql} ORDER BY created_at`).bind(...args).all();
  const rows = results.map((r) => ({ id: r.id, form: r.form, created_at: r.created_at, status: r.status, email: r.email, name: r.name, title: r.title,
    ...JSON.parse(r.data), files: JSON.parse(r.files).map((f) => f.name).join('; '), note: r.note, decision_note: r.public_note }));
  const cols = [...new Set(rows.flatMap((r) => Object.keys(r)))];
  const csv = '﻿' + [cols.join(','), ...rows.map((r) => cols.map((c) => csvCell(r[c])).join(','))].join('\r\n');
  const name = `rita-${url.searchParams.get('form') || 'all'}-${new Date().toISOString().slice(0, 10)}.csv`;
  return new Response(csv, { headers: { ...secHeaders, 'content-type': 'text/csv; charset=utf-8', 'content-disposition': `attachment; filename="${name}"` } });
}

// My account: display name, password, and which person page on the website is theirs.
async function updateAccount(req, env, me) {
  const { name, person, currentPassword, newPassword } = await req.json();
  if (typeof name === 'string') {
    if (!name.trim()) return json({ error: 'Enter your name.' }, 400, secHeaders);
    await env.DB.prepare('UPDATE admins SET name = ? WHERE email = ?').bind(name.trim().slice(0, 120), me.email).run();
  }
  if (person !== undefined) {
    if (person !== null && !/^[a-z0-9][a-z0-9-]{0,120}$/.test(person)) return json({ error: 'Unknown person.' }, 400, secHeaders);
    if (person) {
      const taken = await env.DB.prepare('SELECT email FROM admins WHERE person = ? AND email != ?').bind(person, me.email).first();
      if (taken) return json({ error: 'That page is already linked to another admin.' }, 409, secHeaders);
    }
    await env.DB.prepare('UPDATE admins SET person = ? WHERE email = ?').bind(person, me.email).run();
  }
  if (newPassword !== undefined) {
    const a = await env.DB.prepare('SELECT pw_hash, pw_salt FROM admins WHERE email = ?').bind(me.email).first();
    if (!safeEqual((await hashPassword(String(currentPassword || ''), a.pw_salt)).hash, a.pw_hash)) return json({ error: 'Your current password is not right.' }, 400, secHeaders);
    if (String(newPassword).length < 10) return json({ error: 'Use at least 10 characters.' }, 400, secHeaders);
    const { hash, salt } = await hashPassword(String(newPassword));
    await env.DB.prepare('UPDATE admins SET pw_hash = ?, pw_salt = ? WHERE email = ?').bind(hash, salt, me.email).run();
  }
  return json({ ok: true }, 200, secHeaders);
}
