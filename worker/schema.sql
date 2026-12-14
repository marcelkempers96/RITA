-- RITA backend schema (Cloudflare D1). Apply: npx wrangler d1 execute rita --remote --file schema.sql
CREATE TABLE IF NOT EXISTS entries (
  id TEXT PRIMARY KEY,            -- e.g. ABS-7K2Q9X
  form TEXT NOT NULL,             -- contact | newsletter | event | interest | fellowship | abstract | submission
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'new',
  email TEXT,
  name TEXT,
  title TEXT,
  data TEXT NOT NULL,             -- JSON of all submitted fields
  files TEXT NOT NULL DEFAULT '[]', -- JSON [{field, name, key, size, type}]
  edit_key_hash TEXT,             -- lets the author view/edit an abstract or submission
  note TEXT,                      -- internal note, admins only
  public_note TEXT,               -- note shown to the author (e.g. decision comments)
  ip_hash TEXT
);
CREATE INDEX IF NOT EXISTS entries_form ON entries(form, created_at);
CREATE INDEX IF NOT EXISTS entries_ip ON entries(ip_hash, created_at);
CREATE INDEX IF NOT EXISTS entries_email ON entries(form, email);

CREATE TABLE IF NOT EXISTS admins (
  email TEXT PRIMARY KEY,
  name TEXT,
  pw_hash TEXT,
  pw_salt TEXT,
  invite_hash TEXT,
  invite_expires TEXT,
  created_at TEXT NOT NULL,
  person TEXT                     -- their people page on the site (src/content/people/<person>.json)
);

CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  email TEXT NOT NULL,
  expires TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS login_attempts (
  ip_hash TEXT NOT NULL,
  at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS login_attempts_ip ON login_attempts(ip_hash, at);

-- Cookie-free visitor statistics. No IP addresses or cookies are stored: a visitor is counted once per day
-- through a salted hash that changes every day and cannot be linked across days.
CREATE TABLE IF NOT EXISTS page_views (day TEXT NOT NULL, path TEXT NOT NULL, views INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, path));
CREATE TABLE IF NOT EXISTS daily_visitors (day TEXT NOT NULL, vhash TEXT NOT NULL, PRIMARY KEY (day, vhash));
CREATE TABLE IF NOT EXISTS sources (day TEXT NOT NULL, source TEXT NOT NULL, views INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, source));
CREATE TABLE IF NOT EXISTS countries (day TEXT NOT NULL, country TEXT NOT NULL, visitors INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, country));
