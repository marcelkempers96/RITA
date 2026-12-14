// RITA backend (Cloudflare Worker). Everything the website sends lands here:
//   POST /v1/forms/:form              contact, newsletter, event, interest, fellowship, abstract, submission
//   GET  /v1/entries/:id?key=…        an author reads their own abstract / submission (status, decision note)
//   PUT  /v1/entries/:id?key=…        an author edits their abstract (until the deadline) or submission (while unreviewed)
//   /admin …                          password-protected review page for the RITA team (see admin.js)
// Storage: D1 (entries, admins, sessions) and R2 (uploaded files). No accounts for the public.
import { handleAdmin } from './admin.js';
import { recordHit, pruneStats } from './analytics.js';
import { json, nowIso, sha256, randomToken, newId, ipHash, cors, safeEqual } from './util.js';

const FORMS = {
  contact: { prefix: 'MSG', required: ['name', 'email', 'message'] },
  newsletter: { prefix: 'NEWS', required: ['email'] },
  event: { prefix: 'EVT', required: ['email'] },
  interest: { prefix: 'INT', required: ['name', 'email'] },
  fellowship: { prefix: 'FEL', required: ['name', 'email'] },
  abstract: { prefix: 'ABS', required: ['email', 'title', 'abstract'], editable: true },
  submission: { prefix: 'SUB', required: ['email', 'title'], editable: true },
};
const MAX_FILE = 20 * 1024 * 1024; // 20 MB per file
const MAX_FILES = 3;
const MAX_TEXT = 60000; // characters per field
const FILE_TYPES = /\.(pdf|docx?|odt|rtf|jpe?g|png|webp)$/i;
const PER_HOUR = 20; // entries per visitor per hour

export default {
  async scheduled(event, env, ctx) { ctx.waitUntil(pruneStats(env)); },
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.hostname.startsWith('www.')) {
      url.hostname = url.hostname.slice(4);
      return Response.redirect(url.toString(), 301);
    }
    try {
      if (url.pathname === '/admin' || url.pathname.startsWith('/admin/')) return await handleAdmin(req, env, url);
      if (url.pathname.startsWith('/v1/')) {
        const c = cors(req, env);
        if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: c });
        const res = await handleApi(req, env, url);
        for (const [k, v] of Object.entries(c)) res.headers.set(k, v);
        return res;
      }
      // Everything else is the static website (dist/), served by Cloudflare's asset layer.
      if (env.ASSETS) return env.ASSETS.fetch(req);
      return json({ error: 'Not found' }, 404);
    } catch (err) {
      console.error(err);
      return json({ error: 'Server error' }, 500);
    }
  },
};

async function handleApi(req, env, url) {
  const parts = url.pathname.split('/').filter(Boolean); // ['v1', 'forms', name]
  if (parts[1] === 'forms' && parts[2] && req.method === 'POST') return submitForm(req, env, parts[2]);
  if (parts[1] === 'entries' && parts[2]) {
    if (req.method === 'GET') return readOwn(req, env, parts[2], url);
    if (req.method === 'PUT') return editOwn(req, env, parts[2], url);
  }
  if (parts[1] === 'health') return json({ ok: true });
  if (parts[1] === 'hit' && req.method === 'POST') return recordHit(req, env);
  return json({ error: 'Not found' }, 404);
}

/** Reads a form POST (multipart or urlencoded) into { fields, files }. Repeated names become arrays. */
async function readBody(req) {
  const type = req.headers.get('content-type') || '';
  const fields = {};
  const files = [];
  if (type.includes('application/json')) {
    Object.assign(fields, await req.json());
    return { fields, files };
  }
  const fd = await req.formData();
  for (const [k, v] of fd.entries()) {
    if (typeof v === 'object' && v && 'arrayBuffer' in v) {
      if (v.size > 0) files.push({ field: k, file: v });
      continue;
    }
    const val = String(v).slice(0, MAX_TEXT);
    if (k in fields) fields[k] = [].concat(fields[k], val);
    else fields[k] = val;
  }
  // The article form sends its structured data as one JSON field.
  if (typeof fields.submission === 'string') {
    try { Object.assign(fields, JSON.parse(fields.submission)); delete fields.submission; } catch { /* keep raw */ }
  }
  return { fields, files };
}

const str = (v) => (Array.isArray(v) ? v.join(', ') : v == null ? '' : typeof v === 'object' ? JSON.stringify(v) : String(v)).trim();
const validEmail = (e) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(e);

function checkFiles(files) {
  if (files.length > MAX_FILES) return `At most ${MAX_FILES} files`;
  for (const { file } of files) {
    if (file.size > MAX_FILE) return `${file.name} is larger than 20 MB`;
    if (!FILE_TYPES.test(file.name)) return `${file.name}: only PDF, Word or image files`;
  }
  return null;
}

async function storeFiles(env, id, files) {
  const out = [];
  for (const { field, file } of files) {
    const safe = file.name.replace(/[^\w.-]+/g, '_').slice(-120);
    const key = `${id}/${Date.now().toString(36)}-${field}-${safe}`;
    await env.FILES.put(key, file.stream(), { httpMetadata: { contentType: file.type || 'application/octet-stream' } });
    out.push({ field, name: file.name, key, size: file.size, type: file.type });
  }
  return out;
}

function summary(form, f) {
  const name = str(f.name) || [str(f.firstName), str(f.lastName)].filter(Boolean).join(' ') || str(f.presenting_author) || str(f.author);
  const title = str(f.title) || str(f.subject) || str(f.event) || str(f.type) || '';
  return { name: name.slice(0, 200), title: title.slice(0, 300) };
}

async function submitForm(req, env, form) {
  const spec = FORMS[form];
  if (!spec) return json({ error: 'Unknown form' }, 404);
  const { fields, files } = await readBody(req);
  // Honeypot: real people never fill the hidden "website" field. Pretend success for bots.
  if (str(fields.website)) return json({ ok: true, id: 'OK' });
  delete fields.website;

  const email = str(fields.email).toLowerCase();
  for (const k of spec.required) if (!str(fields[k])) return json({ error: `Missing ${k}` }, 400);
  if (!validEmail(email)) return json({ error: 'Enter a valid email address' }, 400);
  const fileErr = checkFiles(files);
  if (fileErr) return json({ error: fileErr }, 400);

  const ip = await ipHash(req, env);
  const recent = await env.DB.prepare("SELECT COUNT(*) n FROM entries WHERE ip_hash = ? AND created_at > datetime('now', '-1 hour')")
    .bind(ip).first();
  if (recent && recent.n >= PER_HOUR) return json({ error: 'Too many submissions. Try again in an hour.' }, 429);

  const now = nowIso();
  const { name, title } = summary(form, fields);

  // Newsletter: one row per address; signing up again updates the choices.
  if (form === 'newsletter') {
    const existing = await env.DB.prepare("SELECT id FROM entries WHERE form = 'newsletter' AND email = ?").bind(email).first();
    if (existing) {
      await env.DB.prepare("UPDATE entries SET data = ?, updated_at = ?, status = 'subscribed', name = COALESCE(NULLIF(?, ''), name) WHERE id = ?")
        .bind(JSON.stringify(fields), now, name, existing.id).run();
      return json({ ok: true, id: existing.id, again: true });
    }
  }

  const id = newId(spec.prefix);
  const stored = await storeFiles(env, id, files);
  let key = null;
  let keyHash = null;
  if (spec.editable) { key = randomToken(24); keyHash = await sha256(key); }
  const status = form === 'newsletter' ? 'subscribed' : form === 'abstract' || form === 'submission' ? 'submitted' : 'new';
  await env.DB.prepare(`INSERT INTO entries (id, form, created_at, updated_at, status, email, name, title, data, files, edit_key_hash, ip_hash)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`)
    .bind(id, form, now, now, status, email, name, title, JSON.stringify(fields), JSON.stringify(stored), keyHash, ip).run();
  return json({ ok: true, id, key, status, created_at: now }, 201);
}

async function ownEntry(env, id, url) {
  const key = url.searchParams.get('key') || '';
  if (!key) return null;
  const row = await env.DB.prepare('SELECT * FROM entries WHERE id = ?').bind(id).first();
  if (!row || !row.edit_key_hash || !safeEqual(row.edit_key_hash, await sha256(key))) return null;
  return row;
}

function publicView(row) {
  return {
    id: row.id, form: row.form, status: row.status, created_at: row.created_at, updated_at: row.updated_at,
    title: row.title, data: JSON.parse(row.data), files: JSON.parse(row.files).map((f) => ({ field: f.field, name: f.name, size: f.size })),
    decision_note: row.public_note || null,
  };
}

async function readOwn(req, env, id, url) {
  const row = await ownEntry(env, id, url);
  if (!row) return json({ error: 'Not found' }, 404);
  return json(publicView(row));
}

async function editOwn(req, env, id, url) {
  const row = await ownEntry(env, id, url);
  if (!row) return json({ error: 'Not found' }, 404);
  if (row.status !== 'submitted') return json({ error: 'This entry is already being reviewed and can no longer be edited.' }, 409);
  if (row.form === 'abstract' && Date.now() > Date.parse(env.ABSTRACT_DEADLINE)) return json({ error: 'The call has closed.' }, 409);
  const { fields, files } = await readBody(req);
  delete fields.website;
  const spec = FORMS[row.form];
  for (const k of spec.required) if (!str(fields[k])) return json({ error: `Missing ${k}` }, 400);
  const fileErr = checkFiles(files);
  if (fileErr) return json({ error: fileErr }, 400);
  let stored = JSON.parse(row.files);
  if (files.length) {
    const replaced = new Set(files.map((f) => f.field));
    for (const f of stored.filter((s) => replaced.has(s.field))) await env.FILES.delete(f.key);
    stored = stored.filter((s) => !replaced.has(s.field)).concat(await storeFiles(env, row.id, files));
  }
  const { name, title } = summary(row.form, fields);
  const now = nowIso();
  await env.DB.prepare('UPDATE entries SET data = ?, files = ?, name = ?, title = ?, email = ?, updated_at = ? WHERE id = ?')
    .bind(JSON.stringify(fields), JSON.stringify(stored), name, title, str(fields.email).toLowerCase() || row.email, now, row.id).run();
  return json({ ok: true, id: row.id, status: row.status, updated_at: now });
}
