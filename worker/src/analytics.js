// Cookie-free page statistics for the admin dashboard.
// The site sends one small beacon per page view (POST /v1/hit). Stored per day: views per page, traffic sources,
// and a count of distinct visitors (a daily salted hash of IP + browser; the salt includes the date, so the same
// person cannot be followed from one day to the next). No cookies, no IP addresses, no personal data.
import { json, sha256 } from './util.js';
import { COLLECTIONS } from './content-schema.js';

const BOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|headless|lighthouse|pingdom|uptime|python|curl|wget/i;
const SEARCH = { google: 'Google', bing: 'Bing', duckduckgo: 'DuckDuckGo', yahoo: 'Yahoo', ecosia: 'Ecosia', baidu: 'Baidu', yandex: 'Yandex', 'search.brave': 'Brave Search' };
const SOCIAL = { linkedin: 'LinkedIn', 'lnkd.in': 'LinkedIn', 't.co': 'X / Twitter', 'twitter.com': 'X / Twitter', 'x.com': 'X / Twitter', facebook: 'Facebook', 'fb.me': 'Facebook', whatsapp: 'WhatsApp', instagram: 'Instagram', reddit: 'Reddit', bsky: 'Bluesky', mail: 'Email', outlook: 'Email' };

function sourceOf(ref, selfHost) {
  if (!ref) return 'Direct / unknown';
  let host;
  try { host = new URL(ref).hostname.replace(/^www\./, ''); } catch { return 'Direct / unknown'; }
  if (!host || host === selfHost || host.endsWith('ritafrica.org') || host.endsWith('translate.goog')) return null; // internal click
  for (const [k, v] of Object.entries(SEARCH)) if (host.includes(k)) return 'Search: ' + v;
  for (const [k, v] of Object.entries(SOCIAL)) if (host.includes(k)) return v;
  return host.slice(0, 80);
}

export async function recordHit(req, env) {
  const ok = new Response(null, { status: 204 });
  const ua = req.headers.get('user-agent') || '';
  if (BOT.test(ua) || !ua) return ok;
  let body;
  try { body = JSON.parse((await req.text()).slice(0, 2000)); } catch { return ok; }
  let path = String(body.p || '').split(/[?#]/)[0].slice(0, 200).toLowerCase();
  if (!path.startsWith('/') || path.startsWith('/admin') || path.startsWith('/v1')) return ok;
  if (path.length > 1) path = path.replace(/\/?$/, '/');
  const day = new Date().toISOString().slice(0, 10);
  const ip = req.headers.get('cf-connecting-ip') || '';
  const vhash = (await sha256(`${env.IP_SALT}|${day}|${ip}|${ua}`)).slice(0, 20);
  const country = (req.cf && req.cf.country) || '??';
  const source = sourceOf(body.r, new URL(req.url).hostname.replace(/^www\./, ''));
  const stmts = [env.DB.prepare('INSERT INTO page_views (day, path, views) VALUES (?, ?, 1) ON CONFLICT(day, path) DO UPDATE SET views = views + 1').bind(day, path)];
  if (source) stmts.push(env.DB.prepare('INSERT INTO sources (day, source, views) VALUES (?, ?, 1) ON CONFLICT(day, source) DO UPDATE SET views = views + 1').bind(day, source));
  const res = await env.DB.prepare('INSERT OR IGNORE INTO daily_visitors (day, vhash) VALUES (?, ?)').bind(day, vhash).run();
  if (res.meta.changes) stmts.push(env.DB.prepare('INSERT INTO countries (day, country, visitors) VALUES (?, ?, 1) ON CONFLICT(day, country) DO UPDATE SET visitors = visitors + 1').bind(day, country));
  await env.DB.batch(stmts);
  return ok;
}

// Daily clean-up: keep 2 years of statistics; drop visitor hashes after 2 days (only the daily count is needed).
export async function pruneStats(env) {
  await env.DB.batch([
    env.DB.prepare("DELETE FROM daily_visitors WHERE day < date('now', '-2 days')"),
    env.DB.prepare("DELETE FROM page_views WHERE day < date('now', '-730 days')"),
    env.DB.prepare("DELETE FROM sources WHERE day < date('now', '-730 days')"),
    env.DB.prepare("DELETE FROM countries WHERE day < date('now', '-730 days')"),
    env.DB.prepare("DELETE FROM login_attempts WHERE at < datetime('now', '-1 day')"),
  ]);
}

const FORM_LABEL = { newsletter: 'Newsletter', contact: 'Contact', event: 'Event registration', interest: 'Research interest', fellowship: 'Fellowship interest', abstract: 'Conference abstract', submission: 'Article submission' };

// Page titles for paths, from the last build's content index.
async function titles(env) {
  const map = { '/': 'Home' };
  try {
    const idx = await (await env.ASSETS.fetch(new Request('https://assets.local/admin/content-index.json'))).json();
    for (const [col, items] of Object.entries(idx.collections || {})) {
      const spec = COLLECTIONS[col]; if (!spec) continue;
      for (const [slug, it] of Object.entries(items)) map[spec.url(slug)] = `${it.title} (${spec.label})`;
    }
  } catch {}
  return map;
}

export async function stats(env, url) {
  const days = Math.min(730, Math.max(7, Number(url.searchParams.get('days')) || 30));
  const since = `date('now', '-${days - 1} days')`, prevSince = `date('now', '-${days * 2 - 1} days')`;
  // daily_visitors keeps only 2 days of hashes, so visitor totals come from the countries table (one row per new visitor).
  const q = (sql) => env.DB.prepare(sql).all().then((r) => r.results);
  const [views, visitors, signups, pages, srcs, ctry, prev, subs, totals] = await Promise.all([
    q(`SELECT day, SUM(views) AS n FROM page_views WHERE day >= ${since} GROUP BY day`),
    q(`SELECT day, SUM(visitors) AS n FROM countries WHERE day >= ${since} GROUP BY day`),
    q(`SELECT substr(created_at, 1, 10) AS day, form, COUNT(*) AS n FROM entries WHERE created_at >= ${since} AND status != 'spam' GROUP BY day, form`),
    q(`SELECT path, SUM(views) AS n FROM page_views WHERE day >= ${since} GROUP BY path ORDER BY n DESC LIMIT 25`),
    q(`SELECT source, SUM(views) AS n FROM sources WHERE day >= ${since} GROUP BY source ORDER BY n DESC LIMIT 15`),
    q(`SELECT country, SUM(visitors) AS n FROM countries WHERE day >= ${since} GROUP BY country ORDER BY n DESC LIMIT 15`),
    q(`SELECT (SELECT COALESCE(SUM(views),0) FROM page_views WHERE day >= ${prevSince} AND day < ${since}) AS views,
              (SELECT COALESCE(SUM(visitors),0) FROM countries WHERE day >= ${prevSince} AND day < ${since}) AS visitors,
              (SELECT COUNT(*) FROM entries WHERE form = 'newsletter' AND status != 'spam' AND created_at >= ${prevSince} AND created_at < ${since}) AS subscribers`),
    q(`SELECT email, name, created_at, status, data FROM entries WHERE form = 'newsletter' AND status != 'spam' ORDER BY created_at DESC LIMIT 500`),
    q(`SELECT (SELECT COUNT(*) FROM entries WHERE form = 'newsletter' AND status = 'subscribed') AS subscribers`),
  ]);
  const series = [];
  const byDay = (rows) => Object.fromEntries(rows.map((r) => [r.day, r.n]));
  const v = byDay(views), u = byDay(visitors);
  const s = {}; for (const r of signups) { s[r.day] ||= { newsletter: 0, other: 0 }; s[r.day][r.form === 'newsletter' ? 'newsletter' : 'other'] += r.n; }
  for (let i = days - 1; i >= 0; i--) {
    const day = new Date(Date.now() - i * 864e5).toISOString().slice(0, 10);
    series.push({ day, views: v[day] || 0, visitors: u[day] || 0, subscribers: s[day]?.newsletter || 0, forms: s[day]?.other || 0 });
  }
  const t = await titles(env);
  const formTotals = {}; for (const r of signups) formTotals[r.form] = (formTotals[r.form] || 0) + r.n;
  return json({
    days, series,
    totals: { views: series.reduce((a, d) => a + d.views, 0), visitors: series.reduce((a, d) => a + d.visitors, 0), subscribers: series.reduce((a, d) => a + d.subscribers, 0), subscribersAll: totals[0].subscribers },
    previous: prev[0],
    pages: pages.map((p) => ({ path: p.path, title: t[p.path] || null, views: p.n })),
    sources: srcs.map((r) => ({ source: r.source, views: r.n })),
    countries: ctry.map((r) => ({ country: r.country, visitors: r.n })),
    forms: Object.entries(formTotals).map(([form, n]) => ({ form: FORM_LABEL[form] || form, n })).sort((a, b) => b.n - a.n),
    subscribers: subs.map((r) => { let d = {}; try { d = JSON.parse(r.data); } catch {} return { email: r.email, name: r.name || d.firstName || '', at: r.created_at, status: r.status, lists: [].concat(d.lists || []).join(', ') }; }),
  }, 200, { 'cache-control': 'no-store' });
}
