// Website editing for admins. Content lives as JSON files in the GitHub repo (src/content/<collection>/<slug>.json).
// Saving commits to the repo through the GitHub API; Cloudflare Workers Builds then rebuilds and deploys the site.
// Needs the Worker secret GITHUB_TOKEN (fine-grained token, this repo only, Contents: read and write).
import { json } from './util.js';
import { COLLECTIONS, validate, publicSchema } from './content-schema.js';

const sec = { 'x-content-type-options': 'nosniff', 'cache-control': 'no-store' };
const SLUG = /^[a-z0-9][a-z0-9-]{0,120}$/;
const MAX_IMAGE = 8 * 1024 * 1024;
const IMAGE_EXT = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp' };

export async function handleContent(req, env, route, me) {
  if (!env.GITHUB_TOKEN) return json({ error: 'Website editing is not switched on yet (the GitHub token is missing). Ask Marcel.' }, 503, sec);
  let m;
  if (route === 'content/schema') return json(publicSchema(), 200, sec);
  if (route === 'content/status') return status(env);
  if (route === 'content/upload' && req.method === 'POST') return upload(req, env, me);
  if ((m = route.match(/^content\/(\w+)$/)) && COLLECTIONS[m[1]]) {
    if (req.method === 'GET') return list(env, m[1]);
    if (req.method === 'POST') return create(req, env, m[1], me);
  }
  if ((m = route.match(/^content\/(\w+)\/([a-z0-9-]+)$/)) && COLLECTIONS[m[1]] && SLUG.test(m[2])) {
    if (req.method === 'GET') return getOne(env, m[1], m[2]);
    if (req.method === 'PUT') return save(req, env, m[1], m[2], me);
    if (req.method === 'DELETE') return remove(req, env, m[1], m[2], me);
  }
  return json({ error: 'Not found' }, 404, sec);
}

// --- GitHub helpers -------------------------------------------------------------------------------------------
async function gh(env, path, opts = {}) {
  const res = await fetch(`${env.GITHUB_API || 'https://api.github.com'}/repos/${env.GITHUB_REPO}/${path}`, {
    ...opts,
    headers: { authorization: `Bearer ${env.GITHUB_TOKEN}`, accept: 'application/vnd.github+json', 'user-agent': 'rita-admin', 'x-github-api-version': '2022-11-28', ...(opts.body ? { 'content-type': 'application/json' } : {}) },
  });
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const err = new Error(res.status === 409 || (res.status === 422 && /sha/i.test(data?.message || ''))
      ? 'Someone else changed this item in the meantime. Reload it and make your change again.'
      : res.status === 401 || res.status === 403 ? 'The GitHub token was refused. Ask Marcel to check it.' : `GitHub error: ${data?.message || res.status}`);
    err.status = res.status === 404 ? 404 : res.status === 409 || res.status === 422 ? 409 : 502;
    throw err;
  }
  return data;
}
const filePath = (col, slug) => `src/content/${col}/${slug}.json`;
const toB64 = (bytes) => { let s = ''; for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000)); return btoa(s); };
const fromB64 = (b64) => Uint8Array.from(atob(b64.replace(/\s/g, '')), (c) => c.charCodeAt(0));
const encodeJson = (data) => toB64(new TextEncoder().encode(JSON.stringify(data, null, 2) + '\n'));

async function readFile(env, col, slug) {
  const f = await gh(env, `contents/${filePath(col, slug)}?ref=${encodeURIComponent(env.GITHUB_BRANCH)}`);
  return { data: JSON.parse(new TextDecoder().decode(fromB64(f.content))), sha: f.sha };
}
async function peopleIds(env) {
  const files = await gh(env, `contents/src/content/people?ref=${encodeURIComponent(env.GITHUB_BRANCH)}`);
  return files.filter((f) => f.name.endsWith('.json')).map((f) => f.name.slice(0, -5));
}
// Titles and dates come from the last build (dist/admin/content-index.json), so the list needs one GitHub call.
async function builtIndex(env) {
  try {
    const res = await env.ASSETS.fetch(new Request('https://assets.local/admin/content-index.json'));
    return res.ok ? await res.json() : null;
  } catch { return null; }
}
const commitMsg = (verb, col, slug, me) => `Website edit: ${verb} ${col}/${slug} (${me.name || 'admin'})`;

function clean(col, data) {
  // Keep title in step with name for collections that show a name.
  if (['people', 'partners'].includes(col) && typeof data.name === 'string' && data.name.trim()) data.title = data.name.trim();
  for (const [k, v] of Object.entries(data)) if (v === '' || v === undefined) delete data[k];
  return data;
}
function fail(errors) { return json({ error: errors.join(' '), errors }, 400, sec); }

// --- Routes ---------------------------------------------------------------------------------------------------
async function list(env, col) {
  const [files, index] = await Promise.all([
    gh(env, `contents/src/content/${col}?ref=${encodeURIComponent(env.GITHUB_BRANCH)}`).catch((e) => { if (e.status === 404) return []; throw e; }),
    builtIndex(env),
  ]);
  const built = index?.collections?.[col] || {};
  const items = files.filter((f) => f.name.endsWith('.json')).map((f) => {
    const slug = f.name.slice(0, -5);
    return { slug, ...(built[slug] || { title: slug, pending: true }), changed: built[slug] ? built[slug].sha !== f.sha : true };
  });
  return json({ items, people: index?.people || [] }, 200, sec);
}

async function getOne(env, col, slug) {
  return json(await readFile(env, col, slug), 200, sec);
}

async function save(req, env, col, slug, me) {
  const { data, sha } = await req.json().catch(() => ({}));
  if (!sha) return json({ error: 'Missing version. Reload the item.' }, 400, sec);
  const clean_ = clean(col, data || {});
  const errors = validate(col, clean_, await peopleIds(env));
  if (errors.length) return fail(errors);
  const r = await gh(env, `contents/${filePath(col, slug)}`, { method: 'PUT', body: JSON.stringify({ message: commitMsg('update', col, slug, me), content: encodeJson(clean_), sha, branch: env.GITHUB_BRANCH }) });
  return json({ ok: true, sha: r.content.sha, commit: r.commit.sha }, 200, sec);
}

async function create(req, env, col, me) {
  if (COLLECTIONS[col].noCreate) return json({ error: 'New items cannot be added here.' }, 400, sec);
  const { data, slug } = await req.json().catch(() => ({}));
  if (!SLUG.test(slug || '')) return json({ error: 'Choose a web address with only lowercase letters, numbers and dashes.' }, 400, sec);
  const clean_ = clean(col, data || {});
  const errors = validate(col, clean_, await peopleIds(env));
  if (errors.length) return fail(errors);
  try {
    const r = await gh(env, `contents/${filePath(col, slug)}`, { method: 'PUT', body: JSON.stringify({ message: commitMsg('add', col, slug, me), content: encodeJson(clean_), branch: env.GITHUB_BRANCH }) });
    return json({ ok: true, slug, sha: r.content.sha, commit: r.commit.sha }, 201, sec);
  } catch (e) {
    if (e.status === 409) return json({ error: 'An item with this web address already exists. Choose another.' }, 409, sec);
    throw e;
  }
}

async function remove(req, env, col, slug, me) {
  if (COLLECTIONS[col].noDelete) return json({ error: 'This item cannot be deleted.' }, 400, sec);
  const sha = new URL(req.url).searchParams.get('sha');
  if (!sha) return json({ error: 'Missing version. Reload the item.' }, 400, sec);
  if (col === 'people') {
    // Deleting someone who is still named as an author, speaker or team member would break the site build.
    const usedBy = (await builtIndex(env))?.peopleUsedBy?.[slug] || [];
    if (usedBy.length) return json({ error: `This person is still linked from ${usedBy.length} item(s), e.g. ${usedBy.slice(0, 3).join(', ')}. Remove them there first, or set them to Draft instead.` }, 409, sec);
  }
  const r = await gh(env, `contents/${filePath(col, slug)}`, { method: 'DELETE', body: JSON.stringify({ message: commitMsg('delete', col, slug, me), sha, branch: env.GITHUB_BRANCH }) });
  return json({ ok: true, commit: r.commit.sha }, 200, sec);
}

async function upload(req, env, me) {
  const { name, type, data, folder } = await req.json().catch(() => ({}));
  const ext = IMAGE_EXT[type];
  if (!ext) return json({ error: 'Use a JPG, PNG or WebP image.' }, 400, sec);
  const bytes = fromB64(data || '');
  if (!bytes.length || bytes.length > MAX_IMAGE) return json({ error: 'The image must be smaller than 8 MB.' }, 400, sec);
  const dir = SLUG.test(folder || '') ? folder : 'misc';
  const base = String(name || 'image').toLowerCase().replace(/\.[a-z0-9]+$/, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 50) || 'image';
  const file = `${base}-${crypto.randomUUID().slice(0, 6)}.${ext}`;
  await gh(env, `contents/public/uploads/${dir}/${file}`, { method: 'PUT', body: JSON.stringify({ message: `Website edit: upload image ${dir}/${file} (${me.name || 'admin'})`, content: toB64(bytes), branch: env.GITHUB_BRANCH }) });
  return json({ ok: true, path: `/uploads/${dir}/${file}` }, 201, sec);
}

// Is the live site up to date with the latest saved change?
async function status(env) {
  const [head, index] = await Promise.all([gh(env, `commits/${encodeURIComponent(env.GITHUB_BRANCH)}`), builtIndex(env)]);
  const built = index?.commit || null;
  const latestAt = head.commit?.committer?.date;
  if (built && head.sha.startsWith(built.slice(0, 7))) return json({ state: 'live' }, 200, sec);
  const ageMin = latestAt ? (Date.now() - Date.parse(latestAt)) / 60000 : 0;
  return json({ state: ageMin > 12 ? 'stuck' : 'publishing', latestAt, message: head.commit?.message?.split('\n')[0] }, 200, sec);
}
