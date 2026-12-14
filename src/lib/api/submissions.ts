// Contributor submissions (Publish with RITA). No accounts: drafts live in this browser (localStorage);
// "Submit for review" posts the article and its files to the RITA backend (POST {PUBLIC_API_URL}/v1/forms/submission),
// which returns a reference and a private key. The key is kept here so the contributor can follow the status
// (GET {PUBLIC_API_URL}/v1/entries/:id?key=…). The team reviews everything at {PUBLIC_API_URL}/admin.
// Without PUBLIC_API_URL (local dev) submitting runs in demo mode.

export type SubmissionFormat = 'policy-insight' | 'blog-op-ed' | 'policy-brief' | 'working-paper';
export type SubmissionStatus = 'draft' | 'submitted' | 'in_review' | 'changes_requested' | 'scheduled' | 'published';

export interface SubmissionImage {
  file?: string; // file name (the binary travels in the multipart body)
  caption?: string;
  credit: string;
  alt: string;
  rightsConfirmed: boolean;
}

export interface Submission {
  id: string;
  format: SubmissionFormat;
  programme: string; // IND | MIN | EN | INN
  title: string; // ≤ 90 characters
  standfirst: string; // ≤ 40 words
  author: string;
  email?: string; // contact address for the editors, not published
  coAuthors: string[];
  tags: string[];
  body?: string;
  file?: string; // uploaded .docx / PDF file name
  references?: string;
  images: SubmissionImage[];
  declarations: { original: boolean; coi: boolean; coiText?: string; editingConsent: boolean };
  status: SubmissionStatus;
  updatedAt: string; // ISO
}

export const FORMAT_LABEL: Record<SubmissionFormat, string> = {
  'policy-insight': 'Policy Insight',
  'blog-op-ed': 'Blog / op-ed',
  'policy-brief': 'Policy brief',
  'working-paper': 'Working paper',
};

/** Word limits per format; null = no word limit shown. */
export const WORD_LIMITS: Record<SubmissionFormat, [number, number] | null> = {
  'policy-insight': [600, 900],
  'blog-op-ed': [800, 1200],
  'policy-brief': null, // 4 pages
  'working-paper': null, // PDF upload
};

export const STATUS_LABEL: Record<SubmissionStatus, string> = {
  draft: 'Draft',
  submitted: 'Submitted',
  in_review: 'In review',
  changes_requested: 'Changes requested',
  scheduled: 'Scheduled',
  published: 'Published',
};

import { API_URL } from './forms';

/** Demo mode: no back-end configured, submissions live in this browser only. */
export const DEMO_MODE = !API_URL;
const STORE = 'rita-submissions-demo';
type Stored = Submission & { key?: string };

function readStore(): Stored[] {
  try { return JSON.parse(localStorage.getItem(STORE) || '[]') as Stored[]; } catch { return []; }
}
function writeStore(list: Stored[]) {
  try { localStorage.setItem(STORE, JSON.stringify(list)); } catch { /* storage unavailable */ }
}
const newId = () => `draft_${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;

function upsert(data: Partial<Stored>, status: SubmissionStatus, replaceId?: string): Stored {
  const list = readStore();
  const oldId = replaceId ?? data.id;
  const existing = oldId ? list.find((s) => s.id === oldId) : undefined;
  const item = {
    coAuthors: [], tags: [], images: [], declarations: { original: false, coi: false, editingConsent: false },
    format: 'policy-insight', programme: '', title: '', standfirst: '', author: '',
    ...existing, ...data, id: data.id ?? existing?.id ?? newId(), status, updatedAt: new Date().toISOString(),
  } as Stored;
  writeStore([item, ...list.filter((s) => s.id !== item.id && s.id !== oldId)]);
  return item;
}

/** Kept for older pages: submitting never needs an account now. */
export async function needsSignIn(): Promise<boolean> { return false; }

/** This browser's drafts and submissions; submitted ones get their latest status from the backend. */
export async function listSubmissions(): Promise<Submission[]> {
  const list = readStore();
  if (!DEMO_MODE) {
    await Promise.all(list.filter((s) => s.key).map(async (s) => {
      try {
        const res = await fetch(`${API_URL}/v1/entries/${encodeURIComponent(s.id)}?key=${encodeURIComponent(s.key!)}`);
        if (!res.ok) return;
        const e = await res.json();
        const map: Record<string, SubmissionStatus> = { submitted: 'submitted', under_review: 'in_review', accepted: 'scheduled', declined: 'changes_requested', withdrawn: 'changes_requested' };
        s.status = map[e.status] ?? s.status;
        s.updatedAt = (e.updated_at ?? '').replace(' ', 'T') + 'Z';
      } catch { /* offline: keep last known */ }
    }));
    writeStore(list);
  }
  return list.sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
}

export async function getSubmission(id: string): Promise<Submission | undefined> {
  return readStore().find((s) => s.id === id);
}

/** Saves a draft in this browser (autosave and the "Save draft" button). */
export async function saveDraft(data: Partial<Submission>): Promise<Submission> {
  return upsert(data, 'draft');
}

/** Submits for editorial review. `files` carries the body upload ("file") and header image ("image"). */
export async function submitForReview(data: Partial<Submission>, files?: FormData): Promise<Submission> {
  if (DEMO_MODE) {
    await new Promise((r) => setTimeout(r, 700));
    return upsert(data, 'submitted');
  }
  const body = files ?? new FormData();
  const { id: _draftId, status: _s, updatedAt: _u, ...rest } = data as Stored;
  body.set('submission', JSON.stringify(rest));
  body.set('email', data.email ?? '');
  body.set('title', data.title ?? '');
  const res = await fetch(`${API_URL}/v1/forms/submission`, { method: 'POST', body });
  const out = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(out.error || `HTTP ${res.status}`);
  return upsert({ ...data, id: out.id, key: out.key }, 'submitted', data.id);
}
