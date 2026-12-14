// Form transport. Every form posts multipart/form-data to the RITA backend (Cloudflare Worker, see /api):
//   POST ${PUBLIC_API_URL}/v1/forms/${formName}  → { ok, id, key? }
// The team reviews everything at ${PUBLIC_API_URL}/admin.
// When PUBLIC_API_URL is unset (local dev without a backend) forms run in demo mode and resolve after a short delay.

export type FormName = 'contact' | 'newsletter' | 'event' | 'interest' | 'fellowship' | 'abstract' | 'submission';

export const API_URL = ((import.meta.env.PUBLIC_API_URL as string | undefined) ?? '').replace(/\/$/, '');

/** Contact enquiry type → inbox. Mirrored for reference; the team sees all enquiries in the admin page. */
export const CONTACT_ROUTES: Record<string, string> = {
  general: 'info@ritafrica.org',
  media: 'press@ritafrica.org',
  policy: 'policy@ritafrica.org',
  partnerships: 'partners@ritafrica.org',
  fellowship: 'fellows@ritafrica.org',
  website: 'web@ritafrica.org',
};

export class FormError extends Error {}

export interface FormResult { ok: boolean; id: string; key?: string | null; status?: string; created_at?: string }

export async function sendForm(name: string, data: FormData, timeoutMs = 60000): Promise<FormResult> {
  if (!API_URL) {
    await new Promise((r) => setTimeout(r, 700));
    if (data.get('email') === 'fail@example.com') throw new FormError('demo failure'); // lets you preview the server-error state
    return { ok: true, id: 'DEMO' };
  }
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_URL}/v1/forms/${name}`, { method: 'POST', body: data, signal: ctrl.signal });
    const body = await res.json().catch(() => ({}));
    if (!res.ok) throw new FormError(body.error || `HTTP ${res.status}`);
    return body as FormResult;
  } catch (err) {
    throw err instanceof FormError ? err : new FormError('The connection failed. Check your internet and try again.');
  } finally {
    clearTimeout(t);
  }
}
