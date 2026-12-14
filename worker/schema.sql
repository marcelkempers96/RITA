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
  created_at TEXT NOT NULL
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
