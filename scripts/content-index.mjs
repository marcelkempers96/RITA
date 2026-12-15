// Writes dist/admin/content-index.json for the admin editor: titles, sort values and file hashes of every content
// entry, plus which commit this build came from (so the editor can tell when a saved change is live).
// The file sits under /admin/, which only the Worker can read (it handles every /admin request itself).
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execSync } from 'node:child_process';

const root = new URL('../src/content/', import.meta.url);
const sort = { insights: 'number', opeds: 'date', publications: 'year', briefs: 'number', studies: 'number', people: 'name', projects: 'startYear', events: 'datetime', jobs: 'deadline', partners: 'order', programmes: 'number' };
const PEOPLE_FIELDS = { insights: ['authors'], studies: ['authors'], events: ['speakers'], projects: ['team'], programmes: ['lead'] };
const gitSha = (buf) => createHash('sha1').update(`blob ${buf.length}\0`).update(buf).digest('hex');

// Date and people shown under each title in the admin list (phone layout).
const DATE_FIELDS = ['date', 'datetime', 'deadline', 'publishedAt', 'year', 'startYear'];
const AUTHOR_FIELDS = ['authors', 'speakers', 'team'];
const names = {};
for (const n of readdirSync(new URL('people/', root)).filter((n) => n.endsWith('.json'))) {
  const d = JSON.parse(readFileSync(new URL(`people/${n}`, root), 'utf8')); names[n.slice(0, -5)] = d.name || d.title;
}
const collections = {};
const peopleUsedBy = {};
for (const col of readdirSync(root)) {
  collections[col] = {};
  for (const name of readdirSync(new URL(`${col}/`, root)).filter((n) => n.endsWith('.json'))) {
    const buf = readFileSync(new URL(`${col}/${name}`, root));
    const d = JSON.parse(buf.toString('utf8'));
    const slug = name.slice(0, -5);
    const date = DATE_FIELDS.map((f) => d[f]).find((v) => v !== undefined && v !== null && v !== '');
    const people = AUTHOR_FIELDS.map((f) => d[f]).find((v) => Array.isArray(v) && v.length) || [];
    collections[col][slug] = {
      title: d.title || d.name || slug, status: d.status || 'published', sortValue: d[sort[col]] ?? null, sha: gitSha(buf),
      date: date === undefined ? null : String(date), authors: [...people.map((a) => names[a] || a), ...(d.byline ? [d.byline] : [])].join(', ') || null,
    };
    for (const f of PEOPLE_FIELDS[col] || []) for (const id of [].concat(d[f] || [])) (peopleUsedBy[id] ||= []).push(`${col}/${slug}`);
  }
}
const people = Object.entries(collections.people || {}).map(([id, p]) => ({ id, name: p.title })).sort((a, b) => a.name.localeCompare(b.name));
let commit = process.env.WORKERS_CI_COMMIT_SHA || '';
if (!commit) try { commit = execSync('git rev-parse HEAD', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); } catch {}

mkdirSync(new URL('../dist/admin/', import.meta.url), { recursive: true });
writeFileSync(new URL('../dist/admin/content-index.json', import.meta.url), JSON.stringify({ commit, builtAt: new Date().toISOString(), collections, people, peopleUsedBy }));
console.log(`content-index: ${Object.values(collections).reduce((a, c) => a + Object.keys(c).length, 0)} entries, commit ${commit.slice(0, 7) || 'unknown'}`);
